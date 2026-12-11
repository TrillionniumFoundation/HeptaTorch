#!/usr/bin/env python3
"""Original Saved29 plus explicit-view22 plus3 composition controls.
One original807 ancestor execution; all actual component model predicates retained.
"""
import argparse,ast,copy,importlib.util,json,lzma,re,subprocess,sys,time
from pathlib import Path
HERE=Path(__file__).resolve().parent
LOCAL_VARIANTS=54
SOURCE="9e65a4c25fd460a340ff76867eb41c07ae8d00bc1a04f8c4c5bd77ad73d6fe36"
PARENT="3d93d169de26d3727d8b6477ecb98c516437d0df5d2c59fa26d7f4f24f244861"
SAVED_SOURCE="f3c9f99f35d3c2d2649e6e8adceb97bf1cc55040760db312730a3f69b59adb31"
VIEW_SOURCE="bebd8739a83bedb538d27ced1a47e2afedfe647c70d6aa38bbcdfc63aa1dacfa"
def load(path,name):
 spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);sys.modules[name]=m
 exec(compile(path.read_bytes(),str(path),"exec",dont_inherit=True,optimize=0),m.__dict__);return m
def save(path,value):
 with path.open("x") as f:json.dump(value,f,sort_keys=True,indent=2,allow_nan=False);f.write("\n")
def rejected(call):
 try:call()
 except (ValueError,AssertionError,KeyError,TypeError):return True
 return False

def components(p):
 saved=p.extension("saved");view=p.extension("view")
 p.need(saved.SOURCE==SAVED_SOURCE and view.SOURCE==VIEW_SOURCE and saved.PARENT==view.PARENT==PARENT,"exact two original components and shared parent")
 p.need(saved.CHANGED=={"view_previous_record","binary_saved_needed","binary_saved_audit"} and view.CHANGED=={"inspect_command"},"original disjoint component variant domains")
 for component in (saved,view):
  component.read(component.HERE/"source_controls.py",component.contract()["local_inputs"]["source_controls.py"])
 sc=load(saved.HERE/"source_controls.py","combined1177_original_saved_controls")
 vc=load(view.HERE/"source_controls.py","combined1177_original_view_controls")
 return saved,view,sc,vc
def variants(p,candidate):
 saved,view,sc,vc=components(p)
 sr=list(sc.variants(saved,candidate));vr=list(vc.variants(view,candidate))
 p.need(len(sr)==29 and len(vr)==22,"original29 and22 variant generators")
 for label,raw,strict,semantic in sr:yield "saved/"+label,raw,strict,"saved" if semantic else None
 for label,raw,strict,semantic in vr:yield "view/"+label,raw,strict,semantic
 parent=p.recover_parent(candidate);now=p.bodies(candidate);before=p.bodies(parent)
 saved_only=candidate.replace(now["inspect_command"],before["inspect_command"],1)
 view_only=candidate
 for name in sorted(saved.CHANGED):view_only=view_only.replace(now[name],before[name],1)
 p.need(p.sha(saved_only)==SAVED_SOURCE and p.sha(view_only)==VIEW_SOURCE,"complete component projections")
 all_restored=view_only.replace(now["inspect_command"],before["inspect_command"],1)
 p.need(all_restored==parent and p.sha(parent)==PARENT,"whole four-body inverse")
 yield "composition/getter-erased",saved_only,False,"both"
 yield "composition/Saved-layer-erased",view_only,False,"saved"
 yield "composition/all-four-erased",all_restored,False,"saved-and-history"
