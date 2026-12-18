"""
data_processor.py — adaptado para SharePoint/OneDrive
------------------------------------------------------
Los dos archivos delta (MODIFICACIONES_SABADOS y MODIFICACIONES_PERSONAL) se leen y
escriben en SharePoint mediante graph_client.py.

El archivo maestro (TURNOS SABADOS.xlsx) sigue siendo de SOLO LECTURA: se descarga
por Graph API solo para cargar los turnos base, igual que en el despliegue anterior.

Cuando se ejecuta en local sin credenciales Azure configuradas, usa rutas de archivo
locales como fallback (comportamiento original).
"""

import pandas as pd
import streamlit as st
import openpyxl
import re
import datetime
import os
import io
import itertools
import pickle
import queue
import threading
import time
from collections import OrderedDict
from concurrent.futures import ThreadPoolExecutor

# ---------------------------------------------------------------------------
# Importación condicional del cliente de Graph API
# ---------------------------------------------------------------------------
try:
    from . import cliente_sharepoint as gc
except Exception:
    try:
        from modulos import cliente_sharepoint as gc
    except Exception:
        try:
            import graph_client as gc
        except Exception:
            gc = None

def _use_sharepoint() -> bool:
    try:
        if gc is not None:
            return gc.is_sharepoint_configured()
    except Exception:
        pass
    return False

MONTH_MAP = {
    'enero': 1, 'febrero': 2, 'marzo': 3, 'mrazo': 3,
    'abril': 4, 'mayo': 5, 'junio': 6, 'juniode': 6,
    'julio': 7, 'agosto': 8, 'septiembre': 9, 'setiembre': 9,
    'octubre': 10, 'noviembre': 11, 'diciembre': 12
}

MONTH_NAMES_SP = {
    1: 'ENERO', 2: 'FEBRERO', 3: 'MARZO', 4: 'ABRIL',
    5: 'MAYO', 6: 'JUNIO', 7: 'JULIO', 8: 'AGOSTO',
    9: 'SEPTIEMBRE', 10: 'OCTUBRE', 11: 'NOVIEMBRE', 12: 'DICIEMBRE'
}

def normalize_name_no_accents(text: str) -> str:
    """
    Normaliza texto eliminando tildes (acentos) y espacios múltiples o irregulares.
    Conserva la Ñ para nombres y apellidos colombianos (ej. MUÑOZ, PEÑA, BOLAÑOS).
    """
    if text is None or pd.isna(text):
        return ""
    s = str(text).strip().upper()
    trans = str.maketrans({
        'Á': 'A', 'É': 'E', 'Í': 'I', 'Ó': 'O', 'Ú': 'U', 'Ü': 'U',
        'À': 'A', 'È': 'E', 'Ì': 'I', 'Ò': 'O', 'Ù': 'U',
        'Â': 'A', 'Ê': 'E', 'Î': 'I', 'Ô': 'O', 'Û': 'U',
        'á': 'A', 'é': 'E', 'í': 'I', 'ó': 'O', 'ú': 'U', 'ü': 'U',
        'à': 'A', 'è': 'E', 'ì': 'I', 'ò': 'O', 'ù': 'U',
        'â': 'A', 'ê': 'E', 'î': 'I', 'ô': 'O', 'û': 'U',
    })
    s = s.translate(trans)
    s = re.sub(r'[\s\u00A0]+', ' ', s).strip()
    return s

# ---------------------------------------------------------------------------
# Directorio interno de caché (.cache/) para no ensuciar la raíz del proyecto
# ---------------------------------------------------------------------------
_CACHE_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".cache")
os.makedirs(_CACHE_DIR, exist_ok=True)

# ---------------------------------------------------------------------------
# Helpers de acceso a los archivos delta (SharePoint o local)
# ---------------------------------------------------------------------------

def _get_modifications_path(main_excel_path):
    if not main_excel_path:
        return None
    return os.path.join(os.path.dirname(main_excel_path), "MODIFICACIONES_SABADOS.xlsx")



def _load_wb_delta(file_key: str, local_path: str, sheet_title: str, cols: list):
    """
    Carga el workbook del archivo delta.
    - Si existe copia local en disco con datos, la abre directamente (0.5s en lugar de 9s por red).
    - Si no existe localmente pero está configurado SharePoint, descarga y crea la copia local.
    - Si no existe en ningún lado, crea un nuevo workbook con los encabezados.
    Devuelve (wb, ws).
    """
    if local_path and os.path.exists(local_path) and os.path.getsize(local_path) > 0:
        try:
            wb = openpyxl.load_workbook(local_path)
            if sheet_title in wb.sheetnames:
                ws = wb[sheet_title]
            else:
                ws = wb.create_sheet(title=sheet_title)
                ws.append(cols)
            return wb, ws
        except Exception as e_loc:
            print(f"Aviso al cargar copia local de {file_key}: {e_loc}")

    if _use_sharepoint():
        try:
            buf = gc.download_excel(file_key)
            if local_path:
                try:
                    with open(local_path, "wb") as f_loc:
                        f_loc.write(buf.getvalue())
                except Exception:
                    pass
            buf.seek(0)
            wb = openpyxl.load_workbook(buf)
        except Exception:
            wb = openpyxl.Workbook()
            ws = wb.active
            ws.title = sheet_title
            ws.append(cols)
            return wb, ws
            
        if sheet_title in wb.sheetnames:
            ws = wb[sheet_title]
        else:
            ws = wb.create_sheet(title=sheet_title)
            ws.append(cols)
        return wb, ws
    else:
        if not os.path.exists(local_path):
            wb = openpyxl.Workbook()
            ws = wb.active
            ws.title = sheet_title
            ws.append(cols)
            wb.save(local_path)
            wb.close()
        wb = openpyxl.load_workbook(local_path)
        if sheet_title in wb.sheetnames:
            ws = wb[sheet_title]
        else:
            ws = wb.create_sheet(title=sheet_title)
            ws.append(cols)
        return wb, ws


def _save_wb_delta(wb: openpyxl.Workbook, file_key: str, local_path: str):
    """
    Guarda el workbook del archivo delta.
    - Guarda en disco local de forma síncrona e instantánea.
    - Lanza la sincronización con SharePoint en segundo plano para persistencia en la nube
      sin bloquear la experiencia de usuario.
    """
    file_bytes = None
    if local_path:
        try:
            wb.save(local_path)
        except Exception as local_err:
            print(f"Aviso guardando copia local de delta {file_key}: {local_err}")

    # Ya no se sube MODIFICACIONES_SABADOS.xlsx a SharePoint porque toda la persistencia
    # se gestiona 100% directamente a través de la Lista de SharePoint.
    
    wb.close()


def _read_delta_df(file_key: str, local_path: str, sheet_title: str, cols: list) -> pd.DataFrame:
    """
    Lee el DataFrame del archivo delta (SharePoint o local).
    Prioriza la copia local en disco si existe para máxima velocidad de lectura (0.3s vs 9s).
    """
    if local_path and os.path.exists(local_path) and os.path.getsize(local_path) > 0:
        try:
            df = pd.read_excel(local_path, sheet_name=sheet_title)
            for c in cols:
                if c not in df.columns:
                    df[c] = None
            return df[cols].copy()
        except Exception:
            pass

    if _use_sharepoint():
        df_remote = pd.DataFrame(columns=cols)
        try:
            buf = gc.download_excel(file_key)
            if local_path:
                try:
                    with open(local_path, "wb") as f_loc:
                        f_loc.write(buf.getvalue())
                except Exception:
                    pass
            buf.seek(0)
            df_temp = pd.read_excel(buf, sheet_name=sheet_title)
            for c in cols:
                if c not in df_temp.columns:
                    df_temp[c] = None
            df_remote = df_temp[cols].copy()
        except Exception:
            pass
        return df_remote
    else:
        if not os.path.exists(local_path):
            return pd.DataFrame(columns=cols)
        try:
            df = pd.read_excel(local_path, sheet_name=sheet_title)
            for c in cols:
                if c not in df.columns:
                    df[c] = None
            return df[cols].copy()
        except Exception:
            return pd.DataFrame(columns=cols)


# ---------------------------------------------------------------------------
# Parsers de fechas (sin cambios)
# ---------------------------------------------------------------------------

def clean_month_year(header_str):
    if not isinstance(header_str, str):
        return None, None, None
    header_str = header_str.strip().lower()
    header_str = header_str.replace("mes:", "").replace(" de ", " ").strip()
    header_str = re.sub(r'\s+', ' ', header_str)
    parts = header_str.split(' ')
    if len(parts) >= 2:
        month_word = parts[0]
        year_str = parts[-1]
        month = MONTH_MAP.get(month_word, None)
        try:
            year = int(year_str)
            return month, year, month_word.upper()
        except ValueError:
            return None, None, None
    return None, None, None


def parse_date_cell(cell, expected_month, expected_year):
    if pd.isna(cell):
        return None
    if isinstance(cell, datetime.datetime):
        if cell.month == expected_month and cell.year == expected_year:
            return cell.date()
        if cell.day == expected_month and cell.year == expected_year:
            try:
                return datetime.date(expected_year, expected_month, cell.month)
            except Exception:
                pass
        return cell.date()
    cell_str = str(cell).strip().lower()
    if not cell_str or cell_str == '\xa0':
        return None
    match_slash = re.match(r'^(\d{1,2})[/-](\d{1,2})[/-](\d{4})$', cell_str)
    if match_slash:
        d, m, y = int(match_slash.group(1)), int(match_slash.group(2)), int(match_slash.group(3))
        if m != expected_month and d == expected_month:
            d, m = m, d
        try:
            return datetime.date(y, m, d)
        except ValueError:
            pass
    cell_str = re.sub(r'\s+', ' ', cell_str)
    day_match = re.search(r'\b(\d{1,2})\b', cell_str)
    if day_match:
        day = int(day_match.group(1))
        month = expected_month
        for m_name, m_val in MONTH_MAP.items():
            if m_name in cell_str:
                month = m_val
                break
        year = expected_year
        year_match = re.search(r'\b(202\d)\b', cell_str)
        if year_match:
            year = int(year_match.group(1))
        try:
            return datetime.date(year, month, day)
        except ValueError:
            pass
    return None


def parse_flat_date(cell):
    if pd.isna(cell):
        return None
    if isinstance(cell, datetime.datetime):
        return cell.date()
    if isinstance(cell, datetime.date):
        return cell
    cell_str = str(cell).strip()
    if not cell_str or cell_str == '\xa0':
        return None
    match_iso = re.match(r'^(\d{4})[/-](\d{1,2})[/-](\d{1,2})', cell_str)
    if match_iso:
        try:
            return datetime.date(int(match_iso.group(1)), int(match_iso.group(2)), int(match_iso.group(3)))
        except ValueError:
            pass
    match_slash = re.match(r'^(\d{1,2})[/-](\d{1,2})[/-](\d{4})', cell_str)
    if match_slash:
        try:
            return datetime.date(int(match_slash.group(3)), int(match_slash.group(2)), int(match_slash.group(1)))
        except ValueError:
            pass
    try:
        return pd.to_datetime(cell_str).date()
    except Exception:
        pass
    return None


# ---------------------------------------------------------------------------
# MODIFICACIONES_PERSONAL
# ---------------------------------------------------------------------------

@st.cache_data(show_spinner=False)
def load_personal_modifications(excel_path):
    # Descontinuado: El personal se lee directamente desde SharePoint BD PERSONAL (CONSOLIDADO 2026.xlsx)
    return pd.DataFrame()


# ---------------------------------------------------------------------------
# PLAN DE CONTINGENCIA: Personal Manual (Guardado en MODIFICACIONES_SABADOS.xlsx)
# ---------------------------------------------------------------------------

_COLS_MANUAL_PERSONAL = ['ID', 'CEDULA', 'NOMBRES_Y_APELLIDOS', 'CARGO', 'CELULAR', 'SEDE_CECO', 'STATUS', 'OBSERVACIONES', 'TIMESTAMP']
_SHEET_MANUAL_PERSONAL = 'PERSONAL_MANUAL'


