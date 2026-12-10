"""
test_replicacion_secuencia.py
-----------------------------
Pruebas unitarias para la replicación automática de secuencias quincenales (cada 14 días)
en modo administrador:
1. Cálculo de fechas quincenales en horizonte de 52 semanas (incluyendo cambio de año 2026 -> 2027).
2. Replicación al agregar médico en Secuencia Normal (ej. 28 Nov -> 12 Dic, 26 Dic, 9 Ene 2027...).
3. Limpieza automática de turnos futuros en la secuencia contraria respetando compensaciones y pasado.
4. Replicación completa al usar Drag & Drop ('Cambia de secuencia'), hacia adelante y hacia atrás.
5. Replicación al editar un turno a 'Secuencia Normal' e idempotencia.
6. Verificación de integración en dialogos.py, cuadricula_turnos.py y buscador.py.
"""

import os
import sys
import unittest
import datetime
import pandas as pd

TEST_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_DIR = os.path.abspath(os.path.join(TEST_DIR, ".."))
if PROJECT_DIR not in sys.path:
    sys.path.insert(0, PROJECT_DIR)

from modulos import procesador_datos as dp


class TestReplicacionSecuencia(unittest.TestCase):

    def test_01_calcular_fechas_secuencia_cruza_anio_52_semanas(self):
        """Desde el 28 de noviembre de 2026 debe incluir 12 dic, 26 dic y continuar en 2027."""
        base = datetime.date(2026, 11, 28)
        fechas = dp.calcular_fechas_secuencia(base, weeks_horizon=52, include_base=True)

        self.assertEqual(fechas[0], datetime.date(2026, 11, 28))
        self.assertEqual(fechas[1], datetime.date(2026, 12, 12))
        self.assertEqual(fechas[2], datetime.date(2026, 12, 26))
        self.assertEqual(fechas[3], datetime.date(2027, 1, 9))
        self.assertEqual(len(fechas), 27)  # base + 26 réplicas cada 2 semanas en 52 semanas
        for idx in range(1, len(fechas)):
            self.assertEqual((fechas[idx] - fechas[idx - 1]).days, 14)

    def test_02_replicacion_agregar_medico_limpia_secuencia_contraria_y_evita_duplicados(self):
        """Al agregar en 28 nov como Secuencia Normal, replica al 12 dic+ y limpia futuros contrarios normales."""
        sat_21_nov = datetime.date(2026, 11, 21)
        sat_28_nov = datetime.date(2026, 11, 28)
        sat_05_dic = datetime.date(2026, 12, 5)
        sat_12_dic = datetime.date(2026, 12, 12)
        sat_19_dic = datetime.date(2026, 12, 19)
        sat_26_dic = datetime.date(2026, 12, 26)

        df_inicial = pd.DataFrame([
            # Turno pasado en secuencia contraria (NO debe eliminarse)
            {'Sheet': 'SABADOS 2026', 'Date': sat_21_nov, 'Supernumerary': 'JUAN PEREZ', 'Excel_Row': 2, 'Excel_Col': 1, 'Classification': 'Secuencia Normal', 'Observation': ''},
            # Turno futuro normal en secuencia contraria (DEBE eliminarse)
            {'Sheet': 'SABADOS 2026', 'Date': sat_05_dic, 'Supernumerary': 'JUAN PEREZ', 'Excel_Row': 3, 'Excel_Col': 1, 'Classification': 'Secuencia Normal', 'Observation': ''},
            # Compensación futura en secuencia contraria (DEBE conservarse)
            {'Sheet': 'SABADOS 2026', 'Date': sat_19_dic, 'Supernumerary': 'JUAN PEREZ', 'Excel_Row': 4, 'Excel_Col': 1, 'Classification': 'Compensación / Pago de turno', 'Observation': 'Pago'},
            # Ya existe una compensación el 26 dic (NO debe duplicarse)
            {'Sheet': 'SABADOS 2026', 'Date': sat_26_dic, 'Supernumerary': 'JUAN PEREZ', 'Excel_Row': 5, 'Excel_Col': 1, 'Classification': 'Compensación / Pago de turno', 'Observation': 'Extra'},
        ])

        mods, df_res, resumen = dp.planificar_replicacion_secuencia(
            df_shifts=df_inicial,
            doctor_name='JUAN PEREZ',
            target_date=sat_28_nov,
            target_sheet='SABADOS 2026',
            observation='Turno nuevo',
            include_target=True,
            remove_opposite_from_date=sat_28_nov,
        )

        # Debe eliminar 5 dic (normal contraria futura), conservar 21 nov y 19 dic (comp)
        removed_dates = [r['date'] for r in resumen['removed_items']]
        self.assertEqual(removed_dates, [sat_05_dic])

        # Debe agregar 28 nov, 12 dic, 9 ene 2027..., saltando 26 dic que ya existía
        self.assertIn(sat_28_nov, resumen['added_dates'])
        self.assertIn(sat_12_dic, resumen['added_dates'])
        self.assertIn(datetime.date(2027, 1, 9), resumen['added_dates'])
        self.assertNotIn(sat_26_dic, resumen['added_dates'])

        # Verificar DataFrame resultante
        juan_rows = df_res[df_res['Supernumerary'] == 'JUAN PEREZ']
        juan_dates = set(juan_rows['Date'])
        self.assertIn(sat_21_nov, juan_dates)
        self.assertIn(sat_28_nov, juan_dates)
        self.assertNotIn(sat_05_dic, juan_dates)
        self.assertIn(sat_12_dic, juan_dates)
        self.assertIn(sat_19_dic, juan_dates)
        self.assertEqual(len(juan_rows[juan_rows['Date'] == sat_26_dic]), 1)

        # Observación solo en target_date, vacía en réplicas
        obs_28 = juan_rows[juan_rows['Date'] == sat_28_nov].iloc[0]['Observation']
        obs_12 = juan_rows[juan_rows['Date'] == sat_12_dic].iloc[0]['Observation']
        self.assertEqual(obs_28, 'Turno nuevo')
        self.assertEqual(obs_12, '')

        # Mods contiene ELIMINAR + AGREGAR
        types = [m['type'] for m in mods]
        self.assertIn('ELIMINAR', types)
        self.assertIn('AGREGAR', types)

    def test_03_cambia_de_secuencia_drag_drop_replica_nueva_secuencia_completa(self):
        """Al cambiar de secuencia (21 nov -> 28 nov), elimina 21 nov/5 dic y replica 28 nov, 12 dic, 26 dic..."""
        sat_21_nov = datetime.date(2026, 11, 21)
        sat_28_nov = datetime.date(2026, 11, 28)
        sat_05_dic = datetime.date(2026, 12, 5)
        sat_12_dic = datetime.date(2026, 12, 12)
        sat_26_dic = datetime.date(2026, 12, 26)

        df_inicial = pd.DataFrame([
            {'Sheet': 'NOVIEMBRE 2026', 'Date': sat_21_nov, 'Supernumerary': 'MARIA GOMEZ', 'Excel_Row': 10, 'Excel_Col': 2, 'Classification': 'Secuencia Normal', 'Observation': ''},
            {'Sheet': 'DICIEMBRE 2026', 'Date': sat_05_dic, 'Supernumerary': 'MARIA GOMEZ', 'Excel_Row': 0, 'Excel_Col': 0, 'Classification': 'Secuencia Normal', 'Observation': ''},
            # Compensación en 19 dic NO debe borrarse
            {'Sheet': 'DICIEMBRE 2026', 'Date': datetime.date(2026, 12, 19), 'Supernumerary': 'MARIA GOMEZ', 'Excel_Row': 0, 'Excel_Col': 0, 'Classification': 'Compensación / Pago de turno', 'Observation': 'Pago'},
        ])

        mods, df_res, resumen = dp.planificar_replicacion_secuencia(
            df_shifts=df_inicial,
            doctor_name='MARIA GOMEZ',
            target_date=sat_28_nov,
            target_sheet='SABADOS 2026',
            observation='Cambio a secuencia par',
            include_target=True,
            remove_source_sequence_date=sat_21_nov,
        )

        removed_dates = set(r['date'] for r in resumen['removed_items'])
        self.assertEqual(removed_dates, {sat_21_nov, sat_05_dic})

        maria_dates = set(df_res[df_res['Supernumerary'] == 'MARIA GOMEZ']['Date'])
        self.assertNotIn(sat_21_nov, maria_dates)
        self.assertNotIn(sat_05_dic, maria_dates)
        self.assertIn(datetime.date(2026, 12, 19), maria_dates)
        self.assertIn(sat_28_nov, maria_dates)
        self.assertIn(sat_12_dic, maria_dates)
        self.assertIn(sat_26_dic, maria_dates)
        self.assertIn(datetime.date(2027, 1, 9), maria_dates)

    def test_04_cambia_de_secuencia_hacia_atras_y_restaura_contraparte_cambio(self):
        """Mover hacia atrás (5 dic -> 28 nov) elimina 5 dic+ y si había cambio de turno restaura contraparte."""
        sat_21_nov = datetime.date(2026, 11, 21)
        sat_28_nov = datetime.date(2026, 11, 28)
        sat_05_dic = datetime.date(2026, 12, 5)
        sat_12_dic = datetime.date(2026, 12, 12)

        df_inicial = pd.DataFrame([
            {'Sheet': 'SABADOS 2026', 'Date': sat_21_nov, 'Supernumerary': 'ANA RUIZ', 'Excel_Row': 1, 'Excel_Col': 1, 'Classification': 'Secuencia Normal', 'Observation': ''},
            {'Sheet': 'SABADOS 2026', 'Date': sat_05_dic, 'Supernumerary': 'ANA RUIZ', 'Excel_Row': 2, 'Excel_Col': 1, 'Classification': 'Cambio de turno con LUIS DIAZ', 'Observation': ''},
            {'Sheet': 'SABADOS 2026', 'Date': sat_12_dic, 'Supernumerary': 'LUIS DIAZ', 'Excel_Row': 3, 'Excel_Col': 1, 'Classification': 'Cambio de turno con ANA RUIZ', 'Observation': ''},
        ])

        mods, df_res, resumen = dp.planificar_replicacion_secuencia(
            df_shifts=df_inicial,
            doctor_name='ANA RUIZ',
            target_date=sat_28_nov,
            include_target=True,
            remove_source_sequence_date=sat_05_dic,
        )

        # 21 nov (< 28 nov) se conserva; 5 dic se elimina; 28 nov y 12 dic se agregan
        ana_dates = set(df_res[df_res['Supernumerary'] == 'ANA RUIZ']['Date'])
        self.assertIn(sat_21_nov, ana_dates)
        self.assertNotIn(sat_05_dic, ana_dates)
        self.assertIn(sat_28_nov, ana_dates)
        self.assertIn(sat_12_dic, ana_dates)

        # Contraparte LUIS DIAZ vuelve a Secuencia Normal
        luis_row = df_res[(df_res['Supernumerary'] == 'LUIS DIAZ') & (df_res['Date'] == sat_12_dic)].iloc[0]
        self.assertEqual(luis_row['Classification'], 'Secuencia Normal')
        self.assertTrue(any(m['type'] == 'REEMPLAZAR' and m['new_name'] == 'LUIS DIAZ' and m['clasificacion'] == 'Secuencia Normal' for m in mods))

    def test_05_editar_a_secuencia_normal_replica_e_idempotencia(self):
        """Al cambiar una tarjeta existente (28 nov) a Secuencia Normal, replica al 12 dic+ y es idempotente."""
        sat_28_nov = datetime.date(2026, 11, 28)
        sat_05_dic = datetime.date(2026, 12, 5)
        sat_12_dic = datetime.date(2026, 12, 12)

        df_inicial = pd.DataFrame([
            {'Sheet': 'SABADOS 2026', 'Date': sat_28_nov, 'Supernumerary': 'CARLOS DIAZ', 'Excel_Row': 0, 'Excel_Col': 0, 'Classification': 'Secuencia Normal', 'Observation': 'Editado'},
            {'Sheet': 'SABADOS 2026', 'Date': sat_05_dic, 'Supernumerary': 'CARLOS DIAZ', 'Excel_Row': 0, 'Excel_Col': 0, 'Classification': 'Secuencia Normal', 'Observation': ''},
        ])

        mods1, df_res1, resumen1 = dp.planificar_replicacion_secuencia(
            df_shifts=df_inicial,
            doctor_name='CARLOS DIAZ',
            target_date=sat_28_nov,
            include_target=False,
            remove_opposite_from_date=sat_28_nov,
        )

        self.assertEqual([r['date'] for r in resumen1['removed_items']], [sat_05_dic])
        self.assertEqual(resumen1['added_dates'][0], sat_12_dic)
        self.assertNotIn(sat_28_nov, resumen1['added_dates'])

        # Segunda ejecución sobre df_res1 debe ser 100% no-op (idempotente)
        mods2, df_res2, resumen2 = dp.planificar_replicacion_secuencia(
            df_shifts=df_res1,
            doctor_name='CARLOS DIAZ',
            target_date=sat_28_nov,
            include_target=False,
            remove_opposite_from_date=sat_28_nov,
        )
        self.assertEqual(mods2, [])
        self.assertEqual(resumen2['added_dates'], [])
        self.assertEqual(resumen2['removed_items'], [])

    def test_06_integracion_ui_y_deshacer(self):
        """Verifica que dialogos.py, cuadricula_turnos.py y buscador.py usen el flujo unificado."""
        with open(os.path.join(PROJECT_DIR, "componentes", "dialogos.py"), "r", encoding="utf-8") as f:
            cod_d = f.read()
        self.assertIn("planificar_replicacion_secuencia", cod_d)
        self.assertIn("calcular_fechas_secuencia", cod_d)
        self.assertNotIn("if candidate.year == 2026:", cod_d)

        with open(os.path.join(PROJECT_DIR, "componentes", "cuadricula_turnos.py"), "r", encoding="utf-8") as f:
            cod_c = f.read()
        self.assertIn("planificar_replicacion_secuencia", cod_c)

        with open(os.path.join(PROJECT_DIR, "componentes", "buscador.py"), "r", encoding="utf-8") as f:
            cod_b = f.read()
        self.assertIn("added_items", cod_b)

    def test_07_previsualizacion_rapida_y_apertura_sin_doble_rerun(self):
        """Valida previsualizar_replicacion_secuencia, caché de médicos y callbacks on_click sin st.rerun()."""
        sat_28_nov = datetime.date(2026, 11, 28)
        sat_05_dic = datetime.date(2026, 12, 5)
        sat_12_dic = datetime.date(2026, 12, 12)

        df_inicial = pd.DataFrame([
            {'Sheet': 'SABADOS 2026', 'Date': sat_05_dic, 'Supernumerary': 'JUAN PEREZ', 'Classification': 'Secuencia Normal'},
            {'Sheet': 'SABADOS 2026', 'Date': sat_12_dic, 'Supernumerary': 'JUAN PEREZ', 'Classification': 'Secuencia Normal'},
        ])

        futuras, opp_count = dp.previsualizar_replicacion_secuencia(
            df_shifts=df_inicial,
            doctor_name='JUAN PEREZ',
            target_date=sat_28_nov,
            weeks_horizon=52,
        )
        self.assertEqual(opp_count, 1)
        self.assertNotIn(sat_12_dic, futuras)
        self.assertIn(datetime.date(2026, 12, 26), futuras)

        with open(os.path.join(PROJECT_DIR, "componentes", "cuadricula_turnos.py"), "r", encoding="utf-8") as f:
            cod_c = f.read()
        self.assertIn("on_click=_abrir_modal_agregar", cod_c)
        self.assertIn("on_click=_abrir_modal_remover", cod_c)
        self.assertIn("if pop_filtro.open:", cod_c)

        with open(os.path.join(PROJECT_DIR, "componentes", "dialogos.py"), "r", encoding="utf-8") as f:
            cod_d = f.read()
        self.assertIn("_allowed_doctors_cache", cod_d)
        self.assertIn("previsualizar_replicacion_secuencia", cod_d)

        with open(os.path.join(PROJECT_DIR, "estilos", "styles.py"), "r", encoding="utf-8") as f:
            cod_s = f.read()
        self.assertIn('btn_agregar_medico"] button:focus:not(:disabled)', cod_s)
        self.assertIn('dialogEnterSmooth', cod_s)

    def test_08_orden_por_defecto_a_a_la_z(self):
        """Verifica que las columnas se ordenen de la A a la Z por defecto (sin importar tildes)."""
        import streamlit as st
        from componentes import cuadricula_turnos as ct

        sat = datetime.date(2026, 11, 28)
        st.session_state.column_sorts = {}
        st.session_state.column_filters = {}

        df_dia = pd.DataFrame([
            {'Date': sat, 'Supernumerary': 'ZULMA PEREZ'},
            {'Date': sat, 'Supernumerary': 'ÁLVARO GÓMEZ'},
            {'Date': sat, 'Supernumerary': 'CARLOS DIAZ'},
        ])

        nombres = ct._nombres_unicos(df_dia)
        self.assertEqual(nombres, ['ÁLVARO GÓMEZ', 'CARLOS DIAZ', 'ZULMA PEREZ'])

        df_ord = ct._aplicar_filtro_orden(df_dia, sat)
        self.assertEqual(df_ord['Supernumerary'].tolist(), ['ÁLVARO GÓMEZ', 'CARLOS DIAZ', 'ZULMA PEREZ'])

        with open(os.path.join(PROJECT_DIR, "componentes", "cuadricula_turnos.py"), "r", encoding="utf-8") as f:
            cod_c = f.read()
        self.assertIn('st.session_state.column_sorts.get(sat_date, "asc")', cod_c)

    def test_09_drag_drop_puente_y_optimizacion_renderizado(self):
        """Verifica disparo atómico Enter en Drag & Drop, re-vinculación DOM y estilos sin saltos de borde."""
        with open(os.path.join(PROJECT_DIR, "componentes", "buscador.py"), "r", encoding="utf-8") as f:
            cod_b = f.read()
        self.assertIn("st-key-pop_turno_", cod_b)
        self.assertIn("__dd_reset__", cod_b)
        self.assertIn("dragChildrenBound", cod_b)
        self.assertIn("bridgeStyled", cod_b)
        self.assertIn("key: 'Enter'", cod_b)

        with open(os.path.join(PROJECT_DIR, "componentes", "cuadricula_turnos.py"), "r", encoding="utf-8") as f:
            cod_c = f.read()
        self.assertIn("dd_dialog_seq", cod_c)

        with open(os.path.join(PROJECT_DIR, "componentes", "dialogos.py"), "r", encoding="utf-8") as f:
            cod_d = f.read()
        self.assertIn("dd_action_{dd_seq}", cod_d)
        self.assertIn("grid-template-columns:repeat(3", cod_d)
        self.assertNotIn("Buscar Médico (nombre o cédula):", cod_d)
        self.assertNotIn("search_doc_add_", cod_d)

        with open(os.path.join(PROJECT_DIR, "estilos", "styles.py"), "r", encoding="utf-8") as f:
            cod_s = f.read()
        self.assertIn("outline: 2px dashed #0f9a9b", cod_s)
        self.assertNotIn(".saturday-col-blocked-sequence *", cod_s)

    def test_10_iconos_minimalistas_modales(self):
        """Verifica que dialogos.py use SVG minimalistas en lugar de emojis coloridos en las tarjetas del modal."""
        with open(os.path.join(PROJECT_DIR, "componentes", "dialogos.py"), "r", encoding="utf-8") as f:
            cod_d = f.read()
        self.assertIn("def _render_swap_summary_card(", cod_d)
        for emoji in ("📅", "👤", "🔄", "➔", "⇄", "⚠️", "🗑️"):
            self.assertNotIn(emoji, cod_d, f"El emoji {emoji} debe reemplazarse por un icono minimalista")

    def test_11_popover_sin_sobrescribir_transform_de_posicion(self):
        """Asegura que stPopoverBody no tenga animación propia para conservar su translate inline."""
        with open(os.path.join(PROJECT_DIR, "estilos", "styles.py"), "r", encoding="utf-8") as f:
            cod_s = f.read()
        self.assertIn("@keyframes popoverContentEnter", cod_s)
        self.assertIn("_CSS_MTIME", cod_s)
        self.assertIn("animation: none !important;", cod_s)
        self.assertNotIn("@keyframes popoverEnterSmooth", cod_s)
        with open(os.path.join(PROJECT_DIR, "app.py"), "r", encoding="utf-8") as f:
            cod_a = f.read()
        self.assertIn("importlib.reload(styles)", cod_a)

    def test_12_sin_aviso_duplicados_consolidados_en_cuadricula(self):
        """Asegura que el aviso de duplicados consolidados no se muestre en vista normal ni en admin."""
        with open(os.path.join(PROJECT_DIR, "componentes", "cuadricula_turnos.py"), "r", encoding="utf-8") as f:
            cod_c = f.read()
        self.assertNotIn("Se consolidaron", cod_c)
        self.assertNotIn("Cada médico aparece una sola vez por sábado.", cod_c)
        self.assertNotIn("merge_type", cod_c)


if __name__ == "__main__":
    unittest.main()