def original_contract_controls(p,saved,sc):
 raw=saved.read(saved.HERE/"source_controls.py",saved.contract()["local_inputs"]["source_controls.py"])
 tree=ast.parse(raw);fn=next(n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=="local")
 start=next(i for i,n in enumerate(fn.body) if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=="original_read" for t in n.targets))
 end=next(i for i,n in enumerate(fn.body[start:],start) if isinstance(n,ast.Expr) and isinstance(n.value,ast.Call) and any(isinstance(a,ast.Constant) and a.value=="sealed contract never changed" for a in n.value.args))
 body=copy.deepcopy(fn.body[start:end+1])
 original_ast=ast.dump(ast.Module(body=fn.body[start:end+1],type_ignores=[]),include_attributes=False)
 p.need(ast.dump(ast.Module(body=body,type_ignores=[]),include_attributes=False)==original_ast,"original five-contract-control AST unchanged")
 args=ast.arguments(posonlyargs=[],args=[ast.arg(arg="p")],vararg=None,kwonlyargs=[],kw_defaults=[],kwarg=None,defaults=[])
 wrapper=ast.FunctionDef(name="preserved_contract_controls",args=args,body=body+[ast.Return(value=ast.Name(id="contracts",ctx=ast.Load()))],decorator_list=[],returns=None,type_comment=None,type_params=[])
 module=ast.fix_missing_locations(ast.Module(body=[wrapper],type_ignores=[]));env=dict(sc.__dict__)
 exec(compile(module,str(saved.HERE/"source_controls.py"),"exec",dont_inherit=True,optimize=0),env)
 rows=env["preserved_contract_controls"](saved)
 p.need(len(rows)==5 and all(r["refused"] for r in rows),"all five original Saved contract refusals")
 return dict(rows=rows,count=5,source_sha256=p.sha(raw),unchanged_AST_sha256=p.sha(original_ast.encode()))
def combined_contract_controls(p):
 original=p.read;before=original(p.HERE/"source-contract.json");value=json.loads(before);rows=[]
 for label,record in [("wrong-source",dict(value,source_sha256=PARENT)),("wrong-count",dict(value,functions=1173)),("unknown-field",dict(value,undeclared_component=True))]:
  raw=(json.dumps(record,sort_keys=True,indent=2)+"\n").encode()
  def substitute(path,pin=None):
   if Path(path)==p.HERE/"source-contract.json":return raw
   return original(path,pin)
  p.read=substitute
  try:refusal=rejected(p.contract)
  finally:p.read=original
  p.need(refusal,"complete combined contract refuses "+label);rows.append(dict(label=label,sha256=p.sha(raw),refused=True))
 p.need(original(p.HERE/"source-contract.json")==before,"complete contract remains unchanged")
 return rows
