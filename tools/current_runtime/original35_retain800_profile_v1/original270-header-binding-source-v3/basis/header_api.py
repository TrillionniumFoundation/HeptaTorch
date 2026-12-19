"""Prove current header wrappers preserve the original tag-bearing state header."""
import hashlib,json,sys,types
from pathlib import Path
HERE=Path(__file__).resolve().parent
ACTUAL="8556f9bf6817808afeaace78bbf7e95288583a2df89607944745827b8a1484d2"
CANONICAL_HEADER="1474cd592a1041c01c517e2bd27c206c07f826dfe498c1f4374212333633e980"
def sha(b):return hashlib.sha256(b).hexdigest()
def need(ok,msg):
    if not ok:raise ValueError("original35 complete state-header domain: "+msg)
def module(path,raw,name):
    m=types.ModuleType(name);m.__file__=str(path);sys.modules[name]=m
    exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),m.__dict__);return m
def checker(bodies,constructor_proof,inputs):
    need(__debug__ and not sys.flags.optimize,"every old and new predicate active")
    inputs.bind(Path(__file__).resolve())
    need(constructor_proof["actual_source_sha256"]==ACTUAL and constructor_proof["actual_functions"]==3632
         and constructor_proof["actual_units"]==31 and constructor_proof["source_admission_only"]is True
         and constructor_proof["complete_actual_source_inverse"]["whole_source_inverse_exact"]is True
         and constructor_proof["complete_actual_source_inverse"]["whole_round_trip_exact"]is True
         and constructor_proof["complete_actual_source_inverse"]["all_definitions_and_order_accounted_for"]is True,
         "whole current source already compared to every passed body")
    source=inputs.bind(HERE/"basis-state_header.hepta",CANONICAL_HEADER)
    alias="ua2019_state_header";declaration=b"fn ua2019_state_header("
    need(len(source)==8930 and bodies[alias].count(declaration)==1
         and bodies[alias].replace(declaration,b"fn state_header(",1)==source,
         "entire original tag-bearing checker and all of its rejection predicates remain exact")
    pins=json.loads(inputs.bind(HERE/"body-pins.json"))
    need(set(pins)=={"state_header","default_scalar_previous_state_header","runtime_default_scalar_dtype_get","runtime_default_scalar_dtype_valid","init_state","getw"},"complete wrapper and original producer domain")
    for name,row in pins.items():
        need(len(bodies[name])==row["bytes"]and sha(bodies[name])==row["sha256"],"complete actual header dependency: "+name)
    path=HERE.parent/"remaining33_domains_v1/basis-commands/api.py"
    api=module(path,inputs.bind(path),"original_header_complete_frozen_guard_loader")
    M,C,G,contents=api.load(inputs.bind)
    rows=[];cases=(
        ("all_original_rejections",G.Symbol("any-original-nonzero-result",minimum=1),G.Symbol("any-buffer-length"),None),
        ("original_accepted_empty_state",0,0,None),
        ("original_live_owner_default_F32",0,G.Symbol("entire-original-live-owner-length",minimum=139264),0),
        ("original_live_owner_default_F64",0,G.Symbol("entire-original-live-owner-length",minimum=139264),4))
    for label,result,length,dtype in cases:
        state=G.Symbol("complete-original-state");calls=[]
        def old(args):
            need(args==(state,),"all original checker arguments");calls.append(args);return result
        def getw(args):
            need(args[0]==state and args[1]in(4072,4088)and dtype is not None,"only explicit original family and admitted default dtype fields")
            return 0 if args[1]==4088 else dtype
        vm=G.GuardVM(bodies,readers={"getw":getw},delegates={alias:old},inline={"state_header","default_scalar_previous_state_header","runtime_default_scalar_dtype_get","runtime_default_scalar_dtype_valid"})
        vm.buffer_lengths={state:length};got=vm.run("state_header",(state,))
        need(got==result and calls==[(state,)],"whole actual wrapper result and exact one original invocation, without writes or allocations")
        rows.append(dict(partition=label,complete_evidence=vm.evidence()))
    proof=dict(schema="heptatorch.original35.actual-state-header-source-domain.v1",
        status="PASS_ALL_FOUR_COMPLETE_ORIGINAL_HEADER_PARTITIONS",actual_source_sha256=ACTUAL,
        actual_root_body_sha256=sha(bodies["state_header"]),actual_tag_checker_body_sha256=sha(bodies[alias]),
        historical_checker_sha256=CANONICAL_HEADER,whole_tag_checker_alias_inverse_exact=True,
        tag_checked_in_actual_compiled_alias=alias,source_only_historical_body_substituted=False,
        required_original_initialized_owner_family_word=0,admitted_default_scalar_dtypes=[0,4],
        empty_and_arbitrary_old_error_domains_retained=True,whole_original_guard_inverse=G.complete_source_inverse,
        rows=rows,writes_or_allocations=False,native_executed=False,Torch_executed=False,numerical_qualification=False)
    return alias,proof

