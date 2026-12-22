"""Independent ROOT24 native/replay diagnostic, with missing public fields retained explicitly."""
import hashlib,json,os,stat,sys,traceback,types
from pathlib import Path
O=Path("/home/qq/HeptaTorch-work/r40-native-version-query4-v5/root24-native-v1")
os.umask(0o077);O.mkdir(mode=0o700,exist_ok=False)
P=("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns")
watch={}
def need(x,m):
    if not x:raise AssertionError(m)
def sha(b):return hashlib.sha256(b).hexdigest()
def js(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def read(p,n=None,h=None):
    p=Path(p);st=p.lstat();need(p.is_absolute() and stat.S_ISREG(st.st_mode) and st.st_nlink==1 and not any(x.is_symlink() for x in (p,*p.parents)),"regular direct input")
    before={k:str(getattr(st,k)) for k in P};b=p.read_bytes();need(before=={k:str(getattr(p.lstat(),k)) for k in P},"stable full input")
    if n is not None:need(len(b)==n,"full input extent "+str(p))
    if h is not None:need(sha(b)==h,"full input hash "+str(p))
    row={"path":str(p),"bytes":len(b),"sha256":sha(b),"physical":before}
    need(str(p) not in watch or watch[str(p)]==row,"physical identity unchanged "+str(p));watch[str(p)]=row
    return b
def put(name,b):
    p=O/name;p.parent.mkdir(parents=True,exist_ok=True)
    with p.open("xb") as f:need(f.write(b)==len(b),"complete write");f.flush();os.fsync(f.fileno())
    p.chmod(0o600);return {"path":str(p),"bytes":len(b),"sha256":sha(b)}
def mod(path,b,name):
    m=types.ModuleType(name);m.__file__=str(path);sys.modules[name]=m;exec(compile(b,str(path),"exec"),m.__dict__);return m
try:
    inp=json.load(sys.stdin);put("controller.py",inp["source"].encode());put("input.json",js(inp))
    need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize,"isolated unoptimized run")
    need(set(inp["products"])=={"image","runtime","manifest","build"} and len(inp["modules"])==13,"complete explicit candidate")
    for pin in inp["products"].values():read(pin["path"],pin["bytes"],pin["sha256"])
    for name,pin in inp["modules"].items():read(Path(inp["bindings"])/name,pin["bytes"],pin["sha256"])
    refs=[json.loads(x) for x in read(inp["reference"]["path"],inp["reference"]["bytes"],inp["reference"]["sha256"]).splitlines()]
    rr=json.loads(read(inp["reference_report"]["path"],inp["reference_report"]["bytes"],inp["reference_report"]["sha256"]))
    need(len(refs)==24 and rr["cases"]==24 and rr["population_valid"] is True and rr["native_executed"] is False and rr["production_oracle_qualified"] is False,"complete bounded actual Torch capture, preserving qualification limits")
    need(len(inp["plan"])==24,"fixed plan extent")
    for case,ref in zip(inp["plan"],refs):
        need(case["dtype"]==ref["dtype"] and case["scenario"]==ref["scenario"] and ref["status"]=="CAPTURED","complete unchanged actual reference case order")
    pins={}
    for name,row in inp["files"].items():
        raw=row["text"].encode();need(len(raw)==row["bytes"] and sha(raw)==row["sha256"],"exact source content")
        pins[name]=put("source/"+name,raw);read(pins[name]["path"],pins[name]["bytes"],pins[name]["sha256"])
    plan=put("plan.json",js(inp["plan"]));read(plan["path"],plan["bytes"],plan["sha256"])
    profile={"schema":"heptatorch.retain-epoch.native-diagnostic.r40.v1","bindings":inp["bindings"],
        "modules":inp["modules"],"products":inp["products"],"plan":plan,"source":pins,
        "scope":{"original12_modified":False,"reference":inp["reference"],"reference_report":inp["reference_report"],
        "no_touch_version":"actual _version getter; AttributeError reported unavailable; no metadata replacement",
        "grad_fn":"actual public property access, preserving AttributeError",
        "seed":"literal ones of the frozen output shape (2,3)","production_oracle_qualified":False}}
    pp=put("profile.json",js(profile));read(pp["path"],pp["bytes"],pp["sha256"])
    sp=inp["supervisor"];cp=inp["checker"]
    sup=mod(sp["path"],read(sp["path"],sp["bytes"],sp["sha256"]),"retain_epoch_supervisor")
    ck=mod(cp["path"],read(cp["path"],cp["bytes"],cp["sha256"]),"retain_epoch_checker")
    put("inputs-before.json",js(watch))
    args=[sys.executable,"-I","-S","-B",str(O/"source/runner.py"),"--profile",pp["path"],"--profile-sha256",pp["sha256"]]
    native=ck.run_phase(O,"native24",args+["--mode","native","--output",str(O/"native")],900,sup.supervise)
    print(json.dumps({"native24":"terminal0"}),flush=True)
    replay=ck.run_phase(O,"replay24",args+["--mode","replay","--replay",str(O/"native"),"--output",str(O/"replay")],900,sup.supervise)
    nr=json.loads(read(O/"native/report.json"));rp=json.loads(read(O/"replay/report.json"))
    raw=read(O/"native/case-results.jsonl");rows=[json.loads(x) for x in raw.splitlines()]
    need(raw==read(O/"replay/case-results.jsonl") and len(rows)==24 and rp["saved_wire_complete_bytes_equal"] is True,"full native observations and saved-wire replay byte equal")
    differences=[];unsupported=[];fields=[0];equal_cases=0
    def walk(x,y,path,case):
        if isinstance(y,dict) and y.get("availability")=="UNAVAILABLE":
            need(path.endswith(".version") and ".steps[" in path and y.get("substituted_metadata") is False,"only explicitly missing no-touch version")
            unsupported.append({"case_id":case,"field":path,"reference":x,"candidate":y});return []
        fields[0]+=1
        if type(x) is not type(y):return [{"field":path,"reference":x,"candidate":y}]
        if isinstance(x,dict):
            ds=[]
            for key in sorted(set(x)|set(y)):
                if key not in x:ds.append({"field":path+"."+key,"reference_missing":True,"candidate":y[key]})
                elif key not in y:ds.append({"field":path+"."+key,"reference":x[key],"candidate_missing":True})
                else:ds+=walk(x[key],y[key],path+"."+key,case)
            return ds
        if isinstance(x,list):
            if len(x)!=len(y):return [{"field":path,"reference_length":len(x),"candidate_length":len(y)}]
            return [d for i,(u,v) in enumerate(zip(x,y)) for d in walk(u,v,path+"["+str(i)+"]",case)]
        return [] if json.dumps(x,allow_nan=False)==json.dumps(y,allow_nan=False) else [{"field":path,"reference":x,"candidate":y}]
    for case,ref,row in zip(inp["plan"],refs,rows):
        need(row["case_id"]==case["id"],"same complete case order")
        delta=walk(ref,row["semantic"],"semantic",case["id"])
        if delta:differences.append({"case_id":case["id"],"dtype":case["dtype"],"scenario":case["scenario"]["name"],"differences":delta})
        else:equal_cases+=1
    diff=put("differences.json",js(differences));un=put("unavailable-fields.json",js(unsupported))
    for path,pin in list(watch.items()):read(path,pin["bytes"],pin["sha256"])
    put("inputs-after.json",js(watch))
    report={"schema":"heptatorch.retain-epoch.independent-native-diagnostic.r40.v1",
        "status":"COMPLETE_WITH_UNSUPPORTED_FIELDS_OR_DIFFERENCES" if differences or unsupported else "PASS_BOUNDED_DIAGNOSTIC",
        "cases":24,"captured":nr["captured"],"raised":nr["raised"],
        "observed_fields_equal_cases":equal_cases,"cases_with_observed_differences":len(differences),
        "unavailable_fields":len(unsupported),"compared_fields":fields[0],"differences":diff,"unavailable_field_report":un,
        "lifetime_pass":nr["lifetime_pass"],"native_frames":nr["frames"],"native_commands":nr["commands"],
        "saved_wire_full_bytes_equal":True,"phases":[native,replay],"candidate_products":inp["products"],
        "reference":inp["reference"],"reference_report":inp["reference_report"],
        "all_inputs_bytes_and_nine_fields_unchanged":True,"expected_values_computed_in_Python":False,
        "native_executed":True,"Torch_executed_this_run":False,"production_oracle_qualified":False,
        "original12_modified":False,"full24_semantic_parity":not differences and not unsupported,
        "full_pytorch_rewrite_complete":False}
    out=put("report.json",js(report))
    print(json.dumps({"report":out,**{k:report[k] for k in ("status","cases","captured","raised","observed_fields_equal_cases","cases_with_observed_differences","unavailable_fields","compared_fields","lifetime_pass","native_frames")}},sort_keys=True),flush=True)
except BaseException:
    put("failure.json",js({"status":"FAIL","traceback":traceback.format_exc()}));raise