def local(p,parent,candidate,output):
 output=Path(output)
 p.need(p.SOURCE==SOURCE and p.PARENT==PARENT and p.FUNCTIONS==1177,"one complete merged candidate identity")
 p.need(p.construct(parent)==candidate and p.recover_parent(candidate)==parent,"positive four-body source inverse")
 p.generic_parse(candidate);saved,view,sc,vc=components(p)
 for component,names in ((saved,("accessor_model.py",)),(view,("history_model.py","case804_model.py"))):
  for name in names:component.read(component.HERE/name,component.contract()["local_inputs"][name])
 sm=load(saved.HERE/"accessor_model.py","combined1177_original_saved_actual_HIA")
 hm=load(view.HERE/"history_model.py","combined1177_original_view_actual_HIA")
 cm=load(view.HERE/"case804_model.py","combined1177_original804_actual_HIA")
 directory=output.parent/(output.stem+"-local");directory.mkdir(parents=True,exist_ok=False)
 positive=sm.check(saved,candidate)
 p.need(positive["cases"]==545 and positive["counts"]=={"operation_slots":352,"record_release":88,"accessor_refusals":44,"audit_refusals":44,"consume_and_release":10,"bind_refusals":7},"all545 original Saved decisions and exact counters")
 p.need(positive["source_control_only"] and not positive["whole_Owner_allocator_executed"] and not positive["transaction_rollback_executed"],"original Saved source-model boundaries")
 save(directory/"positive-saved-model.json",positive)
 history=hm.check(view,candidate,directory/"positive-history-model.json")
 original804=cm.check(view,candidate,directory/"positive-case804-model.json")
 p.need(history["original_physical_owner_cases"]==15 and history["extra_route_and_error_controls"]==19,"all15 original physical Owners and19 route/error controls")
 p.need(original804["original_frames"]==56 and original804["plain_metadata_frames"]==16,"complete original804 frames and metadata Owners")
 p.need(not history["native_executed"] and not original804["native_executed"],"original source models are not native execution")
 observer=vc.observer_controls(view,directory)
 mutants=directory/"mutants";mutants.mkdir();rows=[];seen=set();labels=set()
 for index,(label,raw,strict,semantic) in enumerate(variants(p,candidate)):
  p.need(label not in labels and raw!=candidate and p.sha(raw) not in seen,"54 distinct complete corrupted sources")
  labels.add(label);seen.add(p.sha(raw));packed=lzma.compress(raw,format=lzma.FORMAT_XZ,preset=0)
  p.need(lzma.decompress(packed)==raw,"entire complete mutant preserved")
  path=mutants/("%03d.xz"%index);path.write_bytes(packed)
  refusals=[rejected(lambda:p.recover_parent(raw)),rejected(lambda:p.verify_parent(parent,raw))]
  p.need(all(refusals),"both production gates reject "+label)
  parsed=rejected(lambda:p.generic_parse(raw)) if strict else None
  if strict:p.need(parsed,"original parser/global SSA/ABI rejects "+label)
  sr=sc.rejected(lambda:sm.check(saved,raw)) if semantic in ("saved","saved-and-history") else None
  hr=vc.rejected(lambda:hm.check(view,raw)) if semantic in ("history","both","saved-and-history") else None
  cr=vc.rejected(lambda:cm.check(view,raw)) if semantic=="both" else None
  if semantic in ("saved","saved-and-history"):p.need(sr,"original Saved model rejects "+label)
  if semantic in ("history","both","saved-and-history"):p.need(hr is not None,"original physical history model rejects "+label)
  if semantic=="both":p.need(cr is not None,"original case804 model rejects "+label)
  rows.append(dict(name=label,source_sha256=p.sha(raw),bytes=len(raw),archive=str(path),archive_sha256=p.sha(packed),archive_bytes=len(packed),
   production_refusals=2,parser_or_global_SSA_refused=parsed,saved_model_refused=sr,history_model_refusal=hr,case804_model_refusal=cr))
 p.need(len(rows)==len(seen)==54,"all54 complete distinct damaged candidates")
 p.need(sum(r["name"].startswith("saved/") and r["saved_model_refused"] is True for r in rows)==14,"all14 original Saved semantic refusals")
 old_contracts=original_contract_controls(p,saved,sc);new_contracts=combined_contract_controls(p)
 result=dict(status="PASS_LOCAL_SOURCE_CONTROLS_ONLY",source_sha256=p.sha(candidate),functions=p.FUNCTIONS,
  corrupted_candidates=54,production_refusals=108,component_variants=dict(saved=29,view=22,composition=3),rows=rows,
  source_decision_model=positive,actual_history_model=history,actual_case804_model=original804,observer_controls=observer,
  preserved_saved_contract_controls=old_contracts,combined_contract_controls=new_contracts,original_saved_semantic_refusals=14,
  all_original_component_model_predicates_executed=True,native_runtime_executed=False,Torch_executed=False,
  whole_packet_native_rollback_executed=False,numerical_qualification_transferred=False)
 save(directory/"report.json",result);return result
