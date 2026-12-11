#!/usr/bin/env python3
"""Explicit migration of two obsolete unknown-opcode fixture literals; no runtime or reference predicates relaxed."""
import ast,hashlib,json,sys,types
from pathlib import Path
HERE=Path(__file__).resolve().parent
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d");ROOT=B/"HeptaTorch"
PARENT=Path("/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tools/current_runtime/logsoftmax_private_nan1257_runtime_qualification_v3")
PARENT_CONTRACT="654daffacf0f8fe4a5c3ea2aea1af5539fb5fdf57cd973894765db61554fafe2"
PARENT_ADAPTER="b575b0a5900bee46ec93f2edbb9add26400e7d9094860b942a9074130086065a"
PARENT_PROFILE="4d8b069fcbb3a27dd14201e6fc6011ec08aedb4c2cdc8115291ba3bb71a564ba"
PARENT_RUN="991a09845da977281d8f5e0ffb7ccd51111a87f290cab8925ef8c4136ce514d1"
SOURCE="7b29179f6f56c95f7cc05a2090e3574ba12f927507cb4f1f9a9afc07871ff51e"
SOURCE_PATH=B/"logsoftmax-private-nan1257-native-v2/source/runtime.hepta"
BUILD="5340b2bbbf9d7c6ce26b6b5b07d7e93ff79da7305129636d8084a329af4a678d"
IMAGE="0c748a2ac78b4d397fc779b8a49e4551640ca057f2108362889b6524bb50da05"
ORIGINAL_NATIVE="11b652b683feef6b6404f41fc1c1247790b2d6ca380dc76f2d812dddec8c895e"
MIGRATED_NATIVE="8a377116b5a63ecf733c8eaa362ec072e50b139cd833691fb915f17678392fd8"
ROUTE_REPORT="e533bcc51ce9f97d535c6a3d06b95750d32eb94db8f576898f2e79747510949a"
ROUTE_AUTHORITY="f8d96880079fd9630e1615978cb701f06974934f914979c8892eb804970afdb3"
ROUTE_CHECKER="44dc1de16c64b943708e8445219365f0ce8554059fa5040c780421967bfee228"
LOCAL=set(["fixture_adapter.py","source_profile.py","custody_reader.py","migrated_native.py","native-derivation.json","run.py","run-derivation.json","source_controls.py","origin/native.py","origin/run.py","origin/source_profile.py","origin/custody_reader.py","origin/source-contract.json","origin/route-checker-v1.py","route-report.json","route-authority.json","route-checker.py","route-checker-derivation.json","README.md"])
sha=lambda raw:hashlib.sha256(raw).hexdigest()
def need(ok,message):
 if not ok:raise ValueError("explicit1257 unknown-suffix migration: "+message)
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def load(path,pin,name,bind):
 raw=bind(Path(path),pin);need(sha(raw)==pin,"entire declared source "+str(path))
 m=types.ModuleType(name);m.__file__=str(path);sys.modules[name]=m
 exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),m.__dict__);return m
def parent_adapter(bind):
 return load(PARENT/"custody_reader.py",PARENT_ADAPTER,"original1257_complete_custody_layer_for_fixture_v4",bind)
def inverse(derived,origin,d):
 need(d["derived_sha256"]==sha(derived)and d["original_sha256"]==sha(origin),"complete inverse endpoints")
 text=derived.decode()
 for e in reversed(d["edits"]):
  need(set(e)=={"old","new","count"}and e["count"]==1 and text.count(e["new"])==1,"one exact inverse anchor")
  text=text.replace(e["new"],e["old"],1)
 need(text.encode()==origin,"whole original file recovered")
