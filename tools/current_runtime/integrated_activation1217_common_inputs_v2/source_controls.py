#!/usr/bin/env python3
"""Check complete common-source changes and preserve every inherited source control."""
import argparse,copy,importlib.util,json,lzma,subprocess,sys,time,traceback
from pathlib import Path
HERE=Path(__file__).resolve().parent
LOCAL_VARIANTS=65
def load(path,name):
 spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);sys.modules[name]=m
 exec(compile(path.read_bytes(),str(path),"exec",dont_inherit=True,optimize=0),m.__dict__);return m
def save(path,row):
 with path.open("x") as f:json.dump(row,f,sort_keys=True,indent=2,allow_nan=False);f.write("\n")
def refused(fn):
 try:fn()
 except (ValueError,AssertionError,KeyError,IndexError,TypeError) as e:return dict(type=type(e).__name__,message=str(e))
 return None
def variants(p,parent,candidate):
 old=p.functions(parent);actual=p.functions(candidate);_,steps=p.compose(parent);rows=[]
 def change(label,before,after,role,parser=False):
  p.need(candidate.count(before)==1 and before!=after,"one entire source change "+label);raw=candidate.replace(before,after,1)
  if after:p.need(raw.count(after)==1 and raw.replace(after,before,1)==candidate,"complete control byte inverse "+label)
  else:
   position=candidate.index(before);p.need(raw[:position]+before+raw[position:]==candidate,"complete removed body inverse "+label)
  rows.append((label,raw,role,parser))
 for name in sorted(p.CHANGED):change("restore-original-"+name,actual[name],old[name],"original-function")
 for name in sorted(p.ADDED):change("remove-added-"+name,actual[name],b"","added-function")
 rsqrt=next(x for x in steps if x["name"]=="rsqrt")
 for hook in rsqrt["explicit_overlaps"]:
  name=hook["function"];body=actual[name];now=hook["after"].encode()
  for label,previous in (("drop-83",hook["before"].encode()),("drop-82",hook["frozen_original_after"].encode())):
   p.need(body.count(now)==1 and now!=previous,"exact shared-hook control")
   change(label+"-"+name,body,body.replace(now,previous,1),"shared-hook")
 for name,alias in sorted(rsqrt["aliases"].items()):
  replacement=p.once(old[name],("fn "+name+"(").encode(),("fn "+alias+"(").encode())
  change("stale-baseline-alias-"+alias,actual[alias],replacement,"complete-alias")
  unrenamed=p.once(actual[alias],("fn "+alias+"(").encode(),("fn "+name+"(").encode())
  change("duplicate-public-binding-"+alias,actual[alias],unrenamed,"duplicate-binding",True)
 p.need(len(rows)==LOCAL_VARIANTS and len({p.sha(raw) for _,raw,_,_ in rows})==LOCAL_VARIANTS,"all65 unique complete source controls")
 return rows
def authority_controls(p,models,output):
 rows=[]
 for item in models["models"]:
  raw=p.read(Path(item["authority"]),item["authority_sha256"]);terminal=p.verify_model_authority(item,raw)
  changes=(("state","failed"),("exit_code",1),("output_complete",False),("output_durable",False),("timed_out",True),("cancelled",True),("job_id",item["job_id"]+"-wrong"),("terminal_publication_confirmed",False))
  for key,value in changes:
   bad=copy.deepcopy(terminal);p.need(bad[key]!=value,"actual authority mutation");bad[key]=value
   refusal=refused(lambda:p.verify_terminal_state(item,bad));p.need(refusal is not None,"reject unsuccessful or incomplete actual terminal")
   row=dict(model=item["name"],field=key,original_authority_sha256=item["authority_sha256"],original_terminal=terminal,mutated_terminal=bad,refusal=refusal)
   save(output/("authority-"+item["name"]+"-"+key+".json"),row);rows.append(dict(model=item["name"],field=key,refusal=refusal))
 p.need(len(rows)==32,"all32 original-terminal corruption refusals");return dict(status="PASS_MODEL_AUTHORITY_TERMINAL_CONTROLS_ONLY",rows=rows,native_executed=False)
