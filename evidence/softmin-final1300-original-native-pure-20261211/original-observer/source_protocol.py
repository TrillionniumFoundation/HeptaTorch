#!/usr/bin/env python3
"""Closed source contract for original Softmin1576/40/110 actual and pure checks."""
import hashlib,json,re
from pathlib import Path
SOURCE="241f48b003ea97309cb8e7747b834c42099999ad2f6fd95500868a9b13e036e6"
PROJECT="0b5622b96e1f3444e5c2e0196dac11296532797bd532844b50e325ca7c558d6e"
CONTRACT="44726b8272aa5edeaae4c399438649240b953b3e59a14549919f3eb89f5a51b9"
REFERENCE="a1b46ebc06482ccf874422cc8463f0b4aeb05e08a9c09234cd3196ba70a82f18"
KEYS={"schema","candidate_source_sha256","candidate_project_sha256","candidate_source_contract_sha256",
 "candidate_functions","native_sha256","external_native_sha256_required","bridge_directory",
 "bridge_project_sha256","bridge_contract_sha256","local_inputs","shared_sources","reference_contract_sha256",
 "cases_sha256","lifecycle_sha256","alias_specifications_sha256","scope","native_executed",
 "qualification_of_other_candidates_transferred"}
SCOPE={"main_cases":1576,"forward_successes":1440,"forward_dimension_refusals":136,
 "no_autograd_cases":144,"leaf_first_backwards":1296,"leaf_repeat_backwards":1296,
 "saved_alias_cases":40,"lifecycle_cases":110,"targeted_return_lifetimes":5,
 "explicit_mode_wire":140,"same_edge_return_wire":141,"same_edge_return_reference_count":35,
 "direct_gradient_words_compared":True,"direct_gradient_return_metadata_independently_observed":False,
 "cross_edge_targeted_gradient_API_executed":False,"synthetic_SoftminBackward":False,
 "allocation_resource_qualification":False}
REQUIRED={"common.py","qualify.py","read_record.py","gate.py","native_session.py","native_lifecycle.py",
 "reference_alias.py","frozen_reference.py","source_protocol.py","source_controls.py","seal_candidate.py",
 "derivation.json","framework-original/qualify.py","framework-original/read_record.py",
 "framework-original/lifecycle-model.py","framework-original/alias-reference.py","framework-original/common.py"}
def need(v,message):
 if not v:raise AssertionError(message)
def hex64(v):return type(v)is str and re.fullmatch("[0-9a-f]{64}",v)is not None
def verify(value,read,shared):
 need(type(value)is dict and set(value)==KEYS and value["schema"]=="heptatorch.softmin1247.native-and-pure-inputs.v1","closed complete qualification contract")
 need(type(value["candidate_functions"])is int and (value["candidate_source_sha256"],value["candidate_project_sha256"],value["candidate_source_contract_sha256"],
  value["candidate_functions"])==(SOURCE,PROJECT,CONTRACT,1247),"exact frozen241f candidate")
 need(value["native_sha256"]is None and value["external_native_sha256_required"]is True,
  "unbound source declaration requires actual external two-cold native identity")
 need(value["native_executed"]is False and value["qualification_of_other_candidates_transferred"]is False,
  "this source contract itself transfers no numeric qualification")
 directory=value["bridge_directory"]
 need(type(directory)is str and re.fullmatch("softmax_exact1247_source_protocol_bridge_v[1-9][0-9]*",directory)is not None and
  hex64(value["bridge_project_sha256"])and hex64(value["bridge_contract_sha256"]),"explicit independent pinned same-source bridge")
 need(value["shared_sources"]==shared and value["reference_contract_sha256"]==REFERENCE and
  json.dumps(value["scope"],sort_keys=True,allow_nan=False)==json.dumps(SCOPE,sort_keys=True,allow_nan=False),"full frozen shared library, original reference and exact observed scope")
 need(all(hex64(value[k])for k in("cases_sha256","lifecycle_sha256","alias_specifications_sha256")),
  "all original ordered fixture digests")
 need(type(value["local_inputs"])is dict and set(value["local_inputs"])==REQUIRED,"all and only complete qualification source files")
 for name,pin in value["local_inputs"].items():
  need(hex64(pin)and hashlib.sha256(read(name)).hexdigest()==pin,"entire frozen local source "+name)
 return True

def verify_cases(value,cases,aliases):
 need(value["cases_sha256"]==cases.digest(cases.specifications())and
  value["lifecycle_sha256"]==cases.digest(cases.lifecycle_specifications())and
  value["alias_specifications_sha256"]==cases.digest([row["specification"]for row in aliases]),
  "all three full original ordered fixture digests")
 return True
