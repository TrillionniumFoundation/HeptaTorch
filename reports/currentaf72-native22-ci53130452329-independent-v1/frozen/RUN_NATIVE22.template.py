#!/usr/bin/env python3
"""Fixed22 actual complete-ELF requests with the original live Owner transport.

Python transports fixed bytes and inspects complete physical metadata.
Only HIA computes where results; no source VM or Torch process is invoked.
"""
import argparse,ast,ctypes,hashlib,json,os,re,resource,signal,stat,struct,sys,time,traceback,types
from pathlib import Path
ROOT=Path(__file__).resolve().parent.parent
PREPARATION={"bytes":0,"sha256":"0000000000000000000000000000000000000000000000000000000000000000"}
DERIVED_READER={"bytes":15387,"sha256":"4d1e1bd193b5e3e46e8833b339a543f7f18bcd26817f056ad5ea1f7f9a3996a6"}
IO_HELPER={"bytes":7836,"sha256":"7cba156873f23903e466df5b0d6a82a46813de448aa283c3859a757468d91458"}
POPULATION={"bytes":27581,"sha256":"960ec5894a91e994d8d965623122a749e49132d9c9f81fec18bc72571339a090"}
ORACLE={"bytes":142371,"sha256":"2f2d5fb62e8716153bd68a83b905bafcd74516f4ae4302f778859f0b5cdee1ca"}
SOURCE={"bytes":15733074,"sha256":"af72a8f9e8ce33239852cba3a1bc1c41428a5e4c12f1349006a90b51807de129"}
NATIVE={"bytes":16777216,"sha256":"1d232f655e46de3d7d2a8afdab57995b21e96069adc3abe4e80c3a596b615855"}
INNER_SECONDS=1500
OUTER_SECONDS=1800
MEMORY_MAX=4294967296
DTYPES={0:"torch.float32",1:"torch.bool",2:"torch.int64",4:"torch.float64",5:"torch.float16",6:"torch.bfloat16"}
CAPS={"blocks":2560,"blocks_per_function":256,"functions":256,"image_bytes":16777216,"instructions":8192,"link_bytes":33554432,"object_bytes":1048576,"objects":64,"parameters":16,"results":3,"source_bytes":1048576,"stack_bytes":8388608,"stack_path_bytes":8384512,"stack_reserve_bytes":4096}
def need(v,m):
    if not v:raise ValueError(m)
