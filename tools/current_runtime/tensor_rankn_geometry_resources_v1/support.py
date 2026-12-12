#!/usr/bin/env python3
"""Explicit resource8 admission over the already built own1347 image and independent fixed references."""
from pathlib import Path
import hashlib,importlib.util,json,struct,sys
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[2];B=ROOT.parent;T=ROOT/"tools/current_runtime"
CORE_DIR=T/"tensor_rankn_geometry_core_qualification_v1"
CORE_PROJECT_SHA="904b04f45279493284d139ab60d116fbe18beb49d1b60f25838b4ad3e8889d9d"
CORE_CONTRACT_SHA="e50da27a7b692b8007d07b9ac69d9f1d5f03f40033025a78bb6b00f4e99c19de"
PLAN=B/"scope-rankn-negative-controls-v1/manifest.json";PLAN_SHA="438055ba89392a703c835a4ffe62e306b0178f74e8399a319c167cfcc07e13ff"
REVIEW=B/"continuation-inputs/scope-rankn-resource-eight-independent-review-v1.json";REVIEW_SHA="40e602a0d1cc638419154ff13d9e0e456b7c78b02b5b5fbcf8f9fe639354b235"
R3=B/"rankn-geometry-resource-fixed-reference-v1";R3Q=T/"tensor_rankn_geometry_resource_reference_v1"
R3_CONTRACT="1acf68633c28eca3a88c02de0d4634517658c9b1075ad2ec00beac0f59a30d9a"
R3_REPORT="c2bf23f70898bb1c8b64e0fe0ba311a3b7ac91b4eb43b2480e5334bfa4cf5d76"
R3_OBS="4bbcb5a58bc9f0ff422f5a47b2d0239dfe9921fd73851784cee5e3a8c1664902"
R3_AUTHORITY="98b97db32f540b2cdbf76484d9d4a9f67d20c8b9845ca045424dbca3eecf916c"
ALIAS=B/"rankn-geometry-alias-fixed-reference-v2";ALIAS_Q=T/"tensor_rankn_geometry_alias_reference_v1"
ALIAS_CONTRACT="8eea6f0ce3cda138f6a1734a155fef07a0f377f1477ef121971f5ab980f4456f"
ALIAS_REPORT="08296b1b69dd7f246e6e97d3d7a4b30a403aee8ca015d99dd81cbb4a455a3b13"
ALIAS_OBS="bc595f7dc2ad3848df4fa2de7b343d3ae4b706c4e51fa6d8d2530fbf626cee4d"
LABELS=["create-data-allocation","create-geometry-allocation","create-descriptor-page","copy-data-allocation","copy-geometry-allocation","alias-geometry-allocation","query-read-reply-capacity","multi-command-final-error"]
def sha(b):return hashlib.sha256(b).hexdigest()
def need(x,m):
 if not x:raise AssertionError(m)
