#!/usr/bin/env python3
"""Create-only installation and complete1409 byte inverse for singleton-copy draft."""
from pathlib import Path
import hashlib,importlib.util,json,re,stat,sys,time,traceback
P=Path("/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/rankn152-singleton-copy-source-payload-v1.json")
EXPECTED="8c871a9a2227289f6d29d64005447b43bdffa7b1a854847d2d02d61df3f8b642"
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d")
T=B/"HeptaTorch/tools/current_runtime"
def sha(b):return hashlib.sha256(b).hexdigest()
def need(v,m):
 if not v:raise AssertionError(m)
def read(p,pin=None):
 p=Path(p);a=p.lstat();need(stat.S_ISREG(a.st_mode) and a.st_nlink==1,"single-link complete input")
 b=p.read_bytes();z=p.lstat()
 fields=lambda t:(t.st_dev,t.st_ino,t.st_size,t.st_mtime_ns,t.st_ctime_ns,t.st_mode)
 need(fields(a)==fields(z) and len(b)==a.st_size and(pin is None or sha(b)==pin),"whole immutable input "+str(p));return b
def js(v):return(json.dumps(v,indent=2,sort_keys=True,allow_nan=False)+"\n").encode()
def write(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b)
 need(p.read_bytes()==b,"whole create-only output")
def module(path,name,pin):
 raw=read(path,pin);m=type(sys)(name);m.__file__=str(path);sys.modules[name]=m
 exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),m.__dict__);return m
def local_ssa(body):
 text=body.decode();function=re.match(r"fn (\w+)\((.*?)\).*?entry\((\w+)\)",text)
 blocks={};names=set()
 for name,args in re.findall(r"^block (\w+)\(([^\n]*)\)$",text,re.M):
  need(name not in blocks,"unique block");params=[x.split(":")for x in args.split(",")]if args else []
  need(len(params)<=16,"original parameter bound")
  for n,t in params:need(n not in names,"whole function SSA variable "+n);names.add(n)
  blocks[name]=params
 need(function[3]in blocks and function[2]==",".join(n+":"+t for n,t in blocks[function[3]]),"entry signature")
 for name in re.findall(r"^  (\w+):\w+ = ",text,re.M):
  need(name not in names,"whole function SSA result "+name);names.add(name)
 for target,args in re.findall(r"(?:jump |(?<!\w))([A-Za-z_]\w*)\(([^\n()]*)\)",text):
  if target not in blocks:continue
  operands=args.split(",")if args else []
  need(len(operands)==len(blocks[target]),"block edge arity")
 return dict(blocks=len(blocks),unique_values=len(names))
