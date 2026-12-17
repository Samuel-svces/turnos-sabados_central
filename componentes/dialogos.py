import streamlit as st
import datetime
try:
    from modulos import procesador_datos as dp
except Exception:
    import data_processor as dp
import pandas as pd

_SVG_CALENDAR_MIN = (
    '<svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="#0f9a9b" '
    'stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" '
    'style="flex-shrink:0;vertical-align:middle;"><rect x="3" y="4" width="18" height="18" rx="2"/>'
    '<line x1="16" y1="2" x2="16" y2="6"/><line x1="8" y1="2" x2="8" y2="6"/>'
    '<line x1="3" y1="10" x2="21" y2="10"/></svg>'
)
_SVG_ARROW_RIGHT_MIN = (
    '<svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
    'stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" '
    'style="flex-shrink:0;vertical-align:middle;"><line x1="5" y1="12" x2="19" y2="12"/>'
    '<polyline points="13 6 19 12 13 18"/></svg>'
)
_SVG_USER_MIN = (
    '<svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
    'stroke-width="1.85" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
    '<path d="M20 21v-2a4 4 0 0 0-4-4H8a4 4 0 0 0-4 4v2"/><circle cx="12" cy="7" r="4"/></svg>'
)
_SVG_REPEAT_MIN = (
    '<svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
    'stroke-width="1.85" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
    '<path d="m17 2 4 4-4 4"/><path d="M3 11v-1a4 4 0 0 1 4-4h14"/>'
    '<path d="m7 22-4-4 4-4"/><path d="M21 13v1a4 4 0 0 1-4 4H3"/></svg>'
)
_SVG_SWAP_MIN = (
    '<svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
    'stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
    '<path d="m16 3 4 4-4 4"/><path d="M20 7H4"/><path d="m8 21-4-4 4-4"/><path d="M4 17h16"/></svg>'
)


def _render_swap_summary_card(orig_doc: str, orig_date_str: str, dest_doc: str, dest_date_str: str):
    """Renderiza el resumen visual del intercambio con iconos SVG lineales minimalistas."""
    st.markdown(f"""
<div class="swap-summary-card">
<div class="swap-row">
<div class="swap-row-icon">{_SVG_USER_MIN}</div>
<div class="swap-row-content">
<span class="swap-node-role">Turno Original ({orig_date_str})</span>
<div class="swap-node-name">{orig_doc}</div>
<div class="swap-node-date">{_SVG_ARROW_RIGHT_MIN}<span>Pasa a <strong>{dest_date_str}</strong></span></div>
</div>
</div>
<div class="swap-divider">
<span class="swap-divider-line"></span>
<span class="swap-divider-badge">{_SVG_SWAP_MIN}</span>
<span class="swap-divider-line"></span>
</div>
<div class="swap-row">
<div class="swap-row-icon counterpart">{_SVG_REPEAT_MIN}</div>
<div class="swap-row-content">
<span class="swap-node-role counterpart">Contraparte ({dest_date_str})</span>
<div class="swap-node-name">{dest_doc}</div>
<div class="swap-node-date">{_SVG_ARROW_RIGHT_MIN}<span>Pasa a <strong>{orig_date_str}</strong></span></div>
</div>
</div>
</div>
""", unsafe_allow_html=True)

def get_allowed_doctors(target_date=None):
    """
    Retorna el listado de médicos supernumerarios disponibles para asignación o reemplazo.
    Carga exclusivamente los supernumerarios activos que cumplan con la condición estricta:
    Cédula llena (no vacía) y fecha de 01/10/2026 en adelante (sin incluir registros anteriores).
    Usa caché en session_state indexado por identidad/longitud de super_df para apertura instantánea.
    """
    df_sup = st.session_state.get('super_df', pd.DataFrame())
    if not isinstance(df_sup, pd.DataFrame) or df_sup.empty:
        return []

    cache_key = (id(df_sup), len(df_sup))
    cached = st.session_state.get('_allowed_doctors_cache')
    if isinstance(cached, tuple) and len(cached) == 2 and cached[0] == cache_key:
        return cached[1]

    docs_set = set()
    invalid_names = {
        "VALENCIA", "MES:", "SABADOS", "TOTAL", "CANTIDAD",
        "SIN SUPERNUMERARIO", "SIN AGENDA", "AGENDA EN VACACIONES", "ELIMINAR"
    }

    col_name = 'Profesional' if 'Profesional' in df_sup.columns else ('NOMBRES Y APELLIDOS' if 'NOMBRES Y APELLIDOS' in df_sup.columns else None)
    col_ced = 'Cédula' if 'Cédula' in df_sup.columns else ('CEDULA' if 'CEDULA' in df_sup.columns else None)
    if col_name:
        names_col = df_sup[col_name].tolist()
        ceds_col = df_sup[col_ced].tolist() if col_ced else [''] * len(names_col)
        for raw_name, raw_ced in zip(names_col, ceds_col):
            ced_val = str(raw_ced or '').strip().replace('.0', '')
            if not ced_val or ced_val.lower() in ('nan', 'none', 'null', '0', ''):
                continue
            clean_n = dp.normalize_name_no_accents(str(raw_name))
            if len(clean_n) > 2 and clean_n not in invalid_names and not clean_n.startswith("CONSOLIDADO"):
                docs_set.add(clean_n)

    result = sorted(docs_set)
    try:
        st.session_state['_allowed_doctors_cache'] = (cache_key, result)
    except Exception:
        pass
    return result

