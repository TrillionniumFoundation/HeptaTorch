"""Four complete binding inverses, unchanged numeric primitives, actual FMA admission."""
import json
from pathlib import Path
import derive
_SHARED=Path(__file__).resolve().parent
_wrapper_basis=(_SHARED/"basis-binding-wrapper3395.py").read_bytes()
_wrapper_proof=json.loads((_SHARED/"binding-wrapper-derivation.json").read_bytes())
derive.need(derive.pin(_wrapper_basis)==_wrapper_proof["basis"],"complete original3395 binding wrapper identity")
_wrapper_current,_wrapper_inverse=derive.apply(_wrapper_basis,[(e["before"],e["after"],e["count"]) for e in _wrapper_proof["edits"]],"whole binding wrapper successor")
derive.need(_wrapper_current.encode()==Path(__file__).resolve().read_bytes() and derive.pin(_wrapper_current.encode())==_wrapper_proof["derived"],"entire binding wrapper inverse")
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
_previous=dict(_inverses[0])
for _stage in _inverses[1:-1]:
 _linked=dict(_stage);_linked["complete_previous_binding_inverse"]=_previous;_previous=_linked
BINDING_DERIVATION["complete_previous_binding_inverse"]=_previous
BINDING_DERIVATION["complete_previous_binding_inverses"]=_inverses[:-1]
exec(compile(_effective,str(_SHARED/"binding.py")+":full-current-f32-tanh-vjp-fma-admission","exec",dont_inherit=True,optimize=0),globals())
