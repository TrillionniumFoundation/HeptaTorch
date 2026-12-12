#!/usr/bin/env python3
"""Compose paired required-axis I64 cumulative extrema over frozen complete1431."""
from pathlib import Path
import argparse,hashlib,importlib.util,json,re,stat
HERE=Path(__file__).resolve().parent
CONFIG=json.loads(r'''{"parent_source_sha256":"64fc2b62ff5d0057be6b5718b62fc72faad097876ad5f41fcdd6adb34823034a","parent_project_sha256":"f9cf90bad2d3f9949ec5473da296582210b4fb4d515d952d5487947b8c9e2241","parent_contract_sha256":"bfe5e4b2f974be8b923bc6991b6339a6ee8260c63475da3bd6e52b2eea2e1fc7","parent_functions":1431,"functions":1437,"added":["rankn_i64_cumextrema_previous_command","rankn_i64_cumextrema_emit_response","rankn_i64_cumextrema_lane","rankn_i64_cumextrema_fill","rankn_i64_cumextrema_output","rankn_i64_cumextrema_command"],"derivation_sha256":"e24138b3b8a0639c6fb545857c1102af68bb8c3fb38fcb8f8ee2f91543304ec0","atoms":{"before/command.hepta":"f46002b5eade14d86647a6516ddc0f4364e01826443d9a57d9079547f9ae6aaf","after/command.hepta":"edf6a2c77217382e41437ec7e6eac06ee9837d1f3a4dd7af4ad3e74cb0f2eba5","added/rankn_i64_cumextrema_previous_command.hepta":"a4771b2d35aed4c46a4aeb49585b563e2e4649019c2f9615a35be7368c3fa20a","added/rankn_i64_cumextrema_emit_response.hepta":"244691ee933778d2fb6e60bf8a5c31c6ca4286cdc147ed8aa694fa1cea5a0d7d","added/rankn_i64_cumextrema_lane.hepta":"22779317e609036835fefefaab1a08956cdd06d7030942356f86d9d2de05b5f8","added/rankn_i64_cumextrema_fill.hepta":"85468ca13f961ffc7336b959ab485ddc07a0972542ba16dfbc47ada2f50ab839","added/rankn_i64_cumextrema_output.hepta":"0b3cbe16ff65013e9e0b396f33831b1b487685f7f2d6711fb08c357026be7bd0","added/rankn_i64_cumextrema_command.hepta":"745df8eaf904377e4b57cf5f807d72239f30ec65e84ce938be1d17ad4df2df9c"}}''')
PARENT_PROJECT=HERE.parent/"rankn_i64_cumsum_v1/compose.py"
FUNCTION=re.compile(rb"^fn (\w+)\([^\n]*\n[\s\S]*?^end\n",re.M)
def need(value,message):
 if not value:raise ValueError(message)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def read(path,expected=None):
 path=Path(path);a=path.lstat();need(stat.S_ISREG(a.st_mode)and a.st_nlink==1,"regular single-link source: "+str(path))
 raw=path.read_bytes();b=path.lstat();fields=lambda x:(x.st_dev,x.st_ino,x.st_size,x.st_mtime_ns,x.st_ctime_ns,x.st_mode)
 need(fields(a)==fields(b)and len(raw)==a.st_size,"stable whole source: "+str(path))
 need(expected is None or sha(raw)==expected,"source identity: "+str(path));return raw
def functions(raw):
 found=list(FUNCTION.finditer(raw));table={m[1].decode():m[0]for m in found}
 need(len(table)==len(found)==len(re.findall(rb"^fn ",raw,re.M)),"complete distinct function population");return table
def atoms(bind=None):
 result={}
 for name,pin in CONFIG["atoms"].items():
  path=HERE/name;raw=read(path,pin)
  if bind is not None:need(bind(path,pin)==raw,"complete caller binding")
  result[name]=raw
 need({p.name for p in(HERE/"added").iterdir()}=={n+".hepta"for n in CONFIG["added"]},"complete added directory")
 return result
def parent_module(bind=None):
 raw=read(PARENT_PROJECT,CONFIG["parent_project_sha256"]);contract=PARENT_PROJECT.with_name("source-contract.json")
 read(contract,CONFIG["parent_contract_sha256"])
 if bind is not None:
  need(bind(PARENT_PROJECT,CONFIG["parent_project_sha256"])==raw,"whole parent composer binding")
  bind(contract,CONFIG["parent_contract_sha256"])
 spec=importlib.util.spec_from_file_location("cumextrema_exact1431_parent",PARENT_PROJECT)
 parent=importlib.util.module_from_spec(spec);spec.loader.exec_module(parent);return parent
def recover_parent(candidate,bind=None):
 a=atoms(bind);tail=b"".join(a["added/"+n+".hepta"]for n in CONFIG["added"])
 need(candidate.endswith(tail),"entire new6 suffix unchanged");stripped=candidate[:-len(tail)]
 before=a["before/command.hepta"];after=a["after/command.hepta"]
 need(stripped.count(after)==1,"one complete new outer dispatcher");parent=stripped.replace(after,before,1)
 need(sha(parent)==CONFIG["parent_source_sha256"],"entire original1431 inverse")
 old,current=functions(parent),functions(candidate)
 need(len(old)==1431 and len(current)==1437,"complete1431/1437 populations")
 need(set(current)-set(old)==set(CONFIG["added"]),"exact6 new functions")
 need([n for n in old if old[n]!=current[n]]==["command"],"all1430 other complete parent bodies unchanged")
 need(current["rankn_i64_cumextrema_previous_command"]==before.replace(b"fn command(",b"fn rankn_i64_cumextrema_previous_command(",1),"whole prior dispatcher under exact renamed symbol")
 return parent