@st.cache_data(show_spinner=False)
def load_manual_supernumeraries(excel_path=None):
    """
    Carga los médicos registrados manualmente por contingencia desde la pestaña 'PERSONAL_MANUAL'
    del archivo delta MODIFICACIONES_SABADOS.xlsx si existe copia local en disco.
    """
    if not excel_path:
        return pd.DataFrame()
    local_path = _get_modifications_path(excel_path)
    if not local_path or not os.path.exists(local_path):
        return pd.DataFrame()
    df = _read_delta_df(_KEY_SABADOS, local_path, _SHEET_MANUAL_PERSONAL, _COLS_MANUAL_PERSONAL)


    if df.empty:
        return df

    df['ID'] = pd.to_numeric(df['ID'], errors='coerce').fillna(0).astype(int)
    df['CEDULA'] = df['CEDULA'].astype(str).str.strip().apply(
        lambda x: str(int(float(x))) if str(x).replace('.0', '').isdigit() else str(x)
    )
    df['NOMBRES Y APELLIDOS'] = df['NOMBRES_Y_APELLIDOS'].fillna('').astype(str).str.strip().str.upper()
    df['CARGO'] = df['CARGO'].fillna('MEDICO GENERAL SUPERNUMERARIO').astype(str).str.strip().str.upper()
    df['CELULAR'] = df['CELULAR'].fillna('').astype(str).str.strip()
    df['SEDE / CECO'] = df['SEDE_CECO'].fillna('SUPERNUMERARIOS').astype(str).str.strip().str.upper()
    df['STATUS'] = df['STATUS'].fillna('ACTIVO').astype(str).str.strip().str.upper()
    df['OBSERVACIONES'] = df['OBSERVACIONES'].fillna('').astype(str).str.strip()
    
    return df[df['STATUS'] == 'ACTIVO'].sort_values(by='ID')


def save_manual_supernumerary(excel_path, doc_data):
    """
    Guarda un médico registrado manualmente por contingencia en la pestaña 'PERSONAL_MANUAL'
    de MODIFICACIONES_SABADOS.xlsx (sincronizado con SharePoint).
    """
    local_path = _get_modifications_path(excel_path)
    wb, ws = _load_wb_delta(_KEY_SABADOS, local_path, _SHEET_MANUAL_PERSONAL, _COLS_MANUAL_PERSONAL)

    # Verificar encabezados
    header = [ws.cell(row=1, column=c).value for c in range(1, ws.max_column + 1)]
    if 'OBSERVACIONES' not in header:
        ws.cell(row=1, column=ws.max_column + 1).value = 'OBSERVACIONES'
    if 'TIMESTAMP' not in header:
        ws.cell(row=1, column=ws.max_column + 1).value = 'TIMESTAMP'

    max_id = 0
    for r in range(2, ws.max_row + 1):
        val = ws.cell(row=r, column=1).value
        if val is not None:
            try:
                max_id = max(max_id, int(val))
            except ValueError:
                pass
    next_id = max_id + 1

    ws.append([
        next_id,
        str(doc_data.get('cedula', '')).strip(),
        str(doc_data.get('nombres_y_apellidos', '')).strip().upper(),
        str(doc_data.get('cargo', 'MEDICO GENERAL SUPERNUMERARIO')).strip().upper(),
        str(doc_data.get('celular', '')).strip(),
        str(doc_data.get('sede_ceco', 'SUPERNUMERARIOS')).strip().upper(),
        'ACTIVO',
        str(doc_data.get('observaciones', 'Registro manual contingencia')).strip(),
        datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    ])

    _save_wb_delta(wb, _KEY_SABADOS, local_path)
    load_manual_supernumeraries.clear()
    load_supernumeraries.clear()
    return next_id


def deactivate_manual_supernumerary(excel_path, cedula):
    """
    Marca un médico registrado manualmente como INACTIVO en la pestaña 'PERSONAL_MANUAL'.
    """
    local_path = _get_modifications_path(excel_path)
    wb, ws = _load_wb_delta(_KEY_SABADOS, local_path, _SHEET_MANUAL_PERSONAL, _COLS_MANUAL_PERSONAL)
    
    cedula_str = str(cedula).strip()
    header = [str(ws.cell(row=1, column=c).value).upper() for c in range(1, ws.max_column + 1)]
    ced_idx = header.index('CEDULA') + 1 if 'CEDULA' in header else 2
    status_idx = header.index('STATUS') + 1 if 'STATUS' in header else 7
    
    modified = False
    for r in range(2, ws.max_row + 1):
        cell_val = str(ws.cell(row=r, column=ced_idx).value).strip()
        if cell_val.replace('.0', '') == cedula_str.replace('.0', ''):
            ws.cell(row=r, column=status_idx).value = 'INACTIVO'
            modified = True
            
    if modified:
        _save_wb_delta(wb, _KEY_SABADOS, local_path)
        load_manual_supernumeraries.clear()
        load_supernumeraries.clear()
    return modified


# ---------------------------------------------------------------------------
# MODIFICACIONES_SABADOS
# ---------------------------------------------------------------------------

# ---------------------------------------------------------------------------
# MODIFICACIONES_SABADOS (SharePoint List + Fallback Local)
# ---------------------------------------------------------------------------

_COLS_SABADOS = ['ID', 'SHEET', 'DATE', 'ORIGINAL_NAME', 'NEW_NAME',
                 'ROW', 'COL', 'TYPE', 'OBSERVACIONES', 'CLASIFICACION', 'TIMESTAMP']
_SHEET_SABADOS = 'MODIFICACIONES'
_KEY_SABADOS   = 'modificaciones_sabados'
_ALLOWED_MOD_TYPES = ('AGREGAR', 'REEMPLAZAR', 'ELIMINAR', 'AGREGAR_SEQ', 'ELIMINAR_SEQ')


def _mod_to_sharepoint_fields(mod_data: dict) -> dict:
    """Convierte un diccionario de mutación interna al esquema de campos de la Lista SharePoint."""
    m_type = str(mod_data.get('type', '')).strip().upper()
    date_val = mod_data.get('date')
    d_iso = None
    if isinstance(date_val, (datetime.date, datetime.datetime)):
        d_iso = date_val.strftime('%Y-%m-%dT00:00:00Z')
    elif date_val:
        try:
            d_iso = pd.to_datetime(date_val).strftime('%Y-%m-%dT00:00:00Z')
        except Exception:
            pass

    doc_title = (mod_data.get('new_name') or mod_data.get('original_name') or 'TURNO').strip().upper()
    fields = {
        'Title': doc_title,
        'ORIGINAL_NAME': str(mod_data.get('original_name', '')).strip().upper(),
        'NEW_NAME': str(mod_data.get('new_name', '')).strip().upper(),
        'TYPE': m_type,
        'SHEET': mod_data.get('sheet', 'SABADOS 2026'),
        'CLASIFICACION': str(mod_data.get('clasificacion', 'Secuencia Normal')).strip(),
        'OBSERVACIONES': str(mod_data.get('observaciones', '')).strip(),
        'ROW': int(mod_data.get('row', 0) or 0),
        'COL': int(mod_data.get('col', 0) or 0),
    }
    if d_iso:
        fields['FECHA'] = d_iso
    return fields


_PREFETCH_LOCK = threading.Lock()
_PREFETCHED_MODS_ITEMS = None
_CONSOLIDADO_RUNTIME_META = {"version": None, "checked_at": 0.0}
_PARSED_SUPER_MEM = {"version": None, "sheet": None, "df": None}
_PREVIEW_DOC_INDEX_CACHE = {"key": None, "index": {}}


def _is_temp_or_test_excel(excel_path) -> bool:
    return bool(excel_path and any(kw in str(excel_path).lower() for kw in ("tmp", "temp", "test")))


def _fetch_modifications_sharepoint_rows():
    global _PREFETCHED_MODS_ITEMS
    items = None
    with _PREFETCH_LOCK:
        if _PREFETCHED_MODS_ITEMS is not None:
            items = _PREFETCHED_MODS_ITEMS
            _PREFETCHED_MODS_ITEMS = None
    if items is None:
        items = gc.get_sharepoint_list_items(_KEY_SABADOS)
    records = []
    for it in items:
        m_type = str(it.get('TYPE', '')).strip().upper()
        if m_type not in _ALLOWED_MOD_TYPES:
            continue

        row_val = int(pd.to_numeric(it.get('ROW', 0), errors='coerce') or 0)
        col_val = int(pd.to_numeric(it.get('COL', 0), errors='coerce') or 0)

        raw_date = it.get('FECHA')
        parsed_date = None
        if raw_date:
            try:
                parsed_date = pd.to_datetime(raw_date).date()
            except Exception:
                pass

        item_id_raw = it.get('id', it.get('_item_id', 0))
        item_id_num = int(pd.to_numeric(item_id_raw, errors='coerce') or 0)
        created_raw = str(it.get('Created', it.get('Modified', '')))

        records.append({
            'ID': item_id_num,
            'SHEET': str(it.get('SHEET', 'SABADOS 2026')).strip(),
            'DATE': parsed_date,
            'ORIGINAL_NAME': str(it.get('ORIGINAL_NAME', '')).strip().upper(),
            'NEW_NAME': str(it.get('NEW_NAME', '')).strip().upper(),
            'ROW': row_val,
            'COL': col_val,
            'TYPE': m_type,
            'OBSERVACIONES': str(it.get('OBSERVACIONES', '')).strip(),
            'CLASIFICACION': str(it.get('CLASIFICACION', 'Secuencia Normal')).strip(),
            'TIMESTAMP': created_raw,
            'Created_dt': pd.to_datetime(created_raw, errors='coerce') if created_raw else pd.Timestamp.min,
            '_item_id': str(it.get('_item_id', ''))
        })

    df = pd.DataFrame(records)
    if not df.empty:
        df['ID'] = df['ID'].fillna(0).astype(int)
        df['ROW'] = df['ROW'].fillna(0).astype(int)
        df['COL'] = df['COL'].fillna(0).astype(int)
        df = df.sort_values(by=['Created_dt', 'ID']).reset_index(drop=True)
        return df
    return pd.DataFrame(columns=_COLS_SABADOS)


_LAST_GOOD_MODS = None
_LAST_MODS_ERROR = None


@st.cache_data(ttl=300, show_spinner=False)
def _load_modifications_sp_cached(excel_path=None):
    # Deja propagar excepciones de red para que @st.cache_data nunca cachee un DataFrame vacío erróneo.
    return _fetch_modifications_sharepoint_rows()


def load_modifications(excel_path=None):
    """
    Carga todas las modificaciones de turnos desde SharePoint 'MODIFICACIONES_SABADOS'.
    Soporta AGREGAR, REEMPLAZAR, ELIMINAR, AGREGAR_SEQ y ELIMINAR_SEQ.
    Evita cachear un DataFrame vacío ante errores transitorios conservando la última lectura válida.
    """
    global _LAST_GOOD_MODS, _LAST_MODS_ERROR
    if _use_sharepoint():
        try:
            df = _load_modifications_sp_cached(excel_path)
            _LAST_GOOD_MODS = df.copy()
            _LAST_MODS_ERROR = None
            return df
        except Exception as e_sp:
            _LAST_MODS_ERROR = str(e_sp)
            print(f"Error consultando Lista de SharePoint: {e_sp}")
            if _LAST_GOOD_MODS is not None:
                return _LAST_GOOD_MODS.copy()

    return pd.DataFrame(columns=_COLS_SABADOS)


load_modifications.clear = _load_modifications_sp_cached.clear


class _SyncCoordinator:
    """Cola FIFO en segundo plano para escrituras a SharePoint con overlay optimista."""

    def __init__(self):
        self._lock = threading.Lock()
        self._queue = queue.Queue()
        self._pending_ops = OrderedDict()
        self._failed_ops = []
        self._op_seq = itertools.count(1)
        self._version = 0
        self._in_flight = 0
        self._last_error = None
        self._worker = None

    def _ensure_worker(self):
        if self._worker is None or not self._worker.is_alive():
            self._worker = threading.Thread(
                target=self._worker_loop,
                name="SharePointSyncWorker",
                daemon=True,
            )
            self._worker.start()

    def _worker_loop(self):
        while True:
            task = self._queue.get()
            if task is None:
                self._queue.task_done()
                break
            op_id, _excel_path, valid_mods, batch_fields = task
            with self._lock:
                self._in_flight += 1
            try:
                gc.add_sharepoint_list_items_batch(_KEY_SABADOS, batch_fields)
                with self._lock:
                    self._version += 1
                    load_modifications.clear()
                    self._pending_ops.pop(op_id, None)
                    self._last_error = None
            except Exception as exc:
                print(f"Error en sincronización asíncrona SharePoint (op {op_id}): {exc}")
                with self._lock:
                    self._last_error = str(exc)
                    self._failed_ops.append((op_id, _excel_path, valid_mods, batch_fields))
            finally:
                with self._lock:
                    self._in_flight = max(0, self._in_flight - 1)
                self._queue.task_done()

    def enqueue(self, excel_path, valid_mods):
        batch_fields = [_mod_to_sharepoint_fields(m) for m in valid_mods]
        op_id = next(self._op_seq)
        with self._lock:
            self._pending_ops[op_id] = [dict(m) for m in valid_mods]
            self._last_error = None
            self._ensure_worker()
            self._queue.put((op_id, excel_path, valid_mods, batch_fields))
        return op_id

    def snapshot_with_version(self):
        with self._lock:
            flat_mods = []
            for mods in self._pending_ops.values():
                flat_mods.extend(mods)
            return self._version, flat_mods

    def flush(self, timeout=15.0):
        """Espera a que la cola FIFO termine y reintenta operaciones fallidas pendientes."""
        deadline = datetime.datetime.now().timestamp() + max(0.1, float(timeout))
        while datetime.datetime.now().timestamp() < deadline:
            with self._lock:
                q_empty = self._queue.empty()
                in_flight = self._in_flight
                has_failed = bool(self._failed_ops)
            if q_empty and in_flight == 0:
                if has_failed and _use_sharepoint():
                    with self._lock:
                        retry_list = list(self._failed_ops)
                        self._failed_ops.clear()
                    still_failed = []
                    for op_id, x_path, v_mods, b_fields in retry_list:
                        try:
                            gc.add_sharepoint_list_items_batch(_KEY_SABADOS, b_fields)
                            with self._lock:
                                self._version += 1
                                load_modifications.clear()
                                self._pending_ops.pop(op_id, None)
                                self._last_error = None
                        except Exception as exc:
                            with self._lock:
                                self._last_error = str(exc)
                            still_failed.append((op_id, x_path, v_mods, b_fields))
                    if still_failed:
                        with self._lock:
                            self._failed_ops.extend(still_failed)
                        return False
                return True
            import time
            time.sleep(0.05)
        return False

    def status(self):
        with self._lock:
            return {
                'pending_ops': len(self._pending_ops),
                'in_flight': self._in_flight,
                'failed_ops': len(self._failed_ops),
                'last_error': self._last_error or _LAST_MODS_ERROR,
            }


