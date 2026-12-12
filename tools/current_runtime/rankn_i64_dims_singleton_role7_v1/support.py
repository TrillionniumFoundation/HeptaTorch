#!/usr/bin/env python3
"""Explicit exact1411 source/cold and isolated original role7; full resource16 reference retained."""
from pathlib import Path
import hashlib,importlib.util,json,struct,sys
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[2];B=ROOT.parent;T=ROOT/"tools/current_runtime"
CORE_DIR=T/"tensor_rankn_geometry_core_qualification_v1"
CORE_PROJECT_SHA="904b04f45279493284d139ab60d116fbe18beb49d1b60f25838b4ad3e8889d9d"
CORE_CONTRACT_SHA="e50da27a7b692b8007d07b9ac69d9f1d5f03f40033025a78bb6b00f4e99c19de"
PLAN=B/"continuation-inputs/rankn1409-opcode152-resource-plan-v1.json";PLAN_SHA="01100d0cc851472f76d9023398bc831e58a3f5a2f6a25573f96a5627d471c607"
REVIEW=B/"runtime-publications/scope-rankn152-max-owner-capture-review-v1.json";REVIEW_SHA="97c1ed584a6bab923a473fc55ff090a7fd5dea76e6ff9544acc7e99a88d1091e"
OLD=T/"tensor_rankn_geometry_resources_v2";OLD_SUPPORT="7f19cc21d9fc1a89bac9e346cb0a33939006dee712de3d74b82b395d8a7083a1"
PARENT_Q=T/"rankn_i64_dims_reduce_qualification_v3";PARENT_ADMIT="c08b6b4151e7ad7f006240b412d672b08bbd5d9fe4bbc00a7a338c0d86910717"
PARENT_CONTRACT="a66fc0439ca9fbb26eaf0fe9f8ee2c39c2e4ff64d3409c475b2931f1ec486fef"
REFERENCE=B/"rankn152-resource-fixed-reference-v1";REFQ=T/"rankn_i64_dims_resource_reference_v1"
REF_CONTRACT="69da32ae0b04cdbc34637486db71cebe1dc18de09f3bbfe36dcfc4875dabd670"
REFERENCE_SHA="5dfc06d8992398ca6a8770895c6a112f6c4b428ec2b5345629c444fe5e343f48"
REF_REPORT="215d0a17d888ace0a2aca2f7fc84b1de4b6f8e212996ef22294dd492f63812b4"
REF_AUTHORITY="2f1796926fdf49e2f681a23be404535e65d687349f039a87d2f770b082d13abd"
S=T/"rankn_i64_dims_singleton_copy_v1";D=B/"rankn152-singleton-copy-draft-v1/native-build-v1"
SOURCE_SHA="2d67b07f1099ea4b65f2ef55ea69d8e404ff38dc67de74ba32bd8d64d27db668"
NATIVE_SHA="2716f32f2d4d256d90eb748b97c707db58c22ba0021be14e94811749d4ba625e"
BUILD_SHA="b6216dc4c849d56e01cd7b211e38098d46bf85bf654474332a9ccf30db4bf09c"
CASES_SHA=PLAN_SHA
SETUP_REFERENCE=B/"rankn-geometry-resource-fixed-reference-v1"
SETUP_REFERENCE_SHA="4bbcb5a58bc9f0ff422f5a47b2d0239dfe9921fd73851784cee5e3a8c1664902"
def sha(b):return hashlib.sha256(b).hexdigest()
def need(x,m):
 if not x:raise AssertionError(m)
