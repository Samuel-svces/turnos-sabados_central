"""
cuadricula_turnos.py
--------------------
Componente de interfaz para la renderización de la cuadrícula de sábados.
Soporta:
  - Modo Administrador: Navegación de semanas, edición interactiva de turnos por modal,
    filtrado y ordenamiento por columna, adición de médicos y duplicación de programación anterior.
  - Modo Público: Visualización limpia de sólo lectura, filtrado por clasificación,
    filtrado/orden por columna, indicadores de observación y tooltips detallados.
"""

import streamlit as st
import pandas as pd
import datetime
from modulos import procesador_datos as dp
from componentes import dialogos


# ---------------------------------------------------------------------------
# Filtro y orden por columna (estilo Excel)
# ---------------------------------------------------------------------------
ORDEN_ETIQUETAS = {"natural": "Natural", "asc": "A → Z", "desc": "Z → A"}
ORDEN_VALORES = {v: k for k, v in ORDEN_ETIQUETAS.items()}


def _init_estado_columnas():
    """Inicializa el estado compartido de orden, filtro y panel por sábado."""
    if 'column_sorts' not in st.session_state:
        st.session_state.column_sorts = {}
    if 'column_filters' not in st.session_state:
        st.session_state.column_filters = {}
    if 'column_panels' not in st.session_state:
        st.session_state.column_panels = {}


def _nombres_unicos(df_dia: pd.DataFrame) -> list:
    """Nombres únicos y válidos de un sábado ordenados alfabéticamente de la A a la Z."""
    if df_dia is None or df_dia.empty or 'Supernumerary' not in df_dia.columns:
        return []
    unicos = [n for n in dict.fromkeys(df_dia['Supernumerary'].tolist()) if isinstance(n, str) and n.strip()]
    return sorted(unicos, key=dp.normalize_name_no_accents)


def _seleccion_actual(sat_date, nombres: list) -> set:
    """Nombres visibles según el filtro guardado (None = todos)."""
    seleccion = st.session_state.column_filters.get(sat_date)
    if seleccion is None:
        return set(nombres)
    return set(seleccion) & set(nombres)


def _aplicar_filtro_orden(df_dia: pd.DataFrame, sat_date) -> pd.DataFrame:
    """Aplica el filtro por nombre y el orden guardados para una columna (A → Z por defecto)."""
    if df_dia is None or df_dia.empty:
        return df_dia

    nombres = _nombres_unicos(df_dia)
    visibles = _seleccion_actual(sat_date, nombres)
    if visibles != set(nombres):
        df_dia = df_dia[df_dia['Supernumerary'].isin(visibles)]

    orden = st.session_state.column_sorts.get(sat_date, "asc")
    if orden == "asc":
        df_dia = df_dia.assign(_orden=df_dia['Supernumerary'].map(dp.normalize_name_no_accents)).sort_values(by='_orden').drop(columns='_orden')
    elif orden == "desc":
        df_dia = df_dia.assign(_orden=df_dia['Supernumerary'].map(dp.normalize_name_no_accents)).sort_values(by='_orden', ascending=False).drop(columns='_orden')
    return df_dia


def _clave_checkbox(sat_date, prefijo: str, indice: int) -> str:
    return f"filtro_chk_{sat_date}_{prefijo}_{indice}"


def _render_menu_excel(sat_date, nombres: list, prefijo: str, pop_key: str):
    """Renderiza el menú emergente flotante con funciones idénticas a Microsoft Excel."""
    txt_key = f"filtro_txt_{sat_date}_{prefijo}"
    if txt_key not in st.session_state:
        st.session_state[txt_key] = ""

    # Callbacks pre-ejecución para evitar StreamlitAPIException al modificar session_state
    def _cb_ord_asc():
        st.session_state.column_sorts[sat_date] = "asc"
        st.session_state[pop_key] = False

    def _cb_ord_desc():
        st.session_state.column_sorts[sat_date] = "desc"
        st.session_state[pop_key] = False

    def _cb_borrar_filtro():
        st.session_state.column_filters[sat_date] = None
        st.session_state.column_sorts[sat_date] = "asc"
        st.session_state[txt_key] = ""
        for idx in range(len(nombres)):
            st.session_state[_clave_checkbox(sat_date, prefijo, idx)] = True
        st.session_state[pop_key] = False

    def _cb_aplicar():
        consulta = dp.normalize_name_no_accents(st.session_state.get(txt_key, "")).upper().strip()
        terminos = [t for t in consulta.split() if t]

        idx_by_name = {n: idx for idx, n in enumerate(nombres)}
        if terminos:
            # Si hay búsqueda activa en el campo de texto (ej. "estefa"):
            # solo se consideran como candidatos los que contengan todos los términos buscados
            candidatos = [
                n for n in nombres
                if all(t in dp.normalize_name_no_accents(n).upper() for t in terminos)
            ]
            marcados = [
                n for n in candidatos
                if st.session_state.get(_clave_checkbox(sat_date, prefijo, idx_by_name[n]), False)
            ]
        else:
            marcados = [
                n for idx, n in enumerate(nombres)
                if st.session_state.get(_clave_checkbox(sat_date, prefijo, idx), False)
            ]

        if not marcados:
            st.session_state[pop_key] = False
            return
        elif not terminos and set(marcados) >= set(nombres):
            st.session_state.column_filters[sat_date] = None
            for idx, n in enumerate(nombres):
                st.session_state[_clave_checkbox(sat_date, prefijo, idx)] = True
        else:
            st.session_state.column_filters[sat_date] = marcados
            for idx, n in enumerate(nombres):
                st.session_state[_clave_checkbox(sat_date, prefijo, idx)] = (n in marcados)

        st.session_state[txt_key] = ""
        st.session_state[pop_key] = False

    # 1. Acciones superiores de ordenamiento estilo Excel
    st.markdown("<div class='excel-menu-btn'>", unsafe_allow_html=True)
    st.button(
        "Ordenar de A a la Z",
        key=f"btn_ord_asc_{sat_date}_{prefijo}",
        icon=":material/arrow_downward:",
        use_container_width=True,
        on_click=_cb_ord_asc
    )

    st.button(
        "Ordenar de Z a la A",
        key=f"btn_ord_desc_{sat_date}_{prefijo}",
        icon=":material/arrow_upward:",
        use_container_width=True,
        on_click=_cb_ord_desc
    )

    orden_actual = st.session_state.column_sorts.get(sat_date, "asc")
    filtro_actual = st.session_state.column_filters.get(sat_date)
    tiene_filtro = (orden_actual != "asc") or (filtro_actual is not None)

    etiqueta_borrar = f"Borrar filtro de '{sat_date.day} {dp.MONTH_NAMES_SP[sat_date.month]}'"
    st.button(
        etiqueta_borrar,
        key=f"btn_borrar_filtro_{sat_date}_{prefijo}",
        icon=":material/filter_alt_off:",
        use_container_width=True,
        disabled=not tiene_filtro,
        on_click=_cb_borrar_filtro
    )
    st.markdown("</div>", unsafe_allow_html=True)

    st.markdown("<hr class='excel-menu-divider' />", unsafe_allow_html=True)

    # Formulario atómico para selección de filtros sin recarga por cada casilla (evita lentitud extrema)
    with st.form(key=f"form_filtro_{sat_date}_{prefijo}", border=False):
        # 2. Buscador interactivo de texto
        consulta = st.text_input(
            "Buscar",
            key=txt_key,
            placeholder="Buscar...",
            label_visibility="collapsed",
        )
        consulta_norm = dp.normalize_name_no_accents(consulta or "").upper().strip()

        # 3. Checkbox Seleccionar todo
        visibles_guardados = _seleccion_actual(sat_date, nombres)

        # Inicializar estado de checkboxes individuales si aún no existen
        for idx, nombre in enumerate(nombres):
            chk_key = _clave_checkbox(sat_date, prefijo, idx)
            if chk_key not in st.session_state:
                st.session_state[chk_key] = (nombre in visibles_guardados)

        chk_all_key = f"filtro_chk_all_{sat_date}_{prefijo}"
        todos_marcados = all(st.session_state.get(_clave_checkbox(sat_date, prefijo, idx), False) for idx in range(len(nombres))) if nombres else False

        st.checkbox(
            "(Seleccionar todo)",
            value=todos_marcados,
            key=chk_all_key,
        )
        st.markdown("<hr class='excel-menu-divider' style='margin: 0.2rem 0 !important;' />", unsafe_allow_html=True)

        # 4. Lista con scroll de casillas individuales
        if not nombres:
            st.caption("Sin médicos programados.")
        else:
            alto_lista = min(170, max(36, 22 * len(nombres)))
            with st.container(height=alto_lista, border=False):
                for idx, nombre in enumerate(nombres):
                    chk_k = _clave_checkbox(sat_date, prefijo, idx)
                    st.checkbox(nombre, key=chk_k)

        st.markdown("<hr class='excel-menu-divider' />", unsafe_allow_html=True)

        # 5. Botón Aplicar (procesamiento en lote único al confirmar)
        st.markdown("<div class='excel-apply-btn'>", unsafe_allow_html=True)
        ningun_marcado = (len(visibles_guardados) == 0)
        st.form_submit_button(
            "Aplicar",
            key=f"btn_aplicar_{sat_date}_{prefijo}",
            use_container_width=True,
            type="primary",
            disabled=ningun_marcado,
            on_click=_cb_aplicar
        )
        cols_card.markdown("</div>", unsafe_allow_html=True)


