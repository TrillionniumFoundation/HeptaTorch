"""Entire current paired admission, with no inherited numerical qualification."""
from pathlib import Path as _Path
import json as _json
import derive as _derive
_HERE=_Path(__file__).resolve().parent
_ROOT=_HERE.parents[1]
_path=_ROOT/'tests/current_f64_clone3143_v1/binding.py'
_raw=_path.read_bytes()
_d=_json.loads((_HERE/'derivations.json').read_bytes())['binding']
_derive.need(_derive.pin(_raw)==_d['original'],'complete fixed prior binding')
_prior=dict(__name__='saved3146_prior_binding',__file__=str(_HERE/'binding.py'))
exec(compile(_raw,str(_path),'exec',dont_inherit=True,optimize=0),_prior)
_base=_prior['_effective'].encode()
_derive.need(_derive.pin(_base)==_d['prior_effective'],'complete effective3143 source')
_effective,_proof=_derive.apply(_base,[(x['before'],x['after'],x['count']) for x in _d['current']['edits']],_d['current']['label'])
_derive.need(_proof==_d['current'] and _path.read_bytes()==_raw,'entire inverse and unchanged physical original')
BINDING_DERIVATION=dict(complete_prior=_prior['BINDING_DERIVATION'],complete_current=_proof)
exec(compile(_effective,str(_path)+':whole3146-seven-sources','exec',dont_inherit=True,optimize=0),globals())
