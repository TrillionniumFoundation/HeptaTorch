#!/usr/bin/env python3
"""Materialize exact 3c6 source with REL8 compiler binding; original source check only."""
import argparse, copy, hashlib, json, os, resource, signal, stat, sys, time, traceback, types
from pathlib import Path

FROZEN = {"PARENT_PROFILE.json":{"bytes":25160,"sha256":"367c5e72f88925a79afb05f649e9d01830ccda57eea2266a7177b0e12cbf905d"},"ORIGINAL_SOURCE82_BUILD.py":{"bytes":18797,"sha256":"96cf1d4b7e9f047da196179208a8f20fac4525f45e2689c6cfd335193e001051"},"PARENT_ACTIVE_BUILD.py":{"bytes":18797,"sha256":"e918a00a34f8c20adb8fad2756ec825d3c7264d35f6bd06b0561c2af5488be59"},"REL8_ACTIVE_BUILD.py":{"bytes":18797,"sha256":"64e525f4977b0f942df1c47b09044d4b998f1e35df0c7c964f53dd63c4db8b3d"},"PROFILE.json":{"bytes":25160,"sha256":"c222ce2333cb0bd8e4632d6750aef298bd2165cb48b6540374abb5bc6e98eab9"},"PARENT_ENTRY.py":{"bytes":11421,"sha256":"c667be49135db7af7bd7f38d31d5ea9087aeb968d3d255ef25a65db4feb3918c"},"ENTRY.py":{"bytes":11421,"sha256":"8857f05b053b01fb1375de4be768067dc289923ab859e5a8ca5ad224ed4af4f4"},"RUN_NATIVE65.py":{"bytes":12144,"sha256":"8417c584a66f37e845142ca58fbf333c14e656ee13c1c99392d8236e2b25070a"}}
ROOT = Path("/home/qq/HeptaTorch-work/source-rel8-on-3c6fc5a6-r69-v1")
COUNTS = {"functions":4715,"blocks":45700,"instructions":217090,"units_planned":64}
RUNTIME = {"bytes":16395548,"sha256":"3c6fc5a6d3bdb4f2b84001abe7526a6e613fcca776e8fe55324f370ab4d1113b"}
LIMITS = {"blocks":2560,"blocks_per_function":256,"functions":256,"image_bytes":16777216,"instructions":8192,"link_bytes":33554432,"object_bytes":1048576,"objects":64,"parameters":16,"results":3,"source_bytes":1048576,"stack_bytes":8388608,"stack_path_bytes":8384512,"stack_reserve_bytes":4096}
OLD_COMPILER = "4472d348bd698a5c5a498344f00c371fb8e886b14a99876fbd9aac43fa94d337"
NEW_COMPILER = "77eeb4121a19091d4e61b5572f3dfdffcfef8ea83e2635c2a997816fbae584de"
SOURCE_COMPILER = "b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f"
SOURCE_LINKER = "63ccc847f9e0ae61f2642922d8023e3e75d71ae5a37d66d7a994ee009947fc68"
LINKER = "9bfa0583f822697d54669542fbf3dd0f31893bee145384947a538114b4534322"
AS_CAP = 268435456
START = time.monotonic()
CPU_START = time.process_time()

def need(ok, text):
    if not ok: raise ValueError(text)

def pin(raw):
    return {"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest(),
            "git_blob_sha":hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()}

def fields(s):
    return {k:getattr(s,"st_"+k) for k in ("dev","ino","mode","nlink","uid","gid","size","mtime_ns","ctime_ns")}

def clean(path):
    path=Path(os.path.abspath(path))
    need(all(not p.is_symlink() for p in (path,*path.parents)),"symlink path")
    return path

def read(path, expected=None):
    path=clean(path)
    fd=os.open(path,os.O_RDONLY|os.O_NOFOLLOW|os.O_NONBLOCK|os.O_CLOEXEC)
    try:
        a=os.fstat(fd)
        need(stat.S_ISREG(a.st_mode) and a.st_nlink==1,"single-link regular file")
        with os.fdopen(os.dup(fd),"rb") as f: raw=f.read()
        b=os.fstat(fd)
        need(fields(a)==fields(b)==fields(path.lstat()),"changed physical input")
    finally: os.close(fd)
    p=pin(raw)
    if expected is not None:
        need(all(p[k]==expected[k] for k in ("bytes","sha256")),"complete pinned bytes "+str(path))
    return raw,dict(path=str(path),**p,**fields(b))

