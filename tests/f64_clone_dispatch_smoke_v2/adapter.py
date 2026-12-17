"""Binding-only successor over every byte of the original two-case native/pure gate."""
import hashlib
import importlib.util
import json
from pathlib import Path
import sys
import types

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
ORIGINAL = ROOT / "tests/f64_clone_autograd_smoke_v1"
SOURCE = "e3495440def4f7572ba1fbe78a29e482f69744f6b90a44eb8089d0194dcbc538"
PARENT = "cb57878da14f37444766117239eae46ac10da86df6b7b69d56c32af6f43cf6ee"


def need(value, message):
    if not value:
        raise ValueError(message)


def digest(raw):
    return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())


def fixed():
    lock = json.loads((HERE / "source-lock.json").read_bytes())
    need(lock["schema"] == "heptatorch.f64-clone-dispatch.smoke-source-lock.v2"
         and lock["source_sha256"] == SOURCE and lock["previous_source_sha256"] == PARENT,
         "whole unchanged original diagnostic lock")
    rows = {}
    for relative,pin in lock["original_files"].items():
        raw = (ROOT / relative).read_bytes()
        need(digest(raw) == pin, "every entire original diagnostic file: " + relative)
        rows[relative] = raw
    return lock,rows


def install():
    lock, rows = fixed()
    raw = rows["tests/f64_clone_autograd_smoke_v1/binding.py"]
    old = types.ModuleType("clone_dispatch_entire_previous_binding")
    old.__file__ = str(ORIGINAL / "binding.py")
    exec(compile(raw,old.__file__,"exec",dont_inherit=True,optimize=0),old.__dict__)
    replacements = [
        ('SOURCE = "'+PARENT+'"','SOURCE = "'+SOURCE+'"',1),
        ('PARENT = "5dacf7e4e8d4b70ff6e24c5993843a4373c2f89d631fab194f2b2261c0559026"',
         'PARENT = "'+PARENT+'"',1),
        ("f64_clone_autograd_v1/compose.py","f64_clone_dispatch_v2/compose.py",2),
        ("2724","2725",2),
        ("    return sorted(paths)\n",
         "    paths.update(_ADAPTER_SOURCES)\n    return sorted(paths)\n",1),
    ]
    source=raw.decode()
    for before,after,count in replacements:
        need(source.count(before)==count and after not in source,"exact binding-only substitution")
        source=source.replace(before,after)
    inverse=source
    for before,after,count in reversed(replacements):
        need(inverse.count(after)==count,"exact binding-only inverse")
        inverse=inverse.replace(after,before)
    need(inverse.encode()==raw,"every original binding byte restored")
    proof=dict(original=digest(raw),effective=digest(source.encode()),
        complete_original_binding_inverse=True,
        edits=[dict(before=a,after=b,occurrences=n) for a,b,n in replacements],
        original_native_engine_model_reader_and_all_predicates_unchanged=True,
        original_reference_population_unchanged=True)
    paths=[HERE/name for name in ("adapter.py","run.py","source-lock.json")]
    paths += [ROOT/relative for relative in lock["original_files"]]
    new=types.ModuleType("binding");new.__file__=str(ORIGINAL/"binding.py")
    new.__dict__["_ADAPTER_SOURCES"]=tuple(paths)
    exec(compile(source,new.__file__+":binding-only2725","exec",dont_inherit=True,optimize=0),new.__dict__)
    derived_bind=new.bind

    def bind(binary,build_report,parent_source):
        parent_source=Path(parent_source).resolve()
        parent_root=parent_source.parent
        outer=parent_root/"build.json"
        outer_raw=old.read(outer)
        record=json.loads(outer_raw)
        expected=dict(path=str(parent_source),**old.identity(parent_source))
        need(record["status"]=="PASS_COMPLETE_NATIVE_BUILD_ONLY"
             and record["source"]==expected
             and expected["sha256"]==PARENT,"actual complete2724 parent builder record")
        ancestor=Path(record["parent"]["path"])
        need(dict(path=str(ancestor),**old.identity(ancestor))==record["parent"],
             "actual original2712 parent of complete2724")
        builder=Path(record["builder"]["path"])
        need(dict(path=str(builder),**old.identity(builder))==record["builder"]
             and old.identity(builder)==lock["original_files"]["tools/current_runtime/f64_clone_autograd_v1/build.py"],
             "entire actual unchanged2724 parent builder")
        previous=old.bind(parent_root/"native/heptatorch",parent_root/"native/build.json",ancestor)
        current=derived_bind(binary,build_report,parent_source)
        need(old.read(outer)==outer_raw,"complete2724 outer record unchanged")
        current["complete_original2724_admission"]=previous
        current["complete_original2724_builder_report"]=digest(outer_raw)
        current["whole_binding_only_inverse"]=proof
        return current

    new.bind=bind
    new.DERIVATION=proof
    sys.modules["binding"]=new
    return new,proof


def main():
    # All original run.py definitions and their numerical/Owner assertions execute
    # byte for byte. Only its import of binding resolves to the admitted successor.
    lock,rows=fixed()
    new,proof=install()
    sys.path.insert(0,str(ORIGINAL))
    for name in ("cases","engine","model","reader"):
        sys.modules.pop(name,None)
    raw=rows["tests/f64_clone_autograd_smoke_v1/run.py"]
    scope=dict(__name__="clone_dispatch_entire_original_native_and_pure",
               __file__=str(ORIGINAL/"run.py"))
    exec(compile(raw,str(ORIGINAL/"run.py"),"exec",dont_inherit=True,optimize=0),scope)
    need(sys.modules["binding"] is new,"original gate uses only the complete successor binding")
    return scope["main"]()


if __name__=="__main__":
    raise SystemExit(main())

