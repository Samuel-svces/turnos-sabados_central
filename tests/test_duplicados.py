"""
test_duplicados.py
------------------
Pruebas unitarias de la consolidación y validación anti-duplicados:
1. deduplicar_turnos_sabado: exactamente 1 turno por médico en cada sábado al cargar.
2. duplicate_schedule_batch: clon de sábado alineado por nombre, cero duplicados,
   conservación de nombres comunes, reemplazo de ranuras libres, agregados y
   eliminación de sobrantes (clon exacto), e idempotencia.
3. Consolidación integrada en load_data (atributo duplicados_consolidados).
"""

import os
import sys
import unittest
import datetime
from unittest.mock import patch

import pandas as pd

TEST_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_DIR = os.path.abspath(os.path.join(TEST_DIR, ".."))
if PROJECT_DIR not in sys.path:
    sys.path.insert(0, PROJECT_DIR)

from modulos import procesador_datos as dp


def _df_turnos(registros):
    base_cols = [
        'Sheet', 'Month_Header', 'Date', 'Year', 'Month', 'Supernumerary',
        'Excel_Row', 'Excel_Col', 'Header_Row', 'Observation', 'Classification'
    ]
    df = pd.DataFrame(registros)
    for col in base_cols:
        if col not in df.columns:
            df[col] = ''
    df['Excel_Row'] = pd.to_numeric(df['Excel_Row'], errors='coerce').fillna(0).astype(int)
    df['Excel_Col'] = pd.to_numeric(df['Excel_Col'], errors='coerce').fillna(0).astype(int)
    return df


class TestConsolidacionDuplicados(unittest.TestCase):

    def test_01_deduplicar_unico_por_sabado_last_wins(self):
        """Mismo médico repetido en el mismo sábado deja una sola fila (la última)."""
        sab = datetime.date(2026, 12, 5)
        df = _df_turnos([
            {'Date': sab, 'Supernumerary': 'JUAN PEREZ', 'Observation': 'Viejo', 'Classification': 'Secuencia Normal'},
            {'Date': sab, 'Supernumerary': 'JUAN PEREZ', 'Observation': 'Nuevo', 'Classification': 'Secuencia Normal'},
            {'Date': sab, 'Supernumerary': 'MARIA LOPEZ', 'Observation': '', 'Classification': 'Secuencia Normal'},
        ])
        df_limpio, removidos = dp.deduplicar_turnos_sabado(df)

        self.assertEqual(len(df_limpio), 2)
        nombres = df_limpio['Supernumerary'].tolist()
        self.assertEqual(nombres.count('JUAN PEREZ'), 1)
        self.assertEqual(nombres.count('MARIA LOPEZ'), 1)
        # La última fila prevalece
        juan = df_limpio[df_limpio['Supernumerary'] == 'JUAN PEREZ'].iloc[0]
        self.assertEqual(juan['Observation'], 'Nuevo')

        self.assertEqual(len(removidos), 1)
        self.assertEqual(removidos[0]['doctor'], 'JUAN PEREZ')
        self.assertEqual(removidos[0]['fecha'], sab)

    def test_02_no_consolida_sabados_distintos(self):
        """El mismo nombre en sábados distintos NO es duplicado y se conserva."""
        df = _df_turnos([
            {'Date': datetime.date(2026, 12, 5), 'Supernumerary': 'JUAN PEREZ'},
            {'Date': datetime.date(2026, 12, 19), 'Supernumerary': 'JUAN PEREZ'},
        ])
        df_limpio, removidos = dp.deduplicar_turnos_sabado(df)
        self.assertEqual(len(df_limpio), 2)
        self.assertEqual(len(removidos), 0)

    def test_03_normaliza_tildes_y_mayusculas(self):
        """Nombres iguales salvo tildes/mayúsculas se consolidan."""
        sab = datetime.date(2026, 12, 5)
        df = _df_turnos([
            {'Date': sab, 'Supernumerary': 'JOSE GARCÍA'},
            {'Date': sab, 'Supernumerary': 'jose garcia'},
        ])
        df_limpio, removidos = dp.deduplicar_turnos_sabado(df)
        self.assertEqual(len(df_limpio), 1)
        self.assertEqual(len(removidos), 1)

    def test_04_filas_invalidas_no_se_tocan(self):
        """Filas sin fecha o sin nombre no se consolidan entre sí."""
        df = _df_turnos([
            {'Date': None, 'Supernumerary': ''},
            {'Date': None, 'Supernumerary': ''},
        ])
        df_limpio, removidos = dp.deduplicar_turnos_sabado(df)
        self.assertEqual(len(df_limpio), 2)
        self.assertEqual(len(removidos), 0)


