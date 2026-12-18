"""Four complete binding inverses, unchanged numeric primitives, actual3397 admission."""
import json
from pathlib import Path
import derive
_SHARED=Path(__file__).resolve().parent
_stages=(
 ("basis-binding3168.py","basis-binding3271.py","original-binding3271-derivation.json"),
 ("basis-binding3271.py","basis-binding3368.py","original-binding3368-derivation.json"),
 ("basis-binding3368.py","basis-binding3395.py","original-binding3395-derivation.json"),
 ("basis-binding3395.py",None,"binding-derivation.json"),
)
_inverses=[]
for _before_name,_after_name,_proof_name in _stages:
 _raw=(_SHARED/_before_name).read_bytes()
 _proof=json.loads((_SHARED/_proof_name).read_bytes())
 derive.need(derive.pin(_raw)==_proof["basis"],"every complete original binding identity")
 _text,_inverse=derive.apply(_raw,[(e["before"],e["after"],e["count"]) for e in _proof["edits"]],"whole binding stage "+_before_name)
 derive.need(derive.pin(_text.encode())==_proof["effective"],"every entire effective binding identity")
 if _after_name is not None:derive.need(_text.encode()==(_SHARED/_after_name).read_bytes(),"entire next original binding is materialized without fragments")
 _inverses.append(_inverse)
_effective=_text
BINDING_DERIVATION=dict(_inverses[-1])
_previous=dict(_inverses[-2]);_older=dict(_inverses[-3]);_older["complete_previous_binding_inverse"]=_inverses[0]
_previous["complete_previous_binding_inverse"]=_older
BINDING_DERIVATION["complete_previous_binding_inverse"]=_previous
BINDING_DERIVATION["complete_previous_binding_inverses"]=_inverses[:-1]
exec(compile(_effective,str(_SHARED/"binding.py")+":full-current3397-admission","exec",dont_inherit=True,optimize=0),globals())
