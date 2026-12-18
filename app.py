"""
app.py
------
Punto de entrada principal para la aplicación de Turnos de Sábados.
Orquesta los componentes de cabecera, búsqueda reactiva, cuadrícula de sábados
y servicios de persistencia sin acoplamiento espagueti.
"""

import streamlit as st
import datetime
import os
import sys
import base64
import pandas as pd

# 0. Asegurar que el directorio raíz de la aplicación esté en sys.path
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

# 1. Configuración de página de Streamlit
st.set_page_config(
    page_title="Turnos Sábados - Unión para la Salud y la Vida S.A.S",
    page_icon="img/LOGO.png",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# 2. Inyección de Estilos Centralizados (100% en estilos/styles.py)
import importlib
from estilos import styles
try:
    _styles_mtime = os.path.getmtime(styles.__file__)
    if getattr(styles, "_CSS_MTIME", None) != _styles_mtime:
        importlib.reload(styles)
except Exception:
    pass
styles.apply_styles()

# Marcador para inicializar el Topbar sin saltos de layout
st.markdown('<div class="app-topbar-marker"></div>', unsafe_allow_html=True)

# 3. Servicios y Componentes Modulares (con autorecarga por mtime ante hot-deploy de Streamlit Cloud)
def _importar_con_recarga(mod_name: str):
    was_loaded = mod_name in sys.modules
    mod = importlib.import_module(mod_name)
    try:
        cur_mtime = os.path.getmtime(mod.__file__) if getattr(mod, "__file__", None) else None
    except OSError:
        cur_mtime = None
    if was_loaded and cur_mtime is not None and getattr(mod, "_USV_MOD_MTIME", None) != cur_mtime:
        mod = importlib.reload(mod)
    if cur_mtime is not None:
        mod._USV_MOD_MTIME = cur_mtime
    return mod


gc = _importar_con_recarga("modulos.cliente_sharepoint")
dp = _importar_con_recarga("modulos.procesador_datos")
buscador = _importar_con_recarga("componentes.buscador")
dialogos = _importar_con_recarga("componentes.dialogos")
cuadricula_turnos = _importar_con_recarga("componentes.cuadricula_turnos")
cabecera = _importar_con_recarga("componentes.cabecera")

renderizar_cabecera = cabecera.renderizar_cabecera
renderizar_banner_titulo = cabecera.renderizar_banner_titulo
renderizar_aviso_informativo = cabecera.renderizar_aviso_informativo
renderizar_buscador = buscador.renderizar_buscador
inyectar_scripts_globales = getattr(buscador, "inyectar_scripts_globales", None)
renderizar_cuadricula = cuadricula_turnos.renderizar_cuadricula

# 4. Inicialización de Estado de Sesión (Session State)
if 'is_admin' not in st.session_state:
    st.session_state.is_admin = False

if 'last_load_time' not in st.session_state:
    st.session_state.last_load_time = datetime.datetime.now().strftime("%d/%m/%Y %H:%M:%S")

if 'excel_path' not in st.session_state:
    import platform
    if gc.is_sharepoint_configured():
        st.session_state.excel_path = None
    elif platform.system() == "Windows":
        default_paths = [
            os.path.join(os.path.dirname(__file__), "CONSOLIDADO CONEXION.xlsx"),
            "CONSOLIDADO CONEXION.xlsx",
            os.path.join(os.path.dirname(__file__), "CONSOLIDADO 2026.xlsx"),
            "CONSOLIDADO 2026.xlsx",
            os.path.join(os.path.dirname(__file__), "TURNOS SABADOS.xlsx"),
            "TURNOS SABADOS.xlsx",
            r"c:\Users\JuanJoseOsorioMolina\Desktop\TURNOS SABADOS\TURNOS SABADOS.xlsx",
            r"C:\Users\JuanJoseOsorioMolina\OneDrive - U.T SAN VICENTE CES\TURNOS SABADOS.xlsx"
        ]
        st.session_state.excel_path = default_paths[0]
        for path in default_paths:
            if os.path.exists(path):
                st.session_state.excel_path = path
                break
    else:
        st.session_state.excel_path = None


def cargar_datos_app(reload_personal=False):
    """Carga y sincroniza los turnos y el directorio de supernumerarios."""
    try:
        if callable(getattr(dp, "prefetch_sharepoint_inicial", None)):
            dp.prefetch_sharepoint_inicial(st.session_state.excel_path)
        df_shifts, errors = dp.load_data(st.session_state.excel_path)
        st.session_state.shifts_df = df_shifts
        st.session_state.errors = errors
        
        if reload_personal or 'super_df' not in st.session_state or st.session_state.super_df.empty:
            try:
                df_super = dp.load_supernumeraries(st.session_state.excel_path)
                st.session_state.super_df = df_super
                st.session_state.super_load_error = None
            except Exception as e_sup:
                st.session_state.super_df = pd.DataFrame()
                st.session_state.super_load_error = str(e_sup)
        
        st.session_state.data_loaded = True
        st.session_state.load_error = None
        st.session_state.last_load_time = datetime.datetime.now().strftime("%d/%m/%Y %H:%M:%S")
    except Exception as e:
        st.session_state.shifts_df = pd.DataFrame()
        st.session_state.super_df = pd.DataFrame()
        st.session_state.errors = []
        st.session_state.data_loaded = False
        st.session_state.load_error = str(e)


def _build_skeleton_grid_html(row_counts: list[int] | None = None) -> str:
    """Construye la cuadrícula skeleton de 4 columnas con dimensiones equivalentes a las columnas reales."""
    counts = row_counts if row_counts else [18, 18, 18, 18]
    cols_html = []
    for n_rows in counts:
        rows_html = "".join(["<div class='skeleton-shimmer-line'></div>" for _ in range(max(6, n_rows))])
        cols_html.append(
            "<div class='skeleton-col-card'>"
            "<div class='skeleton-shimmer-header'></div>"
            f"{rows_html}"
            "<div class='skeleton-shimmer-btn'></div>"
            "</div>"
        )
    return f"<div class='skeleton-grid-container'>{''.join(cols_html)}</div>"


if 'data_loaded' not in st.session_state or not st.session_state.data_loaded:
    _skeleton_ph = st.empty()
    _skeleton_ph.markdown(_build_skeleton_grid_html(), unsafe_allow_html=True)
    cargar_datos_app()
    _skeleton_ph.empty()

if 'replacement_target' not in st.session_state:
    st.session_state.replacement_target = None
if 'last_action' not in st.session_state:
    st.session_state.last_action = None

# 5. Cargar Logo Institucional en Base64 (cacheado para evitar lectura en cada rerun)
@st.cache_data(show_spinner=False)
def _load_logo_b64(path: str) -> str:
    if os.path.exists(path):
        with open(path, "rb") as f_img:
            return base64.b64encode(f_img.read()).decode("utf-8")
    return ""

logo_path = os.path.join(os.path.dirname(__file__), "assets", "logo_union.png")
logo_b64 = _load_logo_b64(logo_path)

# 6. Renderizar Cabecera y Topbar
renderizar_cabecera(logo_b64, cargar_datos_app)

# 7. Renderizar Banner de Título
renderizar_banner_titulo()

# Control de errores de carga de datos
if not st.session_state.data_loaded or st.session_state.load_error:
    st.error("### Error al cargar datos")
    st.info(f"Detalle: {st.session_state.load_error}")
    st.stop()

df_shifts = st.session_state.shifts_df
df_super = st.session_state.super_df

# Aviso informativo para usuarios en modo público (fuera de contenedores para evitar solapamientos)
if not st.session_state.is_admin:
    renderizar_aviso_informativo()

# 8. Contenedor Principal aislado con @st.fragment para evitar re-ejecutar cabecera y CSS completo en cada clic
@st.fragment
def _render_workspace_fragment():
    # 9. Buscador Centrado, Botón Deshacer y Filtros Dinámicos
    termino_busqueda, _filtro_activo = renderizar_buscador(cargar_datos_app)
    df_shifts_live = st.session_state.shifts_df
    df_super_live = st.session_state.super_df

    # 10. Cuadrícula de Turnos (Admin / Público)
    if st.session_state.pop("_admin_entering_skeleton", False):
        _admin_skel_ph = st.empty()
        _vis_sats = st.session_state.get("visible_saturdays")
        _row_counts = None
        if _vis_sats and not df_shifts_live.empty and 'Date' in df_shifts_live.columns:
            _date_counts = df_shifts_live['Date'].value_counts().to_dict()
            _row_counts = [int(_date_counts.get(s, 18)) for s in _vis_sats[:4]]
        _admin_skel_ph.markdown(_build_skeleton_grid_html(_row_counts), unsafe_allow_html=True)
        renderizar_cuadricula(df_shifts_live, df_super_live, termino_busqueda, cargar_datos_app)
        _admin_skel_ph.empty()
    else:
        renderizar_cuadricula(df_shifts_live, df_super_live, termino_busqueda, cargar_datos_app)


with st.container():
    _render_workspace_fragment()

if callable(inyectar_scripts_globales):
    inyectar_scripts_globales()

# 11. Footer Institucional
st.markdown("""
    <div class='app-footer'>
        © 2026 - Unión para la Salud y la Vida
    </div>
""", unsafe_allow_html=True)

# 12. Script de localización y supresión de elementos auxiliares de Streamlit Cloud
st.components.v1.html("""
    <script>
        try {
            window.parent.document.documentElement.lang = 'es';
            window.parent.document.body.classList.add('notranslate');
            const parentHead = window.parent.document.head;
            if (!parentHead.querySelector('meta[name="google"][content="notranslate"]')) {
                const meta = window.parent.document.createElement('meta');
                meta.name = 'google';
                meta.content = 'notranslate';
                parentHead.appendChild(meta);
            }
            if (!parentHead.querySelector('#hide-badge-style')) {
                const style = window.parent.document.createElement('style');
                style.id = 'hide-badge-style';
                style.innerHTML = `
                    div[class*="viewerBadge_container"], 
                    [class^="viewerBadge_container"],
                    .viewerBadge_container,
                    [data-testid="viewerBadge"],
                    [data-testid="stAppDeployButton"],
                    [data-testid="manage-app-button"],
                    #manage-app-button,
                    div[class*="manageApp"],
                    div[class*="ManageApp"],
                    div[class*="manage-app"],
                    div[class*="floatingMenu"],
                    div[data-testid="stStatusWidget"],
                    [data-testid="stSidebar"],
                    section[data-testid="stSidebar"],
                    [data-testid="collapsedControl"] {
                        display: none !important;
                        visibility: hidden !important;
                        opacity: 0 !important;
                        width: 0px !important;
                        height: 0px !important;
                        pointer-events: none !important;
                    }
                `;
                parentHead.appendChild(style);
            }

            // Supresión activa periódica en el documento padre para botones inyectados dinámicamente
            const suprimirManageApp = () => {
                const pd = window.parent.document;
                const targets = pd.querySelectorAll('[data-testid="manage-app-button"], #manage-app-button, [data-testid="stAppDeployButton"], div[class*="viewerBadge"], .viewerBadge_container');
                targets.forEach(el => el.style.setProperty('display', 'none', 'important'));
            };
            suprimirManageApp();
            setTimeout(suprimirManageApp, 300);
            setTimeout(suprimirManageApp, 1000);
            setTimeout(suprimirManageApp, 2500);
        } catch (e) {
            console.error("Parent override failed:", e);
        }
    </script>
""", height=0, width=0)