def save_changes_callback(excel_path, sheet, row, col, date_val, original_name, new_name, observation, classification, current_clasif, swap_target, current_doc, load_app_data_func):
    try:
        # Asegurarnos de que date_val sea datetime.date
        date_check = date_val
        if isinstance(date_check, datetime.datetime):
            date_check = date_check.date()
        elif isinstance(date_check, str):
            date_check = pd.to_datetime(date_check).date()

        # Guard anti-duplicados (defensa en profundidad): nunca escribir un nombre
        # que ya exista en el mismo sábado de destino del cambio.
        df_s = st.session_state.get('shifts_df', pd.DataFrame())
        if isinstance(df_s, pd.DataFrame) and not df_s.empty and 'Date' in df_s.columns and 'Supernumerary' in df_s.columns:
            fechas_s = df_s['Date'].apply(dp._normalize_to_date)
            nombres_s = df_s['Supernumerary'].astype(str).apply(dp.normalize_name_no_accents)
            nuevo_guarda = str(new_name or '').strip().upper()
            # new_name puede llevar sufijo "(Cambio de turno con X)"; normalizar el nombre base
            nuevo_base = dp.normalize_name_no_accents(nuevo_guarda.split('(')[0].strip())
            original_base = dp.normalize_name_no_accents(str(original_name or '').strip().upper())
            if nuevo_base and nuevo_base != original_base:
                ya_presente = ((fechas_s == date_check) & (nombres_s == nuevo_base)).any()
                if ya_presente:
                    st.session_state.last_error = (
                        f"No se puede guardar: {new_name} ya tiene un turno el "
                        f"{date_check.strftime('%d/%m/%Y')}. No se permiten nombres duplicados."
                    )
                    st.rerun()

            # En un cambio de turno, validar también que el médico actual no esté ya
            # en el sábado de destino del swap.
            if classification == "Cambio de turno" and swap_target:
                fecha_swap = dp._normalize_to_date(swap_target.get('date'))
                nombres_en_swap = set(nombres_s[fechas_s == fecha_swap].tolist()) if fecha_swap else set()
                if original_base in nombres_en_swap:
                    st.session_state.last_error = (
                        f"No se puede guardar: {original_name} ya tiene un turno en el sábado de destino "
                        "del cambio. No se permiten nombres duplicados."
                    )
                    st.rerun()

        mods_list = []

        # 1. Limpiar contraparte anterior si esta asignación ya tenía un cambio registrado
        if "Cambio de turno con" in current_clasif:
            old_counterpart = dp.normalize_name_no_accents(current_clasif.replace("Cambio de turno con ", ""))
            cur_doc_norm = dp.normalize_name_no_accents(current_doc)
            df_s = st.session_state.shifts_df
            if isinstance(df_s, pd.DataFrame) and not df_s.empty:
                sh_l = df_s['Sheet'].tolist()
                dt_l = df_s['Date'].tolist()
                sup_l = df_s['Supernumerary'].tolist()
                rw_l = df_s['Excel_Row'].tolist()
                cl_l = df_s['Excel_Col'].tolist()
                ob_l = df_s['Observation'].tolist() if 'Observation' in df_s.columns else [''] * len(sh_l)
                cf_l = df_s['Classification'].tolist() if 'Classification' in df_s.columns else [''] * len(sh_l)
                for c_sh, c_dt, c_sup, c_rw, c_cl, c_ob, c_cf in zip(sh_l, dt_l, sup_l, rw_l, cl_l, ob_l, cf_l):
                    if dp.normalize_name_no_accents(c_sup) == old_counterpart and cur_doc_norm in dp.normalize_name_no_accents(c_cf):
                        mods_list.append({
                            'sheet': c_sh,
                            'date': c_dt,
                            'original_name': c_sup,
                            'new_name': c_sup,
                            'row': int(c_rw or 0),
                            'col': int(c_cl or 0),
                            'type': 'REEMPLAZAR',
                            'observaciones': '' if pd.isna(c_ob) else str(c_ob),
                            'clasificacion': 'Secuencia Normal'
                        })
        
        # 2. Guardar cambios del turno
        if classification == "Cambio de turno" and swap_target:
            # Guardar médico de origen (toma el nombre del destino)
            mods_list.append({
                'sheet': sheet,
                'date': date_val,
                'original_name': current_doc,
                'new_name': swap_target['doctor'],
                'row': row,
                'col': col,
                'type': 'REEMPLAZAR',
                'observaciones': observation.strip(),
                'clasificacion': f"Cambio de turno con {swap_target['doctor']}"
            })
            
            # Guardar médico de destino (toma el nombre del origen)
            mods_list.append({
                'sheet': swap_target['sheet'],
                'date': swap_target['date'],
                'original_name': swap_target['doctor'],
                'new_name': current_doc,
                'row': swap_target['row'],
                'col': swap_target['col'],
                'type': 'REEMPLAZAR',
                'observaciones': observation.strip(),
                'clasificacion': f"Cambio de turno con {current_doc}"
            })
            st.session_state["show_swap_success_alert"] = True
            st.session_state["swap_doc_1"] = current_doc
            st.session_state["swap_doc_2"] = swap_target['doctor']
            st.session_state["swap_alert_counter"] = st.session_state.get("swap_alert_counter", 0) + 1
        else:
            mods_list.append({
                'sheet': sheet,
                'date': date_val,
                'original_name': original_name,
                'new_name': new_name,
                'row': row,
                'col': col,
                'type': 'ELIMINAR' if not new_name else 'REEMPLAZAR',
                'observaciones': observation.strip(),
                'clasificacion': classification
            })
            st.session_state["show_edit_success_alert"] = True
            st.session_state["edited_doc_name"] = new_name
            st.session_state["edit_alert_counter"] = st.session_state.get("edit_alert_counter", 0) + 1
            
        if mods_list:
            # Actualización optimista instantánea en memoria y replicación si aplica Secuencia Normal
            df_s = st.session_state.shifts_df.copy()
            try:
                df_s_dates = pd.to_datetime(df_s['Date'], errors='coerce').dt.date

                if classification == "Cambio de turno" and swap_target:
                    # Actualizar turno origen
                    mask_orig = (
                        (df_s['Sheet'] == sheet) &
                        (df_s['Excel_Row'] == row) &
                        (df_s['Excel_Col'] == col) &
                        (df_s_dates == date_check)
                    ) if row > 0 and col > 0 else (
                        (df_s['Sheet'] == sheet) &
                        (df_s_dates == date_check) &
                        (df_s['Supernumerary'].astype(str).str.strip().str.upper() == str(current_doc).strip().upper())
                    )
                    df_s.loc[mask_orig, 'Supernumerary'] = str(swap_target['doctor']).strip().upper()
                    df_s.loc[mask_orig, 'Observation'] = observation.strip()
                    df_s.loc[mask_orig, 'Classification'] = f"Cambio de turno con {swap_target['doctor']}"

                    # Actualizar turno destino
                    sw_date = swap_target['date']
                    if isinstance(sw_date, datetime.datetime):
                        sw_date = sw_date.date()
                    elif isinstance(sw_date, str):
                        sw_date = pd.to_datetime(sw_date).date()

                    sw_row = swap_target.get('row', 0)
                    sw_col = swap_target.get('col', 0)
                    mask_dest = (
                        (df_s['Sheet'] == swap_target['sheet']) &
                        (df_s['Excel_Row'] == sw_row) &
                        (df_s['Excel_Col'] == sw_col) &
                        (df_s_dates == sw_date)
                    ) if sw_row > 0 and sw_col > 0 else (
                        (df_s['Sheet'] == swap_target['sheet']) &
                        (df_s_dates == sw_date) &
                        (df_s['Supernumerary'].astype(str).str.strip().str.upper() == str(swap_target['doctor']).strip().upper())
                    )
                    df_s.loc[mask_dest, 'Supernumerary'] = str(current_doc).strip().upper()
                    df_s.loc[mask_dest, 'Observation'] = observation.strip()
                    df_s.loc[mask_dest, 'Classification'] = f"Cambio de turno con {current_doc}"
                else:
                    mask_edit = (
                        (df_s['Sheet'] == sheet) &
                        (df_s['Excel_Row'] == row) &
                        (df_s['Excel_Col'] == col) &
                        (df_s_dates == date_check)
                    ) if row > 0 and col > 0 else (
                        (df_s['Sheet'] == sheet) &
                        (df_s_dates == date_check) &
                        (df_s['Supernumerary'].astype(str).str.strip().str.upper() == str(original_name).strip().upper())
                    )
                    if new_name:
                        df_s.loc[mask_edit, 'Supernumerary'] = str(new_name).strip().upper()
                        df_s.loc[mask_edit, 'Observation'] = observation.strip()
                        df_s.loc[mask_edit, 'Classification'] = classification
                        if classification == "Secuencia Normal":
                            mods_seq, df_s, resumen_seq = dp.planificar_replicacion_secuencia(
                                df_shifts=df_s,
                                doctor_name=new_name,
                                target_date=date_check,
                                target_sheet=sheet,
                                observation=observation,
                                clasificacion=classification,
                                weeks_horizon=52,
                                include_target=False,
                                remove_opposite_from_date=date_check,
                            )
                            mods_list.extend(resumen_seq.get('compact_mods', mods_seq))
                    else:
                        df_s = df_s.drop(index=df_s[mask_edit].index).reset_index(drop=True)

                st.session_state.shifts_df = df_s
            except Exception as e_mem:
                print(f"Aviso actualizando memoria tras guardar cambios: {e_mem}")

            dp.enqueue_modifications_async(excel_path, mods_list)
            
        st.session_state.show_delete_options = False
        st.session_state.should_rerun_main = True
        st.rerun()
    except Exception as e:
        st.session_state.last_error = f"Error al guardar cambios: {e}"
        st.rerun()