class TestDuplicarBotonSinDuplicados(unittest.TestCase):

    def _ejecutar_duplicar(self, fecha, destino, origen):
        """Ejecuta duplicate_schedule_batch capturando los mods generados."""
        with patch.object(dp, 'save_modifications_batch', return_value=True) as mock_save:
            dp.duplicate_schedule_batch(
                excel_path='EXCEL_TMP.xlsx',
                target_sheet='SABADOS 2026',
                target_date=fecha,
                shifts_to_delete_list=destino,
                shifts_to_add_list=origen,
            )
            mods = mock_save.call_args[0][1] if mock_save.called else []
        return mods

    def test_05_clon_sin_duplicar_nombres_comunes(self):
        """Origen A,B,C sobre destino B,D: B se conserva, D se reemplaza por A y C se agrega."""
        fecha = datetime.date(2026, 12, 5)
        destino = [
            {'sheet': 'SABADOS 2026', 'doctor': 'B MEDICO', 'row': 2, 'col': 1},
            {'sheet': 'SABADOS 2026', 'doctor': 'D MEDICO', 'row': 3, 'col': 1},
        ]
        origen = [
            {'doctor': 'A MEDICO', 'observation': '', 'classification': 'Secuencia Normal'},
            {'doctor': 'B MEDICO', 'observation': '', 'classification': 'Secuencia Normal'},
            {'doctor': 'C MEDICO', 'observation': '', 'classification': 'Secuencia Normal'},
        ]
        mods = self._ejecutar_duplicar(fecha, destino, origen)

        reemplazos = [m for m in mods if m['type'] == 'REEMPLAZAR']
        agregados = [m for m in mods if m['type'] == 'AGREGAR']
        eliminados = [m for m in mods if m['type'] == 'ELIMINAR']

        # D se reemplaza por A; B (común) no se toca
        self.assertEqual(len(reemplazos), 1)
        self.assertEqual(reemplazos[0]['original_name'], dp.normalize_name_no_accents('D MEDICO'))
        self.assertEqual(reemplazos[0]['new_name'], dp.normalize_name_no_accents('A MEDICO'))

        # C sobrante se agrega una sola vez
        self.assertEqual(len(agregados), 1)
        self.assertEqual(agregados[0]['new_name'], dp.normalize_name_no_accents('C MEDICO'))

        # Ninguna mutación toca ni duplica a B MEDICO
        nombres_tocados = [m.get('new_name') for m in mods] + [m.get('original_name') for m in mods]
        self.assertEqual(
            nombres_tocados.count(dp.normalize_name_no_accents('B MEDICO')), 0,
            "B ya estaba en el destino: no debe duplicarse ni reescribirse",
        )
        self.assertEqual(len(eliminados), 0)

    def test_06_origen_previamente_duplicado_se_deduplica(self):
        """Si el origen trae el mismo médico dos veces, solo se clona una."""
        fecha = datetime.date(2026, 12, 5)
        destino = [
            {'sheet': 'SABADOS 2026', 'doctor': 'X MEDICO', 'row': 2, 'col': 1},
        ]
        origen = [
            {'doctor': 'A MEDICO', 'observation': '', 'classification': 'Secuencia Normal'},
            {'doctor': 'A MEDICO', 'observation': '', 'classification': 'Secuencia Normal'},
        ]
        mods = self._ejecutar_duplicar(fecha, destino, origen)
        agregados_de_a = [
            m for m in mods
            if m['type'] == 'AGREGAR' and m.get('new_name') == dp.normalize_name_no_accents('A MEDICO')
        ]
        self.assertEqual(len(agregados_de_a), 0)
        # X se reemplaza por A (solo una ocurrencia de A en el resultado)
        reemplazos_de_a = [
            m for m in mods
            if m['type'] == 'REEMPLAZAR' and m.get('new_name') == dp.normalize_name_no_accents('A MEDICO')
        ]
        self.assertEqual(len(reemplazos_de_a), 1)

    def test_07_clon_exacto_elimina_sobrantes(self):
        """Destino con más ranuras que el origen: las ranuras sin médico del origen se eliminan."""
        fecha = datetime.date(2026, 12, 5)
        destino = [
            {'sheet': 'SABADOS 2026', 'doctor': 'A MEDICO', 'row': 2, 'col': 1},
            {'sheet': 'SABADOS 2026', 'doctor': 'B MEDICO', 'row': 3, 'col': 1},
            {'sheet': 'SABADOS 2026', 'doctor': 'C MEDICO', 'row': 4, 'col': 1},
        ]
        origen = [
            {'doctor': 'A MEDICO', 'observation': '', 'classification': 'Secuencia Normal'},
            {'doctor': 'B MEDICO', 'observation': '', 'classification': 'Secuencia Normal'},
        ]
        mods = self._ejecutar_duplicar(fecha, destino, origen)
        eliminados = [m for m in mods if m['type'] == 'ELIMINAR']
        reemplazos = [m for m in mods if m['type'] == 'REEMPLAZAR']
        # A y B son comunes (se respetan); C sobra y se elimina
        self.assertEqual([m['original_name'] for m in eliminados], [dp.normalize_name_no_accents('C MEDICO')])
        self.assertEqual(len(reemplazos), 0)

    def test_08_destino_duplicado_predefensa_elimina_redundante(self):
        """Si el destino ya trae el mismo nombre repetido, la ranura redundante se elimina."""
        fecha = datetime.date(2026, 12, 5)
        destino = [
            {'sheet': 'SABADOS 2026', 'doctor': 'B MEDICO', 'row': 2, 'col': 1},
            {'sheet': 'SABADOS 2026', 'doctor': 'B MEDICO', 'row': 3, 'col': 1},
        ]
        origen = [
            {'doctor': 'B MEDICO', 'observation': '', 'classification': 'Secuencia Normal'},
        ]
        mods = self._ejecutar_duplicar(fecha, destino, origen)
        eliminados = [m for m in mods if m['type'] == 'ELIMINAR']
        self.assertEqual(len(eliminados), 1)
        self.assertEqual(eliminados[0]['original_name'], dp.normalize_name_no_accents('B MEDICO'))

    def test_09_idempotencia_rerun_sin_mods_extra(self):
        """Ejecutar el clon dos veces sobre el mismo estado no produce cambios adicionales."""
        fecha = datetime.date(2026, 12, 5)
        destino = [
            {'sheet': 'SABADOS 2026', 'doctor': 'A MEDICO', 'row': 2, 'col': 1},
            {'sheet': 'SABADOS 2026', 'doctor': 'B MEDICO', 'row': 3, 'col': 1},
        ]
        origen = [
            {'doctor': 'A MEDICO', 'observation': '', 'classification': 'Secuencia Normal'},
            {'doctor': 'B MEDICO', 'observation': '', 'classification': 'Secuencia Normal'},
        ]
        mods_1 = self._ejecutar_duplicar(fecha, destino, origen)
        self.assertEqual(len(mods_1), 0, "Clon idéntico: no debe generar ninguna mutación")

        # Estado posterior a un clon: mismos nombres → segunda ejecución sin cambios
        destino_2 = [
            {'sheet': 'SABADOS 2026', 'doctor': 'A MEDICO', 'row': 2, 'col': 1},
            {'sheet': 'SABADOS 2026', 'doctor': 'B MEDICO', 'row': 3, 'col': 1},
            {'sheet': 'SABADOS 2026', 'doctor': 'C MEDICO', 'row': 4, 'col': 1},
        ]
        origen_2 = [
            {'doctor': 'A MEDICO', 'observation': '', 'classification': 'Secuencia Normal'},
            {'doctor': 'B MEDICO', 'observation': '', 'classification': 'Secuencia Normal'},
            {'doctor': 'C MEDICO', 'observation': '', 'classification': 'Secuencia Normal'},
        ]
        mods_2 = self._ejecutar_duplicar(fecha, destino_2, origen_2)
        self.assertEqual(len(mods_2), 0, "Clon idéntico: no debe generar ninguna mutación")


class TestLoadDataConsolidacion(unittest.TestCase):

    def test_10_atributo_duplicados_consolidados_inicializado(self):
        """load_data expone el contador de consolidados con estado inicial vacío."""
        self.assertEqual(getattr(dp.load_data, 'duplicados_consolidados', None), [])


if __name__ == '__main__':
    unittest.main()
