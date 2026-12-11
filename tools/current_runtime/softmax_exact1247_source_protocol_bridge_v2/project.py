#!/usr/bin/env python3
"""Explicit fixed1247 proof aliases backed by real SOURCE9428 and its whole contract."""
import hashlib,importlib.util,json,stat,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent;RUNTIME=HERE.parent;ROOT=RUNTIME.parents[1]
SOURCE="241f48b003ea97309cb8e7747b834c42099999ad2f6fd95500868a9b13e036e6"
FUNCTIONS=1247
CANONICAL="aab2e736ff0ef4a282ff73fb1a69a95d2ceeea5260bbdada0af5b30cc16dcd3c"
PARENT="softmax_exact_f32_v2"
PROJECT="0b5622b96e1f3444e5c2e0196dac11296532797bd532844b50e325ca7c558d6e"
CONTRACT="44726b8272aa5edeaae4c399438649240b953b3e59a14549919f3eb89f5a51b9"
PARENT_SOURCE=Path("/home/qq/heptatorch-work/20261210-96be4b2d/softmin-protocol-canonical-source-v1/sealed/aggregate.hepta")
PARENT_SOURCE_SHA="7c743e8df6d17fcf199548970967e9d0af1bf9a88d0cf5960efb170a9af923d9"
PROTOCOL="439b443e063b09914a054f33c696bf7c5be45e5edfd37d5ce53ea07ef4791e9c"
PROFILE="6f29b2e1b1764748808d56d115bdda10782aff5040343f006468ae23f8d1cc55"
COMPLETION="0cc50701809d7c104fd16a1be8edefe180b588f984698e42149f3eb8295c0498"
REBINDING="12808b46c9471ec1ac0e2c8743f5934080fd14c7ced33591302daa0c35a90297"
ORIGINS={"project.py":"c0be18ed46dd106b636439af1fd604df9c046da327bd5fe7aefafbe0a5ea9aba","adapter_controls.py":"63663f01d373740494a085f2866b0d66dd1a3973ddbc9e8bb459a3161fd2d162"}
SOURCE_JOB="1a2658f0f51-10ced-9794"
SOURCE_OUT=Path("/home/qq/heptatorch-work/20261210-96be4b2d/softmax-exact1247-source-v2/recovery-v1")
CONTROLLER=Path("/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/run-softmax-exact1247-source-recovery-v1.py")
CONTROLLER_SHA="a887d384147ce852a9fa707ecba2f38459dc6dda795aca4c3607d3532a6b83d0"
SOURCE_STATUS="PASS_SOFTMAX_EXACT1247_SOURCE_CONTROLS_ALL_COMPILER_AND_COMPLETE800_ONLY"
ALIASES=("native_qualification_transferred","numerical_qualification_transferred")
LOCAL=("project.py","completion.py","adapter_controls.py","seal.py","README.md","derivation.json","origin/project.py","origin/adapter_controls.py","source-completion.json","rebinding.py","source-rebinding.json","previous9428/project.py","previous9428/completion.py","previous9428/adapter_controls.py","previous9428/seal.py","previous9428/README.md","previous9428/origin/project.py","previous9428/origin/adapter_controls.py","previous9428/derivation.json")
sha=lambda b:hashlib.sha256(b).hexdigest()
def encoded(value):return (json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def need(ok,message):
 if not ok:raise ValueError("exact1247 proof bridge: "+message)
def read(path,pin=None):
 path=Path(path);a=path.lstat();need(path.is_absolute() and path.resolve(strict=True)==path and stat.S_ISREG(a.st_mode) and a.st_nlink==1,"canonical single-link complete input")
 raw=path.read_bytes();b=path.lstat();key=lambda x:(x.st_dev,x.st_ino,x.st_mode,x.st_nlink,x.st_size,x.st_mtime_ns,x.st_ctime_ns)
 need(key(a)==key(b) and len(raw)==a.st_size and (pin is None or sha(raw)==pin),"whole stable input: "+str(path));return raw
def module(path,pin,name):
 raw=read(path,pin);sp=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(sp);sys.modules[name]=m
 exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),m.__dict__);return m
