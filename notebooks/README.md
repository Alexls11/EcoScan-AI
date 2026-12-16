# EcoScan AI · 23 notebooks de investigación

La columna **Código en GitHub** abre una copia del notebook con su código y texto originales, sin salidas de ejecución. Puedes leerla con acceso a este repositorio. Para **Kaggle** se necesita una cuenta autorizada por el propietario de los cuadernos privados.

[Perfil de Kaggle de Alex Lopinta Soel](https://www.kaggle.com/alexlopintasoel/code) · [Fuente de ETID-v2](https://data.mendeley.com/datasets/bndsgcspbx/2) · [Ficha y particiones](../docs/ETID_v2.txt)

| N.º | Código en GitHub | Original privado |
|---|---|---|
| 00 | [Análisis exploratorio de ETID-v2](00_Analisis_Exploratorio_ETID_v2.ipynb) | [Kaggle](https://www.kaggle.com/code/alexlopintasoel/00-analisis-exploratorio-etid-v2) |
| 01 | [Auditoría y detección de duplicados](01_Auditoria_Dataset_ETID_v2.ipynb) | [Kaggle](https://www.kaggle.com/code/alexlopintasoel/01-auditoria-dataset-etid-v2) |
| 02 | [Preparación de las particiones](02_Preparacion_Dataset_ETID_v2.ipynb) | [Kaggle](https://www.kaggle.com/code/alexlopintasoel/02-preparacion-dataset-etid-v2) |
| 03 | [CNN propia de referencia](03_CNN_Propia_Baseline.ipynb) | [Kaggle](https://www.kaggle.com/code/alexlopintasoel/ecoscan-ai-03-cnn-propia-baseline) |
| 04 | [Evaluación de la CNN propia](04_Evaluacion_CNN_Propia_E01.ipynb) | [Kaggle](https://www.kaggle.com/code/alexlopintasoel/04-evaluacion-cnn-propia-e01) |
| 05 | [Optimización del preprocesamiento](05_Optimizacion_Pipeline_ETID_v2.ipynb) | [Kaggle](https://www.kaggle.com/code/alexlopintasoel/05-optimizacion-pipeline-etid-v2) |
| 06 | [VGG16 con transferencia de aprendizaje](06_E02_VGG16_Transfer_Learning.ipynb) | [Kaggle](https://www.kaggle.com/code/alexlopintasoel/06-e02-vgg16-transfer-learning) |
| 07 | [MobileNetV2 con transferencia de aprendizaje](07_E03_MobileNetV2_Transfer_Learning.ipynb) | [Kaggle](https://www.kaggle.com/code/alexlopintasoel/07-e03-mobilenetv2-transfer-learning) |
| 08 | [EfficientNetB0 con transferencia de aprendizaje](08_E04_EfficientNetB0_Transfer_Learning.ipynb) | [Kaggle](https://www.kaggle.com/code/alexlopintasoel/08-e04-efficientnetb0-transfer-learning) |
| 09 | [ConvNeXtTiny con transferencia de aprendizaje](09_E05_ConvNeXtTiny_Transfer_Learning.ipynb) | [Kaggle](https://www.kaggle.com/code/alexlopintasoel/09-e05-convnexttiny-transfer-learning) |
| 10 | [CNN propia con el procesamiento optimizado](10_CNN_E01_R1.ipynb) | [Kaggle](https://www.kaggle.com/code/alexlopintasoel/cnn-e01-r1) |
| 11 | [Medición de eficiencia en CPU](11_Benchmark_Eficiencia_CPU.ipynb) | [Kaggle](https://www.kaggle.com/code/alexlopintasoel/11-benchmark-eficiencia-cpu) |
| 12 | [Ponderación de clases](12_E06_Class_Weights_MobileNetV2.ipynb) | [Kaggle](https://www.kaggle.com/code/alexlopintasoel/12-e06-class-weights-mobilenetv2) |
| 13 | [Sobremuestreo](13_E07_Oversampling_MobileNetV2.ipynb) | [Kaggle](https://www.kaggle.com/code/alexlopintasoel/13-e07-oversampling-mobilenetv2) |
| 14 | [Focal loss](14_E08_Focal_Loss_MobileNetV2_R1.ipynb) | [Kaggle](https://www.kaggle.com/code/alexlopintasoel/14-e08-focal-loss-mobilenetv2) |
| 15 | [Aumento de datos dirigido](15_E09_Directed_Augmentation_MobileNetV2.ipynb) | [Kaggle](https://www.kaggle.com/code/alexlopintasoel/15-e09-directed-augmentation-mobilenetv2) |
| 16 | [Sobremuestreo y aumento dirigido](16_E10_Combined_MobileNetV2.ipynb) | [Kaggle](https://www.kaggle.com/code/alexlopintasoel/16-e10-combined-mobilenetv2) |
| 17 | [Ajuste fino de MobileNetV2](17_E11_Fine_Tuning_MobileNetV2.ipynb) | [Kaggle](https://www.kaggle.com/code/alexlopintasoel/fine-tuning-por-replantear-evaluaci-n-estad-stica) |
| 18 | [Ajuste fino de EfficientNetB0](18_E12_Fine_Tuning_EfficientNetB0.ipynb) | [Kaggle](https://www.kaggle.com/code/alexlopintasoel/18-e12-fine-tuning-efficientnetb0) |
| 19 | [Evaluación estadística y Grad-CAM](19_Evaluacion_Estadistica_GradCAM_EcoScan_AI.ipynb) | [Kaggle](https://www.kaggle.com/code/alexlopintasoel/19-evaluacion-estadistica-gradcam-ecoscan-ai) |
| 20 | [Evaluación final en el conjunto de prueba](20_Evaluacion_Final_Test_EcoScan_AI.ipynb) | [Kaggle](https://www.kaggle.com/code/alexlopintasoel/20-evaluacion-final-test-ecoscan-ai) |
| 21 | [Validación externa piloto R2](21_Validacion_Externa_EcoScan_AI_R2.ipynb) | [Kaggle](https://www.kaggle.com/code/alexlopintasoel/21-validacion-externa-ecoscan-ai-r2) |
| 22 | [Exportación de los dos modelos](22_Exportar_Modelos_EcoScan_AI.ipynb) | [Kaggle](https://www.kaggle.com/code/alexlopintasoel/22-exportar-modelos-ecoscan-ai) |

## Cómo reproducir los experimentos

1. Obtén ETID-v2 de Mendeley Data. Conserva las carpetas de las 23 categorías dentro de `ETID_v2`. La copia de trabajo se alojó en [Kaggle con acceso privado](https://www.kaggle.com/datasets/alexlopintasoel/e-tadweer-image-dataset-v2-ecoscan-ai-raw).
2. Adapta las rutas `/kaggle/input/` a tu entorno. Usa el 00 para explorar las imágenes y el 01 para obtener `inventario_final_auditado.csv`. El 02 usa ese inventario para producir `EcoScan_AI_Dataset_Preparado.zip` con los CSV de las particiones y el mapa de categorías. Comprueba sus huellas frente al [manifiesto original](../models/manifest_cache_original.json).
3. Cada experimento requiere las entradas indicadas en su notebook, incluidas las salidas de pasos previos. El 05 prepara los datos para los experimentos posteriores. El 17 y el 18 ajustan las dos redes elegidas para la aplicación. El 19 evalúa los modelos y el 20 usa la partición de prueba.
4. El 21 requiere fotografías privadas adicionales del piloto R2. El 22 utiliza las salidas de los notebooks 02, 05, 17, 18 y 21. Para probar la aplicación con los pesos ya entrenados puedes descargar el [paquete de código y modelos de la versión 1.0.2](https://github.com/Alexls11/EcoScan-AI/releases/download/v1.0.2/EcoScan_AI_Codigo_Fuente_1.0.2.zip).

El notebook 10 se llama `CNN_E01_R1` en Kaggle. El 17 aparece allí como «Fine-tuning Por replantear Evaluación estadística». Los enlaces se basan en los nombres de exportación, las rutas de los experimentos y los títulos disponibles. Si un enlace privado ha cambiado, busca el título en la cuenta de Kaggle con acceso.
