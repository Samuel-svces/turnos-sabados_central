"""
buscador.py
-----------
Componente de búsqueda reactiva en vivo y filtros de clasificación de turnos.
Centra el input de búsqueda en pantalla, elimina los botones manuales y aplica
un subrayado y resaltado dinámico en tiempo real letra por letra sin requerir Enter.
"""

import streamlit as st
import datetime
import pandas as pd
from modulos import procesador_datos as dp


def _undo_remove_items_df(df: pd.DataFrame, items: list) -> pd.DataFrame:
    if not isinstance(df, pd.DataFrame) or df.empty or not items:
        return df
    targets = {
        (dp._normalize_to_date(it.get('date')), dp.normalize_name_no_accents(it.get('doc', '')))
        for it in items
        if isinstance(it, dict) and dp._normalize_to_date(it.get('date')) and it.get('doc')
    }
    if not targets:
        return df
    dates_l = [dp._normalize_to_date(d) for d in df['Date'].tolist()]
    docs_l = [dp.normalize_name_no_accents(s) for s in df['Supernumerary'].tolist()]
    keep_mask = [(d_v, s_v) not in targets for d_v, s_v in zip(dates_l, docs_l)]
    return df[keep_mask].reset_index(drop=True)


def _undo_add_items_df(df: pd.DataFrame, items: list) -> pd.DataFrame:
    if not items:
        return df
    base_cols = [
        'Sheet', 'Month_Header', 'Date', 'Year', 'Month', 'Supernumerary',
        'Excel_Row', 'Excel_Col', 'Header_Row', 'Observation', 'Classification'
    ]
    df_cur = df.copy() if isinstance(df, pd.DataFrame) and not df.empty else pd.DataFrame(columns=base_cols)
    existing = set()
    if not df_cur.empty:
        existing = {
            (dp._normalize_to_date(d), dp.normalize_name_no_accents(s))
            for d, s in zip(df_cur['Date'].tolist(), df_cur['Supernumerary'].tolist())
        }
    rows_add = []
    for it in items:
        if not isinstance(it, dict):
            continue
        d_val = dp._normalize_to_date(it.get('date'))
        doc_val = str(it.get('doc', '')).strip().upper()
        doc_n = dp.normalize_name_no_accents(doc_val)
        if not d_val or not doc_n or (d_val, doc_n) in existing:
            continue
        existing.add((d_val, doc_n))
        rows_add.append({
            'Sheet': it.get('sheet') or f"SABADOS {d_val.year}",
            'Month_Header': dp.MONTH_NAMES_SP.get(d_val.month, 'EXTRA'),
            'Date': d_val,
            'Year': d_val.year,
            'Month': d_val.month,
            'Supernumerary': doc_val,
            'Excel_Row': 0,
            'Excel_Col': 0,
            'Header_Row': 0,
            'Observation': str(it.get('obs', '') or '').strip(),
            'Classification': str(it.get('clasificacion', 'Secuencia Normal') or 'Secuencia Normal').strip(),
        })
    if rows_add:
        return pd.concat([df_cur, pd.DataFrame(rows_add)], ignore_index=True)
    return df_cur


def _ejecutar_deshacer(cargar_datos_fn=None):
    """Revierte la última acción de forma optimista en memoria y sincroniza en segundo plano."""
    la = st.session_state.get('last_action')
    if not (isinstance(la, dict) and bool(la)):
        return
    try:
        accion = str(la.get('action', ''))
        excel_p = str(la.get('excel_path', ''))
        hoja = str(la.get('sheet', ''))
        fecha = la.get('date')
        medico = str(la.get('doc', ''))
        obs = str(la.get('obs', ''))
        clasif = str(la.get('clasificacion', 'Secuencia Normal'))

        df_cur = st.session_state.get('shifts_df')
        has_live_df = isinstance(df_cur, pd.DataFrame)
        df_upd = df_cur.copy() if has_live_df else None
        msg_ok = "Acción revertida."

        if accion in ['ELIMINAR', 'ELIMINAR_SIMPLE']:
            del_items = la.get('deleted_items') or [{'sheet': hoja, 'date': fecha, 'doc': medico, 'obs': obs, 'clasificacion': clasif}]
            mods_undo = [{
                'sheet': it.get('sheet', hoja),
                'date': it.get('date', fecha),
                'original_name': '',
                'new_name': dp.normalize_name_no_accents(it.get('doc', medico)),
                'row': 0,
                'col': 0,
                'type': 'AGREGAR',
                'observaciones': str(it.get('obs', '') or ''),
                'clasificacion': str(it.get('clasificacion', clasif) or 'Secuencia Normal'),
            } for it in del_items if isinstance(it, dict)]
            dp.enqueue_modifications_async(excel_p, mods_undo)
            if has_live_df:
                df_upd = _undo_add_items_df(df_upd, del_items)
            msg_ok = "Acción revertida: Médico re-agregado."

        elif accion == 'ELIMINAR_LOTE':
            del_items = [it for it in la.get('deleted_items', []) if isinstance(it, dict)]
            mods_undo = [{
                'sheet': it.get('sheet', hoja),
                'date': it.get('date'),
                'original_name': '',
                'new_name': dp.normalize_name_no_accents(it.get('doc', '')),
                'row': 0,
                'col': 0,
                'type': 'AGREGAR',
                'observaciones': str(it.get('obs', '') or ''),
                'clasificacion': str(it.get('clasificacion', 'Secuencia Normal') or 'Secuencia Normal'),
            } for it in del_items]
            dp.enqueue_modifications_async(excel_p, mods_undo)
            if has_live_df:
                df_upd = _undo_add_items_df(df_upd, del_items)
            msg_ok = f"Acción revertida: {len(del_items)} asignaciones de turnos restauradas."

        elif accion in ['AGREGAR', 'CAMBIO_SECUENCIA']:
            added_items = la.get('added_items', [])
            deleted_items = la.get('deleted_items', [])
            mods_undo = []
            if added_items or deleted_items:
                for item in added_items:
                    if isinstance(item, dict):
                        mods_undo.append({
                            'sheet': item.get('sheet', hoja),
                            'date': item.get('date'),
                            'original_name': item.get('doc', medico),
                            'new_name': '',
                            'row': 0,
                            'col': 0,
                            'type': 'ELIMINAR',
                            'observaciones': '',
                            'clasificacion': item.get('clasificacion', clasif),
                        })
                for item in deleted_items:
                    if isinstance(item, dict):
                        mods_undo.append({
                            'sheet': item.get('sheet', hoja),
                            'date': item.get('date'),
                            'original_name': '',
                            'new_name': dp.normalize_name_no_accents(item.get('doc', medico)),
                            'row': 0,
                            'col': 0,
                            'type': 'AGREGAR',
                            'observaciones': str(item.get('obs', '') or ''),
                            'clasificacion': str(item.get('clasificacion', 'Secuencia Normal') or 'Secuencia Normal'),
                        })
                if has_live_df:
                    df_upd = _undo_remove_items_df(df_upd, added_items)
                    df_upd = _undo_add_items_df(df_upd, deleted_items)
                msg_ok = (
                    "Acción revertida: Cambio de secuencia deshecho."
                    if accion == 'CAMBIO_SECUENCIA'
                    else f"Acción revertida: {len(added_items)} asignación(es) eliminada(s)."
                )
            else:
                mods_undo.append({
                    'sheet': hoja,
                    'date': fecha,
                    'original_name': dp.normalize_name_no_accents(medico),
                    'new_name': '',
                    'row': 0,
                    'col': 0,
                    'type': 'ELIMINAR',
                    'observaciones': '',
                    'clasificacion': clasif,
                })
                if has_live_df:
                    df_upd = _undo_remove_items_df(df_upd, [{'date': fecha, 'doc': medico}])
                msg_ok = "Acción revertida: Médico eliminado del día."
            dp.enqueue_modifications_async(excel_p, mods_undo)

        elif accion == 'MOVE':
            nueva_fecha = la.get('new_date')
            fecha_anterior = la.get('old_date')
            mods_undo = [
                {
                    'sheet': hoja,
                    'date': nueva_fecha,
                    'original_name': dp.normalize_name_no_accents(medico),
                    'new_name': '',
                    'row': 0,
                    'col': 0,
                    'type': 'ELIMINAR',
                    'observaciones': '',
                    'clasificacion': clasif,
                },
                {
                    'sheet': hoja,
                    'date': fecha_anterior,
                    'original_name': '',
                    'new_name': dp.normalize_name_no_accents(medico),
                    'row': 0,
                    'col': 0,
                    'type': 'AGREGAR',
                    'observaciones': obs,
                    'clasificacion': clasif,
                }
            ]
            dp.enqueue_modifications_async(excel_p, mods_undo)
            if has_live_df:
                df_upd = _undo_remove_items_df(df_upd, [{'date': nueva_fecha, 'doc': medico}])
                df_upd = _undo_add_items_df(df_upd, [{'sheet': hoja, 'date': fecha_anterior, 'doc': medico, 'obs': obs, 'clasificacion': clasif}])
            msg_ok = "Acción revertida: Movimiento cancelado."

        elif accion == 'REPLACE':
            row_r = int(la.get('row', 0) or 0)
            col_r = int(la.get('col', 0) or 0)
            old_doc = str(la.get('old_doc', ''))
            new_doc = str(la.get('new_doc', ''))
            old_obs = str(la.get('old_obs', ''))
            old_clasif = str(la.get('old_clasif', 'Secuencia Normal'))
            mods_undo_seq = [{
                'sheet': hoja,
                'date': fecha,
                'original_name': dp.normalize_name_no_accents(new_doc),
                'new_name': dp.normalize_name_no_accents(old_doc),
                'row': row_r,
                'col': col_r,
                'type': 'REEMPLAZAR',
                'observaciones': old_obs,
                'clasificacion': old_clasif,
            }]
            added_seq = la.get('added_items', [])
            deleted_seq = la.get('deleted_items', [])
            for item in added_seq:
                if isinstance(item, dict):
                    mods_undo_seq.append({
                        'sheet': item.get('sheet', hoja),
                        'date': item.get('date'),
                        'original_name': item.get('doc', medico),
                        'new_name': '',
                        'row': 0,
                        'col': 0,
                        'type': 'ELIMINAR',
                        'observaciones': '',
                        'clasificacion': item.get('clasificacion', 'Secuencia Normal'),
                    })
            for item in deleted_seq:
                if isinstance(item, dict):
                    mods_undo_seq.append({
                        'sheet': item.get('sheet', hoja),
                        'date': item.get('date'),
                        'original_name': '',
                        'new_name': dp.normalize_name_no_accents(item.get('doc', medico)),
                        'row': 0,
                        'col': 0,
                        'type': 'AGREGAR',
                        'observaciones': str(item.get('obs', '') or ''),
                        'clasificacion': str(item.get('clasificacion', 'Secuencia Normal') or 'Secuencia Normal'),
                    })
            dp.enqueue_modifications_async(excel_p, mods_undo_seq)
            if has_live_df:
                f_norm = dp._normalize_to_date(fecha)
                new_doc_n = dp.normalize_name_no_accents(new_doc)
                old_doc_u = old_doc.strip().upper()
                for idx_u in df_upd.index:
                    d_u = dp._normalize_to_date(df_upd.at[idx_u, 'Date'])
                    s_u = dp.normalize_name_no_accents(df_upd.at[idx_u, 'Supernumerary'])
                    match_cell = row_r > 0 and col_r > 0 and str(df_upd.at[idx_u, 'Sheet']) == hoja and int(df_upd.at[idx_u, 'Excel_Row'] or 0) == row_r and int(df_upd.at[idx_u, 'Excel_Col'] or 0) == col_r and d_u == f_norm
                    if match_cell or (d_u == f_norm and s_u == new_doc_n):
                        df_upd.at[idx_u, 'Supernumerary'] = old_doc_u
                        df_upd.at[idx_u, 'Observation'] = old_obs
                        df_upd.at[idx_u, 'Classification'] = old_clasif
                        break
                df_upd = _undo_remove_items_df(df_upd, added_seq)
                df_upd = _undo_add_items_df(df_upd, deleted_seq)
            msg_ok = "Acción revertida: Reemplazo / edición cancelado."

        if has_live_df and df_upd is not None:
            st.session_state.shifts_df = df_upd
        elif callable(cargar_datos_fn):
            cargar_datos_fn()

        st.session_state.last_action = None
        st.session_state["_pending_toast_msg"] = msg_ok
        st.rerun(scope="fragment")
    except Exception as e:
        st.error(f"No se pudo deshacer: {e}")


