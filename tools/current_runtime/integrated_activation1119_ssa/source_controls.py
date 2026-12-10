#!/usr/bin/env python3
"""Retain every original source gate and reject whole-function SSA and inverse corruptions."""
import argparse,copy,importlib.util,json,lzma,re,subprocess,sys,time
from pathlib import Path
HERE=Path(__file__).resolve().parent
def load(path,name):
 spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);sys.modules[name]=m
 exec(compile(path.read_bytes(),str(path),"exec"),m.__dict__);return m
def save(path,value):
 with path.open("x") as f:json.dump(value,f,sort_keys=True,indent=2,allow_nan=False);f.write("\n")
def rejected(call):
 try:call()
 except (ValueError,AssertionError,KeyError,TypeError):return True
 return False
def local_variants(p,parent,candidate):
 old,new=p.bodies(parent),p.bodies(candidate);a=p.alpha();sigs=p.signatures(new)
 for name in sorted(p.CHANGED):
  body=new[name];mapping=p.record()["changed_functions"][name]["mapping"]
  for i,row in enumerate(mapping):
   damaged=a.restore(body,[row],sigs)
   yield "repeat-variable-"+name+"-"+str(i),candidate.replace(body,damaged,1),True
  yield "restore-complete-refused-body-"+name,candidate.replace(body,old[name],1),True
  m=re.search(rb'\{"value":([0-9]+)\}',body);p.need(m is not None,"actual literal negative site")
  changed=body[:m.start(1)]+str(int(m[1])+1).encode()+body[m.end(1):]
  yield "change-actual-literal-"+name,candidate.replace(body,changed,1),False
  m=re.search(rb'\{"function":"([A-Za-z_][A-Za-z_0-9]*)"\}',body);p.need(m is not None,"actual call target negative site")
  changed=body[:m.start(1)]+b"ssa_missing_callee"+body[m.end(1):]
  yield "change-call-target-"+name,candidate.replace(body,changed,1),True
  m=re.search(rb"(?m)^  branch \w+ (\w+)\(",body);p.need(m is not None,"actual branch target negative site")
  changed=body[:m.start(1)]+b"ssa_missing_block"+body[m.end(1):]
  yield "change-branch-target-"+name,candidate.replace(body,changed,1),True
 order=list(new);first,last=new[order[0]],new[order[-1]]
 yield "invalid-envelope",candidate.replace(b"hia-asm.v1",b"hia-asm.v0",1),True
 yield "trailing-unparsed-bytes",candidate+b"x",True
 yield "missing-complete-function",candidate.replace(last,b"",1),True
 yield "duplicate-complete-function",candidate+last,True
 second=new[order[1]];p.need(candidate.count(first+second)==1,"first two whole functions adjacent")
 yield "reordered-complete-functions",candidate.replace(first+second,second+first,1),False
