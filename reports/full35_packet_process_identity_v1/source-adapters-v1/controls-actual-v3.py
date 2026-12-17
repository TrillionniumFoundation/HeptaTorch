#!/usr/bin/env python3
"""Source/population boundary controls. No HIA, Torch or numerical execution."""
import copy
import hashlib
import importlib.util
import json
import math
import os
from pathlib import Path
import sys
import traceback
import types

ROOT=Path("/tmp/heptatorch-full35-packet-source-c10d-v1")
REPO=ROOT/"basis"
EXTRA=REPO/"tools/current_runtime/successor_image16_v1"
OUT=ROOT/"controls-v3"
OUT.mkdir()
def sha(b):return hashlib.sha256(b).hexdigest()
def encoded(v):return (json.dumps(v,indent=2,sort_keys=True,allow_nan=False)+"\n").encode()
def write(p,b):
    p.parent.mkdir(parents=True,exist_ok=True)
    with p.open("xb") as f:f.write(b)
    os.chmod(p,0o644)
def dump(p,v):write(p,encoded(v))
events=[]
def audit(event,args):
    if event in ("subprocess.Popen","os.fork","os.forkpty","os.exec","os.posix_spawn","os.system"):
        events.append({"event":event,"blocked":True})
        raise RuntimeError("source controls forbid all native subprocesses")
    if event=="import" and args and (args[0]=="torch" or str(args[0]).startswith("torch.")):
        events.append({"event":"torch-import","blocked":True})
        raise RuntimeError("source controls forbid Torch")
sys.addaudithook(audit)
def load(p,name):
    raw=p.read_bytes();m=types.ModuleType(name);m.__file__=str(p);sys.modules[name]=m
    exec(compile(raw,str(p),"exec",dont_inherit=True,optimize=0),m.__dict__)
    return m
producer=load(EXTRA/"full35_packet_process_sources.py","packet_source_control_producer")
rewrite=load(REPO/"tools/current_runtime/canonical972_admission/metadata/rewrite.py","original_whole_rewrite")
profile={"functions":2831,"units":54,"source_sha256":producer.SOURCE,"native_sha256":producer.IMAGE}
source_before={str(p):{"bytes":p.stat().st_size,"sha256":sha(p.read_bytes()),"mode":p.stat().st_mode&511}
               for p in [*producer.source_paths(),Path(rewrite.__file__),
                         REPO/producer.CAT,REPO/producer.BASE,REPO/"tests/current_runtime_cat4/cases.json",
                         ROOT/"original270-v2/run.py"]}
positive=[];negative=[];proofs={}
def reject(name,call,contains):
    try:call()
    except (ValueError,AssertionError,KeyError,FileNotFoundError) as error:
        assert contains in str(error),(name,type(error).__name__,str(error),contains)
        negative.append({"name":name,"rejected":True,"type":type(error).__name__,"message":str(error)})
    else:raise AssertionError("negative control accepted: "+name)
def derive(relative,raw=None,original=None,stages=None,**more):
    original=(REPO/relative).read_bytes() if original is None else original
    raw=original if raw is None else raw
    args=dict(profile=profile,identity_path=EXTRA/"full35_packet_process_identity.py",
              capture_root=OUT/"captures",original_raw=original,prior_stages=[] if stages is None else stages)
    args.update(more)
    return producer.derive(raw,relative,rewrite,**args)
for relative in (producer.CAT,producer.BASE):
    old=(REPO/relative).read_bytes()
    new,proof=derive(relative)
    assert producer.inverse_stage(new,proof)==old
    assert proof["changed_definitions"]==["main"]
    old_defs,new_defs=rewrite.definitions(old),rewrite.definitions(new)
    assert all(old_defs[k]==new_defs[k] for k in old_defs if k!="main")
    compile(new,str(REPO/relative),"exec",dont_inherit=True,optimize=0)
    write(OUT/"derived"/relative,new)
    proofs[relative]=proof
    positive.append({"name":"complete-main-only-whole-source-inverse:"+relative,"bytes":len(new),"sha256":sha(new)})
    loader=producer.loader(EXTRA/"full35_packet_process_sources.py",sha((EXTRA/"full35_packet_process_sources.py").read_bytes()))
    scope={"__name__":"loader_source_control","Path":Path}
    exec(compile(loader,"<explicit-complete-observer-loader>","exec",dont_inherit=True,optimize=0),scope)
    assert scope["_original35_packet_glue"].SOURCE==producer.SOURCE