raw=(CORE_DIR/"support.py").read_bytes();need(sha(raw)==CORE_PROJECT_SHA,"entire original core admission")
spec=importlib.util.spec_from_file_location("rankn_resource_original_core",CORE_DIR/"support.py");CORE=importlib.util.module_from_spec(spec);sys.modules[spec.name]=CORE
exec(compile(raw,str(CORE_DIR/"support.py"),"exec",dont_inherit=True,optimize=0),CORE.__dict__)
read=CORE.read;dump=CORE.dump;load=CORE.load;unpack_tool=CORE.unpack_tool
S=CORE.S;D=CORE.D;SOURCE_SHA=CORE.SOURCE_SHA;NATIVE_SHA=CORE.NATIVE_SHA;BUILD_SHA=CORE.BUILD_SHA
REFERENCE=CORE.REFERENCE;REFERENCE_SHA=CORE.REFERENCE_SHA;CASES_SHA=PLAN_SHA;COMMON_PATH=CORE.COMMON_PATH;COMMON_SHA=CORE.COMMON_SHA
def replay_custody(directory,custody,bind):return CORE.replay_custody(directory,custody,bind)
def contract(expected,bind=read):
 c=json.loads(bind(HERE/"source-contract.json",expected))
 need(c["schema"]=="heptatorch.rankn.resource8.qualification-source.v1"and c["source_sha256"]==SOURCE_SHA
  and c["native_sha256"]==NATIVE_SHA and c["build_sha256"]==BUILD_SHA and c["functions"]==1347
  and c["original_core_contract_sha256"]==CORE_CONTRACT_SHA and c["original_core_support_sha256"]==CORE_PROJECT_SHA
  and c["negative_plan_sha256"]==PLAN_SHA and c["independent_resource_review_sha256"]==REVIEW_SHA
  and c["resource3_reference_sha256"]==R3_OBS and c["alias_reference_sha256"]==ALIAS_OBS
  and c["cases"]==8 and c["max_pressure_requests"]==128 and c["fixed_margin_bytes"]==65536
  and c["Owner_capture_limit_bytes"]==268435456 and c["wire_limit_bytes"]==1048576
  and c["native_timeout_seconds"]==c["pure_timeout_seconds"]==1800
  and c["native_launch_enabled"] is True and c["qualification_transferred"] is False
  and c["allocation_failure_site_claimed"] is False and c["two_cold_build_claimed"] is False,
  "all exact declared resource boundaries; no silent budget/domain widening")
 for name,pin in c["local_inputs"].items():bind(HERE/name,pin)
 return c
def verify_derivations(c,bind=read):
 d=json.loads(bind(HERE/"framework-derivation.json",c["local_inputs"]["framework-derivation.json"]))
 for item in d["whole_module_derivations"]:
  old=item["original"];before=bind(Path(old["path"]),old["sha256"]);need(before==old["text"].encode()and len(before)==old["bytes"],"whole original source "+item["name"])
  after=bind(HERE/item["name"],c["local_inputs"][item["name"]]);need(sha(after)==item["after_sha256"],"whole new declared observer")
  work=after
  for e in reversed(item["edits"]):
   a=e["after"].encode();b=e["before"].encode();need(work.count(a)==e["count"],"unique full-module observer inverse");work=work.replace(a,b,e["count"])
  need(work==before,"entire old module recovered "+item["name"])
 cap=d["capture_function"];old=bind(Path(cap["original"]["path"]),cap["original"]["sha256"])
 need(old==cap["original"]["text"].encode()and cap["original_function"].encode()in old,"whole original capture source/function")
 after=bind(HERE/"capture.py",c["local_inputs"]["capture.py"])
 need(after==(cap["explicit_prelude"]+cap["derived_function"]+"\n").encode()
  and cap["derived_function"].replace("CLIENT_SHA","witness.CLIENT")==cap["original_function"],"all exact original frame/Owner/EOF capture predicates")
 original=bind(T/"tensor_rankn_geometry_legacy_qualification_v9/original_gate.py","48cdc63d1b646719dc73261b875fe124d7c4a46dc0a4d2850c4d4f5d903d2a40")
 need(bind(HERE/"original_gate.py",c["local_inputs"]["original_gate.py"])==original,"unchanged complete native geometry/data/identity decoder")
 return d
