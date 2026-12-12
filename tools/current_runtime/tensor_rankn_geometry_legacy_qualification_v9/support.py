#!/usr/bin/env python3
"""Explicit actual-source admission for all17 old public-entry isolation families."""
from pathlib import Path
import hashlib,importlib.util,json,sys
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2];B=ROOT.parent;T=ROOT/"tools/current_runtime"
CORE_DIR=T/"tensor_rankn_geometry_core_qualification_v1"
FRAMEWORK_DIR=T/"tensor_rankn_geometry_protocol_qualification_v1"
CORE_PROJECT_SHA="904b04f45279493284d139ab60d116fbe18beb49d1b60f25838b4ad3e8889d9d"
CORE_CONTRACT_SHA="e50da27a7b692b8007d07b9ac69d9f1d5f03f40033025a78bb6b00f4e99c19de"
PLAN=B/"scope-rankn-negative-controls-v1/manifest.json"
PLAN_SHA="438055ba89392a703c835a4ffe62e306b0178f74e8399a319c167cfcc07e13ff"
ABI=B/"rankn1347-legacy-public-entry-source-v1/report.json"
ABI_SHA="25c37803ece3f6b30612d535d5b2ffdd42ce517308ca3fb14778e9f4c4aa510b"
PUBLIC_PROTOCOL=ROOT/"tools/tensor_objects/PROTOCOL.md"
PUBLIC_PROTOCOL_SHA="b4ca3270047c404a3ec01193093f60a025eb83ebcbebba2d05bbe52b70a4e757"
HISTORICAL_PROTOCOL=ROOT/"docs/protocol.md"
HISTORICAL_PROTOCOL_SHA="7cddc75b9a44845ccddbee27f785e0d52621a4abaa8513286d1045c336016898"
def sha(b):return hashlib.sha256(b).hexdigest()
def need(v,m):
 if not v:raise AssertionError(m)
raw=(CORE_DIR/"support.py").read_bytes();need(sha(raw)==CORE_PROJECT_SHA,"entire actual core support")
sp=importlib.util.spec_from_file_location("rankn_legacy_original_core_support",CORE_DIR/"support.py")
CORE=importlib.util.module_from_spec(sp);sys.modules[sp.name]=CORE
exec(compile(raw,str(CORE_DIR/"support.py"),"exec",dont_inherit=True,optimize=0),CORE.__dict__)
read=CORE.read;dump=CORE.dump;load=CORE.load;unpack_tool=CORE.unpack_tool
S=CORE.S;D=CORE.D;SOURCE_SHA=CORE.SOURCE_SHA;PROJECT_SHA=CORE.PROJECT_SHA;CONTRACT_SHA=CORE.CONTRACT_SHA
NATIVE_SHA=CORE.NATIVE_SHA;BUILD_SHA=CORE.BUILD_SHA;REFERENCE=CORE.REFERENCE
REFERENCE_SHA=CORE.REFERENCE_SHA;CASES_SHA=PLAN_SHA;COMMON_PATH=CORE.COMMON_PATH;COMMON_SHA=CORE.COMMON_SHA
def helpers(bind=read):return CORE.helpers(bind)
def replay_custody(directory,custody,bind):return CORE.replay_custody(directory,custody,bind)
def contract(expected,bind=read):
 c=json.loads(bind(HERE/"source-contract.json",expected))
 need(c["schema"]=="heptatorch.rankn.legacy17.qualification-source.v9" and c["source_sha256"]==SOURCE_SHA and c["functions"]==1347
  and c["native_sha256"]==NATIVE_SHA and c["build_sha256"]==BUILD_SHA
  and c["reference_sha256"]==REFERENCE_SHA and c["negative_plan_sha256"]==PLAN_SHA and c["cases"]==17
  and c["native_launch_enabled"] is True and c["qualification_transferred"] is False,"entire explicit legacy17-only contract")
 need(c["original_core_contract_sha256"]==CORE_CONTRACT_SHA and c["original_core_support_sha256"]==CORE_PROJECT_SHA
  and c["legacy_abi_source_manifest_sha256"]==ABI_SHA,"actual complete old framework and complete public-entry bodies")
 need(c["observer_record_shape"]=="outer-status-and-record-error-not-a-decoded-status-field" and c["preserved_failed_job"]=="1a268a95a20-10ced-c689","explicit corrected wire-observer boundary")
 need(c["rankn_legacy_refusal_status"]==7 and c["private_geometry_public_refusal_status"]==1 and c["preserved_status_failure_job"]=="1a268b4cf56-10ced-c79b","explicit independently documented refusal-class correction")
 need(c["reference_index_path"]==["spec","index"]and c["preserved_report_failure_job"]=="1a268bb758d-10ced-c845","explicit original reference record shape")
 need(c["positive_geometry_wire"]=="rank-shape4-stride4-storage_offset"and c["preserved_packet_failure_job"]=="1a268edcaf4-10ced-cc8a","explicit independently decoded positive payload correction")
 need(c["preserved_source_model_failure_job"]=="1a26901e68a-10ced-ce2b","explicit source-only bootstrap boundary failure preserved")
 for name,pin in c["local_inputs"].items():bind(HERE/name,pin)
 return c