def delete_shift_callback(excel_path, sheet, row, col, date_val, current_doc, current_clasif, load_app_data_func, scope="Eliminar de todas las secuencias (las futuras)"):
    st.session_state["is_deleting_processing"] = True
    try:
        df_s = st.session_state.shifts_df
        # Leer la opción seleccionada por el usuario con fallback a scope
        del_scope = st.session_state.get("del_scope_radio_flat", scope)
        
        # Asegurarnos de que date_val sea datetime.date
        date_check = date_val
        if isinstance(date_check, datetime.datetime):
            date_check = date_check.date()
        elif isinstance(date_check, str):
            date_check = pd.to_datetime(date_check).date()

        # Convertir a datetime.date para comparación segura
        df_s_dates = pd.to_datetime(df_s['Date'], errors='coerce').dt.date
        df_s_supers = df_s['Supernumerary'].astype(str).str.strip().str.upper()
        doc_clean = str(current_doc).strip().upper()

        if del_scope == "Eliminar de todas las secuencias (las futuras)":
            shifts_to_delete = df_s[
                (df_s_supers == doc_clean) & 
                (df_s_dates >= date_check)
            ]
        else:
            if row > 0 and col > 0:
                shifts_to_delete = df_s[
                    (df_s['Sheet'] == sheet) &
                    (df_s['Excel_Row'] == row) &
                    (df_s['Excel_Col'] == col) &
                    (df_s_dates == date_check)
                ]
            else:
                shifts_to_delete = pd.DataFrame()

            # Fallback 1: buscar por sheet + fecha + médico
            if shifts_to_delete.empty:
                shifts_to_delete = df_s[
                    (df_s['Sheet'] == sheet) &
                    (df_s_dates == date_check) &
                    (df_s_supers == doc_clean)
                ]
            
            # Fallback 2: buscar SOLO por fecha + médico (cualquier sheet)
            if shifts_to_delete.empty:
                shifts_to_delete = df_s[
                    (df_s_dates == date_check) &
                    (df_s_supers == doc_clean)
                ]
        
        if shifts_to_delete.empty:
            st.session_state.last_error = "No se encontraron asignaciones coincidentes para eliminar."
            st.session_state["is_deleting_processing"] = False
            st.rerun()
        else:
            deleted_items_log = []
            mods_list = []

            del_sh_l = shifts_to_delete['Sheet'].tolist()
            del_dt_l = shifts_to_delete['Date'].tolist()
            del_sup_l = shifts_to_delete['Supernumerary'].tolist()
            del_rw_l = shifts_to_delete['Excel_Row'].tolist()
            del_cl_l = shifts_to_delete['Excel_Col'].tolist()
            del_ob_l = shifts_to_delete['Observation'].tolist() if 'Observation' in shifts_to_delete.columns else [''] * len(del_sh_l)
            del_cf_l = shifts_to_delete['Classification'].tolist() if 'Classification' in shifts_to_delete.columns else ['Secuencia Normal'] * len(del_sh_l)

            is_future_scope = (del_scope == "Eliminar de todas las secuencias (las futuras)")
            for d_sh, d_dt, d_sup, d_rw, d_cl, d_ob, d_cf in zip(
                del_sh_l, del_dt_l, del_sup_l, del_rw_l, del_cl_l, del_ob_l, del_cf_l
            ):
                row_clasif = d_cf or 'Secuencia Normal'
                r_sup_clean = str(d_sup).strip().upper()
                deleted_items_log.append({
                    'sheet': d_sh, 'date': d_dt, 'doc': d_sup,
                    'obs': '' if pd.isna(d_ob) else str(d_ob), 'clasificacion': row_clasif
                })

                if not is_future_scope:
                    if "Cambio de turno con" in str(row_clasif):
                        old_cp = dp.normalize_name_no_accents(str(row_clasif).replace("Cambio de turno con ", ""))
                        r_norm = dp.normalize_name_no_accents(r_sup_clean)
                        for c_sh, c_dt, c_sup, c_rw, c_cl, c_ob, c_cf in zip(
                            df_s['Sheet'].tolist(), df_s['Date'].tolist(), df_s['Supernumerary'].tolist(),
                            df_s['Excel_Row'].tolist(), df_s['Excel_Col'].tolist(),
                            df_s['Observation'].tolist(), df_s['Classification'].tolist()
                        ):
                            if dp.normalize_name_no_accents(c_sup) == old_cp and r_norm in dp.normalize_name_no_accents(c_cf):
                                mods_list.append({
                                    'sheet': c_sh,
                                    'date': c_dt,
                                    'original_name': c_sup,
                                    'new_name': c_sup,
                                    'row': int(c_rw or 0),
                                    'col': int(c_cl or 0),
                                    'type': 'REEMPLAZAR',
                                    'observaciones': '' if pd.isna(c_ob) else str(c_ob),
                                    'clasificacion': 'Secuencia Normal'
                                })

                    mods_list.append({
                        'sheet': d_sh,
                        'date': d_dt,
                        'original_name': d_sup,
                        'new_name': '',
                        'row': int(d_rw or 0),
                        'col': int(d_cl or 0),
                        'type': 'ELIMINAR',
                        'observaciones': '',
                        'clasificacion': row_clasif
                    })

            if is_future_scope:
                mods_list = [{
                    'sheet': sheet,
                    'date': date_check,
                    'original_name': doc_clean,
                    'new_name': '',
                    'row': 0,
                    'col': 0,
                    'type': 'ELIMINAR_SEQ',
                    'observaciones': '',
                    'clasificacion': 'Secuencia Normal'
                }]

            if mods_list:
                dp.enqueue_modifications_async(excel_path, mods_list)
                try:
                    df_upd = st.session_state.shifts_df.copy()
                    to_del_indices = list(shifts_to_delete.index)
                    for item in deleted_items_log:
                        if "Cambio de turno con" in str(item.get('clasificacion', '')):
                            cp_name = dp.normalize_name_no_accents(str(item.get('clasificacion', '')).replace("Cambio de turno con ", ""))
                            item_doc_n = dp.normalize_name_no_accents(item.get('doc', ''))
                            mask_cp = (
                                (df_upd['Supernumerary'].map(dp.normalize_name_no_accents) == cp_name) &
                                (df_upd['Classification'].map(dp.normalize_name_no_accents).str.contains(item_doc_n, na=False, regex=False))
                            )
                            df_upd.loc[mask_cp, 'Classification'] = 'Secuencia Normal'
                    st.session_state.shifts_df = df_upd.drop(index=to_del_indices).reset_index(drop=True)
                except Exception as e_del_mem:
                    print(f"Aviso actualizando memoria tras eliminar: {e_del_mem}")
            
            # Registrar última acción para deshacer
            st.session_state.last_action = {
                'action': 'ELIMINAR_LOTE' if del_scope == "Eliminar de todas las secuencias (las futuras)" else 'ELIMINAR_SIMPLE',
                'excel_path': excel_path,
                'sheet': sheet,
                'row': row,
                'col': col,
                'date': date_val,
                'doc': current_doc,
                'clasificacion': current_clasif,
                'deleted_items': deleted_items_log
            }
            
            st.session_state.show_delete_options = False
            st.session_state.should_rerun_main = True
            st.session_state["delete_alert_counter"] = st.session_state.get("delete_alert_counter", 0) + 1
            st.session_state["show_delete_success_alert"] = True
            st.session_state["deleted_doc_name"] = current_doc
            st.rerun()
    except Exception as e:
        st.session_state.last_error = f"Error al eliminar: {e}"
        st.rerun()
    finally:
        st.session_state["is_deleting_processing"] = False

def show_delete_options_callback():
    st.session_state.show_delete_options = True

def cancel_delete_options_callback():
    st.session_state.show_delete_options = False

