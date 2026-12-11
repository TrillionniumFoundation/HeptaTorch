#!/usr/bin/env python3
"""Original50 Expm and24 preserve mutations plus5 whole-composition controls."""
import argparse,importlib.util,json,lzma,re,subprocess,sys,time,types
from pathlib import Path
HERE=Path(__file__).resolve().parent
LOCAL_VARIANTS=79
PARENT_VARIANTS=861
def load(path,name):
 spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);sys.modules[name]=m
 exec(compile(path.read_bytes(),str(path),"exec",dont_inherit=True,optimize=0),m.__dict__);return m
def save(path,value):
 with path.open("x") as f:json.dump(value,f,sort_keys=True,indent=2,allow_nan=False);f.write("\n")
def refused(call):
 try:call()
 except (ValueError,AssertionError,KeyError,TypeError):return True
 return False
def originals(p):
 expm=p.extension("expm1");repair=p.extension("preserve")
 for m in (expm,repair):m.read(m.HERE/"source_controls.py",m.contract()["local_inputs"]["source_controls.py"])
 return expm,repair,load(expm.HERE/"source_controls.py","expm1186_original50"),load(repair.HERE/"source_controls.py","expm1186_original24")
def actual_hooks(p,parent):
 expm=p.extension("expm1");old=p.bodies(parent);rows=[]
 for name,before,after in expm.HOOKS:
  pattern=(rb"  v402:u64 = select\((\w+),v377,v365\)\n" if name=="record_body"
   else rb"  direct_edge:bool = bool.or\(v11,(\w+)\)\n")
  found=list(re.finditer(pattern,old[name]));p.need(len(found)==1,"one current predecessor membership instruction")
  current,prior=found[0][0],found[0][1]
  original=b"save_output" if name=="record_body" else b"celu_or_previous"
  token=b"bool.or("+original+b",expm1_"
  replacement=b"bool.or("+prior+b",expm1_"
  p.need(after.count(token)==1,"one original Expm predecessor operand")
  changed=after.replace(token,replacement,1)
  _,body=expm.integrate_body(name,old[name],flexible=True)
  p.need(old[name].replace(current,changed,1)==body,"entire original flexible integration agrees")
  rows.append((name,current,changed,prior.decode()))
 return rows
def variants(p,parent,candidate,standalone):
 expm,repair,xc,rc=originals(p);hooks=actual_hooks(p,parent)
 proxy=types.SimpleNamespace(**expm.__dict__);proxy.HOOKS=tuple((n,a,b) for n,a,b,_ in hooks)
 first=xc.variants(proxy,candidate);p.need(len(first)==50,"every original50 Expm mutation")
 repair_proxy=types.SimpleNamespace(**repair.__dict__)
 def actual_parent_marker(path,pin=None):
  if Path(path)==repair.HERE/"parent-marker.hepta":
   p.need(pin is None,"the original variant performs an unpinned complete old-marker restore")
   return p.read(p.HERE/"before"/(p.TARGET+".hepta"))
  return repair.read(path,pin)
 repair_proxy.read=actual_parent_marker
 second=rc.variants(repair_proxy,candidate);p.need(len(second)==24,"every original24 preserve mutation")
 for label,raw in first:yield "expm1/"+label,raw,False,False,False
 for label,raw,semantic,parser in second:yield "preserve/"+label,raw,semantic,parser,("duplicate-" in label)
 yield "composition/entire-added-layer-erased",parent,False,False,False
 yield "composition/standalone1104-substituted",standalone,False,False,False
 actual=p.bodies(candidate);old=p.bodies(standalone);current=p.bodies(parent)
 for name,alias in p.RENAMED.items():
  expected=p.once(current[name],("fn "+name+"(").encode(),("fn "+alias+"(").encode())
  p.need(actual[alias]==expected,"complete current predecessor retained under its required alias")
  if actual[alias]!=old[alias]:
   yield "composition/stale-standalone-"+alias,p.once(candidate,actual[alias],old[alias]),False,False,False
  else:
   p.need(actual[alias]==old[alias] and current[name]!=actual[alias],"identical predecessor body remains a positive identity")
   yield "composition/required-alias-binding-removed-"+alias,p.once(candidate,actual[alias],current[name]),False,False,True
def membership(p,parent,candidate):
 _,_,xc,_=originals(p);rows=p.bodies(candidate);before=p.bodies(parent);count=0
 for name,old,fragment,prior in actual_hooks(p,parent):
  p.need(rows[name].count(fragment)==1,"entire executing membership fragment")
  for graph in list(range(96))+[(1<<64)-1]:
   for previous in (False,True):
    for other in (False,True):
     env={"v357":graph,"v6":graph,prior:previous,"v11":other,"v377":37,"v365":19}
     actual=xc.interpret(fragment,env)
     if name=="record_body":p.need(actual["v402"]==(37 if previous or graph==82 else 19),"only new output-Saved82 domain")
     else:p.need(actual["direct_edge"]==bool(other or previous or graph==82),"only new direct82 domain")
     count+=1
  if name=="record_body":p.need(before[name].split(old)[0]==rows[name].split(fragment)[0],"all current input-Saved predicates unchanged")
 return dict(status="PASS_COMPLETE_ACTUAL_EXPM_MEMBERSHIP_ONLY",cases=count,
  input_saved_predicates_unchanged=True,current_predecessor_preserved=True)
