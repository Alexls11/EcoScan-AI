import os
os.environ['CUDA_VISIBLE_DEVICES'] = '-1'
os.environ.setdefault('TF_NUM_INTRAOP_THREADS', '4')
os.environ.setdefault('TF_NUM_INTEROP_THREADS', '1')
os.environ['KERAS_BACKEND'] = 'tensorflow'
os.environ['TF_CPP_MIN_LOG_LEVEL'] = '2'
os.environ['TF_ENABLE_ONEDNN_OPTS'] = '0'
os.environ['ENABLE_RUNTIME_UPTIME_TELEMETRY'] = '0'

from io import BytesIO
from pathlib import Path
from threading import RLock, Lock
from time import perf_counter
import logging
import secrets
import numpy as np
from flask import Flask, Request, render_template, request, jsonify
from utils.contract import MODELS, verify_assets
from utils.preprocessing import decode_image, crop_image, preprocess, MAX_BYTES
from utils.gradcam import prepare, overlay

ROOT = Path(__file__).resolve().parent


class MemoryRequest(Request):
    def _get_file_stream(self, *args, **kwargs):
        return BytesIO()


class Engine:
    def __init__(self, root):
        self.root = root
        self.classes = None
        self.models = {}
        self.lock = RLock()

    def initialize(self):
        import tensorflow as tf
        if tf.__version__ != '2.22.0' or tf.config.get_visible_devices('GPU'):
            raise RuntimeError('Se requiere TensorFlow 2.22.0 en CPU.')
        classes = verify_assets(self.root)
        tf.keras.mixed_precision.set_global_policy('float32')
        self.load('efficientnetb0')
        self.classes = classes

    def load(self, key):
        import tensorflow as tf
        if key not in self.models:
            spec = MODELS[key]
            model = tf.keras.models.load_model(self.root / spec['file'], compile=False)
            if (model.input_shape != (None,224,224,3) or model.output_shape != (None,23)
                    or model.count_params() != spec['params']):
                raise RuntimeError('Arquitectura incorrecta')
            model.trainable = False
            forward = prepare(model)
            forward(tf.zeros((1,224,224,3), tf.float32))[0].numpy()
            self.models[key] = model, forward
        return self.models[key]

    def predict(self, data, key, cam=False, crop=None):
        start = perf_counter()
        rgb = crop_image(decode_image(data), crop)
        with self.lock:
            if self.classes is None:
                self.initialize()
            x = preprocess(rgb)[None, ...]
            del rgb
            keys = list(MODELS) if key == 'compare' else [key]
            results = [self.classify(x, k, cam) for k in keys]
        result = results[0] if len(keys) == 1 else {
            'results':results, 'agree':results[0]['category'] == results[1]['category']}
        result['request_ms'] = round((perf_counter()-start)*1000, 2)
        return result

    def classify(self, x, key, cam):
        model, forward = self.load(key)
        t = perf_counter()
        scores, features = forward(x)
        q = scores.numpy()[0]
        latency = (perf_counter()-t)*1000
        if (q.shape != (23,) or not np.isfinite(q).all() or (q<0).any()
                or not np.isclose(q.sum(),1,atol=1e-5)):
            raise RuntimeError('Salida del modelo inválida')
        indices = np.argsort(-q, kind='stable')[:5]
        heat = colors = warning = None
        if cam:
            try:
                heat, colors = overlay(model, x, q, features)
                if heat is None:
                    warning = 'Grad-CAM no produjo activaciones positivas.'
            except Exception as exc:
                logging.error('Grad-CAM %s %s', key, type(exc).__name__)
                warning = 'No se pudo generar Grad-CAM. La clasificación sigue disponible.'
        top = [dict(category=self.classes[int(i)], score=float(q[i])) for i in indices]
        return dict(model=key, model_name=MODELS[key]['label'], **top[0], top3=top[:3], top5=top,
                    scores=q.tolist(), inference_ms=round(latency,2), gradcam=heat,
                    heatmap=colors, warning=warning)


def create_app(engine=None, stop=None):
    app = Flask(__name__)
    app.request_class = MemoryRequest
    app.config.update(MAX_CONTENT_LENGTH=MAX_BYTES+64*1024, MAX_FORM_PARTS=6,
                      TRUSTED_HOSTS=['localhost','127.0.0.1'])
    service = engine if engine is not None else Engine(ROOT/'models')
    gate = Lock()
    token = secrets.token_hex(24)

    @app.before_request
    def local():
        origin = request.headers.get('Origin')
        if (request.remote_addr not in ('127.0.0.1','::1')
                or (origin and origin != request.host_url.rstrip('/'))
                or request.headers.get('Sec-Fetch-Site') == 'cross-site'):
            return jsonify(error='Solo se admite acceso local.'),403

    @app.after_request
    def privacy(response):
        response.headers.update({'Cache-Control':'no-store', 'X-Content-Type-Options':'nosniff',
            'Referrer-Policy':'no-referrer','Permissions-Policy':'camera=(self), microphone=()',
            'Content-Security-Policy':"default-src 'self'; img-src 'self' data: blob:; style-src 'self' 'unsafe-inline'; media-src 'self' blob:; frame-ancestors 'none'; object-src 'none'; base-uri 'none'"})
        return response

    @app.get('/')
    def home():
        return render_template('index.html', shutdown_token=token if stop else '')

    @app.post('/api/close')
    def close():
        if not stop or request.headers.get('X-EcoScan') != token:
            return jsonify(error='Cierre no autorizado.'),403
        stop.set()
        return jsonify(closed=True)

    @app.get('/api/status')
    def status():
        try:
            with service.lock:
                if service.classes is None:
                    service.initialize()
            return jsonify(ready=True, classes=service.classes)
        except Exception as exc:
            logging.error('Inicialización %s', type(exc).__name__)
            return jsonify(ready=False,error='No se pudieron verificar los modelos. Reinstala EcoScan AI.'),503

    @app.post('/api/predict')
    def predict():
        if not gate.acquire(False):
            return jsonify(error='Ya hay un análisis en curso. Espera a que termine.'),429
        try:
            file = request.files.get('image')
            key = request.form.get('model','efficientnetb0')
            if key not in MODELS and key != 'compare':
                return jsonify(error='Modelo no reconocido.'),400
            if file is None:
                return jsonify(error='Selecciona una imagen.'),400
            try:
                return jsonify(service.predict(file.read(MAX_BYTES+1), key,
                                               request.form.get('gradcam')=='1', request.form.get('crop')))
            except ValueError as exc:
                return jsonify(error=str(exc)),400
            except Exception as exc:
                logging.error('Inferencia %s %s', key, type(exc).__name__)
                return jsonify(error='No se pudo procesar la imagen. Prueba otra foto o reinicia EcoScan AI.'),503
        finally:
            gate.release()

    @app.errorhandler(413)
    def large(_):
        return jsonify(error='La imagen supera el límite de 12 MB.'),413
    return app


if __name__ == '__main__':
    from launcher import main
    main()

