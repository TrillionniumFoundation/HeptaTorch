import ast,copy,hashlib,json
from pathlib import Path
INDEX=Path("/tmp/heptatorch-f64-system-bootstrap-controller-c10d-v1-inputs.json")
OUT=Path("/tmp/heptatorch-f64-system-bootstrap-controller-c10d-v1-controls-v2.json")
def sha(raw):return hashlib.sha256(raw).hexdigest()
def need(ok,message):
 if not ok:raise AssertionError(message)
raw=INDEX.read_bytes()
need(sha(raw)=="fe26872b9a53ddb3c28464488f9c0df697b11ccb5f32fc95572f50434367f04a","whole control inputs")
need(not OUT.exists(),"fresh source-only control result")
data=json.loads(raw);rows=[]
old,new=data["old_controller"],data["new_controller"]
inverse=new
for edit in reversed(data["proof"]["changes"]):
 need(edit["count"]==1 and inverse.count(edit["after"])==1,"whole source inverse count")
 inverse=inverse.replace(edit["after"],edit["before"],1)
need(inverse==old,"entire original controller source")
def functions(text):
 return {n.name:ast.dump(n,include_attributes=False) for n in ast.parse(text).body if isinstance(n,(ast.FunctionDef,ast.ClassDef))}
a,b=functions(old),functions(new)
need(a.keys()==b.keys() and [k for k in a if a[k]!=b[k]]==["run"],"only explicit controller run changes")
compile(new,"derived-f64-controller.py","exec")
compile(data["wrapper"],"fixed-reference-wrapper.py","exec")
rows.append(dict(name="whole_original_controller_inverse_and_AST",status="PASS"))
old_lock,new_lock=json.loads(data["old_lock"]),json.loads(data["new_lock"])
name="tools/ci/fixed_python312_reference_v1/environment.py"
entry=new_lock["files"].pop(name)
need(new_lock==old_lock and len(new_lock["files"])==18,"all original18 full inputs and every denominator unchanged")
wrapper=data["wrapper"].encode()
need(entry["bytes"]==len(wrapper)==17239 and entry["mode"]==0o644
 and entry["sha256"]==sha(wrapper)=="d5b098d855935973c33927d2af1dbbb2f4beddc744554dd03c52b97ab62f0584"
 and entry["git_sha1"]==hashlib.sha1(b"blob "+str(len(wrapper)).encode()+b"\0"+wrapper).hexdigest(),
 "the complete new wrapper is independently pinned")
rows.append(dict(name="all_original_inputs_unchanged_and_whole_new_wrapper_bound",status="PASS"))
def stages(text):
 result=[]
 for node in ast.walk(ast.parse(text)):
  if isinstance(node,ast.Call) and isinstance(node.func,ast.Name) and node.func.id=="stage":
   result.append(tuple(ast.dump(x,include_attributes=False) for i,x in enumerate(node.args) if i!=4))
 return result
need(stages(old)==stages(new),"all original stage names order budgets and directories unchanged")
targets=[n for n in ast.walk(ast.parse(new)) if isinstance(n,ast.Call) and isinstance(n.func,ast.Name)
 and n.func.id=="stage" and len(n.args)>5 and isinstance(n.args[3],ast.Constant)
 and n.args[3].value=="04-fresh-fixed-reference-environment"]
need(len(targets)==1 and ast.literal_eval(targets[0].args[5])==7500,"original7500 second environment budget")
rows.append(dict(name="all_original_stage_budgets_and_sequences_unchanged",status="PASS"))
conditions=[n.args[0] for n in ast.walk(ast.parse(new)) if isinstance(n,ast.Call)
 and isinstance(n.func,ast.Name) and n.func.id=="need" and n.args
 and 'bootstrap[' in ast.unparse(n.args[0])]
