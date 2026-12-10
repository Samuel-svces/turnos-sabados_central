# Styles and Custom CSS for TURNOS SABADOS Application

# pyrefly: ignore [missing-import]
import streamlit as st
import os
import textwrap

_CSS_BUILT = None
_CSS_MTIME = None


def apply_styles():
    """
    Injects custom CSS to give the application a premium, modern look.
    """
    global _CSS_BUILT, _CSS_MTIME
    try:
        cur_mtime = os.path.getmtime(__file__)
    except OSError:
        cur_mtime = None
    if _CSS_BUILT is not None and _CSS_MTIME == cur_mtime:
        st.markdown(_CSS_BUILT, unsafe_allow_html=True)
        return
    _CSS_MTIME = cur_mtime
    css_content = textwrap.dedent("""
    <link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/bootstrap-icons@1.11.3/font/bootstrap-icons.min.css">
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;500;600;700;800&family=Plus+Jakarta+Sans:wght@300;400;500;600;700;800&display=swap');
    
    :root {
        --usv-user-initials: "JJ";
    }
    
    /* Global Styles */
    html, body, .stApp {
        font-family: 'Plus Jakarta Sans', sans-serif;
    }
    
    /* Hide the Streamlit top header (hamburger menu) to save space */
    header[data-testid="stHeader"],
    [data-testid="stHeader"] {
        display: none !important;
        height: 0px !important;
        min-height: 0px !important;
        max-height: 0px !important;
        margin: 0px !important;
        padding: 0px !important;
        visibility: hidden !important;
    }
    
    /* Ocultar completamente la barra lateral (sidebar) y sus controles para que no desplace el contenido */
    [data-testid="stSidebar"],
    section[data-testid="stSidebar"],
    div[data-testid="stSidebar"],
    div[data-testid="stSidebarCollapsedControl"],
    button[data-testid="baseButton-headerNoPadding"],
    [data-testid="collapsedControl"] {
        display: none !important;
        width: 0px !important;
        height: 0px !important;
        min-width: 0px !important;
        max-width: 0px !important;
        visibility: hidden !important;
        position: absolute !important;
        pointer-events: none !important;
        margin: 0 !important;
        padding: 0 !important;
    }

    /* Contenedor principal estilizado como tarjeta unificada premium */
    div[data-testid="stAppViewBlockContainer"] {
        background-color: transparent !important;
        border: none !important;
        border-radius: 0px !important;
        padding: 0px !important;
        box-shadow: none !important;
        margin: 0px !important;
    }
    
    .stApp,
    [data-testid="stAppViewContainer"],
    section.main,
    .stMain,
    div[data-testid="stMain"],
    div[data-testid="stMainBlockContainer"],
    .stMainBlockContainer,
    .block-container {
        padding-top: 0px !important;
        padding-bottom: 2rem !important;
        padding-left: 0px !important;
        padding-right: 0px !important;
        margin-top: 0px !important;
        margin-left: 0px !important;
        margin-right: 0px !important;
        max-width: 100% !important;
        width: 100% !important;
        background-color: transparent !important;
        background: transparent !important;
        box-sizing: border-box !important;
    }
    
    @media (min-width: 576px) {
        .stApp,
        [data-testid="stAppViewContainer"],
        section.main,
        .stMain,
        div[data-testid="stMain"],
        div[data-testid="stMainBlockContainer"],
        .stMainBlockContainer,
        .block-container {
            padding-left: 0px !important;
            padding-right: 0px !important;
            padding-top: 0px !important;
            max-width: 100% !important;
            width: 100% !important;
        }
    }
    
    /* Compactar espaciado vertical entre secciones en el contenedor principal */
    div[data-testid="stMainBlockContainer"] > div[data-testid="stVerticalBlock"] {
        gap: 0.45rem !important;
        margin-left: 0px !important;
        margin-right: 0px !important;
        padding-left: 0px !important;
        padding-right: 0px !important;
        width: 100% !important;
        max-width: 100% !important;
    }

    /* Margen lateral para el contenido de la aplicación debajo del topbar */
    div[data-testid="stMainBlockContainer"] > div[data-testid="stVerticalBlock"] > div[data-testid="stElementContainer"]:not(:has(.topbar-brand)):not(:has(style)):not(:has(.app-topbar-marker)),
    div[data-testid="stMainBlockContainer"] > div[data-testid="stVerticalBlock"] > div[data-testid="stLayoutWrapper"]:not(:has(.topbar-brand)) {
        padding-left: 1.5rem !important;
        padding-right: 1.5rem !important;
        box-sizing: border-box !important;
    }
    
    h1, h2, h3 {
        font-family: 'Outfit', sans-serif;
        font-weight: 700;
    }
    
    /* App Background Gradient */
    .stApp {
        background: radial-gradient(circle at 10% 20%, rgba(90, 92, 106, 0.03) 0%, rgba(32, 45, 58, 0.05) 90%);
    }
    
    /* Ocultar marcador superior y contenedores de estilo/marcadores */
    .header-banner-marker,
    .app-topbar-marker,
    div[data-testid="stElementContainer"]:has(style),
    div[data-testid="stElementContainer"]:has(.app-topbar-marker),
    div[data-testid="stElementContainer"]:has(.header-banner-marker),
    div.element-container:has(style),
    div.element-container:has(.app-topbar-marker),
    div.element-container:has(.header-banner-marker) {
        display: none !important;
        height: 0px !important;
        min-height: 0px !important;
        margin: 0px !important;
        padding: 0px !important;
    }
    
    /* Topbar Institucional Superior (Fondo Blanco de esquina a esquina) */
    div[data-testid="stLayoutWrapper"]:has(div[data-testid="stHorizontalBlock"]:has(.topbar-brand)) {
        margin: 0px !important;
        padding: 0px !important;
        margin-bottom: 0px !important;
        width: 100% !important;
        max-width: 100% !important;
    }

    div[data-testid="stHorizontalBlock"]:has(.topbar-brand) {
        background-color: #ffffff !important;
        border-bottom: 1px solid #e2e8f0 !important;
        padding: 0.65rem 1.75rem 0.65rem 1.25rem !important;
        display: flex !important;
        align-items: center !important;
        justify-content: space-between !important;
        margin-top: 0.2rem !important;
        margin-left: 0px !important;
        margin-right: 0px !important;
        left: 0px !important;
        right: 0px !important;
        width: 100% !important;
        max-width: 100% !important;
        box-sizing: border-box !important;
        min-height: 52px !important;
    }
    
    div[data-testid="stHorizontalBlock"]:has(.topbar-brand) div[data-testid="stColumn"] {
        display: flex !important;
        align-items: center !important;
    }
    
    div[data-testid="stHorizontalBlock"]:has(.topbar-brand) div[data-testid="stColumn"]:first-of-type,
    div[data-testid="stHorizontalBlock"]:has(.topbar-brand) div[data-testid="column"]:first-of-type {
        justify-content: flex-start !important;
        padding-left: 0px !important;
        margin-left: 0px !important;
    }
    
    div[data-testid="stHorizontalBlock"]:has(.topbar-brand) div[data-testid="stColumn"]:last-of-type,
    div[data-testid="stHorizontalBlock"]:has(.topbar-brand) div[data-testid="column"]:last-of-type {
        display: flex !important;
        align-items: center !important;
        justify-content: flex-end !important;
        padding-right: 0px !important;
        margin-right: 0px !important;
        margin-left: auto !important;
    }

    div[data-testid="column"]:has(.topbar-user-marker),
    div[data-testid="stColumn"]:has(.topbar-user-marker) {
        display: flex !important;
        align-items: center !important;
        justify-content: flex-end !important;
        height: 100% !important;
    }

    div[data-testid="column"]:has(.topbar-user-marker) > div[data-testid="stVerticalBlock"],
    div[data-testid="stColumn"]:has(.topbar-user-marker) > div[data-testid="stVerticalBlock"] {
        display: flex !important;
        flex-direction: row !important;
        align-items: center !important;
        justify-content: flex-end !important;
        gap: 0px !important;
        width: 100% !important;
        height: 100% !important;
    }

    div[data-testid="column"]:has(.topbar-user-marker) div[data-testid="stElementContainer"]:has(div[data-testid="stPopover"]),
    div[data-testid="stColumn"]:has(.topbar-user-marker) div[data-testid="stElementContainer"]:has(div[data-testid="stPopover"]) {
        display: flex !important;
        align-items: center !important;
        justify-content: flex-end !important;
        margin: 0 !important;
        padding: 0 !important;
        width: auto !important;
    }

    div[data-testid="column"]:has(.topbar-user-marker) div[data-testid="stPopover"],
    div[data-testid="stColumn"]:has(.topbar-user-marker) div[data-testid="stPopover"] {
        display: flex !important;
        align-items: center !important;
        justify-content: flex-end !important;
        margin: 0 !important;
        padding: 0 !important;
    }
    
    /* Identidad de Marca: Logo + Separador + Conexión operativa */
    .topbar-brand {
        display: flex !important;
        align-items: center !important;
        gap: 0.5rem !important;
        user-select: none !important;
        padding-left: 0px !important;
        margin-left: 0px !important;
    }
    
    .topbar-logo {
        height: 28px !important;
        max-height: 30px !important;
        width: auto !important;
        object-fit: contain !important;
        display: block !important;
    }
    
    .topbar-brand-divider {
        display: inline-block !important;
        width: 1px !important;
        height: 22px !important;
        background-color: #e2e8f0 !important;
        opacity: 1 !important;
        margin: 0 0.85rem !important;
    }
    
    .topbar-titles {
        display: flex !important;
        align-items: center !important;
    }
    
    .topbar-title {
        font-family: 'Outfit', sans-serif;
        font-size: 21px;
        font-weight: 600;
        color: #0f172a !important;
        letter-spacing: -0.2px !important;
        white-space: nowrap !important;
        -webkit-text-fill-color: #0f172a;
    }
    
    /* Banner institucional degradado de Turnos Sábados recortado */
    div[data-testid="stElementContainer"]:has(.premium-gradient-banner),
    div[data-testid="stLayoutWrapper"]:has(.premium-gradient-banner) {
        background: transparent !important;
        box-shadow: none !important;
        border: none !important;
        padding-left: 2rem !important;
        padding-right: 2rem !important;
        margin-top: 0.45rem !important;
        margin-bottom: 0.65rem !important;
        width: 100% !important;
        box-sizing: border-box !important;
    }

    .premium-gradient-banner {
        background: linear-gradient(90deg, #0a2039 0%, #133554 35%, #2a5d78 70%, #4e8b9e 100%) !important;
        border-radius: 12px !important;
        padding: 0.55rem 1.25rem !important;
        display: flex !important;
        align-items: center !important;
        margin: 0px !important;
        box-sizing: border-box !important;
        box-shadow: 0 4px 14px rgba(10, 32, 57, 0.2) !important;
        width: 100% !important;
        gap: 0.85rem !important;
        max-width: 95%;
    }

    .premium-gradient-banner {
    margin-left: 50px !important; 
}
    
    /* Resetear margen, bordes y sombras de alertas y notificaciones y sus contenedores */
    div[data-testid="stElementContainer"]:has(div[data-testid="stAlert"]),
    div[data-testid="stElementContainer"]:has(div[data-testid="stNotification"]),
    div[data-testid="stElementContainer"]:has(div[role="alert"]),
    div.element-container:has(.stAlert),
    div.element-container:has(.stNotification),
    div.element-container:has([role="alert"]) {
        margin: 0px !important;
        padding: 0px !important;
        border: none !important;
        box-shadow: none !important;
    }
    
    div[data-testid="stNotification"], div[data-testid="stAlert"], .stAlert, div[role="alert"],
    div[data-testid="stNotification"] *, div[data-testid="stAlert"] *, .stAlert *, div[role="alert"] * {
        margin: 0px !important;
        border: none !important;
        box-shadow: none !important;
        outline: none !important;
    }

    /* Quitar el borde del panel de pestañas (contenedor exterior) */
    div[data-testid="stTabPanel"],
    div[role="tabpanel"],
    div[data-baseweb="tab-panel"],
    .stTabs > div {
        border: none !important;
        box-shadow: none !important;
    }

    /* Quitar borde alrededor de columnas y bloques verticales del calendario */
    div[data-testid="stVerticalBlock"],
    div[data-testid="stVerticalBlockBorderWrapper"],
    div[data-testid="column"] {
        border: none !important;
        box-shadow: none !important;
        outline: none !important;
    }
    
    div[data-testid="stHorizontalBlock"]:has(.premium-banner-transparent) > div[data-testid="column"] {
        /* Centrar contenido verticalmente y quitar márgenes extra */
        display: flex;
        flex-direction: column;
        justify-content: center;
    }
    
    /* Alinear el botón de la tuerca verticalmente centrado y a la derecha */
    div[data-testid="stColumn"]:has(.admin-gear-marker),
    div[data-testid="column"]:has(.admin-gear-marker) {
        display: flex !important;
        justify-content: flex-end !important;
        align-items: center !important;
    }
    
    /* Transparent container for title text inside banner */
    .premium-banner-transparent {
        display: flex;
        align-items: center;
        justify-content: flex-start;
        height: 100%;
        padding-left: 2px;
    }

    .premium-banner-icon {
        background-color: rgba(255, 255, 255, 0.12) !important;
        border: 1px solid rgba(255, 255, 255, 0.18) !important;
        border-radius: 8px !important;
        width: 36px !important;
        height: 36px !important;
        min-width: 36px !important;
        min-height: 36px !important;
        display: flex !important;
        align-items: center !important;
        justify-content: center !important;
        margin-right: 0px !important;
        box-shadow: inset 0 1px 2px rgba(255, 255, 255, 0.08) !important;
        flex-shrink: 0 !important;
    }
    .premium-banner-icon i {
        color: #ffffff !important;
        font-size: 1.15rem !important;
        line-height: 1 !important;
    }
    .premium-banner-text {
        display: flex !important;
        flex-direction: column !important;
        justify-content: center !important;
    }
    .premium-banner-text h1 {
        color: #ffffff !important;
        font-family: 'Outfit', sans-serif !important;
        font-size: 1.25rem !important;
        margin: 0 !important;
        padding: 0 !important;
        font-weight: 700 !important;
        letter-spacing: -0.01em !important;
        line-height: 1.15 !important;
        -webkit-text-fill-color: #ffffff !important;
    }
    .premium-banner-text p {
        color: rgba(255, 255, 255, 0.8) !important;
        margin: 2px 0 0 0 !important;
        padding: 0 !important;
        font-size: 0.78rem !important;
        font-weight: 400 !important;
        letter-spacing: 0.01em !important;
    }
    
    /* Tarjeta informativa de solicitud de cambios - compacta */
    .info-notice-card {
        background-color: #f0fbfb !important;
        border: 1px solid #ccebee !important;
        border-radius: 10px !important;
        padding: 9px 20px !important;
        text-align: center !important;
        color: #334155 !important;
        font-size: 0.86rem !important;
        line-height: 1.35 !important;
        box-shadow: 0 1px 2px rgba(0, 0, 0, 0.02) !important;
        margin-top: 1rem !important;
        margin-bottom: 0.75rem !important;
        max-width: 65% !important;   
        margin-left: auto !important; 
        margin-right: auto !important;
        position: relative !important;
        z-index: 1 !important;
    }
    .info-notice-card a {
        color: #0284c7 !important;
        font-weight: 700 !important;
        text-decoration: underline !important;
    }
    
    /* Premium Cards (Glassmorphism style) */
    .card-glass {
        background: rgba(255, 255, 255, 0.7);
        backdrop-filter: blur(12px);
        -webkit-backdrop-filter: blur(12px);
        border: 1px solid rgba(255, 255, 255, 0.45);
        border-radius: 16px;
        padding: 1.5rem;
        box-shadow: 0 8px 32px 0 rgba(31, 38, 135, 0.05);
        transition: all 0.3s ease-in-out;
        margin-bottom: 1rem;
    }
    
    .card-glass:hover {
        transform: translateY(-4px);
        box-shadow: 0 12px 40px 0 rgba(31, 38, 135, 0.08);
        border-color: rgba(25, 118, 210, 0.3);
    }
    
    /* Custom KPI Cards */
    .kpi-container {
        display: flex;
        justify-content: space-between;
        gap: 1rem;
        margin-bottom: 2rem;
        flex-wrap: wrap;
    }
    
    .kpi-card {
        flex: 1;
        min-width: 180px;
        background: linear-gradient(135deg, rgba(255,255,255,0.8) 0%, rgba(240,244,248,0.8) 100%);
        border: 1px solid rgba(255, 255, 255, 0.6);
        border-radius: 16px;
        padding: 1.25rem 1.5rem;
        box-shadow: 0 4px 20px 0 rgba(31, 38, 135, 0.03);
        transition: transform 0.2s ease;
        position: relative;
        overflow: hidden;
    }
    
    .kpi-card:hover {
        transform: scale(1.02);
    }
    
    .kpi-card::before {
        content: '';
        position: absolute;
        top: 0;
        left: 0;
        width: 4px;
        height: 100%;
        background: #1976d2;
    }
    
    .kpi-card.green::before {
        background: #2e7d32;
    }
    
    .kpi-card.purple::before {
        background: #6a1b9a;
    }
    
    .kpi-card.orange::before {
        background: #ef6c00;
    }
    
    .kpi-title {
        font-size: 0.85rem;
        text-transform: uppercase;
        letter-spacing: 0.05em;
        color: #78909c;
        margin-bottom: 0.25rem;
        font-weight: 600;
    }
    
    .kpi-value {
        font-size: 2rem;
        font-weight: 700;
        color: #1a237e;
        line-height: 1.1;
    }
    
    .kpi-desc {
        font-size: 0.75rem;
        color: #90a4ae;
        margin-top: 0.25rem;
    }
    
    /* Alert cards for duplicates */
    .alert-card-warning {
        background: rgba(255, 243, 205, 0.85);
        border: 1px solid rgba(255, 238, 186, 0.9);
        color: #856404;
        border-radius: 12px;
        padding: 1rem;
        margin-bottom: 1rem;
        display: flex;
        align-items: center;
        gap: 0.75rem;
        font-size: 0.9rem;
    }
    
    /* Calendar Saturday view */
    .calendar-grid {
        display: grid;
        grid-template-columns: repeat(auto-fit, minmax(220px, 1fr));
        gap: 1.25rem;
        margin-top: 0px !important;
    }
    
    /* ---- Saturday Column Card Styling ---- */
    div[data-testid="stColumn"]:has(.saturday-col-marker) {
        background: #f8fafc !important;
        border: 1px solid #e2e8f0 !important;
        border-radius: 12px !important;
        padding: 0.8rem !important;
        box-shadow: 0 1px 2px rgba(0, 0, 0, 0.02) !important;
        transition: border-color 0.2s, box-shadow 0.2s !important;
        box-sizing: border-box !important;
    }
    
    div[data-testid="stColumn"]:has(.saturday-col-marker):hover {
        border-color: #cbd5e1 !important;
        box-shadow: 0 2px 6px rgba(0, 0, 0, 0.05) !important;
    }
    
    /* Ocultar el marcador de columna de sábados y fecha */
    div[data-testid="stElementContainer"]:has(.saturday-col-marker),
    div[data-testid="stElementContainer"]:has(.date-header-marker) {
        display: none !important;
        height: 0px !important;
        margin: 0 !important;
        padding: 0 !important;
    }
    
    .sat-header {
        font-size: 0.95rem;
        font-weight: 700;
        color: #17243D !important;
        background-color: #F0FBFB !important;
        border: 1.5px solid #ccebee !important;
        box-shadow: 0 2px 6px rgba(23, 36, 61, 0.06) !important;
        padding: 0.6rem;
        border-radius: 8px;
        margin-bottom: 0.75rem;
        text-align: center;
    }
    
    .sat-header.holiday {
        color: #d32f2f;
        border-bottom-color: #ffcdd2;
    }
    
    .name-badge {
        font-size: 0.8rem;
        background-color: #f1f8e9;
        color: #33691e;
        padding: 0.35rem 0.65rem;
        border-radius: 8px;
        margin-bottom: 0.35rem;
        font-weight: 500;
        text-align: center;
        border: 1px solid #dcedc8;
        word-break: break-word;
        transition: all 0.15s;
        position: relative;
        overflow: visible;
        cursor: default;
    }
    
    .name-badge:hover {
        background-color: #dcedc8;
        transform: scale(1.02);
        z-index: 10;
    }
    
    /* Indicator dot when badge has an observation */
    .name-badge.has-obs::before {
        content: '';
        position: absolute;
        top: -3px;
        right: -3px;
        width: 8px;
        height: 8px;
        background: #1976d2;
        border-radius: 50%;
        border: 1.5px solid white;
        box-shadow: 0 1px 4px rgba(25,118,210,0.4);
    }
    
    /* Tooltip box shown on hover */
    .name-badge.has-obs:hover::after {
        content: attr(data-obs);
        position: absolute;
        bottom: calc(100% + 8px);
        left: 50%;
        transform: translateX(-50%);
        background: #1e293b;
        color: #e2e8f0;
        font-size: 0.75rem;
        font-weight: 400;
        padding: 0.45rem 0.75rem;
        border-radius: 8px;
        white-space: normal;
        word-break: break-word;
        min-width: 160px;
        max-width: 240px;
        text-align: left;
        box-shadow: 0 8px 24px rgba(0,0,0,0.25);
        z-index: 9999;
        pointer-events: none;
        line-height: 1.4;
        border: 1px solid rgba(255,255,255,0.08);
    }
    
    /* Tooltip arrow */
    .name-badge.has-obs:hover::before {
        content: '';
        position: absolute;
        bottom: calc(100% + 2px);
        left: 50%;
        transform: translateX(-50%);
        border: 5px solid transparent;
        border-top-color: #1e293b;
        width: 0;
        height: 0;
        background: none;
        border-radius: 0;
        box-shadow: none;
        z-index: 9999;
    }
    
    .name-badge.duplicate {
        background-color: #ffebee;
        color: #c62828;
        border-color: #ffcdd2;
        font-weight: 600;
    }
    
    /* Highlight for saturdays with modifications */
    .saturday-col.changed-shift {
        box-shadow: 0 4px 15px rgba(13, 71, 161, 0.08) !important;
    }
    
    .sat-header.changed-shift-header {
        /* Keep it same as normal header to avoid full red column */
    }
    
    .changed-label {
        display: inline-block;
        font-size: 0.7rem;
        font-weight: 700;
        background-color: #ffcdd2;
        color: #b71c1c;
        padding: 0.15rem 0.45rem;
        border-radius: 4px;
        letter-spacing: 0.03em;
        margin-bottom: 0.5rem;
        text-align: center;
    }
    
    /* ---- Doctor Name Badge with built-in hover tooltip ---- */
    .doc-btn-wrap {
        position: relative;
        width: 100%;
        margin-bottom: 0px;
    }

    /* The clickable name badge */
    .doc-name-badge {
        display: flex;
        align-items: center;
        justify-content: center;
        gap: 6px;
        width: 100%;
        box-sizing: border-box;
        padding: 0.22rem 0.5rem;
        border-radius: 8px;
        font-size: 0.8rem;
        font-weight: 500;
        font-family: 'Plus Jakarta Sans', sans-serif;
        cursor: pointer;
        transition: background 0.18s, border-color 0.18s, transform 0.12s;
        text-align: center;
        word-break: break-word;
        line-height: 1.3;
        /* Default appearance matches Streamlit secondary button */
        background: white;
        color: #262730;
        border: 1px solid rgba(49,51,63,0.2);
        box-shadow: 0 1px 2px rgba(0,0,0,0.04);
        text-decoration: none;
    }

    /* Badge with observation indicator */
    .doc-name-badge.has-obs {
        border-color: rgba(25,118,210,0.35);
        background: rgba(25,118,210,0.03);
    }

    /* Small blue dot indicator when has obs */
    .doc-name-badge.has-obs .obs-dot {
        display: inline-block;
        width: 7px;
        height: 7px;
        border-radius: 50%;
        background: #1976d2;
        flex-shrink: 0;
        box-shadow: 0 0 4px rgba(25,118,210,0.5);
    }

    .doc-name-badge .obs-dot {
        display: none;
    }

    .doc-name-badge:hover,
    .doc-name-badge.has-obs:hover {
        background: #f8fafc !important;
        background-color: #f8fafc !important;
        border-color: #0f9a9b !important;
        color: #0f172a !important;
        transform: scale(1.01);
    }

    .doc-name-badge:hover *,
    .doc-name-badge.has-obs:hover * {
        color: #0f172a !important;
    }

    /* Resaltar resultado de búsqueda */
    .doc-name-badge.search-highlight {
        background-color: #fff8e1;
        border-color: #ffc107;
        color: #ff8f00;
        box-shadow: 0 0 12px rgba(255, 193, 7, 0.4);
        transform: scale(1.03);
        z-index: 5;
        font-weight: 700;
    }
    
    .doc-name-badge.search-highlight:hover {
        background-color: #ffecb3;
        color: #e65100;
    }

    /* Tooltip box – hidden by default */
    .doc-obs-tooltip {
        visibility: hidden;
        opacity: 0;
        position: absolute;
        z-index: 9999;
        bottom: calc(100% + 8px);
        left: 50%;
        transform: translateX(-50%);
        width: 240px;
        background: #1e293b;
        color: #f8fafc;
        border-radius: 10px;
        padding: 0.65rem 0.8rem;
        font-size: 0.72rem;
        line-height: 1.45;
        text-align: left;
        pointer-events: none;
        box-shadow: 0 10px 25px rgba(0,0,0,0.35);
        border: 1px solid rgba(255,255,255,0.1);
        transition: opacity 0.18s ease, visibility 0.18s ease;
        white-space: normal;
        word-break: break-word;
    }
    
    /* Custom Search Bar */
    .custom-search-marker {
        display: none;
    }

    /* Fila de búsqueda sin recuadro de borde */
    div[data-testid="stHorizontalBlock"]:has(.search-label) {
        background-color: transparent !important;
        border: none !important;
        border-radius: 0px !important;
        padding: 0.35rem 0rem !important;
        align-items: center !important;
        justify-content: center !important;
        margin-bottom: 0.25rem !important;
        box-shadow: none !important;
    }
    
    /* Ocultar por completo el contenedor del marcador para que no ocupe espacio vertical */
    div[data-testid="stElementContainer"]:has(.columns-card-marker) {
        display: none !important;
        height: 0px !important;
        margin: 0 !important;
        padding: 0 !important;
    }

    /* Ocultar por completo contenedores de iframes con height 0 para eliminar espacio vertical vacío */
    div[data-testid="stElementContainer"]:has(iframe[height="0"]),
    div[data-testid="stElementContainer"]:has(iframe[style*="height: 0px"]),
    iframe[height="0"] {
        display: none !important;
        height: 0px !important;
        margin: 0px !important;
        padding: 0px !important;
    }

    /* Contenedor de columnas como una tarjeta interna premium (recuadro de la tabla de turnos) */
    div[data-testid="stVerticalBlock"]:has(.columns-card-marker):not(:has(.info-notice-card)):not(:has(.custom-search-marker)),
    div[data-testid="stLayoutWrapper"]:has(.columns-card-marker):not(:has(.info-notice-card)):not(:has(.custom-search-marker)) {
        background-color: #ffffff !important;
        border-radius: 12px !important;
        padding: 0.25rem 1rem 1rem 1rem !important;
        margin-top: -1.25rem !important;
        margin-bottom: 0.75rem !important;
        box-shadow: 0 1px 3px rgba(0, 0, 0, 0.03) !important;
    }
    
    /* ---- Calendar Grid: compactar elementos ---- */
    div[data-testid="stColumn"]:has(.saturday-col-marker) div[data-testid="stVerticalBlock"] {
        gap: 0.25rem !important;
    }
    div[data-testid="stColumn"]:has(.saturday-col-marker) button {
        min-height: unset !important;
        height: auto !important;
    }
    /* Resolver el margen negativo de Streamlit en Markdown que causa el solapamiento */
    div[data-testid="stColumn"]:has(.saturday-col-marker) div[data-testid="stMarkdownContainer"] {
        margin-bottom: 0px !important;
    }
    
    div[data-testid="stHorizontalBlock"]:has(.search-label) div[data-testid="column"] {
        display: flex !important;
        flex-direction: column !important;
        justify-content: center !important;
        align-items: stretch !important;
    }
    
    /* Resetear todos los contenedores intermedios de Streamlit en la fila de búsqueda */
    div[data-testid="stHorizontalBlock"]:has(.search-label) div[data-testid="stElementContainer"] {
        margin: 0 !important;
        padding: 0 !important;
        display: flex !important;
        flex-direction: column !important;
        justify-content: center !important;
    }
    
    div[data-testid="stHorizontalBlock"]:has(.search-label) div[data-testid="stMarkdownContainer"],
    div[data-testid="stHorizontalBlock"]:has(.search-label) div[data-testid="stMarkdownContainer"] p {
        margin: 0 !important;
        padding: 0 !important;
    }
    
    /* Contenedor del Buscador (Estado por defecto con borde verde agua / menta suave) */
    div[data-testid="stHorizontalBlock"]:has(.search-label) div[data-testid="stTextInput"],
    div[data-testid="stTextInput"]:has(input[aria-label="Buscador"]),
    /* Contenedor del Buscador (Estado por defecto con borde verde agua / menta suave) */
    div[data-testid="stHorizontalBlock"]:has(.search-label) div[data-testid="stTextInput"],
    div[data-testid="stTextInput"]:has(input[aria-label="Buscador"]),
    div[data-testid="column"]:has(.custom-search-marker) div[data-testid="stTextInput"],
    div[data-testid="stColumn"]:has(.custom-search-marker) div[data-testid="stTextInput"] {
        margin: 0 !important;
        padding: 0 !important;
        width: 100% !important;
        max-width: 340px !important;
    }
    
    div[data-testid="stHorizontalBlock"]:has(.search-label) div[data-testid="stTextInput"] div[data-baseweb="input"],
    div[data-testid="stTextInput"]:has(input[aria-label="Buscador"]) div[data-baseweb="input"],
    div[data-testid="column"]:has(.custom-search-marker) div[data-baseweb="input"],
    div[data-testid="stColumn"]:has(.custom-search-marker) div[data-baseweb="input"] {
        background-color: #ffffff !important;
        background: #ffffff !important;
        border-radius: 14px !important;
        border: 1.5px solid #5ec2ba !important;
        box-shadow: none !important;
        height: 36px !important;
        min-height: 36px !important;
        max-height: 38px !important;
        width: 100% !important;
        max-width: 340px !important;
        margin: 0 auto !important;
        transition: border-color 0.2s ease, box-shadow 0.2s ease !important;
        box-sizing: border-box !important;
    }
    
    /* Estado Hover del Buscador */
    div[data-testid="stHorizontalBlock"]:has(.search-label) div[data-testid="stTextInput"] div[data-baseweb="input"]:hover,
    div[data-testid="stTextInput"]:has(input[aria-label="Buscador"]) div[data-baseweb="input"]:hover,
    div[data-testid="column"]:has(.custom-search-marker) div[data-baseweb="input"]:hover,
    div[data-testid="stColumn"]:has(.custom-search-marker) div[data-baseweb="input"]:hover {
        border-color: #0f9a9b !important;
    }
    
    /* Estado Focus / Activo del Buscador (Borde verde agua intenso + resplandor suave) */
    div[data-testid="stHorizontalBlock"]:has(.search-label) div[data-testid="stTextInput"] div[data-baseweb="input"]:focus-within,
    div[data-testid="stTextInput"]:has(input[aria-label="Buscador"]) div[data-baseweb="input"]:focus-within,
    div[data-testid="column"]:has(.custom-search-marker) div[data-baseweb="input"]:focus-within,
    div[data-testid="stColumn"]:has(.custom-search-marker) div[data-baseweb="input"]:focus-within {
        border-color: #0f9a9b !important;
        box-shadow: 0 0 0 3px rgba(15, 154, 155, 0.18) !important;
    }

    div[data-testid="stHorizontalBlock"]:has(.search-label) div[data-testid="stTextInput"] div[data-baseweb="input"] > div,
    div[data-testid="stTextInput"]:has(input[aria-label="Buscador"]) div[data-baseweb="input"] > div,
    div[data-testid="column"]:has(.custom-search-marker) div[data-baseweb="input"] > div,
    div[data-testid="stColumn"]:has(.custom-search-marker) div[data-baseweb="input"] > div {
        background-color: transparent !important;
        border: none !important;
        border-radius: 14px !important;
        height: 100% !important;
        margin: 0 !important;
        padding: 0 !important;
    }
    
    /* Input interno con icono de lupa estilizado */
    div[data-testid="stHorizontalBlock"]:has(.search-label) div[data-testid="stTextInput"] input,
    div[data-testid="stTextInput"]:has(input[aria-label="Buscador"]) input,
    div[data-testid="column"]:has(.custom-search-marker) input,
    div[data-testid="stColumn"]:has(.custom-search-marker) input {
        height: 100% !important;
        min-height: 34px !important;
        max-height: 36px !important;
        box-sizing: border-box !important;
        margin: 0 !important;
        background-color: transparent !important;
        border: none !important;
        outline: none !important;
        box-shadow: none !important;
        border-radius: 14px !important;
        padding-left: 36px !important;
        padding-right: 12px !important;
        background-image: url('data:image/svg+xml;utf8,<svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="%230f9a9b" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><circle cx="11" cy="11" r="7"></circle><line x1="21" y1="21" x2="16" y2="16"></line></svg>') !important;
        background-repeat: no-repeat !important;
        background-position: 11px center !important;
        background-size: 16px 16px !important;
        font-family: 'Outfit', sans-serif !important;
        font-size: 0.92rem !important;
        font-weight: 500 !important;
        color: #0f172a !important;
    }

    div[data-testid="stHorizontalBlock"]:has(.search-label) div[data-testid="stTextInput"] input:focus,
    div[data-testid="stTextInput"]:has(input[aria-label="Buscador"]) input:focus,
    div[data-testid="column"]:has(.custom-search-marker) input:focus,
    div[data-testid="stColumn"]:has(.custom-search-marker) input:focus {
        border: none !important;
        outline: none !important;
        box-shadow: none !important;
    }
    
    div[data-testid="stHorizontalBlock"]:has(.search-label) button {
        height: 32px !important;
        min-height: 32px !important;
        max-height: 32px !important;
        width: 32px !important;
        min-width: 32px !important;
        max-width: 32px !important;
        box-sizing: border-box !important;
        margin: 0 !important;
        padding: 0 !important;
        border-radius: 8px !important;
    }
    
    .search-label {
        display: flex;
        align-items: center;
        justify-content: flex-end;
        height: 32px;
        font-weight: 500;
        color: #7f8fa6;
        font-size: 0.88rem;
        margin: 0 !important;
        padding: 0 !important;
        line-height: 32px !important;
    }
    
    .search-label p {
        margin: 0 !important;
        padding: 0 !important;
        line-height: 32px !important;
    }

    /* Buscador Centrado y Resaltado Reactivo en Vivo */
    div[data-testid="column"]:has(.custom-search-marker),
    div[data-testid="stColumn"]:has(.custom-search-marker) {
        display: flex !important;
        justify-content: center !important;
        align-items: center !important;
        width: 100% !important;
    }

    /* Fila de buscador + botón deshacer juntos */
    div[data-testid="column"]:has(.custom-search-marker) div[data-testid="stHorizontalBlock"],
    div[data-testid="stColumn"]:has(.custom-search-marker) div[data-testid="stHorizontalBlock"] {
        display: flex !important;
        flex-direction: row !important;
        align-items: center !important;
        justify-content: center !important;
        gap: 8px !important;
        width: 100% !important;
        max-width: 390px !important;
        margin: 0 auto !important;
    }

    div[data-testid="column"]:has(.custom-search-marker) div[data-testid="stHorizontalBlock"] div[data-testid="column"]:first-child,
    div[data-testid="column"]:has(.custom-search-marker) div[data-testid="stHorizontalBlock"] div[data-testid="stColumn"]:first-child,
    div[data-testid="stColumn"]:has(.custom-search-marker) div[data-testid="stHorizontalBlock"] div[data-testid="column"]:first-child,
    div[data-testid="stColumn"]:has(.custom-search-marker) div[data-testid="stHorizontalBlock"] div[data-testid="stColumn"]:first-child {
        flex: 1 1 auto !important;
        min-width: 0 !important;
        max-width: 340px !important;
    }

    div[data-testid="column"]:has(.custom-search-marker) div[data-testid="stHorizontalBlock"] div[data-testid="column"]:last-child,
    div[data-testid="column"]:has(.custom-search-marker) div[data-testid="stHorizontalBlock"] div[data-testid="stColumn"]:last-child,
    div[data-testid="stColumn"]:has(.custom-search-marker) div[data-testid="stHorizontalBlock"] div[data-testid="column"]:last-child,
    div[data-testid="stColumn"]:has(.custom-search-marker) div[data-testid="stHorizontalBlock"] div[data-testid="stColumn"]:last-child {
        flex: 0 0 36px !important;
        width: 36px !important;
        min-width: 36px !important;
        max-width: 36px !important;
    }

    /* Botón Deshacer Último Movimiento al lado del buscador (Estético, #F0FBFB y solo flecha) */
    div[class*="st-key-btn_deshacer_ultimo_cambio"] {
        width: 36px !important;
        min-width: 36px !important;
        max-width: 36px !important;
        height: 36px !important;
        min-height: 36px !important;
        max-height: 36px !important;
        margin: 0 !important;
        padding: 0 !important;
        display: flex !important;
        align-items: center !important;
        justify-content: center !important;
    }

    div[class*="st-key-btn_deshacer_ultimo_cambio"] button {
        background: #F0FBFB url("data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='none' stroke='%230f9a9b' stroke-width='2.4' stroke-linecap='round' stroke-linejoin='round'><polyline points='1 4 1 10 7 10'></polyline><path d='M3.51 15a9 9 0 1 0 2.13-9.36L1 10'></path></svg>") no-repeat center !important;
        background-color: #F0FBFB !important;
        background-size: 18px 18px !important;
        border: 1.5px solid #ccebee !important;
        border-radius: 12px !important;
        box-shadow: 0 2px 6px rgba(23, 36, 61, 0.05) !important;
        width: 36px !important;
        min-width: 36px !important;
        max-width: 36px !important;
        height: 36px !important;
        min-height: 36px !important;
        max-height: 36px !important;
        padding: 0 !important;
        margin: 0 !important;
        cursor: pointer !important;
        display: flex !important;
        align-items: center !important;
        justify-content: center !important;
        transition: all 0.2s ease !important;
    }

    div[class*="st-key-btn_deshacer_ultimo_cambio"] button * {
        display: none !important;
    }

    div[class*="st-key-btn_deshacer_ultimo_cambio"] button:hover {
        background-color: #e2f7f7 !important;
        border-color: #a3e0e5 !important;
        transform: translateY(-1px) !important;
        box-shadow: 0 4px 10px rgba(15, 154, 155, 0.15) !important;
        background-image: url("data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='none' stroke='%230a6c6d' stroke-width='2.5' stroke-linecap='round' stroke-linejoin='round'><polyline points='1 4 1 10 7 10'></polyline><path d='M3.51 15a9 9 0 1 0 2.13-9.36L1 10'></path></svg>") !important;
    }

    div[class*="st-key-btn_deshacer_ultimo_cambio"] button:active {
        background-color: #d5f2f2 !important;
        transform: translateY(0px) !important;
        box-shadow: 0 1px 3px rgba(15, 154, 155, 0.1) !important;
    }

    div[data-testid="column"]:has(.custom-search-marker) div[data-testid="stTextInput"],
    div[data-testid="stColumn"]:has(.custom-search-marker) div[data-testid="stTextInput"] {
        width: 100% !important;
        max-width: 340px !important;
        margin: 0 auto !important;
    }

    /* Ocultar cualquier texto placeholder en el buscador centrado */
    div[data-testid="column"]:has(.custom-search-marker) input::placeholder,
    div[data-testid="stColumn"]:has(.custom-search-marker) input::placeholder,
    input[aria-label="Buscador"]::placeholder {
        color: transparent !important;
        opacity: 0 !important;
        visibility: hidden !important;
    }

    /* Ocultar tooltip de instrucciones nativo de Streamlit ("Press Enter to apply") */
    [data-testid="stTextInputInstructions"],
    div[data-testid="stTextInputInstructions"],
    .stTextInputInstructions,
    div[data-testid="InputInstructions"],
    div[data-testid="stTextInput"] div[data-baseweb="popover"],
    div[data-testid="stTextInput"] div[data-baseweb="tooltip"],
    div[data-testid="stTextInput"] ul[role="listbox"] {
        display: none !important;
        visibility: hidden !important;
        opacity: 0 !important;
        height: 0px !important;
        min-height: 0px !important;
        max-height: 0px !important;
        width: 0px !important;
        margin: 0 !important;
        padding: 0 !important;
        border: none !important;
        pointer-events: none !important;
        overflow: hidden !important;
    }

    /* Resaltado destacado de médico coincidente con la búsqueda en tiempo real */
    button.search-highlight-active,
    .doc-name-badge.search-highlight-active,
    div[data-testid="stColumn"]:has(.saturday-col-marker) button.search-highlight-active {
        background-color: #e6f7f6 !important;
        background: #e6f7f6 !important;
        border: 1.5px solid #0f9a9b !important;
        border-color: #0f9a9b !important;
        box-shadow: 0 2px 10px rgba(15, 154, 155, 0.28) !important;
        opacity: 1 !important;
        color: #0f4c4c !important;
        font-weight: 700 !important;
        transform: translateY(-1px) !important;
        transition: background-color 150ms ease, border-color 150ms ease, color 150ms ease, box-shadow 150ms ease, transform 120ms cubic-bezier(0.23, 1, 0.32, 1) !important;
    }

    button.search-highlight-active *,
    button.search-highlight-active p,
    button.search-highlight-active span,
    .doc-name-badge.search-highlight-active span {
        color: #0f4c4c !important;
        font-weight: 700 !important;
    }

    .search-dimmed {
        opacity: 0.28 !important;
        filter: grayscale(40%) !important;
        transition: opacity 0.15s ease !important;
    }

    /* Ocultar puente de comunicación Drag & Drop fuera de pantalla (sin display:none para que React reciba eventos) */
    .drag-drop-bridge-container,
    div.drag-drop-bridge-container,
    div[class*="st-key-bridge_drag_drop_payload"],
    div[class*="st-key-btn_trigger_drag_drop"],
    div[data-testid="stElementContainer"]:has(div[class*="st-key-bridge_drag_drop_payload"]),
    div[data-testid="stElementContainer"]:has(div[class*="st-key-btn_trigger_drag_drop"]),
    div[data-testid="stElementContainer"]:has(.drag-drop-bridge-container),
    div[data-testid="stElementContainer"]:has(input[aria-label="dd_bridge_input"]),
    div[data-testid="stElementContainer"]:has(button[data-testid*="btn_trigger_drag_drop"]) {
        position: fixed !important;
        left: -9999px !important;
        top: -9999px !important;
        width: 1px !important;
        height: 1px !important;
        min-height: 0px !important;
        max-height: 1px !important;
        margin: 0 !important;
        padding: 0 !important;
        pointer-events: none !important;
        opacity: 0 !important;
        overflow: hidden !important;
    }

    .doc-admin-card-wrap,
    div[data-testid="stElementContainer"]:has(.doc-admin-card-wrap) {
        display: none !important;
        visibility: hidden !important;
        height: 0px !important;
        min-height: 0px !important;
        max-height: 0px !important;
        width: 0px !important;
        margin: 0 !important;
        padding: 0 !important;
        position: absolute !important;
        left: -9999px !important;
        top: -9999px !important;
        pointer-events: none !important;
        opacity: 0 !important;
        overflow: hidden !important;
    }

    /* Tarjetas de médico arrastrables en modo Administrador */
    div[data-testid="stColumn"]:has(.saturday-col-marker) button.doc-draggable-card,
    button.doc-draggable-card {
        cursor: grab !important;
        user-select: none !important;
        -webkit-user-drag: element !important;
    }

    div[data-testid="stColumn"]:has(.saturday-col-marker) button.doc-draggable-card:active,
    button.doc-draggable-card:active {
        cursor: grabbing !important;
    }

    /* Estado visual mientras la tarjeta se está arrastrando (optimizado sin transform para evitar tirones) */
    .doc-card-dragging,
    button.doc-card-dragging {
        opacity: 0.45 !important;
        border: 2px dashed #0f9a9b !important;
        background-color: #e6f7f6 !important;
        box-shadow: 0 4px 14px rgba(15, 154, 155, 0.2) !important;
    }

    /* Clase para ocultar elementos instantáneamente en la búsqueda reactiva sin recalcular layouts pesados */
    .search-card-hidden {
        display: none !important;
    }

    /* Ocultar botón 'Manage app' de Streamlit Cloud y elementos de hosting */
    [data-testid="manage-app-button"],
    .stAppDeployButton,
    div[class*="manageApp"],
    div[class*="ManageApp"],
    div[class*="manage-app"],
    div[class*="floatingMenu"],
    div[data-testid="stStatusWidget"],
    #manage-app-button,
    button[aria-label="Manage app"],
    a[href*="streamlit.io/cloud"],
    .viewerBadge_container,
    [data-testid="viewerBadge"] {
        display: none !important;
        visibility: hidden !important;
        opacity: 0 !important;
        pointer-events: none !important;
        width: 0 !important;
        height: 0 !important;
        margin: 0 !important;
        padding: 0 !important;
    }

    /* Indicador flotante inmediato al soltar una tarjeta */
    .drag-drop-loading-pill {
        position: fixed !important;
        bottom: 28px !important;
        right: 28px !important;
        z-index: 99999 !important;
        background: #17243D !important;
        color: #ffffff !important;
        padding: 10px 18px !important;
        border-radius: 24px !important;
        font-family: 'Outfit', sans-serif !important;
        font-size: 0.88rem !important;
        font-weight: 600 !important;
        box-shadow: 0 4px 18px rgba(0,0,0,0.25) !important;
        display: flex !important;
        align-items: center !important;
        gap: 8px !important;
        pointer-events: none !important;
        animation: fadeInPill 150ms cubic-bezier(0.23, 1, 0.32, 1) 0ms both !important;
    }
    @keyframes fadeInPill {
        from { opacity: 0; transform: translateY(10px); }
        to { opacity: 1; transform: translateY(0); }
    }

    /* Indicador sutil de columnas destino disponibles (sin salto de borde de 2px) */
    .saturday-col-droppable-hint {
        border: 1px dashed #0f9a9b !important;
        outline: 2px dashed #0f9a9b !important;
        outline-offset: -2px !important;
        border-radius: 12px !important;
        background-color: #f0fbfb !important;
        transition: background-color 140ms cubic-bezier(0.23, 1, 0.32, 1), outline-color 140ms cubic-bezier(0.23, 1, 0.32, 1) !important;
    }

    /* Columna de sábado bloqueada porque pertenece a la misma secuencia quincenal o el médico ya trabaja allí */
    div[data-testid="stColumn"].saturday-col-blocked-sequence,
    div[data-testid="column"].saturday-col-blocked-sequence,
    .saturday-col-blocked-sequence {
        opacity: 0.42 !important;
        border: 1px dashed #cbd5e1 !important;
        outline: 2px dashed #cbd5e1 !important;
        outline-offset: -2px !important;
        background-color: #f1f5f9 !important;
        border-radius: 12px !important;
        cursor: not-allowed !important;
        transition: opacity 140ms cubic-bezier(0.23, 1, 0.32, 1), background-color 140ms cubic-bezier(0.23, 1, 0.32, 1) !important;
    }

    /* Zona de soltado activa (cuando el cursor entra en una columna destino válida) */
    div[data-testid="stColumn"].saturday-col-drop-active:not(.saturday-col-blocked-sequence),
    div[data-testid="column"].saturday-col-drop-active:not(.saturday-col-blocked-sequence) {
        background-color: #e6f7f6 !important;
        border: 1px solid #0f9a9b !important;
        outline: 2px dashed #0f9a9b !important;
        outline-offset: -2px !important;
        border-radius: 12px !important;
        box-shadow: 0 0 16px rgba(15, 154, 155, 0.28) !important;
        transition: background-color 120ms cubic-bezier(0.23, 1, 0.32, 1), box-shadow 120ms cubic-bezier(0.23, 1, 0.32, 1) !important;
    }

    /* Estilos para los botones con fondo blanco por defecto y color en hover/active/focus */
    
    /* Ocultar marcadores de botones de búsqueda */
    div[data-testid="stElementContainer"]:has(.search-btn-marker),
    div[data-testid="stElementContainer"]:has(.clear-btn-marker),
    div[data-testid="stElementContainer"]:has(.refresh-btn-marker) {
        display: none !important;
        height: 0px !important;
        margin: 0px !important;
        padding: 0px !important;
    }

    /* 1. Botón de Buscar (Degradado Azul) */
    div[data-testid="stColumn"]:has(.search-btn-marker) button {
        background: url('data:image/svg+xml;utf8,<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 16 16" fill="%23ffffff"><path d="M11.742 10.344a6.5 6.5 0 1 0-1.397 1.398h-.001c.03.04.062.078.098.115l3.85 3.85a1 1 0 0 0 1.415-1.414l-3.85-3.85a1.007 1.007 0 0 0-.115-.1zM12 6.5a5.5 5.5 0 1 1-11 0 5.5 5.5 0 0 1 11 0z"/></svg>') center / 1rem no-repeat, linear-gradient(180deg, #1b8dfd 0%, #0866ea 100%) !important;
        border: none !important;
        border-radius: 8px !important;
        box-shadow: 0 3px 10px rgba(8, 102, 234, 0.3) !important;
        transition: all 0.2s ease !important;
    }
    div[data-testid="stColumn"]:has(.search-btn-marker) button p {
        font-size: 0 !important; /* Oculta la letra original B */
    }
    div[data-testid="stColumn"]:has(.search-btn-marker) button:hover,
    div[data-testid="stColumn"]:has(.search-btn-marker) button:focus {
        background: url('data:image/svg+xml;utf8,<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 16 16" fill="%23ffffff"><path d="M11.742 10.344a6.5 6.5 0 1 0-1.397 1.398h-.001c.03.04.062.078.098.115l3.85 3.85a1 1 0 0 0 1.415-1.414l-3.85-3.85a1.007 1.007 0 0 0-.115-.1zM12 6.5a5.5 5.5 0 1 1-11 0 5.5 5.5 0 0 1 11 0z"/></svg>') center / 1rem no-repeat, linear-gradient(180deg, #2896ff 0%, #075cd4 100%) !important;
        box-shadow: 0 4px 14px rgba(8, 102, 234, 0.45) !important;
        transform: translateY(-1px) !important;
    }
    div[data-testid="stColumn"]:has(.search-btn-marker) button:active {
        background: url('data:image/svg+xml;utf8,<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 16 16" fill="%23ffffff"><path d="M11.742 10.344a6.5 6.5 0 1 0-1.397 1.398h-.001c.03.04.062.078.098.115l3.85 3.85a1 1 0 0 0 1.415-1.414l-3.85-3.85a1.007 1.007 0 0 0-.115-.1zM12 6.5a5.5 5.5 0 1 1-11 0 5.5 5.5 0 0 1 11 0z"/></svg>') center / 1rem no-repeat, linear-gradient(180deg, #0e7ae6 0%, #054eb8 100%) !important;
        transform: translateY(0px) !important;
        box-shadow: 0 2px 8px rgba(8, 102, 234, 0.3) !important;
    }
    
    /* 2. Botón de Limpiar (Degradado Rojo) */
    div[data-testid="stColumn"]:has(.clear-btn-marker) button {
        background: url('data:image/svg+xml;utf8,<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 16 16" fill="%23ffffff"><path d="M5.5 5.5A.5.5 0 0 1 6 6v6a.5.5 0 0 1-1 0V6a.5.5 0 0 1 .5-.5m2.5 0a.5.5 0 0 1 .5.5v6a.5.5 0 0 1-1 0V6a.5.5 0 0 1 .5-.5m3 .5a.5.5 0 0 0-1 0v6a.5.5 0 0 0 1 0z"/><path d="M14.5 3a1 1 0 0 1-1 1H13v9a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V4h-.5a1 1 0 0 1-1-1V2a1 1 0 0 1 1-1H6a1 1 0 0 1 1-1h2a1 1 0 0 1 1 1h3.5a1 1 0 0 1 1 1zM4.118 4 4 4.059V13a1 1 0 0 0 1 1h6a1 1 0 0 0 1-1V4.059L11.882 4zM2.5 3h11V2h-11z"/></svg>') center / 1rem no-repeat, linear-gradient(180deg, #ef4444 0%, #dc2626 100%) !important;
        border: none !important;
        border-radius: 8px !important;
        box-shadow: 0 3px 10px rgba(220, 38, 38, 0.3) !important;
        transition: all 0.2s ease !important;
    }
    div[data-testid="stColumn"]:has(.clear-btn-marker) button p {
        font-size: 0 !important; /* Oculta la letra original L */
    }
    div[data-testid="stColumn"]:has(.clear-btn-marker) button:hover,
    div[data-testid="stColumn"]:has(.clear-btn-marker) button:focus {
        background: url('data:image/svg+xml;utf8,<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 16 16" fill="%23ffffff"><path d="M5.5 5.5A.5.5 0 0 1 6 6v6a.5.5 0 0 1-1 0V6a.5.5 0 0 1 .5-.5m2.5 0a.5.5 0 0 1 .5.5v6a.5.5 0 0 1-1 0V6a.5.5 0 0 1 .5-.5m3 .5a.5.5 0 0 0-1 0v6a.5.5 0 0 0 1 0z"/><path d="M14.5 3a1 1 0 0 1-1 1H13v9a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V4h-.5a1 1 0 0 1-1-1V2a1 1 0 0 1 1-1H6a1 1 0 0 1 1-1h2a1 1 0 0 1 1 1h3.5a1 1 0 0 1 1 1zM4.118 4 4 4.059V13a1 1 0 0 0 1 1h6a1 1 0 0 0 1-1V4.059L11.882 4zM2.5 3h11V2h-11z"/></svg>') center / 1rem no-repeat, linear-gradient(180deg, #f87171 0%, #b91c1c 100%) !important;
        box-shadow: 0 4px 14px rgba(220, 38, 38, 0.45) !important;
        transform: translateY(-1px) !important;
    }
    div[data-testid="stColumn"]:has(.clear-btn-marker) button:active {
        background: url('data:image/svg+xml;utf8,<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 16 16" fill="%23ffffff"><path d="M5.5 5.5A.5.5 0 0 1 6 6v6a.5.5 0 0 1-1 0V6a.5.5 0 0 1 .5-.5m2.5 0a.5.5 0 0 1 .5.5v6a.5.5 0 0 1-1 0V6a.5.5 0 0 1 .5-.5m3 .5a.5.5 0 0 0-1 0v6a.5.5 0 0 0 1 0z"/><path d="M14.5 3a1 1 0 0 1-1 1H13v9a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V4h-.5a1 1 0 0 1-1-1V2a1 1 0 0 1 1-1H6a1 1 0 0 1 1-1h2a1 1 0 0 1 1 1h3.5a1 1 0 0 1 1 1zM4.118 4 4 4.059V13a1 1 0 0 0 1 1h6a1 1 0 0 0 1-1V4.059L11.882 4zM2.5 3h11V2h-11z"/></svg>') center / 1rem no-repeat, linear-gradient(180deg, #dc2626 0%, #991b1b 100%) !important;
        transform: translateY(0px) !important;
        box-shadow: 0 2px 8px rgba(220, 38, 38, 0.3) !important;
    }
    
    /* 3. Botón de Refrescar (Degradado Verde) */
    div[data-testid="stColumn"]:has(.refresh-btn-marker) button {
        background: url('data:image/svg+xml;utf8,<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 16 16" fill="%23ffffff"><path fill-rule="evenodd" d="M8 3a5 5 0 1 0 4.546 2.914.5.5 0 0 1 .908-.417A6 6 0 1 1 8 2z"/><path d="M8 4.466V.534a.25.25 0 0 1 .41-.192l2.36 1.966c.12.1.12.284 0 .384L8.41 4.658A.25.25 0 0 1 8 4.466"/></svg>') center / 1rem no-repeat, linear-gradient(180deg, #22c55e 0%, #15803d 100%) !important;
        border: none !important;
        border-radius: 8px !important;
        box-shadow: 0 3px 10px rgba(21, 128, 61, 0.3) !important;
        transition: all 0.2s ease !important;
    }
    div[data-testid="stColumn"]:has(.refresh-btn-marker) button p {
        font-size: 0 !important; /* Oculta la letra original R */
    }
    div[data-testid="stColumn"]:has(.refresh-btn-marker) button:hover,
    div[data-testid="stColumn"]:has(.refresh-btn-marker) button:focus {
        background: url('data:image/svg+xml;utf8,<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 16 16" fill="%23ffffff"><path fill-rule="evenodd" d="M8 3a5 5 0 1 0 4.546 2.914.5.5 0 0 1 .908-.417A6 6 0 1 1 8 2z"/><path d="M8 4.466V.534a.25.25 0 0 1 .41-.192l2.36 1.966c.12.1.12.284 0 .384L8.41 4.658A.25.25 0 0 1 8 4.466"/></svg>') center / 1rem no-repeat, linear-gradient(180deg, #34d399 0%, #166534 100%) !important;
        box-shadow: 0 4px 14px rgba(21, 128, 61, 0.45) !important;
        transform: translateY(-1px) !important;
    }
    div[data-testid="stColumn"]:has(.refresh-btn-marker) button:active {
        background: url('data:image/svg+xml;utf8,<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 16 16" fill="%23ffffff"><path fill-rule="evenodd" d="M8 3a5 5 0 1 0 4.546 2.914.5.5 0 0 1 .908-.417A6 6 0 1 1 8 2z"/><path d="M8 4.466V.534a.25.25 0 0 1 .41-.192l2.36 1.966c.12.1.12.284 0 .384L8.41 4.658A.25.25 0 0 1 8 4.466"/></svg>') center / 1rem no-repeat, linear-gradient(180deg, #15803d 0%, #14532d 100%) !important;
        transform: translateY(0px) !important;
        box-shadow: 0 2px 8px rgba(21, 128, 61, 0.3) !important;
    }

    /* Ocultar marcadores vacíos de botones de filtro */
    div[data-testid="stElementContainer"]:has(.filter-all-marker),
    div[data-testid="stElementContainer"]:has(.filter-normal-marker),
    div[data-testid="stElementContainer"]:has(.filter-comp-marker) {
        display: none !important;
        height: 0px !important;
        margin: 0px !important;
        padding: 0px !important;
    }

    /* Fila de Filtros Centrada y Unida (Juntalos y Centralos) */
    div[data-testid="stHorizontalBlock"]:has(.filter-all-marker),
    div[data-testid="stHorizontalBlock"]:has(.filter-row-marker),
    div[data-testid="stHorizontalBlock"]:has(.filter-normal-marker),
    div[data-testid="stHorizontalBlock"]:has(.filter-comp-marker) {
        display: flex !important;
        flex-direction: row !important;
        justify-content: center !important;
        align-items: center !important;
        gap: 0.5rem !important;
        margin: 0.2rem auto 0.2rem auto !important;
        width: 100% !important;
    }

    div[data-testid="stHorizontalBlock"]:has(.filter-all-marker) [data-testid="stColumn"],
    div[data-testid="stHorizontalBlock"]:has(.filter-all-marker) [data-testid="column"],
    div[data-testid="stHorizontalBlock"]:has(.filter-row-marker) [data-testid="stColumn"],
    div[data-testid="stHorizontalBlock"]:has(.filter-row-marker) [data-testid="column"],
    div[data-testid="stHorizontalBlock"]:has(.filter-normal-marker) [data-testid="stColumn"],
    div[data-testid="stHorizontalBlock"]:has(.filter-normal-marker) [data-testid="column"],
    div[data-testid="stHorizontalBlock"]:has(.filter-comp-marker) [data-testid="stColumn"],
    div[data-testid="stHorizontalBlock"]:has(.filter-comp-marker) [data-testid="column"] {
        flex: 0 0 auto !important;
        width: auto !important;
        min-width: unset !important;
        max-width: unset !important;
        padding: 0 !important;
        margin: 0 !important;
    }

    div[data-testid="stHorizontalBlock"]:has(.filter-all-marker) [data-testid="stElementContainer"],
    div[data-testid="stHorizontalBlock"]:has(.filter-row-marker) [data-testid="stElementContainer"],
    div[data-testid="stHorizontalBlock"]:has(.filter-normal-marker) [data-testid="stElementContainer"],
    div[data-testid="stHorizontalBlock"]:has(.filter-comp-marker) [data-testid="stElementContainer"] {
        width: auto !important;
        min-width: unset !important;
        max-width: unset !important;
        margin: 0 !important;
    }

    div[data-testid="stHorizontalBlock"]:has(.filter-all-marker) .stButton,
    div[data-testid="stHorizontalBlock"]:has(.filter-row-marker) .stButton,
    div[data-testid="stHorizontalBlock"]:has(.filter-normal-marker) .stButton,
    div[data-testid="stHorizontalBlock"]:has(.filter-comp-marker) .stButton {
        width: auto !important;
        min-width: unset !important;
        margin: 0 !important;
    }

    .filter-label-wrap {
        font-family: 'Outfit', sans-serif !important;
        font-size: 0.82rem !important;
        color: #64748b !important;
        font-weight: 700 !important;
        line-height: 28px !important;
        height: 28px !important;
        display: flex !important;
        align-items: center !important;
        padding-right: 0.25rem !important;
        white-space: nowrap !important;
        user-select: none !important;
    }

    /* 5. Botón de Filtro Todos (Degradado Azul) - Tamaño Compacto */
    div[data-testid="stColumn"]:has(.filter-all-marker) button,
    div[data-testid="column"]:has(.filter-all-marker) button {
        height: 28px !important;
        min-height: 28px !important;
        max-height: 28px !important;
        line-height: 26px !important;
        padding: 0 0.85rem !important;
        border-radius: 8px !important;
        width: auto !important;
        min-width: unset !important;
        max-width: unset !important;
        margin: 0 !important;
        box-sizing: border-box !important;
    }
    div[data-testid="stColumn"]:has(.filter-all-marker) button[data-testid*="secondary"],
    div[data-testid="column"]:has(.filter-all-marker) button[data-testid*="secondary"] {
        background-color: #ffffff !important;
        background: #ffffff !important;
        border: 1.5px solid #1b8dfd !important;
        transition: all 0.2s ease !important;
    }
    div[data-testid="stColumn"]:has(.filter-all-marker) button[data-testid*="secondary"] p,
    div[data-testid="column"]:has(.filter-all-marker) button[data-testid*="secondary"] p {
        color: #0866ea !important;
        transition: color 0.2s ease !important;
        margin: 0 !important;
        font-weight: 700 !important;
        font-size: 0.78rem !important;
        line-height: 26px !important;
    }
    div[data-testid="stColumn"]:has(.filter-all-marker) button[data-testid*="secondary"]:hover,
    div[data-testid="column"]:has(.filter-all-marker) button[data-testid*="secondary"]:hover {
        background: linear-gradient(180deg, #1b8dfd 0%, #0866ea 100%) !important;
        border-color: #0866ea !important;
        box-shadow: 0 4px 14px rgba(8, 102, 234, 0.3) !important;
        transform: translateY(-1px) !important;
    }
    div[data-testid="stColumn"]:has(.filter-all-marker) button[data-testid*="secondary"]:hover p,
    div[data-testid="column"]:has(.filter-all-marker) button[data-testid*="secondary"]:hover p {
        color: #ffffff !important;
    }
    div[data-testid="stColumn"]:has(.filter-all-marker) button[data-testid*="primary"],
    div[data-testid="column"]:has(.filter-all-marker) button[data-testid*="primary"] {
        background: linear-gradient(180deg, #1b8dfd 0%, #0866ea 100%) !important;
        background-color: #0866ea !important;
        border: none !important;
        box-shadow: 0 4px 14px rgba(8, 102, 234, 0.35) !important;
        transition: all 0.2s ease !important;
        text-shadow: 0 1px 2px rgba(0, 0, 0, 0.15) !important;
    }
    div[data-testid="stColumn"]:has(.filter-all-marker) button[data-testid*="primary"] p,
    div[data-testid="column"]:has(.filter-all-marker) button[data-testid*="primary"] p {
        color: #ffffff !important;
        margin: 0 !important;
        font-weight: 700 !important;
        font-size: 0.78rem !important;
        line-height: 26px !important;
    }
    div[data-testid="stColumn"]:has(.filter-all-marker) button[data-testid*="primary"]:hover,
    div[data-testid="column"]:has(.filter-all-marker) button[data-testid*="primary"]:hover {
        background: linear-gradient(180deg, #2896ff 0%, #075cd4 100%) !important;
        box-shadow: 0 6px 18px rgba(8, 102, 234, 0.5) !important;
        transform: translateY(-1px) !important;
    }

    /* 6. Botón de Filtro Normal (Degradado Verde) - Tamaño Compacto */
    div[data-testid="stColumn"]:has(.filter-normal-marker) button,
    div[data-testid="column"]:has(.filter-normal-marker) button {
        height: 28px !important;
        min-height: 28px !important;
        max-height: 28px !important;
        line-height: 26px !important;
        padding: 0 0.85rem !important;
        border-radius: 8px !important;
        width: auto !important;
        min-width: unset !important;
        max-width: unset !important;
        margin: 0 !important;
        box-sizing: border-box !important;
    }
    div[data-testid="stColumn"]:has(.filter-normal-marker) button[data-testid*="secondary"],
    div[data-testid="column"]:has(.filter-normal-marker) button[data-testid*="secondary"] {
        background-color: #ffffff !important;
        background: #ffffff !important;
        border: 1.5px solid #22c55e !important;
        transition: all 0.2s ease !important;
    }
    div[data-testid="stColumn"]:has(.filter-normal-marker) button[data-testid*="secondary"] p,
    div[data-testid="column"]:has(.filter-normal-marker) button[data-testid*="secondary"] p {
        color: #15803d !important;
        transition: color 0.2s ease !important;
        margin: 0 !important;
        font-weight: 700 !important;
        font-size: 0.78rem !important;
        line-height: 26px !important;
    }
    div[data-testid="stColumn"]:has(.filter-normal-marker) button[data-testid*="secondary"]:hover,
    div[data-testid="column"]:has(.filter-normal-marker) button[data-testid*="secondary"]:hover {
        background: linear-gradient(180deg, #22c55e 0%, #15803d 100%) !important;
        border-color: #15803d !important;
        box-shadow: 0 4px 14px rgba(21, 128, 61, 0.3) !important;
        transform: translateY(-1px) !important;
    }
    div[data-testid="stColumn"]:has(.filter-normal-marker) button[data-testid*="secondary"]:hover p,
    div[data-testid="column"]:has(.filter-normal-marker) button[data-testid*="secondary"]:hover p {
        color: #ffffff !important;
    }
    div[data-testid="stColumn"]:has(.filter-normal-marker) button[data-testid*="primary"],
    div[data-testid="column"]:has(.filter-normal-marker) button[data-testid*="primary"] {
        background: linear-gradient(180deg, #22c55e 0%, #15803d 100%) !important;
        background-color: #15803d !important;
        border: none !important;
        box-shadow: 0 4px 14px rgba(21, 128, 61, 0.35) !important;
        transition: all 0.2s ease !important;
        text-shadow: 0 1px 2px rgba(0, 0, 0, 0.15) !important;
    }
    div[data-testid="stColumn"]:has(.filter-normal-marker) button[data-testid*="primary"] p,
    div[data-testid="column"]:has(.filter-normal-marker) button[data-testid*="primary"] p {
        color: #ffffff !important;
        margin: 0 !important;
        font-weight: 700 !important;
        font-size: 0.78rem !important;
        line-height: 26px !important;
    }
    div[data-testid="stColumn"]:has(.filter-normal-marker) button[data-testid*="primary"]:hover,
    div[data-testid="column"]:has(.filter-normal-marker) button[data-testid*="primary"]:hover {
        background: linear-gradient(180deg, #34d399 0%, #166534 100%) !important;
        box-shadow: 0 6px 18px rgba(21, 128, 61, 0.5) !important;
        transform: translateY(-1px) !important;
    }

    /* 7. Botón de Filtro Compensación (Degradado Amarillo/Ámbar) - Tamaño Compacto */
    div[data-testid="stColumn"]:has(.filter-comp-marker) button,
    div[data-testid="column"]:has(.filter-comp-marker) button {
        height: 28px !important;
        min-height: 28px !important;
        max-height: 28px !important;
        line-height: 26px !important;
        padding: 0 0.85rem !important;
        border-radius: 8px !important;
        width: auto !important;
        min-width: unset !important;
        max-width: unset !important;
        margin: 0 !important;
        box-sizing: border-box !important;
    }
    div[data-testid="stColumn"]:has(.filter-comp-marker) button[data-testid*="secondary"],
    div[data-testid="column"]:has(.filter-comp-marker) button[data-testid*="secondary"] {
        background-color: #ffffff !important;
        background: #ffffff !important;
        border: 1.5px solid #f59e0b !important;
        transition: all 0.2s ease !important;
    }
    div[data-testid="stColumn"]:has(.filter-comp-marker) button[data-testid*="secondary"] p,
    div[data-testid="column"]:has(.filter-comp-marker) button[data-testid*="secondary"] p {
        color: #b45309 !important;
        transition: color 0.2s ease !important;
        margin: 0 !important;
        font-weight: 700 !important;
        font-size: 0.78rem !important;
        line-height: 26px !important;
    }
    div[data-testid="stColumn"]:has(.filter-comp-marker) button[data-testid*="secondary"]:hover,
    div[data-testid="column"]:has(.filter-comp-marker) button[data-testid*="secondary"]:hover {
        background: linear-gradient(180deg, #fbbf24 0%, #d97706 100%) !important;
        border-color: #d97706 !important;
        box-shadow: 0 4px 14px rgba(217, 119, 6, 0.3) !important;
        transform: translateY(-1px) !important;
    }
    div[data-testid="stColumn"]:has(.filter-comp-marker) button[data-testid*="secondary"]:hover p,
    div[data-testid="column"]:has(.filter-comp-marker) button[data-testid*="secondary"]:hover p {
        color: #ffffff !important;
    }
    div[data-testid="stColumn"]:has(.filter-comp-marker) button[data-testid*="primary"],
    div[data-testid="column"]:has(.filter-comp-marker) button[data-testid*="primary"] {
        background: linear-gradient(180deg, #fbbf24 0%, #d97706 100%) !important;
        background-color: #d97706 !important;
        border: none !important;
        box-shadow: 0 4px 14px rgba(217, 119, 6, 0.35) !important;
        transition: all 0.2s ease !important;
        text-shadow: 0 1px 2px rgba(0, 0, 0, 0.15) !important;
    }
    div[data-testid="stColumn"]:has(.filter-comp-marker) button[data-testid*="primary"] p,
    div[data-testid="column"]:has(.filter-comp-marker) button[data-testid*="primary"] p {
        color: #ffffff !important;
        margin: 0 !important;
        font-weight: 700 !important;
        font-size: 0.78rem !important;
        line-height: 26px !important;
    }
    div[data-testid="stColumn"]:has(.filter-comp-marker) button[data-testid*="primary"]:hover,
    div[data-testid="column"]:has(.filter-comp-marker) button[data-testid*="primary"]:hover {
        background: linear-gradient(180deg, #fcd34d 0%, #b45309 100%) !important;
        box-shadow: 0 6px 18px rgba(217, 119, 6, 0.5) !important;
        transform: translateY(-1px) !important;
    }

    /* 4. Botón de Iniciar Sesión (Azul con texto) */
    div[data-testid="stPopover"] button[data-testid="stBaseButton-secondary"],
    div[data-testid="stPopover"] button[data-testid="baseButton-secondary"] {
        background-color: #ffffff !important;
        color: #1a73e8 !important;
        border: 1.5px solid #1a73e8 !important;
        transition: background-color 0.2s ease, border-color 0.2s ease, color 0.2s ease, transform 0.1s ease !important;
        font-weight: 600 !important;
        display: flex !important;
        align-items: center !important;
        justify-content: center !important;
    }
    div[data-testid="stPopover"] button[data-testid="stBaseButton-secondary"] p,
    div[data-testid="stPopover"] button[data-testid="baseButton-secondary"] p {
        color: #1a73e8 !important;
        transition: color 0.2s ease !important;
        margin: 0 !important;
        font-weight: 600 !important;
    }
    div[data-testid="stPopover"] button[data-testid="stBaseButton-secondary"]:hover,
    div[data-testid="stPopover"] button[data-testid="stBaseButton-secondary"]:active,
    div[data-testid="stPopover"] button[data-testid="stBaseButton-secondary"]:focus,
    div[data-testid="stPopover"] button[data-testid="baseButton-secondary"]:hover,
    div[data-testid="stPopover"] button[data-testid="baseButton-secondary"]:active,
    div[data-testid="stPopover"] button[data-testid="baseButton-secondary"]:focus {
        background-color: #1a73e8 !important;
        border-color: #1a73e8 !important;
        color: #ffffff !important;
    }
    div[data-testid="stPopover"] button[data-testid="stBaseButton-secondary"]:hover p,
    div[data-testid="stPopover"] button[data-testid="stBaseButton-secondary"]:active p,
    div[data-testid="stPopover"] button[data-testid="stBaseButton-secondary"]:focus p,
    div[data-testid="stPopover"] button[data-testid="baseButton-secondary"]:hover p,
    div[data-testid="stPopover"] button[data-testid="baseButton-secondary"]:active p,
    div[data-testid="stPopover"] button[data-testid="baseButton-secondary"]:focus p {
        color: #ffffff !important;
    }
    
    /* 8. Botón de Encabezado de Fecha (Fondo #F0FBFB y Letra #17243D) */
    button.custom-header-btn,
    button[data-testid*="secondary"][aria-label*="Médico"],
    button[data-testid*="secondary"][aria-label*="Médicos"],
    button[aria-label*="Médicos"],
    button[aria-label*="Médico"],
    div[class*="st-key-btn_ordenar_pub"] button,
    div[data-testid="stColumn"]:has(.saturday-col-marker) div[class*="st-key-btn_ordenar_pub"] button,
    div[data-testid="column"]:has(.saturday-col-marker) div[class*="st-key-btn_ordenar_pub"] button,
    div[data-testid="stElementContainer"]:has(.date-header-marker) + div[data-testid="stElementContainer"] button,
    div[data-testid="stElementContainer"]:has(.sat-header-pub-marker) + div[data-testid="stElementContainer"] button {
        background: #F0FBFB !important;
        background-color: #F0FBFB !important;
        color: #17243D !important;
        border: 1.5px solid #ccebee !important;
        box-shadow: 0 2px 6px rgba(23, 36, 61, 0.05) !important;
        font-family: 'Outfit', sans-serif !important;
        font-weight: 700 !important;
        font-size: 0.82rem !important;
        letter-spacing: 0.2px !important;
        line-height: 1.3 !important;
        padding: 0.5rem 0.75rem !important;
        width: 100% !important;
        display: flex !important;
        align-items: center !important;
        justify-content: center !important;
        margin-bottom: 0.2rem !important;
        border-radius: 10px !important;
        min-height: 40px !important;
        transition: all 0.2s ease !important;
        text-shadow: none !important;
    }
    button.custom-header-btn:hover,
    button.custom-header-btn:focus,
    button[data-testid*="secondary"][aria-label*="Médico"]:hover,
    button[data-testid*="secondary"][aria-label*="Médicos"]:hover,
    button[aria-label*="Médicos"]:hover,
    button[aria-label*="Médico"]:hover,
    div[class*="st-key-btn_ordenar_pub"] button:hover,
    div[class*="st-key-btn_ordenar_pub"] button:focus,
    div[data-testid="stColumn"]:has(.saturday-col-marker) div[class*="st-key-btn_ordenar_pub"] button:hover,
    div[data-testid="stColumn"]:has(.saturday-col-marker) div[class*="st-key-btn_ordenar_pub"] button:focus,
    div[data-testid="column"]:has(.saturday-col-marker) div[class*="st-key-btn_ordenar_pub"] button:hover,
    div[data-testid="column"]:has(.saturday-col-marker) div[class*="st-key-btn_ordenar_pub"] button:focus,
    div[data-testid="stElementContainer"]:has(.date-header-marker) + div[data-testid="stElementContainer"] button:hover,
    div[data-testid="stElementContainer"]:has(.date-header-marker) + div[data-testid="stElementContainer"] button:focus,
    div[data-testid="stElementContainer"]:has(.sat-header-pub-marker) + div[data-testid="stElementContainer"] button:hover,
    div[data-testid="stElementContainer"]:has(.sat-header-pub-marker) + div[data-testid="stElementContainer"] button:focus {
        background: #e2f7f7 !important;
        background-color: #e2f7f7 !important;
        color: #17243D !important;
        border: 1.5px solid #a8e3eb !important;
        box-shadow: 0 4px 12px rgba(23, 36, 61, 0.1) !important;
        transform: translateY(-1px) !important;
    }
    button.custom-header-btn:active,
    button[data-testid*="secondary"][aria-label*="Médico"]:active,
    button[data-testid*="secondary"][aria-label*="Médicos"]:active,
    button[aria-label*="Médicos"]:active,
    button[aria-label*="Médico"]:active,
    div[class*="st-key-btn_ordenar_pub"] button:active,
    div[data-testid="stColumn"]:has(.saturday-col-marker) div[class*="st-key-btn_ordenar_pub"] button:active,
    div[data-testid="column"]:has(.saturday-col-marker) div[class*="st-key-btn_ordenar_pub"] button:active,
    div[data-testid="stElementContainer"]:has(.date-header-marker) + div[data-testid="stElementContainer"] button:active,
    div[data-testid="stElementContainer"]:has(.sat-header-pub-marker) + div[data-testid="stElementContainer"] button:active {
        background: #d5f2f2 !important;
        background-color: #d5f2f2 !important;
        transform: translateY(0px) !important;
        box-shadow: 0 2px 4px rgba(23, 36, 61, 0.08) !important;
    }
    button.custom-header-btn p, 
    button.custom-header-btn span, 
    button.custom-header-btn *,
    button[data-testid*="secondary"][aria-label*="Médico"] *,
    button[data-testid*="secondary"][aria-label*="Médicos"] *,
    button[aria-label*="Médicos"] *,
    button[aria-label*="Médico"] *,
    div[class*="st-key-btn_ordenar_pub"] button *,
    div[data-testid="stColumn"]:has(.saturday-col-marker) div[class*="st-key-btn_ordenar_pub"] button *,
    div[data-testid="column"]:has(.saturday-col-marker) div[class*="st-key-btn_ordenar_pub"] button *,
    div[data-testid="stElementContainer"]:has(.date-header-marker) + div[data-testid="stElementContainer"] button *,
    div[data-testid="stElementContainer"]:has(.sat-header-pub-marker) + div[data-testid="stElementContainer"] button * {
        color: #17243D !important;
        background-color: transparent !important;
        font-family: 'Outfit', sans-serif !important;
        font-weight: 700 !important;
        font-size: 0.82rem !important;
        text-shadow: none !important;
    }

    /* 9. Botón Duplicar en Modo Editor (Admin) - Borde más oscuro #0f9a9b, fondo blanco, hover #F0FBFB */
    div[class*="st-key-btn_duplicar"] button,
    div[data-testid="stElementContainer"]:has(.dup-btn-wrapper) + div[data-testid="stElementContainer"] button {
        background: #ffffff !important;
        background-color: #ffffff !important;
        color: #17243D !important;
        border: 1.5px solid #0f9a9b !important;
        border-color: #0f9a9b !important;
        border-radius: 8px !important;
        box-shadow: 0 1px 4px rgba(15, 154, 155, 0.1) !important;
        font-weight: 600 !important;
        font-size: 0.8rem !important;
        padding: 0.22rem 0.5rem !important;
        line-height: 1.25 !important;
        text-shadow: none !important;
        transition: all 0.2s ease !important;
    }
    div[class*="st-key-btn_duplicar"] button *,
    div[data-testid="stElementContainer"]:has(.dup-btn-wrapper) + div[data-testid="stElementContainer"] button * {
        color: #17243D !important;
        fill: #17243D !important;
        background-color: transparent !important;
        font-weight: 600 !important;
        text-shadow: none !important;
    }
    div[class*="st-key-btn_duplicar"] button:hover,
    div[data-testid="stElementContainer"]:has(.dup-btn-wrapper) + div[data-testid="stElementContainer"] button:hover {
        background: #F0FBFB !important;
        background-color: #F0FBFB !important;
        border-color: #0d8283 !important;
        color: #17243D !important;
        transform: translateY(-1px) !important;
        box-shadow: 0 3px 8px rgba(15, 154, 155, 0.2) !important;
    }
    div[class*="st-key-btn_duplicar"] button:hover *,
    div[data-testid="stElementContainer"]:has(.dup-btn-wrapper) + div[data-testid="stElementContainer"] button:hover * {
        color: #17243D !important;
        fill: #17243D !important;
    }
    div[class*="st-key-btn_duplicar"] button:active,
    div[data-testid="stElementContainer"]:has(.dup-btn-wrapper) + div[data-testid="stElementContainer"] button:active {
        background: #e0f4f4 !important;
        background-color: #e0f4f4 !important;
        border-color: #0a6566 !important;
        transform: translateY(0px) !important;
        box-shadow: 0 1px 3px rgba(15, 154, 155, 0.15) !important;
    }
    



    /* Arrow pointer below the tooltip */
    .doc-obs-tooltip::after {
        content: '';
        position: absolute;
        top: 100%;
        left: 50%;
        transform: translateX(-50%);
        border: 6px solid transparent;
        border-top-color: #1e293b;
    }

    /* Show tooltip on badge hover */
    .doc-btn-wrap:hover .doc-obs-tooltip {
        visibility: visible;
        opacity: 1;
    }

    .shift-obs-title {
        font-weight: 700;
        color: #60a5fa;
        margin-bottom: 0.35rem;
        display: flex;
        align-items: center;
        gap: 0.3rem;
        text-transform: uppercase;
        font-size: 0.65rem;
        letter-spacing: 0.03em;
        border-bottom: 1px solid rgba(255,255,255,0.1);
        padding-bottom: 0.2rem;
    }

    .shift-obs-item {
        display: flex;
        align-items: flex-start;
        gap: 0.35rem;
        margin-top: 0.3rem;
    }

    .shift-obs-icon {
        color: #93c5fd;
        margin-top: 2px;
        flex-shrink: 0;
        font-size: 0.75rem;
    }
    
    /* Timeline styling */
    .timeline-item {
        border-left: 2px solid #1976d2;
        padding-left: 1.5rem;
        position: relative;
        padding-bottom: 1.5rem;
    }
    
    .timeline-item::after {
        content: '';
        position: absolute;
        left: -6px;
        top: 4px;
        width: 10px;
        height: 10px;
        border-radius: 50%;
        background-color: #1976d2;
        border: 2px solid white;
    }
    
    .timeline-date {
        font-size: 0.85rem;
        font-weight: 700;
        color: #0d47a1;
        margin-bottom: 0.15rem;
    }
    
    .timeline-content {
        font-size: 0.9rem;
        color: #455a64;
    }
    
    /* Status Badges */
    .status-badge {
        display: inline-block;
        padding: 0.25rem 0.75rem;
        border-radius: 50px;
        font-size: 0.8rem;
        font-weight: 700;
        text-align: center;
        text-transform: uppercase;
        letter-spacing: 0.03em;
    }
    
    .status-pendiente {
        background-color: #fff3cd;
        color: #856404;
        border: 1px solid #ffeeba;
    }
    
    .status-aprobado {
        background-color: #d4edda;
        color: #155724;
        border: 1px solid #c3e6cb;
    }
    
    .status-rechazado {
        background-color: #f8d7da;
        color: #721c24;
        border: 1px solid #f5c6cb;
    }
    
    /* Supernumerary profile cards */
    .doc-profile-header {
        background: linear-gradient(135deg, #1e293b 0%, #0f172a 100%);
        color: white;
        border-radius: 16px;
        padding: 1.5rem 2rem;
        margin-bottom: 2rem;
        box-shadow: 0 4px 20px rgba(0,0,0,0.1);
        border: 1px solid rgba(255,255,255,0.05);
    }
    
    .doc-profile-name {
        font-size: 1.8rem;
        font-weight: 800;
        margin: 0;
        letter-spacing: -0.03em;
    }
    
    .doc-profile-meta {
        font-size: 0.9rem;
        color: #94a3b8;
        margin-top: 0.5rem;
        display: flex;
        gap: 1.5rem;
        flex-wrap: wrap;
    }
    
    .meta-item {
        display: flex;
        align-items: center;
        gap: 0.35rem;
    }
    
    /* Footer */
    .app-footer {
        text-align: center;
        padding: 0.8rem 0;
        color: #90a4ae;
        font-size: 0.8rem;
        margin-top: 1rem;
    }

    /* Eliminar borde inferior del último bloque antes del footer */
    section.main > div:last-child {
        border-bottom: none !important;
        box-shadow: none !important;
    }
    .stMainBlockContainer > div > div > div:last-child {
        border-bottom: none !important;
        box-shadow: none !important;
    }
    
    /* Custom style for Streamlit standard components */
    .stTabs [data-baseweb="tab-list"] {
        gap: 8px;
        background-color: rgba(240, 244, 248, 0.6);
        padding: 6px;
        border-radius: 12px;
        border: 1px solid rgba(0,0,0,0.03);
    }
    
    .stTabs [data-baseweb="tab"] {
        border-radius: 8px;
        padding: 8px 16px;
        background-color: transparent;
        color: #546e7a;
        font-weight: 500;
        transition: all 0.2s;
        border: none;
    }
    
    .stTabs [data-baseweb="tab"]:hover {
        background-color: rgba(255,255,255,0.7);
        color: #1976d2;
    }
    
    .stTabs [aria-selected="true"] {
        background-color: white !important;
        color: #1976d2 !important;
        box-shadow: 0 4px 12px rgba(0,0,0,0.05);
        font-weight: 700 !important;
    }
    
    /* Adjust Streamlit main container padding */
    [data-testid="stMainBlockContainer"],
    .stMainBlockContainer,
    .block-container {
        padding-top: 0px !important;
        padding-left: 0px !important;
        padding-right: 0px !important;
        padding-bottom: 2rem !important;
        max-width: 100% !important;
        width: 100% !important;
    }
    
    /* Header styling in normal page flow */
    div[data-testid="stHorizontalBlock"]:has(.main-title) {
        background: linear-gradient(135deg, #ffffff 0%, #f8f9fa 100%) !important;
        border: 1px solid rgba(0,0,0,0.06) !important;
        border-radius: 16px !important;
        padding: 1rem 1.5rem !important;
        margin-top: 0px !important;
        margin-bottom: 1.5rem !important;
        box-shadow: 0 10px 30px rgba(0,0,0,0.02) !important;
        display: flex !important;
        align-items: center !important;
    }
    
    div[data-testid="stHorizontalBlock"]:has(.main-title) div[data-testid="stColumn"] {
        display: flex !important;
        align-items: center !important;
    }
    
    div[data-testid="stHorizontalBlock"]:has(.main-title) div[data-testid="stColumn"]:first-of-type {
        justify-content: center !important;
    }
    
    div[data-testid="stHorizontalBlock"]:has(.main-title) div[data-testid="stColumn"]:last-of-type {
        justify-content: flex-start !important;
        padding-left: 0.75rem !important;
    }
    
    /* Make default Streamlit header completely hidden to remove Share/GitHub/Menu icons */
    [data-testid="stHeader"] {
        display: none !important;
        visibility: hidden !important;
    }
    
    [data-testid="stToolbar"] {
        display: none !important;
        visibility: hidden !important;
    }
    
    /* Hide Manage App button (viewer badge in bottom right corner) */
    .viewerBadge_container, 
    [data-testid="viewerBadge"],
    .stAppDeployButton,
    div[class^="viewerBadge_container"] {
        display: none !important;
        visibility: hidden !important;
    }
    
    /* Adjust Main Title inside header */
    .main-title {
        font-family: 'Outfit', sans-serif !important;
        background: linear-gradient(135deg, #0d47a1 0%, #1976d2 100%) !important;
        -webkit-background-clip: text !important;
        -webkit-text-fill-color: transparent !important;
        font-size: 2.2rem !important;
        font-weight: 800 !important;
        margin: 0 !important;
        padding: 0 !important;
        line-height: 1.2 !important;
    }
    
    /* Adjust tabs container to push content below the header */
    .stTabs {
        margin-top: 0px !important;
    }
    
    /* Ocultar contenedores de marcadores */
    div[data-testid="stElementContainer"]:has(.admin-gear-marker),
    div[data-testid="stElementContainer"]:has(.topbar-user-marker) {
        display: none !important;
        height: 0px !important;
        margin: 0 !important;
        padding: 0 !important;
    }

    /* Botón de usuario en el topbar institucional (Píldora con avatar de iniciales JJ) */
    div[data-testid="column"]:has(.topbar-user-marker),
    div[data-testid="stColumn"]:has(.topbar-user-marker) {
        display: flex !important;
        justify-content: flex-end !important;
        align-items: center !important;
    }

    div[data-testid="column"]:has(.topbar-user-marker) div[data-testid="stPopover"],
    div[data-testid="stColumn"]:has(.topbar-user-marker) div[data-testid="stPopover"] {
        display: flex !important;
        justify-content: flex-end !important;
        align-items: center !important;
    }

    div[data-testid="column"]:has(.topbar-user-marker) div[data-testid="stPopover"] button[data-testid="stPopoverButton"],
    div[data-testid="column"]:has(.topbar-user-marker) div[data-testid="stPopover"] button,
    div[data-testid="stColumn"]:has(.topbar-user-marker) div[data-testid="stPopover"] button[data-testid="stPopoverButton"],
    div[data-testid="stColumn"]:has(.topbar-user-marker) div[data-testid="stPopover"] button {
        background-color: transparent !important;
        background: transparent !important;
        border: none !important;
        box-shadow: none !important;
        border-radius: 8px !important;
        padding: 0.25rem 0.65rem !important;
        display: inline-flex !important;
        align-items: center !important;
        justify-content: center !important;
        gap: 0.45rem !important;
        cursor: pointer !important;
        width: auto !important;
        min-width: auto !important;
        height: 34px !important;
        min-height: 34px !important;
        margin-top: 5px !important;
        margin-bottom: 0 !important;
        margin-left: 12px !important;
        margin-right: 0 !important;
        transition: background-color 150ms ease, border-color 150ms ease, color 150ms ease, box-shadow 150ms ease, transform 120ms cubic-bezier(0.23, 1, 0.32, 1) !important;
    }

    div[data-testid="column"]:has(.topbar-user-marker) div[data-testid="stPopover"] button:hover,
    div[data-testid="stColumn"]:has(.topbar-user-marker) div[data-testid="stPopover"] button:hover {
        background-color: rgba(0, 0, 0, 0.04) !important;
        border: none !important;
        box-shadow: none !important;
    }

    div[data-testid="column"]:has(.topbar-user-marker) div[data-testid="stPopover"] button:focus,
    div[data-testid="stColumn"]:has(.topbar-user-marker) div[data-testid="stPopover"] button:focus {
        border: none !important;
        box-shadow: none !important;
        outline: none !important;
    }

    /* Icono de persona bi-person antes del texto */
    div[data-testid="column"]:has(.topbar-user-marker) div[data-testid="stPopover"] button::before,
    div[data-testid="stColumn"]:has(.topbar-user-marker) div[data-testid="stPopover"] button::before {
        content: "\\f4da" !important;
        font-family: 'bootstrap-icons' !important;
        font-style: normal !important;
        font-weight: normal !important;
        font-size: 1.25rem !important;
        color: #0284c7 !important;
        display: inline-flex !important;
        align-items: center !important;
        justify-content: center !important;
        line-height: 1 !important;
        margin: 0 !important;
        padding: 0 !important;
        background: transparent !important;
        border-radius: 0 !important;
        width: auto !important;
        height: auto !important;
        transition: color 0.15s ease !important;
    }

    div[data-testid="column"]:has(.topbar-user-marker) div[data-testid="stPopover"] button:hover::before,
    div[data-testid="stColumn"]:has(.topbar-user-marker) div[data-testid="stPopover"] button:hover::before {
        color: #0369a1 !important;
    }

    /* Texto Conexion operativa al lado del icono de persona */
    div[data-testid="column"]:has(.topbar-user-marker) div[data-testid="stPopover"] button p,
    div[data-testid="stColumn"]:has(.topbar-user-marker) div[data-testid="stPopover"] button p {
        display: inline-flex !important;
        align-items: center !important;
        font-family: 'Outfit', sans-serif !important;
        font-size: 0.95rem !important;
        font-weight: 600 !important;
        color: #0f172a !important;
        line-height: 1 !important;
        margin: 0 !important;
        padding: 0 !important;
        white-space: nowrap !important;
        transition: color 0.15s ease !important;
    }

    div[data-testid="column"]:has(.topbar-user-marker) div[data-testid="stPopover"] button:hover p,
    div[data-testid="stColumn"]:has(.topbar-user-marker) div[data-testid="stPopover"] button:hover p {
        color: #0284c7 !important;
    }

    /* Flecha chevron hacia abajo al lado del texto */
    div[data-testid="column"]:has(.topbar-user-marker) div[data-testid="stPopover"] button div[aria-hidden="true"],
    div[data-testid="column"]:has(.topbar-user-marker) div[data-testid="stPopover"] button [data-testid="stIconMaterial"],
    div[data-testid="stColumn"]:has(.topbar-user-marker) div[data-testid="stPopover"] button div[aria-hidden="true"],
    div[data-testid="stColumn"]:has(.topbar-user-marker) div[data-testid="stPopover"] button [data-testid="stIconMaterial"] {
        display: inline-flex !important;
        align-items: center !important;
        justify-content: center !important;
        color: #64748b !important;
        font-size: 1.15rem !important;
        margin-left: 0.2rem !important;
        line-height: 1 !important;
        transition: color 0.15s ease !important;
    }

    div[data-testid="column"]:has(.topbar-user-marker) div[data-testid="stPopover"] button:hover div[aria-hidden="true"],
    div[data-testid="column"]:has(.topbar-user-marker) div[data-testid="stPopover"] button:hover [data-testid="stIconMaterial"] {
        color: #0284c7 !important;
    }

    /* Estilos del botón de engranaje administrativo en el Popover (fallback) */
    div[data-testid="column"]:has(.admin-gear-marker) div[data-testid="stPopover"] button,
    div[data-testid="stColumn"]:has(.admin-gear-marker) div[data-testid="stPopover"] button {
        background-color: #ffffff !important;
        border: 2px solid #d9d9d9 !important;
        border-radius: 50% !important;
        box-shadow: 0 1px 3px rgba(0, 0, 0, 0.12) !important;
        padding: 0 !important;
        transition: all 0.2s ease !important;
        display: inline-flex !important;
        align-items: center !important;
        justify-content: center !important;
        height: 38px !important;
        width: 38px !important;
        min-height: 38px !important;
        min-width: 38px !important;
        cursor: pointer !important;
    }
    div[data-testid="column"]:has(.admin-gear-marker) div[data-testid="stPopover"] button:hover,
    div[data-testid="stColumn"]:has(.admin-gear-marker) div[data-testid="stPopover"] button:hover {
        background-color: #f1f5f9 !important;
        box-shadow: 0 2px 8px rgba(0, 0, 0, 0.18) !important;
        border-color: #0284c7 !important;
    }
    div[data-testid="column"]:has(.admin-gear-marker) div[data-testid="stPopover"] button p,
    div[data-testid="stColumn"]:has(.admin-gear-marker) div[data-testid="stPopover"] button p {
        font-size: 1.25rem !important;
        color: #3f3e3e !important;
        margin: 0 !important;
        padding: 0 !important;
        display: flex !important;
        align-items: center !important;
        justify-content: center !important;
        line-height: 1 !important;
        visibility: visible !important;
    }
    div[data-testid="column"]:has(.admin-gear-marker) div[data-testid="stPopover"] button:hover p,
    div[data-testid="stColumn"]:has(.admin-gear-marker) div[data-testid="stPopover"] button:hover p {
        color: #0284c7 !important;
    }
    div[data-testid="column"]:has(.admin-gear-marker) div[data-testid="stPopover"] button div[aria-hidden="true"],
    div[data-testid="column"]:has(.admin-gear-marker) div[data-testid="stPopover"] button [data-testid="stIconMaterial"],
    div[data-testid="column"]:has(.admin-gear-marker) div[data-testid="stPopover"] button svg,
    div[data-testid="stColumn"]:has(.admin-gear-marker) div[data-testid="stPopover"] button div[aria-hidden="true"],
    div[data-testid="stColumn"]:has(.admin-gear-marker) div[data-testid="stPopover"] button [data-testid="stIconMaterial"],
    div[data-testid="stColumn"]:has(.admin-gear-marker) div[data-testid="stPopover"] button svg {
        display: none !important;
    }
    
    div[data-testid="column"]:has(.admin-gear-marker) div[data-testid="stPopover"] button div,
    div[data-testid="column"]:has(.admin-gear-marker) div[data-testid="stPopover"] button span,
    div[data-testid="stColumn"]:has(.admin-gear-marker) div[data-testid="stPopover"] button div,
    div[data-testid="stColumn"]:has(.admin-gear-marker) div[data-testid="stPopover"] button span {
        display: flex !important;
        align-items: center !important;
        justify-content: center !important;
        margin: 0px !important;
        padding: 0px !important;
        height: 100% !important;
        width: 100% !important;
    }
    
    /* Añadir icono bi-arrow-clockwise al botón Refrescar */
    div[data-testid="stElementContainer"]:has(.refresh-btn-wrapper) + div[data-testid="stElementContainer"] button p::before,
    div.element-container:has(.refresh-btn-wrapper) + div.element-container button p::before {
        content: "\\f130"; /* bi-arrow-clockwise */
        font-family: "bootstrap-icons";
        margin-right: 0.5rem;
        font-size: 1.15rem;
        vertical-align: middle;
        font-weight: 800;
        color: #0d47a1;
        transition: transform 0.3s ease;
        display: inline-block;
    }
    
    div[data-testid="stElementContainer"]:has(.refresh-btn-wrapper) + div[data-testid="stElementContainer"] button:hover p::before,
    div.element-container:has(.refresh-btn-wrapper) + div.element-container button:hover p::before {
        transform: rotate(180deg);
    }
    
    /* Añadir icono bi-plus-square al botón Agregar Médico */
    div[data-testid="stElementContainer"]:has(.add-doc-btn-wrapper) + div[data-testid="stElementContainer"] button p::before,
    div.element-container:has(.add-doc-btn-wrapper) + div.element-container button p::before {
        content: "\\f4fb"; /* bi-plus-square */
        font-family: "bootstrap-icons";
        margin-right: 0.4rem;
        font-size: 1.3rem;
        vertical-align: middle;
        font-weight: 800;
        color: #7e57c2; /* Color morado similar al emoji original */
        display: inline-block;
    }
    
    /* Ocultar los contenedores inyectados para que no afecten el layout y alineación */
    div[data-testid="stElementContainer"]:has(.change-btn-wrapper),
    div.element-container:has(.change-btn-wrapper),
    div[data-testid="stElementContainer"]:has(.add-doc-btn-wrapper),
    div.element-container:has(.add-doc-btn-wrapper) {
        display: none !important;
        height: 0 !important;
        margin: 0 !important;
        padding: 0 !important;
    }
    
    /* Añadir icono bi-arrow-clockwise al botón Cambiar / Reemplazar */
    div[data-testid="stElementContainer"]:has(.change-btn-wrapper) + div[data-testid="stElementContainer"] button p::before,
    div.element-container:has(.change-btn-wrapper) + div.element-container button p::before {
        content: "\\f130"; /* bi-arrow-clockwise */
        font-family: "bootstrap-icons";
        margin-right: 0.4rem;
        font-size: 1.15rem;
        vertical-align: middle;
        font-weight: 800;
        color: #0d47a1;
        transition: transform 0.3s ease;
        display: inline-block;
    }
    
    div[data-testid="stElementContainer"]:has(.change-btn-wrapper) + div[data-testid="stElementContainer"] button:hover p::before,
    div.element-container:has(.change-btn-wrapper) + div.element-container button:hover p::before {
        transform: rotate(180deg);
    }
    
    /* Añadir icono SVG personalizado de calendario a las pestañas en el centro de gestión */
    div[data-testid="stExpander"] .stTabs [data-baseweb="tab"]::before {
        content: "";
        display: inline-block;
        width: 16px;
        height: 16px;
        margin-right: 6px;
        background-color: currentColor;
        -webkit-mask-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 16 16'%3E%3Cpath d='M3.5 0a.5.5 0 0 1 .5.5V1h8V.5a.5.5 0 0 1 1 0V1h1a2 2 0 0 1 2 2v11a2 2 0 0 1-2 2H2a2 2 0 0 1-2-2V3a2 2 0 0 1 2-2h1V.5a.5.5 0 0 1 .5-.5M1 4v10a1 1 0 0 0 1 1h12a1 1 0 0 0 1-1V4z'/%3E%3C/svg%3E");
        mask-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 16 16'%3E%3Cpath d='M3.5 0a.5.5 0 0 1 .5.5V1h8V.5a.5.5 0 0 1 1 0V1h1a2 2 0 0 1 2 2v11a2 2 0 0 1-2 2H2a2 2 0 0 1-2-2V3a2 2 0 0 1 2-2h1V.5a.5.5 0 0 1 .5-.5M1 4v10a1 1 0 0 0 1 1h12a1 1 0 0 0 1-1V4z'/%3E%3C/svg%3E");
        -webkit-mask-repeat: no-repeat;
        mask-repeat: no-repeat;
        -webkit-mask-size: contain;
        mask-size: contain;
        vertical-align: middle;
    }
    
    /* Añadir icono bi-clipboard-plus al botón Duplicar Programación */
    div[data-testid="stElementContainer"]:has(.dup-btn-wrapper) + div[data-testid="stElementContainer"] button p::before,
    div.element-container:has(.dup-btn-wrapper) + div.element-container button p::before {
        content: "\\f28e"; /* bi-clipboard-plus */
        font-family: "bootstrap-icons";
        margin-right: 0.4rem;
        font-size: 1.15rem;
        vertical-align: middle;
        font-weight: 800;
        color: #0f9a9b !important;
        display: inline-block;
    }
    
    /* Ocultar el contenedor inyectado de dup-btn-wrapper */
    div[data-testid="stElementContainer"]:has(.dup-btn-wrapper),
    div.element-container:has(.dup-btn-wrapper) {
        display: none !important;
        height: 0 !important;
        margin: 0 !important;
        padding: 0 !important;
    }

    /* Estilo premium normalizado para botones primarios / acción general (Como Guardar Cambios) */
    button[data-testid="stBaseButton-primary"],
    button[data-testid="baseButton-primary"] {
        background: linear-gradient(135deg, #0f9a9b 0%, #0d8283 100%) !important;
        background-color: #0f9a9b !important;
        border: 1px solid #0f9a9b !important;
        color: #ffffff !important;
        border-radius: 8px !important;
        font-weight: 600 !important;
        box-shadow: 0 2px 5px rgba(15, 154, 155, 0.22) !important;
        transition: all 0.2s ease !important;
    }
    button[data-testid="stBaseButton-primary"]:hover,
    button[data-testid="stBaseButton-primary"]:active,
    button[data-testid="stBaseButton-primary"]:focus,
    button[data-testid="baseButton-primary"]:hover,
    button[data-testid="baseButton-primary"]:active,
    button[data-testid="baseButton-primary"]:focus {
        background: linear-gradient(135deg, #0d8283 0%, #0b6c6d 100%) !important;
        background-color: #0d8283 !important;
        border-color: #0b6c6d !important;
        color: #ffffff !important;
        box-shadow: 0 4px 10px rgba(15, 154, 155, 0.32) !important;
    }
    button[data-testid="stBaseButton-primary"] p,
    button[data-testid="stBaseButton-primary"] span,
    button[data-testid="stBaseButton-primary"] svg,
    button[data-testid="baseButton-primary"] p,
    button[data-testid="baseButton-primary"] span,
    button[data-testid="baseButton-primary"] svg {
        color: #ffffff !important;
        fill: #ffffff !important;
    }

    /* Botón X minimalista de cierre en la esquina superior derecha de los diálogos */
    div[data-testid="stDialog"] button[aria-label="Close"],
    div[data-testid="stDialog"] button[aria-label="Cerrar"],
    div[data-testid="stDialog"] button[title="Close"],
    div[data-testid="stDialog"] button[title="Cerrar"],
    div[data-testid="stDialog"] button[kind="header-close"],
    div[data-testid="stDialog"] header button,
    div[role="dialog"] button[aria-label="Close"],
    div[role="dialog"] header + button {
        display: inline-flex !important;
        visibility: visible !important;
        opacity: 0.65 !important;
        pointer-events: auto !important;
        position: absolute !important;
        top: 1rem !important;
        right: 1.25rem !important;
        width: 32px !important;
        height: 32px !important;
        border-radius: 8px !important;
        border: 1px solid #e2e8f0 !important;
        background: #f8fafc !important;
        color: #475569 !important;
        align-items: center !important;
        justify-content: center !important;
        cursor: pointer !important;
        transition: all 0.2s ease !important;
        z-index: 9999 !important;
    }

    div[data-testid="stDialog"] button[aria-label="Close"]:hover,
    div[data-testid="stDialog"] button[aria-label="Cerrar"]:hover,
    div[data-testid="stDialog"] button[kind="header-close"]:hover,
    div[data-testid="stDialog"] header button:hover,
    div[role="dialog"] button[aria-label="Close"]:hover {
        opacity: 1 !important;
        background: #fee2e2 !important;
        border-color: #fca5a5 !important;
        color: #ef4444 !important;
        transform: scale(1.05);
    }

    div[data-testid="stDialog"] button[aria-label="Close"] svg,
    div[data-testid="stDialog"] button[aria-label="Cerrar"] svg,
    div[data-testid="stDialog"] header button svg {
        display: block !important;
        visibility: visible !important;
        width: 15px !important;
        height: 15px !important;
        fill: currentColor !important;
    }

    div[data-testid="stDialog"] button[aria-label="Close"]:empty::after,
    div[data-testid="stDialog"] button[aria-label="Cerrar"]:empty::after {
        content: "✕";
        font-size: 14px;
        font-weight: 700;
        line-height: 1;
    }

    /* Regla especifica para mantener visibles solo los botones del formulario interno */
    div[data-testid="stDialog"] div[data-testid="stButton"] button,
    div[role="dialog"] div[data-testid="stButton"] button {
        display: inline-flex !important;
        visibility: visible !important;
        opacity: 1 !important;
        pointer-events: auto !important;
    }

    /* Tarjetas elegibles para el alcance de eliminación en el diálogo de remoción */
    div[class*="st-key-radio_rem_alcance"] div[role="radiogroup"] {
        display: flex !important;
        flex-direction: row !important;
        gap: 12px !important;
        margin-top: 4px !important;
        margin-bottom: 6px !important;
    }

    div[class*="st-key-radio_rem_alcance"] div[role="radiogroup"] > label {
        flex: 1 !important;
        background: #ffffff !important;
        border: 1.5px solid #e2e8f0 !important;
        border-radius: 12px !important;
        padding: 14px 16px !important;
        cursor: pointer !important;
        transition: all 0.2s ease !important;
        min-height: 105px !important;
        display: flex !important;
        align-items: flex-start !important;
        margin: 0 !important;
    }

    div[class*="st-key-radio_rem_alcance"] div[role="radiogroup"] > label:hover {
        border-color: #cbd5e1 !important;
        background: #f8fafc !important;
    }

    div[class*="st-key-radio_rem_alcance"] div[role="radiogroup"] > label:has(input:checked) {
        border-color: #ef4444 !important;
        background: #fff8f8 !important;
        box-shadow: 0 4px 12px rgba(239, 68, 68, 0.08) !important;
    }

    div[class*="st-key-radio_rem_alcance"] div[role="radiogroup"] > label div[data-testid="stMarkdownContainer"] p {
        font-weight: 700 !important;
        font-size: 0.92rem !important;
        color: #1e293b !important;
        margin-bottom: 2px !important;
    }

    div[class*="st-key-radio_rem_alcance"] div[role="radiogroup"] > label:has(input:checked) div[data-testid="stMarkdownContainer"] p {
        color: #991b1b !important;
    }

    div[class*="st-key-radio_rem_alcance"] div[role="radiogroup"] > label div[data-testid="stCaptionContainer"] p {
        font-size: 0.78rem !important;
        color: #64748b !important;
        line-height: 1.35 !important;
    }

    div[class*="st-key-radio_rem_alcance"] div[role="radiogroup"] > label:has(input:checked) div[data-testid="stCaptionContainer"] p {
        color: #7f1d1d !important;
    }

    /* Botón único de confirmación 'Eliminar' (Rojo como remover turno) */
    div[class*="st-key-btn_confirmar_eliminar_turno"] button {
        background: #fff5f5 !important;
        background-color: #fff5f5 !important;
        border: 1.5px solid #fca5a5 !important;
        color: #b91c1c !important;
        font-weight: 700 !important;
        font-size: 0.95rem !important;
        padding: 0.6rem 1rem !important;
        border-radius: 8px !important;
        transition: all 0.2s ease !important;
        letter-spacing: 0.3px !important;
    }

    div[class*="st-key-btn_confirmar_eliminar_turno"] button:hover {
        background: #fee2e2 !important;
        background-color: #fee2e2 !important;
        border-color: #ef4444 !important;
        color: #991b1b !important;
        box-shadow: 0 4px 14px rgba(220, 38, 38, 0.18) !important;
        transform: translateY(-1px);
    }

    div[class*="st-key-btn_confirmar_eliminar_turno"] button p,
    div[class*="st-key-btn_confirmar_eliminar_turno"] button span,
    div[class*="st-key-btn_confirmar_eliminar_turno"] button svg {
        color: #b91c1c !important;
        fill: #b91c1c !important;
    }

    div[class*="st-key-btn_confirmar_eliminar_turno"] button:hover p,
    div[class*="st-key-btn_confirmar_eliminar_turno"] button:hover span,
    div[class*="st-key-btn_confirmar_eliminar_turno"] button:hover svg {
        color: #991b1b !important;
        fill: #991b1b !important;
    }
    
    div[data-testid="stModalBackdrop"],
    div[data-baseweb="modal-backdrop"] {
        pointer-events: none !important;
    }
    
    div[data-testid="stDialog"],
    div[role="dialog"],
    div[data-baseweb="modal"] {
        pointer-events: auto !important;
    }

    /* ========================================================= */
    /* COLOR PERSONALIZADO RGB(20, 116, 220) PARA BOTONES CLAVE */
    /* ========================================================= */
    button[data-testid="baseButton-primary"],
    button[kind="primary"] {
        background-color: rgb(20, 116, 220) !important;
        background: rgb(20, 116, 220) !important;
        border-color: rgb(20, 116, 220) !important;
        color: #ffffff !important;
        font-weight: 600 !important;
    }

    button[data-testid="baseButton-primary"] *,
    button[kind="primary"] * {
        color: #ffffff !important;
    }

    button[data-testid="baseButton-primary"]:hover,
    button[kind="primary"]:hover {
        background-color: rgb(15, 95, 185) !important;
        background: rgb(15, 95, 185) !important;
        border-color: rgb(15, 95, 185) !important;
        color: #ffffff !important;
        box-shadow: 0 4px 12px rgba(20, 116, 220, 0.35) !important;
    }

    button[data-testid="baseButton-primary"]:active,
    button[kind="primary"]:active {
        background-color: rgb(12, 75, 145) !important;
        background: rgb(12, 75, 145) !important;
        border-color: rgb(12, 75, 145) !important;
        color: #ffffff !important;
    }

    /* ========================================================= */
    /* FILTRO Y ORDEN TIPO EXCEL EN LAS COLUMNAS DE NOMBRES       */
    /* ========================================================= */

    /* El propio encabezado de fecha abre el panel (clic en toda la píldora) */
    div[data-testid="stColumn"]:has(.saturday-col-marker) button.custom-header-btn,
    button[data-testid*="secondary"][aria-label*="Médico"],
    button[data-testid*="secondary"][aria-label*="Médicos"],
    button[aria-label*="Médicos"],
    button[aria-label*="Médico"],
    div[class*="st-key-popover_filtro"] button,
    div[class*="st-key-popover_filtro"] button[aria-expanded="true"],
    div[class*="st-key-btn_ordenar_pub"] button,
    div[data-testid="stColumn"]:has(.saturday-col-marker) div[class*="st-key-btn_ordenar_pub"] button,
    div[data-testid="column"]:has(.saturday-col-marker) div[class*="st-key-btn_ordenar_pub"] button,
    div[data-testid="stElementContainer"]:has(.date-header-marker) + div[data-testid="stElementContainer"] button,
    div[data-testid="stElementContainer"]:has(.sat-header-pub-marker) + div[data-testid="stElementContainer"] button {
        background: #F0FBFB !important;
        background-color: #F0FBFB !important;
        color: #17243D !important;
        border: 1.5px solid #ccebee !important;
        border-radius: 10px !important;
        font-family: 'Outfit', sans-serif !important;
        font-weight: 700 !important;
        font-size: 0.82rem !important;
        letter-spacing: 0.2px !important;
        padding: 0.5rem 0.75rem !important;
        margin-bottom: 0.2rem !important;
        text-align: center !important;
        box-shadow: 0 2px 6px rgba(23, 36, 61, 0.05) !important;
        width: 100% !important;
        display: flex !important;
        align-items: center !important;
        justify-content: center !important;
        position: relative !important;
        min-height: 40px !important;
        cursor: pointer !important;
        transition: all 0.2s ease !important;
    }

    /* Padding con espacio a la derecha exclusivo para popover admin con icono de embudo */
    div[class*="st-key-popover_filtro"] button {
        padding: 0.5rem 1.8rem 0.5rem 0.5rem !important;
    }

    div[class*="st-key-popover_filtro"] button *,
    button[data-testid*="secondary"][aria-label*="Médico"] *,
    button[data-testid*="secondary"][aria-label*="Médicos"] *,
    button[aria-label*="Médicos"] *,
    button[aria-label*="Médico"] *,
    div[class*="st-key-btn_ordenar_pub"] button *,
    div[data-testid="stColumn"]:has(.saturday-col-marker) div[class*="st-key-btn_ordenar_pub"] button *,
    div[data-testid="column"]:has(.saturday-col-marker) div[class*="st-key-btn_ordenar_pub"] button *,
    div[data-testid="stElementContainer"]:has(.date-header-marker) + div[data-testid="stElementContainer"] button *,
    div[data-testid="stElementContainer"]:has(.sat-header-pub-marker) + div[data-testid="stElementContainer"] button * {
        color: #17243D !important;
        font-family: 'Outfit', sans-serif !important;
        font-weight: 700 !important;
    }

    /* Ocultar chevron por defecto de stPopover en el encabezado de sábados */
    div[class*="st-key-popover_filtro"] button svg,
    div[class*="st-key-popover_filtro"] button [data-testid="stIconMaterial"] {
        display: none !important;
    }

    div[class*="st-key-popover_filtro"] button:hover,
    button[data-testid*="secondary"][aria-label*="Médico"]:hover,
    button[data-testid*="secondary"][aria-label*="Médicos"]:hover,
    button[aria-label*="Médicos"]:hover,
    button[aria-label*="Médico"]:hover,
    div[class*="st-key-btn_ordenar_pub"] button:hover,
    div[data-testid="stColumn"]:has(.saturday-col-marker) div[class*="st-key-btn_ordenar_pub"] button:hover,
    div[data-testid="column"]:has(.saturday-col-marker) div[class*="st-key-btn_ordenar_pub"] button:hover,
    div[data-testid="stElementContainer"]:has(.date-header-marker) + div[data-testid="stElementContainer"] button:hover,
    div[data-testid="stElementContainer"]:has(.sat-header-pub-marker) + div[data-testid="stElementContainer"] button:hover {
        background: #e2f7f7 !important;
        background-color: #e2f7f7 !important;
        border-color: #a3e0e5 !important;
        box-shadow: 0 4px 12px rgba(23, 36, 61, 0.1) !important;
        transform: translateY(-1px) !important;
    }

    /* ---- Tarjetas de médicos con panel adyacente (popover de turno) ---- */
    div[class*="st-key-pop_turno"] button,
    div[data-testid="stColumn"]:has(.saturday-col-marker) div[class*="st-key-pop_turno"] button {
        background: #ffffff !important;
        background-color: #ffffff !important;
        color: #262730 !important;
        border: 1px solid rgba(49, 51, 63, 0.2) !important;
        border-radius: 8px !important;
        box-shadow: 0 1px 2px rgba(0, 0, 0, 0.04) !important;
        font-weight: 500 !important;
        font-size: 0.8rem !important;
        padding: 0.22rem 0.5rem !important;
        line-height: 1.25 !important;
        text-shadow: none !important;
        width: 100% !important;
        display: flex !important;
        align-items: center !important;
        justify-content: center !important;
        text-align: center !important;
        transition: background-color 150ms ease, border-color 150ms ease, color 150ms ease, box-shadow 150ms ease, transform 120ms cubic-bezier(0.23, 1, 0.32, 1) !important;
    }

    div[class*="st-key-pop_turno"] button *,
    div[data-testid="stColumn"]:has(.saturday-col-marker) div[class*="st-key-pop_turno"] button * {
        color: #262730 !important;
        background-color: transparent !important;
        font-weight: 500 !important;
        font-size: 0.8rem !important;
        text-shadow: none !important;
    }

    div[class*="st-key-pop_turno"] button:hover,
    div[data-testid="stColumn"]:has(.saturday-col-marker) div[class*="st-key-pop_turno"] button:hover {
        background-color: #f8fafc !important;
        border-color: #0f9a9b !important;
        color: #0f172a !important;
        box-shadow: 0 2px 5px rgba(0, 0, 0, 0.06) !important;
        transform: translateY(-1px) !important;
    }

    /* Ocultar chevron/flecha de stPopover en tarjetas de médico */
    div[class*="st-key-pop_turno"] button svg,
    div[class*="st-key-pop_turno"] button [data-testid="stIconMaterial"] {
        display: none !important;
    }

    /* Estilos del panel desplegable adyacente al hacer clic */
    div[data-testid="stPopoverBody"] div[class*="st-key-pop_rad_clasif"] {
        margin-top: 0.2rem !important;
        margin-bottom: 0.4rem !important;
    }

    div[data-testid="stPopoverBody"] div[class*="st-key-pop_rad_clasif"] label {
        font-size: 0.82rem !important;
        color: #1e293b !important;
    }

    div[data-testid="stPopoverBody"] div[class*="st-key-pop_txt_obs"] input {
        font-size: 0.82rem !important;
        border-radius: 6px !important;
    }

    /* Botón Eliminar (Rojo suave como remover turno) */
    div[data-testid="stPopoverBody"] div[class*="st-key-btn_del_pop"] button,
    div[class*="st-key-btn_del_pop"] button,
    div[class*="st-key-btn_show_delete_options"] button,
    div[class*="st-key-btn_show_delete_options_action"] button,
    div[class*="st-key-btn_confirm_delete_action"] button {
        background: #fff5f5 !important;
        background-color: #fff5f5 !important;
        border: 1px solid #fca5a5 !important;
        color: #b91c1c !important;
        border-radius: 6px !important;
        font-size: 0.82rem !important;
        font-weight: 600 !important;
        padding: 0.35rem 0.5rem !important;
        transition: background-color 150ms ease, border-color 150ms ease, color 150ms ease, box-shadow 150ms ease, transform 120ms cubic-bezier(0.23, 1, 0.32, 1) !important;
    }

    div[data-testid="stPopoverBody"] div[class*="st-key-btn_del_pop"] button:hover,
    div[class*="st-key-btn_del_pop"] button:hover,
    div[class*="st-key-btn_show_delete_options"] button:hover,
    div[class*="st-key-btn_show_delete_options_action"] button:hover,
    div[class*="st-key-btn_confirm_delete_action"] button:hover {
        background: #fee2e2 !important;
        background-color: #fee2e2 !important;
        border-color: #ef4444 !important;
        color: #991b1b !important;
        box-shadow: 0 2px 8px rgba(239, 68, 68, 0.18) !important;
    }

    div[data-testid="stPopoverBody"] div[class*="st-key-btn_del_pop"] button *,
    div[class*="st-key-btn_del_pop"] button *,
    div[class*="st-key-btn_show_delete_options"] button *,
    div[class*="st-key-btn_show_delete_options_action"] button *,
    div[class*="st-key-btn_confirm_delete_action"] button * {
        color: #b91c1c !important;
        fill: #b91c1c !important;
    }

    /* Botón Guardar (Teal institucional) */
    div[data-testid="stPopoverBody"] div[class*="st-key-btn_save_pop"] button,
    div[class*="st-key-btn_save_pop"] button,
    div[class*="st-key-btn_save_changes_action"] button {
        background: linear-gradient(135deg, #0f9a9b 0%, #0d8283 100%) !important;
        background-color: #0f9a9b !important;
        border: 1px solid #0f9a9b !important;
        color: #ffffff !important;
        border-radius: 6px !important;
        font-size: 0.82rem !important;
        font-weight: 600 !important;
        padding: 0.35rem 0.5rem !important;
        box-shadow: 0 2px 4px rgba(15, 154, 155, 0.2) !important;
        transition: background-color 150ms ease, border-color 150ms ease, color 150ms ease, box-shadow 150ms ease, transform 120ms cubic-bezier(0.23, 1, 0.32, 1) !important;
    }

    div[data-testid="stPopoverBody"] div[class*="st-key-btn_save_pop"] button:hover,
    div[class*="st-key-btn_save_pop"] button:hover,
    div[class*="st-key-btn_save_changes_action"] button:hover {
        background: linear-gradient(135deg, #0d8283 0%, #0b6c6d 100%) !important;
        background-color: #0d8283 !important;
        border-color: #0b6c6d !important;
        box-shadow: 0 4px 8px rgba(15, 154, 155, 0.3) !important;
    }

    div[data-testid="stPopoverBody"] div[class*="st-key-btn_save_pop"] button *,
    div[class*="st-key-btn_save_pop"] button *,
    div[class*="st-key-btn_save_changes_action"] button * {
        color: #ffffff !important;
        fill: #ffffff !important;
    }

    /* ---- Botones de Navegación de Sábados (Mismo color y estilo de los encabezados) ---- */
    div[class*="st-key-btn_admin_sats_anteriores"] button,
    div[class*="st-key-btn_admin_sats_siguientes"] button {
        background: #F0FBFB !important;
        background-color: #F0FBFB !important;
        color: #17243D !important;
        border: 1.5px solid #ccebee !important;
        border-radius: 10px !important;
        font-family: 'Outfit', sans-serif !important;
        font-weight: 700 !important;
        font-size: 0.85rem !important;
        letter-spacing: 0.2px !important;
        padding: 0.5rem 1rem !important;
        text-align: center !important;
        box-shadow: 0 2px 6px rgba(23, 36, 61, 0.05) !important;
        width: 100% !important;
        display: flex !important;
        align-items: center !important;
        justify-content: center !important;
        min-height: 40px !important;
        cursor: pointer !important;
        transition: all 0.2s ease !important;
    }

    div[class*="st-key-btn_admin_sats_anteriores"] button p,
    div[class*="st-key-btn_admin_sats_siguientes"] button p {
        color: #17243D !important;
        font-family: 'Outfit', sans-serif !important;
        font-weight: 700 !important;
        font-size: 0.85rem !important;
        display: inline-flex !important;
        align-items: center !important;
        justify-content: center !important;
        margin: 0 !important;
        padding: 0 !important;
    }

    /* Icono SVG flecha izquierda estética (Sábados Anteriores) */
    div[class*="st-key-btn_admin_sats_anteriores"] button p::before {
        content: "" !important;
        display: inline-block !important;
        width: 17px !important;
        height: 17px !important;
        margin-right: 8px !important;
        background-image: url("data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='none' stroke='%230f9a9b' stroke-width='2.5' stroke-linecap='round' stroke-linejoin='round'><line x1='19' y1='12' x2='5' y2='12'></line><polyline points='12 19 5 12 12 5'></polyline></svg>") !important;
        background-repeat: no-repeat !important;
        background-position: center !important;
        background-size: contain !important;
        transition: transform 0.2s ease !important;
    }

    /* Icono SVG flecha derecha estética (Siguientes Sábados) */
    div[class*="st-key-btn_admin_sats_siguientes"] button p::after {
        content: "" !important;
        display: inline-block !important;
        width: 17px !important;
        height: 17px !important;
        margin-left: 8px !important;
        background-image: url("data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='none' stroke='%230f9a9b' stroke-width='2.5' stroke-linecap='round' stroke-linejoin='round'><line x1='5' y1='12' x2='19' y2='12'></line><polyline points='12 5 19 12 12 19'></polyline></svg>") !important;
        background-repeat: no-repeat !important;
        background-position: center !important;
        background-size: contain !important;
        transition: transform 0.2s ease !important;
    }

    /* Hover interactivo y fluido idéntico a encabezados */
    div[class*="st-key-btn_admin_sats_anteriores"] button:hover:not(:disabled),
    div[class*="st-key-btn_admin_sats_siguientes"] button:hover:not(:disabled) {
        background: #e2f7f7 !important;
        background-color: #e2f7f7 !important;
        border-color: #a3e0e5 !important;
        box-shadow: 0 4px 12px rgba(23, 36, 61, 0.1) !important;
        transform: translateY(-1px) !important;
    }

    div[class*="st-key-btn_admin_sats_anteriores"] button:hover:not(:disabled) p::before {
        transform: translateX(-3px) !important;
    }

    div[class*="st-key-btn_admin_sats_siguientes"] button:hover:not(:disabled) p::after {
        transform: translateX(3px) !important;
    }

    /* Estado deshabilitado consistente */
    div[class*="st-key-btn_admin_sats_anteriores"] button:disabled,
    div[class*="st-key-btn_admin_sats_siguientes"] button:disabled {
        background: #f8fafc !important;
        background-color: #f8fafc !important;
        border-color: #e2e8f0 !important;
        opacity: 0.55 !important;
        cursor: not-allowed !important;
        box-shadow: none !important;
        transform: none !important;
    }

    div[class*="st-key-btn_admin_sats_anteriores"] button:disabled p,
    div[class*="st-key-btn_admin_sats_siguientes"] button:disabled p {
        color: #94a3b8 !important;
    }

    div[class*="st-key-btn_admin_sats_anteriores"] button:disabled p::before {
        background-image: url("data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='none' stroke='%2394a3b8' stroke-width='2.5' stroke-linecap='round' stroke-linejoin='round'><line x1='19' y1='12' x2='5' y2='12'></line><polyline points='12 19 5 12 12 5'></polyline></svg>") !important;
        transform: none !important;
    }

    div[class*="st-key-btn_admin_sats_siguientes"] button:disabled p::after {
        background-image: url("data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='none' stroke='%2394a3b8' stroke-width='2.5' stroke-linecap='round' stroke-linejoin='round'><line x1='5' y1='12' x2='19' y2='12'></line><polyline points='12 5 19 12 12 19'></polyline></svg>") !important;
        transform: none !important;
    }

    /* Ocultar cualquier elemento residual de iconos de Streamlit en estos botones */
    div[class*="st-key-btn_admin_sats_anteriores"] button svg,
    div[class*="st-key-btn_admin_sats_anteriores"] button [data-testid="stIconMaterial"],
    div[class*="st-key-btn_admin_sats_siguientes"] button svg,
    div[class*="st-key-btn_admin_sats_siguientes"] button [data-testid="stIconMaterial"] {
        display: none !important;
    }

    /* Banner informativo central de navegación de sábados */
    .sat-nav-info-banner {
        text-align: center !important;
        font-weight: 700 !important;
        padding: 0.5rem !important;
        color: #17243D !important;
        font-family: 'Outfit', sans-serif !important;
        font-size: 1.05rem !important;
        display: flex !important;
        align-items: center !important;
        justify-content: center !important;
        min-height: 40px !important;
    }

    div[data-testid="stColumn"]:has(.saturday-col-marker) button.custom-header-btn p,
    div[data-testid="stElementContainer"]:has(.date-header-marker) + div[data-testid="stElementContainer"] button p {
        padding-right: 0px !important;
    }

    /* Embudo a la derecha del encabezado EXCLUSIVAMENTE en modo administrador */
    div[class*="st-key-popover_filtro"] button::after,
    div[data-testid="stElementContainer"]:has(.admin-filter-header-marker) + div[data-testid="stElementContainer"] button.custom-header-btn::after,
    div[data-testid="stElementContainer"]:has(.admin-filter-header-marker) + div[data-testid="stElementContainer"] button::after {
        content: "" !important;
        position: absolute !important;
        right: 9px !important;
        top: 50% !important;
        transform: translateY(-50%) !important;
        width: 16px !important;
        height: 16px !important;
        background-image: url("data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='%230f9a9b'><path d='M4.25 5.61C6.27 8.2 10 13 10 13v6c0 .55.45 1 1 1h2c.55 0 1-.45 1-1v-6s3.72-4.8 5.74-7.39A.998.998 0 0 0 18.95 4H5.04c-.83 0-1.3.95-.79 1.61z'/></svg>") !important;
        background-repeat: no-repeat !important;
        background-position: center !important;
        background-size: contain !important;
        pointer-events: none !important;
    }

    /* Contenedor flotante del menú desplegable tipo Excel (stPopoverBody) */
    div[data-testid="stPopoverBody"] {
        padding: 0.5rem 0.65rem 0.45rem 0.65rem !important;
        background: #ffffff !important;
        border: 1px solid #d1d5db !important;
        border-radius: 8px !important;
        box-shadow: 0 10px 25px -5px rgba(0, 0, 0, 0.15), 0 8px 10px -6px rgba(0, 0, 0, 0.1) !important;
        min-width: 275px !important;
        max-width: 320px !important;
        box-sizing: border-box !important;
    }

    /* Espaciado ceñido en el bloque vertical del popover */
    div[data-testid="stPopoverBody"] [data-testid="stVerticalBlock"] {
        gap: 0.15rem !important;
    }
    div[data-testid="stPopoverBody"] form [data-testid="stVerticalBlock"] {
        gap: 0.12rem !important;
    }
    div[data-testid="stPopoverBody"] div[data-testid="stElementContainer"] {
        margin: 0 !important;
        padding: 0 !important;
    }

    /* Acciones superiores estilo Excel (A-Z, Z-A, Borrar filtro) - ceñidas y compactas */
    div[data-testid="stPopoverBody"] div[class*="st-key-btn_ord_"],
    div[data-testid="stPopoverBody"] div[class*="st-key-btn_borrar_filtro_"] {
        margin: 0 !important;
        padding: 0 !important;
    }

    div[data-testid="stPopoverBody"] div[class*="st-key-btn_ord_"] button,
    div[data-testid="stPopoverBody"] div[class*="st-key-btn_borrar_filtro_"] button,
    .excel-menu-btn button {
        background: transparent !important;
        background-color: transparent !important;
        border: none !important;
        box-shadow: none !important;
        color: #1e293b !important;
        text-align: left !important;
        justify-content: flex-start !important;
        font-family: 'Plus Jakarta Sans', sans-serif !important;
        font-size: 0.80rem !important;
        font-weight: 500 !important;
        padding: 0.18rem 0.45rem !important;
        min-height: 25px !important;
        height: 25px !important;
        border-radius: 4px !important;
        width: 100% !important;
        display: flex !important;
        align-items: center !important;
        gap: 6px !important;
        margin: 0.04rem 0 !important;
        transition: background 0.12s ease !important;
    }

    div[data-testid="stPopoverBody"] div[class*="st-key-btn_ord_"] button svg,
    div[data-testid="stPopoverBody"] div[class*="st-key-btn_ord_"] button [data-testid="stIconMaterial"],
    div[data-testid="stPopoverBody"] div[class*="st-key-btn_borrar_filtro_"] button svg,
    div[data-testid="stPopoverBody"] div[class*="st-key-btn_borrar_filtro_"] button [data-testid="stIconMaterial"] {
        font-size: 0.95rem !important;
        width: 0.95rem !important;
        height: 0.95rem !important;
    }

    div[data-testid="stPopoverBody"] div[class*="st-key-btn_ord_"] button:hover:not(:disabled),
    div[data-testid="stPopoverBody"] div[class*="st-key-btn_borrar_filtro_"] button:hover:not(:disabled),
    .excel-menu-btn button:hover:not(:disabled) {
        background: #f1f5f9 !important;
        background-color: #f1f5f9 !important;
        color: #0f172a !important;
    }

    div[data-testid="stPopoverBody"] div[class*="st-key-btn_ord_"] button:disabled,
    div[data-testid="stPopoverBody"] div[class*="st-key-btn_borrar_filtro_"] button:disabled,
    .excel-menu-btn button:disabled {
        opacity: 0.45 !important;
        cursor: not-allowed !important;
    }

    div[data-testid="stPopoverBody"] div[class*="st-key-btn_ord_"] button p,
    div[data-testid="stPopoverBody"] div[class*="st-key-btn_ord_"] button span,
    div[data-testid="stPopoverBody"] div[class*="st-key-btn_borrar_filtro_"] button p,
    div[data-testid="stPopoverBody"] div[class*="st-key-btn_borrar_filtro_"] button span,
    .excel-menu-btn button p,
    .excel-menu-btn button span {
        color: #1e293b !important;
        font-size: 0.80rem !important;
        font-weight: 500 !important;
    }

    div[data-testid="stPopoverBody"] div[class*="st-key-btn_ord_"] button:hover:not(:disabled) p,
    div[data-testid="stPopoverBody"] div[class*="st-key-btn_ord_"] button:hover:not(:disabled) span,
    div[data-testid="stPopoverBody"] div[class*="st-key-btn_borrar_filtro_"] button:hover:not(:disabled) p,
    div[data-testid="stPopoverBody"] div[class*="st-key-btn_borrar_filtro_"] button:hover:not(:disabled) span,
    .excel-menu-btn button:hover:not(:disabled) p,
    .excel-menu-btn button:hover:not(:disabled) span {
        color: #0f172a !important;
    }

    /* Separador horizontal compacto */
    .excel-menu-divider {
        border: none !important;
        border-top: 1px solid #e2e8f0 !important;
        margin: 0.2rem 0 !important;
        height: 1px !important;
        padding: 0 !important;
    }

    /* Buscador interno del popover de Excel compacto */
    div[data-testid="stPopoverBody"]:has(.excel-apply-btn) div[data-testid="stTextInput"] {
        margin: 0.05rem 0 0.15rem 0 !important;
        padding: 0 !important;
    }
    div[data-testid="stPopoverBody"]:has(.excel-apply-btn) div[data-testid="stTextInput"] div[data-baseweb="input"] {
        border: 1px solid #cbd5e1 !important;
        border-radius: 6px !important;
        background: #f8fafc !important;
        min-height: 28px !important;
        height: 28px !important;
        padding: 0 4px !important;
        transition: all 0.2s ease !important;
    }
        background: #f8fafc !important;
        transition: all 0.2s ease !important;
    }

    div[data-testid="stPopoverBody"]:has(.excel-apply-btn) div[data-testid="stTextInput"] div[data-baseweb="input"]:focus-within {
        border-color: #1F5FD1 !important;
        box-shadow: 0 0 0 2px rgba(31, 95, 209, 0.18) !important;
        background: #ffffff !important;
    }

    div[data-testid="stPopoverBody"]:has(.excel-apply-btn) div[data-testid="stTextInput"] input {
        font-size: 0.82rem !important;
        padding: 0.35rem 0.6rem !important;
        border: none !important;
        outline: none !important;
        box-shadow: none !important;
        background: transparent !important;
        color: #1e293b !important;
    }

    /* Campo de contraseña en popover de inicio de sesión de Administrador */
    div[class*="st-key-admin_pwd_popover"] div[data-baseweb="input"],
    div[data-testid="stTextInput"]:has(input[type="password"]) div[data-baseweb="input"] {
        border: 1.5px solid #cbd5e1 !important;
        border-radius: 8px !important;
        background-color: #ffffff !important;
        padding: 2px 4px !important;
        transition: border-color 0.2s ease, box-shadow 0.2s ease !important;
        box-shadow: none !important;
    }

    div[class*="st-key-admin_pwd_popover"] div[data-baseweb="input"]:hover,
    div[data-testid="stTextInput"]:has(input[type="password"]) div[data-baseweb="input"]:hover {
        border-color: #94a3b8 !important;
    }

    div[class*="st-key-admin_pwd_popover"] div[data-baseweb="input"]:focus-within,
    div[data-testid="stTextInput"]:has(input[type="password"]) div[data-baseweb="input"]:focus-within {
        border-color: #1F5FD1 !important;
        box-shadow: 0 0 0 3px rgba(31, 95, 209, 0.18) !important;
    }

    div[class*="st-key-admin_pwd_popover"] input,
    div[data-testid="stTextInput"]:has(input[type="password"]) input {
        border: none !important;
        outline: none !important;
        box-shadow: none !important;
        background: transparent !important;
        font-size: 0.92rem !important;
        color: #17243D !important;
        padding: 6px 8px !important;
    }

    div[class*="st-key-admin_pwd_popover"] button,
    div[data-testid="stTextInput"]:has(input[type="password"]) button {
        border: none !important;
        background: transparent !important;
        color: #64748b !important;
    }

    /* Casillas de verificación del menú ceñidas y compactas */
    div[data-testid="stPopoverBody"] div[data-testid="stElementContainer"]:has(div[data-testid="stCheckbox"]) {
        margin: 0 !important;
        padding: 0 !important;
    }

    div[data-testid="stPopoverBody"] div[data-testid="stCheckbox"] {
        padding: 0.04rem 0.1rem !important;
        margin: 0 !important;
        min-height: 20px !important;
    }

    div[data-testid="stPopoverBody"] div[data-testid="stCheckbox"] label {
        margin: 0 !important;
        padding: 0 !important;
        gap: 6px !important;
        min-height: 20px !important;
    }

    div[data-testid="stPopoverBody"] div[data-testid="stCheckbox"] div[data-baseweb="checkbox"] {
        margin: 0 !important;
        padding: 0 !important;
    }

    div[data-testid="stPopoverBody"] div[data-testid="stCheckbox"] p {
        font-size: 0.77rem !important;
        font-weight: 500 !important;
        color: #1e293b !important;
        line-height: 1.15 !important;
        margin: 0 !important;
        padding: 0 !important;
    }

    /* Scrollbar estilizada para la lista de médicos */
    div[data-testid="stPopoverBody"] [data-testid="stVerticalBlock"]::-webkit-scrollbar {
        width: 5px !important;
    }
    div[data-testid="stPopoverBody"] [data-testid="stVerticalBlock"]::-webkit-scrollbar-thumb {
        background: #cbd5e1 !important;
        border-radius: 4px !important;
    }
    div[data-testid="stPopoverBody"] [data-testid="stVerticalBlock"]::-webkit-scrollbar-thumb:hover {
        background: #94a3b8 !important;
    }

    /* Botón "Aplicar" del popover de filtro Excel: compacto, borde azul #1F5FD1, fondo blanco, hover #1F5FD1 */
    div[data-testid="stPopoverBody"]:has(.excel-apply-btn) div[class*="st-key-btn_aplicar"] button,
    div[data-testid="stPopoverBody"]:has(.excel-apply-btn) button[data-testid="stBaseButton-primary"],
    div[data-testid="stPopoverBody"] div[class*="st-key-btn_aplicar"] button,
    div[class*="st-key-btn_aplicar"] button,
    .excel-apply-btn button {
        background-color: #ffffff !important;
        background: #ffffff !important;
        color: #1F5FD1 !important;
        border: 1.5px solid #1F5FD1 !important;
        border-color: #1F5FD1 !important;
        border-radius: 7px !important;
        font-family: 'Plus Jakarta Sans', sans-serif !important;
        font-weight: 600 !important;
        font-size: 0.82rem !important;
        padding: 0.28rem 0.75rem !important;
        min-height: 30px !important;
        height: 30px !important;
        width: 100% !important;
        box-shadow: 0 1px 3px rgba(31, 95, 209, 0.1) !important;
        transition: all 0.2s ease !important;
    }

    div[data-testid="stPopoverBody"]:has(.excel-apply-btn) div[class*="st-key-btn_aplicar"] button *,
    div[data-testid="stPopoverBody"]:has(.excel-apply-btn) button[data-testid="stBaseButton-primary"] *,
    div[data-testid="stPopoverBody"] div[class*="st-key-btn_aplicar"] button *,
    div[class*="st-key-btn_aplicar"] button *,
    .excel-apply-btn button * {
        color: #1F5FD1 !important;
        fill: #1F5FD1 !important;
        font-weight: 600 !important;
        font-size: 0.82rem !important;
        background-color: transparent !important;
        text-shadow: none !important;
    }

    div[data-testid="stPopoverBody"]:has(.excel-apply-btn) div[class*="st-key-btn_aplicar"] button:hover:not(:disabled),
    div[data-testid="stPopoverBody"]:has(.excel-apply-btn) button[data-testid="stBaseButton-primary"]:hover:not(:disabled),
    div[data-testid="stPopoverBody"] div[class*="st-key-btn_aplicar"] button:hover:not(:disabled),
    div[class*="st-key-btn_aplicar"] button:hover:not(:disabled),
    .excel-apply-btn button:hover:not(:disabled) {
        background-color: #1F5FD1 !important;
        background: #1F5FD1 !important;
        border-color: #1F5FD1 !important;
        color: #ffffff !important;
        transform: translateY(-1px) !important;
        box-shadow: 0 4px 12px rgba(31, 95, 209, 0.35) !important;
    }

    div[data-testid="stPopoverBody"]:has(.excel-apply-btn) div[class*="st-key-btn_aplicar"] button:hover:not(:disabled) *,
    div[data-testid="stPopoverBody"]:has(.excel-apply-btn) button[data-testid="stBaseButton-primary"]:hover:not(:disabled) *,
    div[data-testid="stPopoverBody"] div[class*="st-key-btn_aplicar"] button:hover:not(:disabled) *,
    div[class*="st-key-btn_aplicar"] button:hover:not(:disabled) *,
    .excel-apply-btn button:hover:not(:disabled) * {
        color: #ffffff !important;
        fill: #ffffff !important;
    }

    div[data-testid="stPopoverBody"]:has(.excel-apply-btn) div[class*="st-key-btn_aplicar"] button:active:not(:disabled),
    div[data-testid="stPopoverBody"]:has(.excel-apply-btn) button[data-testid="stBaseButton-primary"]:active:not(:disabled),
    div[data-testid="stPopoverBody"] div[class*="st-key-btn_aplicar"] button:active:not(:disabled),
    div[class*="st-key-btn_aplicar"] button:active:not(:disabled),
    .excel-apply-btn button:active:not(:disabled) {
        background-color: #184eb0 !important;
        background: #184eb0 !important;
        border-color: #184eb0 !important;
        color: #ffffff !important;
        transform: translateY(0px) !important;
        box-shadow: 0 1px 3px rgba(31, 95, 209, 0.2) !important;
    }

    div[data-testid="stPopoverBody"]:has(.excel-apply-btn) div[class*="st-key-btn_aplicar"] button:active:not(:disabled) *,
    div[data-testid="stPopoverBody"]:has(.excel-apply-btn) button[data-testid="stBaseButton-primary"]:active:not(:disabled) *,
    div[data-testid="stPopoverBody"] div[class*="st-key-btn_aplicar"] button:active:not(:disabled) *,
    div[class*="st-key-btn_aplicar"] button:active:not(:disabled) *,
    .excel-apply-btn button:active:not(:disabled) * {
        color: #ffffff !important;
        fill: #ffffff !important;
    }

    /* Estado Deshabilitado del botón Aplicar cuando no hay selección */
    div[data-testid="stPopoverBody"]:has(.excel-apply-btn) div[class*="st-key-btn_aplicar"] button:disabled,
    div[data-testid="stPopoverBody"]:has(.excel-apply-btn) button[data-testid="stBaseButton-primary"]:disabled,
    div[data-testid="stPopoverBody"] div[class*="st-key-btn_aplicar"] button:disabled,
    div[class*="st-key-btn_aplicar"] button:disabled,
    .excel-apply-btn button:disabled,
    .excel-apply-btn button.btn-aplicar-deshabilitado,
    button.btn-aplicar-deshabilitado {
        background-color: #f8fafc !important;
        background: #f8fafc !important;
        border: 1.5px solid #e2e8f0 !important;
        border-color: #e2e8f0 !important;
        color: #94a3b8 !important;
        opacity: 0.55 !important;
        cursor: not-allowed !important;
        pointer-events: none !important;
        box-shadow: none !important;
        transform: none !important;
    }

    div[data-testid="stPopoverBody"]:has(.excel-apply-btn) div[class*="st-key-btn_aplicar"] button:disabled *,
    div[data-testid="stPopoverBody"]:has(.excel-apply-btn) button[data-testid="stBaseButton-primary"]:disabled *,
    div[data-testid="stPopoverBody"] div[class*="st-key-btn_aplicar"] button:disabled *,
    div[class*="st-key-btn_aplicar"] button:disabled *,
    .excel-apply-btn button:disabled *,
    .excel-apply-btn button.btn-aplicar-deshabilitado * {
        color: #94a3b8 !important;
        fill: #94a3b8 !important;
    }


    /* ========================================================= */
    /* BOTONES ESTILO "AGREGAR MÉDICO" (Borde azul #1D88F3, fondo blanco, hover sólido #1D88F3) */
    /* Aplica a: Agregar Médico, Confirmar (Modal Drag & Drop), Iniciar Sesión, Cerrar Sesión, Sincronizar */
    /* ========================================================= */
    div[class*="st-key-btn_agregar_medico"] button,
    div[class*="st-key-btn_confirmar_drag_drop"] button,
    div[class*="st-key-btn_confirmar_drag_drop"] button[data-testid="stBaseButton-primary"],
    button[data-testid*="btn_confirmar_drag_drop"],
    div[data-testid="stDialog"] div[class*="st-key-btn_confirmar_drag_drop"] button,
    div[role="dialog"] div[class*="st-key-btn_confirmar_drag_drop"] button,
    div[class*="st-key-btn_admin_iniciar_sesion"] button,
    div.st-key-btn_admin_iniciar_sesion button,
    div[data-testid="stPopoverBody"] div[class*="st-key-btn_admin_iniciar_sesion"] button,
    div[data-testid="stPopoverBody"] button[data-testid*="btn_admin_iniciar_sesion"],
    button[data-testid*="btn_admin_iniciar_sesion"],
    .admin-login-btn-wrap + div button,
    div:has(.admin-login-btn-wrap) button,
    div[class*="st-key-btn_admin_cerrar_sesion"] button,
    div[data-testid="stPopoverBody"] div[class*="st-key-btn_admin_cerrar_sesion"] button,
    button[data-testid*="btn_admin_cerrar_sesion"],
    div[class*="st-key-btn_admin_sincronizar_sp"] button,
    div[data-testid="stPopoverBody"] div[class*="st-key-btn_admin_sincronizar_sp"] button,
    button[data-testid*="btn_admin_sincronizar_sp"] {
        background: #ffffff !important;
        background-color: #ffffff !important;
        color: #1D88F3 !important;
        border: 1.5px solid #1D88F3 !important;
        border-color: #1D88F3 !important;
        border-radius: 8px !important;
        box-shadow: 0 1px 4px rgba(29, 136, 243, 0.12) !important;
        font-family: 'Outfit', sans-serif !important;
        font-weight: 600 !important;
        font-size: 0.85rem !important;
        transition: all 0.2s ease !important;
    }

    div[class*="st-key-btn_agregar_medico"] button *,
    div[class*="st-key-btn_confirmar_drag_drop"] button *,
    button[data-testid*="btn_confirmar_drag_drop"] *,
    div[data-testid="stDialog"] div[class*="st-key-btn_confirmar_drag_drop"] button *,
    div[role="dialog"] div[class*="st-key-btn_confirmar_drag_drop"] button *,
    div[class*="st-key-btn_admin_iniciar_sesion"] button *,
    div[data-testid="stPopoverBody"] div[class*="st-key-btn_admin_iniciar_sesion"] button *,
    button[data-testid*="btn_admin_iniciar_sesion"] *,
    .admin-login-btn-wrap + div button *,
    div:has(.admin-login-btn-wrap) button *,
    div[class*="st-key-btn_admin_cerrar_sesion"] button *,
    div[data-testid="stPopoverBody"] div[class*="st-key-btn_admin_cerrar_sesion"] button *,
    button[data-testid*="btn_admin_cerrar_sesion"] *,
    div[class*="st-key-btn_admin_sincronizar_sp"] button *,
    div[data-testid="stPopoverBody"] div[class*="st-key-btn_admin_sincronizar_sp"] button *,
    button[data-testid*="btn_admin_sincronizar_sp"] * {
        color: #1D88F3 !important;
        fill: #1D88F3 !important;
        background-color: transparent !important;
        font-weight: 600 !important;
        text-shadow: none !important;
    }

    div[class*="st-key-btn_agregar_medico"] button:hover:not(:disabled),
    div[class*="st-key-btn_confirmar_drag_drop"] button:hover:not(:disabled),
    button[data-testid*="btn_confirmar_drag_drop"]:hover:not(:disabled),
    div[data-testid="stDialog"] div[class*="st-key-btn_confirmar_drag_drop"] button:hover:not(:disabled),
    div[role="dialog"] div[class*="st-key-btn_confirmar_drag_drop"] button:hover:not(:disabled),
    div[class*="st-key-btn_admin_iniciar_sesion"] button:hover:not(:disabled),
    div.st-key-btn_admin_iniciar_sesion button:hover:not(:disabled),
    div[data-testid="stPopoverBody"] div[class*="st-key-btn_admin_iniciar_sesion"] button:hover:not(:disabled),
    div[data-testid="stPopoverBody"] button[data-testid*="btn_admin_iniciar_sesion"]:hover:not(:disabled),
    button[data-testid*="btn_admin_iniciar_sesion"]:hover:not(:disabled),
    .admin-login-btn-wrap + div button:hover:not(:disabled),
    div:has(.admin-login-btn-wrap) button:hover:not(:disabled),
    div[class*="st-key-btn_admin_cerrar_sesion"] button:hover:not(:disabled),
    div[data-testid="stPopoverBody"] div[class*="st-key-btn_admin_cerrar_sesion"] button:hover:not(:disabled),
    button[data-testid*="btn_admin_cerrar_sesion"]:hover:not(:disabled),
    div[class*="st-key-btn_admin_sincronizar_sp"] button:hover:not(:disabled),
    div[data-testid="stPopoverBody"] div[class*="st-key-btn_admin_sincronizar_sp"] button:hover:not(:disabled),
    button[data-testid*="btn_admin_sincronizar_sp"]:hover:not(:disabled) {
        background: #1D88F3 !important;
        background-color: #1D88F3 !important;
        border-color: #1D88F3 !important;
        color: #ffffff !important;
        box-shadow: 0 4px 12px rgba(29, 136, 243, 0.35) !important;
        transform: translateY(-1px) !important;
    }

    div[class*="st-key-btn_agregar_medico"] button:hover:not(:disabled) *,
    div[class*="st-key-btn_confirmar_drag_drop"] button:hover:not(:disabled) *,
    button[data-testid*="btn_confirmar_drag_drop"]:hover:not(:disabled) *,
    div[data-testid="stDialog"] div[class*="st-key-btn_confirmar_drag_drop"] button:hover:not(:disabled) *,
    div[role="dialog"] div[class*="st-key-btn_confirmar_drag_drop"] button:hover:not(:disabled) *,
    div[class*="st-key-btn_admin_iniciar_sesion"] button:hover:not(:disabled) *,
    div[data-testid="stPopoverBody"] div[class*="st-key-btn_admin_iniciar_sesion"] button:hover:not(:disabled) *,
    button[data-testid*="btn_admin_iniciar_sesion"]:hover:not(:disabled) *,
    .admin-login-btn-wrap + div button:hover:not(:disabled) *,
    div:has(.admin-login-btn-wrap) button:hover:not(:disabled) *,
    div[class*="st-key-btn_admin_cerrar_sesion"] button:hover:not(:disabled) *,
    div[data-testid="stPopoverBody"] div[class*="st-key-btn_admin_cerrar_sesion"] button:hover:not(:disabled) *,
    button[data-testid*="btn_admin_cerrar_sesion"]:hover:not(:disabled) *,
    div[class*="st-key-btn_admin_sincronizar_sp"] button:hover:not(:disabled) *,
    div[data-testid="stPopoverBody"] div[class*="st-key-btn_admin_sincronizar_sp"] button:hover:not(:disabled) *,
    button[data-testid*="btn_admin_sincronizar_sp"]:hover:not(:disabled) * {
        color: #ffffff !important;
        fill: #ffffff !important;
    }

    div[class*="st-key-btn_agregar_medico"] button:active:not(:disabled),
    div[class*="st-key-btn_agregar_medico"] button:focus:not(:disabled),
    div[class*="st-key-btn_agregar_medico"] button:focus-visible:not(:disabled),
    div[data-testid="stDialog"] div[class*="st-key-btn_agregar_medico"] button:active:not(:disabled),
    div[data-testid="stDialog"] div[class*="st-key-btn_agregar_medico"] button:focus:not(:disabled),
    div[class*="st-key-btn_confirmar_drag_drop"] button:active:not(:disabled),
    div[class*="st-key-btn_confirmar_drag_drop"] button:focus:not(:disabled),
    button[data-testid*="btn_confirmar_drag_drop"]:active:not(:disabled),
    button[data-testid*="btn_confirmar_drag_drop"]:focus:not(:disabled),
    div[data-testid="stDialog"] div[class*="st-key-btn_confirmar_drag_drop"] button:active:not(:disabled),
    div[data-testid="stDialog"] div[class*="st-key-btn_confirmar_drag_drop"] button:focus:not(:disabled),
    div[role="dialog"] div[class*="st-key-btn_confirmar_drag_drop"] button:active:not(:disabled),
    div[role="dialog"] div[class*="st-key-btn_confirmar_drag_drop"] button:focus:not(:disabled),
    div[class*="st-key-btn_admin_iniciar_sesion"] button:active:not(:disabled),
    div[class*="st-key-btn_admin_iniciar_sesion"] button:focus:not(:disabled),
    div.st-key-btn_admin_iniciar_sesion button:active:not(:disabled),
    div.st-key-btn_admin_iniciar_sesion button:focus:not(:disabled),
    div[data-testid="stPopoverBody"] div[class*="st-key-btn_admin_iniciar_sesion"] button:active:not(:disabled),
    div[data-testid="stPopoverBody"] div[class*="st-key-btn_admin_iniciar_sesion"] button:focus:not(:disabled),
    div[data-testid="stPopoverBody"] button[data-testid*="btn_admin_iniciar_sesion"]:active:not(:disabled),
    div[data-testid="stPopoverBody"] button[data-testid*="btn_admin_iniciar_sesion"]:focus:not(:disabled),
    button[data-testid*="btn_admin_iniciar_sesion"]:active:not(:disabled),
    button[data-testid*="btn_admin_iniciar_sesion"]:focus:not(:disabled),
    .admin-login-btn-wrap + div button:active:not(:disabled),
    .admin-login-btn-wrap + div button:focus:not(:disabled),
    div:has(.admin-login-btn-wrap) button:active:not(:disabled),
    div:has(.admin-login-btn-wrap) button:focus:not(:disabled),
    div[class*="st-key-btn_admin_cerrar_sesion"] button:active:not(:disabled),
    div[class*="st-key-btn_admin_cerrar_sesion"] button:focus:not(:disabled),
    div[data-testid="stPopoverBody"] div[class*="st-key-btn_admin_cerrar_sesion"] button:active:not(:disabled),
    div[data-testid="stPopoverBody"] div[class*="st-key-btn_admin_cerrar_sesion"] button:focus:not(:disabled),
    button[data-testid*="btn_admin_cerrar_sesion"]:active:not(:disabled),
    button[data-testid*="btn_admin_cerrar_sesion"]:focus:not(:disabled),
    div[class*="st-key-btn_admin_sincronizar_sp"] button:active:not(:disabled),
    div[class*="st-key-btn_admin_sincronizar_sp"] button:focus:not(:disabled),
    div[data-testid="stPopoverBody"] div[class*="st-key-btn_admin_sincronizar_sp"] button:active:not(:disabled),
    div[data-testid="stPopoverBody"] div[class*="st-key-btn_admin_sincronizar_sp"] button:focus:not(:disabled),
    button[data-testid*="btn_admin_sincronizar_sp"]:active:not(:disabled),
    button[data-testid*="btn_admin_sincronizar_sp"]:focus:not(:disabled) {
        background: #1670cb !important;
        background-color: #1670cb !important;
        border-color: #1670cb !important;
        color: #ffffff !important;
        transform: translateY(0px) !important;
        box-shadow: 0 0 0 3px rgba(29, 136, 243, 0.25), 0 1px 3px rgba(29, 136, 243, 0.2) !important;
    }

    div[class*="st-key-btn_agregar_medico"] button:active:not(:disabled) *,
    div[class*="st-key-btn_agregar_medico"] button:focus:not(:disabled) *,
    div[class*="st-key-btn_agregar_medico"] button:focus-visible:not(:disabled) *,
    div[data-testid="stDialog"] div[class*="st-key-btn_agregar_medico"] button:active:not(:disabled) *,
    div[data-testid="stDialog"] div[class*="st-key-btn_agregar_medico"] button:focus:not(:disabled) *,
    div[class*="st-key-btn_confirmar_drag_drop"] button:active:not(:disabled) *,
    div[class*="st-key-btn_confirmar_drag_drop"] button:focus:not(:disabled) *,
    button[data-testid*="btn_confirmar_drag_drop"]:active:not(:disabled) *,
    button[data-testid*="btn_confirmar_drag_drop"]:focus:not(:disabled) *,
    div[data-testid="stDialog"] div[class*="st-key-btn_confirmar_drag_drop"] button:active:not(:disabled) *,
    div[data-testid="stDialog"] div[class*="st-key-btn_confirmar_drag_drop"] button:focus:not(:disabled) *,
    div[role="dialog"] div[class*="st-key-btn_confirmar_drag_drop"] button:active:not(:disabled) *,
    div[role="dialog"] div[class*="st-key-btn_confirmar_drag_drop"] button:focus:not(:disabled) *,
    div[class*="st-key-btn_admin_iniciar_sesion"] button:active:not(:disabled) *,
    div[class*="st-key-btn_admin_iniciar_sesion"] button:focus:not(:disabled) *,
    div[data-testid="stPopoverBody"] div[class*="st-key-btn_admin_iniciar_sesion"] button:active:not(:disabled) *,
    div[data-testid="stPopoverBody"] div[class*="st-key-btn_admin_iniciar_sesion"] button:focus:not(:disabled) *,
    button[data-testid*="btn_admin_iniciar_sesion"]:active:not(:disabled) *,
    button[data-testid*="btn_admin_iniciar_sesion"]:focus:not(:disabled) *,
    .admin-login-btn-wrap + div button:active:not(:disabled) *,
    .admin-login-btn-wrap + div button:focus:not(:disabled) *,
    div:has(.admin-login-btn-wrap) button:active:not(:disabled) *,
    div:has(.admin-login-btn-wrap) button:focus:not(:disabled) *,
    div[class*="st-key-btn_admin_cerrar_sesion"] button:active:not(:disabled) *,
    div[class*="st-key-btn_admin_cerrar_sesion"] button:focus:not(:disabled) *,
    div[data-testid="stPopoverBody"] div[class*="st-key-btn_admin_cerrar_sesion"] button:active:not(:disabled) *,
    div[data-testid="stPopoverBody"] div[class*="st-key-btn_admin_cerrar_sesion"] button:focus:not(:disabled) *,
    button[data-testid*="btn_admin_cerrar_sesion"]:active:not(:disabled) *,
    button[data-testid*="btn_admin_cerrar_sesion"]:focus:not(:disabled) *,
    div[class*="st-key-btn_admin_sincronizar_sp"] button:active:not(:disabled) *,
    div[class*="st-key-btn_admin_sincronizar_sp"] button:focus:not(:disabled) *,
    div[data-testid="stPopoverBody"] div[class*="st-key-btn_admin_sincronizar_sp"] button:active:not(:disabled) *,
    div[data-testid="stPopoverBody"] div[class*="st-key-btn_admin_sincronizar_sp"] button:focus:not(:disabled) *,
    button[data-testid*="btn_admin_sincronizar_sp"]:active:not(:disabled) *,
    button[data-testid*="btn_admin_sincronizar_sp"]:focus:not(:disabled) * {
        color: #ffffff !important;
        fill: #ffffff !important;
    }

    /* Estado Deshabilitado para botón Confirmar */
    div[class*="st-key-btn_confirmar_drag_drop"] button:disabled,
    button[data-testid*="btn_confirmar_drag_drop"]:disabled {
        background-color: #f8fafc !important;
        background: #f8fafc !important;
        border: 1.5px solid #e2e8f0 !important;
        border-color: #e2e8f0 !important;
        color: #94a3b8 !important;
        opacity: 0.55 !important;
        cursor: not-allowed !important;
        pointer-events: none !important;
        box-shadow: none !important;
        transform: none !important;
    }
    div[class*="st-key-btn_confirmar_drag_drop"] button:disabled *,
    button[data-testid*="btn_confirmar_drag_drop"]:disabled * {
        color: #94a3b8 !important;
        fill: #94a3b8 !important;
    }

    /* ========================================================= */
    /* BOTÓN "CANCELAR" (Borde rojo #ef4444, fondo blanco, hover rojo sólido #ef4444) */
    /* ========================================================= */
    div[class*="st-key-btn_cancelar_drag_drop"] button,
    div[class*="st-key-btn_cancelar_drag_drop"] button[data-testid="stBaseButton-secondary"],
    button[data-testid*="btn_cancelar_drag_drop"],
    div[data-testid="stDialog"] div[class*="st-key-btn_cancelar_drag_drop"] button,
    div[role="dialog"] div[class*="st-key-btn_cancelar_drag_drop"] button,
    div[class*="st-key-btn_cancel_delete_action"] button,
    button[data-testid*="btn_cancel_delete_action"] {
        background: #ffffff !important;
        background-color: #ffffff !important;
        color: #ef4444 !important;
        border: 1.5px solid #ef4444 !important;
        border-color: #ef4444 !important;
        border-radius: 8px !important;
        box-shadow: 0 1px 4px rgba(239, 68, 68, 0.12) !important;
        font-family: 'Outfit', sans-serif !important;
        font-weight: 600 !important;
        font-size: 0.85rem !important;
        transition: all 0.2s ease !important;
    }

    div[class*="st-key-btn_cancelar_drag_drop"] button *,
    button[data-testid*="btn_cancelar_drag_drop"] *,
    div[data-testid="stDialog"] div[class*="st-key-btn_cancelar_drag_drop"] button *,
    div[role="dialog"] div[class*="st-key-btn_cancelar_drag_drop"] button *,
    div[class*="st-key-btn_cancel_delete_action"] button *,
    button[data-testid*="btn_cancel_delete_action"] * {
        color: #ef4444 !important;
        fill: #ef4444 !important;
        background-color: transparent !important;
        font-weight: 600 !important;
        text-shadow: none !important;
    }

    div[class*="st-key-btn_cancelar_drag_drop"] button:hover:not(:disabled),
    button[data-testid*="btn_cancelar_drag_drop"]:hover:not(:disabled),
    div[data-testid="stDialog"] div[class*="st-key-btn_cancelar_drag_drop"] button:hover:not(:disabled),
    div[role="dialog"] div[class*="st-key-btn_cancelar_drag_drop"] button:hover:not(:disabled),
    div[class*="st-key-btn_cancel_delete_action"] button:hover:not(:disabled),
    button[data-testid*="btn_cancel_delete_action"]:hover:not(:disabled) {
        background: #ef4444 !important;
        background-color: #ef4444 !important;
        border-color: #ef4444 !important;
        color: #ffffff !important;
        box-shadow: 0 4px 12px rgba(239, 68, 68, 0.35) !important;
        transform: translateY(-1px) !important;
    }

    div[class*="st-key-btn_cancelar_drag_drop"] button:hover:not(:disabled) *,
    button[data-testid*="btn_cancelar_drag_drop"]:hover:not(:disabled) *,
    div[data-testid="stDialog"] div[class*="st-key-btn_cancelar_drag_drop"] button:hover:not(:disabled) *,
    div[role="dialog"] div[class*="st-key-btn_cancelar_drag_drop"] button:hover:not(:disabled) *,
    div[class*="st-key-btn_cancel_delete_action"] button:hover:not(:disabled) *,
    button[data-testid*="btn_cancel_delete_action"]:hover:not(:disabled) * {
        color: #ffffff !important;
        fill: #ffffff !important;
    }

    div[class*="st-key-btn_cancelar_drag_drop"] button:active:not(:disabled),
    button[data-testid*="btn_cancelar_drag_drop"]:active:not(:disabled),
    div[data-testid="stDialog"] div[class*="st-key-btn_cancelar_drag_drop"] button:active:not(:disabled),
    div[role="dialog"] div[class*="st-key-btn_cancelar_drag_drop"] button:active:not(:disabled),
    div[class*="st-key-btn_cancel_delete_action"] button:active:not(:disabled),
    button[data-testid*="btn_cancel_delete_action"]:active:not(:disabled) {
        background: #dc2626 !important;
        background-color: #dc2626 !important;
        border-color: #dc2626 !important;
        transform: translateY(0px) !important;
        box-shadow: 0 1px 3px rgba(239, 68, 68, 0.2) !important;
    }

    div[class*="st-key-btn_cancelar_drag_drop"] button:active:not(:disabled) *,
    button[data-testid*="btn_cancelar_drag_drop"]:active:not(:disabled) *,
    div[data-testid="stDialog"] div[class*="st-key-btn_cancelar_drag_drop"] button:active:not(:disabled) *,
    div[role="dialog"] div[class*="st-key-btn_cancelar_drag_drop"] button:active:not(:disabled) *,
    div[class*="st-key-btn_cancel_delete_action"] button:active:not(:disabled) *,
    button[data-testid*="btn_cancel_delete_action"]:active:not(:disabled) * {
        color: #ffffff !important;
        fill: #ffffff !important;
    }

    /* ========================================================= */
    /* ENCABEZADOS DE SÁBADOS: COLOR UNIFICADO #F0FBFB            */
    /* ========================================================= */
    div[data-testid="stColumn"]:has(.saturday-col-marker) div[class*="st-key-popover_filtro"] button,
    div[data-testid="column"]:has(.saturday-col-marker) div[class*="st-key-popover_filtro"] button,
    div[data-testid="stColumn"]:has(.saturday-col-marker) div[class*="st-key-btn_ordenar_pub"] button,
    div[data-testid="column"]:has(.saturday-col-marker) div[class*="st-key-btn_ordenar_pub"] button,
    div[data-testid="stElementContainer"]:has(.admin-filter-header-marker) + div[data-testid="stElementContainer"] button,
    div[data-testid="stElementContainer"]:has(.sat-header-pub-marker) + div[data-testid="stElementContainer"] button,
    div[data-testid="stElementContainer"]:has(.date-header-marker) + div[data-testid="stElementContainer"] button,
    div[class*="st-key-popover_filtro"] button,
    div[class*="st-key-btn_ordenar_pub"] button {
        background: #F0FBFB !important;
        background-color: #F0FBFB !important;
        color: #17243D !important;
        border: 1.5px solid #ccebee !important;
        box-shadow: 0 2px 6px rgba(23, 36, 61, 0.05) !important;
    }

    div[data-testid="stColumn"]:has(.saturday-col-marker) div[class*="st-key-popover_filtro"] button *,
    div[data-testid="column"]:has(.saturday-col-marker) div[class*="st-key-popover_filtro"] button *,
    div[data-testid="stColumn"]:has(.saturday-col-marker) div[class*="st-key-btn_ordenar_pub"] button *,
    div[data-testid="column"]:has(.saturday-col-marker) div[class*="st-key-btn_ordenar_pub"] button *,
    div[data-testid="stElementContainer"]:has(.admin-filter-header-marker) + div[data-testid="stElementContainer"] button *,
    div[data-testid="stElementContainer"]:has(.sat-header-pub-marker) + div[data-testid="stElementContainer"] button *,
    div[data-testid="stElementContainer"]:has(.date-header-marker) + div[data-testid="stElementContainer"] button *,
    div[class*="st-key-popover_filtro"] button *,
    div[class*="st-key-btn_ordenar_pub"] button * {
        color: #17243D !important;
        font-family: 'Outfit', sans-serif !important;
        font-weight: 700 !important;
    }

    div[data-testid="stColumn"]:has(.saturday-col-marker) div[class*="st-key-popover_filtro"] button:hover,
    div[data-testid="column"]:has(.saturday-col-marker) div[class*="st-key-popover_filtro"] button:hover,
    div[data-testid="stElementContainer"]:has(.admin-filter-header-marker) + div[data-testid="stElementContainer"] button:hover,
    div[data-testid="stElementContainer"]:has(.date-header-marker) + div[data-testid="stElementContainer"] button:hover,
    div[class*="st-key-popover_filtro"] button:hover,
    div[class*="st-key-btn_ordenar_pub"] button:hover {
        background: #e2f6f7 !important;
        background-color: #e2f6f7 !important;
        border-color: #0f9a9b !important;
    }

    div[class*="st-key-popover_filtro"] button::after,
    div[data-testid="stElementContainer"]:has(.admin-filter-header-marker) + div[data-testid="stElementContainer"] button::after {
        content: "" !important;
        position: absolute !important;
        right: 10px !important;
        top: 50% !important;
        transform: translateY(-50%) !important;
        width: 14px !important;
        height: 14px !important;
        background: url("data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='%230f9a9b'><polygon points='22 3 2 3 10 12.46 10 19 14 21 14 12.46 22 3'></polygon></svg>") no-repeat center !important;
        background-size: contain !important;
        pointer-events: none !important;
        z-index: 2 !important;
    }

    /* ========================================================= */
    /* SKELETON LOADER ANIMADO CON SHIMMER SUAVE                  */
    /* ========================================================= */
    .calendar-skeleton-overlay {
        width: 100% !important;
        margin-top: 0.5rem !important;
        margin-bottom: 1.5rem !important;
        box-sizing: border-box !important;
        opacity: 1 !important;
        transition: opacity 0.22s ease-out !important;
        pointer-events: none !important;
    }

    .skeleton-nav-row {
        display: flex !important;
        justify-content: space-between !important;
        align-items: center !important;
        gap: 1rem !important;
        margin-bottom: 1.2rem !important;
        width: 100% !important;
    }

    .skeleton-nav-btn {
        height: 38px !important;
        flex: 1.2 !important;
        max-width: 220px !important;
        border-radius: 8px !important;
    }

    .skeleton-nav-banner {
        height: 34px !important;
        flex: 2 !important;
        max-width: 380px !important;
        border-radius: 20px !important;
    }

    .skeleton-cols-grid {
        display: grid !important;
        grid-template-columns: repeat(4, 1fr) !important;
        gap: 1.25rem !important;
        width: 100% !important;
        box-sizing: border-box !important;
    }

    @media (max-width: 992px) {
        .skeleton-cols-grid {
            grid-template-columns: repeat(2, 1fr) !important;
        }
    }

    @media (max-width: 576px) {
        .skeleton-cols-grid {
            grid-template-columns: 1fr !important;
        }
    }

    .skeleton-col {
        background: #ffffff !important;
        border: 1px solid #e2e8f0 !important;
        border-radius: 12px !important;
        padding: 0.8rem !important;
        box-sizing: border-box !important;
        display: flex !important;
        flex-direction: column !important;
        gap: 0.55rem !important;
        box-shadow: 0 1px 3px rgba(0, 0, 0, 0.02) !important;
    }

    .skeleton-col-header {
        height: 38px !important;
        border-radius: 8px !important;
        margin-bottom: 0.3rem !important;
    }

    .skeleton-col-cards {
        display: flex !important;
        flex-direction: column !important;
        gap: 0.45rem !important;
        flex: 1 !important;
    }

    .skeleton-card {
        height: 36px !important;
        border-radius: 6px !important;
    }

    .skeleton-action-btn-1 {
        height: 38px !important;
        border-radius: 8px !important;
        margin-top: 0.4rem !important;
    }

    .skeleton-action-btn-2 {
        height: 38px !important;
        border-radius: 8px !important;
    }

    @keyframes skeleton-shimmer-anim {
        0% {
            background-position: -200% 0;
        }
        100% {
            background-position: 200% 0;
        }
    }

    .skeleton-shimmer-box {
        background: linear-gradient(
            90deg,
            #f1f5f9 0%,
            #e2e8f0 35%,
            #f8fafc 50%,
            #e2e8f0 65%,
            #f1f5f9 100%
        ) !important;
        background-size: 200% 100% !important;
        animation: skeleton-shimmer-anim 1.4s ease-in-out infinite !important;
    }

    .skeleton-col-header.skeleton-shimmer-box {
        background: linear-gradient(
            90deg,
            #e6f7f7 0%,
            #d1f0f2 35%,
            #f0fbfb 50%,
            #d1f0f2 65%,
            #e6f7f7 100%
        ) !important;
        background-size: 200% 100% !important;
        animation: skeleton-shimmer-anim 1.4s ease-in-out infinite !important;
    }

    /* ========================================================= */
    /* MODAL & PANEL SKELETONS, SPINNERS Y OVERLAYS DE CARGA     */
    /* ========================================================= */
    .modal-skeleton-card {
        background: #ffffff !important;
        border: 1.5px solid #e2e8f0 !important;
        border-radius: 12px !important;
        padding: 12px 14px !important;
        margin: 10px 0 !important;
        box-shadow: 0 1px 4px rgba(0, 0, 0, 0.03) !important;
        display: flex !important;
        flex-direction: column !important;
        gap: 8px !important;
    }

    .modal-skeleton-line {
        border-radius: 6px !important;
    }

    .modal-skeleton-header {
        height: 20px !important;
        width: 45% !important;
    }

    .modal-skeleton-input {
        height: 38px !important;
        width: 100% !important;
        border-radius: 8px !important;
    }

    .modal-skeleton-caption {
        height: 14px !important;
        width: 65% !important;
    }

    .modal-loading-overlay {
        position: relative !important;
        background: linear-gradient(135deg, #f0fbfb 0%, #ffffff 100%) !important;
        border: 1.5px solid #0f9a9b !important;
        border-radius: 14px !important;
        padding: 24px 20px !important;
        text-align: center !important;
        margin: 14px 0 !important;
        box-shadow: 0 4px 14px rgba(15, 154, 155, 0.1) !important;
        animation: fadeInOverlay 0.25s ease-out !important;
    }

    @keyframes fadeInOverlay {
        from { opacity: 0; transform: translateY(4px); }
        to { opacity: 1; transform: translateY(0); }
    }

    .modal-spinner {
        display: inline-block !important;
        width: 36px !important;
        height: 36px !important;
        border: 3.5px solid #d1f0f2 !important;
        border-top-color: #0f9a9b !important;
        border-radius: 50% !important;
        animation: modalSpinAnim 0.75s linear infinite !important;
        margin-bottom: 12px !important;
    }

    @keyframes modalSpinAnim {
        from { transform: rotate(0deg); }
        to { transform: rotate(360deg); }
    }

    .modal-loading-title {
        color: #0f4c4c !important;
        font-family: 'Outfit', sans-serif !important;
        font-size: 1.05rem !important;
        font-weight: 700 !important;
        margin-bottom: 6px !important;
    }

    .modal-loading-subtitle {
        color: #5a7184 !important;
        font-size: 0.85rem !important;
        font-weight: 500 !important;
        margin-bottom: 14px !important;
    }

    .modal-loading-progress-bar {
        height: 5px !important;
        width: 100% !important;
        border-radius: 3px !important;
        overflow: hidden !important;
    }

    /* Intercambio / Swap Preview Card */
    .swap-summary-card {
        background: linear-gradient(135deg, #f8fafc 0%, #f0fbfb 100%) !important;
        border: 1.5px solid #0f9a9b !important;
        border-radius: 12px !important;
        padding: 12px 14px !important;
        margin: 12px 0 !important;
        display: flex !important;
        flex-direction: column !important;
        gap: 8px !important;
        box-shadow: 0 2px 6px rgba(15, 154, 155, 0.06) !important;
    }

    .swap-row {
        display: flex !important;
        align-items: flex-start !important;
        gap: 10px !important;
        width: 100% !important;
    }

    .swap-row-icon {
        width: 28px !important;
        height: 28px !important;
        min-width: 28px !important;
        border-radius: 8px !important;
        background: #e6f7f6 !important;
        border: 1px solid rgba(15, 154, 155, 0.18) !important;
        color: #0f9a9b !important;
        display: inline-flex !important;
        align-items: center !important;
        justify-content: center !important;
        margin-top: 2px !important;
    }

    .swap-row-icon.counterpart {
        background: #f0f9ff !important;
        border-color: rgba(2, 132, 199, 0.18) !important;
        color: #0284c7 !important;
    }

    .swap-row-content {
        flex: 1 !important;
        display: flex !important;
        flex-direction: column !important;
        gap: 2px !important;
        min-width: 0 !important;
    }

    .swap-node-role {
        font-size: 0.72rem !important;
        font-weight: 700 !important;
        text-transform: uppercase !important;
        letter-spacing: 0.5px !important;
        color: #0f9a9b !important;
    }

    .swap-node-role.counterpart {
        color: #0284c7 !important;
    }

    .swap-node-name {
        font-family: 'Outfit', sans-serif !important;
        font-size: 0.98rem !important;
        font-weight: 800 !important;
        color: #17243D !important;
        word-break: break-word !important;
        line-height: 1.3 !important;
    }

    .swap-node-date {
        font-size: 0.82rem !important;
        font-weight: 600 !important;
        color: #475569 !important;
        margin-top: 2px !important;
        display: inline-flex !important;
        align-items: center !important;
        gap: 5px !important;
    }

    .swap-node-date svg {
        color: #64748b !important;
    }

    .swap-node-date strong {
        color: #0f4c4c !important;
    }

    .swap-divider {
        display: flex !important;
        align-items: center !important;
        gap: 10px !important;
        margin: 2px 0 !important;
    }

    .swap-divider-line {
        flex: 1 !important;
        height: 1px !important;
        background: #cbd5e1 !important;
    }

    .swap-divider-badge {
        display: inline-flex !important;
        align-items: center !important;
        justify-content: center !important;
        width: 26px !important;
        height: 26px !important;
        border-radius: 50% !important;
        background: #0f9a9b !important;
        color: #ffffff !important;
        box-shadow: 0 1px 3px rgba(15, 154, 155, 0.18) !important;
    }

    /* Botón con spinner integrado durante procesamiento */
    .btn-processing-spinner {
        display: inline-flex !important;
        align-items: center !important;
        justify-content: center !important;
        gap: 8px !important;
    }

    .btn-processing-spinner::before {
        content: "" !important;
        width: 16px !important;
        height: 16px !important;
        border: 2px solid rgba(255, 255, 255, 0.4) !important;
        border-top-color: #ffffff !important;
        border-radius: 50% !important;
        animation: modalSpinAnim 0.65s linear infinite !important;
        display: inline-block !important;
    }

    /* Entrada GPU amigable y orgánica para modales, backdrop y popovers */
    @keyframes dialogBackdropEnter {
        from {
            opacity: 0;
        }
        to {
            opacity: 1;
        }
    }

    @keyframes dialogEnterSmooth {
        from {
            opacity: 0;
            transform: scale(0.96) translateY(8px);
        }
        to {
            opacity: 1;
            transform: scale(1) translateY(0);
        }
    }

    @keyframes popoverContentEnter {
        from {
            opacity: 0;
            transform: translateY(-4px) scale(0.98);
        }
        to {
            opacity: 1;
            transform: translateY(0) scale(1);
        }
    }

    @keyframes dialogFadeReduced {
        from { opacity: 0; }
        to { opacity: 1; }
    }

    div[data-testid="stModalBackdrop"],
    div[data-baseweb="modal-backdrop"] {
        animation: dialogBackdropEnter 240ms cubic-bezier(0.23, 1, 0.32, 1) both !important;
    }

    div[data-baseweb="modal"] div[role="dialog"],
    div[data-testid="stDialog"] {
        transform-origin: center center !important;
        animation: dialogEnterSmooth 260ms cubic-bezier(0.23, 1, 0.32, 1) both !important;
        will-change: transform, opacity;
    }

    /* Bloquear cualquier animación en stPopoverBody para no pisar el translate() de FloatingUI */
    div[data-testid="stPopoverBody"] {
        animation: none !important;
    }

    div[data-testid="stPopoverBody"] > div {
        transform-origin: top right !important;
        animation: popoverContentEnter 170ms cubic-bezier(0.23, 1, 0.32, 1) both !important;
    }

    div[data-testid="stDialog"] div[data-testid="stButton"] button,
    div[data-baseweb="modal"] div[role="dialog"] div[data-testid="stButton"] button,
    div[data-testid="stPopoverBody"] div[data-testid="stButton"] button {
        transition: background-color 0.15s ease, border-color 0.15s ease, color 0.15s ease, box-shadow 0.15s ease, transform 0.12s cubic-bezier(0.23, 1, 0.32, 1) !important;
    }

    div[data-testid="stDialog"] div[data-testid="stButton"] button:active:not(:disabled),
    div[data-baseweb="modal"] div[role="dialog"] div[data-testid="stButton"] button:active:not(:disabled),
    div[data-testid="stPopoverBody"] div[data-testid="stButton"] button:active:not(:disabled) {
        transform: scale(0.97) !important;
    }

    @media (prefers-reduced-motion: reduce) {
        div[data-baseweb="modal"] div[role="dialog"],
        div[data-testid="stDialog"],
        div[data-testid="stPopoverBody"] > div {
            animation: dialogFadeReduced 160ms ease-out both !important;
        }
        div[data-testid="stModalBackdrop"],
        div[data-baseweb="modal-backdrop"],
        .modal-loading-overlay,
        .skeleton-shimmer-box,
        .drag-drop-loading-pill {
            animation: none !important;
        }
    }

    /* Evitar que un popover abierto se interponga sobre un diálogo modal */
    :root:has([data-testid="stDialog"]) div[data-testid="stPopoverBody"],
    body:has([data-testid="stDialog"]) div[data-testid="stPopoverBody"],
    body:has(div[data-baseweb="modal"]) div[data-testid="stPopoverBody"] {
        display: none !important;
        visibility: hidden !important;
        pointer-events: none !important;
    }
    [data-testid="stDialog"],
    div[data-baseweb="modal"] {
        z-index: 999999 !important;
    }

    /* Skeleton grid para carga inicial y entrada a modo administrador (mismo tamaño que las columnas reales) */
    .skeleton-grid-container {
        display: grid;
        grid-template-columns: repeat(4, minmax(0, 1fr));
        gap: 1.25rem;
        padding: 0;
        width: 100%;
    }
    .skeleton-col-card {
        background: #f8fafc;
        border: 1px solid #e2e8f0;
        border-radius: 12px;
        padding: 0.8rem;
        display: flex;
        flex-direction: column;
        gap: 0.35rem;
        box-sizing: border-box;
    }
    .skeleton-shimmer-header {
        height: 44px;
        border-radius: 8px;
        margin-bottom: 0.4rem;
        background: linear-gradient(90deg, #e2f4f4 25%, #ccebee 50%, #e2f4f4 75%);
        background-size: 200% 100%;
        animation: skeletonShimmer 1.3s ease-in-out infinite;
    }
    .skeleton-shimmer-line {
        height: 34px;
        border-radius: 8px;
        background: linear-gradient(90deg, #F0FBFB 25%, #ccebee 50%, #F0FBFB 75%);
        background-size: 200% 100%;
        animation: skeletonShimmer 1.3s ease-in-out infinite;
    }
    .skeleton-shimmer-btn {
        height: 38px;
        border-radius: 8px;
        margin-top: 0.45rem;
        background: linear-gradient(90deg, #e2f4f4 25%, #ccebee 50%, #e2f4f4 75%);
        background-size: 200% 100%;
        animation: skeletonShimmer 1.3s ease-in-out infinite;
    }
    @keyframes skeletonShimmer {
        0% { background-position: 200% 0; }
        100% { background-position: -200% 0; }
    }

    </style>
    """)
    _CSS_BUILT = " ".join([line.strip() for line in css_content.split("\n") if line.strip()])
    st.markdown(_CSS_BUILT, unsafe_allow_html=True)
