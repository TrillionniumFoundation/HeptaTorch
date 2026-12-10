#!/usr/bin/env python3
"""Replay all recorded release alias plans through the actual source loop; no native or Torch execution."""
import ast,copy,hashlib,importlib.util,json,sys,types
from pathlib import Path
HERE=Path(__file__).resolve().parent
def need(v,m):
 if not v:raise AssertionError(m)
def sha(b):return hashlib.sha256(b).hexdigest()
def load(p,name):
 s=importlib.util.spec_from_file_location(name,p);m=importlib.util.module_from_spec(s);sys.modules[name]=m
 exec(compile(p.read_bytes(),str(p),"exec",dont_inherit=True,optimize=0),m.__dict__);return m
def loop(source,new):
 f=next(n for n in ast.parse(source).body if isinstance(n,ast.FunctionDef) and n.name=="_execute_primary")
 if new:
  start=next(i for i,n in enumerate(f.body) if isinstance(n,ast.Assign) and isinstance(n.targets[0],ast.Name) and n.targets[0].id=="released_handles")
  end=next(i for i,n in enumerate(f.body) if isinstance(n,ast.Assign) and isinstance(n.targets[0],ast.Subscript) and isinstance(n.targets[0].slice,ast.Constant) and n.targets[0].slice.value=="unique_pre_backward_public_releases")
  nodes=f.body[start:end+1]
 else:nodes=[n for n in f.body if isinstance(n,ast.For) and isinstance(n.iter,ast.Name) and n.iter.id=="dropped"]
 need(bool(nodes),"actual production release AST")
 return compile(ast.fix_missing_locations(ast.Module(body=nodes,type_ignores=[])),"<production release AST>","exec")
def execute(code,spec,expected,gate,overrides=None):
 nodes={n:1000+i for i,n in enumerate(gate.labels(spec))}
 if spec["geometry"]["direct_leaf"]:nodes["input"]=nodes["root"]
 if spec.get("weight",{}).get("alias_input_root",False):nodes["weight_root"]=nodes["root"]
 values=dict(spec=spec,expected=expected,nodes=nodes,dropped=gate._release_labels(spec),alive=set(nodes.values()),actual={})
 if overrides:values.update(overrides)
 initial=set(values["alive"]);released=[];errors=[]
 def release(native,handle):
  need(handle in values["alive"] and handle not in released,"exactly one live public release per handle")
  released.append(handle)
 def error(state,native,commands,status,label):
  need(status==1 and len(commands)==1 and commands[0][0]==13 and commands[0][1] not in values["alive"],"every label stale-metadata refusal remains")
  errors.append(label)
 values.update(need=need,strict=types.SimpleNamespace(release=release),native=object(),state={},_error=error)
 exec(code,values)
 handles={values["nodes"][n] for n in values["dropped"]}
 need(set(released)==handles and len(released)==len(handles) and values["alive"]==initial-handles and len(errors)==len(values["dropped"]),"all unique releases and complete label refusals")
 if "unique_pre_backward_public_releases" in values["actual"]:need(values["actual"]["unique_pre_backward_public_releases"]==len(handles),"exact result count")
 return dict(index=spec["index"],released_labels=values["dropped"],unique_public_releases=len(released),stale_label_refusals=len(errors),duplicate_alias_labels=len(values["dropped"])-len(released))
def run():
 v=load(HERE/"verify.py","cross4014_v2_release_inverse");proof=v.verify()
 g=load(HERE/"gate.py","cross4014_v2_release_gate");c=load(HERE/"cases.py","cross4014_v2_release_cases")
 w=json.loads((HERE/"actual-release-alias-witness.json").read_bytes())
 need(w["reference_report_sha256"]=="3eca47a911126d767a639a89d02226b6bf1d4872ebafa1dd8909cc354f7aa2d4" and w["cases_sha256"]==sha((HERE/"cases.py").read_bytes()) and w["release_cases"]==810,"complete real reference witness")
 wanted={r["index"]:r for r in c.cases() if r["family"]=="release"}
 need(len(w["rows"])==810 and [r["index"] for r in w["rows"]]==list(wanted),"all ordered actual release references")
 new=loop((HERE/"gate.py").read_text(),True);old=loop((v.PARENT/"gate.py").read_text(),False)
 results=[];failures=[]
 for row in w["rows"]:
  sp=wanted[row["index"]];need(row["released_labels"]==g._release_labels(sp),"whole actual reference label plan")
  expected={"initial_aliases":row["initial_aliases"]};result=execute(new,sp,expected,g);results.append(result)
  try:execute(old,sp,expected,g)
  except AssertionError as e:
   need(result["duplicate_alias_labels"]>0,"old failure is a duplicate public alias only")
   failures.append(dict(index=sp["index"],message=str(e),released_labels=row["released_labels"],actual_reference_aliases=row["initial_aliases"],model_only=True,native_executed=False))
  else:need(result["duplicate_alias_labels"]==0,"old source accepts no duplicate-handle labels")
 need(len(failures)==152 and failures[0]["index"]==2075,"independently counted 152 exact original observer failures")
 sp=wanted[failures[0]["index"]];exp={"initial_aliases":failures[0]["actual_reference_aliases"]};controls=[]
 def refuse(name,spec,expected,override=None):
  try:execute(new,spec,expected,g,override)
  except (AssertionError,KeyError):controls.append(dict(name=name,rejected=True,actual_loop_AST=True))
  else:raise AssertionError("bad alias control accepted")
 for field in ("same_tensor","shared_storage"):
  bad=copy.deepcopy(exp);bad["initial_aliases"]["root|weight_root"][field]=False
  refuse("unproved-"+field,sp,bad)
 bad=copy.deepcopy(exp);del bad["initial_aliases"]["root|weight_root"];refuse("missing-real-reference-alias",sp,bad)
 bad=copy.deepcopy(sp);bad["weight"]["alias_input_root"]=False
 nodes={n:1000+i for i,n in enumerate(g.labels(sp))};nodes["weight_root"]=nodes["root"]
 refuse("undeclared-shared-handle",bad,exp,dict(nodes=nodes,alive=set(nodes.values()),dropped=g._release_labels(sp)))
 refuse("already-stale-handle",sp,exp,dict(alive=set()))
 return dict(status="PASS_ALL810_ACTUAL_REFERENCE_RELEASE_PLANS_AND_PRODUCTION_LOOP_CONTROLS_ONLY",release_cases=810,source_models=len(results),source_inverse=proof,controls=controls,original_v1_failure_models=failures,affected_cases=152,first_affected_case=2075,rows=results,all_other_gate_functions_and_all4014_cases_and_policy_byte_identical=True,final_intentional_duplicate_release_and_Owner_comparisons_unchanged=True,model_fixtures_are_not_native_runtime_evidence=True,native_executed=False,Torch_executed=False)
if __name__=="__main__":print(json.dumps(run(),sort_keys=True,indent=2))
