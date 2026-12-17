"""Complete previous3147 binding, with one explicit both-gradient candidate layer."""
import json
from pathlib import Path
import derive
_ROOT=Path(__file__).resolve().parents[2]
_PRIOR=_ROOT/"tests/current_f64_sgd3147_saved_v1/binding.py"
_raw=_PRIOR.read_bytes()
derive.need(derive.pin(_raw)=={'bytes': 3420, 'sha256': '5b5ee0005ab6d3f08f4b67cdf2a2e37c22db9b218fcd05d12cdc903222265bca'},"entire original3147 wrapper")
_prior=dict(__name__="f64_binary_actual_previous_binding",__file__=str(Path(__file__).resolve()))
exec(compile(_raw,str(_PRIOR),"exec",dont_inherit=True,optimize=0),_prior)
_proof=json.loads(Path(__file__).with_name("binding-derivation.json").read_bytes())
derive.need(derive.pin(_prior["_effective"].encode())==_proof["original"],"entire original effective3147 admission")
_effective,_inverse=derive.apply(_prior["_effective"].encode(),[(x["before"],x["after"],x["count"]) for x in _proof["edits"]],"whole3147-to3161 binding")
derive.need(derive.pin(_effective.encode())==_proof["effective"] and _PRIOR.read_bytes()==_raw,"whole exact new admission")
BINDING_DERIVATION=dict(complete_previous_binding_inverse=_prior["BINDING_DERIVATION"],complete_current_inverse=_inverse)
exec(compile(_effective,str(Path(__file__).resolve())+":complete3161-admission","exec",dont_inherit=True,optimize=0),globals())