def renderizar_buscador(cargar_datos_fn=None):
    """
    Renderiza el buscador reactivo centrado y los filtros dinámicos por clasificación.
    En modo administrador con última acción, ubica el botón estético de deshacer al lado de la barra de búsqueda.
    Retorna:
        search_query (str): Término de búsqueda en mayúsculas (si se completó con Enter o estado previo).
        filtro_clasificacion (str): Filtro activo ('Todos', 'Secuencia Normal', 'Compensación').
    """
    if "input_busqueda_medico" not in st.session_state:
        st.session_state["input_busqueda_medico"] = ""

    if st.session_state.get("clear_search_flag", False):
        st.session_state["input_busqueda_medico"] = ""
        st.session_state["clear_search_flag"] = False

    la = st.session_state.get('last_action')
    tiene_deshacer = bool(st.session_state.get('is_admin') and isinstance(la, dict) and bool(la))

    # Fila de Buscador Centrado en Pantalla con botón Deshacer al lado si aplica
    col_spacer_l, col_search_center, col_spacer_r = st.columns([1.5, 3.0, 1.5])
    with col_search_center:
        st.markdown("<div class='custom-search-marker'></div>", unsafe_allow_html=True)
        if tiene_deshacer:
            col_search_input, col_undo_btn = st.columns([0.87, 0.13], vertical_alignment="center")
            with col_search_input:
                search_query = st.text_input(
                    "Buscador", 
                    key="input_busqueda_medico", 
                    placeholder="", 
                    label_visibility="collapsed"
                ).strip().upper()
            with col_undo_btn:
                if st.button(" ", key="btn_deshacer_ultimo_cambio", help="Deshacer último movimiento"):
                    _ejecutar_deshacer(cargar_datos_fn)
        else:
            search_query = st.text_input(
                "Buscador", 
                key="input_busqueda_medico", 
                placeholder="", 
                label_visibility="collapsed"
            ).strip().upper()

    # Estado para el filtro de clasificación (por defecto Todos)
    st.session_state["filter_class"] = "Todos"

    # Notificación nativa si no se encontró el nombre tras Enter
    if st.session_state.get("show_error_alert", False):
        st.toast("El nombre no existe, ingrese un nuevo nombre.", icon=":material/error:")
        st.session_state["show_error_alert"] = False

    return search_query, st.session_state["filter_class"]


