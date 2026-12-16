# EcoScan AI 1.0.2

Clasificación de dispositivos y componentes electrónicos en 23 categorías de ETID-v2 con EfficientNetB0 y MobileNetV2. La inferencia se ejecuta en la CPU del equipo.

**Alex Yujans Lopinta Soel** · Universidad Nacional Micaela Bastidas de Apurímac · Abancay, Perú · 2026

[**23 notebooks de investigación**](notebooks/README.md) · [**Descargas para Windows y código con modelos**](https://github.com/Alexls11/EcoScan-AI/releases/tag/v1.0.2) · [**ETID-v2 en Mendeley Data**](https://doi.org/10.17632/bndsgcspbx.2)

Antecedente principal: https://www.sciencedirect.com/science/article/pii/S0956053X26006628?via%3Dihub

![Inicio de EcoScan AI](docs/inicio.png)

## Investigación y datos

El [índice de notebooks](notebooks/README.md) reúne los 23 cuadernos, desde la exploración del dataset hasta la exportación de los modelos. Cada fila enlaza al código en este repositorio y al original privado en [Kaggle](https://www.kaggle.com/alexlopintasoel/code). Los permisos de GitHub y Kaggle son independientes.

Sayed y colaboradores publicaron [ETID-v2 en Mendeley Data](https://data.mendeley.com/datasets/bndsgcspbx/2). Los experimentos utilizaron una copia privada en Kaggle. De las 14 055 imágenes se excluyeron 15 duplicados exactos. Se destinaron 9 828 imágenes a entrenamiento, 2 106 a validación y 2 106 a prueba. La [ficha del dataset](docs/ETID_v2.txt) documenta el origen y la preparación.

## Instalación en Windows x64

Abre la [versión 1.0.2](https://github.com/Alexls11/EcoScan-AI/releases/tag/v1.0.2) y descarga **EcoScan_AI_Setup.exe** en la sección **Assets**. El instalador contiene ambos modelos, Python y las dependencias. Para detener el servidor local, pulsa **Cerrar** en la aplicación.

[Guía de instalación](docs/GUIA_DE_INSTALACION.pdf) · [Notas de versión](docs/NOTAS_DE_VERSION.md) · [Huellas SHA-256 de la entrega](docs/SHA256SUMS.txt) · [Arquitectura](evidencias/arquitectura/EcoScan_AI.png)

## Cambios y alcance

Incluye recorte manual, consulta de cinco categorías y aviso heurístico cuando los modelos discrepan. La advertencia no se ha validado como detector de errores.

Las puntuaciones softmax no garantizan aciertos. La aplicación no establece si un dispositivo es peligroso, está dañado o se puede reciclar. Grad-CAM ofrece una explicación cualitativa.

## Ejecución desde el código fuente

El [ZIP de código con los dos modelos](https://github.com/Alexls11/EcoScan-AI/releases/download/v1.0.2/EcoScan_AI_Codigo_Fuente_1.0.2.zip) permite ejecutar la aplicación desde la carpeta `aplicacion`. Si clonas el repositorio, copia los dos archivos `.keras` de ese ZIP en `models/`.

1. Prepara Windows x64 con Python 3.14.3 y Tcl/Tk. Ejecuta `instalar.bat` para crear el entorno virtual e instalar las versiones de `requirements.txt`.
2. Coloca los pesos originales autorizados `efficientnetb0_ft.keras` y `mobilenetv2_ft.keras` en `models/`. El código incluye el mapa de clases y el manifiesto. Los pesos están dentro de la distribución instalable y quedan fuera del historial Git. El archivo `utils/contract.py` fija sus hashes.
3. Ejecuta `iniciar.bat`. La aplicación comprueba los archivos, prepara el modelo principal y abre la interfaz en el navegador.

## Verificación científica

La prueba de concordancia usó siete fotografías propias con dos modelos. Las 14 predicciones coincidieron con Kaggle, las 14 puntuaciones vectoriales estuvieron dentro de tolerancia y hubo 14 mapas disponibles. Son comprobaciones de implementación. El piloto externo de 15 fotos cubre cinco categorías.

Para repetir las pruebas se necesitan el ZIP R2 privado y `models/referencias_piloto.json`. No se publican esos datos. La exportación original de Kaggle y los scripts de verificación se incluyen como referencia metodológica. El proceso completo de `packaging/build_release.bat` exige esos materiales y las herramientas de compilación indicadas en `packaging/`.
