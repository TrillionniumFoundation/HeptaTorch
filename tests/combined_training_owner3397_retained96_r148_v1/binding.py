"""Retain the entire original consumer while delegating to actual3397 cold admission."""
import hashlib,json
from pathlib import Path
_HERE=Path(__file__).resolve().parent
_ROOT=_HERE.parents[1]
_RAW=(_ROOT/"tests/f64_retained_optimizer_v2/binding.py").read_bytes()
_DERIVE_RAW=(_ROOT/"tests/combined_training_owner3397_shared_r148_v1/derive.py").read_bytes()
if dict(bytes=len(_DERIVE_RAW),sha256=hashlib.sha256(_DERIVE_RAW).hexdigest())!={'bytes':774,'sha256':'3301631596ba63ee6bf156fc26345a685abde8db361bbe404f16ef60908554a6'}:raise ValueError("entire immutable inverse helper")
_D={};exec(compile(_DERIVE_RAW,"retained96_fixed_derive","exec",dont_inherit=True,optimize=0),_D)
_CONTRACT=json.loads((_HERE/"binding-derivation.json").read_bytes())
_D["need"](_D["pin"](_RAW)==_CONTRACT["original"],"whole original consumer binding")
_TEXT,_INVERSE=_D["apply"](_RAW,[(e["before"],e["after"],e["count"]) for e in _CONTRACT["edits"]],_CONTRACT["label"])
_D["need"](_D["pin"](_TEXT.encode())==_CONTRACT["effective"],"whole complete new consumer binding")
exec(compile(_TEXT,str(_HERE/"binding.py")+":complete-3397-admission","exec",dont_inherit=True,optimize=0),globals())
BINDING_DERIVATION["whole_original_consumer_inverse"]=_INVERSE