need(len(conditions)==1,"one new complete bootstrap admission condition")
guard=compile(ast.Expression(conditions[0]),"<original-controller-bootstrap-condition>","eval")
output=Path("/source-control-only-output");environment_raw=b"complete original environment report fixture"
positive=dict(schema="heptatorch.fixed-python312.system-base.v1",
 status="PASS_FRESH_FIXED_REFERENCE_FROM_SYSTEM_BASE_AND_INHERITED_IMPORT",
 actual_ctypes_import_executed=True,actual_Torch_import_executed=True,
 actual_original_installation_processes=7,all_inputs_unchanged=True,
 original_controller_executable_unchanged=True,original_environment_source_unchanged=True,
 numerical_population_qualified=False,native_HIA_executed=False,preflight_only=False,
 original_report=dict(path=str(output/"reference-environment/report.json"),
                      bytes=len(environment_raw),sha256=sha(environment_raw)))
def accepted(value):
 try:return eval(guard,dict(bootstrap=value,output=output,environment_raw=environment_raw,sha=sha))
 except (KeyError,TypeError):return False
need(accepted(positive) is True,"complete positive fixture")
rows.append(dict(name="complete_bootstrap_report_fixture",status="PASS"))
for name in ("actual_ctypes_import_executed","actual_Torch_import_executed","all_inputs_unchanged",
             "original_controller_executable_unchanged","original_environment_source_unchanged"):
 value=copy.deepcopy(positive);value[name]=False
 need(accepted(value) is False,name);rows.append(dict(name="refuse_false_"+name,status="PASS_REJECTED"))
for name in ("numerical_population_qualified","native_HIA_executed","preflight_only"):
 value=copy.deepcopy(positive);value[name]=True
 need(accepted(value) is False,name);rows.append(dict(name="refuse_true_"+name,status="PASS_REJECTED"))
for name,value in (("schema","unadmitted"),("status","PASS_ACTUAL_FIXED_PYTHON_CTYPES_PREFLIGHT_ONLY"),
                   ("actual_original_installation_processes",6)):
 wrong=copy.deepcopy(positive);wrong[name]=value
 need(accepted(wrong) is False,name);rows.append(dict(name="refuse_changed_"+name,status="PASS_REJECTED"))
for name,value in (("path","/other/report.json"),("sha256","0"*64),("bytes",0)):
 wrong=copy.deepcopy(positive);wrong["original_report"][name]=value
 need(accepted(wrong) is False,name);rows.append(dict(name="refuse_changed_original_report_"+name,status="PASS_REJECTED"))
wrong=copy.deepcopy(positive);wrong["original_report"]["skip"]=True
need(accepted(wrong) is False,"extra original report field");rows.append(dict(name="refuse_extra_original_report_field",status="PASS_REJECTED"))
wrong=copy.deepcopy(positive);del wrong["original_report"]
need(accepted(wrong) is False,"missing original report");rows.append(dict(name="refuse_missing_original_report",status="PASS_REJECTED"))
need(INDEX.read_bytes()==raw,"all complete source inputs unchanged")
result=dict(schema="heptatorch.f64-system-bootstrap-controller-source-controls.v1",
 status="PASS_SOURCE_INVERSES_AND_BOOTSTRAP_CONTRACT_CONTROLS_ONLY",controls=rows,
 positive_checks=sum(r["status"]=="PASS" for r in rows),
 refusal_controls=sum(r["status"]=="PASS_REJECTED" for r in rows),
 source_input_sha256=sha(raw),derived_controller_sha256=sha(new.encode()),
 original_controller_sha256=sha(old.encode()),original_stage_budget_seconds=7500,
 original18_fixed_inputs_unchanged=True,new_whole_wrapper_input_bound=True,
 reports_are_counterfactual_contract_fixtures=True,actual_reference_environment_executed=False,
 actual_HIA_or_Torch_executed=False,full_F64_qualification_transferred=False)
with OUT.open("x") as stream:stream.write(json.dumps(result,sort_keys=True,indent=2)+"\n")
print(json.dumps({k:result[k] for k in ("status","positive_checks","refusal_controls")}))