def verify_framework(c,bind=read):
 d=json.loads(bind(HERE/"framework-derivation.json",c["local_inputs"]["framework-derivation.json"]))
 for name,item in d["mechanical_derivations"].items():
  before=item["before"].encode();after=bind(HERE/name,c["local_inputs"][name])
  need(sha(before)==item["before_sha256"] and bind(FRAMEWORK_DIR/name,item["before_sha256"])==before,"whole original framework source")
  work=before
  for edit in item["edits"]:
   a=edit["before"].encode();b=edit["after"].encode()
   need(work.count(a)==edit["count"],"exact full-module substitution count");work=work.replace(a,b)
  need(work==after and sha(after)==item["after_sha256"],"entire new framework source")
  for edit in reversed(item["edits"]):
   a=edit["before"].encode();b=edit["after"].encode()
   need(work.count(b)==edit["count"],"exact inverse substitution count");work=work.replace(b,a)
  need(work==before,"complete original module recovered")
 for name,pin in d["unchanged_original_files"].items():need(bind(HERE/name,pin)==bind(FRAMEWORK_DIR/name,pin),"whole unchanged physical decoder")
 return d
def verify_observer_inverse(c,bind=read):
 olddir=T/"tensor_rankn_geometry_legacy_qualification_v2"
 oldraw=bind(olddir/"source-contract.json","0678bb030e9d1aae1ed3a78ab880dbe3eb24bbeffbea9b987851c192ba4ac165");old=json.loads(oldraw)
 module=load(olddir/"support.py","rankn_legacy_original_observer_v2",old["local_inputs"]["support.py"],bind)
 return module.verify_observer_inverse(old,bind)
def verify_status_inverse(c,bind=read):
 olddir=T/"tensor_rankn_geometry_legacy_qualification_v3"
 oldraw=bind(olddir/"source-contract.json","774ff384d1e5bedbbd858fdcbdeb031910a8780103314d839f8f2912ed8e3c21");old=json.loads(oldraw)
 module=load(olddir/"support.py","rankn_legacy_original_status_v3",old["local_inputs"]["support.py"],bind)
 return module.verify_status_inverse(old,bind)
def verify_report_inverse(c,bind=read):
 olddir=T/"tensor_rankn_geometry_legacy_qualification_v4"
 oldraw=bind(olddir/"source-contract.json","b9c1d118146dad13dd27f44f46c2bed3a2dd1e3ee2badcb80d6ab4b66b5079aa");old=json.loads(oldraw)
 module=load(olddir/"support.py","rankn_legacy_original_report_v4",old["local_inputs"]["support.py"],bind)
 return module.verify_report_inverse(old,bind)
def verify_packet_inverse(c,bind=read):
 d=json.loads(bind(HERE/"packet-correction.json",c["local_inputs"]["packet-correction.json"]))
 olddir=Path(d["parent_directory"]);oldraw=bind(olddir/"source-contract.json",d["parent_contract_sha256"]);old=json.loads(oldraw)
 need(d["parent_contract_sha256"]=="b9c1d118146dad13dd27f44f46c2bed3a2dd1e3ee2badcb80d6ab4b66b5079aa"and set(d["files"])==set(old["local_inputs"]),"whole failed-v4 module domain")
 for name,row in d["files"].items():
  before=bind(olddir/name,row["before_sha256"]);after=bind(HERE/name,c["local_inputs"][name]);work=after
  need(sha(before)==old["local_inputs"][name]and sha(after)==row["after_sha256"],"complete failed and successor modules")
  for e in reversed(row["edits"]):
   a=e["after"].encode();b=e["before"].encode()
   need(work.count(a)==e["count"],"unique complete packet correction inverse");work=work.replace(a,b,e["count"])
  need(work==before,"entire failed-v4 module recovered")
 restored=dict(c);restored["schema"]=old["schema"];restored["local_inputs"]=old["local_inputs"]
 for key in("positive_geometry_wire","preserved_packet_failure_job","preserved_source_model_failure_job"):del restored[key]
 need(restored==old,"all original17/40/112 cases, budgets and physical predicates preserved")
 for item in d["physical_failure_inputs"]:need(len(bind(Path(item["path"]),item["sha256"]))==item["bytes"],"complete failed-v4 evidence and independently pinned decoder")
 return d
