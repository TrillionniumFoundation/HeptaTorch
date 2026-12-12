#!/usr/bin/env python3
"""Compose native optional-dimension I64 product over the exact1419 source."""
from pathlib import Path
import argparse,hashlib,importlib.util,json,re,stat
HERE=Path(__file__).resolve().parent
CONFIG=json.loads(r'''{"parent_source_sha256":"7d7526ee525d9b328f3fa4fcc0bbf0877f626875310438cec4cb48c58e6c5910","parent_project_sha256":"61735d27c195874afc53ae5e6def4fdfc55866f55448775e6fd5022e98a500d9","parent_contract_sha256":"56729644ae598253e8fe5ea7b438c88a91c03e395fc0316d396c13a1ddac184a","parent_functions":1419,"functions":1425,"added":["rankn_i64_prod_previous_command","rankn_i64_prod_emit_response","rankn_i64_prod_cell","rankn_i64_prod_fill","rankn_i64_prod_tensor","rankn_i64_prod_command"],"derivation_sha256":"2819a45d5990707000c5b5f25bac9240cd0b02e3d00a0815a27a7e4c1757452a","atoms":{"before/command.hepta":"38a6cd7ad2d35514442b2fc2c40e05b1ece6a0e6338f6960d51505bb6b137ec2","added/rankn_i64_prod_previous_command.hepta":"3cb98a3657aea28909c48d44b710a63310e828f9e4d74c1ba128e99ace2ea96e","added/rankn_i64_prod_emit_response.hepta":"86c15111cf832b02385136d30583e5d9938127501afadee28901d1683bb832e8","added/rankn_i64_prod_cell.hepta":"c13c1da9a6b7bbeabea95d697ca97098672fe75e8e2e9d14f05948f070f05a39","added/rankn_i64_prod_fill.hepta":"677a9159364440d12cfe51a6ae87deb014e8422617d7a5a9f14485d6058ee936","added/rankn_i64_prod_tensor.hepta":"c6e08438545508df23a729ac23469d02f6d81b7c4b8a6380cff7ab43dc501065","added/rankn_i64_prod_command.hepta":"42a64e041c87a6f18789d137639843b8727694bb300e0e4248118179ad040781","after/command.hepta":"732e2654dcda02a2f30ab6da0142160e7bbf0afdd22db2a2cd12582f236ee118"}}''')
PARENT_PROJECT=HERE.parent/"rankn_i64_argextrema_v2/compose.py"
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
 spec=importlib.util.spec_from_file_location("prod_exact1419_parent",PARENT_PROJECT)
 parent=importlib.util.module_from_spec(spec);spec.loader.exec_module(parent);return parent
def recover_parent(candidate,bind=None):
 a=atoms(bind);tail=b"".join(a["added/"+n+".hepta"]for n in CONFIG["added"])
 need(candidate.endswith(tail),"entire new6 suffix unchanged");stripped=candidate[:-len(tail)]
 before=a["before/command.hepta"];after=a["after/command.hepta"]
 need(stripped.count(after)==1,"one complete new outer dispatcher");parent=stripped.replace(after,before,1)
 need(sha(parent)==CONFIG["parent_source_sha256"],"entire original1419 inverse")
 old,current=functions(parent),functions(candidate)
 need(len(old)==1419 and len(current)==1425,"complete1419/1425 populations")
 need(set(current)-set(old)==set(CONFIG["added"]),"exact6 new functions")
 need([n for n in old if old[n]!=current[n]]==["command"],"all1418 other complete parent bodies unchanged")
 need(current["rankn_i64_prod_previous_command"]==before.replace(b"fn command(",b"fn rankn_i64_prod_previous_command(",1),"whole prior dispatcher under exact renamed symbol")
 return parent
