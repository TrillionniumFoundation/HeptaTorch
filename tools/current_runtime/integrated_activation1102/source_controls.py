#!/usr/bin/env python3
"""Lift every1083 and PReLU corruption onto the executing1102 bytes; inherited111 run only once."""
import argparse,importlib.util,json,re,subprocess,sys,time
from pathlib import Path
HERE=Path(__file__).resolve().parent
PARENT_LOCAL=143
PRELU_LOCAL=54
LOCAL_CONTROLS=PARENT_LOCAL+PRELU_LOCAL
def load(path,name):
 spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);sys.modules[name]=m
 exec(compile(path.read_bytes(),str(path),"exec",dont_inherit=True,optimize=0),m.__dict__);return m
def global_mutant(p,original,damaged,actual):
 if damaged==original[:-1]:return actual[:-1]
 if damaged==original+b"\n":return actual+b"\n"
 for invalid in (b"wrong_runtime",b"invalid_runtime",b"incorrect_runtime"):
  if damaged==original.replace(b"heptatorch_runtime",invalid,1):
   return p.replace(actual,b"heptatorch_runtime\n",invalid+b"\n")
 return None
def integrate_parent_body(p,name,body,flexible=False):
 result=body;changes=[]
 for fn,before,after,_,_ in p.integration_hooks():
  if fn!=name:continue
  if flexible and result.count(before)!=1 and fn in ("record_body","gradient_direct"):
   if fn=="record_body" and b"v378:u64" in before:
    pattern=rb"  v378:u64 = select\((\w+),v377,v363\)\n"
   elif fn=="gradient_direct":
    pattern=rb"  direct_edge:bool = bool.or\(v11,(\w+)\)\n"
   else:pattern=None
   p.need(pattern is not None,"only the declared shared membership can differ in a parent mutant")
   matches=list(re.finditer(pattern,result));p.need(len(matches)==1,"one actual damaged parent result")
   before=matches[0][0];prior=matches[0][1]
   if prior!=b"selu_or_previous":after=p.replace(after,b"bool.or(selu_or_previous,prelu_selected)",b"bool.or("+prior+b",prelu_selected)")
  result=p.replace(result,before,after);changes.append((before,after))
 alias=p.prelu_component().RENAMED.get(name,name)
 if alias!=name:
  before=("fn "+name+"(").encode();after=("fn "+alias+"(").encode()
  result=p.replace(result,before,after);changes.append((before,after))
 inverse=result
 for before,after in reversed(changes):inverse=p.replace(inverse,after,before)
 p.need(inverse==body,"every control lift restores the complete exact original mutant function")
 return alias,result
def lift_parent(p,parent,damaged,actual,label):
 top=global_mutant(p,parent,damaged,actual)
 if top is not None:return top
 old,new,rows=p.bodies(parent),p.bodies(damaged),p.bodies(actual)
 removed=set(old)-set(new);changed={n for n in old.keys()&new.keys() if old[n]!=new[n]}
 p.need(not(new.keys()-old.keys()) and len(removed|changed)==1,"one entire changed or removed parent function")
 name=next(iter(removed|changed))
 p.need(p.replace(parent,old[name],b"" if name in removed else new[name])==damaged,"all other parent bytes unchanged")
 target,expected=integrate_parent_body(p,name,old[name])
 p.need(rows[target]==expected,"entire actual1102 predecessor body before mutation")
 if name in removed:return p.replace(actual,rows[target],b"")
 target2,replacement=integrate_parent_body(p,name,new[name],True)
 p.need(target2==target,"same actual executing mutation target")
 return p.replace(actual,rows[target],replacement)
def lift_prelu(p,independent,damaged,actual,label,parent):
 top=global_mutant(p,independent,damaged,actual)
 if top is not None:return top
 m=p.prelu_component()
 for index,(name,before,after) in enumerate(m.EXTRA_HOOKS):
  if label=="remove-integration-"+str(index)+"-"+name:
   p.need(damaged==p.replace(independent,after,before),"entire original PReLU hook corruption")
   own=next(row for row in p.integration_hooks() if row[0]==name and row[3]==before and row[4]==after)
   return p.replace(actual,own[2],own[1])
 old,new,rows=p.bodies(independent),p.bodies(damaged),p.bodies(actual)
 removed=set(old)-set(new);changed={n for n in old.keys()&new.keys() if old[n]!=new[n]}
 p.need(not(new.keys()-old.keys()) and len(removed|changed)==1,"one entire original PReLU function mutation")
 name=next(iter(removed|changed))
 p.need(p.replace(independent,old[name],b"" if name in removed else new[name])==damaged,"all remaining component bytes unchanged")
 if name in m.RENAMED.values():
  original=next(k for k,v in m.RENAMED.items() if v==name)
  expected=p.replace(p.bodies(parent)[original],("fn "+original+"(").encode(),("fn "+name+"(").encode())
  p.need(name in removed and rows[name]==expected,"deletion of the actual complete previous1083 dispatch")
 else:p.need(rows[name]==old[name],"whole original numerical or dispatch body present unchanged")
 return p.replace(actual,rows[name],b"" if name in removed else new[name])
