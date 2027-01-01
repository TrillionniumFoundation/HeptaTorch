#!/usr/bin/env python3
"""One immutable Adagrad alpha compilation diagnostic; no tensor application."""
import argparse,ast,hashlib,json,os,re,resource,signal,stat,subprocess,sys,time,types
from pathlib import Path,PurePosixPath
PREFIX="tools/current_runtime/adagrad_state_bind_alpha_ci_v1"
V6="tools/current_runtime/adam_lowp96c6_native65_machine64_v1"
FIXED=json.loads(r'''{"ORIGINAL_UNIT26.hepta":{"bytes":499523,"sha256":"d719feaa54c3cd50e01918d2b1d96c0b09686e27badcc47265ee742419b5ea4b","git_blob_sha":"cd973e901321b899b255c9fefd98710d88c93db8"},"ORIGINAL_ISOLATED_BIND.hepta":{"bytes":11206,"sha256":"7597f52db9e1c059141ac151013cfcc1d7f79d4a8cc948cbd163d01466d60da3","git_blob_sha":"86ec2f20f01836cee810a3f384e6ad6db2ee9b34"},"ORIGINAL_FOUR_PROBE_REPORT.json":{"bytes":4652,"sha256":"f5ee3340fcb150b5ec7daa36bb8a9f1e34811c0a793fd4289001070c8b5429a1","git_blob_sha":"137583785d58b4f1dd18418f6ea28cc8b95b4253"},"COMPLETE_ALPHA_RELATION.json":{"bytes":22167,"sha256":"5b4f0829b11abbb0e57b83edb6ff3976870b84282318e81721d40a897fa7fb92","git_blob_sha":"14d889d232a392fc60e2017d62d16a5d0e89c1ba"},"ORIGINAL_ADAGRAD_PROFILE.json":{"bytes":146024,"sha256":"66b582c314c535adab55f7d9031de32e64ed6f0b5e2d82bba8c0236c27c470a7","git_blob_sha":"0b4d9da9d52c5248b4eff5d09ad9fec29058818e"},"ORIGINAL_ACTIVE_BUILDER.py":{"bytes":18797,"sha256":"6b9d620b5dae4ee5b7ba175018ed5086738dd3d0ee95c063b7e731033e885251","git_blob_sha":"77d5fc714399664c779bfbe48ccfeef88b343979"},"ORIGINAL_STACK_INSPECTOR.py":{"bytes":4962,"sha256":"71b72260014417db72ffcebd80c86543e257c80d76cdd6c878b41feaa117cf92","git_blob_sha":"1212da145674c3dd3f2afcd319d02a38b5cf9bc6"}}''')
COMPILER={"bytes":716800,"sha256":"fba16d8bd2f605344ae2f2937fa9af35f7c176ecd0edcd4b7650f98999f9d26d"}
ARCHIVE={"bytes":24122167,"sha256":"bef0014a2f8acbf7602eb8053dc185a2da450383aaae70d62fe35614dbdd81c9"}
WATCH={}
def need(v,m):
    if not v:raise ValueError(m)
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest(),"git_blob_sha":hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()}
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def parse(b):
    def pairs(xs):
        d={}
        for k,v in xs:need(k not in d,"duplicate JSON key");d[k]=v
        return d
    def bad(v):raise ValueError("nonfinite JSON")
    return json.loads(b,object_pairs_hook=pairs,parse_constant=bad)
def same(a,b,m):need(enc(a)==enc(b),m)
def relative(root,name):
    q=PurePosixPath(name)
    need(type(name)is str and q.as_posix()==name and not q.is_absolute()and ".."not in q.parts and "\\"not in name and "\0"not in name,"canonical relative path")
    return root.joinpath(*q.parts)