def parent():
 read(RUNTIME/PARENT/"source-contract.json",CONTRACT)
 return module(RUNTIME/PARENT/"project.py",PROJECT,"exact1247_bridge_frozen_parent")
def validate_parent_contract(value):
 need(type(value) is dict and sha(encoded(value))==CONTRACT,"entire fixed parent contract, including every unknown field")
 need(value["schema"]=="heptatorch.softmax-exact-f32.source-contract.v2" and value["source_sha256"]==SOURCE and type(value["functions"]) is int and value["functions"]==FUNCTIONS,"exact physical contract schema and source")
 need(value["native_execution_performed"] is False and value["native_qualification_transferred"] is False,"actual contract explicitly refuses native execution and transferred credit")
 need(value["local_inputs"]["project.py"]==PROJECT,"same complete source producer");return value
def parent_contract():return validate_parent_contract(json.loads(read(RUNTIME/PARENT/"source-contract.json",CONTRACT)))
def verify_derivation():
 d=json.loads(read(HERE/"derivation.json"))
 need(d["schema"]=="heptatorch.exact1247.bridge-whole-file-inverse.v1" and set(d["files"])=={"project.py","adapter_controls.py"},"both complete frozen bridge origins")
 for name,row in d["files"].items():
  need(row["original_sha256"]==ORIGINS[name],"exact original bridge identities")
  original=read(HERE/"origin"/name,row["original_sha256"]);derived=read(HERE/name,row["derived_sha256"]);back=derived.decode()
  for edit in reversed(row["edits"]):
   need(set(edit)=={"before","after","count"} and type(edit["count"]) is int and edit["count"]>0 and back.count(edit["after"])==edit["count"],"whole byte-inverse anchor")
   back=back.replace(edit["after"],edit["before"],edit["count"])
  need(back.encode()==original,"entire frozen original bridge source restored")
 audit=module(HERE/"rebinding.py",REBINDING,"exact1247_complete_source_recovery_inverse").check(sys.modules[__name__])
 need(audit["files"]==8 and audit["old_unknown_result_used"] is False and audit["actual_source_completion_admitted"] is False,"all original prepared bridge bytes with no old result credit")
 return d
def expected_contract():
 verify_derivation()
 return dict(schema="heptatorch.exact1247.explicit-source-proof-bridge.v2",parent_directory=PARENT,parent_project_sha256=PROJECT,parent_contract_sha256=CONTRACT,source_sha256=SOURCE,functions=FUNCTIONS,canonical800_source_sha256=CANONICAL,physical_parent_source=str(PARENT_SOURCE),physical_parent_source_sha256=PARENT_SOURCE_SHA,legacy_protocol_sha256=PROTOCOL,legacy_profile_sha256=PROFILE,local_inputs={n:sha(read(HERE/n))for n in LOCAL},only_added_proof_keys=list(ALIASES),added_values_from_fixed_parent_contract="native_qualification_transferred",original_native_execution_performed_preserved=True,all_original_proof_fields_preserved=True,canonical_source_bytes_preserved=True,actual_source_job_id=SOURCE_JOB,actual_source_status=SOURCE_STATUS,previous_unconfirmed_source_job_id="1a2654939e4-10ced-9428",source_rebinding_sha256=sha(read(HERE/"source-rebinding.json")),old_unconfirmed_completion_used=False,actual_source_completion_manifest_sha256=sha(read(HERE/"source-completion.json")),actual_source_report_required=True,fresh_proof_equals_actual_sealed_proof=True,HIA_source_modified=False,native_executed=False,native_qualification_transferred=False,numerical_qualification_transferred=False,full_pytorch_rewrite_complete=False)
def contract():
 actual=json.loads(read(HERE/"source-contract.json"));need(actual==expected_contract(),"entire explicit bridge contract");need(actual["local_inputs"]["completion.py"]==COMPLETION,"fixed actual SOURCE completion verifier");parent_contract();return actual
def local_inputs():
 c=contract();values={HERE/n:read(HERE/n,pin)for n,pin in c["local_inputs"].items()};values[HERE/"source-contract.json"]=read(HERE/"source-contract.json")
 for path,pin in ((RUNTIME/PARENT/"project.py",PROJECT),(RUNTIME/PARENT/"source-contract.json",CONTRACT),(RUNTIME/"rrelu_f32_qualification_v1/source_protocol.py",PROTOCOL),(RUNTIME/"successor_admission/profile.py",PROFILE),(PARENT_SOURCE,PARENT_SOURCE_SHA)):
  values[path]=read(path,pin)
 return values
