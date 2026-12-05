import pandas as pd
import plotly.express as px
import streamlit as st

from comun import COLORES, cargar_datos, cargar_modelo, formulario_cliente, grafico_exploracion

st.set_page_config(page_title="AndesRetail · Tablero comercial", page_icon="🛍️", layout="wide")

preprocesador, kmeans, config = cargar_modelo()
clientes, perfiles = cargar_datos()
orden = config["orden"]

# ---------------------------------------------------------------------------
# Panel lateral de filtros globales
with st.sidebar:
    st.header("🎛️ Filtros globales")
    st.caption("Se aplican a las pestañas de resumen y de exploración visual.")
    f_seg = st.multiselect("Segmento / Clúster", orden, default=orden)
    f_pais = st.multiselect("País", sorted(clientes["Pais"].unique()), default=sorted(clientes["Pais"].unique()))
    f_cat = st.multiselect("Categoría favorita", sorted(clientes["Categoria_Favorita"].unique()),
                           default=sorted(clientes["Categoria_Favorita"].unique()))
    f_canal = st.multiselect("Canal principal", sorted(clientes["Canal_Principal"].unique()),
                             default=sorted(clientes["Canal_Principal"].unique()))
    g_min, g_max = float(clientes["Gasto_Total_USD"].min()), float(clientes["Gasto_Total_USD"].max())
    f_gasto = st.slider("Gasto total (USD)", g_min, g_max, (g_min, g_max), step=10.0)
    r_min, r_max = int(clientes["Recencia_Dias"].min()), int(clientes["Recencia_Dias"].max())
    f_rec = st.slider("Recencia (días)", r_min, r_max, (r_min, r_max))

    filtrados = clientes[
        clientes["Segmento"].isin(f_seg) & clientes["Pais"].isin(f_pais)
        & clientes["Categoria_Favorita"].isin(f_cat) & clientes["Canal_Principal"].isin(f_canal)
        & clientes["Gasto_Total_USD"].between(*f_gasto) & clientes["Recencia_Dias"].between(*f_rec)
    ]
    st.download_button("⬇️ Descargar base filtrada (CSV)", filtrados.to_csv(index=False).encode("utf-8"),
                       "andes_clientes_filtrados.csv", "text/csv", width="stretch")
    st.caption(f"{len(filtrados):,} de {len(clientes):,} clientes")

# ---------------------------------------------------------------------------
st.markdown(
    "<div style='background:linear-gradient(120deg,#0f2b3d,#16655c);padding:26px 30px;border-radius:14px;color:white'>"
    "<div style='font-size:2rem;font-weight:800'>🛍️ AndesRetail: inteligencia comercial y segmentación de clientes</div>"
    "<div style='font-size:1.02rem;opacity:0.9;margin-top:6px'>Segmentación con K-means (k = 4) sobre la recencia y el "
    "gasto de 1.196 clientes de Colombia, México, Chile, Perú y Argentina, con una estrategia de retención para cada "
    "segmento y clasificación de clientes nuevos en tiempo real.</div></div>",
    unsafe_allow_html=True)
st.write("")

tab_resumen, tab_explorar, tab_simulador, tab_metodo = st.tabs(
    ["📊 1. Resumen ejecutivo y KPIs", "🔍 2. Exploración visual de clústeres",
     "🎯 3. Simulador de nuevos clientes", "🧪 4. Metodología"]
)