raw=(CORE_DIR/"support.py").read_bytes();need(sha(raw)==CORE_PROJECT_SHA,"complete unchanged shared transport helper source")
spec=importlib.util.spec_from_file_location("rankn152_original_core_helpers",CORE_DIR/"support.py");CORE=importlib.util.module_from_spec(spec);sys.modules[spec.name]=CORE
exec(compile(raw,str(CORE_DIR/"support.py"),"exec",dont_inherit=True,optimize=0),CORE.__dict__)
read=CORE.read;dump=CORE.dump;load=CORE.load;unpack_tool=CORE.unpack_tool
COMMON_PATH=CORE.COMMON_PATH;COMMON_SHA=CORE.COMMON_SHA
def replay_custody(directory,custody,bind):return CORE.replay_custody(directory,custody,bind)
def contract(expected,bind=read):
 c=json.loads(bind(HERE/"source-contract.json",expected))
 fixed=dict(schema="heptatorch.rankn152.singleton1411.original-role7.qualification-source.v1",source_sha256=SOURCE_SHA,native_sha256=NATIVE_SHA,
  build_sha256=BUILD_SHA,functions=1411,units=27,parent_qualification_contract_sha256=PARENT_CONTRACT,
  parent_admit_sha256=PARENT_ADMIT,plan_sha256=PLAN_SHA,review_sha256=REVIEW_SHA,reference_sha256=REFERENCE_SHA,
  reference_contract_sha256=REF_CONTRACT,cases=1,reference_cases=16,OS_OOM_cases=1,semantic_cases=0,
  original_plan_roles=12,selected_original_role=7,original_resource12_qualification_transferred=False,old_roles0_to6_repeated=False,
  own_source_contract_sha256="6b028eeb1a2e4565e5e6f1c3e400fbc4a7c63c6765db1de8f7e5fb1a3869e996",
  own_cold_authority_sha256="c57228de64927a2f47b39c06484f477f939dbdfdc2169beea4fee0320ff90d33",
  own_cold_job_id="1a269c67f9f-10ced-e216",maximum_output_bytes=134217728,native_request_timeout_seconds=120,
  max_pressure_requests=128,fixed_margin_bytes=65536,Owner_capture_limit_bytes=536870912,wire_limit_bytes=1048576,
  native_timeout_seconds=1800,pure_timeout_seconds=1800,native_launch_enabled=True,qualification_transferred=False,
  allocation_failure_site_claimed=False,two_cold_build_claimed=False)
 for key,value in fixed.items():need(key in c and type(c[key])is type(value)and c[key]==value,"exact resource boundary "+key)
 need(set(c)==set(fixed)|{"local_inputs"},"all and only exact contract fields")
 need(set(c["local_inputs"])==set(["admit.py","authority.py","binding-derivation.json","build_binding.py","capacity.py","capture.py","framework-derivation.json","gate.py","limits.py","original_gate.py","owner_client.py","pagination-derivation.json","pagination_controls.py","physical_replay.py","protocol.py","qualify.py","read_record.py","resource-domain.json","selected_scope.py","source_controls.py","support.py"]),"all and only complete new production source names")
 need({p.relative_to(HERE).as_posix()for p in HERE.rglob("*")if p.is_file()}==set(c["local_inputs"])|{"source-contract.json"},"complete qualification source directory census")
 for name,pin in c["local_inputs"].items():bind(HERE/name,pin)
 return c
def verify_derivations(c,bind=read):
 previous=load(T/"rankn_i64_dims_resources_v2/support.py","rankn1411_frozen_whole_resource12_support","e18167c15906f396b9440a459d5aaf98ac60e472f4d6035294c828dd147a99d7",bind)
 oldc=previous.contract("efea36effe9ccc0763261d31dd1565512578387afcc9109771724bf4a067fe4a",bind)
 previous.verify_derivations(oldc,bind)
 d=json.loads(bind(HERE/"binding-derivation.json",c["local_inputs"]["binding-derivation.json"]))
 need(d["parent_directory"]==str(T/"rankn_i64_dims_resources_v2")
  and d["parent_contract"]["sha256"]=="efea36effe9ccc0763261d31dd1565512578387afcc9109771724bf4a067fe4a"
  and bind(T/"rankn_i64_dims_resources_v2/source-contract.json",d["parent_contract"]["sha256"])==d["parent_contract"]["text"].encode(),"complete frozen original12 contract")
 need({x["name"]for x in d["whole_module_derivations"]}|{x["name"]for x in d["unchanged"]}==set(oldc["local_inputs"]),"every whole original18 production file accounted")
 for item in [*d["whole_module_derivations"],*d["additional_full_inverses"]]:
  old=bind(Path(item["original"]["path"]),item["original"]["sha256"])
  need(old==item["original"]["text"].encode()and len(old)==item["original"]["bytes"],"whole frozen original module")
  after=bind(HERE/item["name"],c["local_inputs"][item["name"]]);work=after
  for edit in reversed(item["edits"]):
   a,b=edit["after"].encode(),edit["before"].encode();need(work.count(a)==edit["count"],"full inverse unique anchor");work=work.replace(a,b,edit["count"])
  need(work==old and sha(after)==item["after_sha256"],"whole module inverse "+item["name"])
 for item in d["unchanged"]:
  need(bind(HERE/item["name"],c["local_inputs"][item["name"]])==bind(Path(item["path"]),item["sha256"]),"whole unchanged original gate "+item["name"])
 need(d["native_roles_selected"]==[7]and d["original_plan_roles"]==12
  and d["unchanged_budgets"]==dict(read_seconds=120,native_seconds=1800,pure_seconds=1800,CPU_percent=200,memory_bytes=4294967296,maximum_output_bytes=134217728,Owner_bytes=536870912,wire_bytes=1048576,margin_bytes=65536,attempts=128),"explicit single-role selection and every original budget")
 pagination=load(HERE/"pagination_controls.py","rankn1411_exact_pagination_source_inverse",c["local_inputs"]["pagination_controls.py"],bind)
 pagination.verify(HERE,c,bind)
 return d
