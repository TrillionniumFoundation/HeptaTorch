#!/usr/bin/env python3
"""Explicit source admission for independent rankN protocol rejection predicates."""
from pathlib import Path
import hashlib,importlib.util,json,sys
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2];B=ROOT.parent;T=ROOT/"tools/current_runtime"
CORE_DIR=T/"tensor_rankn_geometry_core_qualification_v1"
CORE_PROJECT_SHA="904b04f45279493284d139ab60d116fbe18beb49d1b60f25838b4ad3e8889d9d"
CORE_CONTRACT_SHA="e50da27a7b692b8007d07b9ac69d9f1d5f03f40033025a78bb6b00f4e99c19de"
PLAN=B/"scope-rankn-negative-controls-v1/manifest.json"
PLAN_SHA="438055ba89392a703c835a4ffe62e306b0178f74e8399a319c167cfcc07e13ff"
PUBLIC_PROTOCOL=ROOT/"tools/tensor_objects/PROTOCOL.md"
PUBLIC_PROTOCOL_SHA="b4ca3270047c404a3ec01193093f60a025eb83ebcbebba2d05bbe52b70a4e757"
def sha(b):return hashlib.sha256(b).hexdigest()
def need(v,m):
 if not v:raise AssertionError(m)
raw=(CORE_DIR/"support.py").read_bytes();need(sha(raw)==CORE_PROJECT_SHA,"entire original core support")
sp=importlib.util.spec_from_file_location("rankn_protocol_original_core_support",CORE_DIR/"support.py")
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
 need(c["schema"]=="heptatorch.rankn.protocol115.qualification-source.v1" and c["source_sha256"]==SOURCE_SHA and c["functions"]==1347
  and c["native_sha256"]==NATIVE_SHA and c["build_sha256"]==BUILD_SHA
  and c["reference_sha256"]==REFERENCE_SHA and c["negative_plan_sha256"]==PLAN_SHA and c["cases"]==115
  and c["native_launch_enabled"] is True and c["qualification_transferred"] is False,"entire explicit protocol-only contract")
 need(c["original_core_contract_sha256"]==CORE_CONTRACT_SHA and c["original_core_support_sha256"]==CORE_PROJECT_SHA,"actual complete original source framework")
 for name,h in c["local_inputs"].items():bind(HERE/name,h)
 return c
def verify_framework(c,bind=read):
 d=json.loads(bind(HERE/"framework-derivation.json",c["local_inputs"]["framework-derivation.json"]))
 for name,item in d["mechanical_derivations"].items():
  before=item["before"].encode();after=bind(HERE/name,c["local_inputs"][name])
  need(sha(before)==item["before_sha256"] and bind(CORE_DIR/name,item["before_sha256"])==before,"whole original framework source")
  work=before
  for edit in item["edits"]:
   a=edit["before"].encode();b=edit["after"].encode()
   need(work.count(a)==edit["count"],"exact entire-module substitution multiplicity");work=work.replace(a,b)
  need(work==after and sha(after)==item["after_sha256"],"entire new framework source")
  for edit in reversed(item["edits"]):
   a=edit["before"].encode();b=edit["after"].encode()
   need(work.count(b)==edit["count"],"exact inverse multiplicity");work=work.replace(b,a)
  need(work==before,"complete original framework recovered")
 for name,pin in d["unchanged_original_files"].items():need(bind(HERE/name,pin)==bind(CORE_DIR/name,pin),"whole unchanged physical decoder")
 return d
def admit(expected,bind=read):
 c=contract(expected,bind);verify_framework(c,bind)
 _,original,proof=CORE.admit(CORE_CONTRACT_SHA,bind)
 document=bind(PUBLIC_PROTOCOL,PUBLIC_PROTOCOL_SHA)
 need(b"| 1 | Invalid, revoked, private or wrong-kind handle/reference |"in document and
  b"| 2 | Shape, rank, axis, view or range mismatch |"in document and
  b"| 7 | Invalid argument or incompatible owned-state format |"in document,"independent public error classes")
 manifest=json.loads(bind(PLAN,PLAN_SHA))
 need(len(manifest["protocol_negative_templates"])==115,"every independently prepared protocol case")
 baseline=next(x for x in original if x["spec"]["dtype"]==0 and x["spec"]["rank"]==5 and x["before"]["numel"]>0 and x["before"]["storage_bytes"]>=8)
 need(baseline["before"]["requires_grad"]==0 and baseline["before"]["is_leaf"] is True,"original detached noAD rank5 baseline")
 rows=[dict(index=i,template=x,baseline=baseline)for i,x in enumerate(manifest["protocol_negative_templates"])]
 need(len({x["template"]["label"]for x in rows})==115,"all original labels once")
 return c,rows,proof