def write(path, raw, mode=0o600):
    path=clean(path);path.parent.mkdir(parents=True,exist_ok=True)
    fd=os.open(path,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_CLOEXEC,mode)
    try:
        with os.fdopen(os.dup(fd),"wb") as f:
            need(f.write(raw)==len(raw),"whole write");f.flush();os.fsync(f.fileno())
        os.fchmod(fd,mode)
    finally:os.close(fd)
    actual,record=read(path,pin(raw));need(actual==raw,"full write readback")
    return record

def dump(path,obj):
    return write(path,(json.dumps(obj,sort_keys=True,indent=2,allow_nan=False)+"\n").encode())

def exact_replace(raw,before,after):
    need(raw.count(before)==1,"one exact source replacement")
    result=raw.replace(before,after,1)
    need(result.count(after)==1 and result.replace(after,before,1)==raw,"complete source inverse")
    return result

def module(raw,path):
    result=types.ModuleType("_fixed_source_entry")
    result.__file__=str(path)
    exec(compile(raw,str(path),"exec"),result.__dict__)
    return result

def no_execution(event,args):
    if event in ("subprocess.Popen","os.system","os.posix_spawn","os.exec","os.fork","os.forkpty") or event.startswith("socket."):
        raise RuntimeError("source-only event refused: "+event)

def deadline(signum,frame):
    raise TimeoutError("original fifteen-second source wall limit")