_SYNC_COORDINATOR = _SyncCoordinator()


@st.cache_resource(show_spinner=False)
def _get_sync_coordinator():
    return _SYNC_COORDINATOR


def enqueue_modifications_async(excel_path, mods_list):
    """
    Encola mutaciones válidas para escritura FIFO en segundo plano en SharePoint sin bloquear la UI.
    Las mutaciones quedan visibles de inmediato en load_data() mediante el overlay en memoria.
    """
    valid_mods = [
        m for m in (mods_list or [])
        if str(m.get('type', '')).strip().upper() in _ALLOWED_MOD_TYPES
    ]
    if not valid_mods:
        return True

    if _use_sharepoint():
        _get_sync_coordinator().enqueue(excel_path, valid_mods)
    else:
        load_modifications.clear()
    return True


def flush_pending_sync(timeout=15.0) -> bool:
    """Drena escrituras asíncronas pendientes antes de una recarga completa desde SharePoint."""
    if not _use_sharepoint():
        return True
    return _get_sync_coordinator().flush(timeout=timeout)


def get_sync_status() -> dict:
    """Devuelve estado actual de la cola de sincronización asíncrona con SharePoint."""
    return _get_sync_coordinator().status()


def save_modification(excel_path, mod_data):
    """
    Guarda una modificación (Cambio de Turno, Agregado, Eliminado o regla compacta)
    directamente en la Lista de SharePoint 'MODIFICACIONES_SABADOS'.
    """
    m_type = mod_data.get('type', '').strip().upper()
    if m_type not in _ALLOWED_MOD_TYPES:
        return False

    fields = _mod_to_sharepoint_fields(mod_data)

    if _use_sharepoint():
        gc.add_sharepoint_list_item(_KEY_SABADOS, fields)

    load_modifications.clear()
    return True


def save_modifications_batch(excel_path, mods_list):
    """
    Guarda una lista de modificaciones en lote directamente en SharePoint 'MODIFICACIONES_SABADOS'.
    Soporta AGREGAR, REEMPLAZAR, ELIMINAR, AGREGAR_SEQ y ELIMINAR_SEQ.
    """
    valid_mods = [
        m for m in mods_list
        if m.get('type', '').strip().upper() in _ALLOWED_MOD_TYPES
    ]

    if not valid_mods:
        return True

    batch_fields = [_mod_to_sharepoint_fields(m) for m in valid_mods]

    if _use_sharepoint():
        gc.add_sharepoint_list_items_batch(_KEY_SABADOS, batch_fields)

    load_modifications.clear()
    return True


# ---------------------------------------------------------------------------
# Carga del Excel maestro (solo lectura — igual que el despliegue anterior)
# ---------------------------------------------------------------------------

def _find_sheet(sheet_names, target_patterns):
    """Busca una hoja en una lista de nombres de hojas según una lista de patrones."""
    for pattern in target_patterns:
        pat_clean = normalize_name_no_accents(pattern).upper().replace(" ", "")
        for s in sheet_names:
            s_clean = normalize_name_no_accents(s).upper().replace(" ", "")
            if pat_clean in s_clean or s_clean in pat_clean:
                return s
    return None


def _sync_consolidado_excel_cache(force_refresh: bool = False):
    """Descarga/valida metadata de CONSOLIDADO CONEXION una sola vez y devuelve (xl, version_key)."""
    cache_file = os.path.join(_CACHE_DIR, "CONSOLIDADO_CONEXION_cached.xlsx")
    meta_file = os.path.join(_CACHE_DIR, "CONSOLIDADO_CONEXION_cached_meta.txt")

    if force_refresh:
        parsed_cache = os.path.join(_CACHE_DIR, "CONSOLIDADO_PARSED_cache.pkl")
        for f_del in [cache_file, meta_file, parsed_cache, os.path.join(_CACHE_DIR, "temp_read_CONSOLIDADO CONEXION.xlsx")]:
            if os.path.exists(f_del):
                try:
                    os.remove(f_del)
                except Exception:
                    pass
        with _PREFETCH_LOCK:
            _CONSOLIDADO_RUNTIME_META["version"] = None
            _CONSOLIDADO_RUNTIME_META["checked_at"] = 0.0
            _PARSED_SUPER_MEM["version"] = None
            _PARSED_SUPER_MEM["sheet"] = None
            _PARSED_SUPER_MEM["df"] = None

    now_mono = time.monotonic()
    with _PREFETCH_LOCK:
        recent_ver = _CONSOLIDADO_RUNTIME_META["version"]
        recent_age = now_mono - float(_CONSOLIDADO_RUNTIME_META["checked_at"] or 0.0)

    remote_version = None
    if not force_refresh and recent_ver and recent_age < 15.0 and os.path.exists(cache_file):
        remote_version = recent_ver
    else:
        remote_meta = gc.get_file_metadata("consolidado_conexion")
        remote_last_mod = remote_meta.get("lastModifiedDateTime", "")
        remote_size = remote_meta.get("size", 0)
        remote_version = f"{remote_last_mod}|{remote_size}"
        with _PREFETCH_LOCK:
            _CONSOLIDADO_RUNTIME_META["version"] = remote_version
            _CONSOLIDADO_RUNTIME_META["checked_at"] = time.monotonic()

    use_cached = False
    if not force_refresh and os.path.exists(cache_file) and os.path.exists(meta_file):
        try:
            with open(meta_file, "r", encoding="utf-8") as f:
                if f.read().strip() == remote_version:
                    use_cached = True
        except Exception:
            pass

    if use_cached:
        return cache_file, remote_version

    buf = gc.download_excel("consolidado_conexion")
    try:
        buf.seek(0)
        tmp_cache = cache_file + ".tmp"
        with open(tmp_cache, "wb") as f:
            f.write(buf.getvalue())
        os.replace(tmp_cache, cache_file)
        with open(meta_file, "w", encoding="utf-8") as f:
            f.write(remote_version)
    except Exception as cache_err:
        print(f"Error escribiendo caché de consolidado: {cache_err}")

    buf.seek(0)
    return buf, remote_version


def prefetch_sharepoint_inicial(excel_path=None):
    """
    Precalienta token MSAL y ejecuta en paralelo la consulta de CONSOLIDADO CONEXION
    y la lista MODIFICACIONES_SABADOS antes de parsear en memoria.
    """
    global _PREFETCHED_MODS_ITEMS
    if not _use_sharepoint() or _is_temp_or_test_excel(excel_path):
        return
    try:
        gc._get_access_token()
        with ThreadPoolExecutor(max_workers=2) as pool:
            fut_excel = pool.submit(_sync_consolidado_excel_cache, False)
            fut_mods = pool.submit(gc.get_sharepoint_list_items, _KEY_SABADOS)
            try:
                fut_excel.result()
            except Exception as e_ex:
                print(f"Aviso prefetch consolidado: {e_ex}")
            try:
                items = fut_mods.result()
                with _PREFETCH_LOCK:
                    _PREFETCHED_MODS_ITEMS = items
            except Exception as e_mod:
                print(f"Aviso prefetch lista SharePoint: {e_mod}")
    except Exception as e_pf:
        print(f"Aviso prefetch SharePoint inicial: {e_pf}")


@st.cache_resource(ttl=600, show_spinner=False)
def _open_consolidado_conexion(excel_path=None):
    """
    Devuelve un pd.ExcelFile del nuevo archivo CONSOLIDADO CONEXION.
    Prioriza SharePoint Graph API directo mediante 'consolidado_conexion' y utiliza caché local.
    """
    cache_file = os.path.join(_CACHE_DIR, "CONSOLIDADO_CONEXION_cached.xlsx")
    force_refresh = False
    try:
        force_refresh = st.session_state.pop("force_refresh_personal", False) or st.session_state.pop("force_refresh_consolidado", False)
    except Exception:
        pass

    # 1. Si se pasa explícitamente un archivo temporal de pruebas unitarias
    if excel_path and os.path.exists(excel_path) and _is_temp_or_test_excel(excel_path):
        try:
            return pd.ExcelFile(excel_path)
        except Exception:
            pass

    # 2. Prioridad: Conexión directa a SharePoint Graph API si está configurado
    if _use_sharepoint():
        try:
            source, _ver = _sync_consolidado_excel_cache(force_refresh=force_refresh)
            return pd.ExcelFile(source)
        except Exception as e:
            if not force_refresh and os.path.exists(cache_file):
                return pd.ExcelFile(cache_file)
            print(f"Aviso al descargar desde SharePoint Graph: {e}")

    # 2. Fallback solo si SharePoint no está configurado o falla
    if excel_path and os.path.exists(excel_path) and "CONSOLIDADO_CONEXION_cached" not in excel_path and "TURNOS_SABADOS_cached" not in excel_path:
        try:
            return pd.ExcelFile(excel_path)
        except Exception:
            pass

    # Fallback local
    candidate_paths = [
        excel_path,
        os.path.join(os.path.dirname(__file__), "CONSOLIDADO CONEXION.xlsx"),
        "CONSOLIDADO CONEXION.xlsx",
        os.path.join(_CACHE_DIR, "CONSOLIDADO_CONEXION_cached.xlsx"),
        os.path.join(os.path.dirname(__file__), "CONSOLIDADO 2026.xlsx"),
        "CONSOLIDADO 2026.xlsx",
        os.path.join(_CACHE_DIR, "CONSOLIDADO_2026_cached.xlsx"),
        os.path.join(os.path.dirname(__file__), "backups", "CONSOLIDADO_2026_cached.xlsx"),
        os.path.join(os.path.dirname(__file__), "TURNOS SABADOS.xlsx"),
        "TURNOS SABADOS.xlsx",
        cache_file
    ]
    for cp in candidate_paths:
        if cp and os.path.exists(cp) and os.path.getsize(cp) > 0:
            try:
                return pd.ExcelFile(cp)
            except Exception:
                pass

    raise FileNotFoundError("No se pudo cargar el archivo Excel maestro ni desde SharePoint ni desde rutas locales.")

_open_master_excel = _open_consolidado_conexion



