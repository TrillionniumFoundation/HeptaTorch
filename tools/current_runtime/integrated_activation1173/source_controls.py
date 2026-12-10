#!/usr/bin/env python3
"""Reject final-source composition corruptions; retain every original628 gate once."""
import argparse,importlib.util,itertools,json,lzma,subprocess,sys,time
from pathlib import Path
HERE=Path(__file__).resolve().parent
LOCAL_VARIANTS=107
def load(path,name):
 spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);sys.modules[name]=m
 exec(compile(path.read_bytes(),str(path),"exec",dont_inherit=True,optimize=0),m.__dict__);return m
def save(path,value):
 with path.open("x") as f:json.dump(value,f,sort_keys=True,indent=2,allow_nan=False);f.write("\n")
def rejected(call):
 try:call()
 except (ValueError,AssertionError,KeyError,TypeError):return True
 return False
def run_local(p,parent,candidate,output):
 component=load(HERE/"component_controls.py","actual1173_component_fullsource_mutants")
 membership=load(HERE/"membership_controls.py","actual1173_complete_predicate_comparisons")
 inherited=p.module(p.RUNTIME/"integrated_activation1119_ssa/source_controls.py","ac09b17cfeae8dcf7a021fd39c5d7957399ce42993535b0bf6ecdc57dd45c761","actual1173_original_alpha_controls")
 derivation=membership.verify_original(p);members=membership.shared_semantics(p,parent,candidate)
 routes=membership.incoming_routes(p,candidate)
 scope=inherited.alpha_controls(p);mapping=component.normalization_controls(p,candidate)
 parsed=p.generic_parse(candidate);sigs=p.signatures(parsed["definitions"])
 census=[p.alpha().audit(body,sigs,True) for body in parsed["definitions"].values()]
 p.need(len(census)==1173 and sum(x["blocks"] for x in census)==16119,"all1173 complete function and block census")
 directory=output.parent/(output.stem+"-mutants");directory.mkdir(parents=True,exist_ok=False)
 rows=[];strict=[];names=set()
 variants=itertools.chain(component.original_variants(p,candidate),component.composition_variants(p,parent,candidate))
 for index,(name,raw,origin) in enumerate(variants):
  p.need(name not in names and raw!=candidate,"distinct named actual full-source corruption");names.add(name)
  packed=lzma.compress(raw,format=lzma.FORMAT_XZ,preset=0)
  p.need(lzma.decompress(packed)==raw,"complete damaged source bytes retained")
  path=directory/("%03d.xz"%index);path.write_bytes(packed)
  outcomes=[rejected(lambda raw=raw:p.recover_parent(raw)),rejected(lambda raw=raw:p.verify_parent(parent,raw))]
  p.need(all(outcomes),"both complete positive-source admission routes reject "+name)
  parser=None
  if name in ("rrelu/function-global-SSA-duplicate","rrelu/cross-block-free-reference","rrelu/unknown-support-call","rrelu/wrong-support-call-arity"):
   parser=rejected(lambda raw=raw:p.generic_parse(raw));p.need(parser,"full original parser/SSA rejects "+name);strict.append(name)
  rows.append(dict(name=name,source_sha256=p.sha(raw),source_bytes=len(raw),archive=str(path),
   archive_sha256=p.sha(packed),archive_bytes=len(packed),origin=origin,production_refusals=2,
   original_parser_or_scope_refusal=parser))
 p.need(len(rows)==LOCAL_VARIANTS and len(strict)==4 and len({r["source_sha256"] for r in rows})==LOCAL_VARIANTS,"all89 original and18 distinct composition variants actually refused")
 return dict(status="PASS_LOCAL_SOURCE_CONTROLS_ONLY",source_sha256=p.sha(candidate),functions=1173,
  corrupted_candidates=len(rows),distinct_corrupted_source_hashes=len({r["source_sha256"] for r in rows}),
  production_refusals=2*len(rows),full_sources_preserved=True,rows=rows,
  unchanged_component_generator_counts=dict(rrelu=89),composition_corruptions=18,
  alpha_scope_and_inverse=scope,normalization_object_controls=mapping,whole1173_function_census=census,
  original_comparator_derivation=derivation,shared_membership=members,incoming_routes=routes,
  native_runtime_executed=False,numerical_qualification_transferred=False)
def main():
 a=argparse.ArgumentParser(description=__doc__)
 for name in ("parent-source","fixed858-source","output"):a.add_argument("--"+name,type=Path,required=True)
 a.add_argument("--local-only",action="store_true");args=a.parse_args()
 if not(sys.flags.isolated and sys.flags.no_site and not sys.flags.optimize and sys.version_info[:2]==(3,12)):
  raise ValueError("fixed isolated unoptimized CPython3.12")
 p=load(HERE/"project.py","actual1173_source_controls_project");watched=p.verify_inputs()
 parent=p.read(args.parent_source.resolve(strict=True),p.PARENT)
 fixed=p.read(args.fixed858_source.resolve(strict=True),p.FIXED858)
 candidate=p.apply_extension(parent);proof=p.verify_parent(parent,candidate)
 args.output.parent.mkdir(parents=True,exist_ok=True)
 local=run_local(p,parent,candidate,args.output);save(args.output.with_suffix(".local.json"),local)
 print(json.dumps(dict(stage="actual1173-local-controls",status=local["status"],
  corrupted_candidates=LOCAL_VARIANTS,production_refusals=2*LOCAL_VARIANTS)),flush=True)
 inherited=None;process=None
 if not args.local_only:
  old=p.base();prior_parent=old.recover_parent(parent)
  directory=args.output.parent/(args.output.stem+"-inherited-repaired1154");directory.mkdir(parents=True,exist_ok=False)
  source=directory/"original1154.hepta";source.write_bytes(prior_parent)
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
  p.need(inherited["status"]=="PASS_SOURCE_CONTROLS_ONLY" and inherited["source_sha256"]==p.PARENT
   and inherited["corrupted_candidates"]==628 and inherited["production_refusals"]==1256
   and inherited["inherited111_executions"]==1 and inherited["all_inputs_unchanged"],
   "complete original628 variants and one inherited111 execution")
 p.need(all(p.read(path)==raw for path,raw in watched.items()),"all complete source inputs unchanged")
 result=dict(schema="heptatorch.integrated-activation1173.source-controls.v1",
  status="PASS_LOCAL_SOURCE_CONTROLS_ONLY" if args.local_only else "PASS_SOURCE_CONTROLS_ONLY",
  source_sha256=p.sha(candidate),functions=p.FUNCTIONS,source_proof=proof,
  local_controls=local,inherited_controls=inherited,inherited_process=process,
  inherited111_executions=0 if args.local_only else 1,
  corrupted_candidates=LOCAL_VARIANTS+(0 if args.local_only else 628),
  production_refusals=2*LOCAL_VARIANTS+(0 if args.local_only else 1256),
  all_inputs_unchanged=True,native_runtime_executed=False,numerical_qualification_transferred=False,
  full_pytorch_rewrite_complete=False)
 save(args.output,result)
 print(json.dumps({k:result[k] for k in ("status","source_sha256","functions","corrupted_candidates",
  "production_refusals","inherited111_executions")},sort_keys=True),flush=True)
if __name__=="__main__":main()
