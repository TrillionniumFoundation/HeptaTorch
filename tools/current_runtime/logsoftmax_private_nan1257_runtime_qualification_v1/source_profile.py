#!/usr/bin/env python3
"""Exact1257 build and complete source ancestry for the original forward_nograd gate."""
import hashlib, json, os, re, stat, sys, types
from pathlib import Path
HERE=Path(__file__).resolve().parent
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d")
ROOT=B/"HeptaTorch";T=ROOT/"tools/current_runtime"
SOURCE="7b29179f6f56c95f7cc05a2090e3574ba12f927507cb4f1f9a9afc07871ff51e"
PARENT="ec1122ce3e4cc61ab7b28d09bba167f57b6f525a1e75af65c97e95b9c247fb00"
BASE_SOURCE="241f48b003ea97309cb8e7747b834c42099999ad2f6fd95500868a9b13e036e6"
CANONICAL="aab2e736ff0ef4a282ff73fb1a69a95d2ceeea5260bbdada0af5b30cc16dcd3c"
IMAGE="0c748a2ac78b4d397fc779b8a49e4551640ca057f2108362889b6524bb50da05"
BUILD_SHA="5340b2bbbf9d7c6ce26b6b5b07d7e93ff79da7305129636d8084a329af4a678d"
MANIFEST="e6b579a983b29527402bcc7f12f67900ea5f18bac44e92653955e9008d237b6a"
BUILD=B/"logsoftmax-private-nan1257-native-v2/full-native-build"
NAN=T/"logsoftmax_lastdim_nan_words_f32"
NAN_PROJECT="bf0606427089e1771987aa2d59387ff02664efac450b699a349c1d664c177e06"
NAN_CONTRACT="e5b922a1f0b9de28031fb2c65ca05f68fd436507ad6dd74d28869a37793ef4f7"
AUDIT=B/"math1247-published-successor-conflict-audit-v2"
AUDIT_INVERSE="dee554a3a3fcac4fc9a036fd8edd747f3aacb710682c1aa133a9d3173b451b0e"
GIT_INPUTS="f5738817e5051474c51f001e80fc71eacb9a4d130e233acc6ae199fe31408862"
BASE_PATH=B/"softmax-exact-words-draft-v1/source-v2/aggregate.hepta"
BRIDGE=T/"softmax_exact1247_source_protocol_bridge_v2"
BRIDGE_PROJECT="7eef8e432ae04f0907de12a750afe4f16e1859f3f32757ec3007de9d89a6536a"
BRIDGE_CONTRACT="03386b40ba681a7387c1f3cbb2fa8766c79f1ac87b7e3d1199bfd3d7e62baa99"
READER="4e39fabfcdf2975b40f024420163e1af02926e98b17f9de1b95c68353ed95b8b"
BUILDER="9c93f8ff3fcfda8358e51a4c12efb3b0e0962abed9b5a750ca32d5a5568ac14d"
PARTITION="72dfb4337b84d810e28d5fa664198200001783d860a230e027906890e20685d4"
INSPECTOR="71b72260014417db72ffcebd80c86543e257c80d76cdd6c878b41feaa117cf92"
COMPILER="b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f"
LINKER="761a941fd7a2d53eb9b45869fcfc20e970640e9dd11d60f7c61a89812b61d74e"
CHANGED=("back_softmax_group","softmax_forward_group","softmax_group")
ADDED=("native_softmax_backward_eligible_f32","native_softmax_backward_lane_f32",
"native_softmax_backward_log_value_f32","native_softmax_backward_map_f32",
"native_softmax_backward_sum_f32","native_logsoftmax_log_positive",
"native_softmax_sum_lane","native_softmax_sum_avx2")
TEST_PINS={
"tests/forward_nograd/run.py":"9b3966e323ac14ef9941d7005745c2b6ef9d4ff2fe70674060c6bc79689bf8e0",
"tests/forward_nograd/native.py":"11b652b683feef6b6404f41fc1c1247790b2d6ca380dc76f2d812dddec8c895e",
"tests/forward_nograd/cases.py":"e97359274f9385e0e76879762d7c9c099055d90eb34655d4da77c0922e777066",
"tests/forward_nograd/reference.py":"fcc870bfc6267afe25d46bfcbd4db6aa1b9684e675e53e7a3807a86274b723ab"}
sha=lambda b:hashlib.sha256(b).hexdigest()
def encoded(x):return (json.dumps(x,indent=2,sort_keys=True,allow_nan=False)+"\n").encode()
def need(ok,message):
 if not ok:raise ValueError("LogSoftmax1257 runtime admission: "+message)