@st.cache_data(ttl=3600, show_spinner=False)
def _get_base_shifts_df(excel_path):
    parsed_cache_path = os.path.join(_CACHE_DIR, "CONSOLIDADO_PARSED_cache.pkl")
    can_use_parsed_disk = _use_sharepoint() and not _is_temp_or_test_excel(excel_path)
    if can_use_parsed_disk:
        with _PREFETCH_LOCK:
            cur_ver = _CONSOLIDADO_RUNTIME_META.get("version")
        if cur_ver and os.path.exists(parsed_cache_path):
            try:
                with open(parsed_cache_path, "rb") as pf:
                    bundle = pickle.load(pf)
                if isinstance(bundle, dict) and bundle.get("version") == cur_ver:
                    with _PREFETCH_LOCK:
                        _PARSED_SUPER_MEM["version"] = cur_ver
                        _PARSED_SUPER_MEM["sheet"] = bundle.get("sheet_super")
                        _PARSED_SUPER_MEM["df"] = bundle.get("df_super_sheet")
                    return bundle["df_shifts"].copy(), list(bundle["errors"])
            except Exception:
                pass

    xl = _open_consolidado_conexion(excel_path)
    all_shifts = []
    errors = []

    # 1. Identificar si están las hojas del nuevo CONSOLIDADO CONEXION
    sheet_consol = _find_sheet(xl.sheet_names, [
        "CONSOLIDADO 2026 HISTORICO",
        "CONSOLIDADO 20206 HISTORICO",
        "CONSOLIDADO HISTORICO"
    ])
    sheet_super = _find_sheet(xl.sheet_names, [
        "SUPERNUMERARIO 2026 HISTORICO",
        "SUPERNUMERARIO 20206 HISTORICO",
        "SUPERNUMERARIOS HISTORICO",
        "SUPERNUMERARIOS"
    ])

    if sheet_consol and sheet_super:
        # Modo Nuevo: Validación de turnos a partir de las dos hojas históricas
        df_super_sheet = pd.read_excel(xl, sheet_name=sheet_super)
        df_consol = pd.read_excel(xl, sheet_name=sheet_consol)

        with _PREFETCH_LOCK:
            cur_ver = _CONSOLIDADO_RUNTIME_META.get("version")
            _PARSED_SUPER_MEM["version"] = cur_ver
            _PARSED_SUPER_MEM["sheet"] = sheet_super
            _PARSED_SUPER_MEM["df"] = df_super_sheet

        # Mapear columnas en SUPERNUMERARIO 2026 HISTORICO
        col_nombre_super = None
        col_restr_super = None
        col_fecha_super = None
        for c in df_super_sheet.columns:
            c_norm = normalize_name_no_accents(str(c)).upper().strip()
            if c_norm in ("NOMBRE", "NOMBRES", "PROFESIONAL", "NOMBRES Y APELLIDOS", "NOMBRE SUPER"):
                col_nombre_super = c
            elif "NOMBRE" in c_norm and not col_nombre_super:
                col_nombre_super = c
            if "RESTRIC" in c_norm:
                col_restr_super = c
            if "FECHA" in c_norm and not col_fecha_super:
                col_fecha_super = c

        base_date = datetime.date(2026, 10, 31)
        target_07 = base_date + datetime.timedelta(days=7)

        # Mapa de restricciones del 31 de Octubre y general (lectura columnar sin iterrows)
        super_restriction_map_31 = {}
        super_restriction_map_general = {}
        n_sup = len(df_super_sheet)
        sup_names_l = df_super_sheet[col_nombre_super].tolist() if col_nombre_super else [None] * n_sup
        sup_restr_l = df_super_sheet[col_restr_super].tolist() if col_restr_super else [None] * n_sup
        sup_fecha_l = df_super_sheet[col_fecha_super].tolist() if col_fecha_super else [None] * n_sup

        for raw_name, raw_restr, raw_f in zip(sup_names_l, sup_restr_l, sup_fecha_l):
            if pd.notna(raw_name):
                doc_n = normalize_name_no_accents(str(raw_name)).strip().upper()
                if doc_n:
                    restr_val = normalize_name_no_accents(str(raw_restr)).strip().lower() if pd.notna(raw_restr) else ""
                    super_restriction_map_general[doc_n] = restr_val

                    if pd.notna(raw_f):
                        f_sup = parse_flat_date(raw_f)
                        if not f_sup:
                            try:
                                f_sup = pd.to_datetime(raw_f, errors='coerce').date()
                            except Exception:
                                pass
                        if f_sup == base_date:
                            super_restriction_map_31[doc_n] = restr_val

        # Mapear columnas en CONSOLIDADO 2026 HISTORICO
        col_fecha = None
        col_super = None
        col_obs = None
        col_restr_consol = None
        for c in df_consol.columns:
            c_norm = normalize_name_no_accents(str(c)).upper().strip()
            if "FECHA" in c_norm and "CUBRIMIENTO" in c_norm:
                col_fecha = c
            elif "FECHA" in c_norm and not col_fecha:
                col_fecha = c
            if "NOMBRE" in c_norm and "SUPER" in c_norm and "VALIDADO" in c_norm:
                col_super = c
            elif "SUPER" in c_norm and "VALIDADO" in c_norm and not col_super:
                col_super = c
            elif "NOMBRE" in c_norm and "SUPER" in c_norm and not col_super:
                col_super = c
            elif "OBSERVAC" in c_norm:
                col_obs = c
            if "RESTRIC" in c_norm:
                col_restr_consol = c

        if not col_fecha or not col_super:
            errors.append(f"No se encontraron las columnas requeridas (FECHA CUBRIMIENTO y NOMBRE SUPER VALIDADO) en '{sheet_consol}'.")
            return pd.DataFrame(columns=[
                'Sheet', 'Month_Header', 'Date', 'Year', 'Month', 'Supernumerary',
                'Excel_Row', 'Excel_Col', 'Header_Row', 'Observation', 'Classification'
            ]), errors

        col_super_idx = list(df_consol.columns).index(col_super) if col_super in df_consol.columns else 0
        seen_shifts = set()

        # 1. Turnos base desde CONSOLIDADO 2026 HISTORICO (31 de Octubre y posteriores sin restriccion)
        n_con = len(df_consol)
        con_dates_l = df_consol[col_fecha].tolist()
        con_docs_l = df_consol[col_super].tolist()
        con_obs_l = df_consol[col_obs].tolist() if col_obs else [None] * n_con
        con_restr_l = df_consol[col_restr_consol].tolist() if col_restr_consol else [None] * n_con

        for idx, raw_date, raw_doc, raw_obs, raw_rc in zip(df_consol.index, con_dates_l, con_docs_l, con_obs_l, con_restr_l):
            d = parse_flat_date(raw_date)
            if not d:
                try:
                    dt = pd.to_datetime(raw_date, errors='coerce')
                    if pd.notna(dt):
                        d = dt.date()
                except Exception:
                    pass

            if not d or d < base_date or d.weekday() != 5:
                continue

            if pd.isna(raw_doc):
                continue
            doc_norm = normalize_name_no_accents(str(raw_doc)).strip().upper()
            if not doc_norm or len(doc_norm) < 3 or doc_norm in ["VALENCIA", "MES:", "SABADOS", "TOTAL", "CANTIDAD"]:
                continue

            doc_restr = normalize_name_no_accents(str(raw_rc)).strip().lower() if pd.notna(raw_rc) else ""

            if not doc_restr:
                if d == base_date and doc_norm in super_restriction_map_31:
                    doc_restr = super_restriction_map_31[doc_norm]
                elif doc_norm in super_restriction_map_general:
                    doc_restr = super_restriction_map_general[doc_norm]

            if not doc_restr or "sin restric" not in doc_restr:
                continue

            if (d, doc_norm) in seen_shifts:
                continue
            seen_shifts.add((d, doc_norm))

            m_header = MONTH_NAMES_SP.get(d.month, 'EXTRA')
            s_name = f"{m_header} {d.year}"
            obs_text = str(raw_obs).strip() if pd.notna(raw_obs) else ""

            all_shifts.append({
                'Sheet': s_name,
                'Month_Header': m_header,
                'Date': d,
                'Year': d.year,
                'Month': d.month,
                'Supernumerary': doc_norm,
                'Excel_Row': int(idx + 2),
                'Excel_Col': int(col_super_idx + 1),
                'Header_Row': 1,
                'Observation': obs_text,
                'Classification': 'Secuencia Normal'
            })

        # 2. Sábado contrario (7 de Noviembre): Médicos que el 31 de Octubre tienen 'Con Restriccion' en SUPERNUMERARIO
        m_header_07 = MONTH_NAMES_SP.get(target_07.month, 'EXTRA')
        s_name_07 = f"{m_header_07} {target_07.year}"

        for idx, raw_doc_s, raw_f_s, raw_restr_s in zip(df_super_sheet.index, sup_names_l, sup_fecha_l, sup_restr_l):
            if pd.isna(raw_doc_s):
                continue
            doc_norm_s = normalize_name_no_accents(str(raw_doc_s)).strip().upper()
            if not doc_norm_s or len(doc_norm_s) < 3:
                continue

            f_sup = None
            if pd.notna(raw_f_s):
                f_sup = parse_flat_date(raw_f_s)
                if not f_sup:
                    try:
                        f_sup = pd.to_datetime(raw_f_s, errors='coerce').date()
                    except Exception:
                        pass

            if f_sup == base_date:
                restr_val = normalize_name_no_accents(str(raw_restr_s)).strip().lower() if pd.notna(raw_restr_s) else ""
                if "con restric" in restr_val or ("restric" in restr_val and "sin" not in restr_val):
                    if (target_07, doc_norm_s) not in seen_shifts:
                        seen_shifts.add((target_07, doc_norm_s))
                        all_shifts.append({
                            'Sheet': s_name_07,
                            'Month_Header': m_header_07,
                            'Date': target_07,
                            'Year': target_07.year,
                            'Month': target_07.month,
                            'Supernumerary': doc_norm_s,
                            'Excel_Row': int(idx + 2),
                            'Excel_Col': 2,
                            'Header_Row': 1,
                            'Observation': '',
                            'Classification': 'Secuencia Normal'
                        })

        if can_use_parsed_disk:
            with _PREFETCH_LOCK:
                cur_ver = _CONSOLIDADO_RUNTIME_META.get("version")
            if cur_ver:
                try:
                    tmp_pkl = parsed_cache_path + ".tmp"
                    with open(tmp_pkl, "wb") as pf:
                        pickle.dump({
                            "version": cur_ver,
                            "df_shifts": pd.DataFrame(all_shifts),
                            "errors": errors,
                            "sheet_super": sheet_super,
                            "df_super_sheet": df_super_sheet,
                        }, pf)
                    os.replace(tmp_pkl, parsed_cache_path)
                except Exception as pkl_err:
                    print(f"Aviso guardando caché parseada de consolidado: {pkl_err}")

        return pd.DataFrame(all_shifts), errors

    else:
        # Fallback a lectura de archivo tradicional por meses
        months = ['ENERO', 'FEBRERO', 'MARZO', 'ABRIL', 'MAYO', 'JUNIO',
                  'JULIO', 'AGOSTO', 'SEPTIEMBRE', 'OCTUBRE', 'NOVIEMBRE', 'DICIEMBRE']

        candidate_sheets = []
        for s in xl.sheet_names:
            s_upper = s.upper()
            if s_upper in ["SABADOS 2025", "SABADOS 2026"]:
                candidate_sheets.append(s)
            elif any(m in s_upper for m in months) and re.search(r'\b(202\d)\b', s_upper):
                if not s_upper.startswith("TABLA") and "EXTRA" not in s_upper:
                    candidate_sheets.append(s)

        for sheet_name in candidate_sheets:
            df = pd.read_excel(xl, sheet_name=sheet_name, header=None)
            if len(df) == 0:
                continue

            header_row_idx = None
            sabado_col_idx = None
            super_col_idx = None

            for r_idx in range(min(5, len(df))):
                row_vals = [str(val).strip().upper() for val in df.iloc[r_idx] if pd.notna(val)]
                if 'SABADO' in row_vals and 'SUPERNUMERARIO' in row_vals:
                    header_row_idx = r_idx
                    for c_idx, val in enumerate(df.iloc[r_idx]):
                        if pd.notna(val):
                            val_str = str(val).strip().upper()
                            if val_str == 'SABADO':
                                sabado_col_idx = c_idx
                            elif val_str == 'SUPERNUMERARIO':
                                super_col_idx = c_idx
                    break

            if header_row_idx is not None and sabado_col_idx is not None and super_col_idx is not None:
                month_header = sheet_name.split(' ')[0].upper()
                for idx in range(header_row_idx + 1, len(df)):
                    row = df.iloc[idx]
                    date_cell = row[sabado_col_idx]
                    name_cell = row[super_col_idx]
                    if pd.notna(date_cell) and pd.notna(name_cell):
                        d = parse_flat_date(date_cell)
                        name_str = normalize_name_no_accents(name_cell)
                        if name_str and name_str not in ["VALENCIA", "MES:", "SABADOS", "TOTAL", "CANTIDAD"]:
                            if not name_str.replace('.', '', 1).isdigit() and len(name_str) > 3:
                                if d:
                                    all_shifts.append({
                                        'Sheet': sheet_name, 'Month_Header': month_header,
                                        'Date': d, 'Year': d.year, 'Month': d.month,
                                        'Supernumerary': name_str,
                                        'Excel_Row': int(idx + 1),
                                        'Excel_Col': int(super_col_idx + 1),
                                        'Header_Row': int(header_row_idx + 1)
                                    })
                                else:
                                    errors.append(f"No se pudo parsear la fecha en fila {idx+1} de {sheet_name}")

            elif sheet_name.upper() in ["SABADOS 2025", "SABADOS 2026"]:
                current_month_num = None
                current_year = None
                current_month_name = None
                date_cols = {}
                header_row_idx = None
                i = 0
                n_rows = len(df)
                while i < n_rows:
                    row = df.iloc[i]
                    is_header = False
                    header_val = None
                    for val in row:
                        if isinstance(val, str) and "MES:" in val:
                            is_header = True
                            header_val = val
                            break
                    if is_header:
                        current_month_num, current_year, current_month_name = clean_month_year(header_val)
                        header_row_idx = i
                        i += 1
                        if i >= n_rows:
                            break
                        date_row = df.iloc[i]
                        date_cols = {}
                        for col_idx, val in enumerate(date_row):
                            if pd.notna(val):
                                d = parse_date_cell(val, current_month_num, current_year)
                                if d:
                                    date_cols[col_idx] = d
                                else:
                                    val_str = str(val).strip()
                                    if val_str and val_str != '\xa0':
                                        errors.append(f"No se pudo parsear fecha '{val_str}' fila {i+1} de {sheet_name}")
                    else:
                        if current_month_num is not None:
                            for col_idx, d in date_cols.items():
                                if col_idx < len(row):
                                    name = row[col_idx]
                                    if pd.notna(name):
                                        name_str = normalize_name_no_accents(name)
                                        if name_str and name_str not in ["VALENCIA", "MES:", "SABADOS", "TOTAL", "CANTIDAD"]:
                                            if not name_str.replace('.', '', 1).isdigit() and len(name_str) > 3:
                                                all_shifts.append({
                                                    'Sheet': sheet_name, 'Month_Header': current_month_name,
                                                    'Date': d, 'Year': d.year, 'Month': d.month,
                                                    'Supernumerary': name_str,
                                                    'Excel_Row': int(i + 1),
                                                    'Excel_Col': int(col_idx + 1),
                                                    'Header_Row': int(header_row_idx + 1)
                                                })
                    i += 1

    df_shifts = pd.DataFrame(all_shifts) if all_shifts else pd.DataFrame(columns=[
        'Sheet', 'Month_Header', 'Date', 'Year', 'Month', 'Supernumerary',
        'Excel_Row', 'Excel_Col', 'Header_Row'
    ])
    df_shifts['Excel_Row'] = df_shifts['Excel_Row'].astype(int)
    df_shifts['Excel_Col'] = df_shifts['Excel_Col'].astype(int)
    df_shifts['Observation'] = ''
    df_shifts['Classification'] = 'Secuencia Normal'
    return df_shifts, errors

