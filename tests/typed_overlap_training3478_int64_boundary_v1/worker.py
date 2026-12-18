import base64,gzip,hashlib,json,re,sys,traceback,types
from pathlib import Path
HERE=Path(__file__).resolve().parent
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def need(v,m):
 if not v:raise ValueError(m)
def save(n,v):(HERE/n).write_text(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n")
def module(n,p):
 m=types.ModuleType(n);m.__file__=str(p);sys.modules[n]=m
 exec(compile(p.read_bytes(),str(p),"exec",dont_inherit=True,optimize=0),m.__dict__);return m
def functions(raw):
 header=b"hia-asm.v1 hepta.hia.program.v8 heptatorch_runtime\n";need(raw.startswith(header),"header");offset=len(header);out={}
 for x in re.finditer(rb"^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\n.*?^end\n",raw,re.M|re.S):
  n=x[1].decode();need(x.start()==offset and n not in out,"whole function");out[n]=x[0];offset=x.end()
 need(offset==len(raw) and len(out)==3478 and header+b"".join(out.values())==raw,"whole3478");return out
result=dict(schema="heptatorch.typed-overlap3478.int64-boundary-actual-execution.v1",status="FAIL",native_executed=False,Torch_executed=False)
try:
 package_raw=(HERE/"package.json").read_bytes();package=json.loads(package_raw)
 for n,p in package["files"].items():need(pin((HERE/n).read_bytes())==p,"whole input "+n)
 compressed=b"".join((HERE/n).read_bytes() for n in package["source_gzip_parts"])
 need(pin(compressed)==package["gzip"],"completegzip");source=gzip.decompress(compressed)
 need(pin(source)==package["source"],"entire actualsource");actual=functions(source)
 previous=dict(actual);previous["ranknmm_restore_v1_previous_argument"]=(HERE/"before.hepta").read_bytes()
 need(pin(previous["ranknmm_restore_v1_previous_argument"])==package["previous"],"entire previousbody")
 previous_source=b"hia-asm.v1 hepta.hia.program.v8 heptatorch_runtime\n"+b"".join(previous.values())
 need(pin(previous_source)==package["parent"],"every byte of complete original3478 parent inverse")
 gates=json.loads((HERE/"source-gates.json").read_bytes());helpers=module("_int64_boundary_actual",HERE/"boundary_domain.py")
 partition=module("_int64_boundary_partition",HERE/"fe_partition.py")
 proof=helpers.prove(actual,previous,partition,gates["unchanged_rank_reader_closure"]);save("proof.json",proof)
 target="ranknmm_restore_v1_previous_argument";body=actual[target];controls=[]
 mutations=[
  ("rank3-threshold",b'original_rank_four:u64 = const() {"value":4}',b'original_rank_four:u64 = const() {"value":3}'),
  ("rank5-threshold",b'original_rank_four:u64 = const() {"value":4}',b'original_rank_four:u64 = const() {"value":5}'),
  ("inclusive-high-rank",b"compare.gt(original_rank,original_rank_four)",b"compare.ge(original_rank,original_rank_four)"),
  ("wrong-dtype",b'v13:u64 = const() {"value":2}',b'v13:u64 = const() {"value":3}'),
  ("inverted-lookup-failure",b"v11:bool = compare.eq(v9,v10)",b"v11:bool = compare.ne(v9,v10)"),
 ]
 for label,before,after in mutations:
  need(body.count(before)==1,"one control mutation");changed=body.replace(before,after,1);need(changed.replace(after,before,1)==body,"controlwholeinverse")
  candidate=dict(actual);candidate[target]=changed
  try:helpers.prove(candidate,previous,partition,gates["unchanged_rank_reader_closure"])
  except ValueError as exc:controls.append(dict(name=label,status="PASS_EXPECTED_BEHAVIOR_REJECTION",error=str(exc),mutated=pin(changed),before=before.decode(),after=after.decode()))
  else:raise ValueError("behavior control unexpectedly accepted "+label)
 candidate=dict(actual);candidate[target]=previous[target]
 try:helpers.prove(candidate,previous,partition,gates["unchanged_rank_reader_closure"])
 except ValueError as exc:controls.append(dict(name="original-premature-lowrank-descriptor",status="PASS_EXPECTED_BEHAVIOR_REJECTION",error=str(exc),mutated=pin(candidate[target])))
 else:raise ValueError("original lowrank premature descriptor incorrectly accepted")
 save("controls.json",controls)
 for n,p in package["files"].items():need(pin((HERE/n).read_bytes())==p,"unchanged full input "+n)
 need((HERE/"package.json").read_bytes()==package_raw,"unchanged package")
 result.update(status="PASS_ACTUAL_COMPLETE_U64_WRAPPER_AND_BEHAVIOR_CONTROLS",source=pin(source),parent=pin(previous_source),whole3478_parent_inverse_exact=True,numerical_qualification_transferred=False,cases=proof["cases"],leaves=proof["leaves"],behavior_controls=len(controls),full_proof=pin((HERE/"proof.json").read_bytes()),controls=pin((HERE/"controls.json").read_bytes()),inputs=package["files"],all_inputs_unchanged=True,complete_previous_wrapper_comparisons=True,full_argument_domain_qualification=False)
except BaseException:result["error"]=traceback.format_exc()
save("report.json",result);print(json.dumps({k:result[k] for k in ("status","cases","leaves","behavior_controls","error") if k in result},sort_keys=True),flush=True)
raise SystemExit(int(result["status"]!="PASS_ACTUAL_COMPLETE_U64_WRAPPER_AND_BEHAVIOR_CONTROLS"))
