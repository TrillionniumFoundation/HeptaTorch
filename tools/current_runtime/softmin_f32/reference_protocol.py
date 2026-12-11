#!/usr/bin/env python3
"""Exact premeasurement contract, shared custody and complete source admission."""
import hashlib
INPUTS={"common.py","reference_cases.py","observe_reference.py","reference_protocol.py","reference_source_controls.py",
 "tensor_reference_helpers.py","framework-original/common.py","framework-derivation.json"}
PARENT="9e65a4c25fd460a340ff76867eb41c07ae8d00bc1a04f8c4c5bd77ad73d6fe36"
KEYS={"schema","local_inputs","shared_sources","matrix","cases_sha256","lifecycle_sha256","parent_source_sha256",
 "oracle_git_commit","target_git_commit","signature","native_executed","source_only_reference_input"}
def need(ok,message):
 if not ok:raise AssertionError(message)
def verify(value,read,shared,matrix,cases_sha,life_sha):
 need(set(value)==KEYS and value["schema"]=="heptatorch.softmin-f32.premeasurement-inputs.v1","exact complete contract fields")
 need(set(value["local_inputs"])==INPUTS and value["shared_sources"]==shared,"all fixed local and provenance source roles")
 for name,pin in value["local_inputs"].items():
  need(type(pin)is str and len(pin)==64 and hashlib.sha256(read(name)).hexdigest()==pin,"entire actual source identity: "+name)
 need(value["matrix"]==matrix and value["cases_sha256"]==cases_sha and value["lifecycle_sha256"]==life_sha,
  "entire generated matrix, order, dimensions, raw words and lifecycle roles")
 need(value["parent_source_sha256"]==PARENT and value["oracle_git_commit"]=="d0f2af8b66b20da4baa50644c0cd3f887a2eae2e"
  and value["target_git_commit"]=="31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457","distinct fixed oracle and target")
 need(value["signature"]==dict(dtype="torch.float32",device="cpu",command=3,wire=65563,dimension="explicit signed64",
  graph_chain=[20,6],reserved_graph=84,reserved_graph_used=False,dtype_override=False,implicit_dimension=False),
  "explicit bounded softmin ABI and actual two-node autograd composition")
 need(value["native_executed"]is False and value["source_only_reference_input"]is True,"reference source never transfers native qualification")
 return True