def reference(bind=read):
 c=json.loads(bind(REFQ/"reference-contract.json",REF_CONTRACT))
 for name,pin in c["local_inputs"].items():bind(REFQ/name,pin)
 rr=json.loads(bind(REFERENCE/"report.json",REF_REPORT));raw=bind(REFERENCE/"observations.jsonl",REFERENCE_SHA)
 a=json.loads(bind(REFERENCE/"actual-authority-raw-v1.json",REF_AUTHORITY))
 parent=load(PARENT_Q/"admit.py","rankn152_reference_authority_decoder",PARENT_ADMIT,bind)
 emitted=parent.authority(a["status"],a["output"],"1a269683225-10ced-d836",2177)
 need(emitted==rr and rr["status"]=="PASS_FIXED_REFERENCE_ONLY"and rr["cases"]==16
  and rr["candidate_executed"]is rr["native_executed"]is False
  and rr["counts"]==dict(output_releases=24,reduction_calls=32,refused_reductions=8,rejected=4,success=12,successful_reductions=24)
  and rr["observations"]==dict(bytes=len(raw),sha256=REFERENCE_SHA)and raw.endswith(b"\n"),"complete independently executed fixed16 reference")
 case=load(REFQ/"cases.py","rankn152_resource16_original_cases",c["local_inputs"]["cases.py"],bind)
 schema=load(REFQ/"record_schema.py","rankn152_resource16_complete_schema",c["local_inputs"]["record_schema.py"],bind)
 rows=[json.loads(x)for x in raw.splitlines()];specs=case.rows();case.validate(specs)
 need(len(rows)==16 and [r["spec"]for r in rows]==specs and case.digest(specs)==c["cases_sha256"],"all original16 complete specs")
 for r,spec in zip(rows,specs):schema.check(r,spec)
 blobs={}
 def visit(x):
  if type(x)is dict:
   if set(x)=={"path","bytes","sha256"}:
    schema.blob(x)
    if x["sha256"]not in blobs:
     data=bind(REFERENCE/x["path"],x["sha256"]);need(len(data)==x["bytes"]<=134217728,"complete bounded raw fixed reference");blobs[x["sha256"]]=data
   else:
    for v in x.values():visit(v)
  elif type(x)is list:
   for v in x:visit(v)
 visit(rows)
 need(rows[7]["attempts"][0]["output"]["storage_bytes"]==134217728,"same full128MiB expected maximum")
 return rows,blobs,schema
def setup_reference(bind=read):
 previous=load(OLD/"support.py","rankn152_fixed_page_setup_ancestor",OLD_SUPPORT,bind)
 refs,blobs=previous.reference3(bind)
 need(refs[1]["before"]["storage_bytes"]==262144 and refs[1]["status"]=="SUCCESS","complete independently observed fixed256KiB page setup")
 return refs[1],blobs,previous.R3
