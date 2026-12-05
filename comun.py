"""Funciones compartidas por las dos aplicaciones de AndesRetail."""
import joblib
import numpy as np
import pandas as pd
import plotly.express as px
import streamlit as st

COLORES = {
    "Campeones VIP": "#d4a017",
    "Leales activos": "#2e8b57",
    "Nuevos / Prometedores": "#3a7bd5",
    "En riesgo / Inactivos": "#c0392b",
}

VARIABLES = {
    "Recencia_Dias": "Recencia (días)",
    "Frecuencia_Compras": "Frecuencia (pedidos)",
    "Gasto_Total_USD": "Gasto total (USD)",
    "Antiguedad_Meses": "Antigüedad (meses)",
    "Articulos_Por_Orden": "Artículos por orden",
    "Descuento_Promedio_Pct": "Descuento promedio (%)",
    "Puntaje_Satisfaccion": "Satisfacción (1 a 5)",
}

EJES = {**VARIABLES, "Componente_1": "Componente principal 1", "Componente_2": "Componente principal 2",
        "Componente_3": "Componente principal 3"}

PAISES = ["Colombia", "México", "Chile", "Perú", "Argentina"]
CATEGORIAS = ["Tecnología", "Hogar y Decoración", "Moda y Accesorios", "Deportes", "Salud y Belleza"]
CANALES = ["App Móvil", "Web Desktop", "Social Commerce"]


@st.cache_resource
def cargar_modelo():
    preprocesador = joblib.load("preprocesador_andes.joblib")
    kmeans = joblib.load("kmeans_andes.joblib")
    config = joblib.load("configuracion_andes.joblib")
    return preprocesador, kmeans, config


@st.cache_data
def cargar_datos():
    clientes = pd.read_csv("clientes_segmentados.csv")
    perfiles = pd.read_csv("perfiles_segmentos.csv")
    return clientes, perfiles


def clasificar(cliente, preprocesador, kmeans, config):
    """Aplica el mismo preprocesador del entrenamiento y devuelve el segmento y la distancia a cada centroide."""
    X = preprocesador.transform(cliente[config["columnas"]])
    grupo = int(kmeans.predict(X)[0])
    distancias = np.linalg.norm(kmeans.cluster_centers_ - X, axis=1)
    distancias = pd.Series(distancias, index=[config["nombres"][i] for i in range(len(distancias))])
    return config["nombres"][grupo], distancias.loc[config["orden"]], X


def grafico_exploracion(datos, orden, clave):
    """Dispersión interactiva 2D o 3D con ejes elegidos por el usuario y color por segmento."""
    opciones = list(EJES)
    c1, c2, c3, c4 = st.columns([1, 2, 2, 2])
    modo = c1.radio("Vista", ["2D", "3D"], horizontal=True, key=f"modo_{clave}")
    eje_x = c2.selectbox("Eje X", opciones, index=0, format_func=EJES.get, key=f"x_{clave}")
    eje_y = c3.selectbox("Eje Y", opciones, index=2, format_func=EJES.get, key=f"y_{clave}")
    eje_z = c4.selectbox("Eje Z", opciones, index=1, format_func=EJES.get, key=f"z_{clave}",
                         disabled=(modo == "2D"))
    log_y = st.checkbox("Escala logarítmica para el gasto", value=True, key=f"log_{clave}")

    comunes = dict(color="Segmento", category_orders={"Segmento": orden}, color_discrete_map=COLORES,
                   hover_data=["CustomerID", "Pais", "Canal_Principal", "Categoria_Favorita"],
                   labels=EJES, opacity=0.75)
    if modo == "2D":
        fig = px.scatter(datos, x=eje_x, y=eje_y, **comunes, height=560)
        if log_y and eje_y == "Gasto_Total_USD":
            fig.update_yaxes(type="log")
        if log_y and eje_x == "Gasto_Total_USD":
            fig.update_xaxes(type="log")
        fig.update_traces(marker=dict(size=7))
    else:
        fig = px.scatter_3d(datos, x=eje_x, y=eje_y, z=eje_z, **comunes, height=650)
        fig.update_traces(marker=dict(size=3))
    fig.update_layout(legend_title_text="Segmento", margin=dict(l=10, r=10, t=30, b=10))
    st.plotly_chart(fig, width="stretch")
    st.caption(f"{len(datos):,} clientes. Pasa el mouse sobre un punto para ver el cliente; en 3D se puede girar. "
               "El modelo agrupa con las 10 variables a la vez, así que dos variables sueltas no muestran toda la "
               "separación. Los componentes principales resumen las 21 columnas que ve K-means.")


