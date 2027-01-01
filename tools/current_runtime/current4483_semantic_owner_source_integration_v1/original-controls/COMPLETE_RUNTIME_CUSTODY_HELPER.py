#!/usr/bin/env python3
"""One fresh bounded finite Owner component, using exact previously frozen source."""
import argparse,base64,contextlib,gc,hashlib,io,json,os,pwd,resource,signal,stat,subprocess,sys,time,traceback,types,zipfile,zlib
from pathlib import Path,PurePosixPath
PINS=json.loads(r'''{"origin_delivery":{"bytes":51450,"sha256":"78744fdb9d06f4d69afaad76dcc517ab522396840d0ddb779581db5b2d9c0587","git_blob_sha":"2e24b892a0ed2afe99c94c9aa8b406fadb1df7e9"},"finite_delivery":{"bytes":7260,"sha256":"24d5ca19ecd00f7a0df5f5f2e31c9c9b0216699daffe677c5e87ff15f02c5460","git_blob_sha":"2ca105433b4c9c1ad0ed9cd3d900318a246daf80"},"zip_readback":{"bytes":159947,"sha256":"d44827cb60dc14bfcf03f4b3b7b6de9eb2a6e9b1b619d2c8495b7f20d08e807b","git_blob_sha":"650af28702646d3ca123c4c8a30e87ff2fcc839b"},"runtime":{"bytes":15674964,"sha256":"917d6c66328fd743545e338ba41b0d05179e8090ed2699c5cce6c80305fc71d2"},"zip":{"bytes":11902703,"sha256":"e0ec76fffad7ba766e978e5aa7c9b1c9781dc04aa87ab7cdf93e0c470dded490"}}''')
ORIGIN_PREFIX="reports/current110-fresh-origin53040658054-complete-v1"
FINITE_PREFIX="tools/current_runtime/current110_current4483_finite_owner_component_v1"
RUNTIME_MEMBER="preparation/composition/package/source82/tools/current_runtime/source/runtime.hepta"
RUNNER_NAME="RUN_NEW_LOCAL_CURRENT4483_FINITE_OWNER.v2.py"
WATCH={}
def need(value,message):
    if not value:raise AssertionError(message)
