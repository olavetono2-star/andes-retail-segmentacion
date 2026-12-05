# AndesRetail: segmentación de clientes con K-means

Proyecto de segmentación de clientes para AndesRetail (comercio electrónico en Colombia, México, Chile, Perú y Argentina). Los clientes se agrupan con K-means y los resultados se despliegan en dos aplicaciones de Streamlit.

## Aplicaciones

- Tablero (Fase 3): https://andes-retail-tablero.streamlit.app
- Clústeres y clasificación (Fase 2): https://andes-retail-clusters.streamlit.app

| Archivo | Fase | Qué hace |
|---|---|---|
| `app_clusters.py` | Fase 2 | Exploración visual de los clústeres (Plotly 2D o 3D con ejes a elegir) y clasificación de clientes nuevos con `st.form` |
| `app.py` | Fase 3 | Tablero con filtros globales, KPIs, tabla comparativa por segmento con su oferta, composición de la cartera, exploración visual, simulador y metodología |

## Archivos

| Archivo | Qué es |
|---|---|
| `Segmentacion_AndesRetail.ipynb` | Notebook ejecutado en Colab con todo el procedimiento ([abrir en Colab](https://colab.research.google.com/drive/15ru2aM5kgjyokLpO8wNnOODWAJpLVhCt)) |
| `andes_retail_clientes.csv` | Datos originales (1.212 registros) |
| `preprocesador_andes.joblib` | Imputación con la mediana y transformación Yeo-Johnson (el "scaler"), ajustados con el 70 % de entrenamiento |
| `kmeans_andes.joblib` | Modelo K-means entrenado (k = 4) |
| `configuracion_andes.joblib` | Variables que espera el modelo y nombre de cada clúster |
| `clientes_segmentados.csv` | Base limpia (1.196 clientes) con su clúster y segmento |
| `perfiles_segmentos.csv` | Descripción y oferta comercial de cada segmento |
| `comun.py` | Funciones que comparten las dos aplicaciones |
| `requirements.txt` | Librerías con las versiones exactas con las que se entrenó el modelo |

## Segmentos

| Segmento | Clientes | % de ingresos | Estrategia |
|---|---|---|---|
| Campeones VIP | 232 | 57,9 % | Programa VIP y retención |
| Leales activos | 370 | 24,9 % | Fidelización por niveles y venta cruzada |
| Nuevos / Prometedores | 292 | 3,0 % | Incentivo de segunda y tercera compra |
| En riesgo / Inactivos | 302 | 14,3 % | Campaña de reactivación |

## Correr en el computador

```
pip install -r requirements.txt
streamlit run app.py
streamlit run app_clusters.py
```
