import ast,hashlib,json,resource,signal,subprocess,time
from pathlib import Path
import yaml
root=Path("/tmp/heptatorch-current4483-finite-owner-ci-final-preflight-v1")
expected=json.loads(r'''{"RUN_FIXED_CURRENT4483_FINITE_OWNER_ACTIONS.v1.py":{"name":"RUN_FIXED_CURRENT4483_FINITE_OWNER_ACTIONS.v1.py","bytes":22142,"sha256":"4166dd1f04b82176b3bc97a5e26b4409ce0d8165b4520ab028c7bcee4dbbd2e6","git_blob_sha":"75289afb9e6701d0463df391af1c33b19e885355","whole_Git_readback_equal":true},"CAPTURE_COMPLETE_FINITE_OWNER_OUTPUTS.v4.py":{"name":"CAPTURE_COMPLETE_FINITE_OWNER_OUTPUTS.v4.py","bytes":11033,"sha256":"58b2990adc5ab492e8c8ad8941abd81f407e4c20359a09e2312c8a42bd252476","git_blob_sha":"3b1e3e7ba84091b03e4b85b3db54a2b48950b211","whole_Git_readback_equal":true},"RUN_NEW_LOCAL_CURRENT4483_FINITE_OWNER.v2.py":{"name":"RUN_NEW_LOCAL_CURRENT4483_FINITE_OWNER.v2.py","bytes":16308,"sha256":"279b7b2b358d0a678a124e2340be39422de7e5a9c22f53a02d7760421ac34e56","git_blob_sha":"8de44c7efe6e5f44e46f082ac77df6cc0e342c3e","whole_Git_readback_equal":true},"workflow.yml":{"name":".github/workflows/current4483-fixed-finite-owner-component-v1.yml","bytes":7857,"sha256":"553521562740766adf8d1841ddebef4d93b8c9523e105e1ca93e66b35f25cf6c","git_blob_sha":"8ddf9f172541ea7d3163713959f2343f84db06fa","whole_Git_readback_equal":true}}''')
resource.setrlimit(resource.RLIMIT_CPU,(15,15));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));signal.alarm(25)
start=time.monotonic();rows=[];trees={}
for name,want in expected.items():
 b=(root/name).read_bytes();assert len(b)==want["bytes"]and hashlib.sha256(b).hexdigest()==want["sha256"]
 if name.endswith(".py"):
  tree=ast.parse(b,filename=name);compile(tree,name,"exec");trees[name]=tree
  rows.append({"name":name,"bytes":len(b),"sha256":want["sha256"],"functions":[n.name for n in tree.body if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef))],"AST_compile":True})
doc=yaml.safe_load((root/"workflow.yml").read_text());assert set(doc["on"])=={"push"}and doc["on"]["push"]["branches"]==["main"]
assert doc["on"]["push"]["paths"]==["tools/current_runtime/current4483_fixed_finite_owner_actions_v1/TRIGGER.json"]
job=doc["jobs"]["finite-owner"];assert job["runs-on"]=="ubuntu-24.04"and job["timeout-minutes"]==10
runs=[];embedded=[]
for i,step in enumerate(job["steps"]):
 if"run"not in step:continue
 text=step["run"];done=subprocess.run(["/bin/bash","-n"],input=text.encode(),stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=5)
 assert done.returncode==0 and done.stdout==b""and done.stderr==b""
 runs.append({"step":step["name"],"whole_bash_syntax":True,"bytes":len(text.encode()),"sha256":hashlib.sha256(text.encode()).hexdigest()})
 lines=text.splitlines();j=0
 while j<len(lines):
  if"<<'PY'"in lines[j]:
   k=j+1
   while k<len(lines)and lines[k]!="PY":k+=1
   assert k<len(lines)
   body="\n".join(lines[j+1:k])+"\n";compile(body,"workflow_step_%d_heredoc_%d"%(i,j),"exec")
   embedded.append({"step":step["name"],"line":j,"bytes":len(body.encode()),"sha256":hashlib.sha256(body.encode()).hexdigest(),"Python_AST_compile":True});j=k
  j+=1
assert len(runs)==3 and len(embedded)==5
controller=trees["RUN_FIXED_CURRENT4483_FINITE_OWNER_ACTIONS.v1.py"]
calls=[n for n in ast.walk(controller)if isinstance(n,ast.Call)]
actual_main_calls=[n for n in calls if isinstance(n.func,ast.Attribute)and isinstance(n.func.value,ast.Name)and n.func.value.id=="component"and n.func.attr=="main"]
assert len(actual_main_calls)==1
local=trees["RUN_NEW_LOCAL_CURRENT4483_FINITE_OWNER.v2.py"]
local_calls=[n for n in ast.walk(local)if isinstance(n,ast.Call)]
assert not any(isinstance(n.func,ast.Attribute)and isinstance(n.func.value,ast.Name)and n.func.value.id in("bridge","G")and n.func.attr=="main"for n in local_calls)
report={"status":"PASS_COMPLETE_FIXED_PYTHON_AST_WORKFLOW_YAML_BASH_AND_HEREDOC_SYNTAX","elapsed_seconds":time.monotonic()-start,"Python_sources":rows,"workflow_YAML_parsed":True,"runs":runs,"embedded_Python":embedded,"one_original_component_main_call":True,"strict_bridge_and_current64_main_not_called":True,"HIA_model_executed":False,"native_executed":False,"actual_cgroup_qualification":False,"full_SOURCE_admission":None}
raw=(json.dumps(report,sort_keys=True,indent=2)+"\n").encode();(root/"ACTUAL_STATIC_PREFLIGHT.json").write_bytes(raw);print(raw.decode(),end="")
