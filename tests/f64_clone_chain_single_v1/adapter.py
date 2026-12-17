"""Binding-only admission of the unchanged original two-case gate on exact2733."""
import hashlib
import importlib.util
import json
from pathlib import Path
import sys
import types

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
ORIGINAL=ROOT/"tests/f64_clone_autograd_smoke_v1"
CHAIN=ROOT/"tests/f64_clone_chain_v1"


def need(ok,message):
    if not ok:raise ValueError(message)


def load(path,name):
    spec=importlib.util.spec_from_file_location(name,path);value=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(value)
    return value


def install():
    lock=json.loads((HERE/"source-lock.json").read_bytes())
    captured={}
    for name,pin in lock["complete_original_and_chain_producers"].items():
        path=ROOT/name;raw=path.read_bytes()
        need(dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())==pin,"entire fixed predecessor producer")
        captured[path]=raw
    raw=captured[ORIGINAL/"binding.py"];source=raw.decode()
    changes=[
        ('SOURCE = "cb57878da14f37444766117239eae46ac10da86df6b7b69d56c32af6f43cf6ee"',
         'SOURCE = "116b521a347bafadfec06b800b54023117ded0d8373d8aba1b4107321f762e32"',1),
        ('PARENT = "5dacf7e4e8d4b70ff6e24c5993843a4373c2f89d631fab194f2b2261c0559026"',
         'PARENT = "e3495440def4f7572ba1fbe78a29e482f69744f6b90a44eb8089d0194dcbc538"',1),
        ('tools/current_runtime/f64_clone_autograd_v1/compose.py','tools/current_runtime/f64_clone_chain_v1/compose.py',2),
        ('==2724','==2733',1),
        ('functions=2724','functions=2733',1),
    ]
    for before,after,count in changes:
        need(source.count(before)==count and after not in source,"one complete binding-only replacement")
        source=source.replace(before,after)
    inverse=source
    for before,after,count in reversed(changes):
        need(inverse.count(after)==count,"one complete binding-only inverse")
        inverse=inverse.replace(after,before)
    need(inverse.encode()==raw,"every original binding byte restored")
    binding=types.ModuleType("binding");binding.__file__=str(ORIGINAL/"binding.py")
    exec(compile(source,str(ORIGINAL/"binding.py")+":same2733","exec",dont_inherit=True,optimize=0),binding.__dict__)
    chain=load(CHAIN/"binding.py","chain_single_complete_qualified_cold_reader")
    original_bind,original_paths=binding.bind,binding.source_paths
    def source_paths():
        return sorted(set(original_paths())|set(chain.source_paths())|{HERE/name for name in ("adapter.py","run.py","source-lock.json")})
    def bind(binary,build_report,parent_source):
        whole=original_bind(binary,build_report,parent_source)
        actual=chain.bind(binary,build_report,parent_source)
        need(all(whole[key]==actual[key] for key in ("source_sha256","native_sha256","functions","units","processes")),
             "same entire real candidate image and complete cold artifacts")
        need(all(path.read_bytes()==data for path,data in captured.items()),"all old and new whole producers unchanged")
        return dict(whole,complete_fixed2733_cold_binding=actual,
            original_all_numerical_Owner_rollback_and_replay_predicates_unchanged=True,
            original_whole_binding_inverse=True,
            binding_only_edits=[dict(before=a,after=b,occurrences=n) for a,b,n in changes])
    binding.bind=bind;binding.source_paths=source_paths
    sys.path.insert(0,str(ORIGINAL));sys.modules["binding"]=binding
    for name in ("cases","model","reader","engine"):sys.modules.pop(name,None)
    driver=load(ORIGINAL/"run.py","chain_single_entire_original_driver")
    need(all(path.read_bytes()==data for path,data in captured.items()),"complete original code unchanged after actual imports")
    return driver