def main():
    p=argparse.ArgumentParser(allow_abbrev=False)
    for name in ("package","entry","compiler","linker","frozen","output"):
        p.add_argument("--"+name,required=True,type=Path)
    a=p.parse_args()
    out=clean(a.output);need(out==ROOT and not out.exists(),"fixed fresh independent output")
    need(not sys.flags.optimize and sys.dont_write_bytecode,"original assertions and no bytecode files")
    resource.setrlimit(resource.RLIMIT_CPU,(10,10))
    resource.setrlimit(resource.RLIMIT_AS,(AS_CAP,AS_CAP))
    resource.setrlimit(resource.RLIMIT_CORE,(0,0))
    need(os.getpriority(os.PRIO_PROCESS,0)==19,"source check nice19")
    signal.signal(signal.SIGALRM,deadline);signal.setitimer(signal.ITIMER_REAL,15)
    sys.addaudithook(no_execution)
    out.mkdir(parents=True,exist_ok=False)
    report={"schema":"heptatorch.exact3c6-rel8-materialization.v1","status":"RUNNING",
            "scope":"complete source-only preparation for a separately dispatched native65",
            "source_gate_executed":False,"native_executed":False,"MACHINE_executed":False,
            "paired_executed":False,"runtime_qualified":False,"full_pytorch_rewrite_complete":False,
            "formal_D7_qualification_inherited":False,"original14_limits":LIMITS,
            "resources":{"cpu_seconds":10,"wall_seconds":15,"address_space_bytes":AS_CAP,
                         "nice":19,"aggregate_cgroup_qualification":False}}
    try:
        frozen={}
        bindings=[]
        for name,want in sorted(FROZEN.items()):
            raw,record=read(clean(a.frozen)/name,want)
            frozen[name]=raw;bindings.append(record)
        parent=clean(a.package);entry=clean(a.entry)
        oldp,pr=read(parent/"PROFILE.json",FROZEN["PARENT_PROFILE.json"])
        oldentry,er=read(entry,FROZEN["PARENT_ENTRY.py"])
        need(oldp==frozen["PARENT_PROFILE.json"] and oldentry==frozen["PARENT_ENTRY.py"],"exact parent profile and entry")
        bindings.extend((pr,er))
        E0=module(oldentry,entry)
        P0=E0.parse(oldp);P1=E0.parse(frozen["PROFILE.json"])
        q0,q1=copy.deepcopy(P0),copy.deepcopy(P1)
        for q in (q0,q1):del q["toolchain"]["compiler"];del q["builder"]["sha256"]
        need(json.dumps(q0,sort_keys=True,separators=(",",":"))==json.dumps(q1,sort_keys=True,separators=(",",":")),"only two fixed profile fields")
        need(P0["original14_limits"]==P1["original14_limits"]==LIMITS and P0["source_counts"]==P1["source_counts"]==COUNTS,"all counts and caps fixed")
        need(P0["runtime_qualified"] is False and P1["runtime_qualified"] is False and P1["full_pytorch_rewrite_complete"] is False,"no qualification transfer")
        for folder in P0["source_roots"].values():E0.inventory(parent,folder,P0["files"])
        oldbuilder=frozen["PARENT_ACTIVE_BUILD.py"];newbuilder=frozen["REL8_ACTIVE_BUILD.py"]
        base=frozen["ORIGINAL_SOURCE82_BUILD.py"]
        oldline=('COMPILER = "'+OLD_COMPILER+'"').encode()
        newline=('COMPILER = "'+NEW_COMPILER+'"').encode()
        need(exact_replace(oldbuilder,oldline,newline)==newbuilder,"exact active builder one-constant inverse")
        for active,compiler in ((oldbuilder,OLD_COMPILER),(newbuilder,NEW_COMPILER)):
            candidate=exact_replace(base,('COMPILER = "'+SOURCE_COMPILER+'"').encode(),('COMPILER = "'+compiler+'"').encode())
            candidate=exact_replace(candidate,('LINKER = "'+SOURCE_LINKER+'"').encode(),('LINKER = "'+LINKER+'"').encode())
            need(candidate==active,"complete original source82 two-constant relation")
        need(exact_replace(oldentry,FROZEN["PARENT_PROFILE.json"]["sha256"].encode(),FROZEN["PROFILE.json"]["sha256"].encode())==frozen["ENTRY.py"],"complete entry inverse")
        before_rows=dict(P0["files"]);after_rows=dict(P1["files"])
        for key in ("builder","stack_inspector"):
            for rows,P in ((before_rows,P0),(after_rows,P1)):
                item=P[key];need(item["path"] not in rows,"unique helper")
                rows[item["path"]]={k:item[k] for k in ("bytes","sha256")}
        need(len(before_rows)==len(after_rows)==112 and before_rows.keys()==after_rows.keys(),"complete112 membership")
        need({n for n in before_rows if before_rows[n]!=after_rows[n]}=={P0["builder"]["path"]},"only active builder differs")
        actual={x.relative_to(parent).as_posix() for x in parent.rglob("*") if x.is_file()}
        need(actual==set(before_rows)|{"PROFILE.json"},"complete113 actual parent inventory")
        target=out/"source/package";target.mkdir(parents=True)
        relations=[]
        for name,want in sorted(before_rows.items()):
            path=E0.relative(parent,name);raw,record=read(path,want);bindings.append(record)
            if name==P0["builder"]["path"]:
                need(raw==oldbuilder,"actual old active builder")
                newraw=newbuilder
            else:newraw=raw
            if name=="source82/tools/current_runtime/build.py":need(raw==base,"original source82 body")
            if name.endswith("/runtime.hepta"):need({k:pin(raw)[k] for k in ("bytes","sha256")}==RUNTIME,"whole fixed aggregate runtime")
            written=write(E0.relative(target,name),newraw)
            need(all(written[k]==after_rows[name][k] for k in ("bytes","sha256")),"complete new source member")
            relations.append({"relative_path":name,"before":record,"after":written,"unchanged":raw==newraw})
        profile_record=write(target/"PROFILE.json",frozen["PROFILE.json"])
        newentry_record=write(out/"source/ENTRY.py",frozen["ENTRY.py"])
        native_record=write(out/"controls/RUN_NATIVE65.py",frozen["RUN_NATIVE65.py"])
        tools={}
        for role,path,name in (("compiler",a.compiler,"stack-module-compiler"),("linker",a.linker,"stack-linker-session")):
            raw,record=read(path,P1["toolchain"][role]);bindings.append(record)
            tools[role]=write(out/"toolchain"/name,raw,0o500)
        E=module(frozen["ENTRY.py"],out/"source/ENTRY.py")
        context=E.load(target)
        source_result=E.check(context)
        need(source_result["status"]=="PASS_COMPLETE110_SOURCE_ONLY" and source_result["source"]["complete_core_bodies_matched"]==4715,"full original source gate")
        E.recheck(context)
        report["source_gate_executed"]=True
        report["source_result"]=source_result
        del context
        for record in bindings:
            _,after=read(Path(record["path"]),record)
            need(after==record,"all original inputs unchanged after source gate")
        need({x.relative_to(target).as_posix() for x in target.rglob("*") if x.is_file()}==set(after_rows)|{"PROFILE.json"},"complete113 new inventory")
        source_relation={
            "schema":"heptatorch.complete113.compiler-only-source-relation.v1",
            "parent_package":str(parent),"new_package":str(target),
            "runtime":RUNTIME,"source_counts":COUNTS,"original14_limits":LIMITS,
            "all112_members":relations,
            "profile":{"before":oldp.decode(),"after":frozen["PROFILE.json"].decode(),
                       "before_pin":pin(oldp),"after_pin":pin(frozen["PROFILE.json"]),
                       "only_changed_fields":["toolchain.compiler","builder.sha256"],
                       "complete_restricted_object_comparison":True},
            "builder":{"source82":base.decode(),"before":oldbuilder.decode(),"after":newbuilder.decode(),
                       "source82_pin":pin(base),"before_pin":pin(oldbuilder),"after_pin":pin(newbuilder),
                       "old_source82_changes":["COMPILER","LINKER"],"new_source82_changes":["COMPILER","LINKER"],
                       "active_builder_changed_constants":["COMPILER"],"complete_forward_inverse_equal":True},
            "entry":{"before":oldentry.decode(),"after":frozen["ENTRY.py"].decode(),
                     "before_pin":pin(oldentry),"after_pin":pin(frozen["ENTRY.py"]),
                     "only_changed_literal":"EXPECTED_PROFILE.sha256","complete_forward_inverse_equal":True},
            "prepared_native_control":native_record,
            "full_native_control_derivation":{"git_blob_sha":"d343fb01926ccd37c5259560abb66de3aab500d2",
                 "bytes":189764,"sha256":"fcbbde77c3efbade5abfb69c42b693001cc42a7111341fef98124ba2d651d5d8"},
            "native_executed":False,"MACHINE_executed":False,"paired_executed":False,
            "runtime_qualified":False,"formal_D7_qualification_inherited":False}
        relation_record=dump(out/"COMPLETE_SOURCE_RELATION.json",source_relation)
        report.update(inputs_before=bindings,inputs_after_equal=True,
                      changed_nonprofile_members=[P1["builder"]["path"]],complete_source_relation=relation_record,
                      profile=profile_record,entry=newentry_record,native_control=native_record,tools=tools,
                      source_members=113,unchanged_nonprofile_members=111,
                      imported_calls={"status":"prior_root_measurement_not_remeasured_here","value":27806},
                      limits_readback={"CPU":list(resource.getrlimit(resource.RLIMIT_CPU)),
                                       "AS":list(resource.getrlimit(resource.RLIMIT_AS)),
                                       "CORE":list(resource.getrlimit(resource.RLIMIT_CORE)),
                                       "nice":os.getpriority(os.PRIO_PROCESS,0)})
        need(time.process_time()<=10 and time.monotonic()-START<=15,"actual source work remains within original bound")
        report["status"]="PASS_COMPLETE113_COMPILER_ONLY_BINDING_AND_ORIGINAL_SOURCE_GATE"
    except BaseException:
        report["status"]="FAIL_COMPLETE113_COMPILER_ONLY_PREPARATION"
        report["error"]=traceback.format_exc()
    finally:
        report["self_cpu_seconds_observed_before_report"]=time.process_time()
        report["elapsed_seconds_observed_before_report"]=time.monotonic()-START
        report["maximum_rss_kib"]=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
        report["outer_terminal_required_for_whole_process_cpu_wall"]=True
        rp=dump(out/"PREPARATION_REPORT.json",report)
        signal.setitimer(signal.ITIMER_REAL,0)
        print(json.dumps({"status":report["status"],"report":rp,"source":RUNTIME,
                          "profile":report.get("profile"),"error":report.get("error")},sort_keys=True),flush=True)
    return int(report["status"]!="PASS_COMPLETE113_COMPILER_ONLY_BINDING_AND_ORIGINAL_SOURCE_GATE")

if __name__=="__main__":
    raise SystemExit(main())
