"""Freeze a profile only after both full actual cold trees pass."""
from pathlib import Path as _Path
import json as _json
import sys as _sys
_HERE=_Path(__file__).resolve().parent
_sys.path.insert(0,str(_HERE))
import derive as _derive
_ROOT=_HERE.parents[1]
_path=_ROOT/'tests/current_f64_clone3143_v1/observe_build.py'
_raw=_path.read_bytes()
_d=_json.loads((_HERE/'derivations.json').read_bytes())['observe_build']
_derive.need(_derive.pin(_raw)==_d['original'],'whole prior actual-profile observer')
_prior=dict(__name__='saved3146_prior_observer',__file__=str(_HERE/'observe_build.py'))
exec(compile(_raw,str(_path),'exec',dont_inherit=True,optimize=0),_prior)
_base=_prior['_effective'].encode()
_derive.need(_derive.pin(_base)==_d['prior_effective'],'whole effective observer')
_effective,_proof=_derive.apply(_base,[(x['before'],x['after'],x['count']) for x in _d['current']['edits']],_d['current']['label'])
_derive.need(_proof==_d['current'] and _path.read_bytes()==_raw,'entire observer inverse')
SOURCE_DERIVATION=_proof
exec(compile(_effective,str(_path)+':actual3146-profile','exec',dont_inherit=True,optimize=0),globals())