def alpha_controls(p):
 a=p.alpha()
 toy=b"""fn ssa_probe(x:u64) -> (u64) effects(read,write,trap) entry(start)
block start(x:u64)
  zero:u64 = const() {"value":0}
  condition:bool = compare.eq(x,zero)
  branch condition left(x) right(x)
block left(a:u64)
  one:u64 = const() {"value":1}
  value:u64 = int.add.wrap(a,one)
  ret(value)
block right(b:u64)
  two:u64 = const() {"value":2}
  value:u64 = int.mul.wrap(b,two)
  ret(value)
end
"""
 positive,mapping=a.normalize(toy);p.need(len(mapping)==1 and a.restore(positive,mapping)==toy,"positive repeated-name full inverse")
 p.need(a.normalize(positive)==(positive,[]),"idempotent deterministic alpha naming")
 tests=[]
 def reject(name,call,raw=None):
  p.need(rejected(call),"actual alpha production path rejects "+name)
  tests.append(dict(name=name,rejected=True,source_sha256=p.sha(raw) if raw is not None else None))
 reject("cross-block-result-repeat",lambda:a.audit(toy,global_unique=True),toy)
 bad=toy.replace(b"block right(b:u64)",b"block right(a:u64)").replace(b"int.mul.wrap(b,two)",b"int.mul.wrap(a,two)")
 out,mp=a.normalize(bad);p.need(a.restore(out,mp)==bad and len(mp)==2,"block-parameter and instruction alpha mapping")
 reject("cross-block-parameter-repeat",lambda:a.audit(bad,global_unique=True),bad)
 variants=[
 ("same-block-instruction-ambiguity",toy.replace(b"  value:u64 = int.add.wrap(a,one)",b"  a:u64 = int.add.wrap(a,one)")),
 ("same-block-parameter-ambiguity",toy.replace(b"block left(a:u64)",b"block left(a:u64,a:u64)")),
 ("cross-block-free-reference",toy.replace(b"int.add.wrap(a,one)",b"int.add.wrap(x,one)")),
 ("forward-reference",toy.replace(b"int.add.wrap(a,one)",b"int.add.wrap(a,later)")),
 ("unknown-branch-target",toy.replace(b"left(x) right(x)",b"missing(x) right(x)")),
 ("block-argument-arity",toy.replace(b"left(x) right(x)",b"left(x,x) right(x)")),
 ("block-argument-type",toy.replace(b"left(x) right(x)",b"left(condition) right(x)")),
 ("nonboolean-branch",toy.replace(b"branch condition",b"branch x")),
 ("return-ABI",toy.replace(b"  ret(value)\n",b"  ret(condition)\n",1)),
 ("instruction-after-terminal",toy.replace(b"  ret(value)\nblock right",b"  ret(value)\n  extra:u64 = const() {\"value\":1}\nblock right")),
 ("missing-terminal",toy.replace(b"  ret(value)\nblock right",b"block right")),
 ("unparsed-instruction",toy.replace(b"int.add.wrap(a,one)",b"int.add.wrap(a;one)")),
 ("duplicate-block-target",toy.replace(b"block right(b:u64)",b"block left(b:u64)")),
 ("wrong-entry-ABI",toy.replace(b"block start(x:u64)",b"block start(x:bool)")),
 ]
 for name,raw in variants:reject(name,lambda raw=raw:a.normalize(raw),raw)
 for field,value in (("block","missing"),("after","missing"),("type","bool"),("kind","parameter")):
  damaged=copy.deepcopy(mapping);damaged[0][field]=value
  reject("inverse-map-"+field,lambda damaged=damaged:a.restore(positive,damaged))
 damaged=copy.deepcopy(mapping);damaged[0]["extra"]=True
 reject("inverse-map-unknown-field",lambda:a.restore(positive,damaged))
 damaged=copy.deepcopy(mapping);damaged.append(dict(damaged[0]))
 reject("inverse-map-duplicate-binding",lambda:a.restore(positive,damaged))
 void=b"""fn ssa_void(s:mutbuf,x:u64,n:u64) -> (u64) effects(read,write,trap) entry(start)
block start(s:mutbuf,x:u64,n:u64)
  _ = buffer.fill_range(s,x,n,x)
  ret(x)
end
"""
 p.need(a.normalize(void)==(void,[]),"complete valid void instruction remains byte-identical")
 bad=void.replace(b"buffer.fill_range(s,x,n,x)",b"buffer.fill_range(foreign,x,n,x)")
 reject("void-free-reference",lambda:a.normalize(bad),bad)
 return dict(status="PASS_ALPHA_SCOPE_AND_INVERSE_CONTROLS",negative_controls=len(tests),rows=tests,
 positive_same_name_across_blocks_repaired=True,block_parameter_repair_verified=True,
 idempotence_verified=True,complete_literal_opcode_target_ABI_and_order_inverse=True)
