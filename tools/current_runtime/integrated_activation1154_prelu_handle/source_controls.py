#!/usr/bin/env python3
"""Reject corrupted complete sources for the native public PReLU weight conversion."""
import argparse,importlib.util,json,lzma,subprocess,sys,time
from pathlib import Path
HERE=Path(__file__).resolve().parent
def load(path,name):
 spec=importlib.util.spec_from_file_location(name,path);value=importlib.util.module_from_spec(spec);sys.modules[name]=value
 exec(compile(path.read_bytes(),str(path),"exec",dont_inherit=True,optimize=0),value.__dict__);return value
def local_variants(p,parent,candidate):
 rows=p.bodies(candidate);original=p.bodies(parent);name="nan_to_num_previous_parameterized_unary";body=rows[name]
 p.need(body==p.forward_bodies()[name],"entire corrected PReLU dispatcher inside the actual candidate")
 def damaged(before,after):return p.once(candidate,body,p.once(body,before,after))
 variants=[
 ("truncated-source",candidate[:-1]),
 ("extra-source-byte",candidate+b"\n"),
 ("wrong-envelope",p.once(candidate,b"heptatorch_runtime\n",b"wrong_runtime\n")),
 ("restore-public-handle-as-internal-node",p.once(candidate,body,original[name])),
 ("skip-public-tensor-validation",damaged(b'  weight:u64 = call(sd,raw_weight) {"function":"public_node"}\n',b'  weight:u64 = const() {"value":1}\n')),
 ("wrong-weight-record-offset",damaged(b'weight_offset:u64 = const() {"value":24}',b'weight_offset:u64 = const() {"value":32}')),
 ("reuse-input-as-weight",damaged(b"call(sd,xd,weight)",b"call(sd,xd,xd)")),
 ("pass-unconverted-weight",damaged(b"call(sd,xd,weight)",b"call(sd,xd,raw_weight)")),
 ("swap-input-weight",damaged(b"call(sd,xd,weight)",b"call(sd,weight,xd)")),
 ("wrong-opcode",damaged(b'code:u64 = const() {"value":65556}',b'code:u64 = const() {"value":65555}')),
 ("reverse-opcode",damaged(b"selected:bool = compare.eq(operation,code)",b"selected:bool = compare.ne(operation,code)")),
 ("refresh-history-in-handle-conversion",damaged(b'{"function":"public_node"}',b'{"function":"to_view_public"}')),
 ("treat-handle-as-private-node-again",damaged(b'{"function":"public_node"}',b'{"function":"valid_f32"}')),
 ("move-weight-dtype-before-input-dtype",damaged(b'{"function":"public_node"}',b'{"function":"public_f32"}')),
 ("bypass-original-dispatch-chain",damaged(b'{"function":"prelu_previous_parameterized_unary"}',b'{"function":"glu_previous_parameterized_unary"}')),
 ("wrong-read-position",damaged(b"call(rd,weight_at)",b"call(rd,ad)")),
 ("wrong-read-operation",damaged(b'{"function":"getr"}',b'{"function":"getw"}')),
 ("delete-complete-dispatcher",p.once(candidate,body,b"")),
 ("duplicate-complete-dispatcher",candidate+body),
 ]
 p.need(len(variants)==len({name for name,raw in variants}) and len({raw for name,raw in variants})==len(variants),"distinct complete physical negative sources")
 return variants
def save(path,value):
 with path.open("x") as f:json.dump(value,f,sort_keys=True,indent=2,allow_nan=False);f.write("\n")
def run_local(p,parent,candidate,output):
 results=[];mutants=output.with_name(output.stem+"-mutants");mutants.mkdir(exist_ok=False)
 for name,damaged in local_variants(p,parent,candidate):
  p.need(damaged!=candidate,"complete candidate corrupted")
  packed=lzma.compress(damaged);path=mutants/(name+".hepta.xz")
  with path.open("xb") as f:f.write(packed)
  p.need(lzma.decompress(path.read_bytes())==damaged,"every damaged complete source retained")
  refused=0
  for reader in (lambda:p.recover_parent(damaged),lambda:p.verify_parent(parent,damaged)):
   try:reader()
   except (ValueError,KeyError):refused+=1
   else:raise AssertionError("production source admitted "+name)
  results.append(dict(name=name,sha256=p.sha(damaged),bytes=len(damaged),packed_sha256=p.sha(packed),production_refusals=refused))
 p.need(len(results)==19 and all(r["production_refusals"]==2 for r in results),"all19 full source corruptions and38 actual refusals")
 return dict(status="PASS_LOCAL_SOURCE_CONTROLS_ONLY",source_sha256=p.sha(candidate),functions=p.FUNCTIONS,
  corrupted_candidates=19,production_refusals=38,results=results)