@st.dialog("Gestión de Turno")
def show_shift_dialog(action_details, load_app_data_func):
    if not st.session_state.is_admin:
        st.error("Acceso denegado: Se requieren permisos de administrador.")
        st.stop()

    current_doc = action_details['doctor']

    # Mostrar cuadro de bloqueo total mientras se procesa la eliminación
    if st.session_state.get("is_deleting_processing", False):
        st.markdown(
            f"""
            <style>
            button[aria-label="Close"], button[aria-label="Cerrar"], button[title="Close"], button[title="Cerrar"],
            div[data-testid="stDialog"] button[aria-label="Close"], div[data-testid="stDialog"] header + button,
            div[role="dialog"] button[aria-label="Close"], button[kind="header-close"],
            div[data-testid="stModal"] button[aria-label="Close"], button[aria-label="close"] {{
                display: none !important;
                visibility: hidden !important;
                opacity: 0 !important;
                pointer-events: none !important;
                width: 0px !important;
                height: 0px !important;
                position: absolute !important;
                left: -9999px !important;
            }}
            div[data-testid="stModalBackdrop"], div[data-baseweb="modal-backdrop"] {{
                pointer-events: none !important;
            }}
            </style>
            <div style="background: linear-gradient(135deg, #fee2e2 0%, #fff1f2 100%); border: 3px solid #ef4444; border-radius: 16px; padding: 25px 18px; text-align: center; margin: 15px 0;">
                <h3 style="color: #991b1b; margin: 0 0 8px 0; font-weight: 800; font-size: 20px;">Sincronizando con SharePoint...</h3>
                <p style="color: #7f1d1d; margin: 0; font-size: 15px; font-weight: 600;">Eliminando a <b>{current_doc}</b> de todas las secuencias futuras.</p>
                <p style="color: #b91c1c; margin-top: 12px; font-size: 13px; font-weight: 700; background-color: #fca5a5; padding: 6px 14px; border-radius: 20px; display: inline-block;">La ventana está bloqueada hasta completar la actualización.</p>
            </div>
            """,
            unsafe_allow_html=True
        )
        return

    if st.session_state.get("show_delete_success_alert", False):
        st.rerun()  # Cierra el diálogo; la alerta la renderiza app.py en el siguiente ciclo

    if st.session_state.get("last_error"):
        st.error(st.session_state.last_error)

    st.markdown("### Editar Turno")
    st.write(f"**Fecha:** {action_details['date'].strftime('%d/%m/%Y')}")
    st.markdown("---")
    
    clasif_options = ["Secuencia Normal", "Compensación / Pago de turno", "Cambio de turno"]
    current_clasif = action_details.get('classification', 'Secuencia Normal')
    if "Compensación" in current_clasif:
        default_clasif_idx = 1
    elif "Cambio" in current_clasif:
        default_clasif_idx = 2
    else:
        default_clasif_idx = 0
    new_clasif = st.radio("Clasificación del Turno:", clasif_options, index=default_clasif_idx, horizontal=True)
    
    allowed = get_allowed_doctors(target_date=action_details.get('date'))
    current_doc = dp.normalize_name_no_accents(action_details['doctor'])
    if current_doc not in allowed:
        allowed = sorted(list(set(allowed + [current_doc])))
    try:
        default_idx = allowed.index(current_doc)
    except ValueError:
        default_idx = 0
        
    # Permitir seleccionar nuevo médico para reemplazo directo; solo deshabilitar si es Cambio de turno (gestionado por swap_target)
    new_doc = st.selectbox("Médico Programado:", allowed, index=default_idx, disabled=(new_clasif == "Cambio de turno"))
    new_obs = st.text_input("Observaciones:", value=action_details.get('observation', ''))
    
    swap_target = None
    if new_clasif == "Cambio de turno":
        df_s = st.session_state.shifts_df
        current_date = action_details['date']
        today = datetime.date.today()
        
        # Determinar la secuencia del sábado actual:
        # Los sábados se alternan cada 2 semanas (secuencia A = semana 1,3,5... / secuencia B = semana 2,4,6...)
        # Calculamos el número de semana ISO y si es par o impar
        # para identificar a cuál grupo pertenece el sábado actual.
        current_week_parity = (current_date.isocalendar()[1]) % 2  # 0 = par, 1 = impar
        
        # Solo sábados FUTUROS (> hoy) con paridad OPUESTA (secuencia contraria)
        future_opposite = df_s[
            (df_s['Date'] > today) &
            (df_s['Date'] != current_date) &
            (df_s['Date'].apply(lambda d: (d.isocalendar()[1]) % 2) != current_week_parity)
        ] if not df_s.empty else pd.DataFrame()
        
        if not future_opposite.empty:
            future_opposite = future_opposite.sort_values(by='Date')
            other_docs = []
            other_docs_map = {}
            for _, row in future_opposite.iterrows():
                doc_name = row['Supernumerary']
                d_val = row['Date']
                d_str = d_val.strftime('%d/%m/%Y')
                label = f"{doc_name} ({d_str})"
                # Evitar duplicados (mismo médico y misma fecha)
                if label not in other_docs_map:
                    other_docs.append(label)
                    other_docs_map[label] = {
                        'doctor': doc_name,
                        'date': d_val,
                        'sheet': row['Sheet'],
                        'row': int(row['Excel_Row']),
                        'col': int(row['Excel_Col']),
                        'classification': row.get('Classification', 'Secuencia Normal'),
                        'observation': row.get('Observation', '')
                    }
            # Ordenar cronológicamente por fecha (no alfabéticamente por label)
            other_docs = sorted(other_docs, key=lambda lbl: other_docs_map[lbl]['date'])
            
            if other_docs:
                default_other_idx = 0
                if "Cambio de turno con" in current_clasif:
                    match_name = current_clasif.replace("Cambio de turno con ", "").strip()
                    for idx, lbl in enumerate(other_docs):
                        if match_name in lbl:
                            default_other_idx = idx
                            break
                
                selected_swap_label = st.selectbox("Seleccione Médico con quien cambia:", other_docs, index=default_other_idx)
                swap_target = other_docs_map[selected_swap_label]
                if swap_target:
                    orig_d_str = action_details['date'].strftime('%d/%m/%Y')
                    dest_d_str = swap_target['date'].strftime('%d/%m/%Y') if hasattr(swap_target['date'], 'strftime') else str(swap_target['date'])
                    _render_swap_summary_card(current_doc, orig_d_str, swap_target['doctor'], dest_d_str)
            else:
                st.info("No hay médicos en sábados futuros de la secuencia contraria disponibles para el cambio.")
        else:
            st.info("No hay médicos en sábados futuros de la secuencia contraria disponibles para el cambio.")
            
    # Validación anti-duplicados: un mismo nombre no puede quedar dos veces en un sábado.
    # Aplica tanto al reemplazo directo de médico como al cambio de turno (swap).
    df_s = st.session_state.get('shifts_df', pd.DataFrame())
    fechas_s = df_s['Date'].apply(dp._normalize_to_date) if isinstance(df_s, pd.DataFrame) and not df_s.empty and 'Date' in df_s.columns else pd.Series(dtype=object)
    nombres_s = df_s['Supernumerary'].astype(str).apply(dp.normalize_name_no_accents) if isinstance(df_s, pd.DataFrame) and not df_s.empty and 'Supernumerary' in df_s.columns else pd.Series(dtype=object)

    fecha_actual = dp._normalize_to_date(action_details.get('date'))
    actual_norm = dp.normalize_name_no_accents(str(action_details.get('doctor', '')))
    nuevo_norm = dp.normalize_name_no_accents(str(new_doc or ''))

    dup_reemplazo = False
    mensaje_dup_reemplazo = ""
    if not fechas_s.empty and not nombres_s.empty and fecha_actual:
        nombres_en_sabado = set(nombres_s[fechas_s == fecha_actual].tolist())
        if nuevo_norm and nuevo_norm != actual_norm and nuevo_norm in nombres_en_sabado:
            dup_reemplazo = True
            mensaje_dup_reemplazo = (
                f"**{new_doc}** ya tiene un turno el {fecha_actual.strftime('%d/%m/%Y')}. "
                "No se pueden duplicar nombres en un mismo sábado."
            )

    dup_swap = False
    mensaje_dup_swap = ""
    if new_clasif == "Cambio de turno" and swap_target:
        fecha_swap = dp._normalize_to_date(swap_target.get('date'))
        nombres_en_swap = set(nombres_s[fechas_s == fecha_swap].tolist()) if fecha_swap and not fechas_s.empty else set()
        swap_norm = dp.normalize_name_no_accents(str(swap_target.get('doctor', '')))
        if swap_norm and fecha_actual and swap_norm in set(nombres_s[fechas_s == fecha_actual].tolist()):
            dup_swap = True
            mensaje_dup_swap = (
                f"**{swap_target.get('doctor')}** ya tiene un turno el {fecha_actual.strftime('%d/%m/%Y')}. "
                "No se pueden duplicar nombres en un mismo sábado."
            )
        elif actual_norm in nombres_en_swap:
            dup_swap = True
            mensaje_dup_swap = (
                f"**{action_details.get('doctor')}** ya tiene un turno el "
                f"{fecha_swap.strftime('%d/%m/%Y') if fecha_swap else 'sábado destino'}. "
                "No se pueden duplicar nombres en un mismo sábado."
            )

    if dup_reemplazo:
        st.error(mensaje_dup_reemplazo, icon=":material/error:")
    if dup_swap:
        st.error(mensaje_dup_swap, icon=":material/error:")

    # Gestión del estado de la confirmación de eliminación
    current_target = f"{action_details['date']}_{action_details['doctor']}"
    if st.session_state.get('prev_delete_target') != current_target:
        st.session_state.show_delete_options = False
        st.session_state.last_error = None
        st.session_state.prev_delete_target = current_target

    if st.session_state.get("show_delete_options", False):
        st.markdown("---")
        st.markdown(f"##### ¿Confirmar eliminación del turno de **{current_doc}**?")
        st.caption("Esta acción eliminará el turno para este sábado directamente en la Lista de SharePoint.")
        
        col_confirm, col_cancel = st.columns(2)
        with col_confirm:
            st.button(
                "Eliminar", 
                use_container_width=True, 
                type="primary", 
                key="btn_confirm_delete_action",
                on_click=delete_shift_callback,
                icon=":material/delete_outline:",
                args=(
                    st.session_state.excel_path,
                    action_details['sheet'],
                    action_details['row'],
                    action_details['col'],
                    action_details['date'],
                    current_doc,
                    current_clasif,
                    load_app_data_func
                )
            )
        with col_cancel:
            st.button(
                "Cancelar", 
                use_container_width=True, 
                key="btn_cancel_delete_action",
                on_click=cancel_delete_options_callback,
                icon=":material/cancel:"
            )
    else:
        col_save, col_delete = st.columns([2, 1])
        with col_save:
            st.button(
                "Guardar", 
                use_container_width=True, 
                type="primary", 
                key="btn_save_changes_action",
                disabled=(dup_reemplazo or dup_swap),
                on_click=save_changes_callback,
                icon=":material/save:",
                args=(
                    st.session_state.excel_path,
                    action_details['sheet'],
                    action_details['row'],
                    action_details['col'],
                    action_details['date'],
                    current_doc,
                    new_doc,
                    new_obs,
                    new_clasif,
                    current_clasif,
                    swap_target,
                    current_doc,
                    load_app_data_func
                )
            )
        with col_delete:
            st.button(
                "Eliminar", 
                use_container_width=True, 
                type="secondary", 
                key="btn_show_delete_options_action",
                on_click=show_delete_options_callback,
                icon=":material/delete_outline:"
            )