positive.append({"name":"both-actual-declared-loaders-execute-with-original-Path-import","native_executed":False})
old=(REPO/producer.BASE).read_bytes()
before='"""Run all original270 cases using the fixed transport and the actual current build.'
after='"""Run all original270 cases using the fixed transport and the actual current build. SOURCE CONTROL.'
prior,pstage=rewrite.derive(old,[dict(label="explicit synthetic preexisting module docstring stage",before=before,after=after,count=1)],[])
new,proof=derive(producer.BASE,raw=prior,stages=[pstage])
assert producer.inverse_stage(producer.inverse_stage(new,proof),pstage)==old
proofs["synthetic-complete-prior-stage"]=proof
positive.append({"name":"complete-preexisting-history-preserved","synthetic_source_edit":True})
# Validate the real restored original run module and its imported class. No main call.
old_path=sys.path[:]
try:
    sys.path.insert(0,str(ROOT/"original270-v2"))
    original_run=load(ROOT/"original270-v2/run.py","packet_complete_original270_runner")
    identity=producer.load_identity()
    methods=identity.pin_functions(original_run.__dict__,(ROOT/"original270-v2/run.py").read_bytes(),original_run.__file__)
    transport=sys.modules[original_run.NativeTransport.__module__]
    assert transport.NativeTransport is original_run.NativeTransport
    assert original_run.NativeTransport.execute.__globals__ is transport.__dict__
    assert Path(transport.__file__).resolve()==ROOT/"original270-v2/transport.py"
    positive.append({"name":"entire-original270-run-loaded-code-and-exact-NativeTransport-alias","methods":methods})
finally:sys.path[:]=old_path
reject("original-whole-source-change",lambda:derive(producer.BASE,original=old+b"\n"),"entire fixed canonical")
reject("missing-complete-prior-stage",lambda:derive(producer.BASE,raw=prior),"every earlier stage")
wrong=copy.deepcopy(pstage);wrong["replacements"][0]["count"]=True
reject("prior-count-bool",lambda:derive(producer.BASE,raw=prior,stages=[wrong]),"one complete exact inverse")
wrong_profile=dict(profile,functions=True)
reject("profile-functions-bool",lambda:derive(producer.CAT,profile=wrong_profile),"fixed actual source")
wrong_profile=dict(profile,native_sha256="0"*64)
reject("profile-image-change",lambda:derive(producer.CAT,profile=wrong_profile),"fixed actual source")
reject("wrong-identity-file",lambda:derive(producer.CAT,identity_path=EXTRA/"resource_process_identity.py"),"actual candidate contains")
reject("capture-inside-candidate",lambda:derive(producer.CAT,capture_root=REPO/"captures"),"canonical external capture")
changed_main,mstage=rewrite.derive(old,[dict(label="synthetic original main corruption",before="    return result\n",after="    return 0\n",count=1)],["main"])
reject("valid-inverse-cannot-hide-main-corruption",lambda:derive(producer.BASE,raw=changed_main,stages=[mstage]),"entire original numerical launcher main")
shadow,shadowstage=rewrite.derive(old,[dict(label="synthetic forbidden namespace",before="import types\n",after="import types\n_original35_packet_shadow = 1\n",count=1)],[])
reject("new-name-shadowing",lambda:derive(producer.BASE,raw=shadow,stages=[shadowstage]),"cannot shadow")
bad_rewrite=types.ModuleType("bad_rewrite");bad_rewrite.__dict__.update(rewrite.__dict__)
bad_rewrite.__file__=str(OUT/"wrong-rewrite.py")
write(Path(bad_rewrite.__file__),Path(rewrite.__file__).read_bytes()+b"\n")
reject("physical-rewrite-whole-pin",lambda:producer.derive(old,producer.BASE,bad_rewrite,profile=profile,
    identity_path=EXTRA/"full35_packet_process_identity.py",capture_root=OUT/"captures",
    original_raw=old,prior_stages=[]),"entire fixed input identity")
reject("strict-nonfinite-json",lambda:producer.strict('{"x":1e999}'),"finite JSON")
reject("strict-duplicate-json",lambda:producer.strict('{"x":1,"x":2}'),"duplicate JSON")
assert producer.same({"timing":0.25},{"timing":0.25}) and not producer.same(True,1)
assert not producer.same(0.0,-0.0)
positive.append({"name":"exact-finite-float-types-and-signed-zero-are-preserved"})