def main():
 ap=argparse.ArgumentParser(description=__doc__)
 for name in ("parent-source","fixed858-source","output"):ap.add_argument("--"+name,type=Path,required=True)
 ap.add_argument("--local-only",action="store_true");args=ap.parse_args()
 if not(sys.implementation.name=="cpython" and sys.version_info[:2]==(3,12) and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize):raise ValueError("isolated source-only CPython3.12")
 p=load(HERE/"project.py","prelu_handle1154_actual_production_controls");watched=p.verify_inputs()
 parent=p.read(args.parent_source.resolve(strict=True),p.PARENT)
 p.read(args.fixed858_source.resolve(strict=True),p.FIXED858)
 candidate=p.apply_extension(parent);proof=p.verify_parent(parent,candidate)
 args.output.parent.mkdir(parents=True,exist_ok=True);local=run_local(p,parent,candidate,args.output)
 save(args.output.with_suffix(".local.json"),local)
 print(json.dumps(local,sort_keys=True),flush=True)
 inherited=None;process=None
 if not args.local_only:
  old=p.base();prior_parent=old.recover_parent(parent)
  directory=args.output.parent/(args.output.stem+"-inherited1154");directory.mkdir(exist_ok=False)
  source=directory/"original-ssa1119.hepta";source.write_bytes(prior_parent)
  argv=[sys.executable,"-I","-S","-B",str(old.HERE/"source_controls.py"),"--parent-source",str(source),
   "--fixed858-source",str(args.fixed858_source.resolve(strict=True)),"--output",str(directory/"report.json")]
  started=time.monotonic();stdout=directory/"stdout";stderr=directory/"stderr"
  with stdout.open("xb") as out,stderr.open("xb") as err:
   child=subprocess.run(argv,cwd=p.ROOT,stdin=subprocess.DEVNULL,stdout=out,stderr=err,timeout=7200,check=False)
  process=dict(argv=argv,cwd=str(p.ROOT),exit_code=child.returncode,seconds=time.monotonic()-started,
   timeout_seconds=7200,timed_out=False,stdout_EOF=True,stderr_EOF=True,
   stdout_bytes=stdout.stat().st_size,stdout_sha256=p.sha(stdout.read_bytes()),
   stderr_bytes=stderr.stat().st_size,stderr_sha256=p.sha(stderr.read_bytes()))
  save(directory/"process.json",process)
  p.need(child.returncode==0 and source.read_bytes()==prior_parent,"every unchanged inherited source gate actually executes")
  inherited=json.loads((directory/"report.json").read_bytes())
  p.need(inherited["status"]=="PASS_SOURCE_CONTROLS_ONLY" and inherited["source_sha256"]==p.PARENT
   and inherited["corrupted_candidates"]==609 and inherited["production_refusals"]==1218
   and inherited["inherited111_executions"]==1 and inherited["all_inputs_unchanged"],
   "complete original609 variants with exactly one inherited111 execution")
 p.need(all(p.read(path)==raw for path,raw in watched.items()),"all full inherited and new source inputs unchanged")
 result=dict(schema="heptatorch.integrated-activation1154-prelu-handle.source-controls.v1",
  status="PASS_LOCAL_SOURCE_CONTROLS_ONLY" if args.local_only else "PASS_SOURCE_CONTROLS_ONLY",
  source_sha256=p.sha(candidate),functions=p.FUNCTIONS,source_proof=proof,local_controls=local,
  inherited_controls=inherited,inherited_process=process,inherited111_executions=0 if args.local_only else 1,
  corrupted_candidates=19+(0 if args.local_only else 609),production_refusals=38+(0 if args.local_only else 1218),
  all_inputs_unchanged=True,native_runtime_executed=False,numerical_qualification_transferred=False,full_pytorch_rewrite_complete=False)
 save(args.output,result)
 print(json.dumps({k:result[k] for k in ("status","source_sha256","functions","corrupted_candidates","production_refusals","inherited111_executions")},sort_keys=True),flush=True)
if __name__=="__main__":main()
