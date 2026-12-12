#!/usr/bin/env python3
"""Compose native optional-dimension I64 argmin/argmax over the exact1409 source."""
from pathlib import Path
import argparse,hashlib,importlib.util,json,re,stat
HERE=Path(__file__).resolve().parent
CONFIG=json.loads(r'''{"parent_source_sha256":"5c43e415e0a83df16c35dadba1f205bb2417db9fdd47d5a9db3d1eda44d73642","parent_project_sha256":"64e5c9223f34ee38c0caeaafd6bed65cdb3e085fd99d34db713d9a292d56400f","parent_contract_sha256":"c625fb21937ca9f647837403b348f6bb80f88260e47f231859b1c8e827dbd590","parent_functions":1409,"functions":1419,"added":["rankn_i64_arg_previous_command","rankn_i64_arg_emit_response","rankn_i64_arg_axis","rankn_i64_arg_mask","rankn_i64_arg_extent","rankn_i64_arg_inner","rankn_i64_arg_cell","rankn_i64_arg_fill","rankn_i64_arg_tensor","rankn_i64_arg_command"],"derivation_sha256":"1d0a04fb34454f5e987d17b3223ca46ff693fa58c5a30d9a1ad44df59d0a6a63","atoms":{"before/command.hepta":"4155895ac31919b402c9319137c27f28fd4028caefac106709a1977fe0c2e715","after/command.hepta":"38a6cd7ad2d35514442b2fc2c40e05b1ece6a0e6338f6960d51505bb6b137ec2","added/rankn_i64_arg_previous_command.hepta":"2a9ba7f21a0400429676a6a3f4fd4a10d919d1f29706fc16676aeac9deba8584","added/rankn_i64_arg_emit_response.hepta":"f02474a14020de39c2cf0be255615f5c9ed3c88fc7a6cf5a9c949fda180458ec","added/rankn_i64_arg_axis.hepta":"ebd9a681b7414ab0b530fd32a8acbb603e60bd30cce1191b8a66c85aa178ee74","added/rankn_i64_arg_mask.hepta":"715bb39c88fe920695fa24084c0a650b5fafe46ab50efc1b4718dea21b9b9e9d","added/rankn_i64_arg_extent.hepta":"8438886db0d14d938244d6ecc2cffd3215510f5fbd58cc73a3b384a1799fd218","added/rankn_i64_arg_inner.hepta":"ead661c61a93b3573f1f4099a6e99b3ebcbd933f6e76d3900576aa8757de7254","added/rankn_i64_arg_cell.hepta":"bd831b72cc6a55387d2eb15e6a55181a75c21b02ad4a6bf2962072458c73a712","added/rankn_i64_arg_fill.hepta":"d0ea1cf39a8e3be09f51c1327e2d2638faf86432d5ff6106f190e81bee1660c7","added/rankn_i64_arg_tensor.hepta":"a46b734c5e997e768ac431ca6d4f71f0fd442a31d42f8d110935ce2d7138492e","added/rankn_i64_arg_command.hepta":"a59c2fcb339235ee1b654c970902995ac6ffad262654406147ed49abd3cd1ed3"}}''')
PARENT_PROJECT=HERE.parent/"rankn_i64_dims_reduce_v1/compose.py"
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
 spec=importlib.util.spec_from_file_location("argextrema_exact1409_parent",PARENT_PROJECT)
 parent=importlib.util.module_from_spec(spec);spec.loader.exec_module(parent);return parent
def recover_parent(candidate,bind=None):
 a=atoms(bind);tail=b"".join(a["added/"+n+".hepta"]for n in CONFIG["added"])
 need(candidate.endswith(tail),"entire new10 suffix unchanged");stripped=candidate[:-len(tail)]
 before=a["before/command.hepta"];after=a["after/command.hepta"]
 need(stripped.count(after)==1,"one complete new outer dispatcher");parent=stripped.replace(after,before,1)
 need(sha(parent)==CONFIG["parent_source_sha256"],"entire original1409 inverse")
 old,current=functions(parent),functions(candidate)
 need(len(old)==1409 and len(current)==1419,"complete1409/1419 populations")
 need(set(current)-set(old)==set(CONFIG["added"]),"exact10 new functions")
 need([n for n in old if old[n]!=current[n]]==["command"],"all1408 other complete parent bodies unchanged")
 need(current["rankn_i64_arg_previous_command"]==before.replace(b"fn command(",b"fn rankn_i64_arg_previous_command(",1),"whole prior dispatcher under exact renamed symbol")
 return parent