def reference3(bind=read):
 rc=json.loads(bind(R3Q/"reference-contract.json",R3_CONTRACT))
 for name,pin in rc["local_inputs"].items():bind(R3Q/name,pin)
 rr=json.loads(bind(R3/"report.json",R3_REPORT));obs=bind(R3/"observations.jsonl",R3_OBS)
 authority=json.loads(bind(R3/"actual-authority-raw-v1.json",R3_AUTHORITY))
 terminal=unpack_tool(authority["terminal"]);output=unpack_tool(authority["output"])
 need(authority["job_id"]==terminal["job_id"]==output["job_id"]=="1a2691048b8-10ced-cf84"
  and terminal["state"]=="succeeded"and terminal["exit_code"]==0
  and terminal["output_complete"] is terminal["output_durable"] is terminal["terminal_publication_confirmed"] is True
  and terminal["timed_out"] is terminal["cancelled"] is False,"actual independently completed resource3 reference")
 for channel in("stdout","stderr"):
  row=output[channel];raw=bytes.fromhex(row["bytes_hex"])
  need(row["offset"]==0 and row["next_offset"]==row["size"]==len(raw)and row["text"].encode()==raw and row["eof"] is True
   and terminal["log_bytes"][channel]==dict(seen=len(raw),stored=len(raw))
   and terminal["log_synced"][channel]is True and terminal["log_truncated"][channel]is False
   and terminal["log_errors"][channel]is None,"whole actual reference original H stdout/stderr")
 need(output["stderr"]["size"]==0 and json.loads(output["stdout"]["text"].splitlines()[-1])==rr,"complete emitted actual fixed reference report")
 need(rr["status"]=="PASS_FIXED_REFERENCE_ONLY"and rr["cases"]==3 and rr["counts"]==dict(success=3,rejected=0,query_calls=9,copy_calls=6)
  and rr["candidate_executed"] is rr["native_executed"] is False and rr["observations"]==dict(bytes=len(obs),sha256=R3_OBS),"complete independently measured resource reference")
 need(obs.endswith(b"\n"),"whole resource reference JSONL");rows=[json.loads(x)for x in obs.splitlines()]
 module=load(R3Q/"cases.py","rankn_resource_three_original_cases",rc["local_inputs"]["cases.py"],bind);specs=module.rows()
 need([r["spec"]for r in rows]==specs and len(rows)==3 and module.digest(specs)==rc["cases_sha256"],"all fixed3 case bytes/order")
 blobs={}
 def visit(v):
  if isinstance(v,dict):
   if set(v)=={"path","bytes","sha256"}:
    p=Path(v["path"]);need(not p.is_absolute()and len(p.parts)==2 and p.parts[0]=="raw"and p.name==v["sha256"]+".bin","fixed content-addressed full raw observation")
    if v["sha256"]not in blobs:
     b=bind(R3/p,v["sha256"]);need(len(b)==v["bytes"]<=67108864,"complete exact physical/logical reference bytes");blobs[v["sha256"]]=b
   else:
    for x in v.values():visit(x)
  elif isinstance(v,list):
   for x in v:visit(x)
 visit(rows)
 need(all(r["status"]=="SUCCESS"and len(r["observations"])==3 and len(r["copies"])==2 for r in rows),"every actual fixed action")
 need(rows[2]["copies"][0]["output"]["storage_bytes"]==67108864,"original maximum success recovery retained")
 return rows,blobs
def alias_reference(bind=read):
 rc=json.loads(bind(ALIAS_Q/"reference-contract.json",ALIAS_CONTRACT))
 for name,pin in rc["local_inputs"].items():bind(ALIAS_Q/name,pin)
 rr=json.loads(bind(ALIAS/"report.json",ALIAS_REPORT));obs=bind(ALIAS/"observations.jsonl",ALIAS_OBS)
 need(rr["status"]=="PASS_FIXED_REFERENCE_ONLY"and rr["cases"]==2268 and rr["counts"]==rc["expected_counts"]
  and rr["candidate_executed"] is rr["native_executed"] is False and rr["observations"]==dict(bytes=len(obs),sha256=ALIAS_OBS),"entire original alias reference")
 need(obs.endswith(b"\n"),"whole alias JSONL");rows=[json.loads(x)for x in obs.splitlines()]
 case=load(ALIAS_Q/"cases.py","rankn_resource_alias_original_cases",rc["local_inputs"]["cases.py"],bind);specs=case.rows()
 need([r["spec"]for r in rows]==specs and len(rows)==2268 and case.digest(specs)==rc["cases_sha256"],"all original alias cases unchanged")
 selected=next(r for r in rows if r["spec"]["dtype"]==0 and len(r["spec"]["alias_shape"])==64 and r["before"]["tensors"]["first"]["numel"]==0)
 need(selected["status"]=="SUCCESS"and all(p["same_storage"]and p["same_version_value"]and not p["same_tensor"]for p in selected["before"]["relations"]),"independent actual shared-Storage/Version alias")
 return selected