def physical(p):
    s=p.lstat();need(stat.S_ISREG(s.st_mode)and not p.is_symlink(),"ordinary fixed input")
    return[s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
def read(p,want=None,watch=True):
    p=Path(os.path.abspath(p));before=physical(p)
    with p.open("rb")as f:b=f.read()
    need(physical(p)==before and len(b)==before[4],"stable whole EOF "+str(p));h=pin(b)
    if want:
        for k in("bytes","sha256","git_blob_sha"):
            if k in want:same(h[k],want[k],"fixed whole "+k+" "+str(p))
    row={"path":str(p),"content":h,"physical":before}
    if watch:
        need(str(p)not in WATCH or WATCH[str(p)]==row,"same exact input role")
        WATCH[str(p)]=row
    return b,row
def put(p,b,mode=0o644):
    p.parent.mkdir(parents=True,exist_ok=True)
    with p.open("xb")as f:need(f.write(b)==len(b),"whole create-only output");f.flush();os.fsync(f.fileno())
    p.chmod(mode);raw,row=read(p,pin(b),False);need(raw==b,"entire output readback");return row
def recheck():
    for row in list(WATCH.values()):
        b,now=read(Path(row["path"]),row["content"]);same(now,row,"final complete input identity")
def module(raw,path,name):
    m=types.ModuleType(name);m.__file__=str(path);exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),m.__dict__);return m
def once(raw,before,after):
    need(raw.count(before)==1,"unique full body");new=raw.replace(before,after,1)
    need(new.count(after)==1 and new.replace(after,before,1)==raw,"whole inverse");return new
def bind_checkout(a):
    repo=Path(os.path.abspath(a.repo));manifest=repo/PREFIX/"CHECKOUT_INPUTS.json"
    raw,_=read(manifest,{"bytes":a.manifest_bytes,"sha256":a.manifest_sha256});m=parse(raw)
    need(m["schema"]=="heptatorch.adagrad.alpha-ci.checkout-inputs.v1"and type(m["files"])is list,"exact manifest schema")
    need(len(m["files"])==m["file_count"] and len({x["path"]for x in m["files"]})==m["file_count"],"all unique checkout roles")
    for x in m["files"]:read(relative(repo,x["path"]),x)
    v6=[x for x in m["files"]if x["path"].startswith(V6+"/custody-v2/")]
    need(len(v6)==126 and sum("/part-"in x["path"]for x in v6)==123,"all original123 parts and3 complete indices")
    return repo,m,raw
def fixed_inputs(repo):
    return{n:read(repo/PREFIX/"frozen"/n,w)[0]for n,w in FIXED.items()}
