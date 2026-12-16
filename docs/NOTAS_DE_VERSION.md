# EcoScan AI 1.0.0

**15 de diciembre de 2026 · Windows x64 · Alex Yujans Lopinta Soel**

Abre `EcoScan_AI_Setup.exe` y sigue el asistente en español. La aplicación incluye sus modelos, bibliotecas e intérprete. Procesa fotografías en la CPU del equipo y abre la interfaz en el navegador predeterminado. Para detener el servicio, pulsa **Cerrar** y confirma. Cerrar la pestaña deja la aplicación activa. El acceso directo vuelve a abrirla.

- El instalador ocupa **393 770 933 bytes** (375,53 MiB). La instalación de prueba ocupó 1 375 712 539 bytes. Deja unos 2 GB libres además del instalador.
- El SHA-256 del instalador es `e5dd7b9865560f0366cf43420d02c3907142b2997161872b4779c518bd8a016a`. El archivo no tiene firma de editor. Si aparece una advertencia de Windows, confirma el origen y la huella con el autor antes de continuar.
- Se requiere Windows 10 u 11 de 64 bits, un navegador actual y una CPU x64 compatible con TensorFlow. Se incluye Microsoft Visual C++ x64 para equipos que lo necesiten. Windows puede solicitar autorización de administrador para ese componente.
- El instalador crea accesos en el escritorio y el menú Inicio. Puedes quitar EcoScan AI en Configuración > Aplicaciones.

## Funciones

Clasificación desde archivo, arrastre o cámara con permiso. Admite JPG y PNG estáticos de hasta 12 MiB, 24 megapíxeles y entre 32 y 12 000 píxeles por lado. EfficientNetB0 es el modelo inicial. MobileNetV2 se carga al usarlo por primera vez. La comparación procesa una misma foto con ambos modelos.

Los resultados muestran la etiqueta en español e inglés, las tres puntuaciones principales, tiempo de inferencia y orientación para la gestión de residuos. Grad-CAM es opcional. El catálogo permite buscar entre las 23 categorías. Investigación separa las métricas de Kaggle del tiempo local.

## Alcance y comprobaciones

Las fotografías se procesan en memoria. El sistema elige una de las 23 categorías incluso ante un objeto desconocido. La puntuación softmax no garantiza un acierto. El mapa de calor es cualitativo. La clasificación no establece daños, peligrosidad ni reciclabilidad.

En Windows 10 Pro x64 se comprobó la instalación por usuario, el arranque, los dos modelos, el cierre y la desinstalación. Coincidieron 14 de 14 predicciones y puntuaciones de referencia, con 14 mapas disponibles. Se usaron siete fotos propias por dos modelos. El piloto experimental de 15 fotos abarca solo cinco categorías.

Pendientes en otro equipo quedan Windows 11, la cámara física, una instalación sin Python ni Visual C++ previos y la prueba con conexión de red físicamente desconectada.

## Prueba rápida en otro equipo

1. Copia el instalador y la guía por USB. Desconecta el wifi y el cable de red. No instales Python ni bibliotecas.
2. Instala en la carpeta propuesta. Si Windows solicita autorización para Microsoft Visual C++ x64, comprueba el editor. Finaliza con **Abrir EcoScan AI**.
3. Elige una foto propia de un ratón, un teclado o un cable. Prueba cada modelo, activa Grad-CAM y usa **Comparar ambos modelos**. Verifica las tres imágenes, los nombres y los tiempos.
4. Prueba la cámara si está disponible, revisa el catálogo y abre de nuevo el acceso directo. Debe recuperarse el mismo servicio local.
5. Pulsa **Cerrar** y confirma. Comprueba que la dirección ya no responda al recargar. Abre desde el escritorio y vuelve a cerrar. Para probar la desinstalación, usa Configuración > Aplicaciones.
6. Si algo falla, anota la versión de Windows, el paso y el mensaje. El registro está en `%LOCALAPPDATA%\EcoScanAI\inicio.log`. No hace falta enviar fotografías.