def pin(raw):return {"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest()}
def git_id(raw):return hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()
def fields(s):return [s.st_dev,s.st_ino,s.st_mode,s.st_uid,s.st_gid,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
def absolute(p):
    p=Path(p);need(p.is_absolute()and str(p)==os.path.normpath(str(p)),"normalized absolute path");return p
def relative(s):
    p=PurePosixPath(s);need(s and not p.is_absolute()and str(p)==s and all(x not in ("",".","..")for x in p.parts),"safe canonical relative path");return p
def whole(path,want=None):
    path=absolute(path);handles=[];fd=None
    try:
        parent=os.open(path.anchor,os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW);handles.append(parent)
        for name in path.parts[1:-1]:
            parent=os.open(name,os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW,dir_fd=parent);handles.append(parent)
        fd=os.open(path.name,os.O_RDONLY|os.O_NOFOLLOW|os.O_NONBLOCK,dir_fd=parent)
        before=os.fstat(fd);need(stat.S_ISREG(before.st_mode),"regular source/input/output")
        if want is not None:need(before.st_size==want["bytes"],"exact complete expected size")
        parts=[];n=0
        while True:
            b=os.read(fd,65536)
            if not b:break
            parts.append(b);n+=len(b);need(n<=before.st_size,"bounded whole file read")
        raw=b"".join(parts);after=os.fstat(fd)
        need(fields(before)==fields(after)==fields(os.stat(path.name,dir_fd=parent,follow_symlinks=False))and n==before.st_size,"whole EOF and nine fields")
        got=pin(raw)
        if want is not None:
            need(got=={k:want[k]for k in("bytes","sha256")},"whole source pin")
            if"git_blob_sha"in want:need(git_id(raw)==want["git_blob_sha"],"whole Git identity")
        row={"path":str(path),**got,"nine_fields":fields(after),"whole_EOF":True}
        if str(path)in WATCH:need(WATCH[str(path)]==row,"stable original current entity")
        WATCH[str(path)]=row
        return raw
    finally:
        if fd is not None:os.close(fd)
        for f in reversed(handles):os.close(f)
def create(path,raw,want=None):
    path=absolute(path)
    with path.open("xb")as f:f.write(raw);f.flush();os.fsync(f.fileno())
    need(whole(path,want or pin(raw))==raw,"new controlled copy whole readback");return dict(WATCH[str(path)])
def emit(path,obj):return create(path,(json.dumps(obj,sort_keys=True,indent=2,allow_nan=False)+"\n").encode())
def module(raw,name,path):
    m=types.ModuleType(name);m.__file__=str(path);sys.modules[name]=m;exec(compile(raw,str(path),"exec"),m.__dict__);return m
def timeout(signum,frame):raise TimeoutError("whole finite component wall budget 120 seconds")
def manager_seconds(value):
    if value=="2min":return 120
    if value=="120s":return 120
    if value=="120000000us":return 120
    raise AssertionError("unexpected exact120s manager duration "+repr(value))
def cgroup_observation(unit):
    raw=Path("/proc/self/cgroup").read_text()
    rows=[x[3:]for x in raw.splitlines()if x.startswith("0::")]
    need(len(rows)==1,"one unified actual cgroup")
    cg=rows[0];need(cg.startswith("/")and".."not in PurePosixPath(cg).parts,"safe actual cgroup")
    root=Path("/sys/fs/cgroup");path=root/cg.lstrip("/")
    need(path.is_dir(),"actual cgroup directory")
    props=["ControlGroup","MainPID","ExecMainPID","User","MemoryMax","MemoryAccounting","RuntimeMaxUSec","LimitCPU","LimitAS","KillMode","InvocationID","ActiveState","SubState"]
    process=subprocess.run(["/usr/bin/systemctl","show",unit,"--no-pager","--property="+",".join(props)],stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=5,check=False)
    need(process.returncode==0 and process.stderr==b"","complete manager observation")
    text=process.stdout.decode();pairs=dict(x.split("=",1)for x in text.splitlines()if"="in x)
    need(set(pairs)==set(props),"all manager properties")
    need(pairs["ControlGroup"]==cg and int(pairs["MainPID"])==os.getpid()and int(pairs["ExecMainPID"])==os.getpid(),"actual own unit process")
    need(pairs["User"]in(str(os.getuid()),pwd.getpwuid(os.getuid()).pw_name),"actual same UID service")
    need(pairs["MemoryMax"]=="2147483648"and pairs["MemoryAccounting"]=="yes"and manager_seconds(pairs["RuntimeMaxUSec"])==120,"original2GiB120s manager limits")
    need(pairs["LimitCPU"]=="90"and pairs["LimitAS"]=="2147483648"and pairs["KillMode"]=="control-group","original90CPU2GiBAS and complete group cleanup")
    need(pairs["ActiveState"]=="active"and pairs["SubState"]=="running"and len(pairs["InvocationID"])==32,"live unique original invocation")
    values={n:(path/n).read_text()for n in("memory.max","memory.current","memory.peak","memory.events","cpu.stat","pids.current")}
    need(values["memory.max"].strip()=="2147483648","actual cgroup2GiB")
    ancestors=[];walk=path
    while True:
        ancestors.append({"path":str(walk),"cpu.max":(walk/"cpu.max").read_text()if(walk/"cpu.max").exists()else None,"memory.max":(walk/"memory.max").read_text()if(walk/"memory.max").exists()else None})
        if walk==root:break
        walk=walk.parent
    return {"proc_self_cgroup":raw,"path":cg,"pid":os.getpid(),"uid":os.getuid(),"unit":unit,"manager_stdout":text,"manager_stderr":"","manager_exit":0,"properties":pairs,"kernel_files":values,"ancestors":ancestors}

def bind_delivery(repo,prefix,want,count):
    path=repo/prefix/"COMPLETE_DELIVERY.json";raw=whole(path,want);d=json.loads(raw)
    need(d["install_prefix"]==prefix+("/"if prefix==FINITE_PREFIX else"")and len(d["files"])==count,"exact complete frozen delivery")
    names=set();rows=[]
    for row in d["files"]:
        name=str(relative(row["name"]));need(name not in names,"unique fixed source path");names.add(name)
        if"install_target"in row:need(row["install_target"]==prefix+"/"+name,"fixed installation role")
        body=whole(repo/prefix/name,row)
        rows.append({"name":name,"source":dict(WATCH[str(repo/prefix/name)]),"git_blob_sha":row["git_blob_sha"]})
        del body
    return d,rows
def restore_exact_runtime(repo,origin,inputs):
    report_path=repo/ORIGIN_PREFIX/"COMPLETE_ORIGINAL_ZIP_READBACK.json"
    report=json.loads(whole(report_path,PINS["zip_readback"]))
    need(report["file_count"]==263 and report["expanded_bytes"]==68798769 and report["zip"]==PINS["zip"],"original full artifact census")
    parts=sorted((x for x in origin["files"]if x["name"].startswith("original-zip-transport/")),key=lambda x:x["index"])
    need(len(parts)==61,"all61 original frozen ZIP transport parts")
    archive=inputs/"ORIGINAL_FRESH_ORIGIN_ARTIFACT.zip";h=hashlib.sha256();offset=0
    with archive.open("xb")as out:
        for i,row in enumerate(parts):
            obj=json.loads(whole(repo/ORIGIN_PREFIX/row["name"],row))
            body=base64.b64decode(obj["base64"],validate=True)
            need(base64.b64encode(body).decode()==obj["base64"],"canonical base64")
            need(obj["schema"]=="heptatorch-exact-official-zip-part-v1"and obj["artifact_id"]==18365299989 and obj["run_id"]==53040658054,"original artifact identity")
            need(obj["index"]==i and obj["offset"]==offset and pin(body)=={k:obj[k]for k in("bytes","sha256")},"ordered complete decoded part")
            need(obj["full_zip_bytes"]==PINS["zip"]["bytes"]and obj["full_zip_sha256"]==PINS["zip"]["sha256"]and obj["is_final_part"]is(i==60),"whole artifact bound")
            out.write(body);h.update(body);offset+=len(body)
        out.flush();os.fsync(out.fileno())
    need(offset==PINS["zip"]["bytes"]and h.hexdigest()==PINS["zip"]["sha256"],"whole original official ZIP")
    whole(archive,PINS["zip"])
    expected={x["name"]:x for x in report["files"]};need(len(expected)==263,"closed original member names")
    actual=[];runtime=inputs/"runtime.hepta"
    with zipfile.ZipFile(archive,"r")as z:
        infos=z.infolist();need(len(infos)==263 and len({x.filename for x in infos})==263,"complete263 ZIP members")
        need(set(x.filename for x in infos)==set(expected),"exact original ZIP member roles")
        for info in infos:
            relative(info.filename);want=expected[info.filename]
            need(not info.is_dir()and not(info.flag_bits&1)and info.compress_type in(0,8),"regular unencrypted original member")
            need(info.file_size==want["bytes"]and info.compress_size==want["compressed_bytes"]and info.CRC==int(want["crc32"],16),"complete original central metadata")
            digest=hashlib.sha256();crc=0;n=0;out=None
            try:
                if info.filename==RUNTIME_MEMBER:out=runtime.open("xb")
                with z.open(info,"r")as member:
                    while True:
                        piece=member.read(65536)
                        if not piece:break
                        n+=len(piece);need(n<=want["bytes"],"bounded original decoded member")
                        digest.update(piece);crc=zlib.crc32(piece,crc)
                        if out is not None:out.write(piece)
                if out is not None:out.flush();os.fsync(out.fileno())
            finally:
                if out is not None:out.close()
            need(n==want["bytes"]and digest.hexdigest()==want["sha256"]and crc==info.CRC,"whole original member CRC SHA EOF")
            actual.append({"name":info.filename,"bytes":n,"sha256":digest.hexdigest(),"CRC32":format(crc,"08x"),"whole_EOF":True})
    need(sum(x["bytes"]for x in actual)==68798769,"complete original expanded population")
    whole(runtime,PINS["runtime"]);whole(archive,PINS["zip"])
    return runtime,{"original_artifact":PINS["zip"],"original263_members":actual,"new_runtime":dict(WATCH[str(runtime)]),"original_old_CI_inode_identity_inherited":False}
def main():
    started=time.monotonic();resource.setrlimit(resource.RLIMIT_CPU,(90,90));resource.setrlimit(resource.RLIMIT_AS,(2147483648,2147483648))
    signal.signal(signal.SIGALRM,timeout);signal.alarm(120);sys.dont_write_bytecode=True
    p=argparse.ArgumentParser();p.add_argument("--repo",required=True);p.add_argument("--output",required=True);p.add_argument("--head",required=True);p.add_argument("--unit",required=True);p.add_argument("--self-bytes",type=int,required=True);p.add_argument("--self-sha256",required=True);q=p.parse_args()
    q.repo=absolute(q.repo);q.output=absolute(q.output);need(len(q.head)==40 and all(c in"0123456789abcdef"for c in q.head),"actual requested Git head")
    run_id=os.environ.get("GITHUB_RUN_ID","");attempt=os.environ.get("GITHUB_RUN_ATTEMPT","")
    need(run_id.isdigit()and attempt=="1"and q.unit=="heptatorch-current4483-finite-owner-"+run_id+"-"+attempt+".service","one fresh push identity, no workflow retry")
    need(os.environ.get("GITHUB_SHA")==q.head,"actual event head")
    need(not q.output.exists(),"create-only actual component root");q.output.mkdir(mode=0o700)
    observations=[];component_code=None;component_rc=None
    try:
        head=whole(q.repo/".git/HEAD").decode().strip();need(head==q.head,"detached exact checked-out event head")
        controller=whole(absolute(Path(__file__).absolute()),{"bytes":q.self_bytes,"sha256":q.self_sha256})
        observations.append(cgroup_observation(q.unit))
        origin,origin_rows=bind_delivery(q.repo,ORIGIN_PREFIX,PINS["origin_delivery"],93)
        finite,finite_rows=bind_delivery(q.repo,FINITE_PREFIX,PINS["finite_delivery"],15)
        inputs=q.output/"inputs";inputs.mkdir(mode=0o700)
        create(inputs/"EXECUTED_ACTIONS_CONTROLLER.py",controller,pin(controller))
        create(inputs/"ORIGINAL_INPUT_DELIVERY.json",whole(q.repo/ORIGIN_PREFIX/"COMPLETE_DELIVERY.json",PINS["origin_delivery"]),PINS["origin_delivery"])
        create(inputs/"ORIGINAL_FINITE_DELIVERY.json",whole(q.repo/FINITE_PREFIX/"COMPLETE_DELIVERY.json",PINS["finite_delivery"]),PINS["finite_delivery"])
        runtime,restoration=restore_exact_runtime(q.repo,origin,inputs)
        runner_entry=next(x for x in finite["files"]if x["name"]==RUNNER_NAME)
        component_code=whole(q.repo/FINITE_PREFIX/RUNNER_NAME,runner_entry)
        runner_path=inputs/RUNNER_NAME;create(runner_path,component_code,runner_entry)
        component=module(component_code,"original_unchanged_finite_owner_component",runner_path)
        need(len(component.CONTROLS)==8 and component.RUNTIME==PINS["runtime"],"original complete eight controls and current runtime")
        controls=inputs/"controls";controls.mkdir()
        for name,want in component.CONTROLS.items():
            body=whole(q.repo/FINITE_PREFIX/"controls"/str(relative(name)),want);create(controls/name,body,want)
        original_model=(controls/"ORIGINAL_QUERY_JOURNAL_BULK_IO.py").read_bytes()
        current_model=(controls/"CHECK_CURRENT4483_QUERY_JOURNAL_BULK.v1.py").read_bytes()
        need(b"w=bytearray(base);init.put(w,8,65536)"in original_model and b"v.run('owner_inspect_journal_transfer',[w,o,r,b,65536,False])"in original_model and b"v.run('owner_inspect_journal_transfer',[w,o,r,b,65536,True])"in original_model,"unchanged source-owned full65536 alias witness")
        emit(q.output/"COMPLETE_ROOT_INPUT_BINDING.json",{"schema":"heptatorch.current4483.finite-owner.ci.complete-root-inputs.v1","head":q.head,"origin_delivery":origin_rows,"finite_delivery":finite_rows,"runtime_restoration":restoration,"actual_new_root_entities":list(WATCH.values()),"component_main_not_yet_started":True,"strict_bridge_or_current64_identity_inherited":False})
        del origin_rows,finite_rows,restoration,original_model,current_model;gc.collect()
        saved=sys.argv;out=io.StringIO();err=io.StringIO()
        try:
            sys.argv=[str(runner_path),"--runtime",str(runtime),"--controls",str(controls),"--output",str(q.output/"component")]
            with contextlib.redirect_stdout(out),contextlib.redirect_stderr(err):component_rc=component.main()
        finally:
            sys.argv=saved
            create(q.output/"FINITE_COMPONENT.stdout",out.getvalue().encode())
            create(q.output/"FINITE_COMPONENT.stderr",err.getvalue().encode())
        need(component_rc==0,"original finite component returned zero")
        component_raw=whole(q.output/"component/REPORT.json");result=json.loads(component_raw)
        need(result["status"]=="PASS_NEW_LOCAL_CURRENT4483_FINITE_OWNER_COMPONENT"and result["aggregate_cgroup_admission"]is False,"unchanged original finite report, no rewritten qualification")
        need(err.getvalue()==""and json.loads(out.getvalue())["report"]["sha256"]==pin(component_raw)["sha256"],"complete actual component stdout/report join")
        for key in("historical_current64_physical_identity_inherited","missing_eight_historical_guard_outputs_used","bridge_main_executed","current64_guard_main_executed","native_executed","Torch_executed","Core_models_started","Core_gate_grant_issued","runtime_qualified","full_pytorch_rewrite_complete"):
            need(result[key]is False,"original no transferred qualification "+key)
        need(result["full_SOURCE_admission"]is None and result["whole_Owner_semantic_equivalence"]is None,"SOURCE and whole Owner remain pending")

        need(result["controller"]==pin(component_code),"actual unchanged finite controller report")
        mr=result["original_model_report"]
        need(mr["entry_cases"]==52 and mr["whole_wrapper_cases"]==48 and mr["adversarial_scratch_cases"]==4 and mr["header_admitted_edge_cases"]==7 and mr["truncated_prefixes"]==96 and mr["actual_mutants_rejected"]==2,"all original finite populations retained")
        need(mr["maximum"]["descriptor_words"]==65535 and mr["maximum"]["pages"]==256 and mr["maximum"]["journal_bytes"]==529472 and mr["maximum"]["all_three_buffers_restore_exactly"]is True,"original maximum witness retained")
        entity_fields=("device","inode","mode","uid","gid","nlink","bytes","mtime_ns","ctime_ns")
        for row in result["new_local_complete_inputs_and_outputs"]:
            whole(Path(row["path"]),row)
            need(WATCH[row["path"]]["nine_fields"]==[row["entity"][k]for k in entity_fields],"same actual new component physical entity")
        for path in sorted(q.output.rglob("*")):
            need(not path.is_symlink(),"no output symlink")
            if path.is_file():whole(path)
        for path,row in list(WATCH.items()):whole(Path(path),row)
        observations.append(cgroup_observation(q.unit))
        first,last=observations[0],observations[-1]
        need(first["path"]==last["path"]and first["properties"]["InvocationID"]==last["properties"]["InvocationID"],"same actual invocation before and after")
        def stats(text):return {k:int(v)for k,v in(x.split()for x in text.splitlines())}
        before_events=stats(first["kernel_files"]["memory.events"]);after_events=stats(last["kernel_files"]["memory.events"])
        need(after_events["oom"]==before_events["oom"]and after_events["oom_kill"]==before_events["oom_kill"],"no actual aggregate OOM")
        cpu_stat=stats(last["kernel_files"]["cpu.stat"]);need(cpu_stat["usage_usec"]<90000000,"complete actual aggregate CPU below original90s")
        need(int(last["kernel_files"]["memory.peak"])<=2147483648,"actual whole cgroup peak within2GiB")
        for obs in observations:
            for ancestor in obs["ancestors"]:
                value=ancestor["memory.max"]
                need(value is None or value.strip()=="max"or int(value)>=2147483648,"no smaller inherited aggregate bound")
        need(resource.getrlimit(resource.RLIMIT_CPU)==(90,90)and resource.getrlimit(resource.RLIMIT_AS)==(2147483648,2147483648),"unchanged exact component RLIMITs")
        elapsed=time.monotonic()-started;usage=resource.getrusage(resource.RUSAGE_SELF);children=resource.getrusage(resource.RUSAGE_CHILDREN)
        cpu=usage.ru_utime+usage.ru_stime+children.ru_utime+children.ru_stime
        need(elapsed<120 and cpu<90,"whole bootstrap/component/verification within original budgets")
        summary={"schema":"heptatorch.current4483.finite-owner.actual-actions-v1","status":"PASS_FRESH_ACTIONS_CURRENT4483_FINITE_OWNER_COMPONENT","run_id":run_id,"attempt":attempt,"head":q.head,"unit":q.unit,"controller":pin(controller),"unchanged_finite_runner":pin(component_code),"original_model_populations":{"entries":52,"normal":48,"adversarial":4,"headers":7,"truncated_prefixes":96,"actual_mutants":2,"maximum_aliases":65536,"descriptor_words":65535,"pages":256,"journal_bytes":529472,"word_primitives":list(component.WORDS),"Query_root_cuts":list(component.ROOT_CUTS)},"original_component_report":{"path":str(q.output/"component/REPORT.json"),**pin(component_raw)},"original_component_aggregate_admission_field_retained_false":True,"actual_new_ci_aggregate_cgroup_observed_and_bound":True,"actual_cgroup_observations":observations,"complete_actual_new_inputs_and_outputs":list(WATCH.values()),"actual_CPU_seconds_including_observation_children":cpu,"actual_elapsed_seconds":elapsed,"max_RSS_KiB":usage.ru_maxrss,"budgets":{"CPU_seconds":90,"wall_seconds":120,"address_space_bytes":2147483648,"aggregate_memory_bytes":2147483648},"original65536_alias_source_witness_bound":True,"original_model_and_VM_modified":False,"component_main_executed_once":True,"strict_bridge_main_executed":False,"current64_guard_main_executed":False,"historical_physical_identity_inherited":False,"full_SOURCE_admission":None,"original32_admission":None,"Core_gate_grant_issued":False,"whole_Owner_semantic_equivalence":None,"native_executed":False,"Torch_executed":False,"runtime_qualified":False,"registry_mutated":False,"default_qualification_mutated":False,"full_pytorch_rewrite_complete":False}
        rp=emit(q.output/"REPORT.json",summary)
        need(time.monotonic()-started<120,"whole final report before original wall bound")
        signal.alarm(0);print(json.dumps({"status":summary["status"],"report":rp,"full_SOURCE_admission":None,"runtime_qualified":False},sort_keys=True));return 0
    except BaseException as exc:
        signal.alarm(0)
        failure={"schema":"heptatorch.current4483.finite-owner.actual-actions-failure-v1","status":"FAIL_FRESH_ACTIONS_CURRENT4483_FINITE_OWNER_COMPONENT","error":repr(exc),"traceback":traceback.format_exc(),"elapsed_seconds":time.monotonic()-started,"head":q.head,"run_id":run_id,"attempt":attempt,"component_return_code":component_rc,"observations":observations,"complete_current_entities_observed":list(WATCH.values()),"full_SOURCE_admission":None,"Core_gate_grant_issued":False,"native_executed":False,"runtime_qualified":False}
        try:emit(q.output/"FAILURE.json",failure)
        except BaseException:pass
        print(json.dumps({"status":failure["status"],"error":repr(exc)},sort_keys=True),file=sys.stderr);return 1
if __name__=="__main__":raise SystemExit(main())