def compose(parent_path=None):
 captured={}
 def capture(path,pin=None):
  path=Path(path).resolve();raw=read(path,pin);need(path not in captured or captured[path]==raw,"one stable whole source");captured[path]=raw;return raw
 capture(Path(__file__));a=atoms(capture);upstream=parent_module(capture);original,parent_proof=upstream.compose()
 need(sha(original)==CONFIG["parent_source_sha256"]and parent_proof["functions"]==1419 and parent_proof["complete_parent_inverse"],"exact complete1419 parent")
 need(upstream.verify_source(original)==parent_proof,"whole original1419 own verifier retained")
 for path,meta in parent_proof["inputs"].items():need(len(capture(path,meta["sha256"]))==meta["bytes"],"all original transitive source inputs")
 if parent_path is not None:need(capture(parent_path,CONFIG["parent_source_sha256"])==original,"supplied complete parent")
 before=a["before/command.hepta"];after=a["after/command.hepta"]
 need(functions(original)["command"]==before and original.count(before)==1,"one original full dispatcher")
 parent_bodies=functions(original)
 literal154={name:sha(body)for name,body in parent_bodies.items()
  if any(json.loads(v)["value"]==154 for v in re.findall(rb"const\(\)\s*(\{[^\n]*\})",body))}
 need(literal154=={"exha_amd_seed_group_2":"ecf07d856f0b84d4f0c5f006fbd1e723fd5f049631e7211e0954595b4d1634b6"},"exact reviewed non-dispatch numeric seed literal only")
 seed=capture(HERE/"origins/parent154-literal-seed.hepta","ecf07d856f0b84d4f0c5f006fbd1e723fd5f049631e7211e0954595b4d1634b6")
 need(seed==parent_bodies["exha_amd_seed_group_2"]and b"call("not in seed,"complete source-only seed lookup is unchanged and has no protocol reads")
 expected=before.replace(b'{"value":153}',b'{"value":154}',1).replace(b'"rankn_i64_arg_command"',b'"rankn_i64_prod_command"').replace(b'"rankn_i64_arg_previous_command"',b'"rankn_i64_prod_previous_command"')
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
 report=dict(schema="heptatorch.rankn-i64-prod.source-proof.v1",source_sha256=sha(candidate),source_bytes=len(candidate),functions=1425,
  parent_source_sha256=CONFIG["parent_source_sha256"],parent_functions=1419,changed_parent_functions=["command"],unchanged_parent_functions=1418,
  added_functions=CONFIG["added"],complete_parent_inverse=True,previous_dispatcher_preserved=True,original147_through153_bodies_unchanged=True,
  whole_original1409_inverse_sha256=sha(upstream.recover_parent(original)),opcode=154,actions={"1":"prod"},input_dtype=2,rank_limit=64,
  optional_signed_dimension=True,flatten_uses_C_logical_order=True,wrapped_I64_multiplication=True,product_identity=1,
  empty_selected_extent_returns_identity=True,no_zero_short_circuit=True,fresh_result_version=0,
  no_dimension_requires_dim0_keep0=True,one_result_tensor_without_intermediates=True,
  native_executed=False,full_upstream_contract_qualified=False,parent_proof=parent_proof,
  inputs={str(path):dict(bytes=len(raw),sha256=sha(raw))for path,raw in captured.items()})
 return candidate,report
def verify_source(candidate):
 expected,report=compose();need(type(candidate)is bytes and candidate==expected,"whole supplied1425 source");return report
def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument("--parent",type=Path);p.add_argument("--candidate",type=Path);p.add_argument("--output",type=Path);a=p.parse_args()
 candidate,report=compose(a.parent)
 if a.candidate:need(read(a.candidate,report["source_sha256"])==candidate,"whole supplied candidate")
 if a.output:
  a.output.mkdir(parents=True,exist_ok=False);(a.output/"aggregate.hepta").write_bytes(candidate)
  (a.output/"source-proof.json").write_text(json.dumps(report,sort_keys=True,indent=2)+"\n")
 print(json.dumps({k:v for k,v in report.items()if k not in("inputs","parent_proof")},sort_keys=True))
if __name__=="__main__":main()
