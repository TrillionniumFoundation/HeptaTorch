#!/usr/bin/env python3
"""Explicit image16 adapter of the complete first mixed-view cold builder."""
import hashlib,json,sys,types
from pathlib import Path
HERE=Path(__file__).resolve().parent
ORIGINAL_SHA="b4acb0f1701ebe0d681eb7845598a26b425a8e98e8efcf68dfab4cc0a5b96148"
PORTABLE_SHA="2e7ab60d526a2f201af23ab7f7ea1486c2f971b23cb75f7aeb2692219988171d"
LOCK_SHA="90d5519167fe7b80102fd1cb36024d53a926f415b8b0154754f0a9014d98ec38"
LINKER_SHA="63ccc847f9e0ae61f2642922d8023e3e75d71ae5a37d66d7a994ee009947fc68"
def need(ok,message):
    if not ok:raise ValueError(message)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def derive():
    path=HERE/"build.py";original=path.read_bytes()
    need(sha(original)==ORIGINAL_SHA,"whole first original cross-view cold builder")
    changes=[
      ('LINKER = "8f3da261f5ef3924460897031a23ed1eb4d69cac9537e8da87a6cea738cf4417"',
       'LINKER = "'+LINKER_SHA+'"'),
      ('schema="heptatorch.cross217220.cold-build.v1"',
       'schema="heptatorch.cross217220.cold-build-image16.v1"'),
      ('    started = time.monotonic()\n',
       '    report["image16_adapter"] = _DERIVATION\n    report["application_image_limit"] = 16777216\n    started = time.monotonic()\n'),
      ('        bind(Path(__file__))\n',
       '        bind(Path(__file__), _ORIGINAL_SHA)\n        bind(_ADAPTER, _ADAPTER_SHA)\n'),
      ('        partition = args.support / "tools/current_runtime/integrated_is_set_to1317_v1"\n',
       '        bind(args.support / "tools/current_runtime/linker_image16_v1/portable.py", _PORTABLE_SHA)\n'
       '        bind(args.support / "tools/current_runtime/linker_image16_v1/native-lock.json", _LOCK_SHA)\n'
       '        partition = args.support / "tools/current_runtime/integrated_is_set_to1317_v1"\n'),
      ('run("native", args.support / "tools/current_runtime/linker_input32_v1/portable.py",',
       'run("native", args.support / "tools/current_runtime/linker_image16_v1/portable.py",'),
      ('        report.update(status="PASS_CURRENT_NATIVE_BUILD_ONLY", functions=2228, units=native["units_planned"],\n',
       '        need(native["linker_image16_derivation"]["complete_original_source_inverse"]\n'
       '             and native["limits"]["image_bytes"] == 16777216\n'
       '             and len(image) <= 16777216, "explicit complete image16 portable adapter and native image bound")\n'
       '        report["actual_image_exceeds_old_8MiB_bound"] = len(image) > 8388608\n'
       '        report.update(status="PASS_CURRENT_NATIVE_BUILD_ONLY", functions=2228, units=native["units_planned"],\n'),
    ]
    derived=original
    for old,new in changes:
        need(derived.count(old.encode())==1,"one complete original adaptation context")
        derived=derived.replace(old.encode(),new.encode(),1)
    restored=derived
    for old,new in reversed(changes):
        need(restored.count(new.encode())==1,"one complete inverse adaptation context")
        restored=restored.replace(new.encode(),old.encode(),1)
    need(restored==original and path.read_bytes()==original,"complete original builder byte inverse")
    proof=dict(schema="heptatorch.cross217220.image16-build-adapter.v1",original_sha256=ORIGINAL_SHA,
        derived_sha256=sha(derived),complete_original_source_inverse=True,declared_changes=len(changes),
        linker_sha256=LINKER_SHA,image_bytes=16777216,request_bytes=33554432,stack_bytes=8388608,
        original_source_parent527_compiler_object_stack_process_and_custody_predicates_unchanged=True)
    return path,derived,proof
def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"Python -I -S -B")
    path,derived,proof=derive();m=types.ModuleType("cross_views_complete_image16_builder");m.__file__=str(path)
    m.__dict__.update(_DERIVATION=proof,_ORIGINAL_SHA=ORIGINAL_SHA,_ADAPTER=Path(__file__).resolve(),
        _ADAPTER_SHA=sha(Path(__file__).read_bytes()),_PORTABLE_SHA=PORTABLE_SHA,_LOCK_SHA=LOCK_SHA)
    exec(compile(derived,str(path)+":image16-adapter","exec",dont_inherit=True,optimize=0),m.__dict__)
    m.main()
if __name__=="__main__":main()