def prepare_sources(repo):
    f=fixed_inputs(repo);relation=parse(f["COMPLETE_ALPHA_RELATION.json"]);profile=parse(f["ORIGINAL_ADAGRAD_PROFILE.json"])
    old,new=(relation[x]["text"].encode()for x in("before","after"))
    for side,b in(("before",old),("after",new)):
        same(pin(b),{k:relation[side][k]for k in("bytes","sha256","git_blob_sha")},"whole alpha body")
    ob,nb=(relation[k].encode()for k in("complete_before_block","complete_after_block"))
    need(once(old,ob,nb)==new and old.splitlines()[0]==new.splitlines()[0],"exact whole function alpha")
    need(re.sub(rb"\bcs\b",b"complete_s",re.sub(rb"\bck\b",b"complete_key",ob))==nb,"two exact local token replacements")
    need(old.count(b"block complete(")==1 and not re.search(rb"\bcomplete_s\b|\bcomplete_key\b",old),"fresh local names")
    def local_definitions(body):
        names=[]
        for line in body.decode().splitlines()[1:]:
            if line.startswith("block "):names.extend(re.findall(r"([A-Za-z_][A-Za-z_0-9]*):[A-Za-z_0-9]+",line))
            elif " = "in line:names.extend(re.findall(r"([A-Za-z_][A-Za-z_0-9]*):[A-Za-z_0-9]+",line.split(" = ")[0]))
        return names
    old_names,new_names=local_definitions(old),local_definitions(new)
    need(sorted({n for n in old_names if old_names.count(n)>1})==["ck","cs"]and len(new_names)==len(set(new_names)),"exact old duplicate identities and all repaired SSA names unique")
    original=f["ORIGINAL_UNIT26.hepta"];isolated=f["ORIGINAL_ISOLATED_BIND.hepta"]
    need(original.count(old)==isolated.count(old)==1,"same complete refused body in both actual original source roles")
    prior=parse(f["ORIGINAL_FOUR_PROBE_REPORT.json"])
    need(prior["case_count"]==4 and prior["refusals"]==["adagrad_public_state_bind_v1"]and len(prior["successes"])==3,"complete actual original four-body result")
    refused=[x for x in prior["cases"]if x["function"]=="adagrad_public_state_bind_v1"]
    need(len(refused)==1 and refused[0]["exit_code"]==2 and refused[0]["stdout"]["bytes"]==refused[0]["stderr"]["bytes"]==0 and refused[0]["stdout_EOF"]is True and refused[0]["stderr_EOF"]is True,"exact actual prior refused terminal")
    same(pin(isolated),{k:refused[0]["input"][k]for k in("bytes","sha256","git_blob_sha")},"entire original isolated input")
    same(profile["source_counts"],{"functions":4547,"blocks":44589,"instructions":210846,"units_planned":64},"original complete Adagrad profile")
    same({k:profile["files"]["source82/tools/current_runtime/source/units/scan3920v1_26.hepta"][k]for k in("bytes","sha256")},{k:pin(original)[k]for k in("bytes","sha256")},"whole unit from exact113 profile")
    builder=module(f["ORIGINAL_ACTIVE_BUILDER.py"],repo/PREFIX/"frozen/ORIGINAL_ACTIVE_BUILDER.py","_original_adagrad_builder")
    inspector=module(f["ORIGINAL_STACK_INSPECTOR.py"],repo/PREFIX/"frozen/ORIGINAL_STACK_INSPECTOR.py","_original_adagrad_inspector")
    same(builder.LIMITS,profile["original14_limits"],"all14 original caps exact")
    same(profile["toolchain"]["compiler"],COMPILER,"original precise MOV32 compiler")
    need(builder.COMPILER==COMPILER["sha256"]and builder.INSPECTOR==FIXED["ORIGINAL_STACK_INSPECTOR.py"]["sha256"],"original active builder identities")
    cases=[]
    for name,before in(("isolated",isolated),("whole-unit26",original)):
        after=once(before,old,new);bp,ap=(builder.parse_source(x,unit=True)for x in(before,after))
        need(bp["signatures"]==ap["signatures"],"all original public/import byte signatures")
        same(bp["exports"],ap["exports"],"all original exports")
        same({k:sorted(v)for k,v in bp["calls"].items()},{k:sorted(v)for k,v in ap["calls"].items()},"all original complete call edges")
        need(set(bp["definitions"])==set(ap["definitions"]),"all full body names")
        for n,v in bp["definitions"].items():need(ap["definitions"][n]==(new if n==relation["function"]else v),"all original other function bodies")
        for k in("functions","blocks","instructions"):need(bp[k]==ap[k],"all operation/block/function populations")
        cases.append({"name":name,"before":pin(before),"after":pin(after),"body":after,"source_counts":{k:ap[k]for k in("functions","blocks","instructions")},"declarations":len(ap["signatures"])})
    return f,profile,builder,inspector,cases

def cgroup_snapshot(unit):
    raw=Path("/proc/self/cgroup").read_text();lines=raw.splitlines()
    need(len(lines)==1 and lines[0].startswith("0::/"),"actual unified cgroup")
    rel=PurePosixPath(lines[0][3:]);need(".."not in rel.parts and rel.name==unit+".service","exact unique stage cgroup")
    root=Path("/sys/fs/cgroup").joinpath(*rel.parts[1:]);values={}
    for name in("memory.max","memory.current","memory.peak","memory.events","cgroup.procs"):
        values[name]=(root/name).read_text()
    need(values["memory.max"].strip()=="4294967296","actual aggregate MemoryMax4GiB")
    need(int(values["memory.current"])<=4294967296 and int(values["memory.peak"])<=4294967296,"actual memory extent within original cap")
    events={}
    for line in values["memory.events"].splitlines():
        k,v=line.split();need(k not in events,"unique event");events[k]=int(v)
    procs=[int(x)for x in values["cgroup.procs"].split()]
    need(procs==[os.getpid()],"stage contains only actual reader before/after compiler")
    return{"proc_self_cgroup":raw,"root":str(root),"raw_values":values,"events":events,"self_pid":os.getpid()}