def contract_controls(p):
 raw=p.read(p.HERE/"source-contract.json");value=json.loads(raw);items=[]
 actions=[
  ("unknown-field",lambda q:q.update(unbound_extra=True)),
  ("wrong-source",lambda q:q.update(source_sha256=p.PARENT)),
  ("missing-local-source",lambda q:q["local_inputs"].pop("project.py")),
  ("wrong-count",lambda q:q.update(functions=1104)),
  ("wrong-parent",lambda q:q.update(parent_source_sha256=p.SOURCE)),
  ("wrong-wire",lambda q:q["operation"].update(wire=65562)),
  ("missing-preserve-component",lambda q:q["components"].pop("preserve")),
  ("old-parameter-limit",lambda q:q.update(original_parameter_limit=17))]
 original=p.read
 for label,change in actions:
  modified=json.loads(raw);change(modified);encoded=(json.dumps(modified,sort_keys=True,indent=2)+"\n").encode()
  def substitute(path,pin=None):
   if Path(path)==p.HERE/"source-contract.json":return encoded
   return original(path,pin)
  p.read=substitute
  try:rejected=refused(p.contract)
  finally:p.read=original
  p.need(rejected,"whole candidate contract refuses "+label);items.append(dict(name=label,sha256=p.sha(encoded),refused=True))
 p.need(original(p.HERE/"source-contract.json")==raw,"source contract remains unchanged")
 return items
def local(p,parent,candidate,output):
 output=Path(output);output.parent.mkdir(parents=True,exist_ok=True)
 directory=output.parent/(output.stem+"-local");directory.mkdir(exist_ok=False)
 p.need(p.apply_extension(parent)==candidate and p.recover_parent(candidate)==parent,"whole positive current parent inverse")
 standalone,provenance=p.standalone_source(parent);p.dependency_closure(candidate,standalone);p.generic_parse(candidate)
 expm,repair,xc,rc=originals(p)
 marker=load(HERE/"marker_model.py","expm1186_complete_actual_marker_model")
 positive=marker.check(p,candidate)
 p.need(positive["complete_body_cases"]==24832 and not positive["native_runtime_executed"],"all original complete marker decisions only")
 memberships=membership(p,parent,candidate)
 abi=load(expm.HERE/"check_source_abi.py","expm1186_original_complete_changed_ABI").observe(p,candidate)
 mutants=directory/"mutants";mutants.mkdir();records=[];labels=set();seen=set();semantic_count=0
 for index,(label,bad,semantic,parser_required,ssa_required) in enumerate(variants(p,parent,candidate,standalone)):
  p.need(label not in labels and bad!=candidate,"all original and composition mutation roles")
  labels.add(label);seen.add(p.sha(bad));packed=lzma.compress(bad,format=lzma.FORMAT_XZ,preset=0)
  p.need(lzma.decompress(packed)==bad,"entire original damaged source retained")
  path=mutants/("%03d.xz"%index);path.write_bytes(packed)
  results=[refused(lambda:p.recover_parent(bad)),refused(lambda:p.verify_parent(parent,bad))]
  p.need(all(results),"both complete production source gates refuse "+label)
  row=dict(name=label,source_sha256=p.sha(bad),bytes=len(bad),archive=str(path),
   archive_sha256=p.sha(packed),archive_bytes=len(packed),production_refusals=2)
  if semantic:
   p.need(refused(lambda:marker.check(p,bad,compact=True)),"complete actual marker semantics refuse "+label)
   semantic_count+=1;row["original_marker_model_refused"]=True
  if ssa_required:
   p.need(refused(lambda:p.generic_parse(bad)),"original complete SSA rejects "+label);row["full_global_ssa_refused"]=True
  if parser_required:
   try:p.builder().parse_source(bad)
   except ValueError as exc:p.need("block exceeds parameter limit" in str(exc),"original fixed16 parser error retained")
   else:raise AssertionError("original fixed17 negative boundary admitted")
   row["original17_parameter_control_refused"]=True
  records.append(row)
 p.need(len(records)==LOCAL_VARIANTS and semantic_count==17,"all50+24+5 mutation invocations and17 semantic refusals")
 old_contracts=rc.contract_controls(repair,repair.recover_parent(standalone))
 p.need(len(old_contracts)==8,"all original8 preserve contract refusals")
 current_contracts=contract_controls(p)
 result=dict(status="PASS_LOCAL_SOURCE_CONTROLS_ONLY",source_sha256=p.SOURCE,functions=p.FUNCTIONS,
  corrupted_candidates=LOCAL_VARIANTS,production_refusals=2*LOCAL_VARIANTS,
  distinct_corrupted_source_images=len(seen),component_mutation_invocations=dict(expm1=50,preserve=24,composition=5),
  duplicate_envelope_mutations_preserved_as_original_roles=True,controls=records,
  semantic_mutations_refused=semantic_count,original_preserve_contract_controls=old_contracts,
  current_contract_controls=current_contracts,complete_marker_model=positive,actual_shared_membership=memberships,
  static_interfaces=abi,standalone_component_provenance=provenance,
  all_original_kernel_body_bytes_unchanged=True,native_runtime_executed=False,Torch_executed=False,
  inherited861_executed=False,numerical_qualification_transferred=False)
 save(directory/"report.json",result);return result
