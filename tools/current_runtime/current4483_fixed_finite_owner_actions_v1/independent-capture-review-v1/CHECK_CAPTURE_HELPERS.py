#!/usr/bin/env python3
"""Pure capture-helper fixtures. No model, capture.main, systemctl or native run."""
import argparse,ast,copy,hashlib,json,os,stat,sys,time,types
from pathlib import Path
CAPTURE="3b1e3e7ba84091b03e4b85b3db54a2b48950b211"
CAPTURE_PIN={"bytes":11033,"sha256":"58b2990adc5ab492e8c8ad8941abd81f407e4c20359a09e2312c8a42bd252476"}
def need(x,m):
    if not x:raise AssertionError(m)
def pin(x):return {"bytes":len(x),"sha256":hashlib.sha256(x).hexdigest()}
def encoded(x):return (json.dumps(x,sort_keys=True,indent=2)+"\n").encode()
def main():
    ap=argparse.ArgumentParser();ap.add_argument("--capture-cache",type=Path,required=True);ap.add_argument("--output",type=Path,required=True);q=ap.parse_args()
    started=time.monotonic();wrapped=json.loads(q.capture_cache.read_bytes());raw=wrapped["content"].encode()
    need(wrapped["git_blob_sha"]==CAPTURE and pin(raw)==CAPTURE_PIN and hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()==CAPTURE,"complete original capture source pin")
    tree=ast.parse(raw);names=("bind_actual_roles","observe_original_cgroup_cleanup")
    definitions=[x for x in tree.body if isinstance(x,ast.FunctionDef)and x.name in names]
    need(len(definitions)==2,"exact two selected helper definitions")
    fixed={"bytes":22142,"sha256":"4166dd1f04b82176b3bc97a5e26b4409ce0d8165b4520ab028c7bcee4dbbd2e6"}
    ns={"need":need,"os":os,"stat":stat,"Path":Path,"json":json,"FIXED_CONTROLLER":fixed}
    exec(compile(ast.Module(body=definitions,type_ignores=[]),"two-original-pure-helpers-only","exec"),ns)
    root=Path("/synthetic-review/component");env={"GITHUB_RUN_ID":"90000000001","GITHUB_RUN_ATTEMPT":"1","GITHUB_SHA":"a"*40,"GITHUB_WORKSPACE":"/synthetic-review/checkout"}
    unit="heptatorch-current4483-finite-owner-90000000001-1.service"
    controller=env["GITHUB_WORKSPACE"]+"/tools/current_runtime/current4483_fixed_finite_owner_actions_v1/RUN_FIXED_CURRENT4483_FINITE_OWNER_ACTIONS.v1.py"
    argv=["/usr/bin/python3","-I","-S","-B",controller,"--repo",env["GITHUB_WORKSPACE"],"--output",str(root/"actual"),"--head",env["GITHUB_SHA"],"--unit",unit,"--self-bytes","22142","--self-sha256",fixed["sha256"]]
    request={"schema":"heptatorch.current4483.finite-owner.single-unit-request.v1","unit":unit,"run_id":env["GITHUB_RUN_ID"],"attempt":"1","head":env["GITHUB_SHA"],"controller":{"path":controller,**fixed},"argv":argv,"CPU_seconds":90,"wall_seconds":120,"address_space_bytes":2147483648,"aggregate_memory_bytes":2147483648,"strict_bridge_admission":False,"current64_admission":False,"Core_gate_grant_issued":False,"native_executed":False,"full_SOURCE_admission":None}
    wait={"schema":"heptatorch.current4483.finite-owner.actual-unit-wait.v1","unit":unit,"exit_code":0,"wait_returned":True,"stdout_EOF_after_wait":True,"stderr_EOF_after_wait":True,"retry_started":False,"full_SOURCE_admission":None,"native_executed":False}
    summary={"status":"PASS_FRESH_ACTIONS_CURRENT4483_FINITE_OWNER_COMPONENT","unit":unit,"run_id":env["GITHUB_RUN_ID"],"attempt":"1","head":env["GITHUB_SHA"],"controller":fixed,"component_main_executed_once":True,"full_SOURCE_admission":None,"Core_gate_grant_issued":False,"runtime_qualified":False}
    row={"bytes":1234,"sha256":"b"*64,"nine_fields":[11,12,33188,1000,1000,1,1234,123456,123457],"whole_EOF":True}
    msg={"status":summary["status"],"report":{"path":str(root/"actual/REPORT.json"),**row},"full_SOURCE_admission":None,"runtime_qualified":False}
    base={"root":root,"unit":unit,"request":request,"wait":wait,"stdout":encoded(msg),"stderr":b"","summary":summary,"report_row":row,"environ":env}
    results=[]
    def invoke(name,data,accept):
        try:
            got=ns["bind_actual_roles"](**data)
        except (AssertionError,KeyError,ValueError,TypeError)as exc:
            need(not accept,"valid metadata fixture unexpectedly rejected "+name)
            results.append({"name":name,"outcome":"REJECTED","exception":type(exc).__name__,"message":str(exc)});return
        need(accept,"tampered metadata fixture accepted "+name)
        results.append({"name":name,"outcome":"ACCEPTED_SYNTHETIC_VALID_METADATA","returned":got})
    invoke("valid-complete-synthetic-custody",copy.deepcopy(base),True)
    def mutate(name,path,value,remove=False):
        data=copy.deepcopy(base);obj=data
        for part in path[:-1]:obj=obj[part]
        if remove:del obj[path[-1]]
        else:obj[path[-1]]=value
        invoke(name,data,False)
    for key in("schema","unit","run_id","attempt","head"):mutate("request-wrong-"+key,["request",key],"wrong")
    for key in("path","bytes","sha256"):mutate("request-controller-wrong-"+key,["request","controller",key],"wrong")
    for i in range(len(argv)):mutate("request-argv-item-"+str(i),["request","argv",i],"wrong")
    for key in("CPU_seconds","wall_seconds","address_space_bytes","aggregate_memory_bytes"):
        mutate("request-budget-wrong-"+key,["request",key],0);mutate("request-budget-bool-"+key,["request",key],False)
    for key in("strict_bridge_admission","current64_admission","Core_gate_grant_issued","native_executed","full_SOURCE_admission"):mutate("request-scope-"+key,["request",key],True)
    for key in("schema","unit"):mutate("wait-wrong-"+key,["wait",key],"wrong")
    for value in(1,False):mutate("wait-exit-"+repr(value),["wait","exit_code"],value)
    for key in("wait_returned","stdout_EOF_after_wait","stderr_EOF_after_wait"):
        mutate("wait-false-"+key,["wait",key],False);mutate("wait-missing-"+key,["wait",key],None,True);mutate("wait-not-bool-"+key,["wait",key],1)
    for key in("retry_started","full_SOURCE_admission","native_executed"):mutate("wait-scope-"+key,["wait",key],True)
    for key in("status","unit","run_id","attempt","head"):mutate("summary-wrong-"+key,["summary",key],"wrong")
    mutate("summary-wrong-controller",["summary","controller"],{})
    for key in("component_main_executed_once","full_SOURCE_admission","Core_gate_grant_issued","runtime_qualified"):mutate("summary-wrong-"+key,["summary",key],False if key=="component_main_executed_once"else True)
    for key in env:mutate("environment-wrong-"+key,["environ",key],"wrong")
    mutate("unit-stderr-nonempty",["stderr"],b"unexpected stderr\n")
    for key in("status","full_SOURCE_admission","runtime_qualified"):
        data=copy.deepcopy(base);message=copy.deepcopy(msg);message[key]="wrong";data["stdout"]=encoded(message);invoke("stdout-wrong-"+key,data,False)
    for key in("path","bytes","sha256","whole_EOF"):
        data=copy.deepcopy(base);message=copy.deepcopy(msg);message["report"][key]="wrong";data["stdout"]=encoded(message);invoke("stdout-report-wrong-"+key,data,False)
    for i in range(9):
        data=copy.deepcopy(base);message=copy.deepcopy(msg);message["report"]["nine_fields"][i]+=1;data["stdout"]=encoded(message);invoke("stdout-report-nine-field-"+str(i),data,False)
    for key in("bytes","sha256","nine_fields","whole_EOF"):mutate("actual-report-role-wrong-"+key,["report_row",key],"wrong")
    for payload in(b"",b"{",b"{}\n",encoded(msg)+encoded(msg)):
        mutate("stdout-malformed-"+hashlib.sha256(payload).hexdigest()[:12],["stdout"],payload)
    cg="/system.slice/"+unit;cgroup_results=[]
    def cgcase(name,retired=False,initial_absent=False,disappears=False,missing=None,procs="",events="populated 0\nfrozen 0\n",directory=True,permission=False,badpath=None,accept=False):
        observes=[];calls=0
        def fake_lstat(path):
            nonlocal calls
            calls+=1;observes.append({"lstat":str(path),"call":calls})
            if initial_absent or(disappears and calls>1):raise FileNotFoundError(str(path))
            if permission:raise PermissionError(str(path))
            return types.SimpleNamespace(st_mode=stat.S_IFDIR if directory else stat.S_IFREG)
        def fake_read(path):
            observes.append({"read":str(path)})
            if path.name==missing:raise FileNotFoundError(str(path))
            return procs if path.name=="cgroup.procs"else events
        try:got=ns["observe_original_cgroup_cleanup"](badpath or cg,retired,fake_lstat,fake_read)
        except (AssertionError,FileNotFoundError,PermissionError,ValueError)as exc:
            need(not accept,"valid cgroup fixture rejected "+name);cgroup_results.append({"name":name,"outcome":"REJECTED","exception":type(exc).__name__,"message":str(exc),"I_O_observations":observes});return
        need(accept,"invalid cgroup fixture accepted "+name);cgroup_results.append({"name":name,"outcome":"ACCEPTED_SYNTHETIC_CGROUP_OBSERVATION","returned":got,"I_O_observations":observes})
    cgcase("present-empty-retained-manager",accept=True)
    for retired in(False,True):
        cgcase("explicit-directory-absent-"+str(retired),retired=retired,initial_absent=True,accept=True)
        for missing in("cgroup.procs","cgroup.events"):
            cgcase("present-directory-missing-"+missing+"-"+str(retired),retired=retired,missing=missing)
            cgcase("directory-disappeared-after-missing-"+missing+"-"+str(retired),retired=retired,missing=missing,disappears=True,accept=True)
    cgcase("retired-manager-but-directory-present",retired=True)
    cgcase("remaining-process",procs="1234\n")
    cgcase("populated-one",events="populated 1\n")
    cgcase("populated-key-missing",events="frozen 0\n")
    cgcase("not-directory",directory=False)
    cgcase("lstat-permission-denied",permission=True)
    cgcase("relative-cgroup",badpath="system.slice/x")
    cgcase("parent-traversal",badpath="/system.slice/../x")
    main_node=next(x for x in tree.body if isinstance(x,ast.FunctionDef)and x.name=="main")
    capture_assign=next(x for x in ast.walk(main_node)if isinstance(x,ast.Assign)and any(isinstance(t,ast.Name)and t.id=="capture"for t in x.targets))
    exprs={k.value:v for k,v in zip(capture_assign.value.keys,capture_assign.value.values)if isinstance(k,ast.Constant)and k.value in("unit_stdout_EOF_after_wait","unit_stderr_EOF_after_wait")}
    need(len(exprs)==2,"both original failure EOF expressions")
    eof=[]
    variants=[("absent",None,False,False),("empty",{},False,False),("both",wait,True,True),("wrong-unit",{**wait,"unit":"wrong"},False,False),("not-waited",{**wait,"wait_returned":False},False,False),("stdout-missing",{k:v for k,v in wait.items()if k!="stdout_EOF_after_wait"},False,True),("stderr-false",{**wait,"stderr_EOF_after_wait":False},True,False),("truthy-integer",{**wait,"stdout_EOF_after_wait":1,"stderr_EOF_after_wait":1},False,False)]
    for name,value,expect_out,expect_err in variants:
        values={key:eval(compile(ast.Expression(body=node),"selected-failure-EOF-expression-only","eval"),{"isinstance":isinstance,"dict":dict},{"wait":value,"q":types.SimpleNamespace(unit=unit)})for key,node in exprs.items()}
        need(values=={"unit_stdout_EOF_after_wait":expect_out,"unit_stderr_EOF_after_wait":expect_err},"honest failure EOF expression "+name);eof.append({"name":name,"actual":values})
    result={"schema":"heptatorch.current4483.finite-owner.independent-capture-pure-fixtures.v1","status":"PASS_TWO_CAPTURE_HELPERS_AND_FAILURE_EOF_ONLY","capture":CAPTURE_PIN,"capture_git_blob_sha":CAPTURE,"reviewer":pin(Path(__file__).read_bytes()),"synthetic_valid_input":{"request":request,"wait":wait,"summary":summary,"report_row":row,"stdout_message":msg,"environ":env},"metadata_fixtures":results,"cgroup_fixtures":cgroup_results,"failure_EOF_expression_fixtures":eof,"complete_selected_helper_bodies":[{"name":x.name,"whole_utf8":ast.get_source_segment(raw.decode(),x)}for x in definitions],"capture_main_executed":False,"model_executed":False,"real_cgroup_observed_or_started":False,"native_executed":False,"SOURCE_admission":None,"Core_gate_grant_issued":False,"actual_elapsed_seconds":time.monotonic()-started}
    need(not q.output.exists(),"create-only own review result");blob=encoded(result);q.output.write_bytes(blob);need(q.output.read_bytes()==blob,"whole result readback")
    print(json.dumps({"status":result["status"],"metadata_cases":len(results),"cgroup_cases":len(cgroup_results),"EOF_cases":len(eof),"report":pin(blob),"model_executed":False},sort_keys=True))
if __name__=="__main__":main()
