import streamlit as st
import calculos as c

st.set_page_config(page_title="Presupuesto Estudiantil ESPOCH", page_icon="💰", layout="wide")

if "matriz" not in st.session_state:
    st.session_state.matriz = c.crear_matriz()
matriz = st.session_state.matriz

st.title("💰 Presupuesto mensual del estudiante")
st.caption("Controla tus gastos por semana y categoría, y averigua si el dinero te alcanza.")

# ---------- Barra lateral ----------
with st.sidebar:
    st.header("⚙️ Configuración")
    presupuesto = st.number_input("Presupuesto del mes (USD)", min_value=0.0, value=200.0, step=10.0)
    semana_actual = st.selectbox("¿En qué semana estás?", range(1, c.SEMANAS + 1))

    st.header("➕ Registrar gasto")
    with st.form("form_gasto", clear_on_submit=True):
        semana = st.selectbox("Semana", range(1, c.SEMANAS + 1), index=semana_actual - 1)
        categoria = st.selectbox("Categoría", c.CATEGORIAS)
        monto = st.number_input("Monto (USD)", min_value=0.0, step=0.5)
        enviar = st.form_submit_button("Guardar gasto")
    if enviar:
        try:
            c.registrar_gasto(matriz, semana, categoria, monto)
            st.success("Gasto registrado ✅")
        except ValueError as e:
            st.error(str(e))

    st.header("💾 Tus datos")
    st.download_button("Descargar CSV", c.a_csv(matriz), "mis_gastos.csv", "text/csv")
    archivo = st.file_uploader("Cargar CSV guardado", type="csv")
    if archivo is not None and st.button("Cargar datos"):
        try:
            st.session_state.matriz = c.desde_csv(archivo.getvalue().decode("utf-8"))
            st.rerun()
        except Exception as e:
            st.error(f"No se pudo cargar: {e}")
    if st.button("🗑️ Reiniciar mes"):
        st.session_state.matriz = c.crear_matriz()
        st.rerun()

# ---------- Resumen ----------
gastado, saldo, porcentaje = c.estado_presupuesto(matriz, presupuesto)
col1, col2, col3 = st.columns(3)
col1.metric("Gastado", f"${gastado:,.2f}")
col2.metric("Saldo disponible", f"${saldo:,.2f}")
col3.metric("Presupuesto usado", f"{porcentaje:.1f}%")
st.progress(min(porcentaje / 100, 1.0))

if porcentaje >= 100:
    st.error("🚨 Te pasaste del presupuesto del mes.")
elif porcentaje >= 80:
    st.warning("⚠️ Ya usaste más del 80% de tu presupuesto.")

# ---------- Matriz ----------
st.subheader("📋 Matriz de gastos (semanas × categorías)")
st.dataframe(c.a_dataframe(matriz).style.format("${:,.2f}"), use_container_width=True)

# ---------- Análisis ----------
izq, der = st.columns(2)
with izq:
    st.subheader("Total por categoría")
    df_cat = c.a_dataframe(matriz).sum().rename("Gasto")
    st.bar_chart(df_cat)
    cat, monto_cat = c.categoria_mayor_gasto(matriz)
    if cat:
        st.info(f"Tu mayor gasto es **{cat}**: ${monto_cat:,.2f}")
with der:
    st.subheader("Total por semana")
    df_sem = c.a_dataframe(matriz).sum(axis=1).rename("Gasto")
    st.bar_chart(df_sem)
    sem, monto_sem = c.semana_mayor_gasto(matriz)
    if sem:
        st.info(f"Semana de mayor gasto: **Semana {sem}** (${monto_sem:,.2f})")

# ---------- Proyección ----------
st.subheader("🔮 ¿Te alcanza el dinero?")
p = c.proyeccion(matriz, presupuesto, semana_actual)
a, b, d = st.columns(3)
a.metric("Promedio semanal", f"${p['promedio_semanal']:,.2f}")
b.metric("Gasto proyectado del mes", f"${p['gasto_proyectado']:,.2f}")
d.metric("Saldo final estimado", f"${p['saldo_final']:,.2f}")

if p["promedio_semanal"] == 0:
    st.write("Registra gastos para ver la proyección.")
elif p["alcanza"]:
    st.success(f"✅ Al ritmo actual, tu dinero alcanza hasta fin de mes (te sobrarían ${p['saldo_final']:,.2f}).")
else:
    st.error(f"❌ Al ritmo actual, tu dinero te duraría unas {p['semanas_alcanza']:.1f} semanas. "
             f"Necesitas reducir ${-p['saldo_final']:,.2f} en gastos.")