def completion(values,bind=None):
 c=contract();m=module(HERE/"completion.py",COMPLETION,"exact1247_bridge_actual_completion")
 return m.verify(sys.modules[__name__],values,bind)
def verify_inputs():
 values=local_inputs();completion(values)
 for path,raw in parent().verify_inputs().items():
  path=Path(path);need(path not in values or values[path]==raw,"one complete source identity");values[path]=raw
 need(all(read(path)==raw for path,raw in values.items()),"all complete bridge and parent inputs unchanged");return values
def validate_original(proof,source_contract=None):
 source_contract=parent_contract() if source_contract is None else validate_parent_contract(source_contract)
 need(type(proof) is dict,"complete actual proof dictionary")
 need(proof["status"]=="PASS_SOURCE_ONLY" and proof["source_sha256"]==SOURCE and type(proof["functions"]) is int and proof["functions"]==FUNCTIONS,"actual math source schema and complete census")
 for key in ("whole_actual_to_original800_source_chain_verified","complete_parent_byte_inverse","complete_intermediate_normalization_inverse","numerical_bodies_changed"):
  need(proof[key] is True,"actual complete source proof "+key)
 need(proof["native_execution_performed"] is False,"actual proof explicitly declares no native execution")
 need(proof["canonical800_source_sha256"]==CANONICAL,"actual whole canonical800 identity")
 need(all(key not in proof for key in ALIASES),"no missing-field default or double adaptation")
 return proof
def adapt_proof(proof,source_contract=None):
 source_contract=parent_contract() if source_contract is None else validate_parent_contract(source_contract)
 validate_original(proof,source_contract);prior=json.dumps(proof,sort_keys=True,allow_nan=False);result=dict(proof)
 for key in ALIASES:result[key]=source_contract["native_qualification_transferred"]
 need(set(result)==set(proof)|set(ALIASES) and all(result[k] is proof[k]for k in proof),"preserve every original value; add only the two declared aliases")
 need(json.dumps(proof,sort_keys=True,allow_nan=False)==prior,"original proof is unchanged");return result
def original_proof(proof):
 need(type(proof) is dict and all(proof[key] is False for key in ALIASES),"both explicit aliases are genuinely false")
 original=dict(proof)
 for key in ALIASES:del original[key]
 validate_original(original);need(adapt_proof(original)==proof,"entire proof inverse");return original
def adapt(result):
 need(type(result) is tuple and len(result)==2,"complete actual two-tuple")
 canonical,proof=result;need(type(canonical) is bytes and sha(canonical)==CANONICAL,"physically recovered whole canonical800 bytes")
 return canonical,adapt_proof(proof)
def verify_source(source,bind):
 need(callable(bind),"explicit complete physical source binder");values=local_inputs()
 for path,raw in values.items():need(bind(path,sha(raw))==raw,"complete bridge source capture")
 observed=completion(values,bind)
 need(type(source) is bytes and sha(source)==SOURCE,"entire unchanged fixed1247 HIA")
 need(bind(PARENT_SOURCE,PARENT_SOURCE_SHA)==values[PARENT_SOURCE],"same actual physical parent bound before fresh inverse")
 actual=parent().verify_source(source,bind=bind)
 for path,row in observed["inputs"].items():
  original_path=Path(path);raw=read(original_path,row["sha256"]);need(bind(original_path,row["sha256"])==raw and len(raw)==row["bytes"] and stat.S_IMODE(original_path.stat().st_mode)==row["mode"],"all actual sealed source inputs completely re-read and captured")
 need(type(actual) is tuple and len(actual)==2 and actual[1]==observed["proof"],"fresh full800 proof exactly equals actual SOURCE9794 sealed proof")
 result=adapt(actual)
 need(result[0] is actual[0] and original_proof(result[1])==actual[1],"same canonical byte object and entire original proof")
 for path,raw in values.items():need(read(path)==bind(path,sha(raw))==raw,"all complete bridge and completion inputs unchanged")
 return result