def helpers(bind=read):
 state=CORE.helpers(bind);ctx=dict(state["ctx"])
 wire=load(HERE/"protocol.py","rankn_resources_explicit_wide_owner_protocol",sha(bind(HERE/"protocol.py")),bind)
 capture=load(HERE/"capture.py","rankn_resources_complete_capture",sha(bind(HERE/"capture.py")),bind)
 ctx["wire"]=wire;ctx["modules"]=[*ctx["modules"],wire,capture]
 state=dict(state,ctx=ctx,capture_session_class=capture.capture_session_class)
 state["original"]=load(HERE/"original_gate.py","rankn_resources_original_geometry_gate","48cdc63d1b646719dc73261b875fe124d7c4a46dc0a4d2850c4d4f5d903d2a40",bind)
 state["capacity"]=load(HERE/"capacity.py","rankn_resources_fixed_capacity",sha(bind(HERE/"capacity.py")),bind)
 state["limits_module"]=load(HERE/"limits.py","rankn_resources_actual_and_pure_limits",sha(bind(HERE/"limits.py")),bind)
 _,state["reference_blobs"]=reference3(bind)
 return state
def admit(expected,bind=read):
 c=contract(expected,bind);verify_derivations(c,bind)
 _,original,previous=CORE.admit(CORE_CONTRACT_SHA,bind)
 capacity=load(HERE/"capacity.py","rankn_resources_admitted_capacity",c["local_inputs"]["capacity.py"],bind)
 allocation=capacity.authority(dict(source_sha256=SOURCE_SHA,native_sha256=NATIVE_SHA,functions=1347,build_directory=str(D/"cold"),build_sha256=BUILD_SHA),bind)
 plan=json.loads(bind(PLAN,PLAN_SHA));roles=plan["resource_and_transaction_cases"]
 need(len(roles)==8 and [x["label"]for x in roles]==LABELS,"all eight original resource/transaction roles and their predicates retained")
 bind(REVIEW,REVIEW_SHA);refs,blobs=reference3(bind);alias=alias_reference(bind)
 sentinel=next(r for r in original if r["spec"]["dtype"]==0 and r["spec"]["rank"]==5 and 0<r["before"]["numel"]<=256 and r["before"]["storage_bytes"]<=4096)
 empty5=next(r for r in original if r["spec"]["dtype"]==0 and r["spec"]["rank"]==5 and r["before"]["numel"]==0)
 empty64=next(r for r in original if r["spec"]["dtype"]==0 and r["spec"]["rank"]==64 and r["before"]["numel"]==0)
 nonemptyC=next(r for r in original if r["spec"]["dtype"]==0 and r["spec"]["rank"]==5 and 0<r["before"]["numel"]<=256 and r["observations"][0]["query"]["contiguous"]and r["spec"]["offset"]==0)
 rows=[dict(index=i,role=role,sentinel=sentinel,reference=refs[0]if i==0 else refs[2]if i==3 else empty5 if i==2 else nonemptyC if i==7 else empty64,
            page_preload=refs[1]if i==2 else None,alias_reference=alias if i==5 else None,large_read_reference=refs[2]if i==6 else None)
       for i,role in enumerate(roles)]
 proof=dict(schema="heptatorch.rankn1347.resource8.admission.v1",source_sha256=SOURCE_SHA,native_sha256=NATIVE_SHA,
  complete_original_source_and_cold=previous,allocator=allocation,resource_plan_sha256=PLAN_SHA,resource_review_sha256=REVIEW_SHA,
  reference3_sha256=R3_OBS,reference_alias_sha256=ALIAS_OBS,cases=8,resource_execution_or_qualification_transferred=False,
  maximum64MiB_copy_retained=True,Owner_observation_limit_bytes=268435456,wire_limit_unchanged=1048576,original_fixed_window_formula_unchanged=True)
 return c,rows,proof