def verify_model_boundary_inverse(c,bind=read):
 olddir=T/"tensor_rankn_geometry_legacy_qualification_v7"
 old=json.loads(bind(olddir/"source-contract.json","b653e9ff210ba5ae1365197f1072d86da2bd258e3b9e9227995b26b1d720b363"))
 previous=load(olddir/"support.py","rankn_legacy_original_model_v7",old["local_inputs"]["support.py"],bind)
 previous.verify_model_boundary_inverse(old,bind)
 d=json.loads(bind(HERE/"wire-model-correction.json",c["local_inputs"]["wire-model-correction.json"]))
 before=bind(Path(d["before"]["path"]),d["before"]["sha256"]);after=bind(HERE/"entry_source_model.py",d["after_sha256"])
 need(before==d["before"]["text"].encode()and len(before)==d["before"]["bytes"]and d["preserved_failed_job"]=="1a26907fa51-10ced-cee3","complete source-only wire-instance failure preserved")
 work=after
 for e in reversed(d["edits"]):
  a=e["after"].encode();b=e["before"].encode();need(work.count(a)==e["count"],"unique complete wire-instance inverse");work=work.replace(a,b,e["count"])
 need(work==before and d["gate_unchanged_sha256"]==c["local_inputs"]["gate.py"]and d["HIA_unchanged_sha256"]==SOURCE_SHA,"entire prior model and all production/gate identities preserved")
 row=d["authority"];need(len(bind(Path(row["path"]),row["sha256"]))==row["bytes"],"complete actual failed source terminal and logs")
 extra=d["preserved_completion_failure"];need(extra["job_id"]=="1a2690e5564-10ced-cf52"and extra["original_SOURCE_status"]=="FAIL","original full-model recording failure preserved")
 prior=bind(Path(extra["before_model"]["path"]),extra["before_model"]["sha256"]);need(prior==extra["before_model"]["text"].encode(),"entire source model that reached all17 families")
 e=extra["edit"];need(after.count(e["after"].encode())==1 and after.replace(e["after"].encode(),e["before"].encode(),1)==prior,"single report-publication correction; all assertions unchanged")
 row=extra["authority"];need(len(bind(Path(row["path"]),row["sha256"]))==row["bytes"],"complete original terminal and streams for final recorder failure")
 return d
def admit(expected,bind=read):
 c=contract(expected,bind);verify_framework(c,bind);verify_observer_inverse(c,bind);verify_status_inverse(c,bind);verify_report_inverse(c,bind);verify_packet_inverse(c,bind);verify_model_boundary_inverse(c,bind)
 _,original,proof=CORE.admit(CORE_CONTRACT_SHA,bind)
 public=bind(PUBLIC_PROTOCOL,PUBLIC_PROTOCOL_SHA);bind(HISTORICAL_PROTOCOL,HISTORICAL_PROTOCOL_SHA)
 need(b"| 1 | Invalid, revoked, private or wrong-kind handle/reference |"in public and b"| 7 | Invalid argument or incompatible owned-state format |"in public,"independent public private-handle and incompatible-owned-format refusal classes")
 abi=json.loads(bind(ABI,ABI_SHA));need(abi["source_sha256"]==SOURCE_SHA and abi["functions"]==1347 and len(abi["bodies"])==76,"complete actual frozen dispatcher and helper bodies")
 for row in abi["bodies"]:need(len(bind(Path(row["path"]),row["sha256"]))==row["bytes"],"every full public body physically captured")
 manifest=json.loads(bind(PLAN,PLAN_SHA));families=manifest["legacy_entry_families"];need(len(families)==17,"all original independent legacy families")
 baseline=next(x for x in original if x["spec"]["dtype"]==0 and x["spec"]["rank"]==5 and x["before"]["numel"]>0 and x["before"]["storage_bytes"]>=8)
 inline=next(x for x in original if x["spec"]["dtype"]==0 and x["spec"]["rank"]==1 and 2<=x["before"]["numel"]<=256 and x["spec"]["strides"]==[1])
 expanded=[]
 for dtype in(0,1,2,4,5,6):
  for rank in(5,64):
   for empty in(False,True):
    found=next(x for x in original if x["spec"]["dtype"]==dtype and x["spec"]["rank"]==rank and (x["before"]["numel"]==0)==empty)
    need(found["before"]["requires_grad"]==0 and found["before"]["is_leaf"] is True,"fixed noAD fixture from the independent original reference")
    expanded.append(found)
 need(len(expanded)==24,"six dtypes/rank5 and64/empty and nonempty")
 rows=[dict(index=i,family=f,baselines=expanded if i==0 else[baseline],inline=inline)for i,f in enumerate(families)]
 return c,rows,proof