def main():
 started=time.monotonic();raw=read(P,EXPECTED);payload=json.loads(raw);Q=Path(payload["directory"]);O=Path(payload["output"]).with_name("source-v2")
 need(Q.is_dir() and not O.exists(),"existing exact six-file draft and fresh preparation output")
 expected_files={row["name"]for row in payload["files"]}
 need({str(x.relative_to(Q))for x in Q.rglob("*")if x.is_file()}==expected_files,"exact first preparation installed census")
 O.mkdir(parents=True)
 for row in payload["files"]:
  body=row["text"].encode();need(len(body)==row["bytes"] and sha(body)==row["sha256"],"whole frozen payload")
  need(read(Q/row["name"],row["sha256"])==body,"all installed HIA and project bytes unchanged")
 m=module(Q/"project.py","rankn152_singleton_copy_project",next(x["sha256"]for x in payload["files"]if x["name"]=="project.py"))
 candidate,proof=m.compose();old=m.recover_previous(candidate);table=m.functions(candidate)
 build=module(T/"build.py","rankn152_fixed_build","9c93f8ff3fcfda8358e51a4c12efb3b0e0962abed9b5a750ca32d5a5568ac14d")
 parsed=build.parse_source(candidate)
 need(parsed["functions"]==1411 and len(old)==4594947,"entire1411/1409 census")
 rng_path=T/"source/units/rng03.hepta";rng_raw=read(rng_path,"7c32981c916bc277e16221cce1c3dd2381ce0018642e21b20836d861cf585865")
 rng=build.parse_source(rng_raw,unit=True)
 need(set(parsed["signatures"])|set(rng["exports"])>=set().union(*parsed["calls"].values()),"all actual runtime and pinned RNG callee names resolved")
 local={name:local_ssa(table[name])for name in m.CONFIG["changed"]+m.CONFIG["added"]}
 contract=dict(schema="heptatorch.rankn-i64-dims-singleton-copy.source-contract.v1",source_sha256=sha(candidate),source_bytes=len(candidate),functions=1411,
  parent_source_sha256=sha(old),parent_source_bytes=len(old),parent_functions=1409,
  parent_directory=str(m.PARENT_DIRECTORY),parent_contract_sha256=m.CONFIG["parent_contract_sha256"],parent_project_sha256=m.CONFIG["parent_compose_sha256"],
  changed_parent_functions=m.CONFIG["changed"],added_functions=m.CONFIG["added"],unchanged_parent_functions=1408,
  complete_parent_inverse=True,complete_general_fill_previous_alias=True,
  domain="existing CPU noAD I64 opcode152 rank0..64; optimize only positive equal source/output numel with explicit singleton selected axes",
  native_executed=False,compiler_executed=False,native_qualification_transferred=False,full_upstream_contract_qualified=False,
  original_public_admission_and_transaction_unchanged=True,original_general_reduction_preserved=True,
  original_resource12_v2_result="FAIL_ROLE7_ORIGINAL120_SECOND_RESPONSE_HEADER_DEADLINE; seven previous roles completed",
  original_timeout_and_capacity_limits_unchanged=True,
  local_inputs={row["name"]:row["sha256"]for row in payload["files"]})
 write(Q/"source-contract.json",js(contract))
 write(O/"aggregate.hepta",candidate);write(O/"source-proof.json",js(proof))
 write(O/"complete-before-after-inverse.json",js(dict(before_path=str(Q/"before/rankn_i64_dims_fill.hepta"),before_text=(Q/"before/rankn_i64_dims_fill.hepta").read_text(),after_path=str(Q/"after/rankn_i64_dims_fill.hepta"),after_text=(Q/"after/rankn_i64_dims_fill.hepta").read_text(),previous_alias_path=str(Q/"added/rankn_i64_dims_previous_fill.hepta"),previous_alias_text=(Q/"added/rankn_i64_dims_previous_fill.hepta").read_text(),parent_sha256=sha(old),candidate_sha256=sha(candidate),other1408_functions_byte_equal=True,new_functions=m.CONFIG["added"])))
 inputs=m.verify_inputs();inputs[P]=raw;inputs[T/"build.py"]=read(T/"build.py","9c93f8ff3fcfda8358e51a4c12efb3b0e0962abed9b5a750ca32d5a5568ac14d");inputs[Path(__file__)]=read(Path(__file__));inputs[rng_path]=rng_raw
 inventory={str(path):dict(bytes=len(b),sha256=sha(b))for path,b in inputs.items()}
 write(O/"input-inventory.json",js(inventory))
 for path,b in inputs.items():need(read(path,sha(b))==b,"all complete source inputs unchanged")
 report=dict(status="PASS_SINGLETON_COPY_SOURCE_DRAFT_COMPLETE1409_INVERSE",source_sha256=sha(candidate),source_bytes=len(candidate),functions=parsed["functions"],
  blocks=parsed["blocks"],instructions=parsed["instructions"],project_sha256=sha((Q/"project.py").read_bytes()),contract_sha256=sha((Q/"source-contract.json").read_bytes()),
  complete1409_inverse=True,unchanged_parent_functions=1408,changed_parent_functions=m.CONFIG["changed"],added_functions=m.CONFIG["added"],
  local_ssa=local,complete_direct_input_files=len(inputs),source_proof_sha256=sha((O/"source-proof.json").read_bytes()),
  whole_inverse_sha256=sha((O/"complete-before-after-inverse.json").read_bytes()),input_inventory_sha256=sha((O/"input-inventory.json").read_bytes()),
  fixed_build_envelope_parser=True,pinned_rng_support_sha256=sha(rng_raw),original_failed_preparation_job="1a2699d7cc5-10ced-dd58",actual_compiler_executed=False,native_executed=False,Torch_executed=False,
  source_model_executed=False,resource_failure_fixed_by_native=False,all_originals_unchanged=True,seconds=time.monotonic()-started)
 write(O/"report.json",js(report));print(json.dumps(report,sort_keys=True),flush=True)
if __name__=="__main__":main()