def deduplicar_turnos_sabado(df_shifts):
    """
    Consolida turnos duplicados en un mismo sábado: garantiza exactamente
    un turno por médico en cada fecha (clave = fecha + nombre normalizado).
    La última fila del DataFrame prevalece (la modificación más reciente aplicada).

    Retorna (df_limpio, duplicados_removidos) donde duplicados_removidos es una
    lista de dicts {'fecha': date, 'doctor': str} con los registros consolidados.
    """
    if df_shifts is None or getattr(df_shifts, 'empty', True):
        return df_shifts, []

    df = df_shifts.copy()

    if 'Date' not in df.columns or 'Supernumerary' not in df.columns:
        return df, []

    def _clave_fecha(val):
        d_norm = _normalize_to_date(val)
        return d_norm.isoformat() if d_norm else ""

    claves = []
    for raw_d, raw_s in zip(df['Date'].tolist(), df['Supernumerary'].tolist()):
        f_clave = _clave_fecha(raw_d)
        n_clave = normalize_name_no_accents(raw_s)
        claves.append(f"{f_clave}|{n_clave}" if f_clave and n_clave else "")

    clave_series = pd.Series(claves, index=df.index)
    # Solo consolidar filas válidas (fecha y médico presentes)
    mascara_duplicada = clave_series.duplicated(keep='last') & (clave_series.str.len() > 0)

    removidos = []
    if mascara_duplicada.any():
        for _, r_dup in df[mascara_duplicada].iterrows():
            removidos.append({
                'fecha': _normalize_to_date(r_dup.get('Date')),
                'doctor': str(r_dup.get('Supernumerary', '')).strip(),
            })
        df = df[~mascara_duplicada].reset_index(drop=True)

    return df, removidos


def load_data(excel_path):
    """
    Lee los turnos del Excel maestro y aplica las modificaciones delta en memoria de forma optimizada.
    Utiliza indexación en memoria (O(1) lookups y por médico) para expandir reglas compactas
    (AGREGAR_SEQ / ELIMINAR_SEQ) y mutaciones históricas en milisegundos, fusionando escrituras pendientes.
    """
    df_shifts_base, errors_base = _get_base_shifts_df(excel_path)
    errors = list(errors_base)

    coord = _get_sync_coordinator()
    v0, pending_mods = coord.snapshot_with_version()
    df_mods = load_modifications(excel_path)
    v1, pending_mods_after = coord.snapshot_with_version()
    if v1 != v0:
        pending_mods = pending_mods_after
        df_mods = load_modifications(excel_path)

    if df_mods.empty and not pending_mods:
        df_out, duplicados = deduplicar_turnos_sabado(df_shifts_base.copy())
        load_data.duplicados_consolidados = duplicados
        return df_out, errors

    records = df_shifts_base.to_dict('records')
    rec_dates = []
    cell_map = {}
    key_map = {}
    by_doc = {}
    sheet_by_date = {}

    for idx, r in enumerate(records):
        s = str(r['Sheet']).strip()
        row = int(r.get('Excel_Row', 0))
        col = int(r.get('Excel_Col', 0))
        if row > 0 and col > 0:
            cell_map[(s, row, col)] = idx

        d_norm = _normalize_to_date(r.get('Date'))
        rec_dates.append(d_norm)
        r['Date'] = d_norm
        if d_norm and s and d_norm not in sheet_by_date:
            sheet_by_date[d_norm] = s

        sup_norm = normalize_name_no_accents(r.get('Supernumerary', ''))
        if d_norm and sup_norm:
            key_map[(d_norm, sup_norm)] = idx
            by_doc.setdefault(sup_norm, set()).add(idx)

    deleted_indices = set()

    def _append_record(d_norm, sheet_name, sup_name, sup_norm, obs_val, clasif_val):
        m_month = d_norm.month if d_norm else 1
        m_year = d_norm.year if d_norm else 2026
        new_rec = {
            'Sheet': sheet_name,
            'Month_Header': MONTH_NAMES_SP.get(m_month, 'EXTRA'),
            'Date': d_norm,
            'Year': m_year,
            'Month': m_month,
            'Supernumerary': sup_name,
            'Excel_Row': 0,
            'Excel_Col': 0,
            'Header_Row': 0,
            'Observation': obs_val,
            'Classification': clasif_val
        }
        new_idx = len(records)
        records.append(new_rec)
        rec_dates.append(d_norm)
        if d_norm and sheet_name and d_norm not in sheet_by_date:
            sheet_by_date[d_norm] = sheet_name
        if d_norm and sup_norm:
            key_map[(d_norm, sup_norm)] = new_idx
            by_doc.setdefault(sup_norm, set()).add(new_idx)

    def _restore_swap_counterparts(del_indices, orig_norm_val, drop_set):
        for idx_d in del_indices:
            clasif_d = str(records[idx_d].get('Classification', '') or '')
            if "Cambio de turno con " in clasif_d:
                cp_name = normalize_name_no_accents(clasif_d.replace("Cambio de turno con ", ""))
                for cp_idx in by_doc.get(cp_name, ()):
                    if cp_idx in deleted_indices or cp_idx in drop_set:
                        continue
                    cp_clasif = str(records[cp_idx].get('Classification', '') or '')
                    if orig_norm_val in normalize_name_no_accents(cp_clasif):
                        records[cp_idx]['Classification'] = 'Secuencia Normal'

    def _drop_indices(drop_list):
        for idx_d in drop_list:
            if idx_d in deleted_indices:
                continue
            deleted_indices.add(idx_d)
            rec = records[idx_d]
            rec_d = rec_dates[idx_d]
            sup_del_norm = normalize_name_no_accents(rec.get('Supernumerary', ''))
            if rec_d and sup_del_norm and key_map.get((rec_d, sup_del_norm)) == idx_d:
                del key_map[(rec_d, sup_del_norm)]
            if sup_del_norm and sup_del_norm in by_doc:
                by_doc[sup_del_norm].discard(idx_d)

    ops = []
    if not df_mods.empty:
        n_mods = len(df_mods)
        ops.extend(zip(
            df_mods['TYPE'].tolist(),
            df_mods['SHEET'].tolist(),
            df_mods['DATE'].tolist(),
            df_mods['ORIGINAL_NAME'].tolist() if 'ORIGINAL_NAME' in df_mods.columns else [''] * n_mods,
            df_mods['NEW_NAME'].tolist() if 'NEW_NAME' in df_mods.columns else [''] * n_mods,
            df_mods['ROW'].tolist() if 'ROW' in df_mods.columns else [0] * n_mods,
            df_mods['COL'].tolist() if 'COL' in df_mods.columns else [0] * n_mods,
            df_mods['OBSERVACIONES'].tolist() if 'OBSERVACIONES' in df_mods.columns else [''] * n_mods,
            df_mods['CLASIFICACION'].tolist() if 'CLASIFICACION' in df_mods.columns else ['Secuencia Normal'] * n_mods,
        ))
    for pm in pending_mods:
        ops.append((
            pm.get('type', ''),
            pm.get('sheet', 'SABADOS 2026'),
            pm.get('date'),
            pm.get('original_name', ''),
            pm.get('new_name', ''),
            pm.get('row', 0),
            pm.get('col', 0),
            pm.get('observaciones', ''),
            pm.get('clasificacion', 'Secuencia Normal'),
        ))

    for raw_type, raw_sheet, m_date, raw_orig, raw_new, raw_row, raw_col, raw_obs, raw_clasif in ops:
        m_type = str(raw_type or '').strip().upper()
        sheet  = str(raw_sheet or 'SABADOS 2026').strip()
        orig   = str(raw_orig or '').strip().upper()
        new    = str(raw_new or '').strip().upper()
        row    = int(raw_row or 0)
        col    = int(raw_col or 0)
        obs    = str(raw_obs or '').strip()
        clasif = str(raw_clasif or 'Secuencia Normal').strip()

        m_date_norm = _normalize_to_date(m_date)
        orig_norm = normalize_name_no_accents(orig)
        new_norm  = normalize_name_no_accents(new)

        if m_type == 'AGREGAR_SEQ':
            if not m_date_norm or not new_norm:
                continue
            weeks_h = row if row > 0 else 52
            include_base = (col != 0)
            for fd in calcular_fechas_secuencia(m_date_norm, weeks_horizon=weeks_h, include_base=include_base):
                ex_idx = key_map.get((fd, new_norm))
                if ex_idx is not None and ex_idx not in deleted_indices:
                    continue
                fd_sheet = sheet if (fd == m_date_norm and sheet) else sheet_by_date.get(fd, f"SABADOS {fd.year}")
                fd_obs = obs if fd == m_date_norm else ''
                _append_record(fd, fd_sheet, new, new_norm, fd_obs, clasif)
            continue

        if m_type == 'ELIMINAR_SEQ':
            if not m_date_norm or not orig_norm:
                continue
            to_drop = []
            for idx_c in list(by_doc.get(orig_norm, ())):
                if idx_c in deleted_indices:
                    continue
                d_row = rec_dates[idx_c]
                if d_row is None or d_row < m_date_norm:
                    continue
                c_low = str(records[idx_c].get('Classification', 'Secuencia Normal') or '').lower()
                if row == 0:
                    if col != 0 and "compensaci" in c_low:
                        continue
                    to_drop.append(idx_c)
                elif row == 1:
                    if "compensaci" in c_low:
                        continue
                    if col != 0 and "cambio" in c_low:
                        continue
                    if abs((d_row - m_date_norm).days) % 14 == 0:
                        to_drop.append(idx_c)
                elif row == 2:
                    if "compensaci" in c_low or "cambio" in c_low:
                        continue
                    if abs((d_row - m_date_norm).days) % 14 != 0:
                        to_drop.append(idx_c)
            if to_drop:
                _restore_swap_counterparts(to_drop, orig_norm, set(to_drop))
                _drop_indices(to_drop)
            continue

        target_idx = None
        if row > 0 and col > 0 and (sheet, row, col) in cell_map:
            target_idx = cell_map[(sheet, row, col)]
        elif (m_date_norm, orig_norm) in key_map:
            target_idx = key_map[(m_date_norm, orig_norm)]

        if m_type == 'REEMPLAZAR':
            if target_idx is not None and target_idx not in deleted_indices:
                old_sup = records[target_idx].get('Supernumerary', '')
                old_sup_norm = normalize_name_no_accents(old_sup)
                records[target_idx]['Supernumerary'] = new
                records[target_idx]['Observation'] = obs
                records[target_idx]['Classification'] = clasif
                d_key = m_date_norm or rec_dates[target_idx]
                if d_key:
                    if old_sup_norm and (d_key, old_sup_norm) in key_map:
                        del key_map[(d_key, old_sup_norm)]
                    if new_norm:
                        key_map[(d_key, new_norm)] = target_idx
                if old_sup_norm != new_norm:
                    if old_sup_norm and old_sup_norm in by_doc:
                        by_doc[old_sup_norm].discard(target_idx)
                    if new_norm:
                        by_doc.setdefault(new_norm, set()).add(target_idx)

        elif m_type == 'ELIMINAR':
            if target_idx is not None:
                _drop_indices([target_idx])

        elif m_type == 'AGREGAR':
            if (m_date_norm, new_norm) in key_map:
                existing_idx = key_map[(m_date_norm, new_norm)]
                if existing_idx not in deleted_indices:
                    records[existing_idx]['Observation'] = obs
                    records[existing_idx]['Classification'] = clasif
                else:
                    deleted_indices.discard(existing_idx)
                    records[existing_idx]['Observation'] = obs
                    records[existing_idx]['Classification'] = clasif
                    if new_norm:
                        by_doc.setdefault(new_norm, set()).add(existing_idx)
                continue

            _append_record(m_date_norm, sheet, new, new_norm, obs, clasif)

    final_records = [r for idx, r in enumerate(records) if idx not in deleted_indices]
    df_shifts = pd.DataFrame(final_records) if final_records else pd.DataFrame(columns=df_shifts_base.columns)
    df_shifts, duplicados = deduplicar_turnos_sabado(df_shifts)
    load_data.duplicados_consolidados = duplicados

    return df_shifts, errors

