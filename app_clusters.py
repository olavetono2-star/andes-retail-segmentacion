import streamlit as st

from comun import cargar_datos, cargar_modelo, formulario_cliente, grafico_exploracion, COLORES

st.set_page_config(page_title="AndesRetail · Segmentos", page_icon="🛍️", layout="wide")

preprocesador, kmeans, config = cargar_modelo()
clientes, perfiles = cargar_datos()
orden = config["orden"]

st.title("🛍️ AndesRetail: segmentos de clientes")
st.write(
    f"Modelo K-means con **k = {config['k']}** entrenado con las 10 variables de los clientes: las 7 numéricas "
    "transformadas con Yeo-Johnson y país, categoría y canal en one-hot. Aquí se exploran los segmentos encontrados "
    "y se clasifica a un cliente nuevo."
)

tab_explorar, tab_clasificar, tab_perfiles = st.tabs(
    ["Exploración visual de los clústeres", "Clasificar un cliente nuevo", "Perfiles y ofertas"]
)

with tab_explorar:
    elegidos = st.multiselect("Segmentos a mostrar", orden, default=orden)
    grafico_exploracion(clientes[clientes["Segmento"].isin(elegidos)], orden, "fase2")

with tab_clasificar:
    formulario_cliente(preprocesador, kmeans, config, perfiles, clientes)

with tab_perfiles:
    for _, fila in perfiles.iterrows():
        n = (clientes["Segmento"] == fila["Segmento"]).sum()
        st.markdown(
            f"<h4 style='color:{COLORES.get(fila['Segmento'], '#333')};margin-bottom:0'>{fila['Segmento']}"
            f" <span style='font-size:0.9rem;color:gray'>({n} clientes)</span></h4>", unsafe_allow_html=True)
        st.markdown(f"{fila['Descripcion']}\n\n**Oferta:** {fila['Oferta']}")
