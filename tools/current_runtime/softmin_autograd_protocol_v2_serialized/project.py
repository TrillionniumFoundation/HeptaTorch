#!/usr/bin/env python3
"""Bounded Softmin request modes and shared-edge gradient references; full1217 inverse."""
import hashlib,importlib.util,json,re,stat,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent;RUNTIME=HERE.parent;ROOT=RUNTIME.parents[1]
PARENT_DIRECTORY="integrated_activation1217_common_inputs_v2"
PARENT_PROJECT="7867c67d06d1d57e087254cdfaca59b6f85b72eeb3e1e720dfb4ec4d6c09b219"
PARENT_CONTRACT="abd85099b8e8a64f6b65a91c7a90de70f5ec0c1f21687d0ada6b5f34efc43ce9"
PARENT="00c1e41e006c12cd4807a5513a0a2e50f0e5030bcf22a095f4ca736c2c11b084"
SOURCE="7c743e8df6d17fcf199548970967e9d0af1bf9a88d0cf5960efb170a9af923d9";FUNCTIONS=1233
LEGACY_SOURCE="ca97b9fc21a28a2e6cf8bd3fe6b53c92f68ba79c5f23ba667bb29f3b6a8137ea"
DERIVATION="265cef2e9c2935a3425a075499bae6bb697f4cb99b767d8fe71117a7ec302229"
NOGRAD="dd9fd4c1116aa0c85079bec610e13fe42d65d0c782dc828fef99f74370ba655f"
CHANGED=set(["command","drop_tensor","graph_reset","history_audit","native_softmin_saved_result_unpack","optimizer_group_inventory","optimizer_state_inventory","owned_adam_group_inventory","owned_adam_state_inventory","public_node","retained_publish_original","scalar_peek_public"])
ADDED=set(["native_softmin_protocol_edge","native_softmin_protocol_mode","native_softmin_protocol_mode_command","native_softmin_protocol_nograd_neg","native_softmin_protocol_nograd_softmax","native_softmin_protocol_public_acquire","native_softmin_protocol_public_audit","native_softmin_protocol_public_count","native_softmin_protocol_reply","native_softmin_protocol_seed_shape","native_softmin_protocol_targeted","native_softmin_protocol_targeted_command","native_softmin_protocol_word","softmin_protocol_previous_command","softmin_protocol_previous_graph_reset","softmin_protocol_previous_history_audit"])
LOCAL=tuple(["README.md","changes/drop_tensor.hepta","changes/graph_reset.hepta","changes/history_audit.hepta","changes/native_softmin_saved_result_unpack.hepta","changes/optimizer_group_inventory.hepta","changes/optimizer_state_inventory.hepta","changes/owned_adam_group_inventory.hepta","changes/owned_adam_state_inventory.hepta","changes/public_node.hepta","changes/retained_publish_original.hepta","changes/scalar_peek_public.hepta","command.hepta","composition-order.json","edge.hepta","file-roles.json","mode.hepta","mode_command.hepta","nograd-derivation.json","nograd_neg.hepta","nograd_softmax.hepta","origin/command.hepta","origin/drop_tensor.hepta","origin/graph_reset.hepta","origin/history_audit.hepta","origin/native_softmin_saved_result_unpack.hepta","origin/nograd_neg.hepta","origin/nograd_softmax.hepta","origin/optimizer_group_inventory.hepta","origin/optimizer_state_inventory.hepta","origin/owned_adam_group_inventory.hepta","origin/owned_adam_state_inventory.hepta","origin/public_node.hepta","origin/retained_publish_original.hepta","origin/scalar_peek_public.hepta","previous/command.hepta","previous/graph_reset.hepta","previous/history_audit.hepta","project.py","protocol-derivation.json","public_acquire.hepta","public_audit.hepta","public_count.hepta","reply.hepta","seal.py","seed_shape.hepta","source_controls.py","source_syntax.py","targeted.hepta","targeted_command.hepta","word.hepta"])
LEGACY_LOCAL=LOCAL
SERIALIZATION_LOCAL=("serialization/original-project.py","serialization/original-source-contract.json","serialization-project-derivation.json","serialization-roles.json","SERIALIZATION.md")
LOCAL=tuple(sorted(set(LEGACY_LOCAL)|set(SERIALIZATION_LOCAL)))
_MODULES={}
def sha(raw):return hashlib.sha256(raw).hexdigest()
def need(ok,message):
 if not ok:raise ValueError("Softmin protocol-v2 source: "+message)