def main():
 a=argparse.ArgumentParser(description=__doc__)
 for n in ("parent-source","fixed858-source","output"):a.add_argument("--"+n,type=Path,required=True)
 a.add_argument("--local-only",action="store_true");args=a.parse_args()
 if not(sys.flags.isolated and sys.flags.no_site and not sys.flags.optimize and sys.version_info[:2]==(3,12)):
  raise ValueError("fixed isolated unoptimized CPython3.12")
 p=load(HERE/"project.py","combined1177_complete_source_controls");watched=p.verify_inputs()
 parent=p.read(args.parent_source.resolve(strict=True),p.PARENT);p.read(args.fixed858_source.resolve(strict=True),p.FIXED858)
 candidate=p.apply_extension(parent);proof=p.verify_parent(parent,candidate)
 args.output.parent.mkdir(parents=True,exist_ok=True);current=local(p,parent,candidate,args.output)
 save(args.output.with_suffix(".local.json"),current)
 print(json.dumps(dict(stage="combined1177-local-controls",status=current["status"],
  corrupted_candidates=LOCAL_VARIANTS,production_refusals=2*LOCAL_VARIANTS)),flush=True)
 inherited=None;process=None
 if not args.local_only:
  old=p.base();prior_parent=old.recover_parent(parent)
  directory=args.output.parent/(args.output.stem+"-inherited-owned-view1177");directory.mkdir(parents=True,exist_ok=False)
  source=directory/"parent-layout1177.hepta";source.write_bytes(prior_parent)
  argv=[sys.executable,"-I","-S","-B",str(old.HERE/"source_controls.py"),"--parent-source",str(source),
   "--fixed858-source",str(args.fixed858_source.resolve(strict=True)),"--output",str(directory/"report.json")]
  start=time.monotonic();stdout=directory/"stdout";stderr=directory/"stderr"
  with stdout.open("xb") as out,stderr.open("xb") as err:
   child=subprocess.run(argv,cwd=p.ROOT,stdin=subprocess.DEVNULL,stdout=out,stderr=err,timeout=7200,check=False)
  process=dict(argv=argv,cwd=str(p.ROOT),exit_code=child.returncode,seconds=time.monotonic()-start,
   timeout_seconds=7200,timed_out=False,stdout_EOF=True,stderr_EOF=True,
   stdout_bytes=stdout.stat().st_size,stdout_sha256=p.sha(stdout.read_bytes()),
   stderr_bytes=stderr.stat().st_size,stderr_sha256=p.sha(stderr.read_bytes()))
  save(directory/"process.json",process)
  p.need(child.returncode==0 and source.read_bytes()==prior_parent,"all actual inherited807 controls")
  inherited=json.loads((directory/"report.json").read_bytes())
  p.need(inherited["status"]=="PASS_SOURCE_CONTROLS_ONLY" and inherited["source_sha256"]==p.PARENT
   and inherited["corrupted_candidates"]==807 and inherited["production_refusals"]==1614
   and inherited["inherited111_executions"]==1 and inherited["all_inputs_unchanged"],
   "all807 variants; original111 executes exactly once")
 p.need(all(p.read(path)==raw for path,raw in watched.items()),"all complete source inputs unchanged")
 result=dict(schema="heptatorch.view-saved1177.source-controls.v1",
  status="PASS_LOCAL_SOURCE_CONTROLS_ONLY" if args.local_only else "PASS_SOURCE_CONTROLS_ONLY",
  source_sha256=p.sha(candidate),functions=p.FUNCTIONS,source_proof=proof,
  local_controls=current,inherited_controls=inherited,inherited_process=process,
  inherited111_executions=0 if args.local_only else 1,
  corrupted_candidates=LOCAL_VARIANTS+(0 if args.local_only else 807),
  production_refusals=2*LOCAL_VARIANTS+(0 if args.local_only else 1614),
  all_inputs_unchanged=True,native_runtime_executed=False,numerical_qualification_transferred=False,
  full_pytorch_rewrite_complete=False)
 save(args.output,result);print(json.dumps({k:result[k] for k in ("status","functions","corrupted_candidates",
  "production_refusals","inherited111_executions")},sort_keys=True),flush=True)
if __name__=="__main__":main()
