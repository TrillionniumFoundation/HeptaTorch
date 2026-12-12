#!/usr/bin/env python3
"""Compose required-axis inclusive I64 cumsum over the frozen complete1425 source."""
from pathlib import Path
import argparse,hashlib,importlib.util,json,re,stat
HERE=Path(__file__).resolve().parent
CONFIG=json.loads(r'''{"parent_source_sha256":"16ac9c87bd63ff7e464b0b56a10d455fa241e8cb5c49cc2ee012d935cf490661","parent_project_sha256":"de3276324cfd7246b30ea9cf00a843be511abfb68ab5b3e7f3220a30bbe9aadf","parent_contract_sha256":"4313bce6f34eb83bf908de433273c97c559c165ad682b506168509892bdb1974","parent_functions":1425,"functions":1431,"added":["rankn_i64_cumsum_previous_command","rankn_i64_cumsum_emit_response","rankn_i64_cumsum_lane","rankn_i64_cumsum_fill","rankn_i64_cumsum_tensor","rankn_i64_cumsum_command"],"derivation_sha256":"9f67aa656bc444800d52d6932862b2970c5fd0654dc26b77dce9672c1c153347","atoms":{"before/command.hepta":"732e2654dcda02a2f30ab6da0142160e7bbf0afdd22db2a2cd12582f236ee118","added/rankn_i64_cumsum_previous_command.hepta":"0cdfef665638939f9c8ede24e9b9642bc200861975bbc5b11ac23a64659a3dd9","after/command.hepta":"f46002b5eade14d86647a6516ddc0f4364e01826443d9a57d9079547f9ae6aaf","added/rankn_i64_cumsum_emit_response.hepta":"3b4d21d5c81bbeecb5c67b2f151ff93a2af23ce037812f37da70611384dfffdd","added/rankn_i64_cumsum_command.hepta":"f90732e0ba21ef4c2748863029f7af6d94880c2dc1a7c4d0f3a4d85d4af6df1f","added/rankn_i64_cumsum_lane.hepta":"1568524ddcc53b9ddf12da3af2fe20e0ef0a5754da48876e6985eb0c6fa28557","added/rankn_i64_cumsum_fill.hepta":"4efec48a30547604e61de44ef328d1013e41cea2e206b3f7b6058b1efd6416e7","added/rankn_i64_cumsum_tensor.hepta":"3fa8a9cb50d149c4f938ec86793fae756716f47e09365872f5974230dc0b36bf"}}''')
PARENT_PROJECT=HERE.parent/"rankn_i64_prod_v1/compose.py"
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
 spec=importlib.util.spec_from_file_location("cumsum_exact1425_parent",PARENT_PROJECT)
 parent=importlib.util.module_from_spec(spec);spec.loader.exec_module(parent);return parent
def recover_parent(candidate,bind=None):
 a=atoms(bind);tail=b"".join(a["added/"+n+".hepta"]for n in CONFIG["added"])
 need(candidate.endswith(tail),"entire new6 suffix unchanged");stripped=candidate[:-len(tail)]
 before=a["before/command.hepta"];after=a["after/command.hepta"]
 need(stripped.count(after)==1,"one complete new outer dispatcher");parent=stripped.replace(after,before,1)
 need(sha(parent)==CONFIG["parent_source_sha256"],"entire original1425 inverse")
 old,current=functions(parent),functions(candidate)
 need(len(old)==1425 and len(current)==1431,"complete1425/1431 populations")
 need(set(current)-set(old)==set(CONFIG["added"]),"exact6 new functions")
 need([n for n in old if old[n]!=current[n]]==["command"],"all1424 other complete parent bodies unchanged")
 need(current["rankn_i64_cumsum_previous_command"]==before.replace(b"fn command(",b"fn rankn_i64_cumsum_previous_command(",1),"whole prior dispatcher under exact renamed symbol")
 return parent