def read(path,expected=None):
 path=Path(path);a=path.lstat()
 need(path.is_absolute() and path.resolve(strict=True)==path and stat.S_ISREG(a.st_mode) and a.st_nlink==1,"canonical whole single-link input")
 raw=path.read_bytes();b=path.lstat();key=lambda s:(s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns)
 need(key(a)==key(b) and len(raw)==a.st_size and (expected is None or sha(raw)==expected),"stable whole input "+str(path));return raw
def once(raw,before,after):
 need(before and before!=after and raw.count(before)==1,"one entire exact replacement");return raw.replace(before,after,1)
def module(path,pin,name):
 raw=read(path,pin);key=(str(path),pin,name)
 if key not in _MODULES:
  spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);sys.modules[name]=m
  exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),m.__dict__);_MODULES[key]=m
 return _MODULES[key]
def base():
 read(RUNTIME/PARENT_DIRECTORY/"source-contract.json",PARENT_CONTRACT)
 return module(RUNTIME/PARENT_DIRECTORY/"project.py",PARENT_PROJECT,"softmin_protocol_v2_fixed_common_parent")
def parent_module():return base()
def component(kind):return base().component(kind)
def prelu_component():return base().prelu_component()
def nan_component():return base().nan_component()
def mish_component():return base().mish_component()
def builder():return base().builder()
def alpha():return base().alpha()
def signatures(rows,watched=None):return base().signatures(rows,watched)
def bodies(raw,aggregate=True):return base().bodies(raw,aggregate)
def functions(raw):return bodies(raw)
def function_count():return FUNCTIONS
def derivation():
 d=json.loads(read(HERE/"protocol-derivation.json",DERIVATION))
 need(d["parent_source_sha256"]==PARENT and d["source_sha256"]==LEGACY_SOURCE and d["functions"]==FUNCTIONS and set(d["changed"])==CHANGED and set(d["added"])==ADDED,"fixed complete protocol derivation")
 for n,row in d["files"].items():
  raw=read(HERE/n,row["sha256"]);need(len(raw)==row["bytes"],"whole local byte length")
 return d
def order():
 row=json.loads(read(HERE/"composition-order.json"))
 need(row=={"schema":"heptatorch.softmin.protocol-v2.complete-composition-order.v1","parent_source_sha256":"00c1e41e006c12cd4807a5513a0a2e50f0e5030bcf22a095f4ca736c2c11b084","source_sha256":"ca97b9fc21a28a2e6cf8bd3fe6b53c92f68ba79c5f23ba667bb29f3b6a8137ea","functions":1233,"changed":["command","drop_tensor","graph_reset","history_audit","native_softmin_saved_result_unpack","optimizer_group_inventory","optimizer_state_inventory","owned_adam_group_inventory","owned_adam_state_inventory","public_node","retained_publish_original","scalar_peek_public"],"suffix_files":["nograd_neg.hepta","nograd_softmax.hepta","mode.hepta","word.hepta","reply.hepta","mode_command.hepta","public_count.hepta","public_acquire.hepta","public_audit.hepta","edge.hepta","seed_shape.hepta","targeted.hepta","targeted_command.hepta","previous/history_audit.hepta","previous/graph_reset.hepta","previous/command.hepta"]},"fixed suffix order")
 return row