def _clear_data_caches():
    try:
        load_modifications.clear()
    except Exception:
        pass

load_data.clear = _clear_data_caches
load_data.duplicados_consolidados = []


# ---------------------------------------------------------------------------
# Supernumerarios (solo lectura del maestro + delta personal)
# ---------------------------------------------------------------------------

def _find_bd_personal_sheet(sheet_names):
    """Localiza de manera tolerante y robusta la hoja BD PERSONAL o BD_PERSONAL."""
    for s in sheet_names:
        norm = str(s).strip().upper().replace("_", " ")
        if norm in ("BD PERSONAL", "PERSONAL", "BD PERSONAL 2026", "BASE PERSONAL"):
            return s
    for s in sheet_names:
        norm = str(s).strip().upper().replace("_", " ")
        if "BD PERSONAL" in norm or "PERSONAL" in norm:
            return s
    return None


def _open_consolidado_personal(excel_path=None):
    return _open_consolidado_conexion(excel_path)


_open_consolidado_personal.clear = _open_consolidado_conexion.clear


@st.cache_data(ttl=1800, show_spinner=False)
def load_supernumeraries(excel_path=None):
    """
    Carga el directorio de supernumerarios directamente de la hoja 'SUPERNUMERARIO 2026 HISTORICO'
    (o 'BD PERSONAL' si es archivo anterior) de CONSOLIDADO CONEXION.
    Reutiliza el dataframe ya leído/cacheado por _get_base_shifts_df sin re-descargar ni re-parsear el Excel.
    """
    try:
        df = None
        use_mem_super = _use_sharepoint() and not _is_temp_or_test_excel(excel_path)
        if use_mem_super:
            with _PREFETCH_LOCK:
                cur_ver = _CONSOLIDADO_RUNTIME_META.get("version")
                mem_df = _PARSED_SUPER_MEM.get("df")
                if cur_ver and _PARSED_SUPER_MEM.get("version") == cur_ver and isinstance(mem_df, pd.DataFrame):
                    df = mem_df.copy()

        if df is None:
            xl = _open_consolidado_personal(excel_path)
            sheet_target = _find_sheet(xl.sheet_names, [
                "SUPERNUMERARIO 2026 HISTORICO",
                "SUPERNUMERARIO 20206 HISTORICO",
                "SUPERNUMERARIOS HISTORICO",
                "SUPERNUMERARIOS",
                "BD PERSONAL"
            ])
            if not sheet_target:
                sheet_target = _find_bd_personal_sheet(xl.sheet_names)
            if not sheet_target:
                sheet_target = xl.sheet_names[0]
            df = pd.read_excel(xl, sheet_name=sheet_target)
        
        # Detectar si es la hoja estructurada histórica con fechas (SUPERNUMERARIO 2026 HISTORICO)
        is_historico = any("FECHA" in str(c).strip().upper() for c in df.columns)

        def _clean_cedula(val):
            if pd.isna(val):
                return ""
            s_val = str(val).strip().replace(".0", "")
            if s_val.lower() in ("nan", "none", "null", "0", ""):
                return ""
            try:
                f_val = float(s_val)
                if f_val.is_integer():
                    return str(int(f_val))
                return s_val
            except Exception:
                return s_val.replace(".0", "").strip()

        if is_historico:
            col_nombre = None
            col_cedula = None
            col_fecha = None
            col_restr = None
            col_sede = None

            for c in df.columns:
                c_u = str(c).strip().upper()
                if c_u in ("NOMBRE", "NOMBRES", "PROFESIONAL", "NOMBRES Y APELLIDOS") and not col_nombre:
                    col_nombre = c
                elif c_u in ("CEDULA", "DOCUMENTO", "IDENTIFICACION", "ID", "CÉDULA", "CED") and not col_cedula:
                    col_cedula = c
                elif "FECHA" in c_u and not col_fecha and "TRASLADO" not in c_u:
                    col_fecha = c
                elif "RESTRIC" in c_u and not col_restr:
                    col_restr = c
                elif c_u in ("CIS", "SEDE", "CECO", "ZONA") and not col_sede:
                    col_sede = c

            def _clean_sup_name(val):
                if pd.isna(val):
                    return ""
                s = str(val).strip().strip('\"\'')
                s = re.sub(r'\(.*?\)', '', s).strip().strip('\"\'')
                return normalize_name_no_accents(s).upper().strip()

            df["Nombre_clean"] = df[col_nombre].apply(_clean_sup_name) if col_nombre else ""
            df["Cedula_clean"] = df[col_cedula].apply(_clean_cedula) if col_cedula else ""

            # Filtro estricto por Fecha >= 01/10/2026 y Cédula llena (los vacíos no)
            if col_fecha:
                df["Fecha_dt"] = pd.to_datetime(df[col_fecha], errors='coerce')
            else:
                df["Fecha_dt"] = pd.NaT

            min_date = pd.to_datetime('2026-10-01')
            has_future_dates = (df["Fecha_dt"] >= min_date).any()
            if has_future_dates:
                # Regla estricta: solo registros desde 1/10/2026 en adelante con Cédula no vacía
                mask_strict = (df["Fecha_dt"] >= min_date) & (df["Cedula_clean"].str.len() > 2)
                df_filtered = df[mask_strict].copy()
            else:
                # Fallback para pruebas unitarias sin fechas futuras
                mask_test = df["Cedula_clean"].str.len() > 2
                df_filtered = df[mask_test].copy()

            df_filtered = df_filtered[df_filtered["Nombre_clean"].str.len() > 3]
            df_filtered = df_filtered[~df_filtered["Nombre_clean"].isin([
                "SIN SUPERNUMERARIO", "SIN AGENDA", "AGENDA EN VACACIONES", "ELIMINAR"
            ])]
            df_filtered = df_filtered[~df_filtered["Nombre_clean"].str.startswith("CONSOLIDADO")]

            # Ordenar por fecha descendente y deduplicar por nombre (1 registro único por médico)
            if "Fecha_dt" in df_filtered.columns and not df_filtered["Fecha_dt"].isna().all():
                df_unique = df_filtered.sort_values(by=["Fecha_dt"], ascending=False).drop_duplicates(subset=["Nombre_clean"]).copy()
            else:
                df_unique = df_filtered.drop_duplicates(subset=["Nombre_clean"]).copy()

            records = []
            u_names = df_unique["Nombre_clean"].tolist()
            u_ceds = df_unique["Cedula_clean"].tolist()
            u_sedes = df_unique[col_sede].tolist() if col_sede else [""] * len(u_names)
            u_restrs = df_unique[col_restr].tolist() if col_restr else ["sin restriccion"] * len(u_names)
            for doc_n, ced, raw_sede, raw_restr in zip(u_names, u_ceds, u_sedes, u_restrs):
                if not ced or len(ced) < 3:
                    continue
                sede = str(raw_sede).strip() if pd.notna(raw_sede) and str(raw_sede).strip() else "SUPERNUMERARIOS"
                restr = str(raw_restr).strip().lower() if pd.notna(raw_restr) and str(raw_restr).strip() else "sin restriccion"

                records.append({
                    "Cédula": ced,
                    "Sede": sede,
                    "Cargo": "MEDICO GENERAL SUPERNUMERARIO",
                    "Profesional": doc_n,
                    "Estado": "SI",
                    "Correo": "",
                    "Restriccion": restr,
                    "CEDULA": ced,
                    "NOMBRES Y APELLIDOS": doc_n,
                    "CARGO": "MEDICO GENERAL SUPERNUMERARIO",
                    "SEDE / CECO": sede,
                    "STATUS": "SI",
                    "CORREO": "",
                    "CELULAR": "",
                    "OBSERVACIONES": "",
                    "RESTRICCION": restr
                })

            df_super = pd.DataFrame(records)

        else:
            # Modo tradicional para BD PERSONAL
            col_map = {}
            for c in df.columns:
                c_str = str(c).strip().upper()
                if c_str in ("CEDULA", "DOCUMENTO", "IDENTIFICACION", "ID", "CÉDULA", "CED"):
                    col_map[c] = "CEDULA"
                elif c_str in ("NOMBRES Y APELLIDOS", "NOMBRES_Y_APELLIDOS", "NOMBRE COMPLETO", "NOMBRES", "APELLIDOS Y NOMBRES", "PROFESIONAL", "NOMBRE"):
                    col_map[c] = "NOMBRES Y APELLIDOS"
                elif "RESTRIC" in c_str:
                    col_map[c] = "RESTRICCION"
                elif c_str in ("CARGO", "CARGO DE TRABAJO"):
                    col_map[c] = "CARGO"
                elif c_str in ("SEDE / CECO", "SEDE", "CECO", "SEDE_CECO", "SEDE/CECO"):
                    col_map[c] = "SEDE / CECO"
                elif c_str in ("CORREO", "EMAIL", "CORREO ELECTRONICO", "CORREO ELECTRÓNICO"):
                    col_map[c] = "CORREO"
                elif c_str in ("CELULAR", "TELEFONO", "MOVIL", "TELÉFONO"):
                    col_map[c] = "CELULAR"
                elif c_str in ("STATUS", "ESTADO", "ESTADO OPERATIVO"):
                    col_map[c] = "STATUS"
                elif c_str in ("OBSERVACIONES", "OBSERVACION", "NOTAS"):
                    col_map[c] = "OBSERVACIONES"

            df = df.rename(columns=col_map)
            
            for req_col in ["CEDULA", "NOMBRES Y APELLIDOS", "RESTRICCION", "CARGO", "SEDE / CECO", "CORREO", "STATUS", "CELULAR", "OBSERVACIONES"]:
                if req_col not in df.columns:
                    df[req_col] = ""

            df["CARGO"] = df["CARGO"].fillna("").astype(str).str.strip()
            df["SEDE / CECO"] = df["SEDE / CECO"].fillna("").astype(str).str.strip()
            df["STATUS"] = df["STATUS"].replace("", "SI").fillna("SI").astype(str).str.strip()
            df["CORREO"] = df["CORREO"].fillna("").astype(str).str.strip()
            df["RESTRICCION"] = df["RESTRICCION"].fillna("").astype(str).str.strip().str.lower()
            if not df["RESTRICCION"].any():
                df["RESTRICCION"] = "sin restriccion"

            status_upper = df["STATUS"].astype(str).str.strip().str.upper()
            is_active_status = (
                status_upper.isin(["ACTIVO", "SI", "YES", "1", "TRUE", "S"]) |
                (~status_upper.isin(["INACTIVO", "NO", "RETIRADO", "EGRESADO", "BAJA", "DESACTIVADO", "0", "FALSE"]) & (status_upper != ""))
            )
            has_name = df["NOMBRES Y APELLIDOS"].fillna("").astype(str).str.strip().str.len() > 1
            df_super = df[is_active_status & has_name].copy()

            df_super["CEDULA"] = df_super["CEDULA"].apply(_clean_cedula)
            df_super["NOMBRES Y APELLIDOS"] = (
                df_super["NOMBRES Y APELLIDOS"]
                .apply(normalize_name_no_accents)
            )
            df_super["CORREO"] = df_super["CORREO"].fillna("").astype(str).str.strip()
            df_super["OBSERVACIONES"] = df_super["OBSERVACIONES"].fillna("").astype(str).str.strip()

            df_super["Cédula"] = df_super["CEDULA"]
            df_super["Sede"] = df_super["SEDE / CECO"]
            df_super["Cargo"] = df_super["CARGO"]
            df_super["Profesional"] = df_super["NOMBRES Y APELLIDOS"]
            df_super["Estado"] = df_super["STATUS"]
            df_super["Correo"] = df_super["CORREO"]
            df_super["Restriccion"] = df_super["RESTRICCION"]

        # Combinar médicos agregados manualmente por contingencia desde PERSONAL_MANUAL
        try:
            df_manual = load_manual_supernumeraries(excel_path)
            if not df_manual.empty:
                existing_cedulas = set(df_super["CEDULA"].astype(str).tolist())
                existing_names = set(df_super["NOMBRES Y APELLIDOS"].astype(str).tolist())
                manual_rows = []
                for _, m_row in df_manual.iterrows():
                    m_ced = str(m_row["CEDULA"]).strip()
                    m_name = str(m_row["NOMBRES Y APELLIDOS"]).strip().upper()
                    if m_ced not in existing_cedulas and m_name not in existing_names:
                        manual_rows.append({
                            "CEDULA": m_ced,
                            "NOMBRES Y APELLIDOS": m_name,
                            "RESTRICCION": "sin restriccion",
                            "CARGO": str(m_row.get("CARGO", "MEDICO GENERAL SUPERNUMERARIO")).strip(),
                            "SEDE / CECO": str(m_row.get("SEDE / CECO", "SUPERNUMERARIOS")).strip(),
                            "CORREO": "",
                            "STATUS": "SI",
                            "CELULAR": str(m_row.get("CELULAR", "")).strip(),
                            "OBSERVACIONES": str(m_row.get("OBSERVACIONES", "Registro manual contingencia")).strip(),
                            "Cédula": m_ced,
                            "Sede": str(m_row.get("SEDE / CECO", "SUPERNUMERARIOS")).strip(),
                            "Cargo": str(m_row.get("CARGO", "MEDICO GENERAL SUPERNUMERARIO")).strip(),
                            "Profesional": m_name,
                            "Estado": "SI",
                            "Correo": "",
                            "Restriccion": "sin restriccion"
                        })
                if manual_rows:
                    df_super = pd.concat([df_super, pd.DataFrame(manual_rows)], ignore_index=True)
        except Exception as manual_err:
            print(f"Error combinando médicos manuales de contingencia: {manual_err}")
        
        return (
            df_super[["Cédula", "Sede", "Cargo", "Profesional", "Estado", "Correo", "Restriccion", "CEDULA", "NOMBRES Y APELLIDOS", "RESTRICCION", "CARGO", "SEDE / CECO", "STATUS", "CORREO", "CELULAR", "OBSERVACIONES"]]
            .sort_values(by="Profesional")
            .reset_index(drop=True)
        )
    except Exception as e:
        print(f"Error cargando personal de BD PERSONAL: {e}")
        return pd.DataFrame(columns=["Cédula", "Sede", "Cargo", "Profesional", "Estado", "Correo", "Restriccion", "CEDULA", "NOMBRES Y APELLIDOS", "RESTRICCION", "CARGO", "SEDE / CECO", "STATUS", "CORREO", "CELULAR", "OBSERVACIONES"])