def read(path,pin=None):
 p=Path(path);a=p.lstat()
 need(p.is_absolute() and p.resolve(strict=True)==p and stat.S_ISREG(a.st_mode) and a.st_nlink==1,"canonical single-link complete input "+str(p))
 raw=p.read_bytes();z=p.lstat();key=lambda q:(q.st_dev,q.st_ino,q.st_mode,q.st_nlink,q.st_size,q.st_mtime_ns,q.st_ctime_ns)
 need(key(a)==key(z) and len(raw)==a.st_size and (pin is None or sha(raw)==pin),"full unchanged bytes "+str(p));return raw
def capture(bind,path,pin=None):
 raw=read(path,pin);need(bind(Path(path),pin)==raw,"caller bound same full bytes "+str(path));return raw
def module(path,pin,name,bind):
 raw=capture(bind,path,pin);m=types.ModuleType(name);m.__file__=str(path);sys.modules[name]=m
 exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),m.__dict__);return m
def unique(pairs):
 out={}
 for k,v in pairs:need(k not in out,"no duplicate JSON key");out[k]=v
 return out
def decode(raw):return json.loads(raw,object_pairs_hook=unique)
def validate_contract_record(c):
 need(set(c)=={"schema","source_sha256","functions","build_directory","build_sha256","native_sha256","canonical800_sha256","original_cases","original_actual_autograd_cases","original_protocol_controls","original_allocation_recoveries","original_native_sessions","original_test_inputs","local_inputs","native_qualification_transferred","native_execution_performed","full_pytorch_rewrite_complete","publication_scope","math_layer_backward_changed_functions"},"every explicit contract field")
 need(set(c["local_inputs"])=={"source_profile.py","run.py","run-derivation.json","origin/run.py","source_controls.py","README.md"} and c["build_directory"]==str(BUILD) and c["native_execution_performed"] is False and c["full_pytorch_rewrite_complete"] is False and c["publication_scope"]=="SOURCE_ONLY_NO_RUNTIME_QUALIFICATION" and c["math_layer_backward_changed_functions"]==["back_softmax_group"],"exact source-only framework census and scope")
 need(c["schema"]=="heptatorch.logsoftmax1257.original-forward-nograd.runtime-source.v1"
      and c["source_sha256"]==SOURCE and type(c["functions"]) is int and c["functions"]==1257
      and c["build_sha256"]==BUILD_SHA and c["native_sha256"]==IMAGE
      and c["canonical800_sha256"]==CANONICAL and c["native_qualification_transferred"] is False
      and c["original_cases"]==462 and c["original_actual_autograd_cases"]==243
      and c["original_protocol_controls"]==37 and c["original_allocation_recoveries"]==3
      and c["original_native_sessions"]==465,"complete runtime source contract domain")
 need(set(c["original_test_inputs"])==set(TEST_PINS) and c["original_test_inputs"]==TEST_PINS,"four complete unchanged original test identities")
 return c
def verify_framework(bind):
 c=validate_contract_record(decode(capture(bind,HERE/"source-contract.json")))
 for name,pin in c["local_inputs"].items():
  p=Path(name);need(not p.is_absolute() and ".." not in p.parts,"relative local role")
  capture(bind,HERE/p,pin)
 for name,pin in TEST_PINS.items():capture(bind,ROOT/name,pin)
 d=decode(capture(bind,HERE/"run-derivation.json"))
 need(d["original_sha256"]==TEST_PINS["tests/forward_nograd/run.py"] and d["derived_sha256"]==c["local_inputs"]["run.py"],"whole original and derived runner identities")
 old=capture(bind,HERE/"origin/run.py",d["original_sha256"]);new=capture(bind,HERE/"run.py",d["derived_sha256"]);back=new.decode()
 for row in reversed(d["edits"]):
  need(set(row)=={"label","old","new","count"} and row["count"]==1 and back.count(row["new"])==1,"unique whole runner inverse")
  back=back.replace(row["new"],row["old"],1)
 need(back.encode()==old==capture(bind,ROOT/"tests/forward_nograd/run.py",d["original_sha256"]),"entire original numerical, reference, controller and pure runner restored")
 return c