counter=0
def synthetic(kind,mutation=None):
    global counter
    counter+=1
    root=OUT/("synthetic-population-%03d-%s"%(counter,kind));root.mkdir()
    if kind=="cat4":
        definitions=json.loads((REPO/"tests/current_runtime_cat4/cases.json").read_bytes())
        cases=[]
        for i,item in enumerate(definitions["cases"]):
            tr={"synthetic_source_control":True,"native_executed":True,"wall_seconds":0.25}
            row={"name":item["name"],"status":"PASS_ORIGINAL_SUCCESS_BYTES" if item["mode"]=="original-success-exact" else "PASS_EXPANDED_CAPACITY_CONTROL",
                 "native_executed":True,"mode":item["mode"],"original_status":item["legacy_status"],"transport":tr}
            cases.append(row)
        report={"schema":"heptatorch.current-runtime.cat4.v1","status":"PASS_CAT4_ONLY","prepare_only":False,
                "source_sha256":producer.SOURCE,"native_sha256":producer.IMAGE,"native_executed":True,"Torch_executed":False,
                "all_inputs_unchanged":True,"input_recheck_errors":[],"original_success_cases_qualified":3,
                "capacity_controls_passed":1,"cases":cases,"synthetic_source_control":True}
        if mutation:mutation(report)
        for i,item in enumerate(definitions["cases"]):
            if i<len(cases):
                directory=root/("%02d-"%i+item["name"])
                dump(directory/"case.json",cases[i])
                dump(directory/"native/transport.json",cases[i]["transport"])
    else:
        rows=[{"case":"synthetic-case-%03d"%i,"status":"PASS"} for i in range(270)]
        original={"status":"PASS","setup_error":None,"failed_cases":0,"expected_cases":270,"cases":270,"rows":rows,
                  "native_executable_sha256":producer.IMAGE,"native_unchanged_during_run":True,"synthetic_source_control":True}
        original_raw=encoded(original);write(root/"original-report.json",original_raw)
        cases=[]
        for i,item in enumerate(rows):
            status=2 if i<14 else 0
            row={"case":item["case"],"status":"PASS_ACTUAL_TRANSPORT","error":None,"native_started":True,
                 "executed_image_sha256":producer.IMAGE,"native_exit":0,"stdout_EOF":True,"stderr_EOF":True,
                 "stderr_bytes":0,"unexpected_stdout_bytes":0,"expected_status":status,
                 "requests":[{"synthetic":True} for _ in range(2 if status else 1)],
                 "same_process_success_prefix_and_refusal":bool(status),"wall_seconds":0.125}
            cases.append(row)
        report={"schema":"heptatorch.current701-original270.v1","status":"PASS_CURRENT701_ORIGINAL270","error":None,
                "source_sha256":producer.SOURCE,"native_sha256":producer.IMAGE,"native_executed":True,"Torch_executed":True,
                "all_inputs_unchanged":True,"inputs_unchanged":{"synthetic":True},"expected_cases":270,"cases":270,
                "expected_frames":284,"frames":284,"current_adapter":{"status":"PASS"},
                "original_report":{"sha256":sha(original_raw),"bytes":len(original_raw)},"native_cases":cases,
                "synthetic_source_control":True}
        if mutation:mutation(report)
        for i,row in enumerate(cases):
            path=root/"native"/(str(i).zfill(3)+"-"+sha(row["case"].encode())[:16])/"transport.json"
            dump(path,row)
    dump(root/"report.json",report)
    return root
cat=synthetic("cat4");base=synthetic("base270")
catproof=producer.checked_report("cat4",cat,REPO,producer.IMAGE)
baseproof=producer.checked_report("base270",base,REPO,producer.IMAGE)
assert len(catproof["complete_original_transport_paths"])==4 and baseproof["original_wire_frames"]==284
positive.append({"name":"synthetic-complete-four-case-population","frames":4,"native_executed":False})
positive.append({"name":"synthetic-complete-270-case-284-frame-population","frames":284,"native_executed":False})
def bad_report(kind,name,mut,part):
    root=synthetic(kind,mut)
    reject(name,lambda:producer.checked_report(kind,root,REPO,producer.IMAGE),part)
