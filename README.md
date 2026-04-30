# Proyecto VirusTotal Android

## Descripción

Este proyecto realiza un análisis de ingeniería y ciencia de datos sobre un dataset de VirusTotal compuesto por muestras Android en formato JSON.

El objetivo principal es construir un pipeline completo que permita:

1. Cargar los ficheros JSON originales en MongoDB.
2. Transformar y normalizar los datos mediante agregaciones.
3. Calcular una métrica de riesgo basada en el consenso de detección entre motores antivirus.
4. Analizar los resultados en Python mediante pandas y matplotlib.
5. Exportar gráficas y ficheros CSV con los resultados obtenidos.

El proyecto combina una primera fase de ingeniería de datos en MongoDB con una segunda fase de análisis exploratorio y visualización en Python.

---

## Estructura del proyecto

```text
proyecto_virustotal/
│
├── data/
│   └── VTAndroid/
│       └── ficheros JSON originales
│
├── scripts/
│   ├── 01_cargar_raw_mongodb.py
│   └── 02_crear_colecciones_mongodb.py
│
├── notebooks/
│   └── 01_analisis_virustotal.ipynb / 01_analisis_virustotal.pdf
│
├── outputs/
│   ├── figures/
│   └── csv/
│
├── docs/
│   └── informe_proyecto.docx / informe_proyecto.pdf
│
├── requirements.txt
├── .env.example
├── .env
└── README.md
```

Dataset

El dataset está formado por ficheros JSON individuales, donde cada fichero representa una muestra Android analizada por VirusTotal.

Cada documento contiene información como:

hashes identificativos de la muestra;
fecha de primera detección;
información de envío;
número total de motores antivirus;
número de positivos;
resultados individuales por motor antivirus.

El campo más relevante para el análisis es scans, que contiene los resultados de cada antivirus en una estructura anidada.

Requisitos

Para ejecutar el proyecto es necesario tener instalado Python y las siguientes librerías:

pip install -r requirements.txt

El fichero requirements.txt incluye las dependencias principales:

pymongo
pandas
matplotlib
python-dotenv
jupyter
Configuración de MongoDB

El proyecto utiliza MongoDB Atlas como base de datos.

Para evitar incluir credenciales directamente en el código, se utiliza un fichero .env.

Debe crearse un archivo .env en la raíz del proyecto con el siguiente formato:

MONGO_URI=mongodb+srv://USUARIO:PASSWORD@cluster.mongodb.net/
MONGO_DB=VirusTotal

También se incluye un archivo .env.example como plantilla.

Ejecución del proyecto
1. Cargar los JSON originales en MongoDB

Desde la raíz del proyecto, ejecutar:

python scripts/01_cargar_raw_mongodb.py

Este script lee los ficheros JSON almacenados en:

data/VTAndroid/

y los inserta en la colección:

vt_raw

La colección vt_raw conserva los documentos originales del dataset.

2. Crear las colecciones analíticas

Después de cargar los datos crudos, ejecutar:

python scripts/02_crear_colecciones_mongodb.py

Este script genera varias colecciones derivadas mediante pipelines de agregación en MongoDB:

Colección	Descripción
vt_raw	Documentos JSON originales
vt_samples	Metadatos principales por muestra
vt_scans	Resultados normalizados por muestra y antivirus
vt_risk	Cálculo del score de riesgo por muestra
vt_risk_enriched	Score de riesgo combinado con metadatos
Métrica de riesgo

Para cada muestra se calcula una métrica denominada risk_score:

risk_score = detected_av / total_av

donde:

detected_av es el número de motores antivirus que detectan la muestra;
total_av es el número total de motores antivirus que la analizaron.

A partir de esta métrica se asignan niveles de riesgo:

Riesgo bajo  → risk_score < 0.25
Riesgo medio → 0.25 <= risk_score < 0.35
Riesgo alto  → risk_score >= 0.35

Estos umbrales se han definido de forma adaptada a la distribución del dataset.

Análisis en Python

El análisis final se realiza en el notebook:

notebooks/01_analisis_virustotal.ipynb

En este notebook se cargan las colecciones generadas en MongoDB y se realizan:

análisis exploratorio de los datos;
distribución del risk_score;
análisis por niveles de riesgo;
reclasificación por percentiles;
análisis de motores antivirus;
análisis de etiquetas o familias de malware;
análisis descriptivo por país de envío;
validación entre positives / total y risk_score.
Resultados generados

El notebook exporta las gráficas en:

outputs/figures/

y los resultados tabulares en:

outputs/csv/

Entre los ficheros CSV generados se encuentran:

vt_risk_enriched_analisis.csv
risk_country_summary.csv
top_antivirus.csv
top_malware_results.csv
Consultas en MongoDB Compass

Además del análisis en Python, se han realizado consultas de agregación en MongoDB Compass para explorar y validar los datos.

Algunos pipelines guardados son:

| Colección          | Pipeline                                 |
| ------------------ | ---------------------------------------- |
| `vt_risk`          | `risk_level_distribution`                |
| `vt_risk_enriched` | `top10_most_risk`                        |
| `vt_risk_enriched` | `most_mean-risked_countries`             |
| `vt_risk_enriched` | `original_positives_vs_calculated_score` |
| `vt_scans`         | `most_detecting_antivirus`               |
| `vt_scans`         | `most_frequent_malware_families`         |

Estas consultas permiten comprobar directamente en MongoDB la distribución de niveles de riesgo, los motores antivirus con más detecciones, las muestras más riesgosas y las etiquetas de malware más frecuentes.

Documentación

El informe final del proyecto se encuentra en:

docs/

En él se describe el dataset, el pipeline de datos, las transformaciones realizadas, las consultas en MongoDB, el análisis en Python y la discusión de resultados.

Conclusión

Este proyecto muestra cómo un dataset semiestructurado en formato JSON puede transformarse en un conjunto analítico mediante MongoDB y Python.

El uso de MongoDB permite almacenar y transformar los documentos originales, mientras que Python facilita el análisis exploratorio y la generación de visualizaciones.

El resultado final es un flujo completo de ingeniería y ciencia de datos aplicado a muestras Android de VirusTotal.

## Autor
Luis Morales Bruque

Proyecto desarrollado para la asignatura Ingeniería y Ciencia de Datos II.