def recover_1247(source,bind):
 need(type(source) is bytes and sha(source)==SOURCE,"complete actual1257 source, never an inherited image")
 c=decode(capture(bind,NAN/"source-contract.json",NAN_CONTRACT))
 for name,pin in c["source_files"].items():capture(bind,NAN/name,pin)
 nan=module(NAN/"project.py",NAN_PROJECT,"logsoftmax1257_frozen_private_source",bind)
 parent=nan.recover_parent(source)
 need(sha(parent)==PARENT and len(nan.bodies(parent))==1255,"exact whole1255 inverse")
 inverse=decode(capture(bind,AUDIT/"whole-function-inverse.json",AUDIT_INVERSE))
 need(inverse["draft_sha256"]==PARENT and inverse["restored_sha256"]==BASE_SOURCE
      and [x["function"]for x in inverse["changed"]]==list(CHANGED)
      and tuple(x["function"]for x in inverse["added"])==ADDED,"fixed complete three-body/eight-helper source inverse")
 entries=decode(capture(bind,AUDIT/"git-inputs-manifest.json",GIT_INPUTS));gits={}
 for row in entries:
  need(row["commit"]=="5cc5965a0d7eac9a9a690da59a33034c14555239" and row["repository_path"] not in gits,"exact immutable Git provenance")
  raw=capture(bind,Path(row["path"]),row["sha256"])
  need(len(raw)==row["bytes"] and stat.S_IMODE(Path(row["path"]).stat().st_mode)==row["mode"]
       and hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()==row["git_blob_sha1"]==row["git_source_blob"],"entire original Git object bytes and mode")
  gits[row["repository_path"]]=raw
 original=capture(bind,BASE_PATH,BASE_SOURCE);before=nan.bodies(original);after=nan.bodies(parent)
 need(len(before)==1247 and list(after)==list(before)+list(ADDED),"complete parent1247 function order")
 suffix=b"".join(after[n]for n in ADDED)
 need(len(suffix)==inverse["suffix_bytes"]==12988 and sha(suffix)==inverse["suffix_sha256"] and parent.endswith(suffix),"complete exact added suffix")
 for row in inverse["added"]:
  need(after[row["function"]]==gits[row["repository_path"]] and sha(after[row["function"]])==row["sha256"],"added body equals whole immutable source")
 restored=parent[:-len(suffix)]
 for row in reversed(inverse["changed"]):
  name=row["function"];old=before[name];new=after[name]
  need(len(old)==row["before_bytes"] and sha(old)==row["before_sha256"] and len(new)==row["after_bytes"] and sha(new)==row["after_sha256"]
       and restored.count(new)==1,"whole changed function identity and unique inverse")
  restored=restored.replace(new,old,1)
 need(restored==original and sha(restored)==BASE_SOURCE,"every original1247 byte recovered")
 forward=restored
 for row in inverse["changed"]:
  name=row["function"];need(forward.count(before[name])==1,"whole forward body")
  forward=forward.replace(before[name],after[name],1)
 need(forward+suffix==parent and nan.construct(parent)==source,"entire roundtrip for both new source layers")
 need({n for n in before if before[n]!=after[n]}==set(CHANGED),"all1244 other parent bodies unchanged")
 return restored,dict(parent1255_sha256=PARENT,restored1247_sha256=BASE_SOURCE,
  changed_parent1247_functions=list(CHANGED),added_parent1247_functions=list(ADDED),
  original1244_functions_unchanged=True,whole1257_to1255_inverse_exact=True,
  whole1255_to1247_inverse_exact=True,whole_round_trip_exact=True,git_commit="5cc5965a0d7eac9a9a690da59a33034c14555239")