def validate_contract(c):
 exact=dict(schema="heptatorch.logsoftmax1257.explicit-unknown-suffix-runtime.v4",
 source_sha256=SOURCE,functions=1257,build_sha256=BUILD,native_sha256=IMAGE,
 parent_runtime_directory=str(PARENT),parent_runtime_contract_sha256=PARENT_CONTRACT,
 parent_runtime_profile_sha256=PARENT_PROFILE,parent_runtime_run_sha256=PARENT_RUN,
 runner_relative=HERE.relative_to(ROOT).as_posix()+"/run.py",
 old_unknown_suffix_literal=125,new_unknown_suffix_literal=65535,fixture_literal_sites=2,
 original_cases=462,original_actual_autograd_cases=243,original_protocol_controls=37,
 original_allocation_recoveries=3,original_native_sessions=465,whole_runtime_timeout_seconds=1800,
 reference_timeout_seconds=300,independent_complete_source_recomputations=2,
 original_reference_modified=False,numerical_predicates_modified=False,rollback_predicates_modified=False,
 source_admission_moved_outside_runtime_deadline=False,source_proof_results_cached=False,cross_profile_input_cache=False,
 native_execution_performed=False,native_qualification_transferred=False,
 old_failed_runtime_preserved=True,publication_scope="SOURCE_ONLY_EXPLICIT_FIXTURE_MIGRATION_NATIVE_PENDING")
 need(type(c)is dict and set(c)==set(exact)|{"local_inputs"},"entire exact contract field set")
 for k,v in exact.items():need(type(c[k])is type(v)and c[k]==v,"exact declared field "+k)
 need(type(c["local_inputs"])is dict and set(c["local_inputs"])==LOCAL,"complete exact local source census")
 for n,pin in c["local_inputs"].items():need(type(pin)is str and len(pin)==64 and all(x in"0123456789abcdef"for x in pin),"whole local pin "+n)
 for n,pin in{"origin/native.py":ORIGINAL_NATIVE,"migrated_native.py":MIGRATED_NATIVE,"origin/run.py":PARENT_RUN,
 "origin/source_profile.py":PARENT_PROFILE,"origin/custody_reader.py":PARENT_ADAPTER,"origin/source-contract.json":PARENT_CONTRACT,
 "route-report.json":ROUTE_REPORT,"route-authority.json":ROUTE_AUTHORITY,"route-checker.py":ROUTE_CHECKER}.items():
  need(c["local_inputs"][n]==pin,"fixed entire original or actual source evidence "+n)
 return c
def route_proof(files,source):
 import re
 need(sha(source)==SOURCE,"entire actually compiled HIA source")
 body={m[1].decode():m[0]for m in re.finditer(rb"^fn (\w+)\(.*?^end\n",source,re.M|re.S)}
 r=json.loads(files["route-report.json"]);a=json.loads(files["route-authority.json"])
 need(sha(files["route-report.json"])==ROUTE_REPORT and sha(files["route-authority.json"])==ROUTE_AUTHORITY
  and sha(files["route-checker.py"])==ROUTE_CHECKER,"all actual routing evidence and producer bytes")
 need(r["status"]=="PASS_CURRENT_ENTRY_AND_FULL_COMMAND_UNKNOWN65535_SOURCE_ONLY"and r["source_sha256"]==SOURCE
  and r["functions"]==len(body)==1257 and r["old_literal"]==125 and r["new_unregistered_literal"]==65535
  and r["expected_error"]==4 and len(r["rows"])==12 and r["native_executed"]is False
  and r["Torch_executed"]is False and r["qualification_transferred"]is False,"complete explicit source-only route")
 for n,row in r["complete_actual_bodies"].items():
  need(row==dict(bytes=len(body[n]),sha256=sha(body[n])),"all whole dispatch and native input bodies "+n)
 need(a["schema"]=="heptatorch.actual-h-terminal-and-output-original-text.v1"and a["job_id"]=="1a26712c1b8-10ced-ace4",
  "one actual corrected FE24 source interpreter operation")
 def unpack(x):
  need(x["isError"]is False and x["structuredContent"]is None and len(x["content"])==1 and x["content"][0]["type"]=="text","original full H object")
  return json.loads(x["content"][0]["text"])
 s,o=unpack(a["terminal"]),unpack(a["output"])
 need(s["job_id"]==o["job_id"]==a["job_id"]and s["state"]=="succeeded"and type(s["exit_code"])is int and s["exit_code"]==0
  and s["output_complete"]is True and s["output_durable"]is True and s["terminal_publication_confirmed"]is True
  and s["timed_out"]is False and s["cancelled"]is False,"real completed source interpreter authority")
 for name in("stdout","stderr"):
  item=o[name];data=bytes.fromhex(item["bytes_hex"])
  need(item["offset"]==0 and item["eof"]is True and item["next_offset"]==item["size"]==len(data)
   and s["log_bytes"][name]["seen"]==s["log_bytes"][name]["stored"]==len(data)
   and s["log_synced"][name]is True and s["log_truncated"][name]is False and s["log_errors"][name]is None,"complete actual stream "+name)
  if name=="stderr":need(data==b"","empty source stderr")
 summary=json.loads(bytes.fromhex(o["stdout"]["bytes_hex"]))
 need(summary==dict(status=r["status"],rows=12,source_sha256=SOURCE,report_sha256=ROUTE_REPORT),"exact complete source report/actual stdout")
 for row in r["rows"]:
  op=row["opcode"]
  need(op in(125,65535,140,141)and row["entry_route"]["target"]=="command","each full entry dispatch path")
  if op==65535:
   need(row["terminal"]==dict(returned=64,error=4,reply={"32":65535,"40":4,"48":0,"56":0}),"original unsupported status4 and empty payload")
   if row["same_frame_reference"]:
    need(row["ordinal"]==1 and["getw",[3,8192]]in row["command_events"],"actual existing FE24 reference table read")
  elif op==125:need(row["terminal"]["target"]=="conv_bias_forward","existing legal convolution routing retained")
  elif op==140:need(row["terminal"]["target"]=="native_softmin_protocol_mode_command","known mode not misclassified")
  else:need(row["terminal"]["target"]=="native_softmin_protocol_targeted_command","known targeted not misclassified")
 return r