def _render_encabezado_columna(sat_date, total: int, visibles: int, es_festivo: bool, prefijo: str, nombres: list):
    """Encabezado de fecha con menú flotante tipo Excel (solo en modo administrador)."""
    texto = f"{sat_date.day} {dp.MONTH_NAMES_SP[sat_date.month]} {sat_date.year}"
    etiqueta_medicos = "Médico" if total == 1 else "Médicos"
    if visibles != total:
        texto += f" ({visibles}/{total} {etiqueta_medicos})"
    else:
        texto += f" ({total} {etiqueta_medicos})"
    if es_festivo:
        texto += " (FESTIVO)"

    orden = st.session_state.column_sorts.get(sat_date, "asc")
    if orden == "asc":
        texto += " ▲"
    elif orden == "desc":
        texto += " ▼"

    st.markdown("<div class='date-header-marker admin-filter-header-marker'></div>", unsafe_allow_html=True)
    pop_key = f"popover_filtro_{sat_date}_{prefijo}"

    def _sync_draft_on_popover_open():
        if st.session_state.get(pop_key):
            visibles_reales = _seleccion_actual(sat_date, nombres)
            for idx, nombre in enumerate(nombres):
                st.session_state[_clave_checkbox(sat_date, prefijo, idx)] = (nombre in visibles_reales)
            chk_all_key = f"filtro_chk_all_{sat_date}_{prefijo}"
            st.session_state[chk_all_key] = (set(visibles_reales) >= set(nombres)) if nombres else True
            txt_key = f"filtro_txt_{sat_date}_{prefijo}"
            st.session_state[txt_key] = ""

    with st.popover(texto, use_container_width=True, key=pop_key, on_change=_sync_draft_on_popover_open) as pop_filtro:
        if pop_filtro.open:
            _render_menu_excel(sat_date, nombres, prefijo, pop_key)