def _verify_nograd(parent,files):
 row=json.loads(read(HERE/"nograd-derivation.json",NOGRAD));need(row["parent_source_sha256"]==PARENT,"no-grad original source")
 for name,r in row["files"].items():
  old=read(HERE/"origin"/name,r["original_sha256"]);new=files[name]
  need(parent[r["origin"]]==old and sha(new)==r["derived_sha256"],"entire old mathematical helper")
  transformed=old
  for e in r["edits"]:
   need(e["count"]==1,"one no-grad edit");transformed=once(transformed,e["before"].encode(),e["after"].encode())
  need(transformed==new,"complete no-grad forward transformation")
  inverse=new
  for e in reversed(r["edits"]):inverse=once(inverse,e["after"].encode(),e["before"].encode())
  need(inverse==old,"complete no-grad helper inverse")
def construct(parent):
 need(sha(parent)==PARENT,"fixed entire common1217 parent")
 d=derivation();old=bodies(parent);need(len(old)==1217,"whole parent function count")
 files={n:read(HERE/n,row["sha256"])for n,row in d["files"].items()};_verify_nograd(old,files)
 candidate=parent
 for name,row in d["changed"].items():
  before=files[row["before"]];after=files[row["after"]]
  need(old[name]==before and sha(before)==row["original_sha256"] and sha(after)==row["derived_sha256"],"whole before/after function "+name)
  if row["previous"]:
   previous=files[row["previous"]]
   need(previous.replace(("fn softmin_protocol_previous_"+name+"(").encode(),("fn "+name+"(").encode(),1)==before,"complete previous body alias")
  else:
   forward=before
   for e in row["edits"]:
    need(e["count"]==1,"one exact body edit");forward=once(forward,e["before"].encode(),e["after"].encode())
   need(forward==after,"complete forward body "+name)
   inverse=after
   for e in reversed(row["edits"]):inverse=once(inverse,e["after"].encode(),e["before"].encode())
   need(inverse==before,"complete inverse body "+name)
  candidate=once(candidate,before,after)
 suffix=b"".join(files[n] for n in order()["suffix_files"]);candidate+=suffix
 new=bodies(candidate);need(set(new)==set(old)|ADDED and len(new)==FUNCTIONS and {n for n in old if new[n]!=old[n]}==CHANGED,"all and only declared changes/additions")
 need(sha(candidate)==SOURCE,"entire canonical protocol-v2 source")
 legacy_suffix=b"\n"+b"\n".join(files[n] for n in order()["suffix_files"])
 legacy=candidate[:-len(suffix)]+legacy_suffix
 need(sha(legacy)==LEGACY_SOURCE and len(legacy)-len(candidate)==16,"whole original source restored by exactly16 declared separator LF")
 return candidate
def recover_parent(candidate):
 need(sha(candidate)==SOURCE,"whole protocol-v2 candidate identity");d=derivation()
 files={n:read(HERE/n,row["sha256"])for n,row in d["files"].items()}
 suffix=b"".join(files[n] for n in order()["suffix_files"])
 need(candidate.endswith(suffix),"entire declared native suffix");parent=candidate[:-len(suffix)]
 for name,row in d["changed"].items():parent=once(parent,files[row["after"]],files[row["before"]])
 need(sha(parent)==PARENT and construct(parent)==candidate,"entire common1217 source recovered");return parent
def generic_parse(candidate):
 parsed=builder().parse_source(candidate)
 need(parsed["functions"]==FUNCTIONS and builder().LIMITS["parameters"]==16,"original complete parser limits")
 sigs=signatures(parsed["definitions"]);[alpha().audit(body,sigs,True)for body in parsed["definitions"].values()]
 return parsed
