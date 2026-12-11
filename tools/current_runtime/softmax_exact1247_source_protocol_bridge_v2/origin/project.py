#!/usr/bin/env python3
"""Explicit proof-key bridge for frozen1217 HIA and the unchanged RReLU qualifier."""
import hashlib,importlib.util,json,stat,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent;RUNTIME=HERE.parent;ROOT=RUNTIME.parents[1]
SOURCE="00c1e41e006c12cd4807a5513a0a2e50f0e5030bcf22a095f4ca736c2c11b084"
CANONICAL="aab2e736ff0ef4a282ff73fb1a69a95d2ceeea5260bbdada0af5b30cc16dcd3c"
PARENT="integrated_activation1217_common_inputs_v2"
PROJECT="7867c67d06d1d57e087254cdfaca59b6f85b72eeb3e1e720dfb4ec4d6c09b219"
CONTRACT="abd85099b8e8a64f6b65a91c7a90de70f5ec0c1f21687d0ada6b5f34efc43ce9"
PROTOCOL="439b443e063b09914a054f33c696bf7c5be45e5edfd37d5ce53ea07ef4791e9c"
PROFILE="6f29b2e1b1764748808d56d115bdda10782aff5040343f006468ae23f8d1cc55"
LOCAL=("project.py","adapter_controls.py","README.md")
sha=lambda b:hashlib.sha256(b).hexdigest()
def need(ok,message):
 if not ok:raise ValueError("common1217 proof bridge: "+message)
def read(path,pin=None):
 path=Path(path);a=path.lstat();need(path.is_absolute() and path.resolve(strict=True)==path and stat.S_ISREG(a.st_mode) and a.st_nlink==1,"canonical single-link complete input")
 raw=path.read_bytes();b=path.lstat();key=lambda x:(x.st_dev,x.st_ino,x.st_mode,x.st_nlink,x.st_size,x.st_mtime_ns,x.st_ctime_ns)
 need(key(a)==key(b) and len(raw)==a.st_size and (pin is None or sha(raw)==pin),"whole stable input: "+str(path));return raw
def expected_contract():
 return dict(schema="heptatorch.common1217.explicit-source-proof-key-bridge.v1",parent_directory=PARENT,parent_project_sha256=PROJECT,parent_contract_sha256=CONTRACT,source_sha256=SOURCE,functions=1217,canonical800_source_sha256=CANONICAL,legacy_protocol_sha256=PROTOCOL,legacy_profile_sha256=PROFILE,local_inputs={n:sha(read(HERE/n)) for n in LOCAL},only_added_proof_key="numerical_qualification_transferred",added_value=False,original_native_qualification_transferred_preserved=True,all_original_proof_fields_preserved=True,canonical_source_bytes_preserved=True,HIA_source_modified=False,native_executed=False,numerical_qualification_transferred=False,full_pytorch_rewrite_complete=False)
def contract():
 actual=json.loads(read(HERE/"source-contract.json"));need(actual==expected_contract(),"all explicitly bound bridge source fields");return actual
def local_inputs():
 row=contract();values={HERE/n:read(HERE/n,pin) for n,pin in row["local_inputs"].items()};values[HERE/"source-contract.json"]=read(HERE/"source-contract.json")
 for path,pin in ((RUNTIME/PARENT/"project.py",PROJECT),(RUNTIME/PARENT/"source-contract.json",CONTRACT),(RUNTIME/"rrelu_f32_qualification_v1/source_protocol.py",PROTOCOL),(RUNTIME/"successor_admission/profile.py",PROFILE)):
  values[path]=read(path,pin)
 return values
def parent():
 read(RUNTIME/PARENT/"source-contract.json",CONTRACT);path=RUNTIME/PARENT/"project.py";raw=read(path,PROJECT)
 sp=importlib.util.spec_from_file_location("common1217_bridge_frozen_parent",path);p=importlib.util.module_from_spec(sp);sys.modules[sp.name]=p;exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),p.__dict__);return p
def verify_inputs():
 values=local_inputs()
 for path,raw in parent().verify_inputs().items():
  path=Path(path);need(path not in values or values[path]==raw,"one complete source identity");values[path]=raw
 return values
def validate_original(proof):
 need(type(proof) is dict,"exact complete original proof dictionary")
 need(proof.get("source_sha256")==SOURCE and type(proof.get("functions")) is int and proof["functions"]==1217,"exact common source and function census")
 need(proof.get("whole_actual_to_original800_source_chain_verified") is True and proof.get("complete_parent_byte_inverse") is True,"entire original source inverses")
 need(proof.get("native_qualification_transferred") is False and proof.get("native_execution_performed") is False,"original false native credit and execution")
 need(proof.get("canonical800_source_sha256")==CANONICAL,"exact original canonical800 source identity")
 need("numerical_qualification_transferred" not in proof,"original proof has no legacy alias");return proof
def adapt_proof(proof):
 validate_original(proof);prior=json.dumps(proof,sort_keys=True,allow_nan=False)
 result=dict(proof);result["numerical_qualification_transferred"]=False
 need(set(result)==set(proof)|{"numerical_qualification_transferred"} and all(result[k] is proof[k] for k in proof),"preserve every original value and add only the declared alias")
 need(json.dumps(proof,sort_keys=True,allow_nan=False)==prior,"original proof unmodified");return result
def original_proof(proof):
 need(type(proof) is dict and proof.get("numerical_qualification_transferred") is False,"exact declared false alias")
 result=dict(proof);del result["numerical_qualification_transferred"];validate_original(result)
 need(adapt_proof(result)==proof,"whole proof inverse");return result
def adapt(result):
 need(type(result) is tuple and len(result)==2,"complete original two-tuple")
 canonical,proof=result;need(type(canonical) is bytes and sha(canonical)==CANONICAL,"entire physically recovered canonical800 source")
 adapted=adapt_proof(proof);return canonical,adapted
def verify_source(source,bind):
 need(callable(bind),"explicit complete physical source binding")
 values=local_inputs()
 for path,raw in values.items():need(bind(path,sha(raw))==raw,"all complete bridge inputs captured")
 need(type(source) is bytes and sha(source)==SOURCE,"unchanged entire common1217 HIA")
 original=parent().verify_source(source,bind=bind);result=adapt(original)
 need(result[0] is original[0] and original_proof(result[1])==original[1],"same canonical bytes and entire original proof")
 for path,raw in values.items():need(read(path)==bind(path,sha(raw))==raw,"all complete bridge inputs unchanged")
 return result
