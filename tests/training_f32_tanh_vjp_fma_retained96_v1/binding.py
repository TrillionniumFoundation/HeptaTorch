"""Retain the entire original consumer while delegating to actual FMA cold admission."""
import hashlib,json
from pathlib import Path
_HERE=Path(__file__).resolve().parent
_ROOT=_HERE.parents[1]
_RAW=(_ROOT/"tests/f64_retained_optimizer_v2/binding.py").read_bytes()
_DERIVE_RAW=(_ROOT/"tests/training_f32_tanh_vjp_fma_shared_v1/derive.py").read_bytes()
if dict(bytes=len(_DERIVE_RAW),sha256=hashlib.sha256(_DERIVE_RAW).hexdigest())!={'bytes':774,'sha256':'3301631596ba63ee6bf156fc26345a685abde8db361bbe404f16ef60908554a6'}:raise ValueError("entire immutable inverse helper")
_D={};exec(compile(_DERIVE_RAW,"retained96_fixed_derive","exec",dont_inherit=True,optimize=0),_D)
_CONTRACT=json.loads((_HERE/"binding-derivation.json").read_bytes())
_D["need"](_D["pin"](_RAW)==_CONTRACT["original"],"whole original consumer binding")
_TEXT,_INVERSE=_D["apply"](_RAW,[(e["before"],e["after"],e["count"]) for e in _CONTRACT["edits"]],_CONTRACT["label"])
_D["need"](_D["pin"](_TEXT.encode())==_CONTRACT["effective"],"whole complete new consumer binding")
_PREVIOUS_RAW=(_ROOT/"tests/training_f32_joint3395_retained96_v1/binding-derivation.json").read_bytes()
_PREVIOUS=json.loads(_PREVIOUS_RAW)
_D["need"](_D["pin"](_RAW)==_PREVIOUS["original"],"same entire original4470 consumer in the previous actual3395 derivation")
_PREVIOUS_TEXT,_PREVIOUS_INVERSE=_D["apply"](_RAW,[(e["before"],e["after"],e["count"]) for e in _PREVIOUS["edits"]],"complete previous actual3395 consumer")
_D["need"](_D["pin"](_PREVIOUS_TEXT.encode())==_PREVIOUS["effective"],"entire previous actual3395 consumer restored")
_NEXT=json.loads((_HERE/"binding-successor-derivation.json").read_bytes())
_D["need"](_D["pin"](_PREVIOUS_TEXT.encode())==_NEXT["original"],"whole previous consumer pin")
_CURRENT_TEXT,_CURRENT_INVERSE=_D["apply"](_PREVIOUS_TEXT.encode(),[(e["before"],e["after"],e["count"]) for e in _NEXT["edits"]],"entire FMA retained96 successor")
_D["need"](_CURRENT_TEXT==_TEXT and _D["pin"](_CURRENT_TEXT.encode())==_NEXT["effective"],"both complete inverse chains reproduce the same entire FMA consumer")
_WRAPPER_RAW=(_ROOT/"tests/training_f32_joint3395_retained96_v1/binding.py").read_bytes()
_WRAPPER=json.loads((_HERE/"binding-wrapper-derivation.json").read_bytes())
_D["need"](_D["pin"](_WRAPPER_RAW)==_WRAPPER["original"],"whole previous binding wrapper")
_WRAPPER_TEXT,_WRAPPER_INVERSE=_D["apply"](_WRAPPER_RAW,[(e["before"],e["after"],e["count"]) for e in _WRAPPER["edits"]],"whole original binding wrapper")
_D["need"](_WRAPPER_TEXT.encode()==Path(__file__).resolve().read_bytes() and _D["pin"](_WRAPPER_TEXT.encode())==_WRAPPER["effective"],"entire binding wrapper forward and inverse")
exec(compile(_TEXT,str(_HERE/"binding.py")+":complete-f32-tanh-vjp-fma-admission","exec",dont_inherit=True,optimize=0),globals())
BINDING_DERIVATION["whole_original_consumer_inverse"]=_INVERSE
BINDING_DERIVATION["complete_previous3395_consumer_inverse"]=_PREVIOUS_INVERSE
BINDING_DERIVATION["complete_fma_consumer_inverse"]=_CURRENT_INVERSE
BINDING_DERIVATION["complete_previous3395_wrapper_inverse"]=_WRAPPER_INVERSE