def _guardar_edicion_rapida(sat_date, name, nueva_clasif, nueva_obs, clasif_actual, obs_actual, row_excel, col_excel, sheet_excel, swap_target_pop=None):
    """Guarda modificaciones de clasificación y observación directamente desde el panel adyacente."""
    excel_path = st.session_state.excel_path
    mods_list = []

    # 0. Validación anti-duplicados: un médico nunca puede quedar dos veces
    # en el mismo sábado por un cambio de turno.
    if nueva_clasif == "Cambio de turno" and swap_target_pop:
        df_s = st.session_state.get('shifts_df', pd.DataFrame())
        if not df_s.empty and 'Date' in df_s.columns and 'Supernumerary' in df_s.columns:
            fechas_norm = df_s['Date'].apply(dp._normalize_to_date)
            nombres_norm = df_s['Supernumerary'].astype(str).apply(dp.normalize_name_no_accents)
            swap_date_norm = dp._normalize_to_date(swap_target_pop.get('date'))
            nombre_llega = dp.normalize_name_no_accents(str(swap_target_pop.get('doctor', '')))
            nombre_sale = dp.normalize_name_no_accents(str(name))
            en_sabado_actual = set(nombres_norm[fechas_norm == sat_date].tolist())
            en_sabado_swap = set(nombres_norm[fechas_norm == swap_date_norm].tolist()) if swap_date_norm else set()
            if nombre_llega and nombre_llega in en_sabado_actual:
                st.error(
                    f"No se puede guardar: **{swap_target_pop.get('doctor')}** ya tiene turno el {sat_date.strftime('%d/%m/%Y')}. "
                    "No se permiten nombres duplicados en un mismo sábado.",
                    icon=":material/error:",
                )
                return
            if nombre_sale in en_sabado_swap:
                st.error(
                    f"No se puede guardar: **{name}** ya tiene turno en el sábado de destino "
                    f"({swap_date_norm.strftime('%d/%m/%Y') if swap_date_norm else ''}). No se permiten nombres duplicados.",
                    icon=":material/error:",
                )
                return

    # 1. Si antes era cambio de turno y la clasificación cambió, restaurar contraparte
    df_s = st.session_state.shifts_df
    if "Cambio de turno con" in str(clasif_actual) and nueva_clasif != clasif_actual:
        counterpart = str(clasif_actual).replace("Cambio de turno con ", "").strip().upper()
        cp_match = df_s[
            (df_s['Supernumerary'].astype(str).str.strip().str.upper() == counterpart) &
            (df_s['Classification'].str.contains(name, na=False))
        ]
        for _, cp_r in cp_match.iterrows():
            mods_list.append({
                'sheet': cp_r['Sheet'],
                'date': cp_r['Date'],
                'original_name': cp_r['Supernumerary'],
                'new_name': cp_r['Supernumerary'],
                'row': int(cp_r['Excel_Row']),
                'col': int(cp_r['Excel_Col']),
                'type': 'REEMPLAZAR',
                'observaciones': cp_r.get('Observation', ''),
                'clasificacion': 'Secuencia Normal'
            })

    # 2. Registrar modificación del turno
    if nueva_clasif == "Cambio de turno" and swap_target_pop:
        mods_list.append({
            'sheet': sheet_excel,
            'date': sat_date,
            'original_name': name,
            'new_name': swap_target_pop['doctor'],
            'row': row_excel,
            'col': col_excel,
            'type': 'REEMPLAZAR',
            'observaciones': nueva_obs.strip(),
            'clasificacion': f"Cambio de turno con {swap_target_pop['doctor']}"
        })
        mods_list.append({
            'sheet': swap_target_pop['sheet'],
            'date': swap_target_pop['date'],
            'original_name': swap_target_pop['doctor'],
            'new_name': name,
            'row': swap_target_pop['row'],
            'col': swap_target_pop['col'],
            'type': 'REEMPLAZAR',
            'observaciones': nueva_obs.strip(),
            'clasificacion': f"Cambio de turno con {name}"
        })
    else:
        mods_list.append({
            'sheet': sheet_excel,
            'date': sat_date,
            'original_name': name,
            'new_name': name,
            'row': row_excel,
            'col': col_excel,
            'type': 'REEMPLAZAR',
            'observaciones': nueva_obs.strip(),
            'clasificacion': nueva_clasif
        })

    # 3. Actualización optimista instantánea en memoria y replicación si aplica Secuencia Normal
    added_seq_items = []
    removed_seq_items = []
    df_upd = st.session_state.shifts_df.copy()
    try:
        date_check = sat_date if isinstance(sat_date, datetime.date) else pd.to_datetime(sat_date).date()
        df_dates = pd.to_datetime(df_upd['Date'], errors='coerce').dt.date

        if nueva_clasif == "Cambio de turno" and swap_target_pop:
            mask_orig = (
                (df_upd['Sheet'] == sheet_excel) &
                (df_upd['Excel_Row'] == row_excel) &
                (df_upd['Excel_Col'] == col_excel) &
                (df_dates == date_check)
            ) if row_excel > 0 and col_excel > 0 else (
                (df_upd['Sheet'] == sheet_excel) &
                (df_dates == date_check) &
                (df_upd['Supernumerary'].astype(str).str.strip().str.upper() == str(name).strip().upper())
            )
            df_upd.loc[mask_orig, 'Supernumerary'] = str(swap_target_pop['doctor']).strip().upper()
            df_upd.loc[mask_orig, 'Observation'] = nueva_obs.strip()
            df_upd.loc[mask_orig, 'Classification'] = f"Cambio de turno con {swap_target_pop['doctor']}"

            sw_date = swap_target_pop['date']
            sw_date = sw_date if isinstance(sw_date, datetime.date) else pd.to_datetime(sw_date).date()
            mask_dest = (
                (df_upd['Sheet'] == swap_target_pop['sheet']) &
                (df_upd['Excel_Row'] == swap_target_pop['row']) &
                (df_upd['Excel_Col'] == swap_target_pop['col']) &
                (df_dates == sw_date)
            ) if swap_target_pop['row'] > 0 and swap_target_pop['col'] > 0 else (
                (df_upd['Sheet'] == swap_target_pop['sheet']) &
                (df_dates == sw_date) &
                (df_upd['Supernumerary'].astype(str).str.strip().str.upper() == str(swap_target_pop['doctor']).strip().upper())
            )
            df_upd.loc[mask_dest, 'Supernumerary'] = str(name).strip().upper()
            df_upd.loc[mask_dest, 'Observation'] = nueva_obs.strip()
            df_upd.loc[mask_dest, 'Classification'] = f"Cambio de turno con {name}"
        else:
            mask = (
                (df_upd['Sheet'] == sheet_excel) &
                (df_upd['Excel_Row'] == row_excel) &
                (df_upd['Excel_Col'] == col_excel) &
                (df_dates == date_check)
            ) if row_excel > 0 and col_excel > 0 else (
                (df_upd['Sheet'] == sheet_excel) &
                (df_dates == date_check) &
                (df_upd['Supernumerary'].astype(str).str.strip().str.upper() == str(name).strip().upper())
            )
            if "Cambio de turno con" in str(clasif_actual) and nueva_clasif != clasif_actual:
                counterpart = str(clasif_actual).replace("Cambio de turno con ", "").strip().upper()
                mask_cp = (
                    (df_upd['Supernumerary'].astype(str).str.strip().str.upper() == counterpart) &
                    (df_upd['Classification'].str.contains(name, na=False))
                )
                df_upd.loc[mask_cp, 'Classification'] = 'Secuencia Normal'

            df_upd.loc[mask, 'Observation'] = nueva_obs.strip()
            df_upd.loc[mask, 'Classification'] = nueva_clasif

            if nueva_clasif == "Secuencia Normal":
                mods_seq, df_upd, resumen_seq = dp.planificar_replicacion_secuencia(
                    df_shifts=df_upd,
                    doctor_name=name,
                    target_date=date_check,
                    target_sheet=sheet_excel,
                    observation=nueva_obs,
                    clasificacion=nueva_clasif,
                    weeks_horizon=52,
                    include_target=False,
                    remove_opposite_from_date=date_check,
                )
                mods_list.extend(resumen_seq.get('compact_mods', mods_seq))
                added_seq_items = resumen_seq.get('added_items', [])
                removed_seq_items = resumen_seq.get('removed_items', [])

        st.session_state.shifts_df = df_upd
    except Exception as e_mem:
        print("Aviso actualizando memoria tras guardar:", e_mem)

    dp.enqueue_modifications_async(excel_path, mods_list)

    # 4. Guardar acción en session_state para Deshacer
    st.session_state.last_action = {
        'action': 'REPLACE',
        'excel_path': excel_path,
        'sheet': sheet_excel,
        'row': row_excel,
        'col': col_excel,
        'date': sat_date,
        'old_doc': name,
        'new_doc': name,
        'old_obs': obs_actual,
        'new_obs': nueva_obs.strip(),
        'old_clasif': clasif_actual,
        'new_clasif': nueva_clasif,
        'added_items': added_seq_items,
        'deleted_items': removed_seq_items,
    }
    st.session_state["_pending_toast_msg"] = f"Turno de {name} actualizado."

    st.rerun()


def _abrir_modal_agregar(sat_date, sheet_name):
    """Callback pre-ejecución para abrir Agregar Médico en una sola pasada sin doble rerun."""
    st.session_state["modal_add_action_details"] = {
        'sat_date': sat_date,
        'sheet': sheet_name
    }


def _abrir_modal_remover(sat_date, name, clasif, shift_obs, row_excel, col_excel, sheet_excel):
    """Callback en un paso para mostrar confirmación de eliminación inline sin cerrar ni reabrir modales."""
    st.session_state["_inline_remover_turno"] = {
        'sat_date': sat_date,
        'name': name,
        'clasif_actual': clasif,
        'obs_actual': shift_obs,
        'row_excel': row_excel,
        'col_excel': col_excel,
        'sheet_excel': sheet_excel
    }


def _cancelar_remover_inline():
    st.session_state.pop("_inline_remover_turno", None)