def compose(parent_path=None):
 captured={}
 def capture(path,pin=None):
  path=Path(path).resolve();raw=read(path,pin);need(path not in captured or captured[path]==raw,"one stable whole source");captured[path]=raw;return raw
 capture(Path(__file__));a=atoms(capture);upstream=parent_module(capture);original,parent_proof=upstream.compose()
 need(sha(original)==CONFIG["parent_source_sha256"]and parent_proof["functions"]==1409 and parent_proof["complete_parent_inverse"],"exact complete1409 parent")
 need(upstream.verify_source(original)==parent_proof,"whole original1409 own verifier retained")
 for path,meta in parent_proof["inputs"].items():need(len(capture(path,meta["sha256"]))==meta["bytes"],"all original transitive source inputs")
 if parent_path is not None:need(capture(parent_path,CONFIG["parent_source_sha256"])==original,"supplied complete parent")
 before=a["before/command.hepta"];after=a["after/command.hepta"]
 need(functions(original)["command"]==before and original.count(before)==1,"one original full dispatcher")
 parent_bodies=functions(original)
 literal153={name:sha(body)for name,body in parent_bodies.items()
  if any(json.loads(v)["value"]==153 for v in re.findall(rb"const\(\)\s*(\{[^\n]*\})",body))}
 need(literal153=={"exha_amd_seed_group_2":"ecf07d856f0b84d4f0c5f006fbd1e723fd5f049631e7211e0954595b4d1634b6"},"exact reviewed non-dispatch numeric seed literal only")
 seed=capture(HERE/"origins/parent153-literal-seed.hepta","ecf07d856f0b84d4f0c5f006fbd1e723fd5f049631e7211e0954595b4d1634b6")
 need(seed==parent_bodies["exha_amd_seed_group_2"]and b"call("not in seed,"complete source-only seed lookup is unchanged and has no protocol reads")
 expected=before.replace(b'{"value":152}',b'{"value":153}',1).replace(b'"rankn_i64_dims_command"',b'"rankn_i64_arg_command"').replace(b'"rankn_i64_dims_previous_command"',b'"rankn_i64_arg_previous_command"')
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
 report=dict(schema="heptatorch.rankn-i64-argextrema.source-proof.v1",source_sha256=sha(candidate),source_bytes=len(candidate),functions=1419,
  parent_source_sha256=CONFIG["parent_source_sha256"],parent_functions=1409,changed_parent_functions=["command"],unchanged_parent_functions=1408,
  added_functions=CONFIG["added"],complete_parent_inverse=True,previous_dispatcher_preserved=True,original147_through152_bodies_unchanged=True,
  whole_unified1396_inverse_sha256=sha(upstream.recover_parent(original)),opcode=153,actions={"1":"argmin","2":"argmax"},input_dtype=2,rank_limit=64,
  optional_signed_dimension=True,flatten_uses_C_logical_order=True,first_tie_index_preserved=True,one_result_tensor_without_intermediates=True,
  native_executed=False,full_upstream_contract_qualified=False,parent_proof=parent_proof,
  inputs={str(path):dict(bytes=len(raw),sha256=sha(raw))for path,raw in captured.items()})
 return candidate,report
def verify_source(candidate):
 expected,report=compose();need(type(candidate)is bytes and candidate==expected,"whole supplied1419 source");return report
def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument("--parent",type=Path);p.add_argument("--candidate",type=Path);p.add_argument("--output",type=Path);a=p.parse_args()
 candidate,report=compose(a.parent)
 if a.candidate:need(read(a.candidate,report["source_sha256"])==candidate,"whole supplied candidate")
 if a.output:
  a.output.mkdir(parents=True,exist_ok=False);(a.output/"aggregate.hepta").write_bytes(candidate)
  (a.output/"source-proof.json").write_text(json.dumps(report,sort_keys=True,indent=2)+"\n")
 print(json.dumps({k:v for k,v in report.items()if k not in("inputs","parent_proof")},sort_keys=True))
if __name__=="__main__":main()