bad_report("cat4","cat-count-bool",lambda r:r.__setitem__("capacity_controls_passed",True),"complete original four-case")
bad_report("cat4","cat-missing-original-case",lambda r:r["cases"].pop(),"four complete fixture")
bad_report("cat4","cat-extra-successful-case",lambda r:r["cases"].append(copy.deepcopy(r["cases"][-1])),"four complete fixture")
bad_report("cat4","cat-reordered-original-cases",lambda r:r["cases"].reverse(),"four complete fixture")
bad_report("cat4","cat-legacy-status-bool",lambda r:r["cases"][0].__setitem__("original_status",False),"one actual original cat4")
bad_report("cat4","cat-wrong-whole-image",lambda r:r.__setitem__("native_sha256","0"*64),"same actual source and image")
bad_report("base270","base-frame-count-bool",lambda r:r.__setitem__("frames",True),"strict complete case/frame")
bad_report("base270","base-missing-original-case",lambda r:r["native_cases"].pop(),"one new original execution")
bad_report("base270","base-duplicate-case",lambda r:r["native_cases"][1].__setitem__("case",r["native_cases"][0]["case"]),"one new original execution")
bad_report("base270","base-no-refusal-pair",lambda r:r["native_cases"][0].__setitem__("expected_status",0),"fourteen same-process refusal")
bad_report("base270","base-omitted-prefix-frame",lambda r:r["native_cases"][0]["requests"].pop(),"fourteen same-process refusal")
bad_report("base270","base-exit-bool",lambda r:r["native_cases"][20].__setitem__("native_exit",False),"each complete original270")
bad_report("base270","base-status-bool",lambda r:r["native_cases"][20].__setitem__("expected_status",False),"each complete original270")
bad_report("base270","base-prefix-boolean-as-int",lambda r:r["native_cases"][0].__setitem__("same_process_success_prefix_and_refusal",1),"each complete original270")
# The population fixture is explicitly synthetic; the immutable identity reader is not invoked or mocked.
def observed(proof):
    rows=[]
    for path,record in zip(proof["complete_original_transport_paths"],proof["complete_original_transport_rows"]):
        context={"transport_directory":str(Path(path).parent)}
        if proof["kind"]=="base270":context.update(case=record["case"],expected_status=record["expected_status"])
        rows.append({"files":{"transport":{"path":path}},"context":context})
    return {"status":"PASS_COMPLETE_INDEPENDENT_ORIGINAL_PACKET_PROCESS_IDENTITIES",
        "installation":{"kind":proof["kind"],"expected_image_sha256":producer.IMAGE},
        "complete_native_processes":proof["native_processes"],
        "complete_original_wire_occurrences":proof["original_wire_frames"],
        "original_transport_paths":sorted(proof["complete_original_transport_paths"]),
        "processes":rows,"expected_native_processes":[{"synthetic":True,"index":i} for i in range(len(rows))]}
for proof in (catproof,baseproof):
    result=producer.population_join(proof,observed(proof))
    assert result["original_numerical_qualification"] is False and result["original35_qualified"] is False
    positive.append({"name":"synthetic-bidirectional-"+proof["kind"]+"-join","actual_process_reader_invoked":False})
ob=observed(catproof);ob["processes"].append(copy.deepcopy(ob["processes"][-1]));ob["expected_native_processes"].append({"synthetic":True})
reject("extra-successful-child-with-own-ledger",lambda:producer.population_join(catproof,ob),"extra child")
ob=observed(catproof);ob["processes"][1]=copy.deepcopy(ob["processes"][0])
reject("duplicate-captured-transport-path",lambda:producer.population_join(catproof,ob),"duplicate independently")
ob=observed(baseproof);ob["processes"][1]["context"]["case"]="different-case"
reject("wrong-original-case-identity",lambda:producer.population_join(baseproof,ob),"case and failure-prefix")
ob=observed(baseproof);ob["processes"][1]["context"]["expected_status"]=True
reject("captured-refusal-status-bool",lambda:producer.population_join(baseproof,ob),"case and failure-prefix")
ob=observed(catproof);ob["complete_native_processes"]=True
reject("captured-process-count-bool",lambda:producer.population_join(catproof,ob),"entire independent observed")
ob=observed(baseproof);ob["complete_original_wire_occurrences"]=270
reject("duplicate-wire-occurrence-collapsed",lambda:producer.population_join(baseproof,ob),"entire independent observed")
ob=observed(catproof);ob["original_transport_paths"].pop()
reject("missing-independent-ledger-path",lambda:producer.population_join(catproof,ob),"entire independent observed")
assert not events and "torch" not in sys.modules
source_after={p:{"bytes":Path(p).stat().st_size,"sha256":sha(Path(p).read_bytes()),"mode":Path(p).stat().st_mode&511} for p in source_before}
assert source_before==source_after
report={"schema":"heptatorch.original35.packet-source-control.v1","status":"PASS_SOURCE_AND_SYNTHETIC_POPULATION_CONTROLS_ONLY",
 "producer":{"bytes":(EXTRA/"full35_packet_process_sources.py").stat().st_size,"sha256":sha((EXTRA/"full35_packet_process_sources.py").read_bytes())},
 "positive_controls":positive,"negative_controls":negative,"positive_count":len(positive),"negative_count":len(negative),
 "complete_source_proofs":proofs,"inputs_before":source_before,"inputs_after":source_after,
 "actual_child_processes":0,"native_executed":False,"Torch_executed":False,
 "immutable_identity_full_readback_invoked_for_synthetic_fixtures":False,
 "original_numerical_or_Owner_assertions_evaluated":False,"original35_qualified":False}
dump(OUT/"report.json",report)
print(json.dumps({k:report[k] for k in ("status","positive_count","negative_count","producer","actual_child_processes")}),flush=True)