def compose(parent_path=None):
 captured={}
 def capture(path,pin=None):
  path=Path(path).resolve();raw=read(path,pin);need(path not in captured or captured[path]==raw,"one stable whole source");captured[path]=raw;return raw
 capture(Path(__file__));a=atoms(capture);upstream=parent_module(capture);original,parent_proof=upstream.compose()
 need(sha(original)==CONFIG["parent_source_sha256"]and parent_proof["functions"]==1425 and parent_proof["complete_parent_inverse"],"exact complete1425 parent")
 need(upstream.verify_source(original)==parent_proof,"whole original1425 own verifier retained")
 for path,meta in parent_proof["inputs"].items():need(len(capture(path,meta["sha256"]))==meta["bytes"],"all original transitive source inputs")
 if parent_path is not None:need(capture(parent_path,CONFIG["parent_source_sha256"])==original,"supplied complete parent")
 before=a["before/command.hepta"];after=a["after/command.hepta"]
 need(functions(original)["command"]==before and original.count(before)==1,"one original full dispatcher")
 parent_bodies=functions(original)
 literal155={name:sha(body)for name,body in parent_bodies.items()
  if any(json.loads(v)["value"]==155 for v in re.findall(rb"const\(\)\s*(\{[^\n]*\})",body))}
 need(literal155=={"exha_amd_seed_group_2":"ecf07d856f0b84d4f0c5f006fbd1e723fd5f049631e7211e0954595b4d1634b6"},"exact reviewed non-dispatch numeric seed literal only")
 seed=capture(HERE/"origins/parent155-literal-seed.hepta","ecf07d856f0b84d4f0c5f006fbd1e723fd5f049631e7211e0954595b4d1634b6")
 need(seed==parent_bodies["exha_amd_seed_group_2"]and b"call("not in seed,"complete source-only seed lookup is unchanged and has no protocol reads")
 expected=before.replace(b'{"value":154}',b'{"value":155}',1).replace(b'"rankn_i64_prod_command"',b'"rankn_i64_cumsum_command"').replace(b'"rankn_i64_prod_previous_command"',b'"rankn_i64_cumsum_previous_command"')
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
 report=dict(schema="heptatorch.rankn-i64-cumsum.source-proof.v1",source_sha256=sha(candidate),source_bytes=len(candidate),functions=1431,
  parent_source_sha256=CONFIG["parent_source_sha256"],parent_functions=1425,changed_parent_functions=["command"],unchanged_parent_functions=1424,
  added_functions=CONFIG["added"],complete_parent_inverse=True,previous_dispatcher_preserved=True,original147_through154_bodies_unchanged=True,
  whole_original1419_inverse_sha256=sha(upstream.recover_parent(original)),opcode=155,actions={"1":"cumsum"},input_dtype=2,rank_limit=64,
  required_signed_dimension=True,inclusive_axis_scan=True,wrapped_I64_addition=True,prefix_identity=0,
  scalar_axes=[0,-1],fresh_canonical_C_output=True,same_output_shape=True,fresh_result_version=0,
  one_result_tensor_without_intermediates=True,no_allocations_after_fill_cache=True,checked_each_source_logical_load=True,
  native_executed=False,full_upstream_contract_qualified=False,parent_proof=parent_proof,
  inputs={str(path):dict(bytes=len(raw),sha256=sha(raw))for path,raw in captured.items()})
 return candidate,report
def verify_source(candidate):
 expected,report=compose();need(type(candidate)is bytes and candidate==expected,"whole supplied1431 source");return report
def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument("--parent",type=Path);p.add_argument("--candidate",type=Path);p.add_argument("--output",type=Path);a=p.parse_args()
 candidate,report=compose(a.parent)
 if a.candidate:need(read(a.candidate,report["source_sha256"])==candidate,"whole supplied candidate")
 if a.output:
  a.output.mkdir(parents=True,exist_ok=False);(a.output/"aggregate.hepta").write_bytes(candidate)
  (a.output/"source-proof.json").write_text(json.dumps(report,sort_keys=True,indent=2)+"\n")
 print(json.dumps({k:v for k,v in report.items()if k not in("inputs","parent_proof")},sort_keys=True))
if __name__=="__main__":main()
