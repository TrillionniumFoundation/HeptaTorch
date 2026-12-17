"""Whole original2+12 clone gate with only complete3143 admission and source capture adaptation"""
import hashlib as _hashlib
import json as _json
from pathlib import Path as _Path
import derive as _derive
_ROOT=_Path(__file__).resolve().parents[2]
_ORIGINAL=_ROOT/'tests/common2778_f64_clone_v1/adapter.py'
_raw=_ORIGINAL.read_bytes()
if _derive.pin(_raw)!={'bytes': 10484, 'sha256': '34bbe8b80e085aa2e4eed0290fdada927740104e7872dee7100ec353a7617d10'}:raise ValueError("entire frozen original source")
_edits=_json.loads('[["tests/common2778_native_v1/binding.py","tests/current_f64_clone3143_v1/binding.py",1],["OWN = (\\"adapter.py\\", \\"single.py\\", \\"chain.py\\", \\"source-lock.json\\")","OWN = (\'binding.py\', \'paired_readback.py\', \'derive.py\', \'observe_build.py\', \'adapter.py\', \'single.py\', \'chain.py\', \'source-lock.json\', \'execution-lock.json\', \'derivations.json\', \'check.py\')",1],["    value = importlib.util.module_from_spec(spec)\\n    spec.loader.exec_module(value)","    value = importlib.util.module_from_spec(spec)\\n    sys.modules[name] = value\\n    spec.loader.exec_module(value)",1],["heptatorch.common2778.complete-clone-populations.binding-lock.v1","heptatorch.current3143.complete-clone.source-lock.v1",1],["clone_populations_common2778_shared_complete_binding","clone_populations_current3143_shared_complete_binding",1],[":complete-common2778-binding",":complete-current3143-binding",1],["common2778_whole_original_","current3143_whole_original_",1],["common2778_complete_","current3143_complete_",1],["actual common2778.","actual current3143.",1]]')
_effective,_proof=_derive.apply(_raw,_edits,'Whole original2+12 clone gate with only complete3143 admission and source capture adaptation')
if _derive.pin(_effective.encode())!={'bytes': 10635, 'sha256': 'dcffbf40e5d3a0f824cc23755a4ba9b79c724b36177c2e1953531163d33d2ef6'} or _ORIGINAL.read_bytes()!=_raw:raise ValueError("whole source before/after and full inverse")
SOURCE_DERIVATION=_proof
exec(compile(_effective,str(_ORIGINAL)+":current3143-whole-inverse","exec",dont_inherit=True,optimize=0),globals())
