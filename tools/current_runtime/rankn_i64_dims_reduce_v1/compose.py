#!/usr/bin/env python3
"""Compose native I64 dimension-list reductions over the exact unified1396 parent."""
from pathlib import Path
import argparse,hashlib,importlib.util,json,re,stat
HERE=Path(__file__).resolve().parent
CONFIG=json.loads(r'''{"parent_source_sha256":"f5793f3785688d1d87990fc99c348c7cd74560873bdc33502d86bdfc15e88f3b","parent_project_sha256":"7633eba1326ca72233696d996f841873522229ad718550055b7700a6b07dd909","parent_contract_sha256":"43857e1a242a494909d7842109b5db8fb8e1c7ee0f2f8f0aa1e4732a794c16db","functions":1409,"parent_functions":1396,"added":["rankn_i64_dims_previous_command","rankn_i64_dims_emit_response","rankn_i64_dims_axis_bit","rankn_i64_dims_mask","rankn_i64_dims_rank","rankn_i64_dims_extents","rankn_i64_dims_shape","rankn_i64_dims_output_index","rankn_i64_dims_load","rankn_i64_dims_seed_output","rankn_i64_dims_fill","rankn_i64_dims_tensor","rankn_i64_dims_command"],"atoms":{"before/command.hepta":"1f33bf8da7f911d22a8dfdc9f08c5983dcf16bac4c1e7c6730ed92e4f5d7e1a9","after/command.hepta":"4155895ac31919b402c9319137c27f28fd4028caefac106709a1977fe0c2e715","added/rankn_i64_dims_previous_command.hepta":"81d7b2ab4cfbd6625177da069f7987df78e0e0e8398f3088432a7932533269e5","added/rankn_i64_dims_emit_response.hepta":"9dca52a28175e84c1d36289b0af800c4c46873a48388b13835d7d258b1de7c54","added/rankn_i64_dims_axis_bit.hepta":"7380b4e0f93b28f0e09af6d221e1286b9b61797abdee5cf3575253d584afaef3","added/rankn_i64_dims_rank.hepta":"1d1d4d9c59d202b41b5e06e0ecd3775b9dc0444c71cc309fe01e57ddeaca95f6","added/rankn_i64_dims_mask.hepta":"81227266c01da3e15e775c234f7d99a60235ef72399d851c98c47082ffb072af","added/rankn_i64_dims_extents.hepta":"d39315cd5fac7515263a3c32e531379a237a1e2d55c785fb73dc34eb6c22be13","added/rankn_i64_dims_shape.hepta":"780c675a7584acc648031633b7af8a36af83cf6550dbf3c090ad79b393972bb3","added/rankn_i64_dims_output_index.hepta":"4723e2ca7ab7d3f17bf69263e02c4e55ca85c34e0fc6f8accb49e29ef753ba3f","added/rankn_i64_dims_load.hepta":"3aa7558aea1c15842f029bad4ab353c8db9fb34217dc5003aba1468f493d674a","added/rankn_i64_dims_seed_output.hepta":"511a8936984f9c623f95b4f9fa3724d492108683a051640ba50f74fcb3adcb3d","added/rankn_i64_dims_fill.hepta":"9f8d15a7c4a8eac34f2b3c9a175193c5d2019dd59eb8c2e7772b125e7ab58a9d","added/rankn_i64_dims_tensor.hepta":"b735af9f85f573a96d1b927924022ea495736de1a78e8d9c8c7420583ea6bee5","added/rankn_i64_dims_command.hepta":"4e7dfbfba6a7aba17cb085b4713832305a43a639f931530bc32f64cbde936a59"}}''')
PARENT_PROJECT=HERE.parent/"tensor_rankn_unified1396_v2/project.py"
FUNCTION=re.compile(rb"^fn (\w+)\([^\n]*\n[\s\S]*?^end\n",re.M)
def need(value,message):
 if not value:raise ValueError(message)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def read(path,expected=None):
 path=Path(path);a=path.lstat();need(stat.S_ISREG(a.st_mode) and a.st_nlink==1,"regular single-link source: "+str(path))
 raw=path.read_bytes();b=path.lstat();fields=lambda x:(x.st_dev,x.st_ino,x.st_size,x.st_mtime_ns,x.st_ctime_ns,x.st_mode)
 need(fields(a)==fields(b) and len(raw)==a.st_size,"stable whole source: "+str(path))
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
 need({p.name for p in (HERE/"added").iterdir()}=={n+".hepta"for n in CONFIG["added"]},"complete added directory")
 return result
def parent_module(bind=None):
 raw=read(PARENT_PROJECT,CONFIG["parent_project_sha256"])
 contract=PARENT_PROJECT.with_name("source-contract.json")
 read(contract,CONFIG["parent_contract_sha256"])
 if bind is not None:
  need(bind(PARENT_PROJECT,CONFIG["parent_project_sha256"])==raw,"complete parent project binding")
  bind(contract,CONFIG["parent_contract_sha256"])
 spec=importlib.util.spec_from_file_location("dimensions_unified1396_parent",PARENT_PROJECT)
 parent=importlib.util.module_from_spec(spec);spec.loader.exec_module(parent)
 return parent
