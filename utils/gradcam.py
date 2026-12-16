import base64
from io import BytesIO
import numpy as np
from PIL import Image

def prepare(model):
    """Expose the exact input of the original pooling layer without a second CNN pass."""
    import tensorflow as tf
    pool = model.get_layer('global_average_pooling')
    joint = tf.keras.Model(model.input, [model.output, pool.input])

    @tf.function(input_signature=[tf.TensorSpec((1,224,224,3), tf.float32)], autograph=False)
    def forward(x):
        return joint(x, training=False)

    return forward


def png(pixels):
    buf = BytesIO()
    Image.fromarray(pixels).save(buf, format='PNG', compress_level=1)
    return 'data:image/png;base64,' + base64.b64encode(buf.getvalue()).decode('ascii')


def overlay(model, x, expected, features):
    import tensorflow as tf
    dense=model.get_layer('clasificacion')
    with tf.GradientTape() as tape:
        tape.watch(features)
        h=model.get_layer('global_average_pooling')(features)
        h=model.get_layer('dense_128')(h)
        h=model.get_layer('dropout')(h,training=False)
        logits=tf.linalg.matmul(h,dense.kernel)+dense.bias
        score=tf.gather(logits[0],tf.argmax(logits[0],output_type=tf.int32))
    grad=tape.gradient(score,features)
    if grad is None: raise ValueError('Gradiente no disponible')
    np.testing.assert_allclose(tf.nn.softmax(logits).numpy()[0],expected,rtol=1e-5,atol=1e-6)
    heat=tf.nn.relu(tf.reduce_sum(features*tf.reduce_mean(grad,axis=(1,2),keepdims=True),axis=-1))[0].numpy()
    if not np.isfinite(heat).all() or heat.max()<=0: return None, None
    heat=tf.image.resize((heat/heat.max())[...,None],[224,224],method='bilinear').numpy()[...,0]
    # Escala azul-verde-rojo, superpuesta al tensor real con relleno.
    rgb=np.stack([np.clip(1.5-abs(4*heat-3),0,1),np.clip(1.5-abs(4*heat-2),0,1),np.clip(1.5-abs(4*heat-1),0,1)],axis=-1)
    src=x[0].numpy()/255.; alpha=(.5*heat)[...,None]
    result=np.uint8(np.clip((src*(1-alpha)+rgb*alpha)*255,0,255))
    return png(result), png(np.uint8(rgb*255))