def pin(raw):return {"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest()}
def fields(s):return [s.st_dev,s.st_ino,s.st_mode,s.st_uid,s.st_gid,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def read(p,w=None):
    p=Path(p)
    need(not any(x.is_symlink()for x in(p,*p.parents)),"ordinary nonsymlink input")
    fd=os.open(p,os.O_RDONLY|os.O_NOFOLLOW|os.O_CLOEXEC)
    try:
        a=os.fstat(fd);need(stat.S_ISREG(a.st_mode)and a.st_nlink==1,"regular one-link input")
        blocks=[]
        while True:
            b=os.read(fd,65536)
            if not b:break
            blocks.append(b)
        raw=b"".join(blocks);z=os.fstat(fd)
        need(fields(a)==fields(z)==fields(p.lstat())and len(raw)==a.st_size,"whole stable physical EOF")
        if w is not None:need(pin(raw)=={k:w[k]for k in("bytes","sha256")},"whole fixed input "+str(p))
        row={"path":str(p),**pin(raw),"git_blob_sha":hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest(),"physical_fields":fields(a)}
        return raw,row
    finally:os.close(fd)
def put(p,raw):
    p.parent.mkdir(parents=True,exist_ok=True)
    with p.open("xb")as f:
        need(f.write(raw)==len(raw),"whole create-only output");f.flush();os.fsync(f.fileno())
    got,row=read(p);need(got==raw,"whole output EOF readback");return row
def dump(p,x):return put(p,enc(x))
def ints(raw):return {k:int(v)for k,v in(line.split()for line in raw.splitlines())}
def pid_identity(pid):
    p=Path("/proc")/str(pid)
    try:
        raw=(p/"stat").read_text();j=raw.rfind(")");need(j>0,"whole process stat")
        tail=raw[j+2:].split()
        return {"pid":pid,"start_ticks":int(tail[19]),"pgid":int(tail[2]),"nice":int(tail[16]),"proc_stat":raw,"proc_cgroup":(p/"cgroup").read_text()}
    except FileNotFoundError:return None
def resources():
    text=Path("/proc/self/cgroup").read_text();rels=[x[3:]for x in text.splitlines()if x.startswith("0::")]
    need(len(rels)==1 and rels[0].startswith("/")and ".."not in Path(rels[0]).parts,"one actual canonical cgroup")
    group=Path("/sys/fs/cgroup")/rels[0].lstrip("/")
    need(re.fullmatch(r"heptatorch-current110-native22-[0-9]+-[0-9]+\.service",group.name)is not None,"dedicated same-run CI native service")
    s=group.stat();row={"proc_cgroup":text,"cgroup":rels[0],"cgroup_path":str(group),"cgroup_dev":s.st_dev,"cgroup_inode":s.st_ino,"pid":os.getpid(),"nice":os.getpriority(os.PRIO_PROCESS,0),"RLIMIT_CPU":list(resource.getrlimit(resource.RLIMIT_CPU)),"RLIMIT_AS":list(resource.getrlimit(resource.RLIMIT_AS))}
    for k in("memory.max","memory.current","memory.peak","memory.events","cpu.max","cpu.stat","cgroup.procs","cgroup.events"):row[k]=(group/k).read_text()
    row["child_cgroups"]=[p.name for p in group.iterdir()if p.is_dir()]
    need(row["memory.max"].strip()==str(MEMORY_MAX),"actual aggregate4GiB MemoryMax")
    need(row["cpu.max"].split()[0]=="max","original no CPU quota")
    need(row["nice"]==19 and row["RLIMIT_CPU"]==[-1,-1],"original nice19 and unlimited process CPU rlimit")
    need(not row["child_cgroups"]and os.getpid()in {int(x)for x in row["cgroup.procs"].split()},"actual dedicated service membership")
    return row
def same_resources(before,after,baseline_pids,allow_extra=()):
    for k in("proc_cgroup","cgroup","cgroup_path","cgroup_dev","cgroup_inode","pid","nice","RLIMIT_CPU","RLIMIT_AS","memory.max","cpu.max","child_cgroups"):need(before[k]==after[k],"unchanged native resource identity "+k)
    b,a=ints(before["memory.events"]),ints(after["memory.events"])
    for k in("oom","oom_kill","oom_group_kill"):need(a[k]==b[k],"no native aggregate OOM event "+k)
    need({int(x)for x in after["cgroup.procs"].split()}==set(baseline_pids)|set(allow_extra),"all and only baseline controller and actual native child")
    need(ints(after["cpu.stat"])["usage_usec"]-ints(before["cpu.stat"])["usage_usec"]<=INNER_SECONDS*1000000,"observed aggregate CPU inside original1500-second bound")
def timeout_handler(signum,frame):raise TimeoutError("original aggregate1500-second native observation deadline")
def input_check():
    raw,preparation_row=read(ROOT/"PREPARATION_REPORT.json",PREPARATION);p=json.loads(raw)
    need(p["status"]=="PASS_ALL_ORIGINAL39_HARNESS_FILES_AND_COMPLETE_SAME_PROFILE_NATIVE_BINDINGS"and p["original_closure_files"]==39 and not p["model_or_native_executed"],"complete actual preparation")
    watched={}
    for label,count in (("owner-root",25),("original-observer",14)):
        folder=ROOT/label;index=json.loads(read(folder/"source-index.json")[0])
        actual={x.relative_to(folder).as_posix()for x in folder.rglob("*")if x.is_file()}
        need(len(actual)==count and actual==set(index["files"])|{"source-index.json"},"all and only original source closure")
    for row in p["files"]:
        b,now=read(Path(row["path"]),row);need(now==row,"same new prepared physical input identity");watched[row["path"]]=now
        if row["path"].endswith(".py"):ast.parse(b,filename=row["path"])
    for key in("native","source","machine","machine_proof","native_build"):
        row=p[key];b,now=read(Path(row["path"]),row);need(now==row,"same complete bound original "+key);watched[row["path"]]=now
    need({k:p["native"][k]for k in("bytes","sha256")}==NATIVE and {k:p["source"][k]for k in("bytes","sha256")}==SOURCE,"exactaf72 source-owned image")
    need(p["original14_caps"]==CAPS,"all original14 caps unchanged")
    plan=json.loads(read(ROOT/"inputs/FIXED_CASES.json",POPULATION)[0]);oracle=json.loads(read(ROOT/"inputs/TORCH_ORACLE.json",ORACLE)[0])
    need(len(plan["cases"])==len(oracle["cases"])==22 and [x["index"]for x in plan["cases"]]==list(range(22)),"all original22 fixed cases")
    need(plan["cases"][8]["left"]["strides"][0]==9223372036854775807,"exact original signed64 singleton-stride boundary")
    need(oracle["status"]=="PASS_ALL_FIXED_ACTUAL_PYTORCH_OBSERVATIONS"and sum(x["status"]=="RETURNED"for x in oracle["cases"])==20,"original actual Torch20 success plus2 error")
    for x,y in zip(plan["cases"],oracle["cases"]):need(x["name"]==y["name"]and x["index"]==y["index"]and x["public_opcode"]==200 and x["Python_scalar_operands"]is False,"all exact original case roles")
    original,_=read(ROOT/"owner-root/observer-basis/probe.py");derived,_=read(ROOT/"controls/DERIVED_RANKN_OWNER_READER.py",DERIVED_READER)
    relation=json.loads(read(ROOT/"controls/OWNER_READER_SOURCE_RELATION.json")[0])
    before="width={0:4,4:8,5:2,6:2}[dtype]";after="width={0:4,1:1,2:8,4:8,5:2,6:2}[dtype]"
    need(original.decode().count(before)==1 and derived.decode().count(after)==1 and original.decode().replace(before,after)==derived.decode()and derived.decode().replace(after,before)==original.decode(),"whole original reader forward and inverse")
    need(relation["before"]==pin(original)and relation["after"]==pin(derived)and relation["whole_forward_inverse"],"whole original observer relation")
    P=types.ModuleType("where_native22_original_rankn_reader");P.__file__=str(ROOT/"owner-root/observer-basis/probe.py")
    exec(compile(derived,P.__file__+":Bool-Int64-width-observation","exec"),P.__dict__)
    wire=P.G.module("protocol");memory=P.G.module("memory");lifetime=P.G.module("lifetime")
    helper_path=ROOT/"controls/NATIVE_IO_CAPTURE.py";helper_raw,helper_row=read(helper_path,IO_HELPER)
    ast.parse(helper_raw,filename=str(helper_path));IO=types.ModuleType("fixed_actual_native_pipe_capture");IO.__file__=str(helper_path)
    exec(compile(helper_raw,str(helper_path),"exec"),IO.__dict__);watched[str(helper_path)]=helper_row
    own,own_row=read(Path(__file__));ast.parse(own,filename=str(__file__));watched[str(Path(__file__))]=own_row;watched[str(ROOT/"PREPARATION_REPORT.json")]=preparation_row
    return p,plan,oracle,P,wire,memory,lifetime,IO,watched
def inspect(n,token):
    public=n.tensor(token);m=n.memory.Memory(n.after["bytes"]);node=list(m.node(token))
    return {"public":public,"tensor_row":list(m.row(1,token)),"storage_row":list(m.row(2,node[27])),"version_row":list(m.row(3,node[28])),"descriptor_words":node}
def compare_torch(observed,expected,label):
    p=observed["public"]
    pairs={"dtype":DTYPES[p["dtype"]],"element_size":p["element_size"],"shape":p["shape"],"strides":p["strides"],"numel":p["numel"],"storage_offset":p["storage_offset"],"storage_nbytes":p["storage_bytes"],"version":p["version"],"requires_grad":p["requires_grad"],"is_leaf":p["is_leaf"],"logical_hex":p["logical_hex"],"storage_hex":p["storage_hex"]}
    for key,value in pairs.items():need(value==expected[key],label+" exact actual Torch "+key)
    need(expected["grad_fn"]is None and not p["requires_grad"]and p["is_leaf"]and not p["is_view"]and not p["retains_grad"],label+" exact no-AD/no-view metadata")
    return pairs
def create(n,spec):
    raw=bytes.fromhex(spec["storage_hex"]);shape=spec["shape"];strides=spec["strides"]
    need(len(shape)==len(strides)and 0<=len(shape)<=64 and len(raw)==spec["storage_elements"]*{0:4,1:1,2:8,4:8,5:2,6:2}[spec["dtype"]],"exact fixture shape/storage extent")
    words=[spec["dtype"],len(shape),spec["storage_offset"],spec["storage_elements"],*shape,*strides];geo=struct.pack("<"+"Q"*len(words),*words)
    record=n.one((147,1,1,n.wire.Payload(geo),len(geo),n.wire.Payload(raw),len(raw),0))
    need(record["value"]!=0,"actual native allocated public Tensor token")
    return record["value"],geo,raw
def expected_status(index,row):
    if row["status"]=="RETURNED":
        need(index<20,"all20 fixed independent Torch successes");return 0
    need(row["status"]=="RAISED"and row["exception"]["type"]=="RuntimeError","fixed actual error class")
    if index==20:
        need("size of tensor" in row["exception"]["message"]and "non-singleton dimension"in row["exception"]["message"],"actual shape error witness");return 2
    need(index==21 and row["exception"]["message"]=="where expected condition to be a boolean tensor, but got a tensor with dtype Float","actual nonBool condition witness")
    return 7
def cleanup_deadline(state,execution_deadline):
    if state["deadline"]is None:
        signal.alarm(0)
        state["deadline"]=min(time.monotonic()+15,execution_deadline+15)
    return state["deadline"]
def cleanup_owned(resource_before,baseline_pids,actions,until,capture=None):
    group=Path(resource_before["cgroup_path"])
    while True:
        current=group.stat()
        need(current.st_dev==resource_before["cgroup_dev"]and current.st_ino==resource_before["cgroup_inode"],"same dedicated cgroup at cleanup")
        pids={int(x)for x in(group/"cgroup.procs").read_text().split()}-set(baseline_pids)
        for pid in sorted(pids):
            info=pid_identity(pid)
            if info is None:continue
            need(info["proc_cgroup"]==resource_before["proc_cgroup"],"cleanup only this owned native job cgroup")
            again=pid_identity(pid)
            if again is None or again["start_ticks"]!=info["start_ticks"]:continue
            need(again["proc_cgroup"]==resource_before["proc_cgroup"],"same owned process immediately before cleanup")
            try:os.kill(pid,signal.SIGKILL)
            except ProcessLookupError:pass
            actions.append({"identity":info,"signal":int(signal.SIGKILL)})
        while True:
            try:pid,status=os.waitpid(-1,os.WNOHANG)
            except ChildProcessError:break
            if pid==0:break
            actions.append({"reaped_pid":pid,"wait_status":status,"exit_code":os.waitstatus_to_exitcode(status)})
            if capture is not None:
                capture.record_wait(pid,status)
                if pid==capture.session.pid:capture.session.exit_code=os.waitstatus_to_exitcode(status)
        remaining={int(x)for x in(group/"cgroup.procs").read_text().split()}-set(baseline_pids)
        if not remaining:break
        need(time.monotonic()<until,"single original15-second descendant cleanup window")
        time.sleep(min(0.02,max(0,until-time.monotonic())))
def case(index,spec,oracle,P,wire,memory,lifetime,IO,binary,out,before_limits,baseline_pids,deadline,cleanup_state):
    n=None;capture=None;live=[];finish_ok=False;finish_returned=False;original_transport_os=wire.transport.os
    row={"index":index,"name":spec["name"],"status":"STARTED","original_fixed_case":spec,"original_Torch_observation":oracle,"expected_native_status":expected_status(index,oracle),"observer_construction_entered":False,"native_process_started":False,"native_executed":False,"forced_cleanup":False,"runtime_qualified":False}
    started=time.monotonic();cpu=time.process_time();child_file=Path("/proc/self/task")/str(os.getpid())/"children"
    try:
        need(not child_file.read_text().split(),"no outstanding native child before a new case")
        need(time.monotonic()<deadline,"same aggregate original deadline before case")
        row["observer_construction_entered"]=True
        n=P.Observer(binary,out,wire,memory,lifetime);row["native_process_started"]=True;row["native_pid"]=n.s.pid
        capture=IO.PipeCapture(n.s,out/"native-io");wire.transport.os=capture.proxy
        dump(out/"NATIVE_PROCESS_STARTED.json",{"index":index,"pid":n.s.pid,"executable":str(binary),"native":NATIVE,"startup_completed":False})
        print(json.dumps({"phase":"native-process-started","index":index,"pid":n.s.pid},sort_keys=True),flush=True)
        n.s.control_base();native_identity=pid_identity(n.s.pid)
        need(native_identity is not None and native_identity["proc_cgroup"]==before_limits["proc_cgroup"]and native_identity["nice"]==19 and native_identity["pgid"]==os.getpgrp(),"actual child PID cgroup nice and process group")
        need(os.readlink("/proc/"+str(n.s.pid)+"/exe")==str(binary),"actual complete executable image path")
        row["native_executed"]=True;row["native_identity"]=native_identity;row["native_limits"]=Path("/proc/"+str(n.s.pid)+"/limits").read_text()
        same_resources(before_limits,resources(),baseline_pids,[n.s.pid])
        status,records=n.issue(wire.packet([]),"initialize")
        need(status==0 and not records,"original empty public frame initializes neutral Owner")
        handles=[]
        for label in("condition","left","right"):
            token,geo,storage=create(n,spec[label]);handles.append(token);live.append(token)
            put(out/(label+".geometry.bin"),geo);put(out/(label+".storage.bin"),storage)
        inputs=[inspect(n,h)for h in handles];row["input_observations"]=inputs
        row["input_Torch_equal"]=[compare_torch(x,y,"input"+str(i))for i,(x,y)in enumerate(zip(inputs,oracle["before"]))]
        initial=lifetime.capture(memory,n.after["bytes"]);row["initial_complete_lifetime"]=initial
        before_where=n.s.owner();request=wire.packet([(200,1,1,*handles,0,0)])
        status,records=n.issue(request,"fixed-where200");after_where=n.s.owner();row["native_where_status"]=status;row["where_request"]=pin(request)
        need(status==row["expected_native_status"],"actual native where status matches fixed independent Torch category")
        if status:
            need(not records and before_where==after_where,"both exact error frames preserve every Owner byte mapping and return no partial result")
            row["complete_error_Owner_rollback"]=True
        else:
            need(len(records)==1 and records[0]["opcode"]==200 and records[0]["value"]not in handles and records[0]["value"]!=0,"one distinct actual native result Tensor")
            result=records[0]["value"];live.append(result);observed=inspect(n,result);row["result_observation"]=observed
            row["result_Torch_equal"]=compare_torch(observed,oracle["result"],"result")
            node=observed["descriptor_words"]
            need(all(node[27]!=x["descriptor_words"][27]and node[28]!=x["descriptor_words"][28]for x in inputs),"fresh output has independent actual Storage and Version")
            row["result_storage_and_version_independent"]=True
            live_inputs=[inspect(n,h)for h in handles];need(live_inputs==inputs,"all complete input observations unchanged while actual output remains live")
            row["whole_inputs_unchanged_while_output_live"]=True
            n.release(result);live.remove(result);row["output_publicly_released"]=True
        after_inputs=[inspect(n,h)for h in handles];need(after_inputs==inputs,"all complete input descriptors Tensor/Storage/Version rows bytes and geometry unchanged")
        row["whole_input_observations_unchanged"]=True
        for token in handles:n.release(token);live.remove(token)
        need(n.one((53,))["value"]==1,"original whole native Owner audit after public releases")
        row["final_complete_lifetime"]=lifetime.finish(memory,n.after["bytes"],initial)
        row["status"]="PASS_FIXED_ACTUAL_NATIVE_WHERE_AND_COMPLETE_OWNER"
    except BaseException:
        row["error"]=traceback.format_exc();row["status"]="FAIL_ACTUAL_NATIVE_WHERE_OR_OWNER"
        if n is None and row["observer_construction_entered"]:
            row["native_process_started"]=None;row["native_executed"]=None
            row["construction_failure_startup_status"]="unknown: original Observer may fork before its constructor returns"
    finally:
        out.mkdir(parents=True,exist_ok=True)
        if n is not None:
            if row["status"]=="PASS_FIXED_ACTUAL_NATIVE_WHERE_AND_COMPLETE_OWNER"and time.monotonic()<deadline:
                try:
                    need(not live,"all handles already released on normal path")
                    n.finish();finish_returned=True
                    need(n.s.exit_code==0 and n.s.input is None and n.s.output is None and n.s.stderr is None,"original transport returned after wait and both empty EOF reads")
                    terminal=json.loads(read(out/"raw/transport.json")[0])
                    capture.verify_normal_finish(terminal,out/"raw/requests.frames.bin",out/"raw/responses.frames.bin",NATIVE["sha256"],len(n.frames))
                    row["original_transport_terminal"]=terminal
                    finish_ok=True
                except BaseException:
                    row["finish_error"]=traceback.format_exc();row["status"]="FAIL_ACTUAL_NATIVE_WHERE_OR_OWNER"
            if not finish_ok:
                row["status"]="FAIL_ACTUAL_NATIVE_WHERE_OR_OWNER";row["forced_cleanup"]=True
                until=cleanup_deadline(cleanup_state,deadline);actions=[]
                try:
                    if capture is not None:capture.close_input()
                    elif n.s.input is not None:os.close(n.s.input);n.s.input=None
                except BaseException:row["close_input_error"]=traceback.format_exc()
                try:cleanup_owned(before_limits,baseline_pids,actions,until,capture)
                except BaseException:row["forced_cleanup_error"]=traceback.format_exc()
                row["cleanup_actions"]=actions
                if capture is not None:
                    try:
                        complete=capture.drain(until)
                        need(complete,"actual dual native pipe EOF within the same cleanup window")
                    except BaseException:row["drain_error"]=traceback.format_exc()
                else:
                    row["raw_stream_capture_unavailable"]=True
                    for field in("output","stderr"):
                        fd=getattr(n.s,field,None)
                        if fd is not None:
                            try:os.close(fd);setattr(n.s,field,None)
                            except OSError:pass
                if not(out/"frames.json").exists():dump(out/"frames.json",n.frames)
                for field in("requests","responses"):
                    stream=getattr(n.s,field,None)
                    if stream is not None and not stream.closed:stream.flush();os.fsync(stream.fileno());stream.close()
            row["native_pid"]=n.s.pid;row["native_exit_code"]=n.s.exit_code;row["frames"]=len(n.frames);row["complete_Owner_endpoints"]=2*len(n.frames)
            row["original_finish_returned"]=finish_returned;row["original_terminal_verified"]=finish_ok
            row["stdout_EOF"]=capture.streams["stdout"]["EOF"]if capture is not None else False
            row["stderr_EOF"]=capture.streams["stderr"]["EOF"]if capture is not None else False
            if capture is not None:
                try:
                    observed=capture.seal();row["complete_raw_pipe_capture"]=dump(out/"NATIVE_PIPE_CAPTURE.json",observed)
                    row["all_observed_pipe_bytes_stored"]=observed["all_observed_bytes_stored"]
                    if not observed["all_observed_bytes_stored"]:row["status"]="FAIL_ACTUAL_NATIVE_WHERE_OR_OWNER"
                except BaseException:
                    row["pipe_seal_error"]=traceback.format_exc();row["status"]="FAIL_ACTUAL_NATIVE_WHERE_OR_OWNER"
        wire.transport.os=original_transport_os
        row["CPU_seconds"]=time.process_time()-cpu;row["wall_seconds"]=time.monotonic()-started
        try:
            row["resource_after"]=resources();same_resources(before_limits,row["resource_after"],baseline_pids)
            need(not child_file.read_text().split(),"all actual native children waited and absent")
        except BaseException:
            row["resource_final_error"]=traceback.format_exc();row["status"]="FAIL_ACTUAL_NATIVE_WHERE_OR_OWNER"
        if time.monotonic()>deadline:row["status"]="FAIL_OBSERVED_ORIGINAL_NATIVE_DEADLINE"
        dump(out/"REPORT.json",row)
    return row
def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"isolated assertion-enabled native observer")
    p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument("--output",type=Path,required=True);a=p.parse_args();out=a.output
    need(not out.exists(),"fresh actual native output identity");out.mkdir(parents=True)
    disk=os.statvfs(out);need(disk.f_bavail*disk.f_frsize>=16*1024*1024,"original16MiB persistent-space preflight")
    started=time.monotonic();cpu=time.process_time();deadline=started+INNER_SECONDS
    signal.signal(signal.SIGALRM,timeout_handler);signal.alarm(INNER_SECONDS);resource.setrlimit(resource.RLIMIT_CORE,(0,0))
    report={"schema":"heptatorch.where.af72.actual-native22-complete-owner.v1","status":"STARTED","cases":[],"source":SOURCE,"native":NATIVE,"original_child_seconds":INNER_SECONDS,"requested_original_outer_seconds":OUTER_SECONDS,"original_aggregate_memory_bytes":MEMORY_MAX,"original14_caps":CAPS,"Torch_executed":False,"source_VM_executed":False,"runtime_qualified":False,"hard_resource_qualification":False,"Core":False,"full_SOURCE":False,"full_PyTorch":False,"where_AD":False,"Python_scalar_operands":False,"production_registry_changed":False,"source_profile_qualification_inherited":False}
    libc=None;old_subreaper=ctypes.c_int();subreaper_changed=False;before_limits=None;baseline_pids=[];actions=[];watched={};cleanup_state={"deadline":None}
    try:
        prepared,plan,oracle,P,wire,memory,lifetime,IO,watched=input_check()
        report["preparation"]=PREPARATION;report["complete_inputs_before"]=watched
        before_limits=resources();baseline_pids=sorted(int(x)for x in before_limits["cgroup.procs"].split());report["resource_before"]=before_limits
        report["baseline_processes"]=[pid_identity(pid)for pid in baseline_pids]
        need(all(x is not None for x in report["baseline_processes"]),"all baseline service process identities")
        libc=ctypes.CDLL(None,use_errno=True)
        need(libc.prctl(37,ctypes.byref(old_subreaper),0,0,0)==0 and old_subreaper.value==0,"original isolated subreaper state")
        need(libc.prctl(36,1,0,0,0)==0,"own all native descendants for termination accounting");subreaper_changed=True
        dump(out/"PRE_NATIVE_INPUT_CHECK.json",{"status":"PASS_ALL_FIXED_INPUTS_BEFORE_NATIVE_EXECUTION","inputs":watched,"preparation":PREPARATION,"resource_before":before_limits,"native_executed":False})
        binary=Path(prepared["native"]["path"])
        for i,(spec,ref)in enumerate(zip(plan["cases"],oracle["cases"])):
            row=case(i,spec,ref,P,wire,memory,lifetime,IO,binary,out/("case-%02d"%i),before_limits,baseline_pids,deadline,cleanup_state);report["cases"].append(row)
            print(json.dumps({"phase":"actual-native-case","index":i,"status":row["status"],"native_status":row.get("native_where_status"),"frames":row.get("frames"),"report":pin((out/("case-%02d"%i)/"REPORT.json").read_bytes())},sort_keys=True),flush=True)
            need(row["status"]=="PASS_FIXED_ACTUAL_NATIVE_WHERE_AND_COMPLETE_OWNER","stop after original actual failed case; preserve complete prefix")
        need(len(report["cases"])==22,"all original22 actual cases")
        for path,row in watched.items():need(read(Path(path),row)[1]==row,"all complete native/harness/oracle inputs physically unchanged")
        report["complete_inputs_after_equal"]=True
        report["resource_after"]=resources();same_resources(before_limits,report["resource_after"],baseline_pids)
        report["observed_aggregate_CPU_seconds"]=(ints(report["resource_after"]["cpu.stat"])["usage_usec"]-ints(before_limits["cpu.stat"])["usage_usec"])/1000000
        need(time.monotonic()<=deadline,"original1500 combined deadline")
        report["status"]="PASS_ALL22_ACTUAL_NATIVE_WHERE_TORCH_BYTES_AND_COMPLETE_OWNER"
    except BaseException:
        report["status"]="FAIL_ACTUAL_NATIVE_WHERE_OR_INPUT_RESOURCE_GATE";report["error"]=traceback.format_exc()
    finally:
        signal.alarm(0)
        try:
            if before_limits is not None:cleanup_owned(before_limits,baseline_pids,actions,cleanup_deadline(cleanup_state,deadline))
            if subreaper_changed:need(libc.prctl(36,old_subreaper.value,0,0,0)==0,"restore original subreaper setting")
            need(not actions,"no unreported native descendant cleanup on success")
        except BaseException:
            report["cleanup_error"]=traceback.format_exc();report["status"]="FAIL_ACTUAL_NATIVE_WHERE_OR_INPUT_RESOURCE_GATE"
        report["cleanup_actions"]=actions
        for role in("native_process_started","native_executed"):
            values=[x.get(role)for x in report["cases"]]
            report[role]=True if True in values else None if None in values else False
        report["CPU_seconds"]=time.process_time()-cpu;report["wall_seconds"]=time.monotonic()-started
        report["frames"]=sum(x.get("frames",0)for x in report["cases"]);report["complete_Owner_endpoints"]=2*report["frames"];report["completed_cases"]=len(report["cases"])
        raw=enc(report);dump(out/"REPORT.json",report)
        print(json.dumps({"status":report["status"],"report":pin(raw),"completed_cases":report["completed_cases"],"frames":report["frames"],"native_executed":report["native_executed"],"CPU_seconds":report["CPU_seconds"],"wall_seconds":report["wall_seconds"],"error":report.get("error")},sort_keys=True),flush=True)
    return int(report["status"]!="PASS_ALL22_ACTUAL_NATIVE_WHERE_TORCH_BYTES_AND_COMPLETE_OWNER")
if __name__=="__main__":raise SystemExit(main())
