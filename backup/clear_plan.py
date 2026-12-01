"""What gets cleared at the start of a new month: the senarai semak only.
Kept: buildings, doors, resident names, the map, every defect that is NOT yet Selesai, and all permanent defect records (defectLog)."""
from report_builder import is_open


def indexed(v):
    """(key, value) pairs of a Firebase array (list or {index: value})."""
    if isinstance(v, list): return [(i, x) for i, x in enumerate(v) if x]
    if isinstance(v, dict): return [(k, x) for k, x in v.items() if x]
    return []


def plan_clear(layouts):
    """Return {firebase path: None} for a multi-path PATCH on the database root."""
    out = {}
    for lid, layout in (layouts or {}).items():
        for el in ((layout or {}).get('elements') or {}).values():
            base = f'layouts/{lid}/elements/{el.get("id")}'
            if el.get('category') == 'pekerja':
                for i, door in indexed(el.get('doors')):
                    if door.get('checklist'):
                        out[f'{base}/doors/{i}/checklist'] = None
                    for key, e in (door.get('defects') or {}).items():
                        if not is_open(e): out[f'{base}/doors/{i}/defects/{key}'] = None
            else:
                for key, e in (el.get('defects') or {}).items():
                    if not is_open(e): out[f'{base}/defects/{key}'] = None
    return out


def plan_elektrik_clear(layouts, month):
    """Electricity: the month's readings leave Firebase (they are in the Excel). The last reading of every meter is kept as its
    bacaan awal, so next month's 'bacaan lepas' still starts from the right number. Meter pictures of that month are deleted too."""
    out = {}
    for lid, layout in (layouts or {}).items():
        ek = (layout or {}).get('elektrik') or {}
        cur = (ek.get('bacaan') or {}).get(month) or {}
        if not cur: continue
        for unit, rec in cur.items():
            rec = rec or {}
            try:
                out[f'layouts/{lid}/elektrik/meter/{unit}/bacaanAwal'] = float(rec['bacaanKini']) if not float(rec['bacaanKini']).is_integer() else int(float(rec['bacaanKini']))
            except (KeyError, TypeError, ValueError):
                pass
            g = rec.get('gambar')
            if g and not str(g).startswith('data:'): out[f'photos/{g}'] = None
        out[f'layouts/{lid}/elektrik/bacaan/{month}'] = None
    return out