def compose(parent_path=None):
 captured={}
 def capture(path,pin=None):
  path=Path(path).resolve();raw=read(path,pin);need(path not in captured or captured[path]==raw,"one stable whole source");captured[path]=raw;return raw
 capture(Path(__file__));a=atoms(capture);upstream=parent_module(capture);original,parent_proof=upstream.compose()
 need(sha(original)==CONFIG["parent_source_sha256"]and parent_proof["functions"]==1431 and parent_proof["complete_parent_inverse"],"exact complete1431 parent")
 need(upstream.verify_source(original)==parent_proof,"whole original1431 own verifier retained")
 for path,meta in parent_proof["inputs"].items():need(len(capture(path,meta["sha256"]))==meta["bytes"],"all original transitive source inputs")
 if parent_path is not None:need(capture(parent_path,CONFIG["parent_source_sha256"])==original,"supplied complete parent")
 before=a["before/command.hepta"];after=a["after/command.hepta"]
 need(functions(original)["command"]==before and original.count(before)==1,"one original full dispatcher")
 parent_bodies=functions(original)
 literal157={name:sha(body)for name,body in parent_bodies.items()
  if any(json.loads(v)["value"]==157 for v in re.findall(rb"const\(\)\s*(\{[^\n]*\})",body))}
 need(literal157=={"exha_amd_seed_group_2":"ecf07d856f0b84d4f0c5f006fbd1e723fd5f049631e7211e0954595b4d1634b6"},"exact reviewed non-dispatch numeric seed literal only")
 seed=capture(HERE/"origins/parent157-literal-seed.hepta","ecf07d856f0b84d4f0c5f006fbd1e723fd5f049631e7211e0954595b4d1634b6")
 need(seed==parent_bodies["exha_amd_seed_group_2"]and b"call("not in seed,"complete source-only seed lookup is unchanged and has no protocol reads")
 expected=before.replace(b'{"value":155}',b'{"value":157}',1).replace(b'"rankn_i64_cumsum_command"',b'"rankn_i64_cumextrema_command"').replace(b'"rankn_i64_cumsum_previous_command"',b'"rankn_i64_cumextrema_previous_command"')
 need(after==expected,"only opcode and two dispatcher routes change")
 derivations=json.loads(capture(HERE/"template-derivations.json",CONFIG["derivation_sha256"]))
 for name,d in derivations["files"].items():
  restored=a[name]
  for edit in reversed(d["edits"]):
   after_edit=edit["after"].encode();before_edit=edit["before"].encode()
   need(restored.count(after_edit)==edit.get("count",1),"whole template inverse occurrences")
   restored=restored.replace(after_edit,before_edit)
  template=capture(HERE/d["original_relative_path"],d["original_sha256"])
  need(restored==template,"complete original template inverse: "+name)
 tail=b"".join(a["added/"+n+".hepta"]for n in CONFIG["added"]);candidate=original.replace(before,after,1)+tail
 need(recover_parent(candidate)==original,"whole candidate source inverse")
 for path,raw in captured.items():need(read(path,sha(raw))==raw,"all whole transitive source inputs unchanged")
 report=dict(schema="heptatorch.rankn-i64-cumextrema.source-proof.v1",source_sha256=sha(candidate),source_bytes=len(candidate),functions=1437,
  parent_source_sha256=CONFIG["parent_source_sha256"],parent_functions=1431,changed_parent_functions=["command"],unchanged_parent_functions=1430,
  added_functions=CONFIG["added"],complete_parent_inverse=True,previous_dispatcher_preserved=True,original147_through155_bodies_unchanged=True,
  whole_original1425_inverse_sha256=sha(upstream.recover_parent(original)),opcode=157,actions={"1":"cummax","2":"cummin"},input_dtype=2,rank_limit=64,
  required_signed_dimension=True,inclusive_axis_scan=True,signed_word_comparison="xor2^63 then inclusive unsigned comparison",ties="last selected-axis index",
  scalar_axes=[0,-1],fresh_canonical_C_output=True,same_output_shape=True,fresh_result_version=0,
  result_tensor_count=2,independent_output_Storage_and_Version=True,header_result_has_no_additional_ownership=True,
  no_intermediate_arithmetic_Tensor=True,no_allocations_after_fill_cache=True,checked_each_source_logical_load=True,
  native_executed=False,full_upstream_contract_qualified=False,parent_proof=parent_proof,
  inputs={str(path):dict(bytes=len(raw),sha256=sha(raw))for path,raw in captured.items()})
 return candidate,report
def verify_source(candidate):
 expected,report=compose();need(type(candidate)is bytes and candidate==expected,"whole supplied1437 source");return report
def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument("--parent",type=Path);p.add_argument("--candidate",type=Path);p.add_argument("--output",type=Path);a=p.parse_args()
 candidate,report=compose(a.parent)
 if a.candidate:need(read(a.candidate,report["source_sha256"])==candidate,"whole supplied candidate")
 if a.output:
  a.output.mkdir(parents=True,exist_ok=False);(a.output/"aggregate.hepta").write_bytes(candidate)
  (a.output/"source-proof.json").write_text(json.dumps(report,sort_keys=True,indent=2)+"\n")
 print(json.dumps({k:v for k,v in report.items()if k not in("inputs","parent_proof")},sort_keys=True))
if __name__=="__main__":main()