def verify_source(source,bind):
 verify_framework(bind)
 restored,local=recover_1247(source,bind)
 capture(bind,BRIDGE/"source-contract.json",BRIDGE_CONTRACT)
 bridge=module(BRIDGE/"project.py",BRIDGE_PROJECT,"logsoftmax1257_frozen_complete1247_bridge",bind)
 canonical,proof=bridge.verify_source(restored,bind)
 need(type(canonical) is bytes and sha(canonical)==CANONICAL
      and proof["source_sha256"]==BASE_SOURCE and proof["functions"]==1247
      and proof["whole_actual_to_original800_source_chain_verified"] is True
      and proof["numerical_qualification_transferred"] is False
      and proof["native_qualification_transferred"] is False,"actual original full800 ancestry without inherited numerical credit")
 return canonical,dict(schema="heptatorch.logsoftmax1257.complete-runtime-source-inverse.v1",
  source_sha256=SOURCE,functions=1257,canonical800_source_sha256=CANONICAL,
  whole_actual_to_original800_source_chain_verified=True,local_inverse=local,
  full1247_ancestor_proof=proof,numerical_qualification_transferred=False,
  native_qualification_transferred=False,native_execution_performed=False,
  math_layer_backward_changed_functions=["back_softmax_group"],
  original_numeric_test_inputs_unchanged=True,full_pytorch_rewrite_complete=False)
def validate_build_record(built):
 need(built["schema"]=="heptatorch.complete-runtime-build.v1" and built["status"]=="PASS_NATIVE_BUILD_ONLY"
      and built["source_sha256"]==SOURCE and built["native_sha256"]==IMAGE
      and built["manifest_sha256"]==MANIFEST and built["functions"]==1257
      and built["compiler_sha256"]==COMPILER and built["linker_sha256"]==LINKER
      and built["stack_inspector_sha256"]==INSPECTOR,"complete actual build identities")
 need(len(built["units"])==25 and len(built["processes"])==26
      and built["objects_reused"] is False and built["all_inputs_unchanged"] is True
      and built["runtime_qualified"] is False and built["full_pytorch_rewrite_complete"] is False
      and built["historical_runtime_executed"] is False and built["result_executable_executed"] is False
      and built["torch_executed"] is False and built["link_exit"]==0,"actual fresh build scope and counts")
 for p in built["processes"]:
  need(p["started"] is True and p["exit_code"]==0 and p["stdout_EOF"] is True and p["stderr_EOF"] is True
       and p["stderr_bytes"]==0 and p["stderr_sha256"]==sha(b"")
       and not p.get("timed_out") and not p.get("forced_cleanup") and not p.get("execution_error")
       and not p.get("error") and not p.get("cleanup_errors") and not p.get("running_descendants_after_cleanup"),"every actual original native tool succeeded with complete EOF")
 return built
def admit(repository,directory,expected,inputs):
 need(Path(repository)==ROOT and Path(directory).resolve(strict=True)==BUILD and expected==BUILD_SHA,"one explicit actual1257 build, no default or other image")
 bind=inputs.bind;verify_framework(bind)
 capture(bind,T/"build.py",BUILDER);capture(bind,T/"partition.py",PARTITION)
 capture(bind,ROOT/"tools/stack_budget/inspect_stack.py",INSPECTOR)
 reader=module(T/"unified_cpu/qualify.py",READER,"logsoftmax1257_original_complete_build_reader",bind)
 receipt=capture(bind,BUILD/"build.json",BUILD_SHA);expected_record=validate_build_record(decode(receipt))
 built,physical=reader.admit_build(ROOT,BUILD)
 need(built==expected_record,"unchanged original generic build reader returns entire actual receipt")
 for path,raw in physical.items():need(capture(bind,Path(path),sha(raw))==raw,"every original build-reader physical input")
 for path,row in built["inputs"].items():
  raw=capture(bind,Path(path),row["sha256"]);need(len(raw)==row["bytes"],"every producer input full length")
 source=capture(bind,BUILD/"runtime.hepta",SOURCE)
 canonical,proof=verify_source(source,bind)
 inputs.candidate_source_inverse=proof
 return built,canonical,proof