# ---------------------------------------------------------------------------
with tab_resumen:
    if filtrados.empty:
        st.warning("Ningún cliente cumple los filtros. Amplía la selección en el panel lateral.")
    else:
        k1, k2, k3, k4, k5 = st.columns(5)
        k1.metric("Clientes seleccionados", f"{len(filtrados):,}",
                  f"{len(filtrados) / len(clientes):.1%} de la cartera", delta_color="off")
        gp, gg = filtrados["Gasto_Total_USD"].mean(), clientes["Gasto_Total_USD"].mean()
        k2.metric("Gasto promedio (USD)", f"${gp:,.2f}", f"{gp - gg:+,.2f} vs. global")
        rp, rg = filtrados["Recencia_Dias"].mean(), clientes["Recencia_Dias"].mean()
        k3.metric("Recencia media (días)", f"{rp:.1f} días", f"{rp - rg:+.1f} d vs. global", delta_color="inverse")
        sp, sg = filtrados["Puntaje_Satisfaccion"].mean(), clientes["Puntaje_Satisfaccion"].mean()
        k4.metric("Satisfacción promedio", f"{sp:.2f} / 5", f"{sp - sg:+.2f} vs. global")
        ing = filtrados["Gasto_Total_USD"].sum()
        k5.metric("Ingresos acumulados", f"${ing:,.0f}",
                  f"{ing / clientes['Gasto_Total_USD'].sum():.1%} del total", delta_color="off")

        st.subheader("📋 Tabla comparativa por segmento y estrategia comercial")
        g = filtrados.groupby("Segmento")
        tabla = pd.DataFrame({
            "Clientes": g.size(),
            "% clientes": g.size() / len(filtrados) * 100,
            "% ingresos": g["Gasto_Total_USD"].sum() / ing * 100,
            "Gasto prom. (USD)": g["Gasto_Total_USD"].mean(),
            "Frecuencia": g["Frecuencia_Compras"].mean(),
            "Recencia (días)": g["Recencia_Dias"].mean(),
            "Antigüedad (meses)": g["Antiguedad_Meses"].mean(),
            "Satisfacción": g["Puntaje_Satisfaccion"].mean(),
        }).reindex([s for s in orden if s in g.groups])
        tabla = tabla.join(perfiles.set_index("Segmento")[["Descripcion", "Oferta"]])
        tabla = tabla.rename(columns={"Descripcion": "Descripción del perfil", "Oferta": "Oferta comercial"})
        st.dataframe(
            tabla, width="stretch",
            column_config={
                "% clientes": st.column_config.NumberColumn(format="%.1f%%"),
                "% ingresos": st.column_config.NumberColumn(format="%.1f%%"),
                "Gasto prom. (USD)": st.column_config.NumberColumn(format="dollar"),
                "Frecuencia": st.column_config.NumberColumn(format="%.1f"),
                "Recencia (días)": st.column_config.NumberColumn(format="%.1f"),
                "Antigüedad (meses)": st.column_config.NumberColumn(format="%.1f"),
                "Satisfacción": st.column_config.NumberColumn(format="%.2f"),
                "Descripción del perfil": st.column_config.TextColumn(width="large"),
                "Oferta comercial": st.column_config.TextColumn(width="large"),
            })

        st.subheader("🌎 Composición de la cartera y participación de valor")
        c1, c2 = st.columns([1.6, 1])
        with c1:
            dimension = st.radio("Ver composición por", ["Pais", "Categoria_Favorita", "Canal_Principal"],
                                 format_func={"Pais": "País", "Categoria_Favorita": "Categoría favorita",
                                              "Canal_Principal": "Canal principal"}.get, horizontal=True)
            comp = filtrados.groupby([dimension, "Segmento"]).size().reset_index(name="Clientes")
            fig = px.bar(comp, x=dimension, y="Clientes", color="Segmento", color_discrete_map=COLORES,
                         category_orders={"Segmento": orden}, height=420, text_auto=True)
            fig.update_layout(margin=dict(l=10, r=10, t=20, b=10), xaxis_title=None)
            st.plotly_chart(fig, width="stretch")
        with c2:
            valor = filtrados.groupby("Segmento")["Gasto_Total_USD"].sum().reindex(orden).dropna().reset_index()
            fig = px.pie(valor, names="Segmento", values="Gasto_Total_USD", hole=0.55, color="Segmento",
                         color_discrete_map=COLORES, height=420, title="Participación en los ingresos")
            fig.update_layout(margin=dict(l=10, r=10, t=50, b=10), legend=dict(orientation="h"))
            st.plotly_chart(fig, width="stretch")

# ---------------------------------------------------------------------------
with tab_explorar:
    if filtrados.empty:
        st.warning("Ningún cliente cumple los filtros.")
    else:
        grafico_exploracion(filtrados, orden, "tablero")

# ---------------------------------------------------------------------------
with tab_simulador:
    st.write("Captura los datos de un cliente nuevo. La aplicación les aplica el mismo preprocesador serializado "
             "del entrenamiento (imputación y Yeo-Johnson), predice el segmento con el K-means serializado y muestra "
             "su perfil y la oferta recomendada.")
    formulario_cliente(preprocesador, kmeans, config, perfiles, clientes)

# ---------------------------------------------------------------------------
with tab_metodo:
    st.subheader("Cómo se construyó la segmentación")
    st.markdown("""
1. **Limpieza.** Se quitaron 11 filas repetidas y 5 registros imposibles (gasto negativo, recencia negativa,
   recencia de 999 días y dos gastos con ticket de miles de dólares por pedido). Quedaron 1.196 clientes.
2. **Separación 70/30** antes de aprender cualquier cosa de los datos.
3. **Variables.** Frecuencia, gasto y antigüedad están muy relacionadas (0,87 a 0,94), así que se dejó solo el gasto.
   Artículos, descuento y satisfacción empeoraban los grupos (silueta de 0,52 a 0,24), así que quedaron para
   describir los segmentos junto con país, categoría y canal.
4. **Preprocesador:** imputación con la mediana y Yeo-Johnson, ajustados con el entrenamiento.
5. **Búsqueda de hiperparámetros:** 432 combinaciones de k (2 a 10), init, n_init, algorithm, max_iter y
   transformación, con validación cruzada de 5 pliegues.
6. **Diagnóstico:** k = 2 y 3 subajustan (falta llegar al codo); k ≥ 5 sobreajusta (aparece un grupo de 3 % y
   baja la estabilidad); k = 4 es el único con ajuste adecuado.
""")
    m = config["metricas_prueba"]
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Silueta en prueba", f"{m['Silueta']:.3f}", "entrenamiento 0,519", delta_color="off")
    c2.metric("Varianza explicada en prueba", f"{m['Varianza explicada']:.1%}", "entrenamiento 80,9 %",
              delta_color="off")
    c3.metric("Davies-Bouldin en prueba", f"{m['Davies-Bouldin']:.3f}", "entrenamiento 0,654", delta_color="off")
    c4.metric("Coincidencia con un modelo nuevo (ARI)", "0,93", "entrenado solo con la prueba", delta_color="off")
    st.caption("Las métricas casi no cambian entre entrenamiento y prueba, así que los segmentos se mantienen con "
               "clientes que el modelo no vio.")

    st.subheader("Centroides en unidades originales")
    centros = pd.DataFrame(preprocesador.named_steps["transformar"].inverse_transform(kmeans.cluster_centers_),
                           columns=["Recencia (días)", "Gasto total (USD)"])
    centros.index = [config["nombres"][i] for i in range(len(centros))]
    st.dataframe(centros.loc[orden].round(1), width="stretch")