# ---------------------------------------------------------------------------
# Operaciones de escritura (wrapper sin cambios de firma)
# ---------------------------------------------------------------------------

def update_shift_cell(excel_path, sheet_name, row_idx, col_idx, new_name,
                      date_val=None, observation='', original_name=None,
                      clasificacion='Secuencia Normal'):
    if not date_val:
        df_shifts = None
        if hasattr(st, "session_state") and "shifts_df" in st.session_state and isinstance(st.session_state.shifts_df, pd.DataFrame) and not st.session_state.shifts_df.empty:
            df_shifts = st.session_state.shifts_df
        else:
            df_shifts, _ = load_data(excel_path)
        match = df_shifts[(df_shifts['Sheet'] == sheet_name) &
                          (df_shifts['Excel_Row'] == row_idx) &
                          (df_shifts['Excel_Col'] == col_idx)]
        if not match.empty:
            date_val  = match.iloc[0]['Date']
            orig_name = match.iloc[0]['Supernumerary']
        else:
            date_val  = datetime.date.today()
            orig_name = ""
    else:
        if original_name:
            orig_name = original_name
        else:
            df_shifts = None
            if hasattr(st, "session_state") and "shifts_df" in st.session_state and isinstance(st.session_state.shifts_df, pd.DataFrame) and not st.session_state.shifts_df.empty:
                df_shifts = st.session_state.shifts_df
            else:
                df_shifts, _ = load_data(excel_path)
            match = df_shifts[(df_shifts['Sheet'] == sheet_name) &
                              (df_shifts['Excel_Row'] == row_idx) &
                              (df_shifts['Excel_Col'] == col_idx)]
            orig_name = match.iloc[0]['Supernumerary'] if not match.empty else ""

    if original_name:
        orig_name = normalize_name_no_accents(original_name)
    else:
        orig_name = normalize_name_no_accents(orig_name)

    cleaned_new = normalize_name_no_accents(new_name) if new_name else ""
    mod_data = {
        'sheet': sheet_name, 'date': date_val,
        'original_name': orig_name, 'new_name': cleaned_new,
        'row': row_idx, 'col': col_idx,
        'type': 'ELIMINAR' if not cleaned_new else 'REEMPLAZAR',
        'observaciones': observation, 'clasificacion': clasificacion
    }
    save_modification(excel_path, mod_data)
    return True


def delete_shift_cell(excel_path, sheet_name, row_idx, col_idx,
                      date_val=None, observation='', original_name=None,
                      clasificacion='Secuencia Normal'):
    return update_shift_cell(excel_path, sheet_name, row_idx, col_idx, None,
                             date_val, observation, original_name, clasificacion)


def add_shift_to_date(excel_path, sheet_name, target_date, supernumerary_name,
                      observation='', clasificacion='Secuencia Normal'):
    new_name = normalize_name_no_accents(supernumerary_name)
    if not new_name:
        raise ValueError("El nombre del supernumerario no puede estar vacío.")
    mod_data = {
        'sheet': sheet_name, 'date': target_date,
        'original_name': '', 'new_name': new_name,
        'row': 0, 'col': 0, 'type': 'AGREGAR',
        'observaciones': observation, 'clasificacion': clasificacion
    }
    save_modification(excel_path, mod_data)
    return True


def duplicate_schedule_batch(excel_path, target_sheet, target_date, shifts_to_delete_list, shifts_to_add_list, async_mode=False):
    """
    Duplica la programación de un sábado origen sobre un sábado destino alineando ranuras
    POR NOMBRE (clon inteligente sin duplicados):
    - Deduplica las listas de origen y destino por nombre normalizado.
    - Un médico del origen cuyo nombre ya existe en el destino se RESPETA: no se vuelve
      a crear ni se reescribe (cero duplicados de nombres).
    - Las ranuras normales del destino cuyo nombre no aparece en el origen se REEMPLAZAN
      por los médicos nuevos del origen, en orden.
    - Si el origen aporta más médicos que ranuras libres, los sobrantes se AGREGAN.
    - Las ranuras normales del destino que quedan sobrando tras el reemplazo se ELIMINAN
      (el sábado destino queda como clon exacto del origen en su secuencia normal).
    Re-ejecutar esta operación con el mismo estado es idempotente (no crea registros extra).
    """
    dest_items = list(shifts_to_delete_list or [])
    src_items = list(shifts_to_add_list or [])

    mods_list = []

    # 1. Deduplicar el origen preservando el orden (un único registro por médico)
    orden_src = []
    seen_src = set()
    for s_item in src_items:
        norm_s = normalize_name_no_accents(s_item.get('doctor', ''))
        if norm_s and norm_s not in seen_src:
            seen_src.add(norm_s)
            orden_src.append(s_item)

    # 2. Nombres del origen clonado (para conservar las filas destino que coincidan)
    nombres_origen = {
        normalize_name_no_accents(s_item.get('doctor', ''))
        for s_item in orden_src
    }

    # 3. Médicos del origen pendientes de ubicar en el destino
    pendientes = list(orden_src)
    seen_dest = set()

    # 4. Recorrer las ranuras normales actuales del destino
    for d_item in dest_items:
        d_norm = normalize_name_no_accents(d_item.get('doctor', ''))
        d_row = int(d_item.get('row', 0))
        d_col = int(d_item.get('col', 0))
        d_sheet = d_item.get('sheet', target_sheet)

        # 4.a. Médico común (destino y origen comparten el nombre): conservarlo tal cual
        if d_norm in nombres_origen and d_norm not in seen_dest:
            seen_dest.add(d_norm)
            # Consumir el pendiente homónimo para no reasignarlo a otra ranura
            for i_p, p_item in enumerate(pendientes):
                if normalize_name_no_accents(p_item.get('doctor', '')) == d_norm:
                    pendientes.pop(i_p)
                    break
            continue

        # 4.b. Defensa anti-duplicados: si el nombre del destino aparece repetido o ya
        # fue asignado por el origen, eliminar la ranura redundante en lugar de duplicarla.
        if d_norm in seen_dest:
            mods_list.append({
                'sheet': d_sheet,
                'date': target_date,
                'original_name': d_norm,
                'new_name': '',
                'row': d_row,
                'col': d_col,
                'type': 'ELIMINAR',
                'observaciones': '',
                'clasificacion': 'Secuencia Normal'
            })
            continue

        seen_dest.add(d_norm)

        # 4.c. Ranura libre: reemplazar por el siguiente pendiente del origen o eliminar
        if pendientes:
            next_src = pendientes.pop(0)
            mods_list.append({
                'sheet': d_sheet,
                'date': target_date,
                'original_name': d_norm,
                'new_name': normalize_name_no_accents(next_src.get('doctor', '')),
                'row': d_row,
                'col': d_col,
                'type': 'REEMPLAZAR',
                'observaciones': next_src.get('observation', ''),
                'clasificacion': next_src.get('classification', 'Secuencia Normal')
            })
        else:
            mods_list.append({
                'sheet': d_sheet,
                'date': target_date,
                'original_name': d_norm,
                'new_name': '',
                'row': d_row,
                'col': d_col,
                'type': 'ELIMINAR',
                'observaciones': '',
                'clasificacion': 'Secuencia Normal'
            })

    # 5. Médicos del origen que no cabían en ranuras existentes
    for s_item in pendientes:
        mods_list.append({
            'sheet': target_sheet,
            'date': target_date,
            'original_name': '',
            'new_name': normalize_name_no_accents(s_item.get('doctor', '')),
            'row': 0,
            'col': 0,
            'type': 'AGREGAR',
            'observaciones': s_item.get('observation', ''),
            'clasificacion': s_item.get('classification', 'Secuencia Normal')
        })

    if mods_list:
        if async_mode:
            enqueue_modifications_async(excel_path, mods_list)
        else:
            save_modifications_batch(excel_path, mods_list)
    return True


def _normalize_to_date(val):
    """Convierte datetime/Timestamp/str/date a datetime.date o None."""
    if val is None:
        return None
    if isinstance(val, datetime.datetime):
        return val.date()
    if isinstance(val, datetime.date):
        return val
    try:
        if pd.isna(val):
            return None
        dt = pd.to_datetime(val, errors='coerce')
        return dt.date() if pd.notna(dt) else None
    except Exception:
        return None


def calcular_fechas_secuencia(base_date, weeks_horizon=52, include_base=True):
    """Calcula la secuencia de sábados cada 14 días desde base_date hasta +weeks_horizon semanas."""
    d_base = _normalize_to_date(base_date)
    if not d_base:
        return []
    fechas = []
    candidate = d_base if include_base else (d_base + datetime.timedelta(weeks=2))
    end_date = d_base + datetime.timedelta(weeks=weeks_horizon)
    while candidate <= end_date:
        fechas.append(candidate)
        candidate += datetime.timedelta(weeks=2)
    return fechas