def main():
 a=argparse.ArgumentParser(description=__doc__)
 for name in ("parent-source","fixed858-source","output"):a.add_argument("--"+name,type=Path,required=True)
 a.add_argument("--local-only",action="store_true");args=a.parse_args()
 if not(sys.flags.isolated and sys.flags.no_site and not sys.flags.optimize and sys.version_info[:2]==(3,12)):
  raise ValueError("fixed isolated unoptimized CPython3.12")
 p=load(HERE/"project.py","expm1186_complete_source_controls");watched=p.verify_inputs()
 parent=p.read(args.parent_source.resolve(strict=True),p.PARENT);p.read(args.fixed858_source.resolve(strict=True),p.FIXED858)
 candidate=p.apply_extension(parent);current=local(p,parent,candidate,args.output);inherited=process=None
 save(args.output.with_suffix(".local.json"),current)
 print(json.dumps(dict(stage="expm1186-local-controls",status=current["status"],corrupted_candidates=LOCAL_VARIANTS,
  production_refusals=2*LOCAL_VARIANTS)),flush=True)
 if not args.local_only:
  old=p.base();prior=old.recover_parent(parent);directory=args.output.parent/(args.output.stem+"-inherited-final1177")
  directory.mkdir(parents=True,exist_ok=False);source=directory/"owned1177.hepta";source.write_bytes(prior)
  argv=[sys.executable,"-I","-S","-B",str(old.HERE/"source_controls.py"),"--parent-source",str(source),
   "--fixed858-source",str(args.fixed858_source.resolve(strict=True)),"--output",str(directory/"report.json")]
  begin=time.monotonic();stdout=directory/"stdout";stderr=directory/"stderr"
  with stdout.open("xb") as out,stderr.open("xb") as err:
   child=subprocess.run(argv,cwd=p.ROOT,stdin=subprocess.DEVNULL,stdout=out,stderr=err,timeout=7200,check=False)
  process=dict(argv=argv,cwd=str(p.ROOT),exit_code=child.returncode,seconds=time.monotonic()-begin,
   timeout_seconds=7200,timed_out=False,stdout_EOF=True,stderr_EOF=True,
   stdout_bytes=stdout.stat().st_size,stdout_sha256=p.sha(stdout.read_bytes()),
   stderr_bytes=stderr.stat().st_size,stderr_sha256=p.sha(stderr.read_bytes()))
  save(directory/"process.json",process);p.need(child.returncode==0 and source.read_bytes()==prior,"complete original861 source controls")
  inherited=json.loads((directory/"report.json").read_bytes())
  p.need(inherited["status"]=="PASS_SOURCE_CONTROLS_ONLY" and inherited["source_sha256"]==p.PARENT
   and inherited["corrupted_candidates"]==861 and inherited["production_refusals"]==1722
   and inherited["inherited111_executions"]==1 and inherited["all_inputs_unchanged"],"entire inherited861 and original111 exactly once")
 p.need(all(p.read(path)==raw for path,raw in watched.items()),"all physical production source bytes unchanged")
 result=dict(schema="heptatorch.integrated1186-expm1.source-controls.v1",
  status="PASS_LOCAL_SOURCE_CONTROLS_ONLY" if args.local_only else "PASS_SOURCE_CONTROLS_ONLY",
  source_sha256=p.SOURCE,functions=p.FUNCTIONS,local_controls=current,inherited_controls=inherited,inherited_process=process,
  corrupted_candidates=LOCAL_VARIANTS+(0 if args.local_only else PARENT_VARIANTS),
  production_refusals=2*(LOCAL_VARIANTS+(0 if args.local_only else PARENT_VARIANTS)),
  inherited111_executions=0 if args.local_only else 1,all_inputs_unchanged=True,
  native_runtime_executed=False,numerical_qualification_transferred=False,full_pytorch_rewrite_complete=False)
 save(args.output,result);print(json.dumps({k:result[k] for k in ("status","functions","corrupted_candidates","production_refusals","inherited111_executions")},sort_keys=True),flush=True)
if __name__=="__main__":main()
