#!/usr/bin/env python3
"""Compose required-axis inclusive I64 cumprod over the frozen complete1431 source."""
from pathlib import Path
import argparse,hashlib,importlib.util,json,re,stat
HERE=Path(__file__).resolve().parent
CONFIG=json.loads(r'''{"parent_source_sha256":"64fc2b62ff5d0057be6b5718b62fc72faad097876ad5f41fcdd6adb34823034a","parent_project_sha256":"f9cf90bad2d3f9949ec5473da296582210b4fb4d515d952d5487947b8c9e2241","parent_contract_sha256":"bfe5e4b2f974be8b923bc6991b6339a6ee8260c63475da3bd6e52b2eea2e1fc7","parent_functions":1431,"functions":1437,"added":["rankn_i64_cumprod_previous_command","rankn_i64_cumprod_emit_response","rankn_i64_cumprod_lane","rankn_i64_cumprod_fill","rankn_i64_cumprod_tensor","rankn_i64_cumprod_command"],"derivation_sha256":"74ecd996563f71f3ffdf6370ca921295f7a7e0d054b7cd4470636f6685409f78","atoms":{"added/rankn_i64_cumprod_lane.hepta":"381a02ba1acdbad4944692954bcabbb0e179a847da0b864f8794cd7a239d829a","added/rankn_i64_cumprod_fill.hepta":"359703e0a8f063500e91afbefd4b67131dd4d6c4d4514ba21ba6c21ac2abd699","added/rankn_i64_cumprod_tensor.hepta":"e612c997241fd358605ecfc0ce68134345bcb4f038b5926462f829a11cf619f6","added/rankn_i64_cumprod_command.hepta":"127b8fc63dc4d771a61ab84e78aac1103b1c21a987b1f8df05427d0c1a92403f","added/rankn_i64_cumprod_emit_response.hepta":"1579026bfd02c19908bea7779858bab975c21f0a318943e5ced3682b975e1379","before/command.hepta":"f46002b5eade14d86647a6516ddc0f4364e01826443d9a57d9079547f9ae6aaf","added/rankn_i64_cumprod_previous_command.hepta":"42d38cad43b2a08c8ba79702e6ced463a17456bf36132f1d4d690f987a7f6b91","after/command.hepta":"fb6887ef55ad2bd71d45024a02816ec3d598b72836aab44fac57f4e0d6b96791"}}''')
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
 spec=importlib.util.spec_from_file_location("cumprod_exact1431_parent",PARENT_PROJECT)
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
 need(current["rankn_i64_cumprod_previous_command"]==before.replace(b"fn command(",b"fn rankn_i64_cumprod_previous_command(",1),"whole prior dispatcher under exact renamed symbol")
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
 literal156={name:sha(body)for name,body in parent_bodies.items()
  if any(json.loads(v)["value"]==156 for v in re.findall(rb"const\(\)\s*(\{[^\n]*\})",body))}
 need(literal156=={"exha_amd_seed_group_2":"ecf07d856f0b84d4f0c5f006fbd1e723fd5f049631e7211e0954595b4d1634b6"},"exact reviewed non-dispatch numeric seed literal only")
 seed=capture(HERE/"origins/parent156-literal-seed.hepta","ecf07d856f0b84d4f0c5f006fbd1e723fd5f049631e7211e0954595b4d1634b6")
 need(seed==parent_bodies["exha_amd_seed_group_2"]and b"call("not in seed,"complete source-only seed lookup is unchanged and has no protocol reads")
 expected=before.replace(b'{"value":155}',b'{"value":156}',1).replace(b'"rankn_i64_cumsum_command"',b'"rankn_i64_cumprod_command"').replace(b'"rankn_i64_cumsum_previous_command"',b'"rankn_i64_cumprod_previous_command"')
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
 report=dict(schema="heptatorch.rankn-i64-cumprod.source-proof.v1",source_sha256=sha(candidate),source_bytes=len(candidate),functions=1437,
  parent_source_sha256=CONFIG["parent_source_sha256"],parent_functions=1431,changed_parent_functions=["command"],unchanged_parent_functions=1430,
  added_functions=CONFIG["added"],complete_parent_inverse=True,previous_dispatcher_preserved=True,original147_through155_bodies_unchanged=True,
  whole_original1425_inverse_sha256=sha(upstream.recover_parent(original)),opcode=156,actions={"1":"cumprod"},input_dtype=2,rank_limit=64,
  required_signed_dimension=True,inclusive_axis_scan=True,wrapped_I64_multiplication=True,prefix_identity=1,no_zero_short_circuit=True,
  scalar_axes=[0,-1],fresh_canonical_C_output=True,same_output_shape=True,fresh_result_version=0,
  one_result_tensor_without_intermediates=True,no_allocations_after_fill_cache=True,checked_each_source_logical_load=True,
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