@st.dialog("Agregar Médico Adicional")
def show_add_dialog(sat_date, sheet, load_app_data_func):
    if not st.session_state.is_admin:
        st.error("Acceso denegado: Se requieren permisos de administrador.")
        st.stop()

    # Pre-cálculo rápido de fecha, asignados y lista permitida antes de renderizar UI
    DIAS = ['Lunes', 'Martes', 'Miércoles', 'Jueves', 'Viernes', 'Sábado', 'Domingo']
    MESES = ['Enero', 'Febrero', 'Marzo', 'Abril', 'Mayo', 'Junio', 'Julio', 'Agosto', 'Septiembre', 'Octubre', 'Noviembre', 'Diciembre']
    fecha_es = f"{DIAS[sat_date.weekday()]}, {sat_date.day:02d} de {MESES[sat_date.month-1]} de {sat_date.year}"

    df_s = st.session_state.shifts_df
    already_assigned = set()
    if isinstance(df_s, pd.DataFrame) and not df_s.empty and 'Date' in df_s.columns and 'Supernumerary' in df_s.columns:
        for raw_d, raw_sup in zip(df_s['Date'].tolist(), df_s['Supernumerary'].tolist()):
            if dp._normalize_to_date(raw_d) == sat_date:
                already_assigned.add(dp.normalize_name_no_accents(raw_sup))

    allowed = get_allowed_doctors(target_date=sat_date)

    with st.container():
        st.markdown("### Asignar Médico Adicional")
        st.write(f"**Fecha:** {fecha_es}")
        st.markdown("---")

        new_doc = st.selectbox("Seleccione Médico Supernumerario:", allowed)
        new_doc_norm = dp.normalize_name_no_accents(new_doc) if new_doc else ""
        obs = st.text_input("Observaciones (opcional):", placeholder="Ej: Pago de turno...")
        clasif = st.radio("Clasificación del Turno:", ["Secuencia Normal", "Compensación / Pago de turno"], horizontal=True)

        is_secuencia_normal = (clasif == "Secuencia Normal")
        is_duplicate = bool(new_doc and new_doc_norm in already_assigned)

        if is_secuencia_normal and new_doc and not is_duplicate:
            future_dates_to_add, opposite_count = dp.previsualizar_replicacion_secuencia(
                df_shifts=df_s,
                doctor_name=new_doc,
                target_date=sat_date,
                weeks_horizon=52,
            )
            if opposite_count:
                st.info(
                    f"Este médico tiene {opposite_count} turno(s) futuro(s) en la secuencia contraria que se reasignarán a esta secuencia.",
                    icon=":material/sync_alt:"
                )
            if future_dates_to_add:
                items_add_html = "".join(
                    f"<div style='font-size:0.8rem; color:#17243D; padding:2px 0;'>• <strong>{fd.day} {MESES[fd.month-1]} {fd.year}</strong></div>"
                    for fd in future_dates_to_add
                )
                with st.expander(f"Secuencia automática: se replicará en {len(future_dates_to_add)} sábados", icon=":material/event_repeat:", expanded=False):
                    st.caption("El médico será agregado también a los siguientes sábados del ciclo:")
                    st.markdown(
                        f"<div style='display:grid; grid-template-columns:repeat(3, minmax(0, 1fr)); gap:4px 10px;'>{items_add_html}</div>",
                        unsafe_allow_html=True
                    )

        if is_duplicate:
            st.warning(f"**{new_doc}** ya está asignado a este sábado ({sat_date.strftime('%d/%m/%Y')}). No se pueden tener duplicados.", icon=":material/warning:")

        if st.button("Agregar Médico", key="btn_agregar_medico_dialog", use_container_width=True, type="primary", icon=":material/person_add:"):
            if is_duplicate:
                st.error(f"No se puede agregar: **{new_doc}** ya está programado para este sábado.", icon=":material/error:")
            else:
                try:
                    if is_secuencia_normal:
                        mods_seq, df_seq_preview, resumen_seq = dp.planificar_replicacion_secuencia(
                            df_shifts=df_s,
                            doctor_name=new_doc,
                            target_date=sat_date,
                            target_sheet=sheet,
                            observation=obs,
                            clasificacion=clasif,
                            weeks_horizon=52,
                            include_target=True,
                            remove_opposite_from_date=sat_date,
                        )
                        compact_mods = resumen_seq.get('compact_mods', mods_seq)
                        if compact_mods:
                            dp.enqueue_modifications_async(st.session_state.excel_path, compact_mods)
                            st.session_state.shifts_df = df_seq_preview
                        st.session_state.last_action = {
                            'action': 'AGREGAR',
                            'excel_path': st.session_state.excel_path,
                            'sheet': sheet,
                            'date': sat_date,
                            'doc': new_doc_norm,
                            'obs': obs.strip(),
                            'clasificacion': clasif,
                            'added_items': resumen_seq.get('added_items', []),
                            'deleted_items': resumen_seq.get('removed_items', []),
                        }
                    else:
                        mods_single = [{
                            'sheet': sheet,
                            'date': sat_date,
                            'original_name': '',
                            'new_name': new_doc_norm,
                            'row': 0,
                            'col': 0,
                            'type': 'AGREGAR',
                            'observaciones': obs.strip(),
                            'clasificacion': clasif,
                        }]
                        dp.enqueue_modifications_async(st.session_state.excel_path, mods_single)
                        new_row = pd.DataFrame([{
                            'Sheet': sheet,
                            'Month_Header': dp.MONTH_NAMES_SP.get(sat_date.month, 'EXTRA'),
                            'Date': sat_date,
                            'Year': sat_date.year,
                            'Month': sat_date.month,
                            'Supernumerary': str(new_doc).strip().upper(),
                            'Excel_Row': 0,
                            'Excel_Col': 0,
                            'Header_Row': 0,
                            'Observation': obs.strip(),
                            'Classification': str(clasif).strip()
                        }])
                        st.session_state.shifts_df = pd.concat([st.session_state.shifts_df, new_row], ignore_index=True)
                        st.session_state.last_action = {
                            'action': 'AGREGAR',
                            'excel_path': st.session_state.excel_path,
                            'sheet': sheet,
                            'date': sat_date,
                            'doc': new_doc_norm,
                            'obs': obs.strip(),
                            'clasificacion': clasif,
                            'added_items': [{
                                'sheet': sheet,
                                'date': sat_date,
                                'doc': new_doc_norm,
                                'obs': obs.strip(),
                                'clasificacion': clasif,
                            }],
                            'deleted_items': [],
                        }

                    st.session_state["show_add_success_alert"] = True
                    st.session_state["added_doc_name"] = new_doc
                    st.session_state["add_alert_counter"] = st.session_state.get("add_alert_counter", 0) + 1

                    st.rerun()
                except Exception as e:
                    st.error(f"Error al agregar médico: {e}")

show_selection_dialog = show_shift_dialog


def es_misma_secuencia_sabado(d1, d2) -> bool:
    """
    Determina si dos sábados pertenecen a la misma secuencia quincenal.
    Retorna True si tienen la misma paridad quincenal (múltiplo de 14 días),
    lo cual significa que NO se pueden trasladar entre sí.
    Retorna False si pertenecen a secuencias contrarias (permitido).
    """
    if not d1 or not d2:
        return False
    try:
        if isinstance(d1, str):
            d1 = pd.to_datetime(d1).date()
        elif isinstance(d1, datetime.datetime):
            d1 = d1.date()

        if isinstance(d2, str):
            d2 = pd.to_datetime(d2).date()
        elif isinstance(d2, datetime.datetime):
            d2 = d2.date()

        diff_days = abs((d2 - d1).days)
        return (diff_days % 14) == 0
    except Exception:
        return False


def get_candidatos_intercambio(df_shifts: pd.DataFrame, target_date, doctor_to_exclude: str = "") -> list:
    """
    Retorna la lista ordenada de médicos disponibles para intercambio de turno en la fecha destino.
    Reglas de negocio estrictas:
    - Solo supernumerarios programados en la fecha destino (target_date).
    - EXCLUYE turnos por Compensación ('Compensación' en Classification).
    - EXCLUYE turnos por Cambio de turno ('Cambio' en Classification).
    - EXCLUYE al propio médico que se está trasladando (doctor_to_exclude).
    - Solo incluye los supernumerarios que pertenecen a la Secuencia Normal de ese sábado.
    """
    if df_shifts is None or not isinstance(df_shifts, pd.DataFrame) or df_shifts.empty or 'Date' not in df_shifts.columns:
        return []

    t_date = target_date
    if isinstance(t_date, str):
        try:
            t_date = pd.to_datetime(t_date).date()
        except Exception:
            pass
    elif isinstance(t_date, datetime.datetime):
        t_date = t_date.date()

    df_dates = pd.to_datetime(df_shifts['Date'], errors='coerce').dt.date
    target_shifts = df_shifts[df_dates == t_date].copy()

    if target_shifts.empty or 'Supernumerary' not in target_shifts.columns:
        return []

    # Filtrar estrictamente solo aquellos en Secuencia Normal (excluir Compensación y Cambio)
    if 'Classification' in target_shifts.columns:
        clasif_series = target_shifts['Classification'].astype(str)
        mask_secuencia_normal = (
            ~clasif_series.str.contains('Compensación', na=False, case=False) &
            ~clasif_series.str.contains('Cambio', na=False, case=False)
        )
        target_shifts = target_shifts[mask_secuencia_normal]

    doc_excl = str(doctor_to_exclude or "").strip().upper()
    candidatos = []
    for doc in target_shifts['Supernumerary'].dropna().unique():
        clean_d = str(doc).strip()
        if clean_d and clean_d.upper() != doc_excl:
            candidatos.append(clean_d)

    return sorted(candidatos)


