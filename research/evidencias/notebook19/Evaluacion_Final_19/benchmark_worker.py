import os,sys,time,json,threading,resource,platform
from pathlib import Path
import numpy as np
import tensorflow as tf
from tensorflow import keras
exp,model_path,sample_path,out_path,threads,warmup=sys.argv[1:]
threads=int(threads); warmup=int(warmup)
tf.config.set_visible_devices([], 'GPU')
tf.config.threading.set_intra_op_parallelism_threads(threads)
tf.config.threading.set_inter_op_parallelism_threads(1)
keras.mixed_precision.set_global_policy('float32'); keras.utils.set_random_seed(42)
assert not tf.config.get_visible_devices('GPU')
with np.load(sample_path,allow_pickle=False) as s:
    X=s['X']; ix=s['ix']; y=s['y']; orders=s['orders']
tensors=[tf.convert_to_tensor(x[None],dtype=tf.float32) for x in X]
def rss():
    with open('/proc/self/status') as f:
        return int(next(l for l in f if l.startswith('VmRSS:')).split()[1])/1024
phase='load'; peaks={}; stop=threading.Event()
def sample_rss():
    while not stop.is_set():
        ph=phase; v=rss(); peaks[ph]=max(peaks.get(ph,0),v); stop.wait(.01)
baseline=rss(); thread=threading.Thread(target=sample_rss,daemon=True); thread.start()
try:
    t=time.perf_counter(); model=keras.models.load_model(model_path,compile=False); load_sec=time.perf_counter()-t
    assert model.input_shape==(None,224,224,3) and model.output_shape==(None,23)
    loaded=rss(); peaks['load']=max(peaks.get('load',0),loaded)
    weights_bytes=sum(int(np.prod(w.shape))*np.dtype(tf.as_dtype(w.dtype).as_numpy_dtype).itemsize for w in model.weights)
    phase='warmup'
    @tf.function(input_signature=[tf.TensorSpec([1,224,224,3],tf.float32)],jit_compile=False)
    def infer(x): return model(x,training=False)
    for j in range(warmup):
        q=infer(tensors[j%len(tensors)]).numpy(); assert q.shape==(1,23) and np.isfinite(q).all()
    peaks['warmup']=max(peaks.get('warmup',0),rss()); phase='inference'; rows=[]
    for r,order in enumerate(orders,1):
        for pos,i in enumerate(order):
            t=time.perf_counter_ns(); q=infer(tensors[int(i)]).numpy(); ms=(time.perf_counter_ns()-t)/1e6
            assert q.shape==(1,23) and np.isfinite(q).all() and abs(float(q.sum())-1)<1e-4
            rows.append({'Experimento':exp,'Ronda':r,'Orden':pos,'Indice_Validation':int(ix[i]),'Etiqueta':int(y[i]),'Prediccion':int(q.argmax()),'Latencia_ms':ms})
    peaks['inference']=max(peaks.get('inference',0),rss())
    result={'Experimento':exp,'Parametros':model.count_params(),'Pesos_MiB':weights_bytes/2**20,'Carga_modelo_s':load_sec,'RSS_base_MiB':baseline,'RSS_cargado_MiB':loaded,'RSS_pico_carga_MiB':peaks['load'],'RSS_pico_warmup_MiB':peaks['warmup'],'RSS_pico_inferencia_MiB':peaks['inference'],'RSS_pico_proceso_MiB':resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1024,'CPU_hilos_intra':threads,'CPU_hilos_inter':1,'TensorFlow':tf.__version__,'Keras':keras.__version__,'Python':platform.python_version(),'rows':rows}
finally:
    stop.set(); thread.join()
Path(out_path).write_text(json.dumps(result,indent=2))