def check_preflight(a,repo,root):
    raw,_=read(root/"control-preflight/REPORT.json");r=parse(raw)
    need(r["status"]=="PASS_FIXED_CHECKOUT_ALPHA_SOURCE_PYTHON_JSON_AND_BASH"and r["head"]==a.head and r["native_executed"]is False and r["Torch_executed"]is False and r["HIA_VM_executed"]is False,"actual preceding source/control preflight")
    need(r["manifest"]["bytes"]==a.manifest_bytes and r["manifest"]["sha256"]==a.manifest_sha256,"same complete checkout manifest")
    term_raw,_=read(root/"preflight-process/TERMINAL.json");t=parse(term_raw)
    req_raw,_=read(root/"preflight-process/REQUEST.json");q=parse(req_raw)
    need(t["status"]=="PASS"and t["exit_code"]==0 and t["stdout_EOF"]is True and t["stderr_EOF"]is True and t["wait_returned"]is True and t["actual_resources_pass"]is True and t["timed_out"]is False,"same actual preflight zero terminal and double EOF")
    same(t["request"],{k:pin(req_raw)[k]for k in("bytes","sha256")},"actual preflight request identity")
    same(q["argv"],["/usr/bin/python3","-I","-S","-B",str(repo/PREFIX/"CHECK_PREFLIGHT.py"),"--repo",str(repo),"--root",str(root),"--manifest-bytes",str(a.manifest_bytes),"--manifest-sha256",a.manifest_sha256,"--head",a.head],"actual complete preflight argv")
    need(q["cpu_seconds"]==60 and q["wall_seconds"]==90 and q["RLIMIT_AS_bytes"]==536870912 and q["nice"]==19 and t["total_child_CPU_seconds"]<=60 and t["elapsed_seconds"]<=90,"actual original preflight resources")
    for name in("stdout","stderr"):
        b,_=read(root/"preflight-process"/name,t[name])
        if name=="stdout":
            o=parse(b);need(o["status"]==r["status"],"actual preflight stdout")
            same(o["report"],pin(raw),"entire actual preflight report binding")
        else:need(b==b"","empty original preflight stderr")
    return{"report":pin(raw),"terminal":pin(term_raw),"request":pin(req_raw)}
def check_restoration(a,repo,root):
    restore=root/"v6-restore"
    report_raw,_=read(restore/"REPORT.json");report=parse(report_raw)
    terminal_raw,_=read(root/"restore-process/TERMINAL.json");terminal=parse(terminal_raw)
    request_raw,_=read(root/"restore-process/REQUEST.json");request=parse(request_raw)
    need(report["status"]=="PASS_ALL123_PARTS_AND375_MEMBERS_COMPLETE_INVERSE"and report["member_count"]==375 and report["payload_count"]==373 and report["decoded_bytes"]==130660314,"actual complete original375 restore")
    same({k:report["new_archive"][k]for k in("bytes","sha256")},ARCHIVE,"entire original ZIP identity")
    same(report["limits"],{"CPU_seconds":60,"wall_seconds":90,"AS_bytes":536870912,"nice":19},"unchanged original independent restore budget")
    need(report["native_or_original_controller_or_VM_executed"]is False and report["original_physical_identity_inherited"]is False,"new physical custody only")
    need(terminal["status"]=="PASS"and terminal["exit_code"]==0 and terminal["stdout_EOF"]is True and terminal["stderr_EOF"]is True and terminal["wait_returned"]is True and terminal["actual_resources_pass"]is True and terminal["timed_out"]is False,"actual original restoration process completed")
    same(terminal["request"],{k:pin(request_raw)[k]for k in("bytes","sha256")},"terminal actual request")
    same(request["argv"],["/usr/bin/python3","-I","-S","-B",str(repo/V6/"custody-controls-v2/RESTORE_COMPLETE_ORIGINALS.py"),"--transport",str(repo/V6/"custody-v2"),"--output",str(restore)],"exact once restore argv")
    need(request["cpu_seconds"]==60 and request["wall_seconds"]==90 and request["RLIMIT_AS_bytes"]==536870912 and request["nice"]==19,"exact actual restore limits")
    need(terminal["total_child_CPU_seconds"]<=60 and terminal["elapsed_seconds"]<=90,"actual total restore resources")
    for name in("stdout","stderr"):
        b,_=read(root/"restore-process"/name,terminal[name])
        if name=="stdout":
            output=parse(b);need(output["status"]==report["status"],"actual restore stdout report status")
            same({k:output["report"][k]for k in("bytes","sha256")},{k:pin(report_raw)[k]for k in("bytes","sha256")},"actual restore stdout whole report")
        else:need(b==b"","actual restore stderr empty")
    read(restore/"COMPLETE_ORIGINALS.zip",ARCHIVE)
    return restore,{"report":pin(report_raw),"terminal":pin(terminal_raw),"request":pin(request_raw)}
def child_limits():
    resource.setrlimit(resource.RLIMIT_CORE,(0,0))
    resource.setrlimit(resource.RLIMIT_AS,(4294967296,4294967296))
    resource.setrlimit(resource.RLIMIT_CPU,(600,600))
