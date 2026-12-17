"""Whole original105 source preflight with the explicit current paired interface."""
from pathlib import Path as _Path
import json as _json
import sys as _sys
_HERE=_Path(__file__).resolve().parent
_sys.path.insert(0,str(_HERE))
import derive as _derive
_ROOT=_HERE.parents[1]
_path=_ROOT/'tests/f64_inplace_ad_saved_v5/check.py'
_raw=_path.read_bytes()
_d=_json.loads((_HERE/'derivations.json').read_bytes())['check']
_derive.need(_derive.pin(_raw)==_d['original'],'complete frozen v5 preflight')
_effective,_proof=_derive.apply(_raw,[(x['before'],x['after'],x['count']) for x in _d['edits']],_d['label'])
_derive.need(_proof==_d and _path.read_bytes()==_raw,'whole original preflight inverse')
exec(compile(_effective,str(_path)+':current3146-complete-interface','exec',dont_inherit=True,optimize=0),globals())