def verify_serialization_framework():
 raw=read(HERE/"project.py");proof=json.loads(read(HERE/"serialization-project-derivation.json"))
 original=read(HERE/"serialization/original-project.py",proof["original_sha256"])
 need(proof["schema"]=="heptatorch.softmin.protocol.strict-serialization-project-inverse.v1" and proof["derived_sha256"]==sha(raw),"complete serialization project identity")
 forward=original
 for e in proof["edits"]:
  a=e["before"].encode();b=e["after"].encode();need(forward.count(a)==e["count"],"exact project edit multiplicity");forward=forward.replace(a,b)
 need(forward==raw,"whole serialization project forward")
 inverse=raw
 for e in reversed(proof["edits"]):
  a=e["after"].encode();b=e["before"].encode();need(inverse.count(a)==e["count"],"exact inverse multiplicity");inverse=inverse.replace(a,b)
 need(inverse==original,"entire original failed framework retained")
 roles=json.loads(read(HERE/"serialization-roles.json"));need(roles=={"legacy_files":list(LEGACY_LOCAL),"serialization_files":list(SERIALIZATION_LOCAL)},"exact old/new local file roles")
 old_contract=json.loads(read(HERE/"serialization/original-source-contract.json","87dcb2f015939befca3b7d772fadcd2779aec06d5d9119e781c4aa4456859fc6"))
 need(old_contract["source_sha256"]==LEGACY_SOURCE,"frozen failed source-contract retained")
 for name,pin in old_contract["local_inputs"].items():
  need(sha(original if name=="project.py" else read(HERE/name))==pin,"every prior complete local source retained")
 return proof

def expected_contract():
 verify_serialization_framework()
 roles=json.loads(read(HERE/"file-roles.json"));need(roles["existing_files"]==["changes/drop_tensor.hepta","changes/graph_reset.hepta","changes/history_audit.hepta","changes/native_softmin_saved_result_unpack.hepta","changes/optimizer_group_inventory.hepta","changes/optimizer_state_inventory.hepta","changes/owned_adam_group_inventory.hepta","changes/owned_adam_state_inventory.hepta","changes/public_node.hepta","changes/retained_publish_original.hepta","changes/scalar_peek_public.hepta","command.hepta","edge.hepta","mode.hepta","mode_command.hepta","nograd-derivation.json","nograd_neg.hepta","nograd_softmax.hepta","origin/command.hepta","origin/drop_tensor.hepta","origin/graph_reset.hepta","origin/history_audit.hepta","origin/native_softmin_saved_result_unpack.hepta","origin/nograd_neg.hepta","origin/nograd_softmax.hepta","origin/optimizer_group_inventory.hepta","origin/optimizer_state_inventory.hepta","origin/owned_adam_group_inventory.hepta","origin/owned_adam_state_inventory.hepta","origin/public_node.hepta","origin/retained_publish_original.hepta","origin/scalar_peek_public.hepta","previous/command.hepta","previous/graph_reset.hepta","previous/history_audit.hepta","public_acquire.hepta","public_audit.hepta","public_count.hepta","reply.hepta","seed_shape.hepta","targeted.hepta","targeted_command.hepta","word.hepta"] and roles["new_files"]==["project.py","seal.py","source_controls.py","source_syntax.py","composition-order.json","file-roles.json","README.md"] and roles["frozen_derivations"]==["protocol-derivation.json"],"all explicitly declared local files")
 return dict(schema="heptatorch.softmin-autograd-protocol-v2-strict-serialization.source-contract.v1",legacy_source_sha256=LEGACY_SOURCE,removed_interfunction_LF=16,all_complete_1233_function_bodies_unchanged=True,parent_directory=PARENT_DIRECTORY,parent_source_sha256=PARENT,parent_project_sha256=PARENT_PROJECT,parent_contract_sha256=PARENT_CONTRACT,source_sha256=SOURCE,candidate_source_sha256=SOURCE,functions=FUNCTIONS,candidate_functions=FUNCTIONS,changed_functions=sorted(CHANGED),added_functions=sorted(ADDED),unchanged_parent_functions=1205,local_inputs={n:sha(read(HERE/n))for n in LOCAL},complete_parent_byte_inverse=True,ordinary_old_public_encodings=[0,1,2],multiple_public_references=dict(high32=1,low32_minimum=2,low32_maximum=4294967295,two_to_one_raw=1,storage_version_saved_extra_owners=0),wire140=dict(operation="F32 Softmin",mode0="no record or history creation, input requires unchanged",mode1="original Softmin"),wire141=dict(output_count=1,target_count=[1,2],target_domain="same canonical SoftmaxBackward edge only",seed_requires_grad=False,result_identity="same seed Tensor object with one acquired public reference per payload entry",leaf_grad_written=False,executes_graph=False,consumes_saved=False,retain_false_supported=True,after_saved_consumption_supported=True,header_value_owns_reference=False),general_targeted_autograd_grad_supported=False,preserved_reference_denominators=dict(main=1576,saved_alias=40,lifecycle=110),known_inherited_last_axis_normalization_difference=True,numerical_bodies_changed=False,native_execution_performed=False,native_qualification_transferred=False)