def local_variants(p,parent,candidate):
 ancestor,independent=p.standalone(parent);pm=p.base()
 controls=load(pm.HERE/"source_controls.py","actual1102_original1083_controls")
 originals=controls.local_variants(pm,ancestor,parent)
 p.need(len(originals)==PARENT_LOCAL,"all143 original four-layer mutations")
 results=[]
 for label,damaged,origin in originals:
  results.append(("parent1083/"+label,lift_parent(p,parent,damaged,candidate,label),
   dict(parent_mutant_sha256=p.sha(damaged),parent_source_sha256=p.sha(parent),original=origin,actual_complete_executing_source_mutated=True)))
 m=p.prelu_component();controls=load(m.HERE/"source_controls.py","actual1102_original_prelu_controls")
 originals=controls.corruptions(m,independent);p.need(len(originals)==PRELU_LOCAL,"all54 original PReLU mutations")
 for label,damaged in originals:
  results.append(("prelu/"+label,lift_prelu(p,independent,damaged,candidate,label,parent),
   dict(component_mutant_sha256=p.sha(damaged),component_source_sha256=p.sha(independent),actual_complete_executing_source_mutated=True)))
 p.need(len(results)==len({name for name,_,_ in results})==LOCAL_CONTROLS,"all197 unique original component mutations")
 return results

def interpret(p,fragment,environment):
 values=dict(environment)
 for line in fragment.decode().splitlines():
  match=re.fullmatch(r"  (\w+):(u64|bool) = (const|compare.eq|compare.ne|bool.or|select|int.add.wrap|call)\(([^)]*)\)(?: (\{.*\}))?",line)
  p.need(match is not None,"complete actual combined predicate instruction")
  target,typ,op,args,attributes=match.groups();p.need(target not in values,"unique actual predicate SSA")
  argv=[values[x] for x in args.split(",")] if args else []
  if op=="const":p.need(not argv and attributes is not None,"exact const ABI");result=json.loads(attributes)["value"]
  elif op in ("compare.eq","compare.ne"):
   p.need(len(argv)==2 and attributes is None,"exact comparison ABI")
   result=(argv[0]==argv[1]) if op=="compare.eq" else (argv[0]!=argv[1])
  elif op=="bool.or":
   p.need(len(argv)==2 and all(type(v) is bool for v in argv) and attributes is None,"exact bool union")
   result=argv[0] or argv[1]
  elif op=="select":
   p.need(len(argv)==3 and type(argv[0]) is bool and attributes is None,"exact select ABI")
   result=argv[1] if argv[0] else argv[2]
  elif op=="int.add.wrap":
   p.need(len(argv)==2 and all(type(v) is int for v in argv) and attributes is None,"exact word add")
   result=(argv[0]+argv[1])&((1<<64)-1)
  else:
   function=json.loads(attributes)["function"]
   if function=="dptr":
    p.need(argv==["Owner",23],"actual selected descriptor operands");result=4096
   else:
    p.need(function=="getw" and argv==["Owner",4136],"actual operation field read at descriptor+40")
    result=environment["__graph"]
  p.need(type(result) is (bool if typ=="bool" else int),"exact typed source result")
  values[target]=result
 return values