def helpers(bind=read):
 state=CORE.helpers(bind);ctx=dict(state["ctx"])
 wire=load(HERE/"protocol.py","rankn152_wide_complete_owner_protocol",sha(bind(HERE/"protocol.py")),bind)
 capture=load(HERE/"capture.py","rankn152_capture_all_frames",sha(bind(HERE/"capture.py")),bind)
 ctx["wire"]=wire;ctx["modules"]=[*ctx["modules"],wire,capture];state=dict(state,ctx=ctx,capture_session_class=capture.capture_session_class)
 state["original"]=load(HERE/"original_gate.py","rankn152_unchanged_geometry_decoder","48cdc63d1b646719dc73261b875fe124d7c4a46dc0a4d2850c4d4f5d903d2a40",bind)
 state["setup_gate"]=load(OLD/"gate.py","rankn152_original_page_setup_observer","992790ee891796612bf538630e603fafcbbb3718f74799fafbb94dbf17345188",bind)
 state["capacity"]=load(HERE/"capacity.py","rankn152_fixed_actual_capacity",sha(bind(HERE/"capacity.py")),bind)
 state["limits_module"]=load(HERE/"limits.py","rankn152_original_limits",sha(bind(HERE/"limits.py")),bind)
 _,blobs,state["reference_schema"]=reference(bind);_,setup_blobs,_=setup_reference(bind)
 for key,value in setup_blobs.items():need(key not in blobs or blobs[key]==value,"exact shared reference bytes");blobs[key]=value
 state["reference_blobs"]=blobs;return state
def admit(expected,bind=read):
 c=contract(expected,bind);verify_derivations(c,bind)
 parent=load(PARENT_Q/"admit.py","rankn152_complete_original1409_admission",PARENT_ADMIT,bind)
 ancestor,ancestor_inputs,pc=parent.admit(PARENT_CONTRACT)
 for path,row in ancestor_inputs.items():need(len(bind(Path(path),row["sha256"]))==row["bytes"],"complete actual parent admission input capture")
 need(ancestor["source_sha256"]=="5c43e415e0a83df16c35dadba1f205bb2417db9fdd47d5a9db3d1eda44d73642"
  and ancestor["native_sha256"]=="18df12592d3f4cde6070f1bb2e1813fd58ec82fce6027ac5e5e50e3d0362cff7"
  and ancestor["functions"]==1409,"original ancestor source/build identity only; no qualification transfer")
 current=load(HERE/"admit.py","rankn1411_complete_current_admission",c["local_inputs"]["admit.py"],bind)
 profile,ledger=current.admit()
 for path,row in ledger.items():need(len(bind(Path(path),row["sha256"]))==row["bytes"],"every actual own1411 admission input")
 need(profile["source_sha256"]==SOURCE_SHA and profile["native_sha256"]==NATIVE_SHA and profile["functions"]==1411 and profile["build_sha256"]==BUILD_SHA,"whole actual1411 source/cold binding")
 capacity=load(HERE/"capacity.py","rankn152_admitted_allocator",c["local_inputs"]["capacity.py"],bind)
 allocation=capacity.authority(dict(source_sha256=SOURCE_SHA,native_sha256=NATIVE_SHA,functions=1411,build_directory=str(D),build_sha256=BUILD_SHA),bind)
 plan_raw=bind(PLAN,PLAN_SHA);need(bind(HERE/"resource-domain.json")==plan_raw,"whole fixed plan copy");plan=json.loads(plan_raw);bind(REVIEW,REVIEW_SHA)
 refs,blobs,schema=reference(bind);preload,setup_blobs,setup_directory=setup_reference(bind)
 roles=plan["resources"]["roles"];need(len(roles)==12 and [r["index"]for r in roles]==list(range(12)),"whole original twelve-role plan")
 rows=[dict(index=i,role=role,references=[refs[n]for n in role["reference_indices"]],sentinel=refs[5],page_preload=preload if i==4 else None)for i,role in enumerate(roles)]
 proof=dict(schema="heptatorch.rankn152.singleton1411.original-role7.admission.v1",source_sha256=SOURCE_SHA,native_sha256=NATIVE_SHA,
  complete_original1409_source_and_cold=ancestor,complete_own1411_source_and_cold=profile,
  parent_admission_input_sha256=sha(json.dumps(ancestor_inputs,sort_keys=True,separators=(",",":")).encode()),
  own_admission_input_sha256=sha(json.dumps(ledger,sort_keys=True,separators=(",",":")).encode()),
  allocator=allocation,plan_sha256=PLAN_SHA,review_sha256=REVIEW_SHA,reference16_sha256=REFERENCE_SHA,
  fixed_page_setup_reference_directory=str(setup_directory),fixed_page_setup_reference_regenerated=False,
  cases=1,original_plan_roles=12,selected_original_role=7,reference_cases=16,resource_qualification_transferred=False,maximum128MiB_result_retained=True,
  Owner_observation_limit_bytes=536870912,wire_limit_unchanged=1048576,original_fixed_window_formula_unchanged=True)
 return c,rows,proof
