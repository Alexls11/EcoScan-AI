# EcoScan AI 1.0.1

Clasificación de dispositivos y componentes electrónicos en 23 categorías de ETID-v2 con EfficientNetB0 y MobileNetV2. La inferencia se ejecuta en la CPU del equipo.

**Alex Yujans Lopinta Soel** · Universidad Nacional Micaela Bastidas de Apurímac · Abancay, Perú · 2026

![Inicio de EcoScan AI](docs/inicio.png)

## Instalación en Windows x64

En **Releases**, abre **v1.0.1** y descarga **EcoScan_AI_Setup.exe** en la sección **Assets**. El instalador contiene ambos modelos, Python y las dependencias. Para detener el servidor local, pulsa **Cerrar** en la aplicación.

[Guía de instalación](docs/GUIA_DE_INSTALACION.pdf) · [Notas de versión](docs/NOTAS_DE_VERSION.md) · [Huellas SHA-256 de la entrega](docs/SHA256SUMS.txt) · [Arquitectura](evidencias/arquitectura/EcoScan_AI.png)

## Cambios y alcance

Incluye recorte manual, consulta de cinco categorías y aviso heurístico cuando los modelos discrepan. La advertencia no se ha validado como detector de errores.

Las puntuaciones softmax no garantizan aciertos. La aplicación no establece si un dispositivo es peligroso, está dañado o se puede reciclar. Grad-CAM ofrece una explicación cualitativa.

## Ejecución desde el código fuente

1. Prepara Windows x64 con Python 3.14.3 y Tcl/Tk. Ejecuta `instalar.bat` para crear el entorno virtual e instalar las versiones de `requirements.txt`.
2. Coloca los pesos originales autorizados `efficientnetb0_ft.keras` y `mobilenetv2_ft.keras` en `models/`. El código incluye el mapa de clases y el manifiesto. Los pesos están dentro de la distribución instalable y quedan fuera del historial Git. El archivo `utils/contract.py` fija sus hashes.
3. Ejecuta `iniciar.bat`. La aplicación comprueba los archivos, prepara el modelo principal y abre la interfaz en el navegador.

## Verificación científica

La prueba de concordancia usó siete fotografías propias con dos modelos. Las 14 predicciones coincidieron con Kaggle, las 14 puntuaciones vectoriales estuvieron dentro de tolerancia y hubo 14 mapas disponibles. Son comprobaciones de implementación. El piloto externo de 15 fotos cubre cinco categorías.

Para repetir las pruebas se necesitan el ZIP R2 privado y `models/referencias_piloto.json`. No se publican esos datos. La exportación original de Kaggle y los scripts de verificación se incluyen como referencia metodológica. El proceso completo de `packaging/build_release.bat` exige esos materiales y las herramientas de compilación indicadas en `packaging/`.