def _remover_turno_rapido(sat_date, name, clasif_actual, obs_actual, row_excel, col_excel, sheet_excel, scope="SOLO_ESTE"):
    """Elimina el turno delegando a la función centralizada en componentes.dialogos."""
    rem_info = {
        'sat_date': sat_date,
        'name': name,
        'clasif_actual': clasif_actual,
        'obs_actual': obs_actual,
        'row_excel': row_excel,
        'col_excel': col_excel,
        'sheet_excel': sheet_excel,
    }
    dialogos.ejecutar_remocion_turno(rem_info, scope=scope)


def _abrir_edicion_rapida(sat_date, s_idx, name, shift_obs, clasif, row_excel, col_excel, sheet_excel):
    """Abre el diálogo de edición rápida bajo demanda al hacer clic en una tarjeta de médico."""
    st.session_state.pop("_inline_remover_turno", None)
    st.session_state["modal_edicion_rapida"] = {
        "sat_date": sat_date,
        "s_idx": s_idx,
        "name": name,
        "shift_obs": shift_obs,
        "clasif": clasif,
        "row_excel": row_excel,
        "col_excel": col_excel,
        "sheet_excel": sheet_excel,
    }


@st.dialog("Editar Turno")
def _show_edicion_rapida_dialog(edit_info: dict):
    """Diálogo único bajo demanda para editar clasificación, observación o eliminar un turno sin doble rerun."""
    inline_rem = st.session_state.get("_inline_remover_turno")
    if inline_rem:
        name_rem = inline_rem.get("name", "Médico")
        sat_rem = inline_rem.get("sat_date")
        fecha_fmt = sat_rem.strftime("%d/%m/%Y") if hasattr(sat_rem, "strftime") else str(sat_rem)
        st.markdown(f"""
        <div style="margin-bottom: 0.7rem; padding-bottom: 0.5rem; border-bottom: 1px solid #e2e8f0;">
            <div style="font-family: 'Outfit', sans-serif; font-size: 1rem; font-weight: 700; color: #17243D;">Eliminar turno</div>
            <div style="font-size: 0.88rem; color: #475569; margin-top: 3px;"><strong>{name_rem}</strong> · {fecha_fmt}</div>
        </div>
        """, unsafe_allow_html=True)
        alcance = st.radio(
            "Alcance de eliminación:",
            [
                f"Solo este turno ({fecha_fmt})",
                f"De aquí en adelante (desde {fecha_fmt})",
            ],
            index=0,
            key="rad_inline_rem_alcance",
        )
        c_ok, c_back = st.columns(2)
        with c_ok:
            if st.button("Confirmar eliminación", key="btn_confirm_inline_del", type="primary", use_container_width=True, icon=":material/delete_forever:"):
                scope = "SOLO_ESTE" if alcance.startswith("Solo este turno") else "DE_AQUI_EN_ADELANTE"
                st.session_state.pop("_inline_remover_turno", None)
                dialogos.ejecutar_remocion_turno(inline_rem, scope=scope)
        with c_back:
            st.button("Volver", key="btn_cancel_inline_del", use_container_width=True, on_click=_cancelar_remover_inline)
        return

    _render_panel_edicion_rapida(
        sat_date=edit_info["sat_date"],
        s_idx=edit_info["s_idx"],
        name=edit_info["name"],
        shift_obs=edit_info["shift_obs"],
        clasif=edit_info["clasif"],
        row_excel=edit_info["row_excel"],
        col_excel=edit_info["col_excel"],
        sheet_excel=edit_info["sheet_excel"],
    )


def _render_panel_edicion_rapida(sat_date, s_idx, name, shift_obs, clasif, row_excel, col_excel, sheet_excel):
    """Panel compacto adyacente (popover) para editar clasificación, observación y remover turno."""
    st.markdown(f"""
    <div style="margin-bottom: 0.6rem; padding-bottom: 0.4rem; border-bottom: 1px solid #e2e8f0;">
        <div style="font-family: 'Outfit', sans-serif; font-size: 0.95rem; font-weight: 700; color: #17243D; line-height: 1.2;">{name}</div>
        <div style="font-size: 0.78rem; color: #64748b; margin-top: 3px;">📅 {sat_date.strftime('%d/%m/%Y')}</div>
    </div>
    """, unsafe_allow_html=True)

    clasif_options = ["Secuencia Normal", "Compensación / Pago de turno", "Cambio de turno"]
    clasif_idx = 0
    if "Compensación" in str(clasif):
        clasif_idx = 1
    elif "Cambio" in str(clasif):
        clasif_idx = 2

    k_clasif = f"pop_rad_clasif_{sat_date}_{s_idx}"
    k_obs = f"pop_txt_obs_{sat_date}_{s_idx}"
    k_save = f"btn_save_pop_{sat_date}_{s_idx}"
    k_del = f"btn_del_pop_{sat_date}_{s_idx}"

    nueva_clasif = st.radio(
        "Clasificación del turno:",
        clasif_options,
        index=clasif_idx,
        key=k_clasif
    )

    swap_target_pop = None
    if nueva_clasif == "Cambio de turno":
        df_s = st.session_state.get('shifts_df', pd.DataFrame())
        today = datetime.date.today()
        sat_ref = dp._normalize_to_date(sat_date)
        pop_docs_map = {}
        pop_docs = []
        if isinstance(df_s, pd.DataFrame) and not df_s.empty and sat_ref:
            dates_l = df_s['Date'].tolist()
            docs_l = df_s['Supernumerary'].tolist()
            sheets_l = df_s['Sheet'].tolist()
            rows_l = df_s['Excel_Row'].tolist()
            cols_l = df_s['Excel_Col'].tolist()
            opp_rows = []
            for d_raw, dn, sh, er, ec in zip(dates_l, docs_l, sheets_l, rows_l, cols_l):
                dv = dp._normalize_to_date(d_raw)
                if dv and dv > today and dv != sat_ref and abs((dv - sat_ref).days) % 14 != 0:
                    opp_rows.append((dv, dn, sh, int(er or 0), int(ec or 0)))
            opp_rows.sort(key=lambda item: (item[0], str(item[1])))
            for dv, dn, sh, er, ec in opp_rows:
                lbl = f"{dn} ({dv.strftime('%d/%m/%Y')})"
                if lbl not in pop_docs_map:
                    pop_docs.append(lbl)
                    pop_docs_map[lbl] = {
                        'doctor': dn,
                        'date': dv,
                        'sheet': sh,
                        'row': er,
                        'col': ec,
                    }
        if pop_docs:
            sel_lbl = st.selectbox("Médico con quien cambia:", pop_docs, key=f"sel_swap_pop_{sat_date}_{s_idx}")
            swap_target_pop = pop_docs_map.get(sel_lbl)
        else:
            st.info("No hay médicos de secuencia contraria disponibles.")

    nueva_obs = st.text_input(
        "Observaciones:",
        value=shift_obs,
        key=k_obs,
        placeholder="Observación..."
    )

    st.markdown("<div style='margin-top: 0.6rem;'></div>", unsafe_allow_html=True)
    col_save, col_del = st.columns([1.1, 1.0])
    with col_save:
        if st.button("Guardar", key=k_save, type="primary", use_container_width=True, icon=":material/save:"):
            _guardar_edicion_rapida(
                sat_date=sat_date,
                name=name,
                nueva_clasif=nueva_clasif,
                nueva_obs=nueva_obs,
                clasif_actual=clasif,
                obs_actual=shift_obs,
                row_excel=row_excel,
                col_excel=col_excel,
                sheet_excel=sheet_excel,
                swap_target_pop=swap_target_pop
            )
    with col_del:
        st.button(
            "Eliminar",
            key=k_del,
            type="secondary",
            use_container_width=True,
            icon=":material/delete_outline:",
            on_click=_abrir_modal_remover,
            args=(sat_date, name, clasif, shift_obs, row_excel, col_excel, sheet_excel),
        )