def shared_semantics(p,parent,candidate):
 pm=p.base();rows=p.bodies(candidate);cases=0;hooks=p.integration_hooks()
 for name,_,after,prefix,_,_ in pm.selu_hooks():
  fragment=prefix+after
  if name in ("record_body","gradient_direct"):
   item=next(r for r in hooks if r[0]==name and (name!="record_body" or b"v378:u64" in r[1]))
   fragment=p.replace(fragment,item[1],item[2])
  p.need(rows[name].count(fragment)==1,"actual whole composed three-operation membership prefix")
  operation=next(r[2] for r in pm.component("selu").HOOKS if r[0]==name)
  for graph in range(81):
   for inherited in (False,True):
    for other in (False,True):
     env={operation:graph,"mish_or_previous":inherited,"v377":37,"v363":19,"v11":other,"v352":other}
     observed=interpret(p,fragment,env);union=inherited or graph in (75,76,77)
     if name=="record_body":p.need(observed["v378"]==(37 if union else 19),"actual Saved input union includes PReLU")
     elif name=="gradient_direct":p.need(observed["direct_edge"]==(other or union),"actual direct-edge union includes PReLU")
     else:p.need(observed["owned_contribution"]==(other or inherited or graph in (75,76)),"old owned hook preserved; PReLU uses its earlier explicit layout branch")
     cases+=1
 for name,_,after,prefix,_,_ in pm.selu_extra_hooks():
  fragment=prefix+after;p.need(rows[name].count(fragment)==1,"complete inherited layout/preservation source block")
  for graph in range(81):
   for first in (False,True):
    for second in (False,True):
     if name=="scalar_previous_incoming_mark_preserve_targets":
      observed=interpret(p,fragment,dict(v61=graph,mish_preserve_previous=first,mish_preserve_selected=second))
      p.need(observed["v63"]==(first or second or graph in (75,76)),"unchanged actual older contribution preservation")
     else:
      observed=interpret(p,fragment,dict(lgo=graph,mish_or_tanhshrink_layout=first,elu_graph_match=second))
      p.need(observed["silu_or_elu_layout"]==(first or second or graph==76),"unchanged SELU-only same-shape layout")
     cases+=1
 weight=next(r for r in hooks if r[0]=="record_body" and b"v381:u64" in r[1])[2]
 p.need(rows["record_body"].count(weight)==1,"actual second-parent Saved-weight source")
 for graph in range(81):
  for old_enabled in (False,True):
   for previous in (19,23):
    observed=interpret(p,weight,dict(logsigmoid_selected=old_enabled,prelu_selected=graph==77,v377=37,logsigmoid_previous_save_b=previous))
    p.need(observed["v381"]==(37 if old_enabled or graph==77 else previous),"actual Saved-weight union")
    cases+=1
 merge=next(r for r in hooks if r[0]=="native_incoming_mark_merge_preserve_targets")[2]
 p.need(rows["native_incoming_mark_merge_preserve_targets"].count(merge)==1,"actual complete PReLU merge preservation block")
 for graph in range(81):
  for previous in (0,1):
   observed=interpret(p,merge,dict(select_other=previous,zero_select=0,select_s="Owner",select_node=23,__graph=graph))
   p.need(observed["mul_preserve"]==(bool(previous) or graph==77),"actual selected operation and preservation union")
   cases+=1
 p.need(cases==2106,"every graph0..80 combined membership truth assignment")
 return dict(status="PASS_ACTUAL_SOURCE_MEMBERSHIP_INTERPRETATION_ONLY",cases=cases,graph_domain=[0,80],
  source_sha256=p.sha(candidate),native_runtime_executed=False)
def run_local(p,parent,candidate):
 common,_=p.standalone(parent);pm=p.base()
 refresh=pm.component("refresh");guard=load(refresh.HERE/"guard_controls.py","actual1102_frozen_refresh_guards")
 refresh_report=guard.observe(refresh,common,candidate)
 metadata=pm.component("metadata");guard=load(metadata.HERE/"guard_controls.py","actual1102_frozen_metadata_guards")
 metadata_report=guard.observe(metadata,common,candidate)
 prelu=p.prelu_component();abi=load(prelu.HERE/"check_source_abi.py","actual1102_complete_source_interfaces").observe(p,candidate)
 memberships=shared_semantics(p,parent,candidate);rows=[]
 for name,damaged,origin in local_variants(p,parent,candidate):
  p.need(damaged!=candidate,"actual complete executing-source damage");refusals=0
  for reader in (lambda:p.recover_parent(damaged),lambda:p.verify_parent(parent,damaged)):
   try:reader()
   except (ValueError,KeyError):refusals+=1
   else:raise AssertionError("damaged executing source admitted: "+name)
  rows.append(dict(name=name,sha256=p.sha(damaged),origin=origin,rejected_by_production_readers=refusals))
 p.need(len(rows)==LOCAL_CONTROLS and all(r["rejected_by_production_readers"]==2 for r in rows),"all197/394 original source controls")
 return dict(status="PASS_LOCAL_SOURCE_CONTROLS_ONLY",source_sha256=p.sha(candidate),functions=p.FUNCTIONS,
  corrupted_candidates=LOCAL_CONTROLS,production_refusals=2*LOCAL_CONTROLS,controls=rows,
  refresh_guards=refresh_report,metadata_guards=metadata_report,shared_membership=memberships,static_interfaces=abi,
  all_original1083_and_prelu_corruptions_lifted_to_actual_source=True,native_runtime_executed=False)

