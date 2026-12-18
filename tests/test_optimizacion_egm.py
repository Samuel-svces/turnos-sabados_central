"""
Pruebas de verificación para las optimizaciones EGM:
1. Reglas compactas AGREGAR_SEQ / ELIMINAR_SEQ y paridad total con expansión por fecha en load_data().
2. Resiliencia de caché en load_modifications() ante errores transitorios.
3. Reutilización de Session HTTP y reintento 429 dentro de Graph $batch en cliente_sharepoint.py.
4. Cola FIFO asíncrona con overlay en memoria (enqueue_modifications_async, flush_pending_sync).
5. Deshacer optimista sin recargar datos, confirmación inline sin doble rerun e inyección JS fuera de fragmento.
"""

import datetime
import os
import sys
import time
import unittest
from unittest.mock import MagicMock, patch

import pandas as pd

PROJECT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if PROJECT_DIR not in sys.path:
    sys.path.insert(0, PROJECT_DIR)

from modulos import cliente_sharepoint as gc
from modulos import procesador_datos as dp


class TestReglasCompactasYResiliencia(unittest.TestCase):
    def setUp(self):
        dp.load_modifications.clear()
        dp._LAST_GOOD_MODS = None
        dp._LAST_MODS_ERROR = None

    def test_01_compact_mods_equivale_a_expansion_en_load_data(self):
        sat_28_nov = datetime.date(2026, 11, 28)
        sat_05_dic = datetime.date(2026, 12, 5)
        sat_12_dic = datetime.date(2026, 12, 12)
        sat_19_dic = datetime.date(2026, 12, 19)

        df_base = pd.DataFrame([
            {
                'Sheet': 'SABADOS 2026', 'Month_Header': 'NOVIEMBRE', 'Date': sat_28_nov,
                'Year': 2026, 'Month': 11, 'Supernumerary': 'CARLOS DIAZ',
                'Excel_Row': 10, 'Excel_Col': 2, 'Header_Row': 5,
                'Observation': '', 'Classification': 'Secuencia Normal',
            },
            {
                'Sheet': 'SABADOS 2026', 'Month_Header': 'DICIEMBRE', 'Date': sat_05_dic,
                'Year': 2026, 'Month': 12, 'Supernumerary': 'ANA RUIZ',
                'Excel_Row': 10, 'Excel_Col': 3, 'Header_Row': 5,
                'Observation': '', 'Classification': 'Secuencia Normal',
            },
            {
                'Sheet': 'SABADOS 2026', 'Month_Header': 'DICIEMBRE', 'Date': sat_12_dic,
                'Year': 2026, 'Month': 12, 'Supernumerary': 'ANA RUIZ',
                'Excel_Row': 11, 'Excel_Col': 4, 'Header_Row': 5,
                'Observation': 'Comp', 'Classification': 'Compensación / Pago de turno',
            },
            {
                'Sheet': 'SABADOS 2026', 'Month_Header': 'DICIEMBRE', 'Date': sat_19_dic,
                'Year': 2026, 'Month': 12, 'Supernumerary': 'ANA RUIZ',
                'Excel_Row': 12, 'Excel_Col': 5, 'Header_Row': 5,
                'Observation': '', 'Classification': 'Secuencia Normal',
            },
        ])

        mods_full, df_expected, resumen = dp.planificar_replicacion_secuencia(
            df_shifts=df_base,
            doctor_name='ANA RUIZ',
            target_date=sat_28_nov,
            target_sheet='SABADOS 2026',
            observation='Ingreso ciclo',
            clasificacion='Secuencia Normal',
            weeks_horizon=52,
            include_target=True,
            remove_source_sequence_date=sat_05_dic,
        )
        compact = resumen['compact_mods']
        self.assertEqual(len(compact), 2)
        self.assertEqual([m['type'] for m in compact], ['ELIMINAR_SEQ', 'AGREGAR_SEQ'])
        self.assertGreater(len(mods_full), 20)

        rows_sp = []
        for idx, m in enumerate(compact, start=1):
            rows_sp.append({
                'ID': idx,
                'SHEET': m['sheet'],
                'DATE': m['date'],
                'ORIGINAL_NAME': m['original_name'],
                'NEW_NAME': m['new_name'],
                'ROW': m['row'],
                'COL': m['col'],
                'TYPE': m['type'],
                'OBSERVACIONES': m['observaciones'],
                'CLASIFICACION': m['clasificacion'],
                'TIMESTAMP': f'2026-11-28T10:00:0{idx}Z',
            })
        df_mods_sp = pd.DataFrame(rows_sp)

        with patch.object(dp, '_get_base_shifts_df', return_value=(df_base.copy(), [])), \
             patch.object(dp, 'load_modifications', return_value=df_mods_sp):
            df_replayed, _ = dp.load_data(None)

        ana_replayed = df_replayed[df_replayed['Supernumerary'] == 'ANA RUIZ'].copy()
        ana_expected = df_expected[df_expected['Supernumerary'] == 'ANA RUIZ'].copy()

        set_replayed = {
            (d, c, o)
            for d, c, o in zip(ana_replayed['Date'], ana_replayed['Classification'], ana_replayed['Observation'])
        }
        set_expected = {
            (d, c, o)
            for d, c, o in zip(ana_expected['Date'], ana_expected['Classification'], ana_expected['Observation'])
        }
        self.assertEqual(set_replayed, set_expected)
        # Compensación en 12 dic intacta y 28 nov conservó observación ancla
        self.assertIn((sat_12_dic, 'Compensación / Pago de turno', 'Comp'), set_replayed)
        self.assertIn((sat_28_nov, 'Secuencia Normal', 'Ingreso ciclo'), set_replayed)
        # La secuencia origen (05 dic y 19 dic) quedó limpia
        self.assertNotIn(sat_05_dic, {d for d, _, _ in set_replayed})
        self.assertNotIn(sat_19_dic, {d for d, _, _ in set_replayed})

    def test_02_eliminar_seq_restaura_contraparte_y_respeta_orden_cronologico(self):
        sat_1 = datetime.date(2026, 11, 28)
        sat_2 = datetime.date(2026, 12, 5)
        df_base = pd.DataFrame([
            {
                'Sheet': 'SABADOS 2026', 'Month_Header': 'NOVIEMBRE', 'Date': sat_1,
                'Year': 2026, 'Month': 11, 'Supernumerary': 'DOC A',
                'Excel_Row': 1, 'Excel_Col': 1, 'Header_Row': 1,
                'Observation': '', 'Classification': 'Cambio de turno con DOC B',
            },
            {
                'Sheet': 'SABADOS 2026', 'Month_Header': 'DICIEMBRE', 'Date': sat_2,
                'Year': 2026, 'Month': 12, 'Supernumerary': 'DOC B',
                'Excel_Row': 2, 'Excel_Col': 1, 'Header_Row': 1,
                'Observation': '', 'Classification': 'Cambio de turno con DOC A',
            },
        ])
        df_mods = pd.DataFrame([{
            'ID': 1, 'SHEET': 'SABADOS 2026', 'DATE': sat_1,
            'ORIGINAL_NAME': 'DOC A', 'NEW_NAME': '',
            'ROW': 0, 'COL': 0, 'TYPE': 'ELIMINAR_SEQ',
            'OBSERVACIONES': '', 'CLASIFICACION': 'Secuencia Normal',
        }])
        with patch.object(dp, '_get_base_shifts_df', return_value=(df_base, [])), \
             patch.object(dp, 'load_modifications', return_value=df_mods):
            df_out, _ = dp.load_data(None)

        self.assertEqual(len(df_out), 1)
        self.assertEqual(df_out.iloc[0]['Supernumerary'], 'DOC B')
        self.assertEqual(df_out.iloc[0]['Classification'], 'Secuencia Normal')

    def test_03_load_modifications_no_cachea_vacio_en_fallo_de_red(self):
        good_items = [{
            'id': '99', '_item_id': '99', 'TYPE': 'AGREGAR_SEQ', 'SHEET': 'SABADOS 2026',
            'FECHA': '2026-11-28T00:00:00Z', 'NEW_NAME': 'MEDICO TEST', 'ORIGINAL_NAME': '',
            'ROW': 52, 'COL': 1, 'CLASIFICACION': 'Secuencia Normal', 'OBSERVACIONES': '',
            'Created': '2026-11-28T10:00:00Z',
        }]
        with patch.object(dp, '_use_sharepoint', return_value=True), \
             patch.object(dp.gc, 'get_sharepoint_list_items', side_effect=[good_items, RuntimeError("Network glitch"), good_items]):
            df1 = dp.load_modifications(None)
            self.assertEqual(len(df1), 1)

            dp.load_modifications.clear()
            # Ante fallo, devuelve última lectura buena en lugar de cachear vacío
            df_err = dp.load_modifications(None)
            self.assertEqual(len(df_err), 1)

            # En la siguiente llamada (ya recuperada la red) no quedó cacheado ningún error
            df_rec = dp.load_modifications(None)
            self.assertEqual(len(df_rec), 1)