def contract():
 need(sys.version_info[:2]==(3,12) and __debug__ and not sys.flags.optimize,"unoptimized isolated CPython3.12")
 actual=json.loads(read(HERE/"source-contract.json"));need(actual==expected_contract(),"whole source contract");return actual
def source_sha256():return contract()["source_sha256"]
def verify_inputs(repository=ROOT):
 need(repository==ROOT,"one fixed repository");watched=dict(base().verify_inputs(repository))
 for name,pin in (("project.py",PARENT_PROJECT),("source-contract.json",PARENT_CONTRACT)):
  path=RUNTIME/PARENT_DIRECTORY/name;raw=read(path,pin);need(path not in watched or watched[path]==raw,"one parent identity");watched[path]=raw
 for name,pin in contract()["local_inputs"].items():watched[HERE/name]=read(HERE/name,pin)
 watched[HERE/"source-contract.json"]=read(HERE/"source-contract.json");derivation();order();return watched
def apply_extension(parent):return construct(parent)
def verify_parent(parent,candidate):
 need(sha(parent)==PARENT and sha(candidate)==SOURCE,"whole source identities")
 need(construct(parent)==candidate and recover_parent(candidate)==parent,"whole bidirectional source inverse")
 parsed=generic_parse(candidate)
 return dict(status="PASS_SOURCE_ONLY",source_sha256=SOURCE,parent_source_sha256=PARENT,functions=FUNCTIONS,blocks=parsed["blocks"],changed_functions=sorted(CHANGED),added_functions=sorted(ADDED),complete_parent_byte_inverse=True,native_execution_performed=False)
def project(fixed858):
 parent=base().project(fixed858);return construct(parent)
def verify_complete(fixed858,candidate):
 parent=recover_parent(candidate);inherited=base().verify_complete(fixed858,parent)
 need(inherited["complete_source_inverse_chain_verified"] and inherited["source_sha256"]==PARENT,"whole canonical ancestry")
 proof=verify_parent(parent,candidate);proof.update(parent_source_proof=inherited,complete_source_inverse_chain_verified=True);return proof
def verify_source(candidate,bind):
 watched=verify_inputs()
 for path,raw in watched.items():need(bind(path,sha(raw))==raw,"all actual complete source inputs")
 parent=recover_parent(candidate);original,inherited=base().verify_source(parent,bind)
 need(inherited["whole_actual_to_original800_source_chain_verified"] and inherited["source_sha256"]==PARENT,"whole actual parent to canonical800")
 for path,raw in watched.items():need(read(path)==bind(path,sha(raw))==raw,"every complete input unchanged")
 proof=verify_parent(parent,candidate);proof.update(parent_source_proof=inherited,whole_actual_to_original800_source_chain_verified=True,canonical800_source_sha256=sha(original));return original,proof