def main():
    ap=argparse.ArgumentParser(allow_abbrev=False)
    for n in("repo","root"):ap.add_argument("--"+n,type=Path,required=True)
    ap.add_argument("--manifest-bytes",type=int,required=True);ap.add_argument("--manifest-sha256",required=True)
    ap.add_argument("--run-id",required=True);ap.add_argument("--attempt",required=True);ap.add_argument("--head",required=True);ap.add_argument("--unit",required=True);a=ap.parse_args()
    need(re.fullmatch(r"[0-9]+",a.run_id)and a.attempt=="1"and re.fullmatch(r"[0-9a-f]{40}",a.head),"fixed one push identity")
    need(a.unit=="heptatorch-adagrad-alpha-"+a.run_id+"-"+a.attempt,"exact stage unit name")
    need(os.getpriority(os.PRIO_PROCESS,0)==19,"actual nice19")
    resource.setrlimit(resource.RLIMIT_CPU,(600,600));resource.setrlimit(resource.RLIMIT_AS,(4294967296,4294967296));resource.setrlimit(resource.RLIMIT_CORE,(0,0))
    signal.signal(signal.SIGALRM,lambda *_:(_ for _ in()).throw(TimeoutError("original600wall")));signal.alarm(600)
    start,cpu=time.monotonic(),resource.getrusage(resource.RUSAGE_SELF);children0=resource.getrusage(resource.RUSAGE_CHILDREN)
    root=Path(os.path.abspath(a.root));out=root/"alpha-probes";out.mkdir(parents=True,exist_ok=False)
    report={"schema":"heptatorch.adagrad.alpha-ci.actual-two-probes.v1","status":"FAIL","run_id":a.run_id,"attempt":1,"head":a.head,"whole64_or_link_executed":False,"native_application_executed":False,"whole_machine_qualification":False,"original_failed_processes_reexecuted":False,"runtime_qualification":False,"full_pytorch_rewrite_complete":False,"limits":{"stage_wall":600,"per_tool_wall":120,"MemoryMax":4294967296,"RLIMIT_AS":4294967296,"nice":19}}
    records=[]
    try:
        before=cgroup_snapshot(a.unit);put(out/"CGROUP_BEFORE.json",enc(before))
        repo,manifest,manifest_raw=bind_checkout(a);f,profile,builder,inspector,cases=prepare_sources(repo)
        preflight=check_preflight(a,repo,root)
        restore,restoration=check_restoration(a,repo,root)
        compiler=restore/"restored/input/toolchain/stack-module-compiler";tool,_=read(compiler,COMPILER);need(os.access(compiler,os.X_OK),"restored original executable mode")
        for name,relative_name in(("ORIGINAL_ACTIVE_BUILDER.py","input/package/tools/current_runtime/build.py"),("ORIGINAL_STACK_INSPECTOR.py","input/package/tools/stack_budget/inspect_stack.py")):
            b,_=read(restore/"restored"/relative_name,FIXED[name]);need(b==f[name],"entire restored original supporting control")
        predeclared={"schema":"heptatorch.adagrad.alpha-ci.two-fixed-compiler-inputs.v1","original14_limits":profile["original14_limits"],"compiler":pin(tool),"cases":[{k:v for k,v in x.items()if k!="body"}for x in cases],"prior_failed_unit":"9fa8aa77 scan3920v1_26","prior_four_probe_report":pin(f["ORIGINAL_FOUR_PROBE_REPORT.json"]),"alpha_relation":pin(f["COMPLETE_ALPHA_RELATION.json"]),"new_identity_only":True}
        put(out/"PREDECLARED_PROBES.json",enc(predeclared))
        for case in cases:put(out/(case["name"]+".hepta"),case["body"])
        for case in cases:
            begin=time.monotonic();r0=resource.getrusage(resource.RUSAGE_CHILDREN)
            record={"name":case["name"],"input":case["after"],"started":False,"retry_count":0,"timeout":False,"stdout_EOF":False,"stderr_EOF":False,"wait_returned":False}
            stdout=b"";stderr=b"";p=None
            try:
                p=subprocess.Popen([str(compiler)],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE,cwd=out,env={"PATH":""},start_new_session=True,preexec_fn=child_limits)
                record.update(started=True,pid=p.pid)
                try:stdout,stderr=p.communicate(input=case["body"],timeout=120)
                except subprocess.TimeoutExpired:
                    record["timeout"]=True
                    try:os.killpg(p.pid,signal.SIGKILL)
                    except ProcessLookupError:pass
                    stdout,stderr=p.communicate(timeout=5)
                record.update(exit_code=p.returncode,stdout_EOF=True,stderr_EOF=True,wait_returned=True)
            except BaseException as e:
                record.update(error_type=type(e).__name__,error=str(e))
                if p is not None:
                    try:os.killpg(p.pid,signal.SIGKILL)
                    except ProcessLookupError:pass
                    try:
                        stdout,stderr=p.communicate(timeout=5);record.update(exit_code=p.returncode,stdout_EOF=True,stderr_EOF=True,wait_returned=True)
                    except BaseException as cleanup:record["cleanup_error"]=repr(cleanup)
            r1=resource.getrusage(resource.RUSAGE_CHILDREN)
            record.update(elapsed_seconds=time.monotonic()-begin,CPU_seconds=(r1.ru_utime-r0.ru_utime)+(r1.ru_stime-r0.ru_stime),stdout=pin(stdout),stderr=pin(stderr))
            put(out/(case["name"]+".stdout"),stdout);put(out/(case["name"]+".stderr"),stderr)
            record["original_per_tool_resource_pass"]=record["elapsed_seconds"]<=120 and not record["timeout"]
            put(out/(case["name"]+".TERMINAL.json"),enc(record))
            if record.get("exit_code")==0 and not stderr:
                need(len(stdout)<=builder.LIMITS["object_bytes"],"original whole object byte cap")
                need(stdout[:7]==b"\x7fELF\x02\x01\x01"and int.from_bytes(stdout[18:20],"little")==62,"complete actual ELF64 little-endian x86 object")
                machine=inspector.inspect(case["body"],stdout)
                need(machine["function_count"]==case["declarations"],"all actual machine declarations")
                need(all(x["decoded_frame"]<=builder.LIMITS["stack_path_bytes"]for x in machine["records"]),"original individual frame bound; no whole-path claim")
                put(out/(case["name"]+".MACHINE.json"),enc(machine));record["original_independent_inspector"]=pin(enc(machine))
            records.append(record)
        need(len(records)==2,"exact two new probes")
        need(all(x.get("exit_code")==0 and x["stdout_EOF"]and x["stderr_EOF"]and x["wait_returned"]and not x["stderr"]["bytes"]and x["original_per_tool_resource_pass"]and x.get("original_independent_inspector")for x in records),"both original compiler and full independent inspector pass")
        recheck()
        after=cgroup_snapshot(a.unit);put(out/"CGROUP_AFTER.json",enc(after))
        need(before["root"]==after["root"],"same entire stage cgroup")
        for k in("max","oom","oom_kill","oom_group_kill"):
            need(after["events"].get(k,0)==before["events"].get(k,0),"no actual original aggregate memory limit event "+k)
        c1=resource.getrusage(resource.RUSAGE_SELF);ch1=resource.getrusage(resource.RUSAGE_CHILDREN)
        total=(c1.ru_utime-cpu.ru_utime)+(c1.ru_stime-cpu.ru_stime)+(ch1.ru_utime-children0.ru_utime)+(ch1.ru_stime-children0.ru_stime)
        need(time.monotonic()-start<=600 and total<=600,"actual complete stage resource admission")
        report.update(status="PASS_NEW_ISOLATED_AND_COMPLETE_UNIT26_ALPHA_COMPILATION",records=records,source_relation=pin(f["COMPLETE_ALPHA_RELATION.json"]),original14_limits=profile["original14_limits"],restoration=restoration,preflight=preflight,actual_cgroup_before=before,actual_cgroup_after=after,aggregate_MemoryMax_observed=True,total_CPU_seconds=total,wall_seconds=time.monotonic()-start,all_inputs_final_whole_read=True,inputs=list(WATCH.values()))
    except BaseException as e:
        report.update(error_type=type(e).__name__,error=str(e),records=records,wall_seconds=time.monotonic()-start)
    finally:
        put(out/"REPORT.json",enc(report));signal.alarm(0);print(json.dumps({"status":report["status"],"report":pin(enc(report)),"wall_seconds":report["wall_seconds"]},sort_keys=True),flush=True)
    return 0 if report["status"].startswith("PASS_")else 1
if __name__=="__main__":raise SystemExit(main())