class TestBatchHttpYColaAsincrona(unittest.TestCase):
    def test_04_batch_reutiliza_sesion_y_reintenta_subrespuesta_429(self):
        import threading
        calls = []
        session_ids = []
        lock = threading.Lock()
        throttle_triggered = [False]

        class FakeResp:
            def __init__(self, status_code, payload):
                self.status_code = status_code
                self._payload = payload
                self.text = str(payload)
                self.headers = {}

            def json(self):
                return self._payload

        class FakeSession:
            def post(self, url, headers=None, json=None, timeout=None):
                reqs = json['requests']
                responses = []
                with lock:
                    session_ids.append(id(self))
                    calls.append(reqs)
                    for idx, r in enumerate(reqs):
                        if len(reqs) == 20 and idx == 19 and not throttle_triggered[0]:
                            throttle_triggered[0] = True
                            responses.append({
                                'id': r['id'], 'status': 429,
                                'headers': {'Retry-After': '0.01'}, 'body': {'error': 'throttle'}
                            })
                        else:
                            responses.append({'id': r['id'], 'status': 201, 'body': {'id': r['id']}})
                return FakeResp(200, {'responses': responses})

        fake_sess = FakeSession()
        fields_25 = [{'Title': f'DOC {i}', 'TYPE': 'AGREGAR'} for i in range(25)]

        with patch.object(gc, '_get_list_id', return_value='list-1'), \
             patch.object(gc, '_get_access_token', return_value='tok-x'), \
             patch.object(gc, 'SHAREPOINT_SITE_ID', 'site-1'), \
             patch.object(gc, '_get_thread_session', return_value=fake_sess), \
             patch('modulos.cliente_sharepoint.time.sleep', return_value=None):
            ok = gc.add_sharepoint_list_items_batch('modificaciones_sabados', fields_25)

        self.assertTrue(ok)
        self.assertEqual(sorted(len(c) for c in calls), [1, 5, 20])
        self.assertEqual(len(set(session_ids)), 1)
        # El helper de sesión thread-local devuelve la misma instancia dentro del mismo hilo
        self.assertIs(gc._get_thread_session(), gc._get_thread_session())

    def test_05_cola_fifo_y_overlay_inmediato_en_load_data(self):
        sat_target = datetime.date(2026, 12, 12)
        df_base = pd.DataFrame(columns=[
            'Sheet', 'Month_Header', 'Date', 'Year', 'Month', 'Supernumerary',
            'Excel_Row', 'Excel_Col', 'Header_Row', 'Observation', 'Classification'
        ])
        sent_titles = []

        def slow_batch(_key, fields_list):
            time.sleep(0.06)
            for f in fields_list:
                sent_titles.append(f['Title'])
            return True

        with patch.object(dp, '_use_sharepoint', return_value=True), \
             patch.object(dp.gc, 'add_sharepoint_list_items_batch', side_effect=slow_batch), \
             patch.object(dp, '_get_base_shifts_df', return_value=(df_base, [])), \
             patch.object(dp, 'load_modifications', return_value=pd.DataFrame(columns=dp._COLS_SABADOS)):
            dp.enqueue_modifications_async(None, [{
                'sheet': 'SABADOS 2026', 'date': sat_target, 'original_name': '',
                'new_name': 'PRIMERO', 'row': 0, 'col': 0, 'type': 'AGREGAR',
                'observaciones': '', 'clasificacion': 'Secuencia Normal',
            }])
            dp.enqueue_modifications_async(None, [{
                'sheet': 'SABADOS 2026', 'date': sat_target, 'original_name': '',
                'new_name': 'SEGUNDO', 'row': 0, 'col': 0, 'type': 'AGREGAR',
                'observaciones': '', 'clasificacion': 'Secuencia Normal',
            }])

            # Incluso antes de que el worker termine en SharePoint, load_data ve los cambios pendientes
            df_live, _ = dp.load_data(None)
            self.assertEqual(set(df_live['Supernumerary'].tolist()), {'PRIMERO', 'SEGUNDO'})

            flushed = dp.flush_pending_sync(timeout=5.0)
            self.assertTrue(flushed)
            self.assertEqual(sent_titles, ['PRIMERO', 'SEGUNDO'])
            self.assertEqual(dp.get_sync_status()['pending_ops'], 0)


