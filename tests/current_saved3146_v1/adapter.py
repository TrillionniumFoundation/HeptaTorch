"""Entire original105 v5 pipeline, with only its full candidate binding replaced."""
from pathlib import Path as _Path
import json as _json
import derive as _derive
_HERE=_Path(__file__).resolve().parent
_ROOT=_HERE.parents[1]
_declarations=_json.loads((_HERE/'derivations.json').read_bytes())
_path=_ROOT/'tests/f64_inplace_ad_saved_v5/adapter.py'
_raw=_path.read_bytes()
_d=_declarations['v5_pipeline']
_derive.need(_derive.pin(_raw)==_d['original'],'complete frozen v5 adapter')
_CURRENT_BINDING_EDITS=[(x['before'],x['after'],x['count']) for x in _declarations['original105_binding']['edits']]
_CURRENT_V3_EDITS=[(x['before'],x['after'],x['count']) for x in _declarations['v3_binding_factory']['edits']]
_effective,_proof=_derive.apply(_raw,[(x['before'],x['after'],x['count']) for x in _d['edits']],_d['label'])
_derive.need(_proof==_d and _path.read_bytes()==_raw,'entire v5 inverse and original unchanged')
SOURCE_DERIVATION=_proof
exec(compile(_effective,str(_path)+':sole-current3146-paired-binding','exec',dont_inherit=True,optimize=0),globals())
