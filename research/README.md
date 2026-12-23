# EcoScan AI — Evidencias de revisión mayor V9
Autor: Alex Yujans Lopinta Soel. Dataset ETID-v2: https://doi.org/10.17632/bndsgcspbx.2

Esta carpeta complementa el repositorio existente. Incluye notebooks originales, auditoría, particiones, configuraciones disponibles, predicciones, resultados, benchmark y análisis ampliado. No incluye imágenes originales del dataset ni checkpoints .keras (conservar los outputs originales de Kaggle). Revisar licencia del dataset y permisos antes de publicar. Los notebooks adicionales exactos de semillas 43/44 no estaban disponibles como .ipynb en los archivos suministrados; se incluyen sus outputs y configuraciones, pero deben añadirse los notebooks guardados de Kaggle para reproducibilidad completa. No se afirma que todos los experimentos sean reproducibles desde cero con esta carpeta sola.

## Recalcular estadística
Desde research: `python -m pip install -r requirements-analysis.txt`, `python estadistica/analisis.py`, `python estadistica/conjunto.py`. Los scripts se adaptaron para leer los CSV extraídos. Los resultados históricos se conservan; bootstrap 2000 réplicas, RNG 2027, modelos fijos, sin ajuste por multiplicidad. Test conserva semilla 42. No usar Test para selección.

## Hardware
Entrenamiento en Kaggle con acelerador T4; benchmark notebook 19 CPU Intel Xeon 2.20 GHz, cuatro procesadores lógicos, dos núcleos expuestos. RAM total histórica no registrada; RSS del proceso disponible en benchmark_final.csv. La selección T4 x2 no implica uso simultáneo de ambas GPU.

## Publicación
Subir research/ al repositorio existente. Revisar rutas, permisos, posibles datos sensibles y licencia antes del commit. MANIFEST_SHA256.txt registra integridad de los archivos incluidos, no de las imágenes originales. No incluye el manuscrito ni la respuesta privada al revisor.
