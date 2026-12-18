"""Replay whole source inverses for the original206/current-I64 consumers."""
import ast
import hashlib
import json
from pathlib import Path
import sys
import types

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]

def need(value,message):
    if not value:raise ValueError("complete original I64 consumer source: "+message)

def pin(raw):
    return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())

def load(path,name):
    raw=path.read_bytes()
    m=types.ModuleType(name);m.__file__=str(path);sys.modules[name]=m
    exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),m.__dict__)
    need(path.read_bytes()==raw,"whole loaded input unchanged")
    return m

def inverse(original,current,proof):
    need(pin(original)==proof["original"] and pin(current)==proof["derived"],
         "both entire explicit inverse subjects")
    forward=original.decode()
    for row in proof["edits"]:
        need(forward.count(row["before"])==row["count"],"complete original edit occurrence")
        forward=forward.replace(row["before"],row["after"],row["count"])
    need(forward.encode()==current,"whole forward file")
    for row in reversed(proof["edits"]):
        need(forward.count(row["after"])==row["count"],"complete inverse edit occurrence")
        forward=forward.replace(row["after"],row["before"],row["count"])
    need(forward.encode()==original,"whole original file")
    return dict(original=pin(original),current=pin(current),whole_forward_inverse=True)

def check():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "original isolated assertions-enabled source checks")
    locked=json.loads((HERE/"source-inputs.json").read_bytes())
    need(locked["schema"]=="heptatorch.complete-I64-full35-consumer-inputs.v1",
         "entire fixed declared source set")
    before={}
    for relative,want in locked["files"].items():
        path=ROOT/relative;raw=path.read_bytes()
        need(pin(raw)==want,"whole input "+relative)
        if relative.endswith(".py"):
            compile(raw,str(path),"exec",dont_inherit=True,optimize=0)
        before[str(path)]=raw
    old=ROOT/"tools/current_runtime/training_f32_tanh_vjp_fma_full35_v1/check_source.py"
    need(pin(old.read_bytes())==dict(bytes=4113,sha256="f40c7497f887de6fcaf68a0b43fbc5b3bfcf4f03695e96cf41e59beace73bc33"),
         "entire original FMA source checker")
    historical=load(old,"_I64_complete_original_FMA_source_check").check()
    original_viewinfo=ROOT/"tools/current_runtime/training_f32_tanh_vjp_fma_full35_v2/prepare_execution_generator_wheel_fe_viewinfo_v1.py"
    need(original_viewinfo.read_bytes()==(HERE/"basis-prepare-viewinfo.py").read_bytes()
         and pin(original_viewinfo.read_bytes())==dict(bytes=52152,sha256="983ae29ed35bff5c321747eb4f0f15586ee020fcb1caa7f2160c1e2b620b015f"),
         "entire previously executed ViewInfo/Generator/wheel/FE preparer")
    proofs={}
    for current,prior,journal in (
        ("profile.py","basis-profile-fma.py","profile-inverse.json"),
        ("builder_bridge.py","basis-builder-bridge-fma.py","builder-bridge-inverse.json"),
        ("prepare_execution.py","basis-prepare-viewinfo.py","prepare-execution-inverse.json"),
        ("read_actual_fe.py","basis-read_actual_fe.py","fe-reader-inverse.json"),
    ):
        proofs[current]=inverse((HERE/prior).read_bytes(),(HERE/current).read_bytes(),
                                json.loads((HERE/journal).read_bytes()))
    domains=load(ROOT/"tools/current_runtime/training_fma3395_original_domains_v1/domains.py",
                 "_I64_complete_original_domains_preflight")
    sources=domains.Sources()
    dispatch=domains._whole_dispatch_inverses(sources)
    sources.finish()
    need(len(dispatch["whole_file_inverses"])==9,"all nine whole dispatch source inverses")
    original=(HERE/"basis-source-inverse-fma.py").read_bytes()
    need(pin(original)==dict(bytes=5448,sha256="51727ff53cbdd9a255de66ae4d68ca082a319af9e4c6a93cf90ef697acf13d01"),
         "entire old FMA-to3395-to800 reader retained")
    need((HERE/"before.hepta").read_bytes().count(b"fn ranknmm_restore_v1_previous_argument(")==1
         and (HERE/"argument.hepta").read_bytes().count(b"fn ranknmm_restore_v1_previous_argument(")==1,
         "whole I64 argument bodies retained")
    owner=load(ROOT/"tools/current_runtime/training_fma3395_original_domains_v1/owner_hook.py",
               "_I64_complete_original_owner_preflight")
    owner_proofs={}
    for relative in (
        "tests/differentiable_view_preserve_resource_review/owner_view05.py",
        "tests/wrapped_scalar_resource_review/portable07b/owner_view05.py",
    ):
        raw=(ROOT/relative).read_bytes();text=raw.decode();edits=owner.return_edits(raw)
        for _,left,right,count in edits:text=text.replace(left,right,count)
        compile(text,relative,"exec",dont_inherit=True,optimize=0)
        current=text
        for _,left,right,count in reversed(edits):text=text.replace(right,left,count)
        need(text.encode()==raw and len(edits)==2,"both original complete successful verifier returns")
        owner_proofs[relative]=dict(original=pin(raw),derived=pin(current.encode()),
            whole_original_inverse=True,successful_returns=2,nested_returns_unchanged=True)
    need(all(Path(path).read_bytes()==raw for path,raw in before.items()),
         "all complete declared source inputs unchanged")
    return dict(status="PASS_COMPLETE_I64_FULL35_CONSUMER_SOURCE_ONLY",
        source_inputs={path:pin(raw) for path,raw in before.items()},
        original_FMA_source_check=historical,complete_original_file_inverses=proofs,
        complete_dispatch_inverses=dispatch,complete_original_owner_return_inverses=owner_proofs,
        original206_source_population_preserved=True,original33_qualified=False,original35_qualified=False,
        native_executed=False,Torch_executed=False,all_complete_source_inputs_unchanged=True)

if __name__=="__main__":
    print(json.dumps(check(),sort_keys=True))
