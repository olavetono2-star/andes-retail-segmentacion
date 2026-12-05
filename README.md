# AndesRetail: segmentación de clientes con K-means

Proyecto de segmentación de clientes para AndesRetail (comercio electrónico en Colombia, México, Chile, Perú y Argentina). Los clientes se agrupan con K-means usando sus 10 variables (7 numéricas y 3 categóricas) y los resultados se despliegan en dos aplicaciones de Streamlit.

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
| `Segmentacion_AndesRetail.ipynb` | Notebook ejecutado en Colab con todo el procedimiento ([abrir en Colab](https://colab.research.google.com/drive/1jIcpVW6RY5f14XZfdpZuGZccl1drzHjn)) |
| `andes_retail_clientes.csv` | Datos originales (1.212 registros) |
| `preprocesador_andes.joblib` | Numéricas: mediana y Yeo-Johnson. Categóricas: "No registrado" y one-hot. Ajustado con el 70 % de entrenamiento (el "scaler") |
| `kmeans_andes.joblib` | Modelo K-means entrenado (k = 4) |
| `configuracion_andes.joblib` | Variables que espera el modelo, nombre de cada clúster, métricas y PCA para graficar |
| `clientes_segmentados.csv` | Base limpia (1.196 clientes) con su clúster y segmento |
| `perfiles_segmentos.csv` | Descripción y oferta comercial de cada segmento |
| `comun.py` | Funciones que comparten las dos aplicaciones |
| `requirements.txt` | Librerías con las versiones exactas con las que se entrenó el modelo |

## Segmentos

| Segmento | Clientes | % de ingresos | Estrategia |
|---|---|---|---|
| Campeones VIP | 238 | 58,9 % | Programa VIP y retención |
| Leales activos | 369 | 24,2 % | Fidelización por niveles y venta cruzada |
| Nuevos / Prometedores | 299 | 3,3 % | Incentivo de segunda y tercera compra |
| En riesgo / Inactivos | 290 | 13,6 % | Campaña de reactivación |

## Correr en el computador

```
pip install -r requirements.txt
streamlit run app.py
streamlit run app_clusters.py
```
