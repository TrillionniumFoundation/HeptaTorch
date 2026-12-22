#!/usr/bin/env python3
"""Reconstruct Node12 and sum overload layers, cold compile all41 units, and qualify original12 plus frozen32."""
import sys
if not (__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode) or sys.flags.optimize:
    raise SystemExit("use unoptimized python3 -I -S -B")
import argparse, hashlib, json, os, stat, time, types
from pathlib import Path, PurePosixPath

FIELDS=("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns")
WATCH={}
ACCEPTED={}
TREES={}

def need(value,message):
    if not value:
        raise ValueError(message)

def sha(raw):
    return hashlib.sha256(raw).hexdigest()

def encoded(value):
    return (json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()

def unique(pairs):
    obj={}
    for key,value in pairs:
        need(key not in obj,"duplicate JSON key: "+key)
        obj[key]=value
    return obj

def parse(raw):
    return json.loads(raw,object_pairs_hook=unique)

def clean(path):
    need(path.is_absolute() and ".." not in path.parts and not any(p.is_symlink() for p in (path,*path.parents)),"absolute non-symlink path required: "+str(path))

def relative(name):
    path=PurePosixPath(name)
    need(not path.is_absolute() and ".." not in path.parts and str(path)==name and name not in ("","."),"normalized relative path required")
    return Path(name)

def read(path,expected=None,watch=True):
    path=Path(path);clean(path)
    fd=os.open(path,os.O_RDONLY|os.O_NOFOLLOW)
    with os.fdopen(fd,"rb") as handle:
        st=os.fstat(handle.fileno())
        need(stat.S_ISREG(st.st_mode) and st.st_nlink==1,"single-link regular file required: "+str(path))
        before={k:str(getattr(st,k)) for k in FIELDS}
        raw=handle.read()
        need(before=={k:str(getattr(os.fstat(handle.fileno()),k)) for k in FIELDS},"open input changed")
    need(before=={k:str(getattr(path.lstat(),k)) for k in FIELDS},"path input changed")
    state={"bytes":len(raw),"sha256":sha(raw),"physical":before}
    if expected is not None:
        for key in ("bytes","sha256","physical"):
            if key in expected:
                need(state[key]==expected[key],"input "+key+" differs: "+str(path))
    if watch:
        need(str(path) not in WATCH or WATCH[str(path)]==state,"watched input changed: "+str(path))
        WATCH[str(path)]=state
    return raw,state

def pin(path,expected=None):
    _,state=read(path,expected)
    return {"path":str(path),"bytes":state["bytes"],"sha256":state["sha256"]}

def write(path,raw,mode=0o600):
    clean(path);path.parent.mkdir(parents=True,mode=0o700,exist_ok=True);clean(path.parent)
    fd=os.open(path,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,mode)
    with os.fdopen(fd,"wb") as handle:
        need(handle.write(raw)==len(raw),"short write");handle.flush();os.fsync(handle.fileno())
    actual,state=read(path,watch=False);need(actual==raw,"complete output readback differs")
    ACCEPTED[str(path)]=state
    return state

def accept_tree(root):
    clean(root);need(str(root) not in TREES,"tree accepted twice")
    members=[]
    for directory,dirs,files in os.walk(root,followlinks=False):
        for name in dirs:
            need(not (Path(directory)/name).is_symlink(),"symlinked output directory")
        for name in files:
            path=Path(directory)/name;_,state=read(path,watch=False)
            need(str(path) not in ACCEPTED or ACCEPTED[str(path)]==state,"accepted output changed")
            ACCEPTED[str(path)]=state;members.append(str(path.relative_to(root)))
    TREES[str(root)]=sorted(members)

def load_module(path,raw,name):
    module=types.ModuleType(name);module.__file__=str(path)
    exec(compile(raw,str(path),"exec"),module.__dict__)
    return module

def main(argv=None):
    parser=argparse.ArgumentParser(description=__doc__)
    for name in ("repository","basis","compiler","linker","output"):
        parser.add_argument("--"+name,required=True,type=Path)
    parser.add_argument("--inputs-sha256",required=True)
    args=parser.parse_args(argv);package=Path(__file__).absolute().parent
    for path in (package,args.repository,args.basis,args.compiler,args.linker,args.output):
        clean(path)
    need(not args.output.exists(),"fresh output required")
    need(len(args.inputs_sha256)==64 and all(c in "0123456789abcdef" for c in args.inputs_sha256),"full lowercase inputs SHA-256 required")
    raw,index_state=read(package/"INPUTS.json",{"sha256":args.inputs_sha256})
    index=parse(raw)
    need(index["schema"]=="heptatorch.sum-end-to-end.inputs.r40.v1","fixed entry schema")
    own={}
    for name,want in index["files"].items():
        own[name]=read(package/relative(name),want)[0]
    need(Path(__file__).absolute()==package/"run.py" and "run.py" in own,"pinned entry identity")
    repository={}
    for name,want in index["repository_files"].items():
        repository[name]=read(args.repository/relative(name),want)[0]
    need(len(repository)==index["repository_file_count"] and index["repository_file_count"]>133,"complete repository resource closure")
    original_entry=repository[index["entry_parent"]].decode()
    entry_changes=parse(own["run-edits.json"])
    altered_entry=original_entry
    for change in entry_changes:
        need(change["old"] and altered_entry.count(change["old"])==1,"unique entry parent literal")
        altered_entry=altered_entry.replace(change["old"],change["new"],1)
    need(altered_entry.encode()==own["run.py"],"exact entry adaptation")
    for change in reversed(entry_changes):
        need(altered_entry.count(change["new"])==1,"unique inverse entry literal")
        altered_entry=altered_entry.replace(change["new"],change["old"],1)
    need(altered_entry==original_entry,"whole entry inverse")
    for name,raw in own.items():
        if name.endswith(".py"):
            compile(raw,str(package/name),"exec")
    src=args.basis/"tools/current_runtime/source"
    base_manifest=parse(read(src/"manifest.json",index["base"]["manifest"])[0])
    read(src/"runtime.hepta",index["base"]["runtime"])
    need(base_manifest["schema"]=="heptatorch.complete-runtime-source.v1" and base_manifest["runtime"]["functions"]==3935 and len(base_manifest["units"])==40,"fixed complete 3935-function basis")
    names=[]
    for row in base_manifest["units"]:
        name=row["path"];relative(name);need(name not in names,"unique base unit")
        names.append(name);read(src/name,{"sha256":row["sha256"]})
    for name,path in (("compiler",args.compiler),("linker",args.linker)):
        read(path,index["tools"][name]);need(os.access(path,os.X_OK),"tool must be executable")
    expected=parse(own["expected-products.json"])
    need(len(expected)==45 and expected==index["expected_products"],"45 complete expected native products")
    layers=index["layers"]
    for layer in layers.values():
        if "inputs" in layer:
            need(sha(repository[layer["inputs"]])==layer["inputs_sha256"],"pinned source-layer index")
    node_contract=parse(repository[layers["node12"]["contract"]])
    need(node_contract["target"]==index["node12_target"] and node_contract["limits"]==index["limits"],"Node12 parent target contract")
    sum_contract=parse(repository[layers["sum"]["contract"]])
    need(sum_contract["parent"]==index["node12_target"] and sum_contract["target"]==index["target"] and sum_contract["limits"]==index["limits"],"native sum target contract")
    sum_frontend=parse(repository[layers["sum"]["frontend_contract"]])
    need(sum_frontend["schema"]=="heptatorch.sum-overloads32-frontend.r40.v1" and len(sum_frontend["target"]["modules"])==13,"thirteen-module sum frontend contract")
    original=repository[index["cold_plan_parent"]].decode()
    changes=parse(own["cold-plan-edits.json"])
    patched=original
    for change in changes:
        need(change["old"] and patched.count(change["old"])==1,"unique cold-plan parent literal")
        patched=patched.replace(change["old"],change["new"],1)
    need(patched.encode()==own["cold-plan.py"],"exact cold-plan contract adaptation")
    for change in reversed(changes):
        need(patched.count(change["new"])==1,"unique inverse cold-plan literal")
        patched=patched.replace(change["new"],change["old"],1)
    need(patched==original,"whole cold-plan inverse")
    bridge=parse(own["frontend-bridge.json"])
    before=parse(repository[layers["integration"]["client_index"]])
    after=parse(repository[layers["query6"]["frontend_before"]])
    need(len(before)==len(after)==13 and set(before)==set(after),"thirteen frontend modules")
    bridged={}
    for name,want in before.items():
        raw=repository[layers["integration"]["client_root"]+"/"+name]
        need({"bytes":len(raw),"sha256":sha(raw)}==want,"original integration frontend")
        if name in bridge["files"]:
            change=bridge["files"][name];old=change["old"].encode();new=change["new"].encode()
            need(want==change["before"] and raw.count(old)==1,"whole frontend parent and unique bridge")
            altered=raw.replace(old,new,1)
            need(altered.count(new)==1 and altered.replace(new,old,1)==raw,"whole frontend inverse")
            need({"bytes":len(altered),"sha256":sha(altered)}==change["after"],"bridge target")
            raw=altered
        need({"bytes":len(raw),"sha256":sha(raw)}==after[name],"all13 exact query5 frontend targets")
        compile(raw,name,"exec");bridged[name]=raw
    need(set(bridge["files"])=={"_tensor.py","_native.py"},"two complete frontend edits")
    template=parse(own["qualification-template.json"])
    need(template["schema"]=="heptatorch.node12-qualification.relative-template.r40.v1","relative qualification schema")
    controller=repository[template["controller"]]
    need(controller==repository[layers["node12"]["root"]+"/evidence/node12-controller.py"],"unchanged native12 controller")
    sum_template=parse(own["sum32-template.json"])
    need(sum_template["schema"]=="heptatorch.sum32-qualification.relative-template.r40.v1","relative sum32 qualification schema")
    sum_controller=repository[sum_template["controller"]]
    need(sum_controller==repository[layers["sum"]["root"]+"/evidence/native32-controller.py"],"unchanged native32 controller")
    check_path=args.repository/index["check"]
    supervisor_path=args.repository/index["supervisor"]
    check=load_module(check_path,repository[index["check"]],"node12_entry_check")
    supervisor=load_module(supervisor_path,repository[index["supervisor"]],"node12_entry_supervisor")
    for path,state in tuple(WATCH.items()):
        read(path,state)
    os.umask(0o077);out=args.output;out.mkdir(mode=0o700)
    start=time.monotonic();phases=[]
    report={"schema":"heptatorch.sum-end-to-end.report.r40.v1","status":"RUNNING","phases":phases,"full_pytorch_rewrite_complete":False,"production_defaults_changed":False}
    write(out/"request.json",encoded({**{k:str(getattr(args,k)) for k in ("repository","basis","compiler","linker","output")},"inputs_sha256":args.inputs_sha256}))
    write(out/"inputs-before.json",encoded(WATCH))
    phase_root=out/"phases";phase_root.mkdir(mode=0o700)
    python="/usr/bin/python3"
    def phase(label,argv,timeout=180):
        terminal=check.run_phase(phase_root,label,list(map(str,argv)),timeout,supervisor.supervise)
        request=phase_root/(label+"-request.json");receipt=phase_root/(label+"-terminal.json")
        request_raw,_=read(request,watch=False);receipt_raw,_=read(receipt,watch=False)
        need(parse(request_raw)=={"argv":list(map(str,argv)),"timeout_seconds":timeout,"environment":{"PATH":""},"automatic_retry":False},"actual phase invocation")
        need(parse(receipt_raw)==terminal,"actual phase receipt")
        for suffix in ("-request.json","-terminal.json",".stdout",".stderr"):
            p=phase_root/(label+suffix);_,s=read(p,watch=False);ACCEPTED[str(p)]=s
        for stream in ("stdout","stderr"):
            s=ACCEPTED[str(phase_root/(label+"."+stream))]
            need({k:s[k] for k in ("bytes","sha256")}==terminal[stream],"completed stream bytes")
        phases.append({"label":label,"terminal":terminal})
        print(json.dumps({"phase":label,"exit_code":terminal["exit_code"],"status":terminal["supervision"]["status"]},sort_keys=True),flush=True)
    def run_layer(name,basis,destination,extra=()):
        layer=layers[name];argv=[python,"-I","-S","-B",args.repository/layer["entry"],"--basis",basis,"--output",destination]
        if "inputs_sha256" in layer and name!="query6":
            argv+=["--inputs-sha256",layer["inputs_sha256"]]
        argv+=list(extra);phase(name+("-frontend" if "--frontend" in extra else "-source"),argv)
        rr=parse(read(destination/layer["report"])[0]);need(rr["status"]==layer["status"],"source-layer complete status")
        accept_tree(destination);return rr
    wrapper="import hashlib,io,sys;from pathlib import Path;p=Path(sys.argv[1]);r=p.read_bytes();assert hashlib.sha256(r).hexdigest()==sys.argv[3];sys.stdin=io.StringIO(Path(sys.argv[2]).read_text());exec(compile(r,str(p),'exec'),{'__file__':str(p),'__name__':'__main__'})"
    try:
        integration=run_layer("integration",args.basis,out/"integration")
        query5=run_layer("query5",out/"integration/candidate",out/"query5")
        query6=run_layer("query6",out/"query5",out/"query6")
        node12=run_layer("node12",out/"query6",out/"node12")
        need({k:node12["target_census"][k] for k in index["node12_target"]["summary"]}==index["node12_target"]["summary"] and node12["target_census"]["complete_core_bodies_matched"]==3941,"complete Node12 parent source census")
        for name,want in index["node12_target"]["files"].items():
            read(out/"node12"/name,want)
        sum_source=run_layer("sum",out/"node12",out/"candidate")
        need({k:sum_source["target_census"][k] for k in index["target"]["summary"]}==index["target"]["summary"] and sum_source["target_census"]["complete_core_bodies_matched"]==3941 and sum_source["target_census"]["source_sha256"]==expected["runtime.hepta"]["sha256"] and sum_source["source_external_calls_including_support"]==32768 and sum_source["limits"]==index["limits"],"complete sum target source census")
        for name,want in index["target"]["files"].items():
            read(out/"candidate"/name,want)
        sl=layers["sum"]
        phase("sum-source-inverse",[python,"-I","-S","-B",args.repository/sl["entry"],"--basis",out/"candidate","--output",out/"sum-inverse","--inputs-sha256",sl["inputs_sha256"],"--reverse"])
        inverse=parse(read(out/"sum-inverse/source-reconstruction-report.json")[0])
        need(inverse["status"]=="PASS_EXACT_SOURCE_RECONSTRUCTION" and inverse["direction"]=="reverse" and inverse["all_bytes_and_nine_physical_fields_unchanged"] is True,"sum inverse status")
        for name,want in index["node12_target"]["files"].items():
            need(read(out/"sum-inverse"/name,want)[0]==read(out/"node12"/name,want)[0],"complete45-file source inverse")
        accept_tree(out/"sum-inverse")
        for name,raw in bridged.items():
            basis_raw=read(out/"integration/candidate/client/heptatorch"/name,before[name])[0]
            need(basis_raw==repository[layers["integration"]["client_root"]+"/"+name],"actual reconstructed frontend basis")
            write(out/"frontend/query5"/name,raw)
        accept_tree(out/"frontend/query5")
        run_layer("query6",out/"frontend/query5",out/"frontend/query6",("--frontend",))
        fe=layers["frontend97"]
        phase("frontend97",[python,"-I","-S","-B",args.repository/fe["entry"],"--base",out/"frontend/query6","--inputs-sha256",fe["inputs_sha256"],"--output",out/"frontend97"])
        frontend=parse(read(out/"frontend97/portable-report.json")[0])
        need(frontend["status"]=="PASS_FRONTEND_AND_DECODER97" and frontend["counts"]=={"total":97,"passed":97,"failed":0},"all97 decoder controls")
        accept_tree(out/"frontend97")
        parent_frontend=out/"frontend97/frontend/client/heptatorch"
        client_root=out/"sum-frontend/client/heptatorch"
        for name,want in sum_frontend["parent"]["modules"].items():
            read(parent_frontend/name,want)
        phase("sum-frontend",[python,"-I","-S","-B",args.repository/sl["frontend_entry"],"--basis",parent_frontend,"--output",client_root,"--inputs-sha256",sl["inputs_sha256"]])
        sum_fe_report=parse(read(phase_root/"sum-frontend.stdout")[0])
        need(sum_fe_report["status"]=="PASS_EXACT_THIRTEEN_MODULES" and sum_fe_report["all_input_and_output_bytes_and_nine_fields_unchanged"] is True,"sum frontend exact status")
        for name,want in sum_frontend["target"]["modules"].items():
            raw,_=read(client_root/name,want);compile(raw,name,"exec")
        client_index=out/"sum-frontend/CLIENT_INPUTS.json"
        client_index_raw=repository[sl["client_index"]]
        need(parse(client_index_raw)==sum_frontend["target"]["modules"],"complete sum client index")
        write(client_index,client_index_raw)
        write(out/"sum-frontend/report.json",encoded(sum_fe_report));accept_tree(out/"sum-frontend")
        phase("sum-frontend-inverse",[python,"-I","-S","-B",args.repository/sl["frontend_entry"],"--basis",client_root,"--output",out/"sum-frontend-inverse","--inputs-sha256",sl["inputs_sha256"],"--reverse"])
        inverse_fe=parse(read(phase_root/"sum-frontend-inverse.stdout")[0])
        need(inverse_fe["status"]=="PASS_EXACT_THIRTEEN_MODULES" and inverse_fe["all_input_and_output_bytes_and_nine_fields_unchanged"] is True,"sum frontend inverse status")
        for name,want in sum_frontend["parent"]["modules"].items():
            need(read(out/"sum-frontend-inverse"/name,want)[0]==read(parent_frontend/name,want)[0],"complete13-module frontend inverse")
        accept_tree(out/"sum-frontend-inverse")
        tooling=out/"tooling"
        for rel in (index["check"],index["supervisor"],index["elf_inspector"]):
            write(tooling/"repository"/rel,repository[rel])
        for name,path,base in (("compiler",args.compiler,"stack-module-compiler"),("linker",args.linker,"stack-linker-session")):
            write(tooling/"warning-rebuild-v1/owned/base/toolchain"/base,read(path,index["tools"][name])[0],0o500)
        accept_tree(tooling)
        summary=index["target"]["summary"]
        cold={"root":str(out),"source_report":pin(out/"candidate/source-reconstruction-report.json"),"recovery":str(tooling),
              "check":index["repository_files"][index["check"]],"supervisor":index["repository_files"][index["supervisor"]],
              "elf_inspector":index["repository_files"][index["elf_inspector"]],
              "runtime":{**summary,**expected["runtime.hepta"]},"manifest":expected["manifest.json"],
              "units":41,"source_external_calls":32768,"limits":index["limits"]}
        cold_request=out/"cold-request.json";write(cold_request,encoded(cold))
        cold_controller=package/"cold-plan.py"
        phase("cold41",[python,"-I","-S","-B","-c",wrapper,cold_controller,cold_request,index["files"]["cold-plan.py"]["sha256"]],240)
        cold_path=out/"cold-qualification-v1/report.json";cold_report=parse(read(cold_path)[0])
        need(cold_report["status"]=="PASS_ONE_COLD_BUILD" and cold_report["products"]["cold1"]["whole_products"]==expected and cold_report["actual_elf_external_calls"]==32768,"all45 exact fresh cold products")
        need(cold_report["all_input_and_output_bytes_and_nine_physical_fields_unchanged"] is True,"cold inputs and products stable")
        accept_tree(out/"cold-qualification-v1")
        native=out/"cold-qualification-v1/cold1"
        product_names={"image":"heptatorch","runtime":"runtime.hepta","manifest":"manifest.json","build":"build.json"}
        products={k:pin(native/v,expected.get(v)) for k,v in product_names.items()}
        # Sum frontend and client_index were constructed and inverted above.
        qual={"root":str(out/"native12"),"script":controller.decode(),"bindings":str(client_root),"client_index":pin(client_index),
              "cold_report":pin(cold_path),"products":products,"check":pin(check_path),"supervisor":pin(supervisor_path),
              "fixture":{"root":str(args.repository/template["fixture_root"]),"index":pin(args.repository/template["fixture_index"])},
              "reference":pin(args.repository/template["reference"]),"reference2":pin(args.repository/template["reference2"]),
              "source_files":{name:pin(args.repository/rel) for name,rel in template["source_files"].items()}}
        qual_path=out/"native12-request.json";write(qual_path,encoded(qual))
        binding={"schema":"heptatorch.sum.end-to-end.explicit-products.r40.v1","products":products,"cold_report":pin(cold_path),"client_root":str(client_root),"client_index":pin(client_index)}
        write(out/"explicit-products.json",encoded(binding))
        print(json.dumps({"status":"PASS_FRESH_COLD_45_PRODUCTS","binding":pin(out/"explicit-products.json"),"native_directory":str(native)},sort_keys=True),flush=True)
        phase("native12",[python,"-I","-S","-B","-c",wrapper,args.repository/template["controller"],qual_path,index["repository_files"][template["controller"]]["sha256"]],420)
        qualification=parse(read(out/"native12/report.json")[0])
        need(qualification["status"]=="PASS" and qualification["cases"]==qualification["passed"]==12 and qualification["failed"]==0,"complete original12 semantic population")
        need(qualification["lifetime_pass"] is True and qualification["complete_saved_wire_replay_equal"] is True,"original12 lifetime and saved wire")
        need(qualification["all_inputs_and_accepted_outputs_full_bytes_and_nine_fields_unchanged"] is True and qualification["frozen_population_observer_expected_unchanged"] is True,"native12 complete input binding")
        accept_tree(out/"native12")
        sum_qual={"root":str(out/"native32"),"script":sum_controller.decode(),"bindings":str(client_root),"client_index":pin(client_index),
                  "cold_report":pin(cold_path),"products":products,"check":pin(check_path),"supervisor":pin(supervisor_path),
                  "fixture":{"root":str(args.repository/sum_template["fixture_root"]),"index":pin(args.repository/sum_template["fixture_index"])},
                  "reference":pin(args.repository/sum_template["reference"]),"reference2":pin(args.repository/sum_template["reference2"]),
                  "source_files":{name:pin(args.repository/rel) for name,rel in sum_template["source_files"].items()}}
        sum_qual_path=out/"native32-request.json";write(sum_qual_path,encoded(sum_qual))
        phase("native32",[python,"-I","-S","-B","-c",wrapper,args.repository/sum_template["controller"],sum_qual_path,index["repository_files"][sum_template["controller"]]["sha256"]],420)
        sum_qualification=parse(read(out/"native32/report.json")[0])
        need(sum_qualification["status"]=="PASS" and sum_qualification["cases"]==sum_qualification["passed"]==32 and sum_qualification["failed"]==0,"complete frozen32 sum population")
        need(sum_qualification["lifetime_pass"] is True and sum_qualification["complete_saved_wire_replay_equal"] is True,"sum32 lifetime and saved wire")
        need(sum_qualification["all_inputs_and_accepted_outputs_full_bytes_and_nine_fields_unchanged"] is True and sum_qualification["frozen_population_observer_expected_unchanged"] is True,"native32 complete input binding")
        accept_tree(out/"native32");accept_tree(phase_root)
        for directory,members in TREES.items():
            observed=[]
            for d,dirs,files in os.walk(directory,followlinks=False):
                for n in dirs:
                    need(not (Path(d)/n).is_symlink(),"final output directory symlink")
                observed.extend(str((Path(d)/n).relative_to(directory)) for n in files)
            need(sorted(observed)==members,"accepted tree membership changed")
        for path,state in tuple(ACCEPTED.items()):
            need(read(path,state,watch=False)[1]==state,"accepted output identity changed")
        for path,state in tuple(WATCH.items()):
            read(path,state)
        write(out/"inputs-after.json",encoded(WATCH))
        write(out/"accepted-output-states.json",encoded(ACCEPTED))
        write(out/"accepted-output-trees.json",encoded(TREES))
        report.update(status="PASS_SOURCE_COLD_NATIVE12_AND_SUM32",base_functions=3935,target=summary,
            source_external_calls_including_support=32768,actual_elf_external_calls=32768,external_call_headroom=0,
            fixed_limits=index["limits"],cold_products=expected,source_report=pin(out/"candidate/source-reconstruction-report.json"),
            frontend_report=pin(out/"sum-frontend/report.json"),decoder_report=pin(out/"frontend97/portable-report.json"),cold_report=pin(cold_path),native12_report=pin(out/"native12/report.json"),native32_report=pin(out/"native32/report.json"),
            decoder_controls={"total":97,"passed":97,"failed":0},
            original12={k:qualification[k] for k in ("cases","passed","failed","compared_fields","lifetime_pass","complete_saved_wire_replay_equal","native_frames","native_commands")},
            sum32={k:sum_qualification[k] for k in ("cases","passed","failed","compared_fields","lifetime_pass","complete_saved_wire_replay_equal","native_frames","native_commands")},
            native_compiler_and_linker_processes=42,objects_reused=False,
            all_input_and_accepted_output_bytes_and_nine_physical_fields_unchanged=True,
            all_phase_invocations_receipts_and_streams_bound=True,all_accepted_tree_memberships_unchanged=True,
            original12_and_sum32_controller_observer_and_expectations_unchanged=True,cold_plan_exact_forward_and_inverse=True,entry_exact_forward_and_inverse=True,complete45_file_sum_source_inverse=True,complete13_module_sum_frontend_inverse=True,
            frontend_query5_exact_forward_and_inverse=True,torch_executed=False,network_used=False,
            all17_full_rewrite_gates="HOLD",seconds=time.monotonic()-start)
        raw=encoded(report);write(out/"report.json",raw)
        print(json.dumps({"status":report["status"],"report":{"path":str(out/"report.json"),"bytes":len(raw),"sha256":sha(raw)},"target":summary,"original12":report["original12"],"sum32":report["sum32"]},sort_keys=True),flush=True)
    except BaseException as error:
        report.update(status="FAIL",error={"type":type(error).__name__,"message":str(error)},seconds=time.monotonic()-start)
        write(out/"failure.json",encoded(report))
        raise

if __name__=="__main__":
    main()
