"""Two complete binding inverses, unchanged numerical primitives, actual3368 admission."""
import json
from pathlib import Path
import derive
_SHARED=Path(__file__).resolve().parent
_old=(_SHARED/"basis-binding3168.py").read_bytes()
_previous=json.loads((_SHARED/"original-binding3271-derivation.json").read_bytes())
derive.need(derive.pin(_old)==_previous["basis"],"complete original3168 source")
_basis,_prior_inverse=derive.apply(_old,[(e["before"],e["after"],e["count"]) for e in _previous["edits"]],"complete original3168 to original3271 binding")
derive.need(derive.pin(_basis.encode())==_previous["effective"] and _basis.encode()==(_SHARED/"basis-binding3271.py").read_bytes(),"whole original3271 source and prior inverse")
_proof=json.loads((_SHARED/"binding-derivation.json").read_bytes())
derive.need(derive.pin(_basis.encode())==_proof["basis"],"complete original3271 binding")
_effective,BINDING_DERIVATION=derive.apply(_basis.encode(),[(e["before"],e["after"],e["count"]) for e in _proof["edits"]],"complete3271 binding with explicit actual3368 dense admission")
derive.need(derive.pin(_effective.encode())==_proof["effective"],"complete effective shared binding and whole inverse")
BINDING_DERIVATION["complete_previous_binding_inverse"]=_prior_inverse
exec(compile(_effective,str(_SHARED/"binding.py")+":full-current3368-admission","exec",dont_inherit=True,optimize=0),globals())
