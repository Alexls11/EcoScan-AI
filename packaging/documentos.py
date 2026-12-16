"""Generate the Spanish quick start and the architecture figure with ReportLab."""
from pathlib import Path
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.pagesizes import A4
from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.utils import simpleSplit
from pypdf import PdfReader
import os
root=Path(__file__).resolve().parents[1]
fonts=Path(os.environ['WINDIR'])/'Fonts'
for name,f in [('Regular','segoeui.ttf'),('Bold','segoeuib.ttf')]:
    pdfmetrics.registerFont(TTFont(name,str(fonts/f)))
ink='#102f32'
green='#007b5a'
muted='#46635f'
mint='#e8f8f0'
line='#d1e8e0'
white='#ffffff'

def label(x,y,s,size=11,color=ink,font='Regular'):
    c.setFont(font,size)
    c.setFillColor(HexColor(color))
    c.drawString(x,H-y,s)
def box(x,y,w,h,color=mint,border=None,r=10):
    c.setFillColor(HexColor(color))
    c.setStrokeColor(HexColor(border or color))
    c.roundRect(x,H-y-h,w,h,r,fill=1,stroke=1)
def paragraph(x,y,s,w,size=11,lead=16):
    for l in simpleSplit(s,'Regular',size,w):
        label(x,y,l,size,muted)
        y+=lead
    return y
def brand(x,y):
    c.drawImage(str(root/'static/logo.png'),x,H-y-33,33,33,mask='auto')
    label(x+43,y+23,'EcoScan AI',17,ink,'Bold')
def doc(path,size,title):
    global c,W,H
    W,H=size
    c=Canvas(str(path),pagesize=size)
    c.setTitle(title)
    c.setAuthor('Alex Yujans Lopinta Soel')
def done(path):
    c.showPage()
    c.save()
    assert 'EcoScan AI' in PdfReader(path).pages[0].extract_text()
guide=root/'release/GUIA_DE_INSTALACION.pdf'
doc(guide,A4,'EcoScan AI | Guía de instalación')
brand(39,32)
label(407,53,'WINDOWS 10 Y 11  /  X64',10,green,'Bold')
label(39,114,'Guía de instalación',31,ink,'Bold')
paragraph(39,141,'Usa EcoScan AI sin conexión. Necesitas un navegador, una CPU x64 compatible con TensorFlow y unos 2 GB libres. Los dos modelos están incluidos.',515,11.5,17)
steps=[
('Abre el instalador','Haz doble clic en EcoScan_AI_Setup.exe. Comprueba que el archivo provenga del autor. Si Windows muestra un aviso de editor desconocido, verifica el origen antes de continuar.'),
('Elige la carpeta','Pulsa Siguiente y conserva la ubicación sugerida o elige una carpeta propia. Pulsa Instalar. Si falta Microsoft Visual C++ x64, Windows puede solicitar permiso para instalar la copia incluida.'),
('Inicia EcoScan AI','Deja marcada la opción Abrir EcoScan AI y pulsa Finalizar. Espera a que se verifiquen los modelos. El navegador abrirá una dirección local que empieza por 127.0.0.1.'),
('Clasifica una fotografía','Pulsa Comenzar a clasificar. Elige una foto JPG o PNG de hasta 12 MB o usa la cámara. Si hay varias piezas, pulsa Recortar foto y aísla una. Elige un modelo o compara ambos. Pulsa Ver 5 para consultar más categorías.'),
('Cierra la aplicación','Pulsa Cerrar y confirma con Cerrar aplicación para detener el servidor. Si cerraste solo la pestaña, abre el acceso del escritorio o del menú Inicio para recuperar la interfaz.')]
for i,(title,body) in enumerate(steps):
    y=191+i*94
    box(39,y,34,34,mint)
    label(52,y+23,str(i+1),13,green,'Bold')
    label(88,y+14,title,14,ink,'Bold')
    end=paragraph(88,y+34,body,466,10.7,15)
    assert end<=y+94,(title,end-y)
box(39,666,516,113,mint)
label(55,690,'Si necesitas ayuda',13,green,'Bold')
paragraph(55,710,'Si no abre, comprueba el navegador predeterminado y vuelve a iniciar EcoScan AI. El registro técnico está en %LOCALAPPDATA%\\EcoScanAI\\inicio.log. Si la cámara no está disponible, usa Elegir foto.',480,10.3,14)
paragraph(55,760,'Para desinstalar, cierra EcoScan AI y búscalo en Configuración > Aplicaciones.',485,10.3,14)
label(39,810,'EcoScan AI 1.0.2     /     Alex Yujans Lopinta Soel',9,muted)
label(471,810,'Abancay, 2026',9,muted)
done(guide)

fig=root/'evidencias/arquitectura/EcoScan_AI.pdf'
doc(fig,(1040,648),'EcoScan AI | Arquitectura local')
brand(36,30)
label(763,53,'ARQUITECTURA LOCAL     /     1.0.2',12,green,'Bold')
label(36,110,'Del archivo a la predicción',30,ink,'Bold')
label(36,139,'Windows x64   ·   PyInstaller onedir   ·   Servidor de una sola instancia   ·   CPU',14,muted)
def card(x,y,w,h,title,lines,accent=False):
    box(x,y,w,h,mint if accent else white,line,12)
    label(x+18,y+31,title,16,green if accent else ink,'Bold')
    for i,l in enumerate(lines):
        label(x+18,y+60+i*21,l,12.5,muted)
def arrow(x,y,x2,y2):
    c.setStrokeColor(HexColor(green))
    c.setLineWidth(2)
    c.line(x,H-y,x2,H-y2)
    for d in (-1,1):
        dx=0 if y==y2 else d*5
        dy=0 if x==x2 else d*5
        c.line(x2,H-y2,x2+dx-(8 if x2>x else -8 if x2<x else 0),H-y2+dy+(8 if y2>y else 0))
    c.setLineWidth(1)
card(36,177,285,136,'01  Navegador',['HTML, CSS y JavaScript locales','Foto JPG o PNG · Cámara','Carga en memoria'],True)
card(377,177,285,136,'02  Flask y Werkzeug',['127.0.0.1 · Puerto dinámico','Validación de formato y tamaño','Una solicitud de análisis por vez'])
card(718,177,285,136,'03  Pillow y TensorFlow',['EXIF · RGB · Recorte opcional','Relleno proporcional a 224 × 224','Rango de entrada de 0 a 255'])
card(718,377,285,148,'04  Inferencia en Keras',['EfficientNetB0 por defecto','MobileNetV2 bajo demanda','Comparación con el mismo tensor','Pesos originales verificados'],True)
card(377,377,285,148,'05  Puntuaciones y mapas',['Softmax de 23 categorías','Grad-CAM opcional del logit','Activaciones de la misma pasada','Respuesta JSON local'])
card(36,377,285,148,'06  Resultado en pantalla',['Etiqueta original y traducción','Hasta cinco clases y tiempo de CPU','Mapa de calor y superposición','Aviso heurístico si discrepan'],True)
for a in [(321,245,377,245),(662,245,718,245),(860,313,860,377),(718,451,662,451),(377,451,321,451)]:arrow(*a)
box(36,554,967,62,mint)
label(53,579,'Inicio y cierre',13,green,'Bold')
label(53,599,'El lanzador verifica SHA-256, prepara el modelo principal y comprueba el servidor. Cerrar detiene el proceso local.',12,muted)
done(fig)