class TestUiOptimizaciones(unittest.TestCase):
    def test_06_deshacer_optimista_sin_recargar_red(self):
        import streamlit as st
        from componentes import buscador

        sat = datetime.date(2026, 11, 28)
        st.session_state.shifts_df = pd.DataFrame(columns=[
            'Sheet', 'Month_Header', 'Date', 'Year', 'Month', 'Supernumerary',
            'Excel_Row', 'Excel_Col', 'Header_Row', 'Observation', 'Classification'
        ])
        st.session_state.last_action = {
            'action': 'ELIMINAR_SIMPLE',
            'excel_path': None,
            'sheet': 'SABADOS 2026',
            'date': sat,
            'doc': 'LUCIA VEGA',
            'obs': 'Obs',
            'clasificacion': 'Secuencia Normal',
            'deleted_items': [{
                'sheet': 'SABADOS 2026', 'date': sat, 'doc': 'LUCIA VEGA',
                'obs': 'Obs', 'clasificacion': 'Secuencia Normal',
            }],
        }
        cargar_spy = MagicMock()
        with patch.object(dp, 'enqueue_modifications_async', return_value=True) as mock_enq, \
             patch('streamlit.rerun') as mock_rerun:
            buscador._ejecutar_deshacer(cargar_spy)

        cargar_spy.assert_not_called()
        mock_enq.assert_called_once()
        mock_rerun.assert_called_once_with(scope="fragment")
        self.assertIsNone(st.session_state.last_action)
        self.assertEqual(st.session_state.shifts_df['Supernumerary'].tolist(), ['LUCIA VEGA'])

    def test_07_arquitectura_fragmentos_y_scripts_globales(self):
        with open(os.path.join(PROJECT_DIR, 'app.py'), 'r', encoding='utf-8') as f:
            cod_a = f.read()
        self.assertIn('inyectar_scripts_globales()', cod_a)
        self.assertIn('_importar_con_recarga', cod_a)

        with open(os.path.join(PROJECT_DIR, 'componentes', 'cuadricula_turnos.py'), 'r', encoding='utf-8') as f:
            cod_c = f.read()
        self.assertIn('st.rerun(scope="fragment")', cod_c)
        self.assertNotIn('sweetalert2', cod_c.lower())
        self.assertNotIn('isocalendar()[1] % 2', cod_c)
        self.assertIn('_inline_remover_turno', cod_c)

    def test_08_recarga_modulos_en_caliente_streamlit_cloud(self):
        import importlib
        import types
        from componentes import buscador as real_buscador

        stale_mod = types.ModuleType('componentes.buscador')
        stale_mod.__file__ = real_buscador.__file__
        # Módulo viejo sin inyectar_scripts_globales ni _USV_MOD_MTIME
        with patch.dict(sys.modules, {'componentes.buscador': stale_mod}):
            was_loaded = 'componentes.buscador' in sys.modules
            mod = importlib.import_module('componentes.buscador')
            cur_mtime = os.path.getmtime(mod.__file__)
            if was_loaded and getattr(mod, '_USV_MOD_MTIME', None) != cur_mtime:
                mod = importlib.reload(mod)
            mod._USV_MOD_MTIME = cur_mtime
            self.assertTrue(callable(getattr(mod, 'inyectar_scripts_globales', None)))

    def test_09_duplicacion_asincrona_y_prefetch_paralelo(self):
        sat_orig = datetime.date(2026, 12, 5)
        sat_dest = datetime.date(2026, 12, 19)
        to_delete = [{'sheet': 'SABADOS 2026', 'doctor': 'CARLOS DIAZ', 'row': 10, 'col': 2}]
        to_add = [{'doctor': 'ANA RUIZ', 'observation': 'Obs', 'classification': 'Secuencia Normal'}]

        with patch.object(dp, 'enqueue_modifications_async', return_value=True) as mock_enq, \
             patch.object(dp, 'save_modifications_batch') as mock_sync:
            ok = dp.duplicate_schedule_batch('mock.xlsx', 'SABADOS 2026', sat_dest, to_delete, to_add, async_mode=True)
            self.assertTrue(ok)
            mock_enq.assert_called_once()
            mock_sync.assert_not_called()

        self.assertTrue(dp._is_temp_or_test_excel(r'C:\Users\test\AppData\Local\Temp\test_foo.xlsx'))
        self.assertFalse(dp._is_temp_or_test_excel(None))

        dp._PREFETCHED_MODS_ITEMS = None
        with patch.object(dp, '_use_sharepoint', return_value=True), \
             patch.object(gc, 'is_sharepoint_configured', return_value=True), \
             patch.object(gc, '_get_access_token', return_value='tok'), \
             patch.object(dp, '_sync_consolidado_excel_cache', return_value=None) as m_ex, \
             patch.object(gc, 'get_sharepoint_list_items', return_value=[{'id': 'pf'}]) as m_mods:
            dp.prefetch_sharepoint_inicial(None)
            m_ex.assert_called_once_with(False)
            m_mods.assert_called_once_with(dp._KEY_SABADOS)
            self.assertEqual(dp._PREFETCHED_MODS_ITEMS, [{'id': 'pf'}])
        dp._PREFETCHED_MODS_ITEMS = None

    def test_10_sin_cuellos_css_y_batched_cards_cuadricula(self):
        with open(os.path.join(PROJECT_DIR, 'estilos', 'styles.py'), 'r', encoding='utf-8') as f:
            cod_s = f.read()
        self.assertNotIn(':root:has(', cod_s)
        self.assertNotIn('body:has(', cod_s)
        self.assertNotIn('div:has(.admin-login-btn-wrap)', cod_s)
        self.assertNotIn('.search-label', cod_s)
        self.assertEqual(cod_s.count('transition: all'), 0)
        self.assertLess(cod_s.count(':has('), 100)

        with open(os.path.join(PROJECT_DIR, 'componentes', 'cuadricula_turnos.py'), 'r', encoding='utf-8') as f:
            cod_c = f.read()
        self.assertNotIn('<style>', cod_c)
        self.assertIn('doc-admin-meta-batch', cod_c)
        self.assertIn("data-key='{pop_turn_key}'", cod_c)
        self.assertIn('async_mode=True', cod_c)

        with open(os.path.join(PROJECT_DIR, 'componentes', 'buscador.py'), 'r', encoding='utf-8') as f:
            cod_b = f.read()
        self.assertIn('resolverBotonesTarjetasAdmin', cod_b)
        self.assertNotIn('@keyframes spinPill', cod_b)

    def test_11_proyeccion_select_sharepoint_y_respaldo_400(self):
        resp_400 = MagicMock(status_code=400, text='Bad Request $select')
        resp_200 = MagicMock(status_code=200)
        resp_200.json.return_value = {
            'value': [{'id': '1', 'createdDateTime': '2026-12-01T00:00:00Z', 'fields': {'Title': '2026-12-05', 'NEW_NAME': 'ANA'}}]
        }
        mock_sess = MagicMock()
        mock_sess.get.side_effect = [resp_400, resp_200]
        with patch.object(gc, '_get_list_id', return_value='list-1'), \
             patch.object(gc, 'SHAREPOINT_SITE_ID', 'site-1'), \
             patch.object(gc, '_get_access_token', return_value='tok'), \
             patch.object(gc, '_get_session', return_value=mock_sess):
            items = gc.get_sharepoint_list_items('modificaciones_sabados')
        self.assertEqual(len(items), 1)
        self.assertEqual(items[0]['NEW_NAME'], 'ANA')
        self.assertEqual(items[0]['_item_id'], '1')
        self.assertEqual(mock_sess.get.call_count, 2)
        first_url = mock_sess.get.call_args_list[0][0][0]
        second_url = mock_sess.get.call_args_list[1][0][0]
        self.assertIn('$select=', first_url)
        self.assertNotIn('$select=', second_url)


if __name__ == '__main__':
    unittest.main()