def formulario_cliente(preprocesador, kmeans, config, perfiles, clientes):
    """st.form para un cliente nuevo: lo transforma, predice su segmento y muestra perfil y oferta."""
    with st.form("cliente_nuevo"):
        st.markdown("**Datos del cliente**")
        c1, c2, c3 = st.columns(3)
        pais = c1.selectbox("País", PAISES)
        categoria = c2.selectbox("Categoría favorita", CATEGORIAS)
        canal = c3.selectbox("Canal principal", CANALES)
        c1, c2, c3 = st.columns(3)
        antiguedad = c1.number_input("Antigüedad (meses)", 1, 120, 12)
        recencia = c2.number_input("Recencia: días desde la última compra", 0, 1000, 30)
        frecuencia = c3.number_input("Frecuencia: número de pedidos", 1, 200, 6)
        c1, c2, c3, c4 = st.columns(4)
        gasto = c1.number_input("Gasto total (USD)", 1.0, 50000.0, 600.0, step=50.0)
        articulos = c2.number_input("Artículos por orden", 1.0, 20.0, 2.5, step=0.1)
        descuento = c3.number_input("Descuento promedio (%)", 0.0, 100.0, 12.0, step=0.5)
        satisfaccion = c4.slider("Satisfacción", 1.0, 5.0, 4.0, step=0.1)
        enviado = st.form_submit_button("Clasificar cliente", type="primary")

    if not enviado:
        st.info("Llena los datos y presiona **Clasificar cliente**.")
        return

    # Las mismas reglas del negocio que se usaron para limpiar la base de entrenamiento
    if recencia > antiguedad * 31:
        st.warning("La recencia es mayor que la antigüedad: el cliente no puede haber comprado antes de registrarse. "
                   "Revisa los datos (en el entrenamiento esos registros se eliminaron).")
    if gasto / frecuencia > 1000:
        st.warning(f"El gasto por pedido sería de {gasto / frecuencia:,.0f} USD, cuando casi todos los clientes están "
                   "entre 16 y 200 USD. Revisa el gasto o el número de pedidos (en el entrenamiento esos registros "
                   "se eliminaron por ser errores de digitación).")
    cliente = pd.DataFrame([{
        "Pais": pais, "Categoria_Favorita": categoria, "Canal_Principal": canal,
        "Antiguedad_Meses": antiguedad, "Recencia_Dias": recencia, "Frecuencia_Compras": frecuencia,
        "Gasto_Total_USD": gasto, "Articulos_Por_Orden": articulos,
        "Descuento_Promedio_Pct": descuento, "Puntaje_Satisfaccion": satisfaccion,
    }])
    segmento, distancias, X_cliente = clasificar(cliente, preprocesador, kmeans, config)
    fila = perfiles.set_index("Segmento").loc[segmento]

    st.markdown(
        f"<div style='border-left:8px solid {COLORES.get(segmento, '#555')};padding:12px 18px;"
        f"background:rgba(0,0,0,0.03);border-radius:6px'>"
        f"<div style='font-size:0.9rem;opacity:0.7'>Segmento asignado</div>"
        f"<div style='font-size:1.8rem;font-weight:700;color:{COLORES.get(segmento, '#333')}'>{segmento}</div></div>",
        unsafe_allow_html=True)
    a, b = st.columns(2)
    a.markdown(f"**Perfil del segmento**\n\n{fila['Descripcion']}")
    b.markdown(f"**Oferta comercial recomendada**\n\n{fila['Oferta']}")

    c1, c2 = st.columns([1.3, 1])
    with c1:
        punto = config["pca"].transform(X_cliente)[0]
        fig = px.scatter(clientes, x="Componente_1", y="Componente_2", color="Segmento",
                         category_orders={"Segmento": config["orden"]}, color_discrete_map=COLORES,
                         opacity=0.35, labels=EJES, height=380)
        fig.add_scatter(x=[punto[0]], y=[punto[1]], mode="markers", name="Cliente nuevo",
                        marker=dict(symbol="star", size=20, color="black"))
        fig.update_layout(margin=dict(l=10, r=10, t=30, b=10), title="El cliente frente a la cartera")
        st.plotly_chart(fig, width="stretch")
    with c2:
        st.markdown("**Distancia a cada centroide** (en el espacio transformado; gana la menor)")
        st.dataframe(distancias.round(2).rename("Distancia").to_frame(), width="stretch")
        st.caption("El modelo usa los 10 datos: las 7 numéricas con el mismo Yeo-Johnson del entrenamiento y "
                   "país, categoría y canal en one-hot. El mapa muestra las dos primeras componentes principales.")

    st.markdown(f"**El cliente frente al promedio de {segmento}**")
    columnas = list(VARIABLES)
    promedio = clientes.loc[clientes["Segmento"] == segmento, columnas].mean()
    comparacion = pd.DataFrame({"Cliente nuevo": cliente[columnas].iloc[0].astype(float),
                                f"Promedio de {segmento}": promedio})
    comparacion.index = [VARIABLES[c] for c in columnas]
    st.dataframe(comparacion.round(1), width="stretch")
