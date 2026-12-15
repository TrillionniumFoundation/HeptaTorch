#!/usr/bin/env python3
"""Exact same-function-count cold successor for the depth8 boundary."""
import hashlib,importlib.util,sys,types
from pathlib import Path
HERE=Path(__file__).resolve().parent
PREVIOUS=HERE.parent/"cross_family_views_v2"
PREVIOUS_SHA="98b326b6a9054e20eb38cafc46fe6228aa6a7049b8dacd7d2622718e017d3442"
COMPOSER_SHA="9228a0596bb93f2e75cbf9f1987cbddc39768b50194d8116899073e33adb5fbf"
SOURCE="ce9484a5681043f98e570c5f9aa08dbcd9e47c31da1a7eaa14a41f3f8ef0d4fd"
def need(ok,message):
    if not ok:raise ValueError(message)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def derive():
    p=PREVIOUS/"build.py";raw=p.read_bytes();need(sha(raw)==PREVIOUS_SHA,"whole fixed gradient-role builder")
    spec=importlib.util.spec_from_file_location("cross2230_role_builder",p);previous=importlib.util.module_from_spec(spec);spec.loader.exec_module(previous)
    old,path,original,image_proof,role_proof=previous.derive()
    changes=[
      ('SOURCE = "16a403eb229abe0663c7f04af34319eb0cf736fb00fdaf9702860498208a0a9c"','SOURCE = "'+SOURCE+'"'),
      ('schema="heptatorch.cross217220.cold-build-gradient-role.v2"','schema="heptatorch.cross217220.cold-build-depth-boundary.v3"'),
      ('"cross217220-canonical-views2230-v2"','"cross217220-canonical-views2230-v3"'),
      ('    report["gradient_role_adapter"] = _CURRENT_DERIVATION\n','    report["gradient_role_adapter"] = _CURRENT_DERIVATION\n    report["depth_boundary_adapter"] = _DEPTH_DERIVATION\n'),
      ('        bind(_CURRENT_COMPOSER, _CURRENT_COMPOSER_SHA)\n','        bind(_CURRENT_COMPOSER, _CURRENT_COMPOSER_SHA)\n        bind(_DEPTH_ADAPTER, _DEPTH_ADAPTER_SHA)\n        bind(_DEPTH_COMPOSER, _DEPTH_COMPOSER_SHA)\n')]
    derived=original
    for before,after in changes:
        need(derived.count(before.encode())==1,"one exact whole depth-builder context");derived=derived.replace(before.encode(),after.encode(),1)
    inverse=derived
    for before,after in reversed(changes):
        need(inverse.count(after.encode())==1,"one exact inverse depth-builder context");inverse=inverse.replace(after.encode(),before.encode(),1)
    need(inverse==original and p.read_bytes()==raw,"whole original gradient-role builder inverse")
    proof=dict(schema="heptatorch.cross-family-depth-boundary.build-adapter.v3",original_gradient_role_builder_sha256=sha(original),
        derived_sha256=sha(derived),complete_original_gradient_role_builder_inverse=True,declared_changes=len(changes),
        source_sha256=SOURCE,functions=2230,all_original_parent527_source_tool_compiler_object_stack_process_custody_predicates_preserved=True)
    return previous,old,path,derived,image_proof,role_proof,proof
def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"Python -I -S -B")
    previous,old,path,derived,image_proof,role_proof,proof=derive()
    m=types.ModuleType("cross2230_depth_builder");m.__file__=str(path)
    m.__dict__.update(_DERIVATION=image_proof,_ORIGINAL_SHA=old.ORIGINAL_SHA,_ADAPTER=previous.PREVIOUS/"build_image16.py",
        _ADAPTER_SHA=previous.ADAPTER_SHA,_PORTABLE_SHA=old.PORTABLE_SHA,_LOCK_SHA=old.LOCK_SHA,
        _CURRENT_DERIVATION=role_proof,_CURRENT_ADAPTER=PREVIOUS/"build.py",_CURRENT_ADAPTER_SHA=PREVIOUS_SHA,
        _CURRENT_COMPOSER=PREVIOUS/"compose.py",_CURRENT_COMPOSER_SHA=previous.COMPOSER_SHA,
        _DEPTH_DERIVATION=proof,_DEPTH_ADAPTER=Path(__file__).resolve(),_DEPTH_ADAPTER_SHA=sha(Path(__file__).read_bytes()),
        _DEPTH_COMPOSER=HERE/"compose.py",_DEPTH_COMPOSER_SHA=COMPOSER_SHA)
    exec(compile(derived,str(path)+":depth-v3","exec",dont_inherit=True,optimize=0),m.__dict__);m.main()
if __name__=="__main__":main()
