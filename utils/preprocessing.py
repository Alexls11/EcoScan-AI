from io import BytesIO
import re
from PIL import Image, ImageOps, UnidentifiedImageError
import numpy as np
MAX_BYTES=12*1024*1024
MAX_PIXELS=24_000_000

def decode_image(data):
    if not data or len(data)>MAX_BYTES: raise ValueError('Selecciona una imagen de hasta 12 MB.')
    try:
        with Image.open(BytesIO(data)) as im:
            if im.format not in ('JPEG','PNG'): raise ValueError('Solo se admiten JPG, JPEG y PNG reales.')
            if im.width*im.height>MAX_PIXELS or min(im.size)<32 or max(im.size)>12000: raise ValueError('Dimensiones no admitidas (32 a 12 000 px por lado, hasta 24 megapíxeles).')
            if getattr(im,'is_animated',False): raise ValueError('Usa una imagen estática.')
            return np.array(ImageOps.exif_transpose(im).convert('RGB'),dtype=np.uint8)
    except (UnidentifiedImageError,OSError,Image.DecompressionBombError,SyntaxError) as e:
        raise ValueError('No se pudo leer la imagen. Comprueba el formato y el archivo.') from e

def crop_image(rgb, region):
    """Coordinates are integer pixels in the EXIF-oriented, full resolution image."""
    if region is None:
        return rgb
    if not isinstance(region, str) or not re.fullmatch(r'[0-9]{1,5}(?:,[0-9]{1,5}){3}', region):
        raise ValueError('El recorte no es válido. Vuelve a seleccionar el área.')
    x, y, width, height = map(int, region.split(','))
    rows, cols = rgb.shape[:2]
    if min(width, height) < 32 or x + width > cols or y + height > rows:
        raise ValueError('Selecciona al menos 32 × 32 píxeles dentro de la foto.')
    return np.ascontiguousarray(rgb[y:y + height, x:x + width])


def preprocess(rgb):
    import tensorflow as tf
    x=tf.cast(rgb,tf.float32)
    x=tf.image.resize_with_pad(x,224,224,method='bilinear',antialias=True)
    return tf.ensure_shape(tf.clip_by_value(x,0.,255.),[224,224,3])