def local(p,parent,candidate,output_path):
 directory=output_path.parent/(output_path.stem+"-local-common1217");directory.mkdir(parents=True,exist_ok=False)
 proof=p.verify_parent(parent,candidate);p.need(p.recover_parent(candidate)==parent,"positive entire source inverse")
 model_inputs={};models=p.verify_models(model_inputs);authority=authority_controls(p,models,directory);rows=[]
 for index,(label,raw,role,parser_required) in enumerate(variants(p,parent,candidate)):
  inverse=refused(lambda:p.recover_parent(raw));projection=refused(lambda:p.verify_parent(parent,raw))
  p.need(inverse is not None and projection is not None,"both production source gates reject "+label)
  parser=refused(lambda:p.generic_parse(raw)) if parser_required else None
  p.need(not parser_required or parser is not None,"unchanged global parser/SSA rejects duplicate public binding")
  packed=lzma.compress(raw,format=lzma.FORMAT_XZ,preset=0);p.need(lzma.decompress(packed)==raw,"entire corrupt source archive roundtrip")
  path=directory/("%03d-source.xz"%index);path.write_bytes(packed)
  rows.append(dict(label=label,role=role,source_sha256=p.sha(raw),source_bytes=len(raw),archive=path.name,archive_sha256=p.sha(packed),inverse_refusal=inverse,projection_refusal=projection,original_parser_refusal=parser))
 p.need(sum(x["role"]=="original-function" for x in rows)==13 and sum(x["role"]=="added-function" for x in rows)==40 and sum(x["role"]=="shared-hook" for x in rows)==6 and sum(x["role"]=="complete-alias" for x in rows)==3 and sum(x["role"]=="duplicate-binding" for x in rows)==3,"all complete declared source roles")
 p.need(all(p.read(path)==raw for path,raw in model_inputs.items()),"all actual model receipt bytes unchanged")
 report=dict(status="PASS_LOCAL_SOURCE_CONTROLS_ONLY",source_sha256=p.SOURCE,functions=p.FUNCTIONS,corrupted_candidates=LOCAL_VARIANTS,production_refusals=2*LOCAL_VARIANTS,original_parser_refusals=3,rows=rows,positive_source_proof=proof,actual_common_model_receipts_bound=len(models["models"]),actual_terminal_refusals=len(authority["rows"]),authority_controls=authority,models_reexecuted=False,native_runtime_executed=False,numerical_qualification_transferred=False)
 save(directory/"report.json",report);return report
def main():
 a=argparse.ArgumentParser(description=__doc__)
 for n in ("parent-source","fixed858-source","output"):a.add_argument("--"+n,type=Path,required=True)
 a.add_argument("--local-only",action="store_true");args=a.parse_args()
 if not(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize and sys.version_info[:2]==(3,12)):raise ValueError("fixed isolated unoptimized CPython3.12")
 p=load(HERE/"project.py","common1217_complete_source_controls");watched=p.verify_inputs()
 parent=p.read(args.parent_source.resolve(strict=True),p.PARENT);p.read(args.fixed858_source.resolve(strict=True),p.FIXED858)
 candidate=p.apply_extension(parent);proof=p.verify_parent(parent,candidate)
 args.output.parent.mkdir(parents=True,exist_ok=True);current=local(p,parent,candidate,args.output)
 save(args.output.with_suffix(".local.json"),current)
 print(json.dumps(dict(stage="common1217-local-controls",status=current["status"],corrupted_candidates=LOCAL_VARIANTS,production_refusals=2*LOCAL_VARIANTS)),flush=True)
 inherited=None;process=None
 if not args.local_only:
  old=p.base();prior_parent=old.recover_parent(parent)
  directory=args.output.parent/(args.output.stem+"-inherited-view-saved1177");directory.mkdir(parents=True,exist_ok=False)
  source=directory/"parent-owned1177.hepta";source.write_bytes(prior_parent)
  argv=[sys.executable,"-I","-S","-B",str(old.HERE/"source_controls.py"),"--parent-source",str(source),"--fixed858-source",str(args.fixed858_source.resolve(strict=True)),"--output",str(directory/"report.json")]
  start=time.monotonic();stdout=directory/"stdout";stderr=directory/"stderr"
  with stdout.open("xb") as out,stderr.open("xb") as err:
   child=subprocess.run(argv,cwd=p.ROOT,stdin=subprocess.DEVNULL,stdout=out,stderr=err,timeout=7200,check=False)
  process=dict(argv=argv,cwd=str(p.ROOT),exit_code=child.returncode,seconds=time.monotonic()-start,timeout_seconds=7200,timed_out=False,stdout_EOF=True,stderr_EOF=True,stdout_bytes=stdout.stat().st_size,stdout_sha256=p.sha(stdout.read_bytes()),stderr_bytes=stderr.stat().st_size,stderr_sha256=p.sha(stderr.read_bytes()))
  save(directory/"process.json",process)
  p.need(child.returncode==0 and source.read_bytes()==prior_parent,"all actual inherited861 source controls")
  inherited=json.loads((directory/"report.json").read_bytes())
  p.need(inherited["status"]=="PASS_SOURCE_CONTROLS_ONLY" and inherited["source_sha256"]==p.PARENT and inherited["corrupted_candidates"]==861 and inherited["production_refusals"]==1722 and inherited["inherited111_executions"]==1 and inherited["all_inputs_unchanged"],"all861 variants; original111 executes exactly once")
 p.need(all(p.read(path)==raw for path,raw in watched.items()),"all complete source inputs unchanged")
 report=dict(schema="heptatorch.common1217.source-controls.v1",status="PASS_LOCAL_SOURCE_CONTROLS_ONLY" if args.local_only else "PASS_SOURCE_CONTROLS_ONLY",source_sha256=p.sha(candidate),functions=p.FUNCTIONS,source_proof=proof,local_controls=current,inherited_controls=inherited,inherited_process=process,inherited111_executions=0 if args.local_only else 1,corrupted_candidates=LOCAL_VARIANTS+(0 if args.local_only else 861),production_refusals=2*LOCAL_VARIANTS+(0 if args.local_only else 1722),all_inputs_unchanged=True,native_runtime_executed=False,numerical_qualification_transferred=False,full_pytorch_rewrite_complete=False)
 save(args.output,report);print(json.dumps({k:report[k] for k in ("status","functions","corrupted_candidates","production_refusals","inherited111_executions")},sort_keys=True),flush=True)
if __name__=="__main__":main()