@st.dialog("Modulo de turnos")
def show_drag_drop_action_dialog(payload, load_app_data_func):
    """
    Diálogo modal interactivo que se abre cuando un médico es arrastrado y soltado
    en otra columna de sábado.
    Permite elegir entre:
    1. Cambio de turno (intercambio mutuo con otro médico de secuencia contraria)
    2. Compensación de turno (traslado o turno adicional)
    3. Cambia de secuencia (reubicar el ciclo quincenal de sábados)
    """
    if not st.session_state.is_admin:
        st.error("Acceso denegado: Se requieren permisos de administrador.")
        st.stop()

    if not payload or not isinstance(payload, dict):
        st.session_state["active_drag_drop_payload"] = None
        st.rerun()

    doctor_name = str(payload.get('doctor', '')).strip().upper()
    source_date_raw = payload.get('source_date')
    target_date_raw = payload.get('target_date')

    source_date = dp._normalize_to_date(source_date_raw)
    target_date = dp._normalize_to_date(target_date_raw)

    source_str = f"{source_date.day} {dp.MONTH_NAMES_SP.get(source_date.month, '')} {source_date.year}" if source_date else str(source_date_raw)
    target_str = f"{target_date.day} {dp.MONTH_NAMES_SP.get(target_date.month, '')} {target_date.year}" if target_date else str(target_date_raw)

    misma_secuencia = es_misma_secuencia_sabado(source_date, target_date)
    df_s = st.session_state.get('shifts_df', pd.DataFrame())
    excel_path = st.session_state.get('excel_path', '')

    # Validar si el médico ya tiene un turno asignado en el sábado destino en O(N)
    ya_trabaja_destino = False
    if isinstance(df_s, pd.DataFrame) and not df_s.empty and 'Date' in df_s.columns and 'Supernumerary' in df_s.columns:
        doc_norm_chk = dp.normalize_name_no_accents(doctor_name)
        for raw_d, raw_sup in zip(df_s['Date'].tolist(), df_s['Supernumerary'].tolist()):
            if dp._normalize_to_date(raw_d) == target_date and dp.normalize_name_no_accents(raw_sup) == doc_norm_chk:
                ya_trabaja_destino = True
                break

    with st.container():
        st.markdown(f"""
        <div style="background: linear-gradient(135deg, #f0fbfb 0%, #e6f7f6 100%); border: 1.5px solid #0f9a9b; border-radius: 12px; padding: 12px 16px; margin-bottom: 14px;">
            <div style="font-size: 0.78rem; color: #5a7184; font-weight: 700; text-transform: uppercase; letter-spacing: 0.5px;">Médico a Trasladar</div>
            <div style="font-size: 1.15rem; color: #17243D; font-weight: 800; font-family: Outfit, sans-serif; margin-bottom: 6px;">{doctor_name}</div>
            <div style="display: flex; align-items: center; flex-wrap: wrap; gap: 8px; font-size: 0.88rem; color: #0f4c4c; font-weight: 600;">
                <span style="display: inline-flex; align-items: center; gap: 5px;">{_SVG_CALENDAR_MIN}<span>{source_str}</span></span>
                <span style="display: inline-flex; align-items: center; color: #0f9a9b;">{_SVG_ARROW_RIGHT_MIN}</span>
                <span style="display: inline-flex; align-items: center; gap: 5px;">{_SVG_CALENDAR_MIN}<span>{target_str}</span></span>
            </div>
        </div>
        """, unsafe_allow_html=True)

        if misma_secuencia:
            st.error("Restricción de secuencia: No es posible trasladar un médico a un sábado de su misma secuencia. Debe trasladarse a su secuencia contraria.", icon=":material/warning:")

        if ya_trabaja_destino:
            st.error(f"Restricción de programación: El médico {doctor_name} ya tiene un turno programado el {target_str}. No puede duplicarse ni trasladarse a este sábado.", icon=":material/warning:")

    dd_seq = st.session_state.get("dd_dialog_seq", 0)
    opciones_accion = [
        "Cambio de turno",
        "Compensación de turno",
        "Cambia de secuencia"
    ]
    accion_sel = st.radio("Acción a realizar:", opciones_accion, index=0, key=f"dd_action_{dd_seq}")

    # 1. OPCIÓN CAMBIO DE TURNO (Solo supernumerarios en su secuencia normal para ese sábado)
    swap_peer = None
    if accion_sel == "Cambio de turno":
        target_docs = get_candidatos_intercambio(df_s, target_date, doctor_name)

        if target_docs:
            swap_peer = st.selectbox(
                "Seleccione el médico con quien intercambia turno:",
                target_docs,
                key=f"dd_swap_peer_{dd_seq}"
            )
            if swap_peer:
                _render_swap_summary_card(doctor_name, source_str, swap_peer, target_str)
        else:
            st.warning(f"No hay supernumerarios de secuencia normal programados el {target_str} disponibles para realizar el cambio.")
            swap_peer = None

        obs_val = st.text_input("Observaciones:", value="", key=f"dd_obs_cambio_{dd_seq}")

    # 2. OPCIÓN COMPENSACIÓN (Conserva el sábado actual y suma el turno de compensación en el sábado destino)
    elif accion_sel == "Compensación de turno":
        obs_val = st.text_input("Observaciones:", value="", key=f"dd_obs_comp_{dd_seq}")

    # 3. OPCIÓN CAMBIO DE SECUENCIA (Elimina secuencia anterior y replica la nueva secuencia completa)
    else:
        obs_val = st.text_input("Observaciones:", value="", key=f"dd_obs_sec_{dd_seq}")
        if not misma_secuencia and not ya_trabaja_destino and target_date:
            fechas_prev = dp.calcular_fechas_secuencia(target_date, weeks_horizon=52, include_base=True)
            if fechas_prev:
                MESES_DD = ['Enero', 'Febrero', 'Marzo', 'Abril', 'Mayo', 'Junio', 'Julio', 'Agosto', 'Septiembre', 'Octubre', 'Noviembre', 'Diciembre']
                items_html = "".join(
                    f"<div style='font-size:0.8rem; color:#17243D; padding:2px 0;'>• <strong>{fd.day} {MESES_DD[fd.month-1]} {fd.year}</strong></div>"
                    for fd in fechas_prev
                )
                with st.expander(f"Nueva secuencia: se programará en {len(fechas_prev)} sábados", icon=":material/event_repeat:", expanded=False):
                    st.caption("Se limpiarán los turnos futuros de la secuencia anterior y se replicará en:")
                    st.markdown(
                        f"<div style='display:grid; grid-template-columns:repeat(3, minmax(0, 1fr)); gap:4px 10px;'>{items_html}</div>",
                        unsafe_allow_html=True
                    )

    st.markdown("<div style='margin-top: 1rem;'></div>", unsafe_allow_html=True)
    c_btn1, c_btn2 = st.columns([1, 1])

    # Validación anti-duplicados del cambio de turno: el médico de contraparte
    # no puede quedar repetido en el sábado de origen del arrastre.
    swap_conflicto = False
    if accion_sel == "Cambio de turno" and swap_peer and source_date:
        if isinstance(df_s, pd.DataFrame) and not df_s.empty and 'Date' in df_s.columns and 'Supernumerary' in df_s.columns:
            swap_peer_n = dp.normalize_name_no_accents(swap_peer)
            for raw_d, raw_sup in zip(df_s['Date'].tolist(), df_s['Supernumerary'].tolist()):
                if dp._normalize_to_date(raw_d) == source_date and dp.normalize_name_no_accents(raw_sup) == swap_peer_n:
                    swap_conflicto = True
                    st.error(
                        f"No se puede realizar el cambio: **{swap_peer}** ya tiene un turno el {source_str}. "
                        "No se pueden duplicar nombres en un mismo sábado.",
                        icon=":material/error:",
                    )
                    break

    btn_disabled = bool(misma_secuencia or ya_trabaja_destino or swap_conflicto or (accion_sel == "Cambio de turno" and not swap_peer))
    with c_btn1:
        if st.button("Confirmar", type="primary", use_container_width=True, key="btn_confirmar_drag_drop", disabled=btn_disabled):
            try:
                sheet_orig = payload.get('sheet') or f"SABADOS {source_date.year}"
                sheet_dest = f"SABADOS {target_date.year}"
                row_orig = int(payload.get('row', 0))
                col_orig = int(payload.get('col', 0))

                mods = []

                if accion_sel == "Cambio de turno":
                    peer_row, peer_col, peer_sheet = 0, 0, sheet_dest
                    doc_norm_dd = dp.normalize_name_no_accents(doctor_name)
                    swap_peer_norm = dp.normalize_name_no_accents(swap_peer)

                    df_upd = df_s.copy()
                    if not df_upd.empty and 'Date' in df_upd.columns and 'Supernumerary' in df_upd.columns:
                        norm_dates = [dp._normalize_to_date(d) for d in df_upd['Date'].tolist()]
                        norm_sups = [dp.normalize_name_no_accents(s) for s in df_upd['Supernumerary'].tolist()]
                        orig_idx_hit = None
                        dest_idx_hit = None
                        for idx_r, (d_r, s_r) in zip(df_upd.index, zip(norm_dates, norm_sups)):
                            if d_r == source_date and s_r == doc_norm_dd:
                                orig_idx_hit = idx_r
                            elif d_r == target_date and s_r == swap_peer_norm:
                                dest_idx_hit = idx_r

                        if dest_idx_hit is not None:
                            peer_row = int(df_upd.at[dest_idx_hit, 'Excel_Row'] or 0)
                            peer_col = int(df_upd.at[dest_idx_hit, 'Excel_Col'] or 0)
                            peer_sheet = str(df_upd.at[dest_idx_hit, 'Sheet'] or sheet_dest)
                            df_upd.at[dest_idx_hit, 'Supernumerary'] = doctor_name
                            df_upd.at[dest_idx_hit, 'Classification'] = f"Cambio de turno con {doctor_name}"
                            df_upd.at[dest_idx_hit, 'Observation'] = obs_val.strip()

                        if orig_idx_hit is not None:
                            df_upd.at[orig_idx_hit, 'Supernumerary'] = swap_peer
                            df_upd.at[orig_idx_hit, 'Classification'] = f"Cambio de turno con {swap_peer}"
                            df_upd.at[orig_idx_hit, 'Observation'] = obs_val.strip()

                    mods.append({
                        'sheet': sheet_orig,
                        'date': source_date,
                        'original_name': doctor_name,
                        'new_name': swap_peer,
                        'row': row_orig,
                        'col': col_orig,
                        'type': 'REEMPLAZAR',
                        'observaciones': obs_val.strip(),
                        'clasificacion': f"Cambio de turno con {swap_peer}"
                    })
                    mods.append({
                        'sheet': peer_sheet,
                        'date': target_date,
                        'original_name': swap_peer,
                        'new_name': doctor_name,
                        'row': peer_row,
                        'col': peer_col,
                        'type': 'REEMPLAZAR',
                        'observaciones': obs_val.strip(),
                        'clasificacion': f"Cambio de turno con {doctor_name}"
                    })

                    dp.enqueue_modifications_async(excel_path, mods)
                    st.session_state.shifts_df = df_upd

                    st.session_state["show_swap_success_alert"] = True
                    st.session_state["swap_doc_1"] = doctor_name
                    st.session_state["swap_doc_2"] = swap_peer
                    st.session_state["swap_alert_counter"] = st.session_state.get("swap_alert_counter", 0) + 1

                elif accion_sel == "Compensación de turno":
                    mods.append({
                        'sheet': sheet_dest,
                        'date': target_date,
                        'original_name': '',
                        'new_name': doctor_name,
                        'row': 0,
                        'col': 0,
                        'type': 'AGREGAR',
                        'observaciones': obs_val.strip(),
                        'clasificacion': 'Compensación / Pago de turno'
                    })

                    dp.enqueue_modifications_async(excel_path, mods)

                    df_upd = df_s.copy()
                    new_row = pd.DataFrame([{
                        'Sheet': sheet_dest,
                        'Month_Header': dp.MONTH_NAMES_SP.get(target_date.month, 'EXTRA'),
                        'Date': target_date,
                        'Year': target_date.year,
                        'Month': target_date.month,
                        'Supernumerary': doctor_name,
                        'Excel_Row': 0,
                        'Excel_Col': 0,
                        'Header_Row': 0,
                        'Observation': obs_val.strip(),
                        'Classification': 'Compensación / Pago de turno'
                    }])
                    st.session_state.shifts_df = pd.concat([df_upd, new_row], ignore_index=True)
                    st.session_state.last_action = {
                        'action': 'AGREGAR',
                        'excel_path': excel_path,
                        'sheet': sheet_dest,
                        'date': target_date,
                        'doc': doctor_name,
                        'obs': obs_val.strip(),
                        'clasificacion': 'Compensación / Pago de turno',
                        'added_items': [{
                            'sheet': sheet_dest,
                            'date': target_date,
                            'doc': doctor_name,
                            'obs': obs_val.strip(),
                            'clasificacion': 'Compensación / Pago de turno',
                        }],
                        'deleted_items': [],
                    }

                    st.session_state["show_edit_success_alert"] = True
                    st.session_state["edited_doc_name"] = f"{doctor_name} (Compensación)"
                    st.session_state["edit_alert_counter"] = st.session_state.get("edit_alert_counter", 0) + 1

                else:
                    mods_seq, df_upd, resumen_seq = dp.planificar_replicacion_secuencia(
                        df_shifts=df_s,
                        doctor_name=doctor_name,
                        target_date=target_date,
                        target_sheet=sheet_dest,
                        observation=obs_val,
                        clasificacion='Secuencia Normal',
                        weeks_horizon=52,
                        include_target=True,
                        remove_source_sequence_date=source_date,
                    )

                    compact_mods = resumen_seq.get('compact_mods', mods_seq)
                    if compact_mods:
                        dp.enqueue_modifications_async(excel_path, compact_mods)
                    st.session_state.shifts_df = df_upd

                    st.session_state.last_action = {
                        'action': 'CAMBIO_SECUENCIA',
                        'excel_path': excel_path,
                        'sheet': sheet_dest,
                        'date': target_date,
                        'doc': doctor_name,
                        'obs': obs_val.strip(),
                        'clasificacion': 'Secuencia Normal',
                        'added_items': resumen_seq.get('added_items', []),
                        'deleted_items': resumen_seq.get('removed_items', []),
                    }

                    st.session_state["show_edit_success_alert"] = True
                    st.session_state["edited_doc_name"] = f"{doctor_name} (Secuencia)"
                    st.session_state["edit_alert_counter"] = st.session_state.get("edit_alert_counter", 0) + 1

                st.session_state["active_drag_drop_payload"] = None
                st.rerun()
            except Exception as e:
                st.error(f"Error al aplicar la acción: {e}")

    with c_btn2:
        if st.button("Cancelar", type="secondary", use_container_width=True, key="btn_cancelar_drag_drop"):
            st.session_state["active_drag_drop_payload"] = None
            st.rerun()


