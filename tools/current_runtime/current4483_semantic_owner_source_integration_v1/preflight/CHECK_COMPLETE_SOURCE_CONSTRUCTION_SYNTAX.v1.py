import ast,hashlib,json,os,platform,re,resource,signal,subprocess,sys,time
def need(v,m):
    if not v:raise AssertionError(m)
def pairs(rows):
    out={}
    for k,v in rows:
        need(k not in out,"unique JSON key");out[k]=v
    return out
def deadline(*args):raise TimeoutError("source-only syntax preflight15seconds")
resource.setrlimit(resource.RLIMIT_CPU,(10,10))
signal.signal(signal.SIGALRM,deadline);signal.alarm(15)
started=time.monotonic()
raw=sys.stdin.buffer.read(1048577);need(len(raw)<=1048576,"bounded complete stdin")
P=json.loads(raw,object_pairs_hook=pairs)
need(P["schema"]=="heptatorch.current4483.semantic-owner-source.complete-syntax-input.v1","fixed input schema")
need(P["Linux_aggregate_admission"]is False and P["models_executed"]is False,"syntax-only scope")
rows=[];asts={};sources={};bash=[];python_blocks=[]
for row in P["files"]:
    name=row["name"];body=row["source"].encode()
    need(name not in sources and len(body)==row["bytes"]and hashlib.sha256(body).hexdigest()==row["sha256"],"whole unique source pin")
    need(hashlib.sha1(b"blob "+str(len(body)).encode()+b"\0"+body).hexdigest()==row["git_blob_sha"],"complete Git identity")
    sources[name]=row["source"]
    record={k:row[k]for k in("name","bytes","sha256","git_blob_sha")}
    if name.endswith(".py"):
        tree=ast.parse(body,name);compile(tree,name,"exec")
        asts[name]=tree;record["AST_and_compile"]=True
        record["complete_functions"]=[n.name for n in tree.body if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef))]
    rows.append(record)
import yaml
workflow_name=P["workflow"]
W=yaml.safe_load(sources[workflow_name])
need(set(W["on"])=={"push"}and W["on"]["push"]["branches"]==["main"]and
     W["on"]["push"]["paths"]==["tools/current_runtime/current4483_semantic_owner_source_integration_v1/TRIGGER.json"],
     "only exact publication trigger, no schedule or dispatch")
need(W["permissions"]=={"contents":"read"}and len(W["jobs"])==1,"read-only single workflow job")
job=W["jobs"]["semantic-owner-source"]
need(job["if"]=="$"+"{{ github.event_name == 'push' && github.run_attempt == 1 }}"and job["runs-on"]=="ubuntu-24.04","fresh Linux CI identity")
for index,step in enumerate(job["steps"]):
    if "run"not in step:continue
    shell=step["run"]
    done=subprocess.run(["/bin/bash","-n"],input=shell.encode(),stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=5,check=False)
    need(done.returncode==0 and done.stdout==b""and done.stderr==b"","whole complete bash syntax")
    bash.append({"step":index,"name":step["name"],"bytes":len(shell.encode()),
                 "sha256":hashlib.sha256(shell.encode()).hexdigest(),"exit_code":done.returncode,
                 "stdout_bytes":len(done.stdout),"stderr_bytes":len(done.stderr)})
    lines=shell.splitlines();at=0
    while at<len(lines):
        if "<<'PY'"not in lines[at]:
            at+=1;continue
        begin=at+1;at=begin
        while at<len(lines)and lines[at]!="PY":at+=1
        need(at<len(lines),"complete Python heredoc terminator")
        code="\n".join(lines[begin:at])+"\n";label="workflow-step-"+str(index)+"-python-"+str(len(python_blocks))
        tree=ast.parse(code,label);compile(tree,label,"exec")
        python_blocks.append({"step":index,"bytes":len(code.encode()),"sha256":hashlib.sha256(code.encode()).hexdigest(),"AST_and_compile":True})
        at+=1
need(len(asts)==8 and len(bash)==3 and len(python_blocks)==5,"complete8 Python controls plus3 Bash and5 embedded Python")
d=asts["DERIVE_CURRENT4483_SEMANTIC_OWNER_UNION.v1.py"]
literal={n.targets[0].id:ast.literal_eval(n.value)for n in d.body
         if isinstance(n,ast.Assign)and len(n.targets)==1 and isinstance(n.targets[0],ast.Name)
         and n.targets[0].id in("ADDED","CHANGED","PINS","LIMITS","RESOURCE")}
need(len(literal["ADDED"])==13 and len(literal["CHANGED"])==11 and len(literal["LIMITS"])==14,"full declared source populations")
need(literal["RESOURCE"]=={"cpu_seconds":60,"wall_seconds":90,"memory_bytes":2147483648},"original standalone construction budget")
need(set(("derive","physical_inverse","project33","full_scope","extend_union","additional_negatives","bind_populations","run"))<=set(n.name for n in d.body if isinstance(n,ast.FunctionDef)),"all complete source and physical-binding entry points")
report={"schema":"heptatorch.current4483.semantic-owner-source.actual-syntax-preflight.v1",
        "status":"PASS_COMPLETE_SOURCE_AST_BASH_AND_YAML_ONLY","stdin":{"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest()},
        "files":rows,"Python_source_count":len(asts),"bash":bash,"embedded_python":python_blocks,
        "workflow_trigger_only":True,"yaml_version":yaml.__version__,
        "platform":platform.platform(),"python":sys.version,"executable":sys.executable,
        "resource":{"CPU_seconds":10,"alarm_seconds":15,"aggregate_cgroup_admission":False},
        "process_CPU_limits":list(resource.getrlimit(resource.RLIMIT_CPU)),
        "elapsed_seconds":time.monotonic()-started,
        "reviewed_modules_imported":False,"reviewed_code_executed":False,
        "model_executed":False,"native_executed":False,"SOURCE_executed":False,
        "Core_grant":False,"full_SOURCE_admission":None}
signal.alarm(0)
print(json.dumps(report,sort_keys=True,indent=2,allow_nan=False),flush=True)