def inyectar_scripts_globales():
    """
    Inyecta una única vez (fuera de @st.fragment) los listeners globales de búsqueda reactiva,
    Drag & Drop, filtros Excel y skeletons sin re-emitir JS pesado en cada rerun de fragmento.
    """
    st.components.v1.html(r"""
    <script>
    const parentDoc = (window.parent && window.parent.document) ? window.parent.document : document;

    function normalizarTexto(txt) {
        return (txt || "")
            .normalize("NFD")
            .replace(/[\u0300-\u036f]/g, "")
            .trim()
            .toUpperCase();
    }

    // Controles del filtro/orden por columna: no se ocultan ni se estilizan como médicos
    function esControlFiltro(el) {
        if (!el || !el.closest) return false;
        if (el.closest('[class*="st-key-popover_filtro"]')) return true;
        if (el.closest('[data-testid="stPopoverBody"]')) return true;
        if (el.closest('[data-testid="stVerticalBlockBorderWrapper"]')) return true;
        if (el.closest('.excel-menu-btn') || el.closest('.excel-apply-btn')) return true;
        const txt = (el.innerText || el.textContent || "").trim();
        return txt === "Filtrar" || txt === "Todos" || txt === "Ninguno" || txt === "Limpiar filtro" || txt === "Aplicar" || txt.startsWith("Ordenar") || txt.startsWith("Borrar filtro");
    }

    function resolverBotonesTarjetasAdmin(col) {
        const wraps = col.querySelectorAll('.doc-admin-card-wrap');
        const pairs = [];
        const wrapByKey = {};
        let hasKeys = false;
        wraps.forEach(w => {
            const k = w.getAttribute('data-key');
            if (k) {
                wrapByKey[k] = w;
                hasKeys = true;
            }
        });
        if (hasKeys) {
            const btnContainers = col.querySelectorAll('div[class*="st-key-pop_turno_"]');
            btnContainers.forEach(cont => {
                const match = (cont.className || '').match(/st-key-(pop_turno_[^\s]+)/);
                if (!match) return;
                const wrap = wrapByKey[match[1]];
                const btn = cont.querySelector('button');
                if (wrap && btn) {
                    pairs.push({ wrap, container: cont, btn, key: match[1] });
                }
            });
            if (pairs.length > 0) return pairs;
        }
        // Respaldo si las tarjetas fueron emitidas una a una junto al botón
        wraps.forEach(wrap => {
            const container = wrap.closest('div[data-testid="stElementContainer"]');
            if (!container) return;
            let nextContainer = container.nextElementSibling;
            if (nextContainer && !nextContainer.querySelector('button') && !nextContainer.querySelector('.doc-admin-card-wrap') && nextContainer.nextElementSibling) {
                nextContainer = nextContainer.nextElementSibling;
            }
            const btn = nextContainer ? nextContainer.querySelector('button') : null;
            if (btn) {
                pairs.push({ wrap, container: nextContainer, btn, key: wrap.getAttribute('data-key') || '' });
            }
        });
        return pairs;
    }

    function aplicarResaltadoEnVivo(termino) {
        const parentDoc = window.parent.document;
        const cleanTerm = normalizarTexto(termino);
        
        // Columnas de sábados resueltas por marcador sin :has() global
        const colMarkers = parentDoc.querySelectorAll('.saturday-col-marker');
        const cols = [];
        colMarkers.forEach(m => {
            const c = m.closest('div[data-testid="stColumn"], div[data-testid="column"]');
            if (c && !cols.includes(c)) cols.push(c);
        });

        cols.forEach(col => {
            // MODO ADMINISTRADOR: Filtrado de tarjetas de turno emparejadas por clave única
            const pairs = resolverBotonesTarjetasAdmin(col);
            pairs.forEach(({ wrap, container: cardContainer, btn }) => {
                const docName = normalizarTexto(wrap.getAttribute('data-doc') || '');

                if (!cleanTerm) {
                    cardContainer.classList.remove('search-card-hidden');
                    cardContainer.style.removeProperty('display');
                    btn.classList.remove('search-highlight-active', 'search-dimmed');
                    return;
                }

                if (docName.includes(cleanTerm)) {
                    cardContainer.classList.remove('search-card-hidden');
                    cardContainer.style.removeProperty('display');
                    btn.classList.remove('search-dimmed');
                    btn.classList.add('search-highlight-active');
                } else {
                    cardContainer.classList.add('search-card-hidden');
                    cardContainer.style.setProperty('display', 'none', 'important');
                    btn.classList.remove('search-highlight-active');
                    btn.classList.add('search-dimmed');
                }
            });

            // Ocultar botones de acción en búsqueda activa
            const actionBtns = col.querySelectorAll('button[data-testid*="btn_agregar_medico"], button[data-testid*="btn_duplicar"]');
            actionBtns.forEach(abtn => {
                const acont = abtn.closest('div[data-testid="stElementContainer"]') || abtn.parentElement;
                if (acont) {
                    if (cleanTerm) {
                        acont.style.setProperty('display', 'none', 'important');
                    } else {
                        acont.style.removeProperty('display');
                    }
                }
            });

            // MODO PÚBLICO: Badges (.doc-btn-wrap)
            const docWraps = col.querySelectorAll('.doc-btn-wrap');
            docWraps.forEach(wrap => {
                const docText = normalizarTexto(wrap.getAttribute('data-doc') || wrap.textContent || '');
                const cont = wrap.closest('div[data-testid="stElementContainer"]') || wrap;
                const badge = wrap.querySelector('.doc-name-badge') || wrap;

                if (!cleanTerm) {
                    if (cont) {
                        cont.classList.remove('search-card-hidden');
                        cont.style.removeProperty('display');
                    }
                    badge.classList.remove('search-highlight-active', 'search-dimmed');
                    return;
                }

                if (docText.includes(cleanTerm)) {
                    if (cont) {
                        cont.classList.remove('search-card-hidden');
                        cont.style.removeProperty('display');
                    }
                    badge.classList.remove('search-dimmed');
                    badge.classList.add('search-highlight-active');
                } else {
                    if (cont) {
                        cont.classList.add('search-card-hidden');
                        cont.style.setProperty('display', 'none', 'important');
                    }
                    badge.classList.remove('search-highlight-active');
                    badge.classList.add('search-dimmed');
                }
            });
        });
    }

    const aplicarBusquedaEnVivo = aplicarResaltadoEnVivo;

    let searchDebounceTimer = null;
    let rafSearchId = null;
    let lastSyncedVal = null;
    let isSyncingSearch = false;

    function sincronizarBusquedaConStreamlit(val) {
        if (isSyncingSearch) return;
        const parentDoc = window.parent.document;
        const clean = (val || "").trim();
        if (clean === lastSyncedVal) return;
        lastSyncedVal = clean;

        let inputEl = parentDoc.querySelector('input[aria-label="Buscador"], div[data-testid="stTextInput"] input');
        if (!inputEl) return;

        isSyncingSearch = true;
        try {
            // Sincronizar el valor hacia el componente React de Streamlit
            const nativeSetter = Object.getOwnPropertyDescriptor(window.HTMLInputElement.prototype, "value").set;
            nativeSetter.call(inputEl, clean);
            inputEl.dispatchEvent(new Event('change', { bubbles: true }));
            inputEl.dispatchEvent(new KeyboardEvent('keydown', {
                bubbles: true,
                cancelable: true,
                key: 'Enter',
                code: 'Enter',
                keyCode: 13,
                which: 13
            }));
        } catch (e) {
            console.error("Error al sincronizar buscador:", e);
        } finally {
            setTimeout(() => { isSyncingSearch = false; }, 300);
        }
    }

    function vincularBuscadorReactivo() {
        const parentDoc = window.parent.document;
        const marker = parentDoc.querySelector('.custom-search-marker');
        let inputBuscador = null;
        if (marker) {
            const col = marker.closest('[data-testid="stColumn"], [data-testid="column"], .stColumn');
            if (col) {
                inputBuscador = col.querySelector('input');
            }
        }
        if (!inputBuscador) {
            inputBuscador = parentDoc.querySelector('input[aria-label="Buscador"], div[data-testid="stTextInput"] input');
        }
        if (!inputBuscador) return false;

        inputBuscador.placeholder = "";
        inputBuscador.setAttribute("placeholder", "");
        inputBuscador.setAttribute("autocomplete", "off");
        inputBuscador.setAttribute("autocorrect", "off");
        inputBuscador.setAttribute("autocapitalize", "off");
        inputBuscador.setAttribute("spellcheck", "false");
        inputBuscador.setAttribute("name", "filtro_vivo_medicos");

        const containerInput = inputBuscador.closest('div[data-testid="stTextInput"]');
        if (containerInput) {
            const tooltips = containerInput.querySelectorAll('[data-testid="stTextInputInstructions"], [data-testid="InputInstructions"], .stTextInputInstructions');
            tooltips.forEach(t => t.style.setProperty('display', 'none', 'important'));
        }

        if (!inputBuscador.dataset.liveSearchBound) {
            inputBuscador.dataset.liveSearchBound = "true";
            
            // 1. Filtrado instantáneo a 60fps con requestAnimationFrame (0ms de retraso al teclear)
            inputBuscador.addEventListener('input', (e) => {
                if (isSyncingSearch) return;
                const val = e.target.value;
                if (rafSearchId) cancelAnimationFrame(rafSearchId);
                rafSearchId = requestAnimationFrame(() => {
                    aplicarBusquedaEnVivo(val);
                });

                // 2. Sincronización con el servidor Streamlit solo tras pausa prolongada (1200ms)
                // para que NUNCA interrumpa ni bloquee mientras el usuario está escribiendo
                if (searchDebounceTimer) clearTimeout(searchDebounceTimer);
                const debounceMs = val.length === 0 ? 300 : 1200;
                searchDebounceTimer = setTimeout(() => {
                    sincronizarBusquedaConStreamlit(val);
                }, debounceMs);
            });

            inputBuscador.addEventListener('focus', () => {
                if (inputBuscador.value) aplicarBusquedaEnVivo(inputBuscador.value);
            });

            inputBuscador.addEventListener('paste', () => {
                setTimeout(() => {
                    aplicarBusquedaEnVivo(inputBuscador.value);
                    sincronizarBusquedaConStreamlit(inputBuscador.value);
                }, 20);
            });

            inputBuscador.addEventListener('keydown', (e) => {
                if (e.key === "Enter") {
                    if (searchDebounceTimer) clearTimeout(searchDebounceTimer);
                    sincronizarBusquedaConStreamlit(e.target.value);
                } else if (e.key === "Escape") {
                    inputBuscador.value = "";
                    aplicarBusquedaEnVivo("");
                    if (searchDebounceTimer) clearTimeout(searchDebounceTimer);
                    sincronizarBusquedaConStreamlit("");
                }
            });
        }

        if (inputBuscador.value) {
            aplicarBusquedaEnVivo(inputBuscador.value);
        }
        return true;
    }

    function sonMismaSecuencia(fechaStr1, fechaStr2) {
        if (!fechaStr1 || !fechaStr2) return false;
        try {
            const d1 = new Date(fechaStr1 + 'T00:00:00');
            const d2 = new Date(fechaStr2 + 'T00:00:00');
            const diffTime = Math.abs(d2.getTime() - d1.getTime());
            const diffDays = Math.round(diffTime / (1000 * 60 * 60 * 24));
            return (diffDays % 14) === 0;
        } catch (e) {
            return false;
        }
    }

    function mostrarIndicadorCargaPanel(mensaje) {
        const parentDoc = window.parent.document;
        const texto = mensaje || "Abriendo panel de traslado...";
        let pill = parentDoc.querySelector('.drag-drop-loading-pill');
        if (!pill) {
            pill = parentDoc.createElement('div');
            pill.className = 'drag-drop-loading-pill';
            pill.innerHTML = `
                <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="#0f9a9b" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round" style="animation: spinPill 0.8s linear infinite;">
                    <circle cx="12" cy="12" r="10" stroke-opacity="0.25"></circle>
                    <path d="M12 2a10 10 0 0 1 10 10"></path>
                </svg>
                <span class="pill-msg-text"></span>
            `;
            parentDoc.body.appendChild(pill);
        }
        const spanTxt = pill.querySelector('.pill-msg-text');
        if (spanTxt) spanTxt.textContent = texto;
        setTimeout(() => {
            if (pill && pill.parentNode) pill.parentNode.removeChild(pill);
        }, 3500);
    }

    function vincularFiltrosExcel() {
        const parentDoc = window.parent.document;
        const popovers = parentDoc.querySelectorAll('[data-testid="stPopoverBody"]');
        if (!popovers || popovers.length === 0) return;

        popovers.forEach(popover => {
            const applyWrapper = popover.querySelector('.excel-apply-btn, div[class*="st-key-btn_aplicar"]');
            const searchInput = popover.querySelector('input[placeholder="Buscar..."]');
            if (!applyWrapper && !searchInput) return;

            const applyBtn = popover.querySelector('.excel-apply-btn button, div[class*="st-key-btn_aplicar"] button, button[data-testid="stBaseButton-primary"]');

            // 1. Función para refrescar si el botón 'Aplicar' debe estar habilitado o deshabilitado
            function refrescarEstadoAplicar() {
                const applyBtn = popover.querySelector('.excel-apply-btn button, div[class*="st-key-btn_aplicar"] button, button[data-testid="stBaseButton-primary"]');
                if (!applyBtn) return;
                const doctorCheckboxes = popover.querySelectorAll('[data-testid="stCheckbox"]');
                let countChecked = 0;
                doctorCheckboxes.forEach((chk, idx) => {
                    if (idx === 0 || chk.textContent.includes("Seleccionar")) return;
                    const cont = chk.closest('div[data-testid="stElementContainer"]') || chk;
                    if (cont.style.display === 'none') return; // Solo contar los visibles que coinciden con la búsqueda
                    const inp = chk.querySelector('input[type="checkbox"]');
                    if (inp && inp.checked) countChecked++;
                });

                if (countChecked === 0) {
                    applyBtn.disabled = true;
                    applyBtn.setAttribute("disabled", "true");
                    applyBtn.classList.add("btn-aplicar-deshabilitado");
                } else {
                    applyBtn.disabled = false;
                    applyBtn.removeAttribute("disabled");
                    applyBtn.classList.remove("btn-aplicar-deshabilitado");
                }
            }

            // 2. Función robusta para cambiar el estado de un checkbox en Streamlit BaseWeb
            function forzarEstadoCheckbox(chkCont, targetChecked) {
                const inp = chkCont.querySelector('input[type="checkbox"]');
                if (!inp) return;
                if (inp.checked === targetChecked) return;

                const label = chkCont.querySelector('label') || chkCont;

                // 1. Simular click directo sobre el elemento label (dispara el SyntheticEvent oficial de BaseWeb / React)
                label.click();

                // 2. Verificación y respaldo a bajo nivel si el click no conmutó el estado
                if (inp.checked !== targetChecked) {
                    try {
                        const ownerWin = inp.ownerDocument.defaultView || window.parent || window;
                        const setter = Object.getOwnPropertyDescriptor(ownerWin.HTMLInputElement.prototype, "checked")?.set;
                        if (setter) setter.call(inp, targetChecked);
                        else inp.checked = targetChecked;
                        if (inp._valueTracker) inp._valueTracker.setValue(!targetChecked);
                        inp.dispatchEvent(new ownerWin.Event('input', { bubbles: true, cancelable: true }));
                        inp.dispatchEvent(new ownerWin.Event('change', { bubbles: true, cancelable: true }));
                    } catch (err) {
                        console.error("Error al forzar checkbox:", err);
                    }
                }

                // 3. Sincronización visual forzada de atributos BaseWeb
                try {
                    inp.setAttribute('aria-checked', targetChecked ? 'true' : 'false');
                    const baseBox = chkCont.querySelector('[data-baseweb="checkbox"]');
                    if (baseBox) {
                        baseBox.setAttribute('aria-checked', targetChecked ? 'true' : 'false');
                    }
                } catch (e) {}
            }

            // 3. Vincular buscador reactivo dentro del popover
            if (searchInput && !searchInput.dataset.excelFilterBound) {
                searchInput.dataset.excelFilterBound = "true";
                searchInput.setAttribute("autocomplete", "off");
                searchInput.setAttribute("autocorrect", "off");
                searchInput.setAttribute("autocapitalize", "off");
                searchInput.setAttribute("spellcheck", "false");

                searchInput.addEventListener('input', (e) => {
                    const query = normalizarTexto(e.target.value);
                    const terms = query ? query.split(/\s+/).filter(Boolean) : [];
                    const chks = popover.querySelectorAll('[data-testid="stCheckbox"]');
                    let visibles = 0;
                    let visibleChecked = 0;

                    isBatchUpdating = true;
                    try {
                        chks.forEach((chk, idx) => {
                            if (idx === 0 || chk.textContent.includes("Seleccionar")) return;
                            const txt = normalizarTexto(chk.textContent);
                            const cont = chk.closest('div[data-testid="stElementContainer"]') || chk;
                            const matches = (terms.length === 0) || terms.every(t => txt.includes(t));

                            if (matches) {
                                cont.style.removeProperty('display');
                                visibles++;
                                const inp = chk.querySelector('input[type="checkbox"]');
                                if (inp && inp.checked) visibleChecked++;
                            } else {
                                cont.style.setProperty('display', 'none', 'important');
                                if (terms.length > 0) {
                                    forzarEstadoCheckbox(chk, false);
                                }
                            }
                        });

                        // Actualizar estado del checkbox principal (Seleccionar todo) según los visibles
                        const firstChk = chks[0];
                        if (firstChk && firstChk.textContent.includes("Seleccionar")) {
                            const firstInp = firstChk.querySelector('input[type="checkbox"]');
                            const allVisChecked = (visibles > 0 && visibleChecked === visibles);
                            if (firstInp && firstInp.checked !== allVisChecked) {
                                forzarEstadoCheckbox(firstChk, allVisChecked);
                            }
                        }
                    } finally {
                        setTimeout(() => { isBatchUpdating = false; }, 60);
                    }

                    let msgEl = popover.querySelector('.excel-no-match-alert');
                    if (terms.length > 0 && visibles === 0) {
                        if (!msgEl) {
                            msgEl = parentDoc.createElement('div');
                            msgEl.className = 'excel-no-match-alert';
                            msgEl.textContent = 'Sin coincidencias.';
                            msgEl.style.cssText = 'color: #64748b; font-size: 0.78rem; padding: 0.35rem 0.2rem; text-align: center; font-style: italic;';
                            const scrollCont = popover.querySelector('[data-testid="stVerticalBlock"]');
                            if (scrollCont) scrollCont.appendChild(msgEl);
                        }
                        msgEl.style.removeProperty('display');
                    } else if (msgEl) {
                        msgEl.style.setProperty('display', 'none', 'important');
                    }

                    // Sincronizar estado del botón aplicar según lo que haya seleccionado
                    refrescarEstadoAplicar();
                });

                searchInput.addEventListener('keydown', (e) => {
                    if (e.key === "Enter") {
                        e.preventDefault();
                        e.stopPropagation();
                        return false;
                    } else if (e.key === "Escape") {
                        searchInput.value = "";
                        searchInput.dispatchEvent(new Event('input', { bubbles: true }));
                    }
                });
            }

            let isBatchUpdating = false;

            // 4. Vincular checkbox (Seleccionar todo) con selección/deselección en cascada y deshabilitación
            const allCheckboxes = popover.querySelectorAll('[data-testid="stCheckbox"]');
            if (allCheckboxes.length > 0) {
                const selectAllCont = allCheckboxes[0];
                if (selectAllCont.textContent.includes("Seleccionar") && !selectAllCont.dataset.excelSelectAllBound) {
                    selectAllCont.dataset.excelSelectAllBound = "true";
                    const chkAllInput = selectAllCont.querySelector('input[type="checkbox"]');

                    const ejecutarAccionSelectAll = (forzadoTarget) => {
                        if (isBatchUpdating) return;
                        isBatchUpdating = true;
                        try {
                            const targetChecked = (typeof forzadoTarget === 'boolean') ? forzadoTarget : (chkAllInput ? chkAllInput.checked : false);
                            const doctorCheckboxes = popover.querySelectorAll('[data-testid="stCheckbox"]');
                            doctorCheckboxes.forEach((chk, idx) => {
                                if (idx === 0 || chk.textContent.includes("Seleccionar")) return;
                                const cont = chk.closest('div[data-testid="stElementContainer"]') || chk;
                                if (cont.style.display !== 'none') {
                                    forzarEstadoCheckbox(chk, targetChecked);
                                }
                            });
                            refrescarEstadoAplicar();
                        } finally {
                            setTimeout(() => { isBatchUpdating = false; }, 80);
                        }
                    };

                    if (chkAllInput) {
                        chkAllInput.addEventListener('change', (e) => {
                            ejecutarAccionSelectAll(e.target.checked);
                        });
                    }
                    selectAllCont.addEventListener('click', () => {
                        setTimeout(() => {
                            if (!isBatchUpdating && chkAllInput) {
                                ejecutarAccionSelectAll(chkAllInput.checked);
                            }
                        }, 15);
                    });
                }
            }

            // 5. Vincular casillas individuales de médicos para refrescar botón y checkbox general
            allCheckboxes.forEach((chk, idx) => {
                if (idx === 0 || chk.textContent.includes("Seleccionar")) return;
                if (chk.dataset.docChkBound) return;
                chk.dataset.docChkBound = "true";

                const docInp = chk.querySelector('input[type="checkbox"]');
                const onDoctorToggle = () => {
                    if (isBatchUpdating) return;
                    setTimeout(() => {
                        if (isBatchUpdating) return;
                        refrescarEstadoAplicar();

                        // Actualizar estado de (Seleccionar todo) según los médicos visibles sin bucle recursivo
                        const firstChk = popover.querySelectorAll('[data-testid="stCheckbox"]')[0];
                        if (firstChk && firstChk.textContent.includes("Seleccionar")) {
                            const firstInp = firstChk.querySelector('input[type="checkbox"]');
                            const docChks = popover.querySelectorAll('[data-testid="stCheckbox"]');
                            let totalVis = 0;
                            let checkedVis = 0;
                            docChks.forEach((dchk, didx) => {
                                if (didx === 0 || dchk.textContent.includes("Seleccionar")) return;
                                const cont = dchk.closest('div[data-testid="stElementContainer"]') || dchk;
                                if (cont.style.display !== 'none') {
                                    totalVis++;
                                    const dinp = dchk.querySelector('input[type="checkbox"]');
                                    if (dinp && dinp.checked) checkedVis++;
                                }
                            });
                            const allChecked = totalVis > 0 && (checkedVis === totalVis);
                            if (firstInp && firstInp.checked !== allChecked) {
                                try {
                                    const ownerWin = firstInp.ownerDocument.defaultView || window.parent || window;
                                    const setter = Object.getOwnPropertyDescriptor(ownerWin.HTMLInputElement.prototype, "checked")?.set;
                                    if (setter) setter.call(firstInp, allChecked);
                                    else firstInp.checked = allChecked;
                                    if (firstInp._valueTracker) firstInp._valueTracker.setValue(!allChecked);
                                    firstInp.dispatchEvent(new ownerWin.Event('input', { bubbles: true }));
                                    firstInp.dispatchEvent(new ownerWin.Event('change', { bubbles: true }));
                                    firstInp.setAttribute('aria-checked', allChecked ? 'true' : 'false');
                                    const firstBaseBox = firstChk.querySelector('[data-baseweb="checkbox"]');
                                    if (firstBaseBox) firstBaseBox.setAttribute('aria-checked', allChecked ? 'true' : 'false');
                                } catch (e) {}
                            }
                        }
                    }, 20);
                };

                chk.addEventListener('click', onDoctorToggle);
                if (docInp) docInp.addEventListener('change', onDoctorToggle);
            });

            // 6. Asegurar que al hacer clic en Aplicar solo queden marcados los médicos que coincidan con la búsqueda
            if (applyBtn && !applyBtn.dataset.boundPreSubmit) {
                applyBtn.dataset.boundPreSubmit = "true";
                applyBtn.addEventListener('click', () => {
                    const query = normalizarTexto(searchInput ? searchInput.value : "");
                    const terms = query ? query.split(/\s+/).filter(Boolean) : [];
                    if (terms.length > 0) {
                        const doctorCheckboxes = popover.querySelectorAll('[data-testid="stCheckbox"]');
                        doctorCheckboxes.forEach((chk, idx) => {
                            if (idx === 0 || chk.textContent.includes("Seleccionar")) return;
                            const txt = normalizarTexto(chk.textContent);
                            if (!terms.every(t => txt.includes(t))) {
                                forzarEstadoCheckbox(chk, false);
                            }
                        });
                    }
                }, true);
            }

            // 7. Evaluación inicial al abrir o montar el popover
            refrescarEstadoAplicar();
        });
    }

    function inicializarDragAndDrop() {
        const parentDoc = (window.parent && window.parent.document) ? window.parent.document : document;

        // Ocultar fuera de pantalla los contenedores del puente una sola vez (SIN display:none para que React procese eventos)
        const bridgeElements = parentDoc.querySelectorAll('div[class*="st-key-bridge_drag_drop_payload"], div[class*="st-key-btn_trigger_drag_drop"], .drag-drop-bridge-container');
        bridgeElements.forEach(el => {
            if (el.dataset.bridgeStyled === "true") return;
            el.dataset.bridgeStyled = "true";
            el.style.setProperty('position', 'fixed', 'important');
            el.style.setProperty('left', '-9999px', 'important');
            el.style.setProperty('top', '-9999px', 'important');
            el.style.setProperty('width', '1px', 'important');
            el.style.setProperty('height', '1px', 'important');
            el.style.setProperty('opacity', '0', 'important');
            el.style.setProperty('pointer-events', 'none', 'important');
            el.style.setProperty('overflow', 'hidden', 'important');
            el.style.removeProperty('display');
            el.style.removeProperty('visibility');
            const cont = el.closest('div[data-testid="stElementContainer"]');
            if (cont && cont.dataset.bridgeStyled !== "true") {
                cont.dataset.bridgeStyled = "true";
                cont.style.setProperty('position', 'fixed', 'important');
                cont.style.setProperty('left', '-9999px', 'important');
                cont.style.setProperty('top', '-9999px', 'important');
                cont.style.setProperty('width', '1px', 'important');
                cont.style.setProperty('height', '1px', 'important');
                cont.style.setProperty('opacity', '0', 'important');
                cont.style.setProperty('pointer-events', 'none', 'important');
                cont.style.setProperty('overflow', 'hidden', 'important');
                cont.style.removeProperty('display');
                cont.style.removeProperty('visibility');
            }
        });

        // Función dinámica para obtener siempre las columnas vivas en el DOM
        function obtenerColumnasSabados() {
            const markers = parentDoc.querySelectorAll('.saturday-col-marker');
            const cols = [];
            markers.forEach(m => {
                const c = m.closest('div[data-testid="stColumn"], div[data-testid="column"]');
                if (c && !cols.includes(c)) cols.push(c);
            });
            if (cols.length === 0) {
                return Array.from(parentDoc.querySelectorAll('div[data-testid="stColumn"]:has(.saturday-col-marker), div[data-testid="column"]:has(.saturday-col-marker)'));
            }
            return cols;
        }

        // Verifica si un médico ya tiene un turno en la columna de sábado indicada
        function medicoTrabajaEnColumna(colEl, docBuscado) {
            if (!colEl || !docBuscado) return false;
            const normDoc = normalizarTexto(docBuscado);
            const marker = colEl.querySelector('.saturday-col-marker');
            if (marker && marker.hasAttribute('data-doctors')) {
                const docsList = (marker.getAttribute('data-doctors') || '').split('|');
                if (docsList.includes(normDoc)) return true;
            }
            const wraps = colEl.querySelectorAll('.doc-admin-card-wrap');
            for (let w of wraps) {
                if (normalizarTexto(w.getAttribute('data-doc')) === normDoc) return true;
            }
            return false;
        }

        const colMarkers = obtenerColumnasSabados();
        let currentDropCol = null;

        colMarkers.forEach(col => {
            // 1. Configurar botones de médicos como arrastrables (con cortocircuito O(1) para tarjetas ya vinculadas)
            const pairs = resolverBotonesTarjetasAdmin(col);
            pairs.forEach(({ wrap, btn }) => {
                if (btn.dataset.dragInitialized === "true" && btn.getAttribute('draggable') === 'true' && btn.classList.contains('doc-draggable-card')) {
                    return;
                }
                if (btn.getAttribute('draggable') !== 'true') {
                    btn.setAttribute('draggable', 'true');
                }
                if (!btn.classList.contains('doc-draggable-card')) {
                    btn.classList.add('doc-draggable-card');
                }
                if (!btn.dataset.dragChildrenBound) {
                    btn.dataset.dragChildrenBound = "true";
                    btn.querySelectorAll('*').forEach(ch => {
                        ch.setAttribute('draggable', 'false');
                    });
                }

                if (btn.dataset.dragInitialized) return;
                btn.dataset.dragInitialized = "true";

                let isDraggingCard = false;

                btn.addEventListener('mousedown', () => {
                    isDraggingCard = false;
                    btn.dataset.isDragging = "false";
                });

                btn.addEventListener('dragstart', (e) => {
                    isDraggingCard = true;
                    btn.dataset.isDragging = "true";

                    // Leer metadatos en vivo desde el DOM actual (evita cierres obsoletos si React reordenó tarjetas)
                    const liveBtnCont = btn.closest('div[data-testid="stElementContainer"]');
                    const liveCol = btn.closest('div[data-testid="stColumn"], div[data-testid="column"]');
                    let liveWrap = null;
                    if (liveBtnCont && liveCol) {
                        const keyMatch = (liveBtnCont.className || '').match(/st-key-(pop_turno_[^\s]+)/);
                        if (keyMatch) {
                            liveWrap = liveCol.querySelector('.doc-admin-card-wrap[data-key="' + keyMatch[1] + '"]');
                        }
                    }
                    if (!liveWrap && liveBtnCont) {
                        const livePrevCont = liveBtnCont.previousElementSibling;
                        liveWrap = livePrevCont ? livePrevCont.querySelector('.doc-admin-card-wrap') : null;
                    }
                    liveWrap = liveWrap || wrap;
                    const liveColMarker = liveCol ? liveCol.querySelector('.saturday-col-marker') : null;
                    const liveColDate = liveColMarker ? liveColMarker.getAttribute('data-sat-date') : null;

                    const data = {
                        doctor: liveWrap.getAttribute('data-doc'),
                        source_date: liveWrap.getAttribute('data-date') || liveColDate,
                        row: parseInt(liveWrap.getAttribute('data-row') || '0'),
                        col: parseInt(liveWrap.getAttribute('data-col') || '0'),
                        sheet: liveWrap.getAttribute('data-sheet'),
                        clasificacion: liveWrap.getAttribute('data-clasif') || 'Secuencia Normal'
                    };
                    e.dataTransfer.setData('text/plain', JSON.stringify(data));
                    e.dataTransfer.effectAllowed = 'move';
                    btn.classList.add('doc-card-dragging');

                    // Consultar dinámicamente las columnas vivas para aplicar estilos de bloqueo y disponibilidad
                    const liveCols = obtenerColumnasSabados();
                    liveCols.forEach(targetCol => {
                        const targetMarker = targetCol.querySelector('.saturday-col-marker');
                        const targetDate = targetMarker ? targetMarker.getAttribute('data-sat-date') : null;
                        if (!targetDate) return;

                        const esMismoSabado = (targetDate === data.source_date);
                        const esMismaSec = sonMismaSecuencia(data.source_date, targetDate);
                        const yaTrabaja = medicoTrabajaEnColumna(targetCol, data.doctor);

                        const esInvalido = esMismoSabado || esMismaSec || yaTrabaja;

                        if (esInvalido) {
                            targetCol.classList.add('saturday-col-blocked-sequence');
                            targetCol.classList.remove('saturday-col-droppable-hint', 'saturday-col-drop-active');
                        } else {
                            targetCol.classList.add('saturday-col-droppable-hint');
                            targetCol.classList.remove('saturday-col-blocked-sequence');
                        }
                    });
                });

                btn.addEventListener('dragend', () => {
                    btn.classList.remove('doc-card-dragging');
                    if (currentDropCol) {
                        currentDropCol.classList.remove('saturday-col-drop-active');
                        currentDropCol = null;
                    }
                    const liveCols = obtenerColumnasSabados();
                    liveCols.forEach(c => {
                        c.classList.remove('saturday-col-droppable-hint', 'saturday-col-drop-active', 'saturday-col-blocked-sequence');
                    });
                    setTimeout(() => {
                        isDraggingCard = false;
                        btn.dataset.isDragging = "false";
                    }, 150);
                });

                btn.addEventListener('click', (e) => {
                    if (isDraggingCard || btn.dataset.isDragging === "true") {
                        e.preventDefault();
                        e.stopImmediatePropagation();
                        return false;
                    }
                }, true);
            });

            // 2. Configurar columna como zona de soltado (Drop Target optimizado sin sobrecarga)
            if (!col.dataset.dropTargetBound) {
                col.dataset.dropTargetBound = "true";

                col.addEventListener('dragenter', (e) => {
                    e.preventDefault();
                    if (col.classList.contains('saturday-col-blocked-sequence')) {
                        if (e.dataTransfer) e.dataTransfer.dropEffect = 'none';
                        return;
                    }
                    if (e.dataTransfer) e.dataTransfer.dropEffect = 'move';
                });

                col.addEventListener('dragover', (e) => {
                    e.preventDefault();
                    if (col.classList.contains('saturday-col-blocked-sequence')) {
                        e.dataTransfer.dropEffect = 'none';
                        return;
                    }
                    e.dataTransfer.dropEffect = 'move';
                    if (currentDropCol !== col) {
                        if (currentDropCol) currentDropCol.classList.remove('saturday-col-drop-active');
                        currentDropCol = col;
                        col.classList.add('saturday-col-drop-active');
                    }
                });

                col.addEventListener('dragleave', (e) => {
                    if (!col.contains(e.relatedTarget)) {
                        col.classList.remove('saturday-col-drop-active');
                        if (currentDropCol === col) currentDropCol = null;
                    }
                });

                col.addEventListener('drop', (e) => {
                    e.preventDefault();
                    if (currentDropCol) {
                        currentDropCol.classList.remove('saturday-col-drop-active');
                        currentDropCol = null;
                    }
                    const liveCols = obtenerColumnasSabados();
                    liveCols.forEach(c => c.classList.remove('saturday-col-droppable-hint', 'saturday-col-drop-active', 'saturday-col-blocked-sequence'));

                    const jsonStr = e.dataTransfer.getData('text/plain');
                    if (!jsonStr) return;

                    try {
                        const data = JSON.parse(jsonStr);
                        const marker = col.querySelector('.saturday-col-marker');
                        const targetDate = marker ? marker.getAttribute('data-sat-date') : null;

                        if (!targetDate || data.source_date === targetDate) {
                            return;
                        }

                        const mostrarAlertaValidacion = (titulo, texto) => {
                            if (window.parent && window.parent.Swal) {
                                window.parent.Swal.fire({
                                    title: titulo,
                                    text: texto,
                                    icon: "warning",
                                    confirmButtonColor: '#0f9a9b'
                                });
                            } else {
                                alert(titulo + ": " + texto);
                            }
                        };

                        // Validación 1: El médico ya trabaja en este sábado destino
                        if (medicoTrabajaEnColumna(col, data.doctor)) {
                            mostrarAlertaValidacion("Médico ya programado", `El médico ${data.doctor} ya se encuentra programado en el sábado seleccionado.`);
                            return;
                        }

                        // Validación 2: Misma secuencia quincenal no permitida
                        if (sonMismaSecuencia(data.source_date, targetDate)) {
                            mostrarAlertaValidacion("Secuencia no permitida", "No puedes mover a este médico a su misma secuencia. Debe trasladarse a su secuencia contraria (ej. 21 de noviembre o 5 de diciembre).");
                            return;
                        }

                        data.target_date = targetDate;

                        // Notificación visual inmediata
                        mostrarIndicadorCargaPanel("Abriendo panel de traslado...");

                        let targetInput = parentDoc.querySelector('div[class*="st-key-bridge_drag_drop_payload"] input, input[aria-label="dd_bridge_input"]');
                        if (!targetInput) {
                            const allInputs = parentDoc.querySelectorAll('input');
                            for (let inp of allInputs) {
                                if (inp.getAttribute('aria-label') === 'dd_bridge_input') {
                                    targetInput = inp;
                                    break;
                                }
                            }
                        }

                        let targetBtn = parentDoc.querySelector('div[class*="st-key-btn_trigger_drag_drop"] button, button[data-testid*="btn_trigger_drag_drop"]');
                        if (!targetBtn) {
                            const allBtns = parentDoc.querySelectorAll('button');
                            for (let b of allBtns) {
                                const txt = (b.innerText || "").trim();
                                if (txt === 'dd_bridge_btn') {
                                    targetBtn = b;
                                    break;
                                }
                            }
                        }

                        const parentWin = (targetInput && targetInput.ownerDocument && targetInput.ownerDocument.defaultView) || window.parent || window;

                        // Asignar el payload al input puente y confirmarlo con Enter en un único rerun atómico (sin clic paralelo que cierre el diálogo)
                        if (targetInput) {
                            const setter = Object.getOwnPropertyDescriptor(parentWin.HTMLInputElement.prototype, "value")?.set;
                            if (setter) setter.call(targetInput, JSON.stringify(data));
                            else targetInput.value = JSON.stringify(data);
                            if (targetInput._valueTracker) {
                                targetInput._valueTracker.setValue("__dd_reset__");
                            }
                            targetInput.dispatchEvent(new parentWin.Event('input', { bubbles: true }));
                            targetInput.dispatchEvent(new parentWin.Event('change', { bubbles: true }));
                            targetInput.dispatchEvent(new parentWin.KeyboardEvent('keydown', {
                                bubbles: true,
                                cancelable: true,
                                key: 'Enter',
                                code: 'Enter',
                                keyCode: 13,
                                which: 13
                            }));
                        } else if (targetBtn) {
                            targetBtn.click();
                        }
                    } catch (err) {
                        console.error("Error al procesar drop:", err);
                    }
                });
            }
        });
    }

    // =========================================================
    // SKELETON LOADER ANIMADO CON SHIMMER EN CARGA Y PAGINACIÓN
    // =========================================================
    function crearSkeletonHTML() {
        const skeletonCols = [1, 2, 3, 4].map(() => `
            <div class="skeleton-col">
                <div class="skeleton-shimmer-box skeleton-col-header"></div>
                <div class="skeleton-col-cards">
                    <div class="skeleton-shimmer-box skeleton-card" style="width: 95%;"></div>
                    <div class="skeleton-shimmer-box skeleton-card" style="width: 88%;"></div>
                    <div class="skeleton-shimmer-box skeleton-card" style="width: 92%;"></div>
                    <div class="skeleton-shimmer-box skeleton-card" style="width: 84%;"></div>
                    <div class="skeleton-shimmer-box skeleton-card" style="width: 90%;"></div>
                    <div class="skeleton-shimmer-box skeleton-card" style="width: 86%;"></div>
                    <div class="skeleton-shimmer-box skeleton-card" style="width: 93%;"></div>
                </div>
                <div class="skeleton-shimmer-box skeleton-action-btn-1"></div>
                <div class="skeleton-shimmer-box skeleton-action-btn-2"></div>
            </div>
        `).join('');

        return `
        <div id="calendar-skeleton-overlay" class="calendar-skeleton-overlay">
            <div class="skeleton-nav-row">
                <div class="skeleton-shimmer-box skeleton-nav-btn"></div>
                <div class="skeleton-shimmer-box skeleton-nav-banner"></div>
                <div class="skeleton-shimmer-box skeleton-nav-btn"></div>
            </div>
            <div class="skeleton-cols-grid">
                ${skeletonCols}
            </div>
        </div>
        `;
    }

    function activarSkeletonCarga() {
        const marker = parentDoc.querySelector('.columns-card-marker, .sat-nav-marker');
        if (!marker) return;

        const parentContainer = marker.closest('[data-testid="stVerticalBlock"]') || marker.parentElement;
        if (!parentContainer) return;

        let existing = parentDoc.getElementById('calendar-skeleton-overlay');
        if (!existing) {
            const wrap = parentDoc.createElement('div');
            wrap.innerHTML = crearSkeletonHTML();
            existing = wrap.firstElementChild;
            parentContainer.insertBefore(existing, parentContainer.firstChild);
        } else {
            existing.style.display = 'block';
            existing.style.opacity = '1';
        }

        // Atenuar visualmente los elementos reales mientras carga la nueva cuadrícula
        const realCols = parentContainer.querySelectorAll('[data-testid="stColumn"], div[data-testid="column"]');
        realCols.forEach(col => {
            if (!col.closest('#calendar-skeleton-overlay')) {
                col.style.opacity = '0';
                col.style.pointerEvents = 'none';
            }
        });

        // Timeout preventivo de seguridad
        setTimeout(desactivarSkeletonCarga, 4500);
    }

    function mostrarOverlayCargaModal(container, titulo, subtitulo) {
        if (!container) return;
        let existing = container.querySelector('.modal-loading-overlay');
        if (existing) return;

        const overlay = parentDoc.createElement('div');
        overlay.className = 'modal-loading-overlay';
        overlay.innerHTML = `
            <div class="modal-spinner"></div>
            <div class="modal-loading-title">${titulo || 'Sincronizando con SharePoint...'}</div>
            <div class="modal-loading-subtitle">${subtitulo || 'Guardando cambios y actualizando datos'}</div>
            <div class="skeleton-shimmer-box modal-loading-progress-bar"></div>
        `;

        const actionArea = container.querySelector('[data-testid="stHorizontalBlock"], .stButton');
        if (actionArea) {
            actionArea.style.opacity = '0.35';
            actionArea.style.pointerEvents = 'none';
        }
        container.appendChild(overlay);
    }

    function insertarSkeletonCambioTurno(radioElement) {
        const dialogOrPopover = radioElement.closest('div[data-testid="stDialog"] [role="dialog"], div[role="dialog"], [data-testid="stPopoverBody"]');
        if (!dialogOrPopover) return;

        if (dialogOrPopover.querySelector('.modal-skeleton-card, .swap-summary-card')) return;

        const radioGroup = radioElement.closest('[data-testid="stRadio"]');
        if (!radioGroup) return;

        const tempSkeleton = parentDoc.createElement('div');
        tempSkeleton.className = 'modal-skeleton-card js-temp-skeleton';
        tempSkeleton.innerHTML = `
            <div style="display: flex; align-items: center; justify-content: space-between; margin-bottom: 4px;">
                <span style="font-size: 0.74rem; font-weight: 700; color: #0f9a9b; text-transform: uppercase;">
                    🔄 Cargando candidatos para intercambio...
                </span>
                <span class="skeleton-shimmer-box" style="display: inline-block; width: 50px; height: 14px; border-radius: 8px;"></span>
            </div>
            <div class="skeleton-shimmer-box modal-skeleton-line modal-skeleton-input"></div>
            <div class="skeleton-shimmer-box modal-skeleton-line modal-skeleton-caption"></div>
        `;
        if (radioGroup.nextSibling) {
            radioGroup.parentNode.insertBefore(tempSkeleton, radioGroup.nextSibling);
        } else {
            radioGroup.parentNode.appendChild(tempSkeleton);
        }

        setTimeout(() => {
            if (tempSkeleton && tempSkeleton.parentNode) {
                tempSkeleton.parentNode.removeChild(tempSkeleton);
            }
        }, 3000);
    }

    function desactivarSkeletonCarga() {
        const existing = parentDoc.getElementById('calendar-skeleton-overlay');
        if (existing) {
            existing.style.opacity = '0';
            setTimeout(() => {
                if (existing && existing.parentElement) {
                    existing.parentElement.removeChild(existing);
                }
            }, 220);
        }
        // Restaurar elementos reales
        const hiddenCols = parentDoc.querySelectorAll('[data-testid="stColumn"], div[data-testid="column"]');
        hiddenCols.forEach(col => {
            if (!col.closest('#calendar-skeleton-overlay')) {
                col.style.removeProperty('opacity');
                col.style.removeProperty('pointer-events');
            }
        });
        // Limpiar overlays y píldoras temporales en modales
        parentDoc.querySelectorAll('.modal-loading-overlay, .js-temp-skeleton, .drag-drop-loading-pill').forEach(el => {
            if (el && el.parentNode) el.parentNode.removeChild(el);
        });
    }

    function vincularDisparadoresSkeleton() {
        const parentWin = (window.parent && window.parent.document) ? window.parent : window;
        if (parentWin._skeletonTriggersBound) return;
        parentWin._skeletonTriggersBound = true;

        parentDoc.addEventListener('click', (e) => {
            const target = e.target;
            if (!target) return;

            // 1. Iniciar sesión administrador
            if (target.closest('div[class*="st-key-btn_admin_iniciar_sesion"] button, button[data-testid*="btn_admin_iniciar_sesion"]')) {
                activarSkeletonCarga();
                return;
            }

            // 2. Navegación de sábados (Sábados Anteriores / Siguientes Sábados)
            if (target.closest('div[class*="st-key-btn_admin_sats_anteriores"] button, div[class*="st-key-btn_admin_sats_siguientes"] button')) {
                activarSkeletonCarga();
                return;
            }

            // 3. Cerrar sesión administrador
            if (target.closest('div[class*="st-key-btn_admin_cerrar_sesion"] button, button[data-testid*="btn_admin_cerrar_sesion"]')) {
                activarSkeletonCarga();
                return;
            }

            // 4. Duplicar sábado
            if (target.closest('div[class*="st-key-btn_duplicar"] button, button[data-testid*="btn_duplicar"]')) {
                activarSkeletonCarga();
                return;
            }

            // 5. Aplicar filtro Excel en encabezados
            if (target.closest('.excel-apply-btn button, div[class*="st-key-btn_aplicar"] button')) {
                activarSkeletonCarga();
                return;
            }

            // 6. Confirmar y Aplicar en Traslado / Drag & Drop
            if (target.closest('div[class*="st-key-btn_confirmar_drag_drop"] button, button[data-testid*="btn_confirmar_drag_drop"]')) {
                const modal = target.closest('div[data-testid="stDialog"] [role="dialog"], div[role="dialog"], div[data-testid="stDialog"]');
                mostrarOverlayCargaModal(modal, 'Sincronizando Cambio de Turno...', 'Actualizando turnos quincenales en SharePoint');
                return;
            }

            // 7. Guardar cambios en diálogo de turno
            if (target.closest('div[class*="st-key-btn_save_changes_action"] button, button[data-testid*="btn_save_changes_action"]')) {
                const modal = target.closest('div[data-testid="stDialog"] [role="dialog"], div[role="dialog"], div[data-testid="stDialog"]');
                mostrarOverlayCargaModal(modal, 'Guardando Cambios...', 'Persistiendo modificaciones en SharePoint');
                return;
            }

            // 8. Agregar médico en diálogo adicional
            if (target.closest('div[class*="st-key-btn_agregar_medico_dialog"] button, button[data-testid*="btn_agregar_medico_dialog"]')) {
                const modal = target.closest('div[data-testid="stDialog"] [role="dialog"], div[role="dialog"], div[data-testid="stDialog"]');
                mostrarOverlayCargaModal(modal, 'Asignando Médico...', 'Registrando médico supernumerario y secuencias');
                return;
            }

            // 9. Confirmar eliminación de turno
            if (target.closest('div[class*="st-key-btn_confirmar_eliminar_turno"] button, button[data-testid*="btn_confirmar_eliminar_turno"]')) {
                const modal = target.closest('div[data-testid="stDialog"] [role="dialog"], div[role="dialog"], div[data-testid="stDialog"]');
                mostrarOverlayCargaModal(modal, 'Eliminando Turno(s)...', 'Sincronizando remoción con SharePoint');
                return;
            }

            // 10. Guardar en popover de edición rápida
            if (target.closest('div[class*="st-key-btn_save_pop_"] button, button[data-testid*="btn_save_pop_"]')) {
                const popover = target.closest('[data-testid="stPopoverBody"]');
                if (popover) {
                    mostrarOverlayCargaModal(popover, 'Guardando...', 'Actualizando turno en SharePoint');
                }
                return;
            }

            // 11. Clic en radio "Cambio de turno" para renderizar skeleton temporal inmediato
            const radioLabel = target.closest('label');
            if (radioLabel && radioLabel.textContent && radioLabel.textContent.includes('Cambio de turno')) {
                insertarSkeletonCambioTurno(radioLabel);
            }
        }, true);

        parentDoc.addEventListener('keydown', (e) => {
            if (e.key === 'Enter') {
                const target = e.target;
                if (target && target.matches && target.matches('div[class*="st-key-admin_pwd_popover"] input, input[type="password"]')) {
                    activarSkeletonCarga();
                }
            }
        }, true);
    }

    // Inicialización rápida y sincronización de eventos sin barridos repetitivos
    desactivarSkeletonCarga();
    vincularDisparadoresSkeleton();
    vincularBuscadorReactivo();
    inicializarDragAndDrop();
    vincularFiltrosExcel();
    requestAnimationFrame(() => {
        vincularBuscadorReactivo();
        inicializarDragAndDrop();
    });

    // Observer único en parentWin para evitar acumulación de listeners entre reruns
    const _parentWinObs = (window.parent && window.parent.document) ? window.parent : window;
    if (!_parentWinObs._filterClickBound) {
        _parentWinObs._filterClickBound = true;
        parentDoc.addEventListener('click', (e) => {
            if (e.target && e.target.closest && (
                e.target.closest('[class*="st-key-popover_filtro"]') ||
                e.target.closest('.custom-header-btn')
            )) {
                setTimeout(vincularFiltrosExcel, 40);
                setTimeout(vincularFiltrosExcel, 180);
            }
        }, true);
    }

    if (!_parentWinObs._popoverFilterObserver) {
        let syncGridRaf = null;
        _parentWinObs._popoverFilterObserver = new MutationObserver((mutations) => {
            let foundPopover = false;
            let foundDialog = false;
            let foundGridUpdate = false;
            for (let m of mutations) {
                for (let n of m.addedNodes) {
                    if (n.nodeType !== 1) continue;
                    if (!foundDialog && n.matches && (n.matches('[data-testid="stDialog"]') || (n.querySelector && n.querySelector('[data-testid="stDialog"]')))) {
                        foundDialog = true;
                    }
                    if (!foundPopover && (
                        (n.matches && (n.matches('[data-testid="stPopoverBody"]') || n.matches('[data-testid="stCheckbox"]'))) ||
                        (n.querySelector && (n.querySelector('[data-testid="stPopoverBody"]') || n.querySelector('[data-testid="stCheckbox"]')))
                    )) {
                        foundPopover = true;
                    }
                    if (!foundGridUpdate && !(n.closest && n.closest('[data-testid="stDialog"]')) && (
                        (n.matches && (n.matches('.doc-admin-meta-batch, .doc-admin-card-wrap, .saturday-col-marker, .doc-btn-wrap, .custom-search-marker, [class*="st-key-pop_turno_"], [data-testid="stColumn"]'))) ||
                        (n.querySelector && (n.querySelector('.doc-admin-meta-batch, .doc-admin-card-wrap, .saturday-col-marker, .doc-btn-wrap, [class*="st-key-pop_turno_"]')))
                    )) {
                        foundGridUpdate = true;
                    }
                }
            }
            if (foundDialog) {
                parentDoc.querySelectorAll('.drag-drop-loading-pill').forEach(el => {
                    if (el && el.parentNode) el.parentNode.removeChild(el);
                });
            }
            if (foundGridUpdate) {
                if (syncGridRaf) _parentWinObs.cancelAnimationFrame(syncGridRaf);
                syncGridRaf = _parentWinObs.requestAnimationFrame(() => {
                    desactivarSkeletonCarga();
                    vincularBuscadorReactivo();
                    inicializarDragAndDrop();
                });
            }
            if (foundPopover) {
                vincularFiltrosExcel();
                setTimeout(vincularFiltrosExcel, 60);
            }
        });
        _parentWinObs._popoverFilterObserver.observe(parentDoc.body, { childList: true, subtree: true });
    }
    </script>
    """, height=0)
