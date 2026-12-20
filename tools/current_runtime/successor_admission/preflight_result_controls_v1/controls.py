"""Exercise the actual stage function from both complete preflight sources."""
import ast,contextlib,hashlib,io,json,traceback,types
from pathlib import Path
import argparse
parser=argparse.ArgumentParser(allow_abbrev=False);parser.add_argument("--output",type=Path,required=True);args=parser.parse_args()
B=Path(__file__).resolve().parent;R=args.output;R.mkdir(parents=True,exist_ok=False)
sources=json.loads((B/"sources.json").read_bytes());before=sources["before"];after=sources["after"]
assert after.count(sources["fragment"])==1
assert after.replace(sources["fragment"],"",1).replace("            value = require_source_success(operation())\n","            value = operation()\n",1)==before
for name,text in (("before.py",before),("after.py",after)):(R/name).write_text(text)
def stage_module(text,name):
 module=types.ModuleType(name);module.__file__=str(R/("before.py"if name=="old_preflight"else"after.py"))
 exec(compile(text,module.__file__,"exec",dont_inherit=True,optimize=0),module.__dict__)
 tree=ast.parse(text);main=next(x for x in tree.body if isinstance(x,ast.FunctionDef)and x.name=="main")
 stage=next(x for x in main.body if isinstance(x,ast.FunctionDef)and x.name=="stage")
 exec(compile(ast.Module(body=[stage],type_ignores=[]),module.__file__,"exec",dont_inherit=True,optimize=0),module.__dict__)
 return module
old=stage_module(before,"old_preflight");new=stage_module(after,"new_preflight")
def invoke(module,value,raises=False):
 module.rows=[];module.state={};calls=[]
 def operation():
  calls.append(True)
  if raises:raise ValueError("source condition rejected")
  return value
 output=io.StringIO()
 with contextlib.redirect_stdout(output):module.stage("control",operation)
 assert calls==[True]and len(module.rows)==1
 assert json.loads(output.getvalue())==module.rows[0]
 return module.rows[0],module.state.copy(),output.getvalue()
negative=[("false",False)]+[("status-"+str(i),{"status":v})for i,v in enumerate(("FAIL","FAIL_SOURCE_PREFLIGHT","BLOCKED","HOLD","PENDING","RUNNING","UNKNOWN","",None,False,True,0,[],{},"passed","PASSAGE"," PASS","PASS "))]
positive=[("recheck-none",None),("boolean-true",True),("unlabelled-map",{}),("proof-flags",{"native_execution_performed":False,"source_admission_only":True}),("build-tuple",({"source":"current"},b"canonical",{"whole_source_inverse_exact":True})),("plain-pass",{"status":"PASS"}),("source-only-pass",{"status":"PASS_SOURCE_ADMISSION_ONLY"}),("inverse-pass",{"status":"PASS_COMPLETE_SOURCE_INVERSE"})]
rows=[]
for name,value in negative+positive:
 a,astate,alog=invoke(old,value);b,bstate,blog=invoke(new,value)
 assert a["status"]=="PASS_SOURCE_ADMISSION_ONLY"and astate["control"]is value
 reject=name in {n for n,_ in negative}
 assert b["status"]==("BLOCKED"if reject else"PASS_SOURCE_ADMISSION_ONLY")
 assert ("control"not in bstate)if reject else bstate["control"]is value
 rows.append({"name":name,"expected_rejection":reject,"old_row":a,"new_row":b,"old_log":alog,"new_log":blog})
for module in(old,new):
 row,state,log=invoke(module,None,True)
 assert row["status"]=="BLOCKED"and state=={}and row["error_type"]=="ValueError"
rows.append({"name":"original-exception-path","old_and_new_rejected":True})
report={"status":"PASS_EXPLICIT_SOURCE_RESULT_CONTROLS","controls":len(rows),"explicit_nonpass_rejected":len(negative),"existing_success_forms_preserved":len(positive),"exact_original_source_inverse":True,"before":{"bytes":len(before.encode()),"sha256":hashlib.sha256(before.encode()).hexdigest()},"after":{"bytes":len(after.encode()),"sha256":hashlib.sha256(after.encode()).hexdigest()},"actual_stage_functions_executed":True,"native_executed":False,"torch_executed":False,"full_source33_executed":False,"source33_qualified":False,"original35_qualified":False,"default_promoted":False}
for name,value in(("controls.json",rows),("report.json",report)):(R/name).write_text(json.dumps(value,sort_keys=True,indent=2)+"\n")
print(json.dumps(report,sort_keys=True))