def ejecutar_remocion_turno(rem_info, scope="SOLO_ESTE", load_app_data_func=None):
    """
    Ejecuta la remoción de turno(s) para un médico.
    Soporta dos alcances (scope):
      - 'SOLO_ESTE': Remueve únicamente la asignación del sábado seleccionado.
      - 'DE_AQUI_EN_ADELANTE': Remueve la asignación del sábado seleccionado y todas las futuras.
    Persiste los cambios en SharePoint (o Excel), registra en last_action para deshacer y actualiza memoria de inmediato.
    """
    excel_path = st.session_state.get('excel_path', '')
    sat_date = rem_info.get('sat_date')
    name = rem_info.get('name', 'Médico')
    clasif_actual = rem_info.get('clasif_actual', 'Secuencia Normal')
    obs_actual = rem_info.get('obs_actual', '')
    row_excel = rem_info.get('row_excel', 0)
    col_excel = rem_info.get('col_excel', 0)
    sheet_excel = rem_info.get('sheet_excel', '')

    if isinstance(sat_date, str):
        date_check = pd.to_datetime(sat_date).date()
    elif isinstance(sat_date, datetime.datetime):
        date_check = sat_date.date()
    else:
        date_check = sat_date

    df_s = st.session_state.get('shifts_df', pd.DataFrame())
    if df_s.empty:
        st.session_state.last_error = "No hay datos de turnos cargados."
        st.rerun()
        return

    name_clean = str(name).strip().upper()
    df_s_supers = df_s['Supernumerary'].astype(str).str.strip().str.upper()
    df_s_dates = pd.to_datetime(df_s['Date'], errors='coerce').dt.date

    if scope == "DE_AQUI_EN_ADELANTE":
        shifts_to_delete = df_s[
            (df_s_supers == name_clean) &
            (df_s_dates >= date_check)
        ]
    else:  # SOLO_ESTE
        if row_excel > 0 and col_excel > 0:
            shifts_to_delete = df_s[
                (df_s['Sheet'] == sheet_excel) &
                (df_s['Excel_Row'] == row_excel) &
                (df_s['Excel_Col'] == col_excel) &
                (df_s_dates == date_check)
            ]
        else:
            shifts_to_delete = pd.DataFrame()

        # Fallback 1: sheet + fecha + médico
        if shifts_to_delete.empty:
            shifts_to_delete = df_s[
                (df_s['Sheet'] == sheet_excel) &
                (df_s_dates == date_check) &
                (df_s_supers == name_clean)
            ]

        # Fallback 2: fecha + médico
        if shifts_to_delete.empty:
            shifts_to_delete = df_s[
                (df_s_dates == date_check) &
                (df_s_supers == name_clean)
            ]

    # Si no hubo coincidencia en el DataFrame en memoria, construimos delta con los datos recibidos
    if shifts_to_delete.empty:
        mods_list = [{
            'sheet': sheet_excel,
            'date': sat_date,
            'original_name': name,
            'new_name': '',
            'row': int(row_excel),
            'col': int(col_excel),
            'type': 'ELIMINAR',
            'observaciones': '',
            'clasificacion': clasif_actual
        }]
        dp.enqueue_modifications_async(excel_path, mods_list)
        st.session_state.last_action = {
            'action': 'ELIMINAR_SIMPLE',
            'excel_path': excel_path,
            'sheet': sheet_excel,
            'row': row_excel,
            'col': col_excel,
            'date': sat_date,
            'doc': name,
            'obs': obs_actual,
            'clasificacion': clasif_actual,
            'deleted_items': [{
                'sheet': sheet_excel,
                'date': sat_date,
                'doc': name,
                'obs': obs_actual,
                'clasificacion': clasif_actual
            }]
        }
        st.session_state["show_delete_success_alert"] = True
        st.session_state["deleted_doc_name"] = name
        st.session_state["delete_alert_counter"] = st.session_state.get("delete_alert_counter", 0) + 1
        st.rerun()
        return

    mods_list = []
    deleted_items_log = []
    is_future_scope = (scope == "DE_AQUI_EN_ADELANTE")

    del_sh_l = shifts_to_delete['Sheet'].tolist()
    del_dt_l = shifts_to_delete['Date'].tolist()
    del_sup_l = shifts_to_delete['Supernumerary'].tolist()
    del_rw_l = shifts_to_delete['Excel_Row'].tolist()
    del_cl_l = shifts_to_delete['Excel_Col'].tolist()
    del_ob_l = shifts_to_delete['Observation'].tolist() if 'Observation' in shifts_to_delete.columns else [''] * len(del_sh_l)
    del_cf_l = shifts_to_delete['Classification'].tolist() if 'Classification' in shifts_to_delete.columns else ['Secuencia Normal'] * len(del_sh_l)

    for d_sh, d_dt, d_sup, d_rw, d_cl, d_ob, d_cf in zip(
        del_sh_l, del_dt_l, del_sup_l, del_rw_l, del_cl_l, del_ob_l, del_cf_l
    ):
        row_clasif = d_cf or 'Secuencia Normal'
        r_name = str(d_sup or name).strip().upper()
        deleted_items_log.append({
            'sheet': d_sh,
            'date': d_dt,
            'doc': d_sup,
            'obs': '' if pd.isna(d_ob) else str(d_ob),
            'clasificacion': row_clasif
        })

        if not is_future_scope:
            if "Cambio de turno con" in str(row_clasif):
                cp_norm = dp.normalize_name_no_accents(str(row_clasif).replace("Cambio de turno con ", ""))
                r_norm = dp.normalize_name_no_accents(r_name)
                for c_sh, c_dt, c_sup, c_rw, c_cl, c_ob, c_cf in zip(
                    df_s['Sheet'].tolist(), df_s['Date'].tolist(), df_s['Supernumerary'].tolist(),
                    df_s['Excel_Row'].tolist(), df_s['Excel_Col'].tolist(),
                    df_s['Observation'].tolist(), df_s['Classification'].tolist()
                ):
                    if dp.normalize_name_no_accents(c_sup) == cp_norm and r_norm in dp.normalize_name_no_accents(c_cf):
                        mods_list.append({
                            'sheet': c_sh,
                            'date': c_dt,
                            'original_name': c_sup,
                            'new_name': c_sup,
                            'row': int(c_rw or 0),
                            'col': int(c_cl or 0),
                            'type': 'REEMPLAZAR',
                            'observaciones': '' if pd.isna(c_ob) else str(c_ob),
                            'clasificacion': 'Secuencia Normal'
                        })

            mods_list.append({
                'sheet': d_sh,
                'date': d_dt,
                'original_name': d_sup,
                'new_name': '',
                'row': int(d_rw or 0),
                'col': int(d_cl or 0),
                'type': 'ELIMINAR',
                'observaciones': '',
                'clasificacion': row_clasif
            })

    if is_future_scope:
        mods_list = [{
            'sheet': sheet_excel or f"SABADOS {date_check.year}",
            'date': date_check,
            'original_name': name_clean,
            'new_name': '',
            'row': 0,
            'col': 0,
            'type': 'ELIMINAR_SEQ',
            'observaciones': '',
            'clasificacion': 'Secuencia Normal'
        }]

    if mods_list:
        dp.enqueue_modifications_async(excel_path, mods_list)

    # Registro de última acción para Deshacer
    st.session_state.last_action = {
        'action': 'ELIMINAR_LOTE' if scope == "DE_AQUI_EN_ADELANTE" else 'ELIMINAR_SIMPLE',
        'excel_path': excel_path,
        'sheet': sheet_excel,
        'row': row_excel,
        'col': col_excel,
        'date': sat_date,
        'doc': name,
        'obs': obs_actual,
        'clasificacion': clasif_actual,
        'deleted_items': deleted_items_log
    }

    # Actualización en memoria optimista
    try:
        df_upd = st.session_state.shifts_df.copy()
        to_del_indices = list(shifts_to_delete.index)

        for item in deleted_items_log:
            if "Cambio de turno con" in str(item.get('clasificacion', '')):
                cp_name = dp.normalize_name_no_accents(str(item.get('clasificacion', '')).replace("Cambio de turno con ", ""))
                item_doc_n = dp.normalize_name_no_accents(item.get('doc', ''))
                mask_cp = (
                    (df_upd['Supernumerary'].map(dp.normalize_name_no_accents) == cp_name) &
                    (df_upd['Classification'].map(dp.normalize_name_no_accents).str.contains(item_doc_n, na=False, regex=False))
                )
                df_upd.loc[mask_cp, 'Classification'] = 'Secuencia Normal'

        st.session_state.shifts_df = df_upd.drop(index=to_del_indices).reset_index(drop=True)
    except Exception as e_mem:
        print("Aviso actualizando memoria tras remoción:", e_mem)

    cant_str = f" ({len(shifts_to_delete)} turnos)" if scope == "DE_AQUI_EN_ADELANTE" and len(shifts_to_delete) > 1 else ""
    st.session_state["show_delete_success_alert"] = True
    st.session_state["deleted_doc_name"] = f"{name}{cant_str}"
    st.session_state["delete_alert_counter"] = st.session_state.get("delete_alert_counter", 0) + 1
    st.rerun()


