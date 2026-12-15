#!/usr/bin/env python3
"""Build exact2230 through the complete frozen2228 image16 builder."""
import hashlib,importlib.util,sys,types
from pathlib import Path
HERE=Path(__file__).resolve().parent
PREVIOUS=HERE.parent/"cross_family_views_v1"
ADAPTER_SHA="df74f7442f8eea8acee37db1ce54ab791bdc44524562774630dd38ed5b6e0c09"
COMPOSER_SHA="aebbdc5d5a79764127e999f8c44522d8f4a190ff050ea74fbfe10ff1e2c8c418"
SOURCE="16a403eb229abe0663c7f04af34319eb0cf736fb00fdaf9702860498208a0a9c"
def need(ok,message):
    if not ok:raise ValueError(message)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def derive():
    p=PREVIOUS/"build_image16.py";raw=p.read_bytes()
    need(sha(raw)==ADAPTER_SHA,"whole frozen image16 builder adapter")
    spec=importlib.util.spec_from_file_location("cross2228_image16_builder",p)
    old=importlib.util.module_from_spec(spec);spec.loader.exec_module(old)
    path,original,prior=old.derive()
    changes=[
      ('SOURCE = "95f1ae2ddd27d766589afc13cad2db175c8019d18f8109f97fdc60bf245ce8bb"','SOURCE = "'+SOURCE+'"'),
      ('schema="heptatorch.cross217220.cold-build-image16.v1"','schema="heptatorch.cross217220.cold-build-gradient-role.v2"'),
      ('"cross217220-canonical-views2228-v1"','"cross217220-canonical-views2230-v2"'),
      ('native["functions"] == 2228','native["functions"] == 2230'),
      ('functions=2228, units=native["units_planned"]','functions=2230, units=native["units_planned"]'),
      ('    report["image16_adapter"] = _DERIVATION\n','    report["image16_adapter"] = _DERIVATION\n    report["gradient_role_adapter"] = _CURRENT_DERIVATION\n'),
      ('        bind(_ADAPTER, _ADAPTER_SHA)\n','        bind(_ADAPTER, _ADAPTER_SHA)\n        bind(_CURRENT_ADAPTER, _CURRENT_ADAPTER_SHA)\n        bind(_CURRENT_COMPOSER, _CURRENT_COMPOSER_SHA)\n'),
    ]
    derived=original
    for before,after in changes:
        need(derived.count(before.encode())==1,"one complete exact role-builder context")
        derived=derived.replace(before.encode(),after.encode(),1)
    inverse=derived
    for before,after in reversed(changes):
        need(inverse.count(after.encode())==1,"one exact inverse role-builder context")
        inverse=inverse.replace(after.encode(),before.encode(),1)
    need(inverse==original and p.read_bytes()==raw,"whole frozen image16 builder byte inverse")
    proof=dict(schema="heptatorch.cross-family-gradient-role.build-adapter.v2",
        original_image16_builder_sha256=sha(original),derived_sha256=sha(derived),
        complete_original_image16_builder_inverse=True,declared_changes=len(changes),
        functions=2230,source_sha256=SOURCE,
        all_original_parent527_source_tool_compiler_object_stack_process_custody_predicates_preserved=True)
    return old,path,derived,prior,proof
def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"Python -I -S -B")
    old,path,derived,prior,proof=derive();m=types.ModuleType("complete_cross2230_builder");m.__file__=str(path)
    m.__dict__.update(_DERIVATION=prior,_ORIGINAL_SHA=old.ORIGINAL_SHA,_ADAPTER=PREVIOUS/"build_image16.py",_ADAPTER_SHA=ADAPTER_SHA,
        _PORTABLE_SHA=old.PORTABLE_SHA,_LOCK_SHA=old.LOCK_SHA,
        _CURRENT_DERIVATION=proof,_CURRENT_ADAPTER=Path(__file__).resolve(),_CURRENT_ADAPTER_SHA=sha(Path(__file__).read_bytes()),
        _CURRENT_COMPOSER=HERE/"compose.py",_CURRENT_COMPOSER_SHA=COMPOSER_SHA)
    exec(compile(derived,str(path)+":gradient-role-v2","exec",dont_inherit=True,optimize=0),m.__dict__)
    m.main()
if __name__=="__main__":main()