def renderizar_cuadricula(df_shifts: pd.DataFrame, df_super: pd.DataFrame, search_query: str, cargar_datos_fn):
    """
    Renderiza la grilla de turnos de sábados completa según el modo de sesión (Admin o Público).
    """
    # Notificaciones nativas instantáneas (sin iframes externos CDN)
    if st.session_state.get("show_delete_success_alert", False):
        deleted_doc = st.session_state.get("deleted_doc_name", "Médico")
        st.toast(f"{deleted_doc} fue eliminado correctamente.", icon=":material/check_circle:")
        st.session_state["show_delete_success_alert"] = False

    if st.session_state.get("show_add_success_alert", False):
        added_doc = st.session_state.get("added_doc_name", "Médico")
        st.toast(f"{added_doc} fue agregado correctamente.", icon=":material/check_circle:")
        st.session_state["show_add_success_alert"] = False

    pending_toast = st.session_state.pop("_pending_toast_msg", None)
    if pending_toast:
        st.toast(pending_toast, icon=":material/check_circle:")

    _init_estado_columnas()

    today = datetime.date.today()
    days_to_sat = (5 - today.weekday()) % 7
    first_sat = today + datetime.timedelta(days=days_to_sat)
    generated_sats = [first_sat + datetime.timedelta(weeks=w) for w in range(52)]
    
    if st.session_state.is_admin:
        db_sats = []
        if not df_shifts.empty and 'Date' in df_shifts.columns:
            db_sats = [d for d in df_shifts['Date'].unique() if isinstance(d, (datetime.date, datetime.datetime))]
            db_sats = [d.date() if isinstance(d, datetime.datetime) else d for d in db_sats]
        all_visible_saturdays = sorted(list(set(db_sats + generated_sats)))
    else:
        db_future_sats = []
        if not df_shifts.empty and 'Date' in df_shifts.columns:
            db_future_sats = [d for d in df_shifts['Date'].unique() if d >= today]
            db_future_sats = [d.date() if isinstance(d, datetime.datetime) else d for d in db_future_sats]
        all_visible_saturdays = sorted(list(set(db_future_sats + generated_sats)))
    
    if not all_visible_saturdays:
        st.info("No se encontraron turnos de sábados programados.")
        return

    if st.session_state.is_admin:
        next_sat_idx = 0
        for idx, sat in enumerate(all_visible_saturdays):
            if sat >= today:
                next_sat_idx = idx
                break
        
        if 'saturday_offset' not in st.session_state:
            st.session_state.saturday_offset = next_sat_idx
        
        if st.session_state.saturday_offset >= len(all_visible_saturdays):
            st.session_state.saturday_offset = max(0, ((len(all_visible_saturdays) - 1) // 4) * 4)
            
        offset = st.session_state.saturday_offset
        saturdays = all_visible_saturdays[offset:offset+4]
        
        st.markdown("<div class='sat-nav-marker'></div>", unsafe_allow_html=True)
        col_nav_prev, col_nav_info, col_nav_next = st.columns([1.2, 2, 1.2])
        with col_nav_prev:
            has_prev = offset > 0
            if st.button("Sábados Anteriores", use_container_width=True, disabled=not has_prev, key="btn_admin_sats_anteriores"):
                st.session_state.saturday_offset = max(0, offset - 4)
                st.rerun(scope="fragment")
        with col_nav_info:
            start_sat = offset + 1
            end_sat = min(len(all_visible_saturdays), offset + 4)
            st.markdown(f"<div class='sat-nav-info-banner'>Sábados {start_sat} a {end_sat} de {len(all_visible_saturdays)} programados</div>", unsafe_allow_html=True)
        with col_nav_next:
            has_next = offset + 4 < len(all_visible_saturdays)
            if st.button("Siguientes Sábados", use_container_width=True, disabled=not has_next, key="btn_admin_sats_siguientes"):
                st.session_state.saturday_offset = offset + 4
                st.rerun(scope="fragment")
    else:
        saturdays = all_visible_saturdays[:4]
        
    st.session_state["visible_saturdays"] = saturdays
    month_shifts = df_shifts[df_shifts['Date'].isin(saturdays)] if not df_shifts.empty else pd.DataFrame()
    month_shifts_by_date = dict(tuple(month_shifts.groupby('Date'))) if not month_shifts.empty else {}
    shifts_by_date = {}
    if st.session_state.is_admin and not df_shifts.empty:
        prev_dates_needed = {s - datetime.timedelta(weeks=2) for s in saturdays}
        prev_slice = df_shifts[df_shifts['Date'].isin(prev_dates_needed)]
        if not prev_slice.empty:
            shifts_by_date = dict(tuple(prev_slice.groupby('Date')))
    
    # Pre-cálculo de observaciones personales cacheado en sesión para acceso O(1) ultra rápido
    super_obs_dict = {}
    if isinstance(df_super, pd.DataFrame) and not df_super.empty:
        obs_cache_key = (id(df_super), len(df_super))
        if st.session_state.get("_super_obs_cache_key") == obs_cache_key:
            super_obs_dict = st.session_state.get("_super_obs_cache_val", {})
        else:
            col_n = 'NOMBRES Y APELLIDOS' if 'NOMBRES Y APELLIDOS' in df_super.columns else ('Profesional' if 'Profesional' in df_super.columns else None)
            col_o = 'OBSERVACIONES' if 'OBSERVACIONES' in df_super.columns else ('Observaciones' if 'Observaciones' in df_super.columns else None)
            if col_n and col_o:
                super_obs_dict = {
                    str(n).strip().upper(): ("" if pd.isna(o) else str(o).strip())
                    for n, o in zip(df_super[col_n].tolist(), df_super[col_o].tolist())
                }
            st.session_state["_super_obs_cache_df_ref"] = df_super
            st.session_state["_super_obs_cache_key"] = obs_cache_key
            st.session_state["_super_obs_cache_val"] = super_obs_dict

    if search_query:
        # 1. Buscar en TODOS los turnos (df_shifts)
        all_matches = df_shifts[df_shifts['Supernumerary'].str.upper().str.contains(search_query, na=False)] if not df_shifts.empty else pd.DataFrame()
        filter_val = st.session_state.get("filter_class", "Todos")
        if filter_val != "Todos" and not all_matches.empty and 'Classification' in all_matches.columns:
            all_matches = all_matches[all_matches['Classification'].str.contains(filter_val, na=False, case=False)]
        
        if not all_matches.empty:
            # Encontrado: Si estamos en modo admin y la fecha está fuera de los 4 sábados visibles, navegar a esa página
            if st.session_state.is_admin:
                earliest_sat = all_matches['Date'].min()
                if earliest_sat in all_visible_saturdays:
                    target_idx = all_visible_saturdays.index(earliest_sat)
                    current_offset = st.session_state.get('saturday_offset', 0)
                    if target_idx < current_offset or target_idx >= current_offset + 4:
                        st.session_state.saturday_offset = (target_idx // 4) * 4
                        st.rerun(scope="fragment")
        else:
            # En modo admin, si un término completo no existe en ninguna fecha, alertar y limpiar
            if st.session_state.is_admin and len(search_query) >= 3:
                st.session_state["clear_search_flag"] = True
                st.session_state["show_error_alert"] = True
                st.rerun(scope="fragment")
    
    if st.session_state.is_admin:
        # Callback para procesar Drag & Drop antes de instanciar widgets
        def _cb_on_drag_drop():
            payload_str = st.session_state.get("bridge_drag_drop_payload", "")
            if payload_str:
                import json
                try:
                    st.session_state["active_drag_drop_payload"] = json.loads(payload_str)
                    st.session_state["dd_dialog_seq"] = st.session_state.get("dd_dialog_seq", 0) + 1
                except Exception as e_json:
                    print("Error deserializando drag drop payload:", e_json)
                st.session_state["bridge_drag_drop_payload"] = ""

        # Puente reactivo oculto fuera de pantalla para Drag & Drop (estilos globales en estilos/styles.py)
        st.markdown("<div class='drag-drop-bridge-container'></div>", unsafe_allow_html=True)
        st.text_input(
            "dd_bridge_input",
            key="bridge_drag_drop_payload",
            on_change=_cb_on_drag_drop,
            label_visibility="collapsed"
        )
        st.button(
            "dd_bridge_btn",
            key="btn_trigger_drag_drop",
            on_click=_cb_on_drag_drop
        )

        # Doble verificación de respaldo: si el payload llegó directo a session_state, procesarlo
        raw_payload = st.session_state.get("bridge_drag_drop_payload", "")
        if raw_payload:
            import json
            try:
                st.session_state["active_drag_drop_payload"] = json.loads(raw_payload)
                st.session_state["dd_dialog_seq"] = st.session_state.get("dd_dialog_seq", 0) + 1
            except Exception as e_json:
                print("Error deserializando drag drop payload directo:", e_json)
            st.session_state["bridge_drag_drop_payload"] = ""

        # Invocación de diálogos modales (máximo uno por ciclo de ejecución)
        if st.session_state.get("active_drag_drop_payload"):
            payload = st.session_state.pop("active_drag_drop_payload")
            dialogos.show_drag_drop_action_dialog(payload, cargar_datos_fn)
        elif st.session_state.get("modal_add_action_details"):
            add_info = st.session_state.pop("modal_add_action_details")
            dialogos.show_add_dialog(add_info['sat_date'], add_info['sheet'], cargar_datos_fn)
        elif st.session_state.get("modal_remover_turno"):
            rem_info = st.session_state.pop("modal_remover_turno")
            dialogos.show_remover_turno_dialog(rem_info, cargar_datos_fn)
        elif st.session_state.get("modal_edicion_rapida"):
            edit_info = st.session_state.pop("modal_edicion_rapida")
            _show_edicion_rapida_dialog(edit_info)

        # VISTA ADMINISTRADOR: Botones interactivos con diálogo de edición (aislados en contenedor propio)
        cols_card = st.container()
        cols_card.markdown("<div class='columns-card-marker'></div>", unsafe_allow_html=True)
        cols_card.markdown("<div class='calendar-grid'>", unsafe_allow_html=True)
        cols = cols_card.columns(len(saturdays))
        def _esc_attr(v):
            return str(v or '').replace('&', '&amp;').replace('"', '&quot;').replace("'", '&#39;').replace('<', '&lt;').replace('>', '&gt;')

        for idx, sat_date in enumerate(saturdays):
            with cols[idx]:
                date_shifts_all = month_shifts_by_date.get(sat_date, pd.DataFrame())
                num_doctors_all = len(date_shifts_all)
                doc_counts = {}
                if not date_shifts_all.empty:
                    for _dn in date_shifts_all['Supernumerary'].tolist():
                        doc_counts[_dn] = doc_counts.get(_dn, 0) + 1
                nombres_dia = _nombres_unicos(date_shifts_all)
                doc_names_col = "|".join([dp.normalize_name_no_accents(n).upper() for n in nombres_dia])

                st.markdown(f"<div class='saturday-col-marker' data-sat-date='{sat_date}' data-doctors='{_esc_attr(doc_names_col)}'></div>", unsafe_allow_html=True)
                is_holiday = sat_date.month == 12 and sat_date.day in [24, 31]

                # Lista de médicos filtrada y ordenada según el icono de la columna
                date_shifts_loop = _aplicar_filtro_orden(date_shifts_all, sat_date)
                if search_query:
                    date_shifts_loop = date_shifts_loop[date_shifts_loop['Supernumerary'].str.upper().str.contains(search_query, na=False)]

                _render_encabezado_columna(
                    sat_date, num_doctors_all, len(date_shifts_loop), is_holiday, "admin", nombres_dia
                )
                meta_wraps_html = []
                buttons_payload = []
                if not date_shifts_loop.empty:
                    loop_names = date_shifts_loop['Supernumerary'].tolist()
                    loop_obs = date_shifts_loop['Observation'].tolist() if 'Observation' in date_shifts_loop.columns else [''] * len(loop_names)
                    loop_clasif = date_shifts_loop['Classification'].tolist() if 'Classification' in date_shifts_loop.columns else ['Secuencia Normal'] * len(loop_names)
                    loop_rows = date_shifts_loop['Excel_Row'].tolist() if 'Excel_Row' in date_shifts_loop.columns else [0] * len(loop_names)
                    loop_cols = date_shifts_loop['Excel_Col'].tolist() if 'Excel_Col' in date_shifts_loop.columns else [0] * len(loop_names)
                    loop_sheets = date_shifts_loop['Sheet'].tolist() if 'Sheet' in date_shifts_loop.columns else [''] * len(loop_names)

                    for s_idx, (raw_name, raw_obs, raw_clasif, raw_row, raw_col, raw_sheet) in enumerate(
                        zip(loop_names, loop_obs, loop_clasif, loop_rows, loop_cols, loop_sheets)
                    ):
                        name = str(raw_name or '').strip()
                        shift_obs = str(raw_obs) if pd.notna(raw_obs) else ''
                        clasif = raw_clasif or 'Secuencia Normal'
                        row_excel = int(raw_row or 0)
                        col_excel = int(raw_col or 0)
                        sheet_excel = str(raw_sheet or '')

                        personal_obs = super_obs_dict.get(name.upper(), "")
                        has_conflict = doc_counts.get(raw_name, 0) > 1 or doc_counts.get(name, 0) > 1

                        display_name = name
                        if has_conflict:
                            display_name += " 🚨(DUPLICADO)"
                        clasif_str = str(clasif)
                        if "Compensación" in clasif_str:
                            display_name += " 🟡(COMP)"
                        elif "Cambio" in clasif_str:
                            display_name += f" 🔄({clasif_str.split(' con ')[0]})"

                        if search_query and search_query in name.upper():
                            display_name = "🎯 " + display_name

                        if shift_obs or personal_obs:
                            display_name += " 💬"

                        help_lines = []
                        if "Compensación" in clasif_str: help_lines.append("⚠️ Turno de compensación")
                        if clasif and clasif != "Secuencia Normal": help_lines.append(f"ℹ️ {clasif}")
                        if shift_obs: help_lines.append(f"💬 {shift_obs}")
                        if personal_obs: help_lines.append(f"👤 {personal_obs}")

                        help_text = "\n".join(help_lines).strip()
                        pop_turn_key = f"pop_turno_{sat_date}_{s_idx}"
                        meta_wraps_html.append(
                            f"<div class='doc-admin-card-wrap' data-key='{pop_turn_key}' data-doc='{_esc_attr(name)}' data-date='{sat_date}' data-row='{row_excel}' data-col='{col_excel}' data-sheet=\"{_esc_attr(sheet_excel)}\" data-clasif=\"{_esc_attr(clasif_str)}\"></div>"
                        )
                        buttons_payload.append((pop_turn_key, display_name, help_text, sat_date, s_idx, name, shift_obs, clasif, row_excel, col_excel, sheet_excel))

                if meta_wraps_html:
                    st.markdown(f"<div class='doc-admin-meta-batch' style='display:none'>{''.join(meta_wraps_html)}</div>", unsafe_allow_html=True)

                for pop_turn_key, display_name, help_text, a_date, a_sidx, a_name, a_obs, a_clasif, a_row, a_col, a_sheet in buttons_payload:
                    st.button(
                        display_name,
                        use_container_width=True,
                        key=pop_turn_key,
                        help=help_text if help_text else None,
                        on_click=_abrir_edicion_rapida,
                        args=(a_date, a_sidx, a_name, a_obs, a_clasif, a_row, a_col, a_sheet),
                    )
                    
                st.markdown("<div style='margin-top: 0.8rem;'></div>", unsafe_allow_html=True)
                
                # 1. Botón Agregar Médico (on_click evita doble rerun completo)
                sheet_name = date_shifts_all.iloc[0]['Sheet'] if not date_shifts_all.empty else f"SABADOS {sat_date.year}"
                st.button(
                    "Agregar Médico",
                    key=f"btn_agregar_medico_{sat_date}",
                    use_container_width=True,
                    type="primary",
                    icon=":material/person_add:",
                    on_click=_abrir_modal_agregar,
                    args=(sat_date, sheet_name),
                )
                    
                # 2. Botón Duplicar (si existen turnos anteriores)
                two_weeks_ago = sat_date - datetime.timedelta(weeks=2)
                prev_shifts = shifts_by_date.get(two_weeks_ago, pd.DataFrame())
                if not prev_shifts.empty:
                    st.markdown("<div class='dup-btn-wrapper'></div>", unsafe_allow_html=True)
                    label_dup = f"Duplicar del {two_weeks_ago.day} {dp.MONTH_NAMES_SP[two_weeks_ago.month]}"
                    if st.button(label_dup, key=f"btn_duplicar_{sat_date}", use_container_width=True):
                        with st.spinner("Duplicando..."):
                            try:
                                target_sheet = date_shifts_all.iloc[0]['Sheet'] if not date_shifts_all.empty else f"SABADOS {sat_date.year}"
                                
                                shifts_to_delete_list = []
                                nombres_condicionales_destino = set()
                                if not date_shifts_all.empty:
                                    for d_sh, d_doc, d_row_x, d_col_x, d_cl in zip(
                                        date_shifts_all['Sheet'].tolist(),
                                        date_shifts_all['Supernumerary'].tolist(),
                                        date_shifts_all['Excel_Row'].tolist(),
                                        date_shifts_all['Excel_Col'].tolist(),
                                        date_shifts_all['Classification'].tolist(),
                                    ):
                                        clasif_dest = str(d_cl or 'Secuencia Normal')
                                        if "Compensación" in clasif_dest or "Cambio" in clasif_dest:
                                            nombres_condicionales_destino.add(dp.normalize_name_no_accents(d_doc))
                                            continue
                                        shifts_to_delete_list.append({
                                            'sheet': d_sh,
                                            'doctor': d_doc,
                                            'row': int(d_row_x or 0),
                                            'col': int(d_col_x or 0)
                                        })

                                # Programación del origen (hace 2 semanas) deduplicada por nombre
                                # y sin los médicos que ya están en el destino como condicionales.
                                shifts_to_add_list = []
                                omitidos_por_ya_programados = []
                                vistos_origen = set()
                                for o_doc, o_obs, o_cl in zip(
                                    prev_shifts['Supernumerary'].tolist(),
                                    prev_shifts['Observation'].tolist() if 'Observation' in prev_shifts.columns else [''] * len(prev_shifts),
                                    prev_shifts['Classification'].tolist() if 'Classification' in prev_shifts.columns else ['Secuencia Normal'] * len(prev_shifts),
                                ):
                                    clasif_orig = str(o_cl or 'Secuencia Normal')
                                    if "Compensación" in clasif_orig or "Cambio" in clasif_orig:
                                        continue
                                    nombre_orig = str(o_doc or '').strip()
                                    nombre_norm = dp.normalize_name_no_accents(nombre_orig)
                                    if not nombre_norm or nombre_norm in vistos_origen:
                                        continue
                                    vistos_origen.add(nombre_norm)
                                    if nombre_norm in nombres_condicionales_destino:
                                        omitidos_por_ya_programados.append(nombre_orig)
                                        continue
                                    shifts_to_add_list.append({
                                        'doctor': nombre_orig,
                                        'observation': '' if pd.isna(o_obs) else o_obs,
                                        'classification': clasif_orig
                                    })
                                    
                                dp.duplicate_schedule_batch(
                                    excel_path=st.session_state.excel_path,
                                    target_sheet=target_sheet,
                                    target_date=sat_date,
                                    shifts_to_delete_list=shifts_to_delete_list,
                                    shifts_to_add_list=shifts_to_add_list,
                                    async_mode=True,
                                )

                                # Actualización optimista instantánea en memoria sin duplicados:
                                # el sábado destino queda como clon del origen conservando los
                                # turnos condicionales y las filas comunes (mismos nombres).
                                try:
                                    df_upd = st.session_state.shifts_df.copy() if not st.session_state.shifts_df.empty else pd.DataFrame()
                                    nombres_normales_destino = set()
                                    if not df_upd.empty:
                                        date_check = sat_date if isinstance(sat_date, datetime.date) else pd.to_datetime(sat_date).date()
                                        df_dates = pd.to_datetime(df_upd['Date'], errors='coerce').dt.date
                                        mask_date = (df_dates == date_check)
                                        cond_mask = df_upd['Classification'].astype(str).str.contains('Compensación|Cambio', na=False, regex=True)
                                        nombres_origen = {
                                            dp.normalize_name_no_accents(str(item['doctor']))
                                            for item in shifts_to_add_list
                                        }
                                        supers_norm = df_upd['Supernumerary'].astype(str).apply(dp.normalize_name_no_accents)
                                        comunes_mask = mask_date & ~cond_mask & supers_norm.isin(nombres_origen)
                                        # Conservar condicionales y comunes; eliminar el resto del día
                                        df_upd = df_upd[~mask_date | cond_mask | comunes_mask]
                                        nombres_normales_destino = set(
                                            supers_norm[mask_date & ~cond_mask].tolist()
                                        )
                                    new_rows = []
                                    for item in shifts_to_add_list:
                                        nombre_item_norm = dp.normalize_name_no_accents(str(item['doctor']))
                                        if nombre_item_norm in nombres_normales_destino:
                                            continue  # ya quedó conservado como fila común
                                        new_rows.append({
                                            'Sheet': target_sheet,
                                            'Month_Header': dp.MONTH_NAMES_SP.get(sat_date.month, 'EXTRA'),
                                            'Date': sat_date,
                                            'Year': sat_date.year,
                                            'Month': sat_date.month,
                                            'Supernumerary': str(item['doctor']).strip().upper(),
                                            'Excel_Row': 0,
                                            'Excel_Col': 0,
                                            'Header_Row': 0,
                                            'Observation': str(item.get('observation', '')).strip(),
                                            'Classification': str(item.get('classification', 'Secuencia Normal')).strip()
                                        })
                                    if new_rows:
                                        st.session_state.shifts_df = pd.concat(
                                            [df_upd, pd.DataFrame(new_rows)], ignore_index=True
                                        )
                                    else:
                                        st.session_state.shifts_df = df_upd
                                    dp.load_modifications.clear()
                                except Exception as e_mem:
                                    print("Aviso actualizando memoria tras duplicar:", e_mem)
                                    cargar_datos_fn()

                                if omitidos_por_ya_programados:
                                    st.info(
                                        f"No se duplicaron médicos que ya están asignados a este sábado: {', '.join(omitidos_por_ya_programados)}.",
                                        icon=":material/info:"
                                    )
                                st.toast(f"Programación duplicada del {two_weeks_ago.day} de {dp.MONTH_NAMES_SP[two_weeks_ago.month]} sin nombres repetidos", icon=":material/check_circle:")
                                st.rerun(scope="fragment")
                            except Exception as e:
                                st.error(f"Error al duplicar: {e}")
                                
        cols_card.markdown("</div>", unsafe_allow_html=True)

    else:
        # VISTA PÚBLICA: Cuadrícula limpia de solo lectura
        with st.container():
            st.markdown("<div class='columns-card-marker'></div>", unsafe_allow_html=True)
            st.markdown("<div class='calendar-grid'>", unsafe_allow_html=True)
            cols = st.columns(len(saturdays))
            for idx, sat_date in enumerate(saturdays):
                with cols[idx]:
                    st.markdown("<div class='saturday-col-marker'></div>", unsafe_allow_html=True)
                    is_holiday = sat_date.month == 12 and sat_date.day in [24, 31]
                    
                    date_shifts_all = month_shifts_by_date.get(sat_date, pd.DataFrame())
                    num_doctors_all = len(date_shifts_all)
                    
                    date_shifts = date_shifts_all.copy()
                    filter_val = st.session_state.get("filter_class", "Todos")
                    if filter_val != "Todos":
                        date_shifts = date_shifts[date_shifts['Classification'].str.contains(filter_val, na=False, case=False)]
                    
                    sort_type = st.session_state.column_sorts.get(sat_date, "asc")

                    texto_header = f"{sat_date.day} {dp.MONTH_NAMES_SP[sat_date.month]} {sat_date.year}"
                    etiqueta_medicos = "Médico" if num_doctors_all == 1 else "Médicos"
                    texto_header += f" ({num_doctors_all} {etiqueta_medicos})"
                    if is_holiday:
                        texto_header += " (FESTIVO)"
                    if sort_type == "asc":
                        texto_header += " ▲"
                    elif sort_type == "desc":
                        texto_header += " ▼"

                    st.markdown("<div class='date-header-marker sat-header-pub-marker'></div>", unsafe_allow_html=True)
                    if st.button(texto_header, key=f"btn_ordenar_pub_{sat_date}", use_container_width=True):
                        st.session_state.column_sorts[sat_date] = "desc" if sort_type == "asc" else "asc"
                        st.rerun(scope="fragment")

                    # Lista de médicos en modo usuario: A → Z por defecto, con alternancia Z → A
                    if sort_type == "asc":
                        date_shifts_loop = date_shifts.assign(
                            _orden=date_shifts['Supernumerary'].map(dp.normalize_name_no_accents)
                        ).sort_values(by='_orden').drop(columns='_orden')
                    elif sort_type == "desc":
                        date_shifts_loop = date_shifts.assign(
                            _orden=date_shifts['Supernumerary'].map(dp.normalize_name_no_accents)
                        ).sort_values(by='_orden', ascending=False).drop(columns='_orden')
                    else:
                        date_shifts_loop = date_shifts

                    if search_query:
                        date_shifts_loop = date_shifts_loop[date_shifts_loop['Supernumerary'].str.upper().str.contains(search_query, na=False)]
                    pub_cards_html = []
                    pub_docs = date_shifts_loop['Supernumerary'].tolist() if not date_shifts_loop.empty else []
                    pub_obs = date_shifts_loop['Observation'].tolist() if 'Observation' in date_shifts_loop.columns and not date_shifts_loop.empty else [''] * len(pub_docs)
                    pub_clas = date_shifts_loop['Classification'].tolist() if 'Classification' in date_shifts_loop.columns and not date_shifts_loop.empty else ['Secuencia Normal'] * len(pub_docs)
                    for raw_name, raw_obs, raw_clas in zip(pub_docs, pub_obs, pub_clas):
                        name = str(raw_name or '').strip()
                        shift_obs = str(raw_obs) if pd.notna(raw_obs) else ''
                        clasif = raw_clas or 'Secuencia Normal'
                        is_compensation = "Compensación" in str(clasif)

                        personal_obs = super_obs_dict.get(name.upper(), "")

                        has_obs = (clasif and clasif != "Secuencia Normal") or shift_obs or personal_obs
                        help_lines = []
                        if is_compensation: help_lines.append("⚠️ Turno de compensación")
                        if clasif and clasif != "Secuencia Normal": help_lines.append(f"ℹ️ {clasif}")
                        if shift_obs: help_lines.append(f"💬 {shift_obs}")
                        if personal_obs: help_lines.append(f"👤 {personal_obs}")

                        help_text = "<br>".join(help_lines).strip()
                        badge_classes = "doc-name-badge" + (" has-obs" if has_obs else "")
                        if search_query and search_query in name.upper():
                            badge_classes += " search-highlight"

                        obs_dot = "<span class='obs-dot'></span>" if has_obs else ""
                        tooltip_html = f"<div class='doc-obs-tooltip'>{help_text}</div>" if help_text else ""

                        display_name = name
                        if "Cambio" in str(clasif):
                            display_name += f" ({clasif})"

                        pub_cards_html.append(
                            f"<div class='doc-btn-wrap' data-doc='{name}'><div class='{badge_classes}'>{obs_dot}{display_name}</div>{tooltip_html}</div>"
                        )
                    if pub_cards_html:
                        st.markdown("".join(pub_cards_html), unsafe_allow_html=True)
                        
            cols_card.markdown("</div>", unsafe_allow_html=True)
