#!/usr/bin/env python3
"""Complete frozen2230 image16 builder extended to exact terminal Add2280."""
import hashlib,importlib.util,sys,types
from pathlib import Path
HERE=Path(__file__).resolve().parent
PREVIOUS=HERE.parent/"cross_family_views_v3"
PREVIOUS_SHA="700724231b3f8379ac50ccdf6230a0302c9594bb12b24f8b41d0da6901c7824f"
SOURCE="784fbc8e557298783b9a75fa573fbcc689388a56da650ba465527e44cea25fd9"
def need(ok,message):
    if not ok:raise ValueError(message)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def derive():
    p=PREVIOUS/"build.py";raw=p.read_bytes();need(sha(raw)==PREVIOUS_SHA,"whole frozen depth2230 builder")
    spec=importlib.util.spec_from_file_location("cross224_frozen_depth_builder",p)
    depth=importlib.util.module_from_spec(spec);spec.loader.exec_module(depth)
    previous,old,path,original,image_proof,role_proof,depth_proof=depth.derive()
    own={str(HERE/name):sha((HERE/name).read_bytes())for name in("compose.py","emit.py","contracts.py","schedule.py")}
    changes=[
      ('SOURCE = "ce9484a5681043f98e570c5f9aa08dbcd9e47c31da1a7eaa14a41f3f8ef0d4fd"','SOURCE = "'+SOURCE+'"'),
      ('schema="heptatorch.cross217220.cold-build-depth-boundary.v3"','schema="heptatorch.cross-family-terminal-add.cold-build.v1"'),
      ('"cross217220-canonical-views2230-v3"','"cross224-terminal-add2280-v1"'),
      ('native["functions"] == 2230','native["functions"] == 2280'),
      ('functions=2230, units=native["units_planned"]','functions=2280, units=native["units_planned"]'),
      ('    report["depth_boundary_adapter"] = _DEPTH_DERIVATION\n','    report["depth_boundary_adapter"] = _DEPTH_DERIVATION\n    report["terminal_add_adapter"] = _ADD_DERIVATION\n'),
      ('        bind(_DEPTH_COMPOSER, _DEPTH_COMPOSER_SHA)\n',
       '        bind(_DEPTH_COMPOSER, _DEPTH_COMPOSER_SHA)\n'
       '        bind(_ADD_BUILDER, _ADD_BUILDER_SHA)\n'
       '        for add_path, add_sha in _ADD_INPUTS.items():\n'
       '            bind(Path(add_path), add_sha)\n'
       '        bind(args.runtime.parent / "source-admission.json")\n')]
    derived=original
    for before,after in changes:
        need(derived.count(before.encode())==1,"one full Add builder context");derived=derived.replace(before.encode(),after.encode(),1)
    inverse=derived
    for before,after in reversed(changes):
        need(inverse.count(after.encode())==1,"one full inverse Add builder context");inverse=inverse.replace(after.encode(),before.encode(),1)
    need(inverse==original and p.read_bytes()==raw,"whole frozen2230 builder inverse")
    proof=dict(schema="heptatorch.cross-family-terminal-add.build-adapter.v1",
        original2230_builder_sha256=sha(original),derived_sha256=sha(derived),
        complete_original2230_builder_inverse=True,declared_changes=len(changes),
        source_sha256=SOURCE,functions=2280,
        all_original_parent527_source_tool_compiler_object_stack_process_custody_predicates_preserved=True,
        native_runtime_qualified=False)
    return depth,previous,old,path,derived,image_proof,role_proof,depth_proof,proof,own
def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"Python -I -S -B")
    depth,previous,old,path,derived,image_proof,role_proof,depth_proof,proof,own=derive()
    m=types.ModuleType("cross224_full_native_builder");m.__file__=str(path)
    m.__dict__.update(_DERIVATION=image_proof,_ORIGINAL_SHA=old.ORIGINAL_SHA,
        _ADAPTER=previous.PREVIOUS/"build_image16.py",_ADAPTER_SHA=previous.ADAPTER_SHA,
        _PORTABLE_SHA=old.PORTABLE_SHA,_LOCK_SHA=old.LOCK_SHA,
        _CURRENT_DERIVATION=role_proof,_CURRENT_ADAPTER=depth.PREVIOUS/"build.py",_CURRENT_ADAPTER_SHA=depth.PREVIOUS_SHA,
        _CURRENT_COMPOSER=depth.PREVIOUS/"compose.py",_CURRENT_COMPOSER_SHA=previous.COMPOSER_SHA,
        _DEPTH_DERIVATION=depth_proof,_DEPTH_ADAPTER=PREVIOUS/"build.py",_DEPTH_ADAPTER_SHA=PREVIOUS_SHA,
        _DEPTH_COMPOSER=PREVIOUS/"compose.py",_DEPTH_COMPOSER_SHA=depth.COMPOSER_SHA,
        _ADD_DERIVATION=proof,_ADD_BUILDER=Path(__file__).resolve(),_ADD_BUILDER_SHA=sha(Path(__file__).read_bytes()),_ADD_INPUTS=own)
    exec(compile(derived,str(path)+":terminal-add2280","exec",dont_inherit=True,optimize=0),m.__dict__);m.main()
if __name__=="__main__":main()