def recover_parent(candidate,bind=None):
 a=atoms(bind);tail=b"".join(a["added/"+n+".hepta"]for n in CONFIG["added"])
 need(candidate.endswith(tail),"entire new13 suffix unchanged")
 stripped=candidate[:-len(tail)]
 before=a["before/command.hepta"];after=a["after/command.hepta"]
 need(stripped.count(after)==1,"one complete new outer dispatcher")
 parent=stripped.replace(after,before,1)
 need(sha(parent)==CONFIG["parent_source_sha256"],"entire unified1396 inverse")
 old,current=functions(parent),functions(candidate)
 need(len(old)==1396 and len(current)==1409,"complete1396/1409 populations")
 need(set(current)-set(old)==set(CONFIG["added"]),"exact13 new functions")
 need([n for n in old if old[n]!=current[n]]==["command"],"all1395 other complete parent bodies unchanged")
 need(current["rankn_i64_dims_previous_command"]==before.replace(b"fn command(",b"fn rankn_i64_dims_previous_command(",1),"whole prior dispatcher preserved under name")
 return parent
def compose(parent_path=None):
 captured={}
 def capture(path,pin=None):
  path=Path(path);raw=read(path,pin);need(path not in captured or captured[path]==raw,"one stable source input");captured[path]=raw;return raw
 own_atoms=atoms(capture);upstream=parent_module(capture)
 original,parent_proof=upstream.compose()
 need(sha(original)==CONFIG["parent_source_sha256"] and parent_proof["functions"]==1396,"exact full unified1396 parent")
 need(parent_proof["whole_own_inverse"] and parent_proof["whole_external_inverse"] and parent_proof["whole_common1317_inverse"],"all three parent source inverses")
 upstream.verify_source(original,bind=capture)
 if parent_path is not None:need(capture(parent_path,CONFIG["parent_source_sha256"])==original,"supplied whole parent")
 before=own_atoms["before/command.hepta"];after=own_atoms["after/command.hepta"]
 need(original.count(before)==1 and functions(original)["command"]==before,"one old complete dispatcher")
 need(after==before.replace(b'{"value":151}',b'{"value":152}',1).replace(b'"rankn_i64_dim_command"',b'"rankn_i64_dims_command"').replace(b'"rankn_i64_dim_previous_command"',b'"rankn_i64_dims_previous_command"'),"only new opcode and two routes change in outer dispatcher")
 emitter=functions(original)["rankn_i64_dim_emit_response"]
 need(own_atoms["added/rankn_i64_dims_emit_response.hepta"]==emitter.replace(b"fn rankn_i64_dim_emit_response(",b"fn rankn_i64_dims_emit_response(",1).replace(b'{"value":151}',b'{"value":152}',1),"whole response protocol derivation")
 tail=b"".join(own_atoms["added/"+n+".hepta"]for n in CONFIG["added"])
 candidate=original.replace(before,after,1)+tail
 need(recover_parent(candidate)==original,"entire candidate source inverse")
 for path,raw in captured.items():need(read(path,sha(raw))==raw,"all whole transitive inputs unchanged")
 report=dict(schema="heptatorch.rankn-i64-dims-reduce.source-proof.v1",source_sha256=sha(candidate),source_bytes=len(candidate),functions=1409,
  parent_source_sha256=CONFIG["parent_source_sha256"],parent_functions=1396,changed_parent_functions=["command"],unchanged_parent_functions=1395,
  added_functions=CONFIG["added"],complete_parent_inverse=True,previous_dispatcher_preserved=True,original147_through151_bodies_unchanged=True,
  own1347_inverse_sha256=sha(upstream.recover_own(original)),external1396_inverse_sha256=sha(upstream.recover_external(original)),
  common1317_inverse_sha256=sha(upstream.recover_common1317(original)),opcode=152,actions={"1":"sum","3":"amin","4":"amax"},
  input_dtype=2,rank_limit=64,multiple_axes=True,one_result_tensor_without_intermediates=True,native_executed=False,full_upstream_contract_qualified=False,
  parent_proof=parent_proof,inputs={str(path):dict(bytes=len(raw),sha256=sha(raw))for path,raw in captured.items()})
 return candidate,report
def verify_source(candidate):
 expected,report=compose();need(type(candidate)is bytes and candidate==expected,"whole supplied1409 source");return report
def main():
 parser=argparse.ArgumentParser(description=__doc__);parser.add_argument("--parent",type=Path);parser.add_argument("--candidate",type=Path);parser.add_argument("--output",type=Path)
 args=parser.parse_args();candidate,report=compose(args.parent)
 if args.candidate:need(read(args.candidate,report["source_sha256"])==candidate,"whole supplied candidate")
 if args.output:
  args.output.mkdir(parents=True,exist_ok=False)
  (args.output/"aggregate.hepta").write_bytes(candidate)
  (args.output/"source-proof.json").write_text(json.dumps(report,sort_keys=True,indent=2)+"\n")
 print(json.dumps({k:v for k,v in report.items()if k not in("inputs","parent_proof")},sort_keys=True))
if __name__=="__main__":main()
