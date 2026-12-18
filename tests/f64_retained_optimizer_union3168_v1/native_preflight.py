"""Whole previous retained96 source; explicit union3168 admission only."""
import json,hashlib
from pathlib import Path
_UNION_HERE=Path(__file__).resolve().parent
_UNION_ROOT=_UNION_HERE.parents[1]
_UNION_ORIGINAL=_UNION_ROOT/'tests/f64_retained_optimizer_v3/native_preflight.py'
_union_derive_path=_UNION_ROOT/"tests/current3168_native_v1/derive.py"
_union_derive={}
_union_derive_raw=_union_derive_path.read_bytes()
if dict(bytes=len(_union_derive_raw),sha256=hashlib.sha256(_union_derive_raw).hexdigest())!={'bytes': 774, 'sha256': '3301631596ba63ee6bf156fc26345a685abde8db361bbe404f16ef60908554a6'}:raise ValueError("complete shared strict source derivation")
exec(compile(_union_derive_raw,str(_union_derive_path),"exec",dont_inherit=True,optimize=0),_union_derive)
_union_raw=_UNION_ORIGINAL.read_bytes()
_union_derive["need"](_union_derive["pin"](_union_raw)=={'bytes': 1300, 'sha256': '07b1431b6369bde6afbeb13b82139b3ad5cf415876cf85a8c41fd533e59a741b'},"entire frozen parameter-NaN consumer wrapper")
_union_text,_union_proof=_union_derive["apply"](_union_raw,json.loads('[["\'[[\\"modules[name]=binding.load(HERE/(name+\\\\\\\\\\".py\\\\\\\\\\"),\\\\\\\\\\"retained96_complete_source_\\\\\\\\\\"+name)\\", \\"modules[name]=binding.load((SUCCESSOR_HERE if name in (\\\\\\\\\\"run\\\\\\\\\\",\\\\\\\\\\"gate_stage\\\\\\\\\\") else HERE)/(name+\\\\\\\\\\".py\\\\\\\\\\"),\\\\\\\\\\"retained96_complete_source_\\\\\\\\\\"+name)\\", 1], [\\"heptatorch.retained96.complete-source-check.v1\\", \\"heptatorch.retained96.parameter-nan.complete-source-check.v1\\", 1]]\'", "\'[[\\"modules[name]=binding.load(HERE/(name+\\\\\\\\\\".py\\\\\\\\\\"),\\\\\\\\\\"retained96_complete_source_\\\\\\\\\\"+name)\\", \\"modules[name]=binding.load((SUCCESSOR_HERE if name in (\\\\\\\\\\"run\\\\\\\\\\",\\\\\\\\\\"gate_stage\\\\\\\\\\") else HERE)/(name+\\\\\\\\\\".py\\\\\\\\\\"),\\\\\\\\\\"retained96_complete_source_\\\\\\\\\\"+name)\\", 1], [\\"heptatorch.retained96.complete-source-check.v1\\", \\"heptatorch.retained96.union3168.complete-source-check.v1\\", 1]]\'", 1], ["{\'bytes\': 3440, \'sha256\': \'cab5bcbf0c0c6f7ed6b9ea18389f13ed59161bd7a3e6e1854ffab4836a531a7e\'}", "{\'bytes\': 3436, \'sha256\': \'dca75e15f85e12f7a1805697a647bc2c475ecb5ec57fc8e319d5d82a50728ce8\'}", 1]]'),"whole retained96 union3168 native_preflight.py")
_union_derive["need"](_union_derive["pin"](_union_text.encode())=={'bytes': 1296, 'sha256': 'd7fe52e0a5588348e227282846edd5a7ece42f1e03f9aab723e0c2f6e3a7dfaf'} and _UNION_ORIGINAL.read_bytes()==_union_raw,"entire previous source inverse")
_union_scope=dict(__name__="retained96_union3168_source_preflight",__file__=str(_UNION_HERE/"native_preflight.py"))
exec(compile(_union_text,str(_UNION_ORIGINAL)+":complete-union3168","exec",dont_inherit=True,optimize=0),_union_scope)
DERIVATION=dict(complete_previous_wrapper_inverse=_union_proof,complete_original_preflight=_union_scope["DERIVATION"])
main=_union_scope["main"]
if __name__=="__main__":main()