def main():
 parser=argparse.ArgumentParser(description=__doc__)
 for name in ("parent-source","fixed858-source","output"):parser.add_argument("--"+name,type=Path,required=True)
 parser.add_argument("--local-only",action="store_true");args=parser.parse_args()
 if not(sys.flags.isolated and sys.flags.no_site and not sys.flags.optimize and sys.version_info[:2]==(3,12)):
  raise ValueError("isolated unoptimized CPython3.12 source controls")
 p=load(HERE/"project.py","actual1102_production_project");watched=p.verify_inputs()
 parent=p.read(args.parent_source.resolve(strict=True),p.PARENT)
 fixed=p.read(args.fixed858_source.resolve(strict=True),p.FIXED858)
 candidate=p.apply_extension(parent);proof=p.verify_parent(parent,candidate);local=run_local(p,parent,candidate)
 args.output.parent.mkdir(parents=True,exist_ok=True)
 with args.output.with_name(args.output.name+".local.json").open("x") as f:
  json.dump(local,f,sort_keys=True,indent=2);f.write("\n")
 print(json.dumps(dict(stage="actual1102-combined-local-controls",mutants=LOCAL_CONTROLS,
  production_refusals=2*LOCAL_CONTROLS,membership_cases=2106)),flush=True)
 inherited=None;process=None
 if not args.local_only:
  directory=args.output.parent/"inherited-source-controls";directory.mkdir(parents=True,exist_ok=False)
  original1063=p.base().recover_parent(parent);module1063=p.base().base()
  original1056=module1063.recover_parent(original1063)
  parent_path=directory/"original1056.hepta";parent_path.write_bytes(original1056);report=directory/"report.json"
  argv=[sys.executable,"-I","-S","-B",str(module1063.HERE/"source_controls.py"),
        "--parent-source",str(parent_path),"--fixed858-source",str(args.fixed858_source),"--output",str(report)]
  started=time.monotonic()
  with (directory/"stdout").open("xb") as out,(directory/"stderr").open("xb") as err:
   child=subprocess.run(argv,cwd=p.ROOT,stdin=subprocess.DEVNULL,stdout=out,stderr=err,timeout=7200,check=False)
  process=dict(argv=argv,cwd=str(p.ROOT),exit_code=child.returncode,seconds=time.monotonic()-started,
   stdout_EOF=True,stderr_EOF=True,stdout_sha256=p.sha((directory/"stdout").read_bytes()),
   stderr_sha256=p.sha((directory/"stderr").read_bytes()))
  (directory/"process.json").write_text(json.dumps(process,sort_keys=True,indent=2)+"\n")
  p.need(child.returncode==0,"entire inherited111 source controls execute once")
  inherited=json.loads(p.read(report.resolve(strict=True)))
  p.need(inherited["status"]=="PASS_SOURCE_CONTROLS_ONLY" and inherited["source_sha256"]==p.COMMON1063
   and inherited["functions"]==1063 and inherited["corrupted_candidates"]==111
   and inherited["production_refusals"]==222 and inherited["all_inputs_unchanged"] is True
   and parent_path.read_bytes()==original1056,"all original111/222 controls and original parent bytes")
 p.need(all(p.read(path)==raw for path,raw in watched.items()),"every source unchanged after controls")
 result=dict(schema="heptatorch.integrated-activation1102.source-controls.v1",
  status="PASS_LOCAL_SOURCE_CONTROLS_ONLY" if args.local_only else "PASS_SOURCE_CONTROLS_ONLY",
  source_sha256=p.sha(candidate),functions=p.FUNCTIONS,source_proof=proof,local_controls=local,
  inherited_controls=inherited,inherited_process=process,inherited111_executions=0 if args.local_only else 1,
  inherited_corrupted_candidates=0 if args.local_only else 111,
  corrupted_candidates=LOCAL_CONTROLS+(0 if args.local_only else 111),
  production_refusals=2*LOCAL_CONTROLS+(0 if args.local_only else 222),all_inputs_unchanged=True,
  native_runtime_executed=False,Torch_executed=False,numerical_qualification_transferred=False,
  full_pytorch_rewrite_complete=False)
 with args.output.open("x") as f:json.dump(result,f,sort_keys=True,indent=2);f.write("\n")
 print(json.dumps({key:result[key] for key in ("status","source_sha256","functions","corrupted_candidates",
  "production_refusals","inherited111_executions")}),flush=True)
if __name__=="__main__":main()
