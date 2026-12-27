import ast,hashlib,json,os,resource,signal,stat,sys,time,traceback
from pathlib import Path
resource.setrlimit(resource.RLIMIT_AS,(1073741824,1073741824))
resource.setrlimit(resource.RLIMIT_CPU,(30,30))
signal.alarm(60)
q=Path(sys.argv[1]); want=json.loads(sys.argv[2]); out=Path(sys.argv[3])
def pin(b): return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def need(x,m):
    if not x: raise ValueError(m)
def read(p):
    s=p.lstat(); need(stat.S_ISREG(s.st_mode) and s.st_nlink==1,"regular single-link file")
    b=p.read_bytes(); z=p.lstat()
    need((s.st_ino,s.st_size,s.st_mtime_ns,s.st_ctime_ns)==(z.st_ino,z.st_size,z.st_mtime_ns,z.st_ctime_ns),"input identity")
    return b
raw=read(q); need(pin(raw)==want,"whole bundle")
b=json.loads(raw); out.mkdir()
R={"schema":"r47.root-ci-v4-bf16-actual-review.v1","started_ns":time.time_ns(),"input":dict(path=str(q),**want),"scope":"Python syntax/control contracts and unchanged CI verify_fill against original actual source files; no source gate or compiler execution","source_gate_executed":False,"compiler_executed":False,"native_executed":False,"new_CI_execution":False}
try:
    asts={}; funcs={}
    for name,s in b["runners"].items():
        a=ast.parse(s); compile(a,"RUN_CI_"+name+".py","exec")
        asts[name]=a
        funcs[name]={n.name:ast.dump(n,include_attributes=False) for n in a.body if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef))}
    need(set(funcs["published"])==set(funcs["v4"])==set(funcs["bf16"]),"same function names")
    diff1=sorted(k for k in funcs["published"] if funcs["published"][k]!=funcs["v4"][k])
    diff2=sorted(k for k in funcs["v4"] if funcs["v4"][k]!=funcs["bf16"][k])
    need(diff1==["main"] and diff2==["main","verify_fill"],"only intended functions changed")
    configs={k:json.loads(v) for k,v in b["configs"].items()}
    p,v,f=(configs[k] for k in ("published","v4","bf16"))
    stages=json.loads(json.dumps(p["stages"])); stages[6]["script"]="tools/current_runtime/combined_cast_half_view_support_r47_v4/COMPOSE_RESTORED_SOURCE_V4.py"
    need(stages==v["stages"],"only stage7 script")
    stages[9]["script"]="tools/current_runtime/bfloat16_capacity_owner_source_r47_v2/APPLY_SOURCE.py"
    need(stages==f["stages"],"only stage10 script")
    need(all(c["stage_count"]==len(c["stages"])==13 for c in configs.values()),"13 stages")
    need(all(sum(s["timeout_seconds"] for s in c["stages"])==2640 for c in configs.values()),"same stage timeouts")
    need(p["limits"]==v["limits"]==f["limits"] and len(f["limits"])==14,"all14 limits")
    need(all(v["repository_inputs"][k]==x for k,x in p["repository_inputs"].items()),"all85 unchanged")
    need(all(f["repository_inputs"][k]==x for k,x in v["repository_inputs"].items()),"all99 unchanged")
    need([len(c["repository_inputs"]) for c in (p,v,f)]==[85,99,109],"exact input growth")
    need("timeout-minutes: 50" in b["workflow"],"original50min workflow")
    R["syntax_and_control"]={"compiled_complete_runners":3,"functions":len(funcs["published"]),"changed_V4":diff1,"changed_BF16":diff2,"stage_count":13,"total_timeout_seconds":2640,"repository_inputs":[85,99,109],"all14_limits":f["limits"],"workflow":pin(b["workflow"].encode())}
    ns={"__name__":"root_ci_readonly_review","__file__":str(q)}
    exec(compile(asts["bf16"],"RUN_CI_bf16.py","exec"),ns)
    class ActualRoots:
        def __truediv__(self,name):
            need(name in ("half-clients","bfloat16-fill"),"two actual stage roots only")
            return Path(b["stage_roots"][name])
    report_raw=read(Path(b["actual_bf16_report"]["path"]))
    need(pin(report_raw)=={k:b["actual_bf16_report"][k] for k in ("bytes","sha256")},"exact actual BF16 report")
    R["actual_BF16_readonly_verification"]=ns["verify_fill"](ActualRoots(),f,Path(b["repository"]))
    R["status"]="PASS_CI_CONTROL_COMPOSITION_AND_ACTUAL_BF16_RESULT_CHECK"
except BaseException as e:
    R["status"]="FAIL"; R["error"]=repr(e); R["traceback"]=traceback.format_exc()
finally:
    R["finished_ns"]=time.time_ns()
    rr=(json.dumps(R,sort_keys=True,indent=2)+"\n").encode()
    target=out/"REPORT.json"
    with target.open("xb") as fh: fh.write(rr)
    print(json.dumps({"status":R["status"],"report":dict(path=str(target),**pin(rr))},sort_keys=True),flush=True)
sys.exit(0 if R["status"].startswith("PASS_") else 1)
