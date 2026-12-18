"""Keep the complete training primitives; delegate only cold admission to the full3271 reader."""
import json
from pathlib import Path
import derive
_SHARED=Path(__file__).resolve().parent
_raw=(_SHARED/"basis-binding3168.py").read_bytes()
_proof=json.loads((_SHARED/"binding-derivation.json").read_bytes())
derive.need(derive.pin(_raw)==_proof["basis"],"complete original3168 shared binding")
_effective,BINDING_DERIVATION=derive.apply(_raw,[(e["before"],e["after"],e["count"]) for e in _proof["edits"]],"complete3168 binding with explicit unchanged3271 root cold admission")
derive.need(derive.pin(_effective.encode())==_proof["effective"],"complete effective shared binding and whole inverse")
exec(compile(_effective,str(_SHARED/"binding.py")+":full-current3271-admission","exec",dont_inherit=True,optimize=0),globals())