def framework(bind,expected=None):
 parent=parent_adapter(bind);old,old_identity=parent.framework(bind,PARENT_CONTRACT)
 raw=parent.capture(bind,HERE/"source-contract.json",expected);c=validate_contract(parent.decode(raw))
 need(enc(c)==raw,"complete canonical contract")
 files={n:parent.capture(bind,HERE/n,pin)for n,pin in c["local_inputs"].items()}
 for n,path,pin in[("origin/native.py",ROOT/"tests/forward_nograd/native.py",ORIGINAL_NATIVE),
 ("origin/run.py",PARENT/"run.py",PARENT_RUN),("origin/source_profile.py",PARENT/"source_profile.py",PARENT_PROFILE),
 ("origin/custody_reader.py",PARENT/"custody_reader.py",PARENT_ADAPTER),("origin/source-contract.json",PARENT/"source-contract.json",PARENT_CONTRACT)]:
  need(files[n]==parent.capture(bind,path,pin),"unchanged entire physical origin "+n)
 inverse(files["migrated_native.py"],files["origin/native.py"],json.loads(files["native-derivation.json"]))
 inverse(files["run.py"],files["origin/run.py"],json.loads(files["run-derivation.json"]))
 inverse(files["route-checker.py"],files["origin/route-checker-v1.py"],json.loads(files["route-checker-derivation.json"]))
 tree_old=ast.parse(files["origin/native.py"]);tree_new=ast.parse(files["migrated_native.py"])
 defs=lambda raw,tree:{n.name:ast.get_source_segment(raw.decode(),n)for n in tree.body if isinstance(n,(ast.FunctionDef,ast.ClassDef))}
 before,after=defs(files["origin/native.py"],tree_old),defs(files["migrated_native.py"],tree_new)
 need(list(before)==list(after)and[n for n in before if before[n]!=after[n]]==["transaction","controls"],
  "only the two named unknown-suffix fixture functions change")
 proof=route_proof(files,parent.capture(bind,SOURCE_PATH,SOURCE))
 identity=dict(old_identity,runtime_source_contract_sha256=sha(raw),runner_relative=c["runner_relative"],runner_sha256=c["local_inputs"]["run.py"])
 fixture=dict(schema="heptatorch.actual1257.explicit-unknown-suffix-identity.v1",runtime_source_contract_sha256=sha(raw),
 original_native_sha256=ORIGINAL_NATIVE,migrated_native_sha256=MIGRATED_NATIVE,
 old_literal=125,new_literal=65535,literal_sites=2,complete_original_native_inverse=True,
 original_case_numeric_metadata_owner_and_budget_predicates_unchanged=True,old_failure_preserved=True,
 route_report_sha256=ROUTE_REPORT,route_authority_sha256=ROUTE_AUTHORITY,actual_native_source_sha256=SOURCE,
 source_only_route_does_not_grant_runtime_qualification=True)
 return c,identity,fixture,parent,files
def recipes(reference,bind,declared):
 c,identity,fixture,parent,files=framework(bind,declared["runtime_source_contract_sha256"])
 need(declared==fixture,"entire fixture identity independently rebound")
 name="explicit1257_original462_unknown65535_native";m=types.ModuleType(name)
 m.__file__=str(HERE/"migrated_native.py");sys.modules[name]=m
 exec(compile(files["migrated_native.py"],m.__file__,"exec",dont_inherit=True,optimize=0),m.__dict__)
 return m.recipes(reference)