def run_local(p,parent,candidate,output):
 a=p.alpha();sigs=p.signatures(p.bodies(candidate))
 census=[a.audit(body,sigs,True) for body in p.bodies(candidate).values()]
 p.need(len(census)==1119 and sum(x["blocks"] for x in census)==15715,"entire unchanged block census")
 scope=alpha_controls(p);directory=output.parent/(output.stem+"-mutants");directory.mkdir(parents=True,exist_ok=False)
 rows=[];variants=list(local_variants(p,parent,candidate))
 p.need(len(variants)==61 and len({n for n,raw,strict in variants})==61,"complete61 full-source local corruptions")
 for index,(name,raw,strict) in enumerate(variants):
  packed=lzma.compress(raw,format=lzma.FORMAT_XZ,preset=0)
  p.need(lzma.decompress(packed)==raw,"complete corrupted source preserved")
  path=directory/("%03d.xz"%index);path.write_bytes(packed)
  outcomes=[rejected(lambda raw=raw:p.recover_parent(raw)),rejected(lambda raw=raw:p.verify_parent(parent,raw))]
  p.need(all(outcomes),"both actual complete-source admission paths refuse "+name)
  strict_rejection=rejected(lambda raw=raw:p.generic_parse(raw)) if strict else None
  p.need(not strict or strict_rejection,"actual complete parser/SSA checker refuses "+name)
  rows.append(dict(name=name,source_sha256=p.sha(raw),source_bytes=len(raw),archive=str(path),
   archive_sha256=p.sha(packed),archive_bytes=len(packed),production_refusals=2,
   strict_scope_or_grammar_refusal=strict_rejection))
 return dict(status="PASS_LOCAL_SOURCE_CONTROLS_ONLY",source_sha256=p.sha(candidate),functions=1119,
  corrupted_candidates=len(rows),production_refusals=2*len(rows),full_sources_preserved=True,
  alpha_scope_and_inverse=scope,whole1119_function_census=census,rows=rows,
  native_runtime_executed=False,numerical_qualification_transferred=False)
def main():
 a=argparse.ArgumentParser(description=__doc__)
 for name in ("parent-source","fixed858-source","output"):a.add_argument("--"+name,type=Path,required=True)
 a.add_argument("--local-only",action="store_true");args=a.parse_args()
 p=load(HERE/"project.py","ssa_complete_source_controls_project");watched=p.verify_inputs()
 parent=p.read(args.parent_source.resolve(strict=True),p.PARENT);fixed=p.read(args.fixed858_source.resolve(strict=True),p.FIXED858)
 candidate=p.apply_extension(parent);p.generic_parse(candidate);p.verify_parent(parent,candidate)
 args.output.parent.mkdir(parents=True,exist_ok=True)
 local=run_local(p,parent,candidate,args.output)
 save(args.output.with_name(args.output.stem+"-local.json"),local)
 print(json.dumps(dict(stage="ssa-local-source-controls",status="PASS",corrupted_candidates=61,production_refusals=122)),flush=True)
 inherited=None;process=None
 if not args.local_only:
  old=p.base();prior_parent=old.recover_parent(parent)
  directory=args.output.parent/(args.output.stem+"-inherited1119");directory.mkdir(parents=True,exist_ok=False)
  source=directory/"original-abi1102.hepta";source.write_bytes(prior_parent)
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
  p.need(child.returncode==0 and source.read_bytes()==prior_parent,"all unchanged inherited source gates actually execute")
  inherited=json.loads((directory/"report.json").read_bytes())
  p.need(inherited["status"]=="PASS_SOURCE_CONTROLS_ONLY" and inherited["source_sha256"]==p.PARENT and
   inherited["corrupted_candidates"]==396 and inherited["production_refusals"]==792 and
   inherited["inherited111_executions"]==1 and inherited["all_inputs_unchanged"],"complete original396 variants and one inherited111 execution")
 p.need(all(p.read(path)==raw for path,raw in watched.items()),"all complete source inputs unchanged")
 result=dict(schema="heptatorch.integrated-activation1119-ssa.source-controls.v1",
  status="PASS_LOCAL_SOURCE_CONTROLS_ONLY" if args.local_only else "PASS_SOURCE_CONTROLS_ONLY",
  source_sha256=p.sha(candidate),functions=1119,local_controls=local,inherited_controls=inherited,
  inherited_process=process,inherited111_executions=0 if args.local_only else 1,
  corrupted_candidates=61+(0 if args.local_only else 396),production_refusals=122+(0 if args.local_only else 792),
  actual_alpha_negative_controls=local["alpha_scope_and_inverse"]["negative_controls"],
  complete_all_source_inputs_unchanged=True,all_inputs_unchanged=True,native_runtime_executed=False,numerical_qualification_transferred=False,
  full_pytorch_rewrite_complete=False)
 save(args.output,result);print(json.dumps({k:result[k] for k in ("status","source_sha256","functions","corrupted_candidates","production_refusals","inherited111_executions")},sort_keys=True),flush=True)
if __name__=="__main__":main()
