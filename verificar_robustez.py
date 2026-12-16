"""Comprueba la ruta de recorte, el catálogo, la inferencia y los modelos originales."""
from io import BytesIO
import json
import zipfile
import hashlib
import numpy as np
from PIL import Image, ImageOps
from app import ROOT, Engine, create_app
from utils.contract import MODELS, verify_assets, sha256
from utils.preprocessing import decode_image, crop_image, preprocess
import tensorflow as tf

def check_transform(key, model, forward, x):
    # The exact trained checkpoints are already pinned by SHA-256.
    augmentation = model.get_layer('data_augmentation')
    raw = augmentation(x, training=False)
    np.testing.assert_array_equal(raw.numpy(), x.numpy())
    if key == 'efficientnetb0':
        base = model.get_layer('efficientnetb0')
        transform = tf.keras.Model(base.input, base.get_layer('rescaling_1').output)
        observed = transform(raw, training=False).numpy()
        mean = np.array([.485,.456,.406], dtype=np.float32)
        variance = np.array([.229,.224,.225], dtype=np.float32)
        np.testing.assert_array_equal(base.get_layer('normalization').mean.numpy().ravel(), mean)
        np.testing.assert_array_equal(base.get_layer('normalization').variance.numpy().ravel(), variance)
        expected = (x.numpy()/255 - mean)/variance
        layers = ['rescaling', 'normalization', 'rescaling_1']
    else:
        layer = model.get_layer('preprocesamiento_mobilenetv2')
        assert layer.scale == 1/127.5 and layer.offset == -1
        observed = layer(raw, training=False).numpy()
        expected = x.numpy()/127.5 - 1
        layers = [layer.name]
    np.testing.assert_allclose(observed,expected,rtol=1e-6,atol=1e-6)
    original = model(x,training=False).numpy()
    joint = forward(x)[0].numpy()
    np.testing.assert_allclose(joint,original,rtol=1e-5,atol=1e-6)
    return dict(layers=layers,augmentation_identity=True,
                max_transform_delta=float(np.max(abs(observed-expected))),
                max_forward_delta=float(np.max(abs(joint-original))))

def main():
    models = ROOT/'models'
    classes = verify_assets(models)
    mapping = json.loads((models/'class_to_idx.json').read_text('utf8'))
    assert {name:i for i,name in enumerate(classes)} == mapping
    engine = Engine(models)
    engine.initialize()
    report = dict(classes=classes,sha256={p.name:sha256(p) for p in models.iterdir() if p.is_file()})
    probe = tf.reshape(tf.cast(tf.range(224*224*3)%256,tf.float32),(1,224,224,3))
    report['original_transformations']={key:check_transform(key,*engine.load(key),probe) for key in MODELS}
    report['crop_cases']=[]
    with create_app(engine).test_client() as c:
        assert c.get('/api/status').json['classes']==classes
        def post(data,rect):
            return c.post('/api/predict',data=dict(image=(BytesIO(data),'test.jpg'),
                          model='compare',gradcam='1',crop=rect))
        ref=json.loads((models/'referencias_piloto.json').read_text('utf8'))['samples'][3]
        with zipfile.ZipFile(next(ROOT.glob('*R2*.zip'))) as z:
            original=next(d for n in z.namelist() if hashlib.sha256(d:=z.read(n)).hexdigest()==ref['sha256'])
        # Test fixture with known orientation and asymmetric pixel values.
        pattern=np.arange(120*240*3,dtype=np.uint8).reshape(120,240,3)
        exif=Image.Exif()
        exif[274]=6
        buf=BytesIO()
        Image.fromarray(pattern).save(buf,format='JPEG',exif=exif)
        rotated=buf.getvalue()
        assert decode_image(rotated).shape==(240,120,3)
        for bad in ['','x','0,1,2','0,0,1,60','-1,0,32,32','0,0,121,40','0,209,32,32',
                    '0.1,0,40,40','0,0,40,40,50','0,0,999999999,80']:
            assert post(rotated,bad).status_code==400,bad
        report['invalid_crops_rejected']=10
        for name,data,rect in [('EXIF 6',rotated,(9,31,73,151)),('Mouse',original,(23,35,290,360))]:
            x,y,w,h=rect
            region=','.join(map(str,rect))
            with Image.open(BytesIO(data)) as im:
                expected=np.array(ImageOps.exif_transpose(im).convert('RGB').crop((x,y,x+w,y+h)))
            actual=crop_image(decode_image(data),region)
            np.testing.assert_array_equal(actual,expected)
            tensor=preprocess(actual)
            scientific=tf.image.resize_with_pad(tf.cast(expected,tf.float32),224,224,method='bilinear',antialias=True)
            np.testing.assert_array_equal(tensor.numpy(),tf.clip_by_value(scientific,0.,255.).numpy())
            assert tensor.dtype==tf.float32 and tensor.shape==(224,224,3)
            response=post(data,region)
            assert response.status_code==200,response.json
            results=response.json['results']
            assert [d['model'] for d in results]==list(MODELS)
            assert response.json['agree']==(results[0]['category']==results[1]['category'])
            for d in results:
                scores=np.asarray(d['scores'])
                direct=engine.load(d['model'])[0](tensor[None,...],training=False).numpy()[0]
                np.testing.assert_allclose(scores,direct,rtol=1e-5,atol=1e-6)
                assert d['top5']==[dict(category=classes[i],score=scores[i]) for i in np.argsort(-scores,kind='stable')[:5]]
                assert d['top3']==d['top5'][:3]
                assert d['category']==d['top5'][0]['category']
            report['crop_cases'].append(dict(input=name,region=region,pixels_exact=True,tensor_exact=True,
                                            models=[d['category'] for d in results],scores_verified=True))
    report['passed']=True
    (ROOT/'evidencias/pruebas/robustez.json').write_text(json.dumps(report,indent=2),'utf8')
    print(json.dumps(report,indent=2))

if __name__=='__main__':
    main()