@st.dialog("Eliminar Turno")
def show_remover_turno_dialog(rem_info, load_app_data_func=None):
    """
    Diálogo modal de confirmación al pulsar 'Eliminar'.
    Ofrece selección elegible (radio cards) entre:
      1. 'Solo este turno': elimina únicamente el sábado actual.
      2. 'De aquí en adelante': elimina este sábado y todas las secuencias futuras del médico.
    Controles:
      - X en la esquina superior derecha para salir del panel sin cambios.
      - Un solo botón 'Eliminar' al pie del modal para ejecutar la acción elegida.
    """
    if not st.session_state.get("is_admin", False):
        st.error("Acceso denegado: Se requieren permisos de administrador.")
        st.stop()

    if not rem_info or not isinstance(rem_info, dict):
        st.rerun()
        return

    name = rem_info.get('name', 'Médico')
    sat_date = rem_info.get('sat_date')
    clasif_actual = rem_info.get('clasif_actual', 'Secuencia Normal')
    date_check = dp._normalize_to_date(sat_date)

    MESES = ['Enero', 'Febrero', 'Marzo', 'Abril', 'Mayo', 'Junio', 'Julio', 'Agosto', 'Septiembre', 'Octubre', 'Noviembre', 'Diciembre']
    fecha_str = f"{date_check.day:02d} de {MESES[date_check.month-1]} de {date_check.year}" if date_check else str(sat_date)
    fecha_corta = date_check.strftime('%d/%m/%Y') if date_check else str(sat_date)

    df_s = st.session_state.get('shifts_df', pd.DataFrame())
    name_clean = dp.normalize_name_no_accents(name)
    num_futuros = 0
    if isinstance(df_s, pd.DataFrame) and not df_s.empty and date_check and 'Date' in df_s.columns and 'Supernumerary' in df_s.columns:
        for raw_d, raw_sup in zip(df_s['Date'].tolist(), df_s['Supernumerary'].tolist()):
            if dp.normalize_name_no_accents(raw_sup) == name_clean:
                d_row = dp._normalize_to_date(raw_d)
                if d_row is not None and d_row >= date_check:
                    num_futuros += 1
    num_posteriores = max(0, num_futuros - 1)

    texto_futuros = (
        f"Desprograma a este médico eliminando este sábado y los {num_futuros} turnos programados ({num_posteriores} posteriores) de su secuencia hacia adelante."
        if num_futuros > 1
        else f"Desprograma a este médico eliminando este sábado (1 turno programado de su secuencia)."
    )

    opciones = ["Solo este turno", "De aquí en adelante"]
    captions = [
        f"Elimina únicamente la asignación del sábado {fecha_corta}. Sus demás turnos programados se conservan intactos.",
        texto_futuros
    ]

    with st.container():
        st.markdown(f"""
        <div style="background: #f8fafc; border: 1px solid #e2e8f0; border-radius: 12px; padding: 12px 16px; margin-bottom: 14px;">
            <div style="font-size: 0.72rem; color: #dc2626; font-weight: 700; text-transform: uppercase; letter-spacing: 0.6px;">Confirmación de remoción</div>
            <div style="font-size: 1.15rem; color: #17243D; font-weight: 800; font-family: Outfit, sans-serif; margin-top: 2px; margin-bottom: 4px;">{name}</div>
            <div style="display: flex; align-items: center; gap: 8px; font-size: 0.85rem; color: #475569; font-weight: 500;">
                <span>{fecha_str}</span>
                <span>•</span>
                <span style="background: #ffffff; border: 1px solid #cbd5e1; border-radius: 6px; padding: 1px 8px; font-weight: 600; color: #1e293b; font-size: 0.78rem;">{clasif_actual}</span>
            </div>
        </div>
        """, unsafe_allow_html=True)

        st.markdown(
            "<p style='font-size: 0.90rem; color: #334155; margin-bottom: 0.6rem; font-weight: 500;'>"
            "Seleccione el alcance para remover el turno:"
            "</p>",
            unsafe_allow_html=True
        )

        alcance_sel = st.radio(
            "Alcance de remoción",
            options=opciones,
            captions=captions,
            index=0,
            key="radio_rem_alcance",
            horizontal=True,
            label_visibility="collapsed"
        )

        st.markdown("<div style='margin-top: 1rem;'></div>", unsafe_allow_html=True)
        if st.button("Eliminar", key="btn_confirmar_eliminar_turno", type="primary", use_container_width=True, icon=":material/delete_outline:"):
            scope = "SOLO_ESTE" if alcance_sel == "Solo este turno" else "DE_AQUI_EN_ADELANTE"
            ejecutar_remocion_turno(rem_info, scope, load_app_data_func)


