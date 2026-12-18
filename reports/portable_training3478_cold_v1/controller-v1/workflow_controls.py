#!/usr/bin/env python3
"""Workflow syntax and exact marker controls. No build, Git or network execution."""
import ast,copy,hashlib,json,os,subprocess
from pathlib import Path
from unittest.mock import patch
import yaml
R=Path(__file__).resolve().parent
W=R/"repository/.github/workflows/hia-portable3478-double-cold.yml"
O=R/"workflow-controls-v1"
L="9ab6a2c357bd93f1a66e4588bde789b0ed0edddaa3eed8ddd401cd6a1c7eab76"
M="tools/ci/portable_training3478_cold_v1/execute-v1.json"
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def save(p,v):
 p.parent.mkdir(parents=True,exist_ok=True)
 b=v if type(v)is bytes else(json.dumps(v,sort_keys=True,indent=2)+"\n").encode()
 with p.open("xb")as f:f.write(b)
def main():
 O.mkdir();raw=W.read_bytes();w=yaml.load(raw,Loader=yaml.BaseLoader)
 need(w["on"]=={"push":{"branches":["main"],"paths":[M]}},"one marker-only push")
 need(w["concurrency"]["cancel-in-progress"]=="false","no cancellation")
 j=w["jobs"]["double-cold"];ss=j["steps"]
 need(j["runs-on"]=="ubuntu-24.04"and j["timeout-minutes"]=="360"and j["env"]["INPUT_LOCK"]==L,"fixed workflow scope")
 need(len(ss)==9 and ss[5]["timeout-minutes"]=="330"and ss[6]["timeout-minutes"]=="15","complete finite stages")
 need(ss[6]["if"]=="always()"and ss[7]["if"]=="always()"and ss[8]["if"]=="always() && steps.preserve.outcome != 'success'","always complete/partial preservation")
 shell=[];blocks=[]
 for i,s in enumerate(ss):
  if "run"not in s:continue
  b=s["run"].encode();q=subprocess.run(["/usr/bin/bash","-n"],input=b,capture_output=True,timeout=10)
  receipt={"argv":["/usr/bin/bash","-n"],"scope":"SYNTAX_ONLY_NOT_SCRIPT_EXECUTION","stdin":pin(b),"exit_code":q.returncode,"stdout":pin(q.stdout),"stderr":pin(q.stderr),"stdout_EOF":True,"stderr_EOF":True}
  for name,value in (("script.sh",b),("stdout",q.stdout),("stderr",q.stderr),("receipt.json",receipt)):save(O/"shell"/str(i)/name,value)
  need(q.returncode==0 and not q.stdout and not q.stderr,"complete actual Bash syntax")
  shell.append(receipt);lines=s["run"].splitlines();k=0
  while k<len(lines):
   if lines[k].rstrip().endswith("<<'PY'"):
    end=lines.index("PY",k+1);body="\n".join(lines[k+1:end])+"\n";ast.parse(body);compile(body,str(W),"exec")
    blocks.append({"step":i,"code":body,"pin":pin(body.encode())});k=end
   k+=1
 need(len(shell)==5 and len(blocks)==3,"all shell and embedded Python")
 code=next(b["code"]for b in blocks if b["step"]==2)
 base={"schema":"heptatorch.portable3478.execution-marker.v1","launch_id":"portable3478-source-derived-double-cold-v1","profile":"SOURCE_DERIVED_FRESH_COLD_3478","controller_inputs_sha256":L,"execute":"ONE_NEW_DOUBLE_COLD","historical_physical_binding_transferred":False,"runtime_numerical_qualification_transferred":False}
 save(O/"marker-template.json",base);results=[]
 def case(name,change=None,attempt="1",diff=None,extra_raw=None,existing=False,accept=False):
  d=O/"markers"/name;d.mkdir(parents=True);v=copy.deepcopy(base)
  if change:change(v)
  b=(json.dumps(v,sort_keys=True)+"\n").encode()if extra_raw is None else extra_raw
  save(d/M,b);out=d/"attempt"
  if existing:out.mkdir()
  env={"MARKER":M,"INPUT_LOCK":L,"ATTEMPT_ROOT":str(out),"GITHUB_RUN_ATTEMPT":attempt,"GITHUB_RUN_ID":"SOURCE_ONLY_CONTROL","GITHUB_SHA":"1"*40}
  failure=None;old=Path.cwd()
  with patch.dict(os.environ,env),patch("subprocess.check_output",return_value=M+"\n"if diff is None else diff)as fake:
   try:
    os.chdir(d);exec(compile(code,str(W)+":source-control","exec"),{})
   except BaseException as e:failure={"type":type(e).__name__,"message":str(e)}
   finally:os.chdir(old)
   calls=[{"args":c.args,"kwargs":c.kwargs}for c in fake.call_args_list]
  need((failure is None)==accept,"exact marker control "+name)
  if accept:need((out/"execution-marker.json").read_bytes()==b,"complete marker bytes")
  results.append({"name":name,"status":"PASS"if accept else"REJECTED","scope":"EXPLICIT_GIT_DIFF_INJECTION_NO_GIT_COMMAND","exception":failure,"calls":calls})
 case("valid",accept=True)
 case("rerun",attempt="2")
 case("multiple_changed_paths",diff=M+"\nother.py\n")
 case("wrong_path",diff="other.py\n")
 case("wrong_lock",lambda v:v.__setitem__("controller_inputs_sha256","0"*64))
 case("wrong_launch",lambda v:v.__setitem__("launch_id","other"))
 case("extra_field",lambda v:v.__setitem__("extra",True))
 case("missing_field",lambda v:v.pop("execute"))
 case("bool_int",lambda v:v.__setitem__("historical_physical_binding_transferred",0))
 case("duplicate_key",extra_raw=json.dumps(base).encode()[:-1]+b',"execute":"ONE_NEW_DOUBLE_COLD"}')
 case("existing_attempt",existing=True)
 report={"schema":"heptatorch.portable3478.workflow-source-controls.v1","status":"PASS_WORKFLOW_SOURCE_CONTROLS_ONLY","workflow":pin(raw),"yaml_version":yaml.__version__,"positive":1,"rejections":10,"actual_Bash_syntax_only_processes":5,"shell":shell,"embedded_python":[{"step":b["step"],"pin":b["pin"]}for b in blocks],"marker_controls":results,"actual_Git_or_compiler_or_native_or_Torch_processes":0,"execution_marker_published":False}
 save(O/"report.json",report);print(json.dumps({k:report[k]for k in("status","positive","rejections","actual_Bash_syntax_only_processes")}))
if __name__=="__main__":main()
