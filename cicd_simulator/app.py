"""
Frontend Streamlit - Panel de Control del Simulador CI/CD
Toda la interfaz en español, toda la lógica en el backend (inglés/POO).
"""
import sys, os
sys.path.insert(0, os.path.dirname(__file__))

import streamlit as st
from backend.simulator import CICDSimulator

# ── Página ───────────────────────────────────────────────────────────────────
st.set_page_config(page_title="Simulador CI/CD", page_icon="🚀",
                   layout="wide", initial_sidebar_state="expanded")

# ── CSS ──────────────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;600&family=Inter:wght@400;600;700&display=swap');

.stApp { background-color: #0d1117; color: #e6edf3; font-family: 'Inter', sans-serif; }
[data-testid="stSidebar"] { background-color: #161b22; border-right: 1px solid #21262d; }

/* Tarjetas generales */
.card {
    background: #161b22; border: 1px solid #21262d;
    border-radius: 10px; padding: 14px 16px; margin-bottom: 8px;
}
.card-green  { border-left: 4px solid #3fb950; }
.card-red    { border-left: 4px solid #f85149; }
.card-blue   { border-left: 4px solid #1f6feb; }
.card-gray   { border-left: 4px solid #30363d; }
.card-yellow { border-left: 4px solid #d29922; }

/* Badge de estructura de datos */
.ds-badge {
    display: inline-block; font-size: 10px; font-weight: 700;
    padding: 2px 8px; border-radius: 20px; margin-left: 8px;
    font-family: 'JetBrains Mono', monospace; letter-spacing: 0.5px;
    vertical-align: middle;
}
.ds-array  { background:#1f3a1f; color:#3fb950; border:1px solid #3fb950; }
.ds-queue  { background:#1a2a3a; color:#58a6ff; border:1px solid #58a6ff; }
.ds-stack  { background:#2a1f3a; color:#bc8cff; border:1px solid #bc8cff; }
.ds-linked { background:#3a2a1a; color:#d29922; border:1px solid #d29922; }
.ds-list   { background:#1a2a2a; color:#39d353; border:1px solid #39d353; }

/* Stages */
.stage-wrap { display:flex; align-items:center; gap:6px; }
.stage-box {
    background:#161b22; border:1px solid #21262d; border-radius:10px;
    padding:14px 10px; text-align:center; flex:1; min-height:100px;
    transition: all 0.3s;
}
.stage-pending  { border-top:3px solid #30363d; }
.stage-running  { border-top:3px solid #d29922; box-shadow:0 0 12px #d2992244; }
.stage-exitoso  { border-top:3px solid #3fb950; box-shadow:0 0 8px #3fb95022; }
.stage-fallido  { border-top:3px solid #f85149; box-shadow:0 0 8px #f8514922; }
.stage-arrow { color:#30363d; font-size:18px; flex-shrink:0; }

/* Consola */
.log-console {
    background:#010409; border:1px solid #21262d; border-radius:10px;
    padding:14px; max-height:360px; overflow-y:auto;
    font-family:'JetBrains Mono', monospace; font-size:12px; line-height:1.6;
}
.log-line { padding:2px 0; border-bottom:1px solid #0d1117; }
.log-INFO    { color:#79c0ff; }
.log-SUCCESS { color:#3fb950; }
.log-WARNING { color:#d29922; }
.log-ERROR   { color:#f85149; }
.log-num { color:#30363d; margin-right:10px; user-select:none; }

/* Historial */
.hist-row {
    display:flex; align-items:center; gap:10px;
    padding:8px 12px; border-bottom:1px solid #21262d;
    font-size:13px;
}
.hist-row:last-child { border-bottom:none; }
.badge-ok  { background:#1f3a1f; color:#3fb950; padding:2px 8px; border-radius:4px; font-size:11px; font-weight:700; }
.badge-err { background:#3a1f1f; color:#f85149; padding:2px 8px; border-radius:4px; font-size:11px; font-weight:700; }

/* Métricas */
[data-testid="stMetric"] {
    background:#161b22; border:1px solid #21262d;
    border-radius:10px; padding:14px;
}
[data-testid="stMetricValue"] { color:#e6edf3 !important; font-size:28px !important; }

/* Botones */
.stButton > button { border-radius:8px; font-weight:600; font-family:'Inter',sans-serif; }

h1,h2,h3,h4 { color:#e6edf3 !important; }
.stCaption, p { color:#8b949e !important; }
hr { border-color:#21262d !important; }
.stTextInput input, .stSelectbox select {
    background:#161b22 !important; color:#e6edf3 !important;
    border-color:#30363d !important;
}
</style>
""", unsafe_allow_html=True)

# ── Session state ─────────────────────────────────────────────────────────────
defaults = {"simulator": CICDSimulator(), "jobs_ok": 0, "jobs_fail": 0, "last_result": None}
for k, v in defaults.items():
    if k not in st.session_state:
        st.session_state[k] = v

sim: CICDSimulator = st.session_state.simulator

# ── SIDEBAR ───────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("## 🚀 CI/CD Simulator")
    st.caption("Pipeline de Integración y Despliegue Continuo")
    st.divider()

    ok   = st.session_state.jobs_ok
    fail = st.session_state.jobs_fail
    total = ok + fail
    rate  = int((ok / total) * 100) if total > 0 else 0

    st.markdown("#### 📊 Estadísticas de Sesión")
    c1, c2 = st.columns(2)
    c1.metric("Ejecutados", total)
    c2.metric("Exitosos",   ok)

    if total > 0:
        st.progress(ok / total, text=f"Tasa de éxito: {rate}%")
        # Mini chart de resultados
        import pandas as pd
        chart_data = pd.DataFrame({"Resultado": ["✅ Exitosos", "❌ Fallidos"],
                                   "Cantidad":  [ok, fail]})
        st.bar_chart(chart_data.set_index("Resultado"), color="#3fb950", height=140)

    st.divider()
    avail = sim.agent_pool.available_count()
    total_ag = len(sim.agent_pool.get_all())
    st.markdown("#### 🖥️ Capacidad de Agentes")
    st.progress(avail / total_ag, text=f"{avail}/{total_ag} agentes libres")

    st.divider()
    st.markdown("#### 📚 Estructuras Usadas")
    st.markdown("""
    <span class="ds-badge ds-array">ARRAY</span> Agentes<br><br>
    <span class="ds-badge ds-queue">QUEUE</span> Cola de Jobs<br><br>
    <span class="ds-badge ds-stack">STACK</span> Despliegues<br><br>
    <span class="ds-badge ds-linked">LINKED LIST</span> Stages<br><br>
    <span class="ds-badge ds-list">LIST</span> Logs
    """, unsafe_allow_html=True)

    st.divider()
    st.markdown("#### ⚠️ Zona de Peligro")
    if st.button("🔄 Reiniciar Simulador", use_container_width=True, type="secondary"):
        for k in list(st.session_state.keys()):
            del st.session_state[k]
        st.rerun()

# ── HEADER ────────────────────────────────────────────────────────────────────
st.markdown("# 🚀 Panel de Control — Simulador CI/CD")
st.caption("Integración y Despliegue Continuo · Estructuras de Datos en Acción")
st.divider()

# ── MÉTRICAS ──────────────────────────────────────────────────────────────────
m1, m2, m3, m4, m5 = st.columns(5)
m1.metric("�️ Agentes Libres",   f"{sim.agent_pool.available_count()}/4")
m2.metric("📋 Jobs en Cola",      sim.job_queue.size())
m3.metric("📦 Versión Activa",
          f"v{sim.deployment_stack.peek().version}" if sim.deployment_stack.peek() else "—")
m4.metric("📜 Logs",              sim.log_manager.count())
m5.metric("🏃 Historial",         len(sim.history))
st.divider()

# ── PANEL PRINCIPAL ───────────────────────────────────────────────────────────
col_agents, col_queue, col_stack = st.columns([1.2, 1, 1])

# Agentes — Array
with col_agents:
    st.markdown('### 🖥️ Agentes de Ejecución <span class="ds-badge ds-array">ARRAY</span>',
                unsafe_allow_html=True)
    st.caption("4 servidores virtuales fijos indexados por posición")
    for agent in sim.agent_pool.get_all():
        css = "card-green" if agent.is_available() else "card-red"
        icon = "🟢" if agent.is_available() else "🔴"
        job_html = (f"<small style='color:#8b949e'>⚙️ {agent.current_job}</small>"
                    if agent.current_job else "<small style='color:#3fb950'>✓ Libre</small>")
        st.markdown(f"""<div class="card {css}">
            {icon} <strong>{agent.name}</strong>
            <span style="float:right;color:#6e7681;font-size:11px;font-family:monospace">{agent.os_type}</span>
            <br>{job_html}
        </div>""", unsafe_allow_html=True)

# Cola — Queue
with col_queue:
    st.markdown('### 📋 Cola de Jobs <span class="ds-badge ds-queue">QUEUE</span>',
                unsafe_allow_html=True)
    st.caption("FIFO — el primero en entrar es el primero en ejecutarse")
    pending = sim.job_queue.get_all()
    if pending:
        for i, job in enumerate(pending):
            icon = "🔶" if i == 0 else f"<span style='color:#6e7681'>#{i+1}</span>"
            st.markdown(f"""<div class="card {'card-yellow' if i==0 else 'card-gray'}">
                {icon} <strong>{job.name}</strong><br>
                <small style="color:#8b949e">👤 {job.developer} · 📁 {job.repository}</small><br>
                <small style="color:#6e7681">🕐 {job.submitted_at}</small>
            </div>""", unsafe_allow_html=True)
    else:
        st.markdown("""<div style="text-align:center;padding:32px;color:#6e7681;
            border:1px dashed #30363d;border-radius:10px">📭 Cola vacía</div>""",
            unsafe_allow_html=True)

# Stack — Despliegues
with col_stack:
    st.markdown('### 📦 Versiones en Prod. <span class="ds-badge ds-stack">STACK</span>',
                unsafe_allow_html=True)
    st.caption("LIFO — la cima es la versión activa en producción")
    versions = sim.deployment_stack.get_all()
    if versions:
        for i, v in enumerate(versions):
            css = "card-blue" if i == 0 else "card-gray"
            badge = "🔵 <strong>ACTIVA</strong>" if i == 0 else "⚪"
            st.markdown(f"""<div class="card {css}">
                {badge} <code style="color:#79c0ff">v{v.version}</code><br>
                <small style="color:#8b949e">📦 {v.job_name}</small><br>
                <small style="color:#6e7681">🕐 {v.deployed_at} · {v.notes}</small>
            </div>""", unsafe_allow_html=True)
    else:
        st.markdown("""<div style="text-align:center;padding:32px;color:#6e7681;
            border:1px dashed #30363d;border-radius:10px">📭 Sin despliegues</div>""",
            unsafe_allow_html=True)

st.divider()

# ── FORMULARIO + CARGA RÁPIDA ─────────────────────────────────────────────────
fc1, fc2 = st.columns([3, 1])
with fc1:
    st.markdown("### ➕ Enviar Job a la Cola")
with fc2:
    st.markdown("<br>", unsafe_allow_html=True)
    if st.button("⚡ Cargar 4 Jobs de Prueba", use_container_width=True):
        demos = [
            ("build-auth-service",   "Carlos López",  "org/auth-service"),
            ("build-payment-api",    "María Torres",  "org/payment-api"),
            ("build-frontend-v2",    "Juan Pérez",    "org/frontend"),
            ("build-notifications",  "Ana Gómez",     "org/notifications"),
        ]
        for name, dev, repo in demos:
            sim.submit_job(name, dev, repo)
        st.rerun()

with st.form("form_job", clear_on_submit=True):
    c1, c2, c3 = st.columns(3)
    job_name   = c1.text_input("🏷️ Nombre del Job",  placeholder="ej. build-feature-auth")
    developer  = c2.text_input("👤 Desarrollador",    placeholder="ej. Ana García")
    repository = c3.text_input("📁 Repositorio",      placeholder="ej. org/repo-backend")
    submitted  = st.form_submit_button("📤 Agregar a la Cola", use_container_width=True, type="primary")

if submitted:
    if job_name and developer and repository:
        sim.submit_job(job_name, developer, repository)
        st.success(f"✅ Job '{job_name}' agregado a la cola.")
        st.rerun()
    else:
        st.warning("⚠️ Completa todos los campos.")

st.divider()

# ── ACCIONES ──────────────────────────────────────────────────────────────────
st.markdown("### ⚙️ Acciones del Pipeline")
btn1, btn2 = st.columns(2)

with btn1:
    if st.button("▶️ Ejecutar Siguiente Job", use_container_width=True, type="primary"):
        with st.status("⚙️ Ejecutando pipeline...", expanded=True) as status:
            st.write("🔍 Buscando agente disponible...")
            result = sim.run_next_job()
            if result.get("agent"):
                st.write(f"🖥️ Agente asignado: **{result['agent'].name}** ({result['agent'].os_type})")
            if result["success"]:
                st.write(f"✅ {result['message']}")
                status.update(label="✅ Pipeline completado", state="complete")
                st.session_state.jobs_ok += 1
            elif result.get("failed_stage"):
                st.write(f"❌ Falló en: **{result['failed_stage']}**")
                status.update(label="❌ Pipeline fallido", state="error")
                st.session_state.jobs_fail += 1
            else:
                st.write(f"⚠️ {result['message']}")
                status.update(label="⚠️ Sin ejecutar", state="error")
        st.session_state.last_result = result
        st.rerun()

with btn2:
    if st.button("🔴 Rollback de Emergencia", use_container_width=True, type="secondary"):
        result = sim.emergency_rollback()
        st.session_state.last_result = {"rollback": True, **result}
        st.rerun()

# Resultado del último action
if st.session_state.last_result:
    r = st.session_state.last_result
    if r.get("rollback"):
        (st.warning if r["success"] else st.error)(
            f"{'⏪' if r['success'] else '❌'} {r['message']}")
    elif r.get("success"):
        st.success(f"✅ {r['message']}")
    elif r.get("failed_stage"):
        st.error(f"❌ {r['message']}")
    elif r.get("message"):
        st.warning(f"⚠️ {r['message']}")

st.divider()

# ── STAGES DEL PIPELINE — Linked List ────────────────────────────────────────
st.markdown('### 🔗 Etapas del Pipeline <span class="ds-badge ds-linked">LINKED LIST</span>',
            unsafe_allow_html=True)
st.caption("Lista Enlazada Simple · cada nodo apunta al siguiente · se detiene si un nodo falla")

stages = sim.pipeline.get_all_stages()
status_map = {
    "pendiente": ("stage-pending", "⬜", "#6e7681"),
    "ejecutando": ("stage-running","⏳", "#d29922"),
    "exitoso":   ("stage-exitoso", "✅", "#3fb950"),
    "fallido":   ("stage-fallido", "❌", "#f85149"),
}

# Render como fila con flechas
stage_html = '<div class="stage-wrap">'
for i, stage in enumerate(stages):
    css, icon, color = status_map.get(stage.status, ("stage-pending", "⬜", "#6e7681"))
    stage_html += f"""
    <div class="stage-box {css}">
        <div style="font-size:24px;margin-bottom:6px">{icon}</div>
        <div style="font-weight:700;color:{color};font-size:12px">{stage.name}</div>
        <div style="color:#6e7681;font-size:10px;margin-top:4px;line-height:1.3">{stage.description}</div>
    </div>"""
    if i < len(stages) - 1:
        stage_html += '<div class="stage-arrow">→</div>'
stage_html += '</div>'
st.markdown(stage_html, unsafe_allow_html=True)

st.divider()

# ── HISTORIAL DE EJECUCIONES ──────────────────────────────────────────────────
st.markdown("### 📋 Historial de Ejecuciones")
st.caption("Registro completo de todos los jobs procesados en esta sesión")

if sim.history:
    hist_html = '<div class="card" style="padding:0;overflow:hidden">'
    for i, h in enumerate(reversed(sim.history)):
        badge = '<span class="badge-ok">EXITOSO</span>' if h["success"] else '<span class="badge-err">FALLIDO</span>'
        fail_info = f" · falló en <strong>{h['failed_stage']}</strong>" if h.get("failed_stage") else ""
        version_info = f" · <code style='color:#79c0ff'>v{h['version']}</code>" if h["success"] else ""
        hist_html += f"""<div class="hist-row">
            <span style="color:#6e7681;font-family:monospace;font-size:11px">#{len(sim.history)-i}</span>
            {badge}
            <span style="color:#e6edf3"><strong>{h['job']}</strong></span>
            <span style="color:#8b949e">👤 {h['developer']}</span>
            <span style="color:#8b949e">🖥️ {h['agent']} ({h['os']})</span>
            <span style="color:#6e7681">{fail_info}{version_info}</span>
            <span style="color:#6e7681;margin-left:auto;font-family:monospace;font-size:11px">🕐 {h['time']}</span>
        </div>"""
    hist_html += '</div>'
    st.markdown(hist_html, unsafe_allow_html=True)
else:
    st.markdown("""<div style="text-align:center;padding:24px;color:#6e7681;
        border:1px dashed #30363d;border-radius:10px">
        Sin ejecuciones aún — ejecuta un job para ver el historial
    </div>""", unsafe_allow_html=True)

st.divider()

# ── CONSOLA DE LOGS — List ────────────────────────────────────────────────────
st.markdown('### 📜 Consola de Logs <span class="ds-badge ds-list">LIST</span>',
            unsafe_allow_html=True)
st.caption("Lista nativa Python · append O(1) · filtrado y búsqueda en tiempo real")

lc1, lc2, lc3 = st.columns([2, 1, 1])
search_term  = lc1.text_input("🔍 Buscar en logs", placeholder="Filtrar por texto...",
                               label_visibility="collapsed")
level_filter = lc2.selectbox("Nivel", ["TODOS", "INFO", "SUCCESS", "WARNING", "ERROR"],
                              label_visibility="collapsed")
if lc3.button("🗑️ Limpiar Logs", use_container_width=True):
    sim.log_manager.clear()
    st.rerun()

all_logs = sim.log_manager.get_all()
if search_term:
    all_logs = sim.log_manager.search(search_term)
if level_filter != "TODOS":
    all_logs = [l for l in all_logs if l.level == level_filter]

if all_logs:
    lines = ""
    for i, entry in enumerate(reversed(all_logs)):
        num = len(all_logs) - i
        lines += (f'<div class="log-line log-{entry.level}">'
                  f'<span class="log-num">{num:>3}</span>'
                  f'<span style="color:#6e7681">[{entry.timestamp}]</span> '
                  f'<span style="font-weight:700">[{entry.level:<7}]</span> '
                  f'{entry.message}</div>')
    st.markdown(f'<div class="log-console">{lines}</div>', unsafe_allow_html=True)
    st.caption(f"Mostrando {len(all_logs)} entradas")
else:
    st.markdown("""<div class="log-console" style="text-align:center;color:#6e7681;padding:40px">
        Sin logs que mostrar
    </div>""", unsafe_allow_html=True)

# ── FOOTER ────────────────────────────────────────────────────────────────────
st.divider()
st.markdown("""
<div style="text-align:center;color:#6e7681;font-size:12px;padding:8px">
    🎓 Taller POO &nbsp;·&nbsp;
    <span class="ds-badge ds-array">ARRAY</span>
    <span class="ds-badge ds-queue">QUEUE</span>
    <span class="ds-badge ds-stack">STACK</span>
    <span class="ds-badge ds-linked">LINKED LIST</span>
    <span class="ds-badge ds-list">LIST</span>
    &nbsp;·&nbsp; Python + Streamlit
</div>
""", unsafe_allow_html=True)
