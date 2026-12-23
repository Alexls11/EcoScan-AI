# EcoScan AI — evidencias y cambios propuestos para V9

## 1 y 8. Partición agrupada (III.B)
El notebook 01 construye componentes conexas mediante Union-Find sobre pares candidatos pHash con distancia Hamming ≤4, después de eliminar 15 copias exactas SHA-256. Los 14 040 archivos forman 13 145 grupos: 12 760 unitarios y 385 relacionados, 30 multiclase; máximo 103 imágenes. Los pares no equivalen a duplicados confirmados. El notebook 02 construye una matriz grupo × categoría, permuta grupos 500 veces con semilla 42 y corta por acumulados de imágenes al 70% y 85%. Rechaza candidatos sin cobertura de alguna clase en algún subconjunto y minimiza la suma del error cuadrático relativo medio de conteos por clase y de tamaños globales. Se conservan grupos completos. Train 9828, Validation 2106, Test 2106. La Tabla IV de V8 ya contiene los 23 conteos. No garantiza independencia por objeto físico. Falta incorporar el inventario completo original al paquete público.

## 2 y 9. Ajuste fino (III.E, IV.C, resumen y conclusiones)
EfficientNetB0 se evaluó en semillas 42, 43 y 44. F1 macro medio original 96.2613%, congelado 96.1989%, FT 97.1275% (DE muestral 0.0156 pp); diferencias medias +0.8662 y +0.9286 pp. Las tres semillas mejoraron. No cambiar la selección histórica de Test (semilla 42). Actualizar Tabla XI y leyendas que dicen una semilla. Mantener Tabla XII como benchmark de semilla 42.

## 3 y 10. Estadística (III.E, IV.C–D)
Se calcularon 2000 réplicas bootstrap percentiles por grupos, emparejadas entre modelos, con RNG 2027. Se reportan seis métricas y diferencias por contraste en bootstrap_ampliado.csv. En Test los seis intervalos de diferencias incluyen cero. En Validation los tres contrastes FT vs congelado de F1 macro tienen intervalos positivos, condicionados a checkpoints fijos; no cuantifican incertidumbre de nuevos entrenamientos ni corrigen selección sobre Validation. Comparaciones exploratorias sin ajuste por multiplicidad. No sustituir silenciosamente los intervalos históricos de 1000 réplicas: identificar el análisis ampliado. Falta contraste conjunto de tres semillas y contraste FT vs original con predicciones originales de semilla 42.

## 4 y 11. Piloto (III.F, IV.D, discusión y conclusiones)
Muestra de conveniencia de 15 imágenes, cinco clases, tres por clase; 13 y 14 aciertos. No estima desempeño operativo ni generalización a nuevas fuentes; ausencia de coincidencias SHA-256 no demuestra independencia perceptual. No usar el piloto para selección.

## 5 y 12. Benchmark (III.E, IV.C)
Notebook 19: Intel Xeon CPU @ 2.20 GHz, cuatro CPU lógicas, dos núcleos expuestos, KVM, afinidad 0–3; TensorFlow 2.21.0, Keras 3.13.2, Python 3.13.18. Lote 1, 4 hilos intra y 1 inter, 69 imágenes, 10 calentamientos, tres rondas. Carga de modelo MobileNetV2 FT 1.6052 s y EfficientNetB0 FT 2.2020 s; inferencia mediana 29.26 y 46.07 ms respectivamente. No confundir con caché de datos ni con latencia web. RAM total no figura en entorno_cpu.txt; no inventarla.

## 6 y 13. Errores y Grad-CAM (IV.D y discusión)
Test: EfficientNetB0 69 errores, MobileNetV2 84; ambos confunden LED con Capacitor y Headphone con Mouse. Diode tiene el menor F1 en ambos. En nueve imágenes compartidas de Validation, Grad-CAM registra errores comunes Transistor→Capacitor, Smoke Detector→Resistor, Resistor→LED y Charger Adaptor→Headphone. Este último error tiene confianza 0.9709 y 0.9959, respectivamente, lo que ilustra que una puntuación alta no garantiza acierto. Los 18 mapas no son nulos; no son segmentaciones ni prueba causal. Falta inspección visual individual antes de atribuir regiones específicas.

## 7 y 14. Alcance
Clasificación visual de una categoría por imagen; no determina peligrosidad, composición química, estado de descarte ni tratamiento de residuos. Prototipo no validado operacionalmente.

## 15. Minoritarias
Criterio previo: menos de 200 imágenes originales. Pesos E06 = 9828/(23*n_train). Ver tabla pesos_minoritarias.csv. No confundir ponderación con remuestreo.

## 16. Reproducibilidad
Se dispone de notebooks, seis ZIP y código de análisis ampliado. Falta publicación efectiva, inventario de partición completo y verificación de licencias; no afirmar disponibilidad pública todavía.

## 17. Consistencia editorial
Actualizar resumen español/inglés, III.E, IV.C, Tabla XI, Fig. 6, discusión y conclusiones. Mantener Test histórico, separar porcentajes de pp y segundos de milisegundos. Falta editar el manuscrito y verificar páginas definitivas antes de cerrar la carta de respuesta.