def previsualizar_replicacion_secuencia(df_shifts, doctor_name, target_date, weeks_horizon=52):
    """
    Previsualiza en O(1) amortizado usando índice por médico en memoria:
    - future_dates_to_add: sábados futuros cada 14 días donde el médico aún no está programado.
    - opposite_to_remove_count: cantidad de turnos futuros 'Secuencia Normal' en la secuencia contraria.
    """
    doc_clean = normalize_name_no_accents(doctor_name)
    d_target = _normalize_to_date(target_date)
    if not doc_clean or not d_target:
        return [], 0

    existing_dates = set()
    opposite_count = 0
    if isinstance(df_shifts, pd.DataFrame) and not df_shifts.empty and 'Date' in df_shifts.columns and 'Supernumerary' in df_shifts.columns:
        cache_key = (id(df_shifts), len(df_shifts))
        doc_index = _PREVIEW_DOC_INDEX_CACHE.get("index") if _PREVIEW_DOC_INDEX_CACHE.get("key") == cache_key else None
        if doc_index is None:
            doc_index = {}
            dates_col = df_shifts['Date'].tolist()
            supers_col = df_shifts['Supernumerary'].tolist()
            clasifs_col = (
                df_shifts['Classification'].tolist()
                if 'Classification' in df_shifts.columns
                else ['Secuencia Normal'] * len(dates_col)
            )
            for raw_d, raw_s, raw_c in zip(dates_col, supers_col, clasifs_col):
                s_n = normalize_name_no_accents(raw_s)
                if not s_n:
                    continue
                d_row = _normalize_to_date(raw_d)
                if d_row is None:
                    continue
                c_low = str(raw_c or 'Secuencia Normal').lower()
                doc_index.setdefault(s_n, []).append((d_row, c_low))
            _PREVIEW_DOC_INDEX_CACHE["key"] = cache_key
            _PREVIEW_DOC_INDEX_CACHE["index"] = doc_index

        for d_row, c_low in doc_index.get(doc_clean, ()):
            existing_dates.add(d_row)
            if d_row >= d_target and abs((d_row - d_target).days) % 14 != 0:
                if "compensaci" not in c_low and "cambio" not in c_low:
                    opposite_count += 1

    future_dates = calcular_fechas_secuencia(d_target, weeks_horizon=weeks_horizon, include_base=False)
    future_dates_to_add = [fd for fd in future_dates if fd not in existing_dates]
    return future_dates_to_add, opposite_count


def _colectar_remociones_secuencia(
    df_work,
    doc_clean,
    d_target,
    remove_opposite_from_date=None,
    remove_source_sequence_date=None,
):
    """Identifica turnos futuros a eliminar al ubicar o trasladar un médico de secuencia."""
    if df_work.empty or 'Date' not in df_work.columns or 'Supernumerary' not in df_work.columns:
        return set()

    d_opp_from = _normalize_to_date(remove_opposite_from_date)
    d_src = _normalize_to_date(remove_source_sequence_date)
    if d_opp_from is None and d_src is None:
        return set()

    indices_to_drop = set()
    min_src_from = min(d_src, d_target) if d_src else None

    dates_col = df_work['Date'].tolist()
    supers_col = df_work['Supernumerary'].tolist()
    clasifs_col = (
        df_work['Classification'].tolist()
        if 'Classification' in df_work.columns
        else ['Secuencia Normal'] * len(dates_col)
    )

    for idx, raw_d, raw_s, raw_c in zip(df_work.index, dates_col, supers_col, clasifs_col):
        if normalize_name_no_accents(raw_s) != doc_clean:
            continue
        d_row = _normalize_to_date(raw_d)
        if d_row is None:
            continue
        c_low = str(raw_c or 'Secuencia Normal').lower()
        if "compensaci" in c_low:
            continue

        if d_src is not None and d_row >= min_src_from and abs((d_row - d_src).days) % 14 == 0:
            indices_to_drop.add(idx)
        elif d_opp_from is not None and d_row >= d_opp_from and abs((d_row - d_target).days) % 14 != 0:
            if "cambio" not in c_low:
                indices_to_drop.add(idx)

    return indices_to_drop


def planificar_replicacion_secuencia(
    df_shifts,
    doctor_name,
    target_date,
    target_sheet=None,
    observation='',
    clasificacion='Secuencia Normal',
    weeks_horizon=52,
    include_target=True,
    remove_opposite_from_date=None,
    remove_source_sequence_date=None,
):
    """
    Calcula de forma pura e idempotente el lote de mutaciones (ELIMINAR/REEMPLAZAR/AGREGAR)
    y el DataFrame actualizado al programar o reubicar a un médico en una secuencia quincenal.
    """
    doc_clean = normalize_name_no_accents(doctor_name)
    d_target = _normalize_to_date(target_date)
    base_cols = [
        'Sheet', 'Month_Header', 'Date', 'Year', 'Month', 'Supernumerary',
        'Excel_Row', 'Excel_Col', 'Header_Row', 'Observation', 'Classification'
    ]
    df_work = df_shifts.copy() if isinstance(df_shifts, pd.DataFrame) and not df_shifts.empty else pd.DataFrame(columns=base_cols)
    empty_resumen = {'added_dates': [], 'added_items': [], 'removed_items': []}
    if not doc_clean or not d_target:
        return [], df_work, empty_resumen

    indices_to_drop = _colectar_remociones_secuencia(
        df_work,
        doc_clean=doc_clean,
        d_target=d_target,
        remove_opposite_from_date=remove_opposite_from_date,
        remove_source_sequence_date=remove_source_sequence_date,
    )

    mods_remove = []
    removed_items = []
    if indices_to_drop:
        supers_norm = df_work['Supernumerary'].apply(normalize_name_no_accents)
        indices_by_name = {}
        for cp_idx, cp_norm in supers_norm.items():
            if cp_idx not in indices_to_drop:
                indices_by_name.setdefault(cp_norm, []).append(cp_idx)

        for idx in sorted(indices_to_drop):
            row_del = df_work.loc[idx]
            d_del = _normalize_to_date(row_del.get('Date'))
            sheet_del = str(row_del.get('Sheet', f"SABADOS {d_del.year if d_del else d_target.year}"))
            clasif_del = str(row_del.get('Classification', 'Secuencia Normal'))
            obs_del = str(row_del.get('Observation', '') or '')

            # Si se elimina un intercambio activo, restaurar contraparte a Secuencia Normal
            if "Cambio de turno con " in clasif_del and 'Classification' in df_work.columns:
                cp_name = normalize_name_no_accents(clasif_del.replace("Cambio de turno con ", ""))
                for cp_idx in indices_by_name.get(cp_name, ()):
                    cp_clasif = str(df_work.loc[cp_idx].get('Classification', ''))
                    if doc_clean in normalize_name_no_accents(cp_clasif):
                        cp_row = df_work.loc[cp_idx]
                        cp_date = _normalize_to_date(cp_row.get('Date'))
                        mods_remove.append({
                            'sheet': str(cp_row.get('Sheet', f"SABADOS {cp_date.year if cp_date else d_target.year}")),
                            'date': cp_date,
                            'original_name': cp_name,
                            'new_name': cp_name,
                            'row': int(cp_row.get('Excel_Row', 0) or 0),
                            'col': int(cp_row.get('Excel_Col', 0) or 0),
                            'type': 'REEMPLAZAR',
                            'observaciones': str(cp_row.get('Observation', '') or ''),
                            'clasificacion': 'Secuencia Normal',
                        })
                        df_work.loc[cp_idx, 'Classification'] = 'Secuencia Normal'

            removed_items.append({
                'sheet': sheet_del,
                'date': d_del,
                'doc': doc_clean,
                'obs': obs_del,
                'clasificacion': clasif_del,
            })
            mods_remove.append({
                'sheet': sheet_del,
                'date': d_del,
                'original_name': doc_clean,
                'new_name': '',
                'row': int(row_del.get('Excel_Row', 0) or 0),
                'col': int(row_del.get('Excel_Col', 0) or 0),
                'type': 'ELIMINAR',
                'observaciones': '',
                'clasificacion': clasif_del,
            })

        df_work = df_work.drop(index=list(indices_to_drop)).reset_index(drop=True)

    # Construir mapas de turnos restantes en una sola pasada lineal (sin iterrows)
    existing_on_date = {}
    sheet_by_date = {}
    if not df_work.empty and 'Date' in df_work.columns:
        dates_col = df_work['Date'].tolist()
        sheets_col = df_work['Sheet'].tolist() if 'Sheet' in df_work.columns else [None] * len(dates_col)
        supers_col = df_work['Supernumerary'].tolist() if 'Supernumerary' in df_work.columns else [None] * len(dates_col)
        for raw_d, raw_sh, raw_sup in zip(dates_col, sheets_col, supers_col):
            d_cur = _normalize_to_date(raw_d)
            if not d_cur:
                continue
            if raw_sh is not None and pd.notna(raw_sh) and d_cur not in sheet_by_date:
                sheet_by_date[d_cur] = str(raw_sh)
            if raw_sup is not None:
                n_cur = normalize_name_no_accents(raw_sup)
                if n_cur:
                    existing_on_date.setdefault(d_cur, set()).add(n_cur)

    candidate_dates = calcular_fechas_secuencia(
        d_target, weeks_horizon=weeks_horizon, include_base=include_target
    )
    obs_clean = str(observation or '').strip()
    clasif_clean = str(clasificacion or 'Secuencia Normal').strip()

    mods_add = []
    new_rows = []
    added_dates = []
    added_items = []

    for fd in candidate_dates:
        if doc_clean in existing_on_date.get(fd, set()):
            continue
        fd_sheet = target_sheet if (fd == d_target and target_sheet) else sheet_by_date.get(fd, f"SABADOS {fd.year}")
        fd_obs = obs_clean if fd == d_target else ''

        mods_add.append({
            'sheet': fd_sheet,
            'date': fd,
            'original_name': '',
            'new_name': doc_clean,
            'row': 0,
            'col': 0,
            'type': 'AGREGAR',
            'observaciones': fd_obs,
            'clasificacion': clasif_clean,
        })
        new_rows.append({
            'Sheet': fd_sheet,
            'Month_Header': MONTH_NAMES_SP.get(fd.month, 'EXTRA'),
            'Date': fd,
            'Year': fd.year,
            'Month': fd.month,
            'Supernumerary': doc_clean,
            'Excel_Row': 0,
            'Excel_Col': 0,
            'Header_Row': 0,
            'Observation': fd_obs,
            'Classification': clasif_clean,
        })
        added_dates.append(fd)
        added_items.append({
            'sheet': fd_sheet,
            'date': fd,
            'doc': doc_clean,
            'obs': fd_obs,
            'clasificacion': clasif_clean,
        })

    if new_rows:
        df_work = pd.concat([df_work, pd.DataFrame(new_rows)], ignore_index=True)

    compact_mods = []
    d_src_rem = _normalize_to_date(remove_source_sequence_date)
    d_opp_rem = _normalize_to_date(remove_opposite_from_date)
    if d_src_rem is not None and indices_to_drop:
        min_src_from = min(d_src_rem, d_target)
        d_earliest = d_src_rem
        while (d_earliest - datetime.timedelta(weeks=2)) >= min_src_from:
            d_earliest -= datetime.timedelta(weeks=2)
        compact_mods.append({
            'sheet': target_sheet or f"SABADOS {d_earliest.year}",
            'date': d_earliest,
            'original_name': doc_clean,
            'new_name': '',
            'row': 1,
            'col': 0,
            'type': 'ELIMINAR_SEQ',
            'observaciones': '',
            'clasificacion': 'Secuencia Normal',
        })
    elif d_opp_rem is not None and indices_to_drop:
        same_parity_opp = abs((d_opp_rem - d_target).days) % 14 == 0
        compact_mods.append({
            'sheet': target_sheet or f"SABADOS {d_opp_rem.year}",
            'date': d_opp_rem,
            'original_name': doc_clean,
            'new_name': '',
            'row': 2 if same_parity_opp else 1,
            'col': 0 if same_parity_opp else 1,
            'type': 'ELIMINAR_SEQ',
            'observaciones': '',
            'clasificacion': 'Secuencia Normal',
        })

    if mods_add:
        if len(mods_add) == 1:
            compact_mods.append(mods_add[0])
        else:
            has_anchor = include_target and (d_target in added_dates)
            compact_mods.append({
                'sheet': target_sheet or sheet_by_date.get(d_target, f"SABADOS {d_target.year}"),
                'date': d_target,
                'original_name': '',
                'new_name': doc_clean,
                'row': int(weeks_horizon or 52),
                'col': 1 if has_anchor else 0,
                'type': 'AGREGAR_SEQ',
                'observaciones': obs_clean if has_anchor else '',
                'clasificacion': clasif_clean,
            })

    return mods_remove + mods_add, df_work, {
        'added_dates': added_dates,
        'added_items': added_items,
        'removed_items': removed_items,
        'compact_mods': compact_mods,
    }


def add_shifts_batch(excel_path, shifts_list):
    mods_list = []
    for s in shifts_list:
        new_name = normalize_name_no_accents(s['doc'])
        if not new_name:
            continue
        mods_list.append({
            'sheet': s['sheet'],
            'date': s['date'],
            'original_name': '',
            'new_name': new_name,
            'row': 0,
            'col': 0,
            'type': 'AGREGAR',
            'observaciones': s.get('obs', ''),
            'clasificacion': s.get('clasificacion', 'Secuencia Normal')
        })
    if mods_list:
        if async_mode:
            enqueue_modifications_async(excel_path, mods_list)
        else:
            save_modifications_batch(excel_path, mods_list)
    return True

