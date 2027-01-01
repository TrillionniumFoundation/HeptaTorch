#!/usr/bin/env python3
"""Actual native public SGD28 and live Owner observation. No VM or Torch execution."""
import argparse,gzip,hashlib,importlib.util,itertools,json,os
from pathlib import Path
import resource,signal,stat,struct,sys,time,traceback
INPUT_PIN={"bytes":130163,"sha256":"dc1cad6e694c1f9e60c5f26528b8e087795955ee36190b5d3cd14f73d1a55306"}
LABELS=["undefined-gradient-no-op","public92-gradient-assignment","original-version3","candidate-unchanged-version3","candidate-version4-plain","momentum-first","momentum-continued-dampening","nesterov-first","decay-maximize-first","negative-learning-rate","invalid-nesterov","invalid-maximize","reserved-word","misaligned-payload","truncated-payload","unknown-version"]
CONFIGS={"undefined-gradient-no-op":(.25,0,0,0,0,0),"candidate-version4-plain":(.25,0,0,0,0,0),"momentum-first":(.25,.5,0,0,0,0),"momentum-continued-dampening":(.25,.5,.25,0,0,0),"nesterov-first":(.25,.5,0,0,1,0),"decay-maximize-first":(.25,.5,0,.125,0,1)}
def need(v,m):
    if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def put(p,b):
    p.parent.mkdir(parents=True,exist_ok=True)
    with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
    need(p.read_bytes()==b,"whole evidence readback "+str(p));return dict(path=str(p),**pin(b))
def dump(p,v):return put(p,enc(v))
def ver(p):
    p=Path(p);s=p.lstat();need(stat.S_ISREG(s.st_mode)and not p.is_symlink()and s.st_nlink==1,"ordinary input "+str(p))
    return[s.st_dev,s.st_ino,s.st_mode,s.st_uid,s.st_gid,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
def read(p,want=None,physical=None):
    p=Path(p);v=ver(p);b=p.read_bytes();need(v==ver(p)and len(b)==v[6],"stable whole "+str(p))
    if want is not None:need(all(pin(b)[k]==x for k,x in want.items()if k in pin(b)),"fixed complete "+str(p))
    if physical is not None:need(v==physical,"same new local identity "+str(p))
    return b
def load(p,name):
    s=importlib.util.spec_from_file_location(name,p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
CHILD_CENSUSES=[]
def children():
    parent=os.getpid();rows=[];found=set()
    # This kernel does not expose /proc/TID/children. Read every numeric
    # process entry and its actual PPID instead; unreadable entries fail closed.
    for entry in sorted(Path("/proc").iterdir(),key=lambda p:p.name):
        if not entry.name.isdigit():continue
        ident=pid_identity(int(entry.name))
        if ident is not None:
            rows.append(ident)
            if ident["ppid"]==parent:found.add(ident["pid"])
    me=next((r for r in rows if r["pid"]==parent),None)
    need(me is not None and me["ppid"]==os.getppid()and me["pgid"]==os.getpgrp(),"complete /proc view includes actual controller")
    direct=Path("/proc/self/task")/str(parent)/"children"
    direct_present=direct.exists()
    if direct_present:need(found=={int(x)for x in direct.read_text().split()},"both actual child census methods agree")
    CHILD_CENSUSES.append(dict(parent=parent,processes=rows,children=sorted(found),direct_children_file_present=direct_present))
    return found
def resource_snapshot():
    row=dict(CPU=list(resource.getrlimit(resource.RLIMIT_CPU)),AS=list(resource.getrlimit(resource.RLIMIT_AS)),nice=os.nice(0),maxrss=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
    try:row["children"]=sorted(children())
    except BaseException:row["children"]=None;row["child_census_error"]=traceback.format_exc()
    return row
def pid_identity(pid):
    try:
        raw=Path("/proc/%d/stat"%pid).read_text();f=raw[raw.rfind(")")+2:].split()
        return dict(pid=pid,ppid=int(f[1]),pgid=int(f[2]),start_ticks=int(f[19]),nice=int(f[16]),cgroup=Path("/proc/%d/cgroup"%pid).read_text())
    except FileNotFoundError:return None
def CPU():
    r=resource.getrusage(resource.RUSAGE_CHILDREN);return time.process_time()+r.ru_utime+r.ru_stime
def alarm(signum,frame):raise TimeoutError("original120-second case execution deadline")
def bind_all(root,m):
    for r in m["original_inputs"]:read(r["path"],r["content"],r["physical"])
    for r in m["copied_frozen"]:read(root/"frozen"/r["relative_path"],r["content"],r["physical"])
def storage_fixture(case,steps,values):
    offsets=[sum(i*s for i,s in zip(ix,steps))for ix in itertools.product(*(range(x)for x in case["shape"]))]
    need(len(offsets)==len(values)and len(set(offsets))==len(offsets),"original independent literal geometry")
    storage=[]if not offsets else[-8]*(max(offsets)+1)
    for i,v in zip(offsets,values):storage[i]=v
    words=[case["dtype"],case["rank"],0,len(storage),*case["shape"],*steps]
    return struct.pack("<"+"Q"*len(words),*words),b"".join(struct.pack("<f"if case["dtype"]==0 else"<d",v)for v in storage)
def sgd_packet(W,h,buffer=0,config=None,version=4,reserved=0,offset=96,payload_length=48):
    payload=struct.pack("<6Q",*W.config_words(*(config or CONFIGS["candidate-version4-plain"])))[:payload_length]
    return struct.pack("<12Q",W.MAGIC,1,96+len(payload),1,61130,version,h,buffer,offset,reserved,0,0)+payload
def binding_packet(W,p,g):return struct.pack("<12Q",W.MAGIC,1,96,1,92,p,g,0,0,0,0,0)
def inspect(n,h):
    v=n.tensor(h);m=n.memory.Memory(n.after["bytes"]);node=list(m.node(h));raw=bytes.fromhex(v["logical_hex"]);width=v["element_size"]
    v.update(handle=h,rank=len(v["shape"]),count=v["numel"],logical_bits=[int.from_bytes(raw[i:i+width],"little")for i in range(0,len(raw),width)],descriptor_words=node,tensor_row=list(m.row(1,h)),storage_row=list(m.row(2,node[27])),version_row=list(m.row(3,node[28])))
    return v
def compare_torch(report,label,actual,ref,before):
    need(set(actual)=={k for k,v in ref["after"].items()if v is not None},"all reference roles")
    for role,s in actual.items():
        t=ref["after"][role]
        for sk,tk in(("shape","shape"),("strides","strides"),("rank","rank"),("dtype","dtype_code"),("count","numel"),("logical_bits","logical_bits")):
            r=dict(label=label+"/"+role+"/"+sk,native=s[sk],Torch=t[tk],equal=s[sk]==t[tk]);report["comparisons"].append(r);need(r["equal"],"original exact comparison "+r["label"])
        if role!="buffer"or label=="momentum-continued-dampening":
            left=s["version"]-before[role]["version"];right=t["version"]-ref["before"][role]["version"];field="version_delta"
        else:left=s["version"];right=t["version"];field="new_buffer_version"
        r=dict(label=label+"/"+role+"/"+field,native=left,Torch=right,equal=left==right);report["comparisons"].append(r);need(r["equal"],"original exact comparison "+r["label"])
        extra=dict(label=label+"/"+role,storage_hex_equal=s["storage_hex"]==t["complete_storage_hex"],storage_offset_equal=s["storage_offset"]==t["storage_offset"],requires_grad_equal=s["requires_grad"]==t["requires_grad"],leaf_equal=s["is_leaf"]==t["is_leaf"])
        report["extended_complete_storage_comparisons"].append(extra);need(all(v for k,v in extra.items()if k!="label"),"whole Torch storage and native metadata "+extra["label"])
    need(ref["step_return_is_none"]and ref["gradient_object_identity_retained"],"both original Torch comparator identity predicates")
    if "parameter_object_identity_retained"in ref:need(ref["parameter_object_identity_retained"]is True,"actual optional original parameter identity observation")
    report.setdefault("Torch_parameter_identity_observation",[]).append(dict(label=label,present="parameter_object_identity_retained"in ref,value=ref.get("parameter_object_identity_retained")))
def force_cleanup(n,capture,until,row):
    actions=[]
    try:
        if capture is not None:capture.close_input()
        elif n is not None and n.s.input is not None:os.close(n.s.input);n.s.input=None
    except BaseException:row["input_close_error"]=traceback.format_exc()
    while True:
        for pid in children():
            ident=pid_identity(pid)
            if ident is None:continue
            need(ident["ppid"]==os.getpid()and ident["pgid"]==os.getpgrp(),"cleanup only own child and process group")
            if pid_identity(pid)==ident:
                try:os.kill(pid,signal.SIGKILL)
                except ProcessLookupError:pass
                actions.append(dict(action="SIGKILL",identity=ident))
        while True:
            try:pid,status=os.waitpid(-1,os.WNOHANG)
            except ChildProcessError:break
            if not pid:break
            actions.append(dict(action="waitpid",pid=pid,status=status,exit_code=os.waitstatus_to_exitcode(status)))
            if capture is not None:capture.record_wait(pid,status)
            if n is not None and pid==n.s.pid:n.s.exit_code=os.waitstatus_to_exitcode(status)
        if not children():break
        need(time.monotonic()<until,"same original15-second cleanup deadline");time.sleep(min(.01,max(0,until-time.monotonic())))
    if capture is not None:need(capture.drain(until),"true complete dual EOF before same cleanup deadline")
    row["cleanup_actions"]=actions;row["all_native_children_absent"]=not children()
def episode(name,image,case,output,P,wire,memory,lifetime,IO,W,deadline,report,action):
    out=output/name;n=None;capture=None;live=[];finish_ok=False;result=None
    original_os=wire.transport.os;start=time.monotonic();cpu=CPU()
    row=dict(name=name,status="STARTED",image=image,observer_construction_entered=False,native_process_started=False,native_executed=False,forced_cleanup=False)
    try:
        need(time.monotonic()<deadline and not children(),"original case deadline and no prior child")
        row["observer_construction_entered"]=True
        class Observed(P.Observer):
            def issue(self,packet,label):
                need(time.monotonic()<deadline,"original case deadline before public request")
                status,records=super().issue(packet,label);cur=self.frames[-1]
                if len(self.frames)>1:
                    prev=self.frames[-2]["after"];before=cur["before"]
                    need(all(prev[k]==before[k]for k in("pointer","length","live","raw")),"whole consecutive Owner identity")
                    need(gzip.decompress(Path(prev["archive"]["path"]).read_bytes())==gzip.decompress(Path(before["archive"]["path"]).read_bytes()),"every consecutive actual Owner byte")
                with(out/"frames.incremental.jsonl").open("ab")as f:f.write(json.dumps(cur,sort_keys=True).encode()+b"\n");f.flush()
                return status,records
        n=Observed(Path(image["binary"]),out,wire,memory,lifetime);row["native_process_started"]=True;row["native_pid"]=n.s.pid
        capture=IO.PipeCapture(n.s,out/"native-io");wire.transport.os=capture.proxy
        dump(out/"STARTED.json",dict(pid=n.s.pid,image=image["image"],parent_pid=os.getpid(),case=case["case"],episode=name))
        n.s.control_base();identity=pid_identity(n.s.pid)
        need(identity is not None and identity["ppid"]==os.getpid()and identity["pgid"]==os.getpgrp()and identity["nice"]==19,"actual child identity nice and group")
        need(os.readlink("/proc/%d/exe"%n.s.pid)==str(Path(image["binary"]).resolve())and children()=={n.s.pid},"sole actual native image child")
        row["native_executed"]=True;row["native_identity"]=identity;row["native_limits"]=Path("/proc/%d/limits"%n.s.pid).read_text()
        status,records=n.issue(wire.packet([]),"initialize");need(status==0 and not records,"ordinary public initialization")
        tokens=[]
        for role in("parameter","gradient"):
            geo,raw=storage_fixture(case,case[role+"_strides"],case["logical_"+role+"_values"])
            put(out/(role+".geometry.bin"),geo);put(out/(role+".storage.bin"),raw)
            h=n.one((147,1,1,wire.Payload(geo),len(geo),wire.Payload(raw),len(raw),0))["value"]
            need(h!=0 and h not in tokens,"distinct actual public fixture Tensor");tokens.append(h);live.append(h)
            if role=="parameter":need(n.one((90,h,1))["value"]==h,"actual public leaf enable")
        p,g=tokens;before={"parameter":inspect(n,p),"gradient":inspect(n,g)}
        for role,v in before.items():
            need(v["dtype"]==case["dtype"]and v["shape"]==case["shape"]and v["strides"]==case[role+"_strides"]and v["version"]==0 and v["logical_bits"]==[W.scalar_bits(x,case["dtype"])for x in case["logical_"+role+"_values"]],"complete public fixed literal snapshot")
            need(v["storage_hex"]==storage_fixture(case,case[role+"_strides"],case["logical_"+role+"_values"])[1].hex(),"entire fixed physical storage")
        row["fixture"]=before;initial=lifetime.capture(memory,n.after["bytes"]);row["initial_lifetime"]=initial
        context=dict(n=n,p=p,g=g,live=live,before=before,out=out,row=row)
        result=action(context)
        for h in list(reversed(live)):n.release(h);live.remove(h)
        need(n.one((53,))["value"]==1,"original full native Owner audit after public release")
        row["final_lifetime"]=lifetime.finish(memory,n.after["bytes"],initial)
        need(not live and time.monotonic()<deadline,"all handles released before original deadline")
        n.finish()
        need(n.s.exit_code==0 and n.s.input is None and n.s.output is None and n.s.stderr is None,"original actual wait and both EOF reads")
        terminal=json.loads(read(out/"raw/transport.json"))
        capture.verify_normal_finish(terminal,out/"raw/requests.frames.bin",out/"raw/responses.frames.bin",image["image"]["sha256"],len(n.frames))
        row["original_transport_terminal"]=terminal
        need(not children()and pid_identity(n.s.pid)is None,"reaped actual native child absent")
        finish_ok=True
        row["status"]="PASS_ACTUAL_NATIVE_PUBLIC_ACTIONS_AND_COMPLETE_OWNER"
    except BaseException:
        row["status"]="FAIL";row["error"]=traceback.format_exc()
        if n is None and row["observer_construction_entered"]:row["native_process_started"]=None;row["native_executed"]=None
    finally:
        out.mkdir(parents=True,exist_ok=True)
        if not finish_ok:
            signal.alarm(0);until=min(time.monotonic()+15,deadline+15);row["forced_cleanup"]=True
            try:force_cleanup(n,capture,until,row)
            except BaseException:row["cleanup_error"]=traceback.format_exc()
        if n is not None:
            if not(out/"frames.json").exists():dump(out/"frames.json",n.frames)
            for field in("requests","responses"):
                stream=getattr(n.s,field,None)
                if stream is not None and not stream.closed:stream.flush();os.fsync(stream.fileno());stream.close()
            row.update(frames=len(n.frames),complete_Owner_endpoints=2*len(n.frames),adjacent_Owner_joins=max(0,len(n.frames)-1),native_exit_code=n.s.exit_code)
        if capture is not None:
            try:
                cap=capture.seal();row["pipe_capture"]=dump(out/"PIPE_CAPTURE.json",cap);row["stdout_EOF"]=cap["stdout_EOF"];row["stderr_EOF"]=cap["stderr_EOF"]
                need(cap["all_observed_bytes_stored"],"every actual observed stream byte captured")
            except BaseException:row["status"]="FAIL";row["pipe_capture_error"]=traceback.format_exc()
        row["original_terminal_verified"]=finish_ok;row["wall_seconds"]=time.monotonic()-start;row["CPU_seconds_parent_plus_reaped_children"]=CPU()-cpu
        wire.transport.os=original_os
        if time.monotonic()>deadline:row["status"]="FAIL_OBSERVED_ORIGINAL120_WALL"
        dump(out/"REPORT.json",row);report["episodes"].append(row)
        print(json.dumps(dict(case=case["case"],episode=name,status=row["status"],frames=row.get("frames"),CPU_seconds=row["CPU_seconds_parent_plus_reaped_children"],wall_seconds=row["wall_seconds"])),flush=True)
    need(row["status"]=="PASS_ACTUAL_NATIVE_PUBLIC_ACTIONS_AND_COMPLETE_OWNER","complete native episode "+name)
    return result
def main():
    ap=argparse.ArgumentParser(allow_abbrev=False);ap.add_argument("--root",type=Path,required=True);ap.add_argument("--output",type=Path,required=True);ap.add_argument("--case",type=int,required=True);a=ap.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"actual isolated nonoptimized controller")
    resource.setrlimit(resource.RLIMIT_CPU,(90,90));resource.setrlimit(resource.RLIMIT_AS,(2<<30,2<<30));resource.setrlimit(resource.RLIMIT_CORE,(0,0));os.nice(max(0,19-os.nice(0)))
    if os.getpgrp()!=os.getpid():os.setsid()
    signal.signal(signal.SIGALRM,alarm);signal.alarm(120);began=time.monotonic();cpu=CPU();deadline=began+120
    a.output.mkdir(parents=True,exist_ok=False)
    report=dict(schema="heptatorch.current49.public-SGD28.actual-native-one-case.v1",status="STARTED",case=a.case,episodes=[],observations={},comparisons=[],extended_complete_storage_comparisons=[],native_executed=False,Torch_executed=False,source_VM_executed=False,aggregate_cgroup_qualification=False,hard_resource_qualification=False,global_qualification=False,original_VM_step_limit=20000000,original_VM_step_counter_applicable_to_this_native_run=False,resource_budget=dict(CPU_seconds=90,wall_seconds=120,AS_bytes=2147483648,nice=19,outer_seconds=150,cleanup_grace_seconds=15))
    try:
        manifest=json.loads(read(a.root/"INPUTS.json",INPUT_PIN));bind_all(a.root,manifest)
        cases=json.loads(read(a.root/"frozen/CASES.json",manifest["original_cases"]));need(0<=a.case<28,"whole fixed case index");case=cases["cases"][a.case]
        refpath=a.root/"frozen/reference/actual-v1/result"/("case-%02d.json"%a.case);ref=json.loads(read(refpath));need(ref["exact_source_fixture_spec"]==case,"whole native and original Torch fixture")
        report["spec"]=case;report["reference"]=pin(read(refpath))
        P=load(a.root/"frozen/observer-basis/probe.py","fixed_native_rankn_observer");wire=P.G.module("protocol");memory=P.G.module("memory");lifetime=P.G.module("lifetime")
        IO=load(a.root/"frozen/NATIVE_IO_CAPTURE.py","fixed_complete_native_pipe_capture");W=load(a.root/"frozen/ORIGINAL_SOURCE_CASE_WORKER.py","original_source_pure_assertions_only")
        need(W.MAGIC==3978420459511174216 and W.CASES_PIN==(37254,"5128ca6a166dca9287937e4af118f564516bf8caf53e608a11490e1303330aa7"),"fixed original wire and case")
        oracles={x["label"]:x for x in ref["scenarios"]};need(set(oracles)==set(CONFIGS),"all6 original actual Torch scenarios")
        def record(c,label,packet,expected_status=None,version=4):
            n=c["n"];before=n.s.owner();s,rows=n.issue(packet,label);after=n.s.owner()
            need(label not in report["observations"],"one original semantic observation "+label)
            row=dict(label=label,status=s,records=[{**r,"payload":r["payload"].hex()}for r in rows],request=pin(packet),before=n.owner(before),after=n.owner(after),native_pid=n.s.pid,episode=c["row"]["name"])
            report["observations"][label]=row;dump(c["out"]/(label+".json"),row)
            if expected_status is not None:need(s==expected_status,"original exact semantic/protocol status "+label)
            if s:need(not rows and before==after,"entire refused Owner rollback")
            else:
                need(len(rows)==1,"one actual native result")
                if label!="public92-gradient-assignment":need(rows[0]["opcode"]==61130 and len(rows[0]["payload"])==16 and struct.unpack("<2Q",rows[0]["payload"])==(version,0),"entire original16-byte SGD result")
            return s,rows,after
        def assign(c,public_observation=False):
            n,p,g=c["n"],c["p"],c["g"];packet=binding_packet(W,p,g)
            if public_observation:s,rows,after=record(c,"public92-gradient-assignment",packet,0)
            else:s,rows=n.issue(packet,"fixture-public92-gradient-assignment")
            need(s==0 and len(rows)==1 and rows[0]["opcode"]==92,"actual public92 assignment")
            m=memory.Memory(n.after["bytes"]);pn=m.node(p);gn=m.node(g)
            need(pn[48]==m.row(1,g)[6]and pn[49]==gn[40]and gn[50]>0,"complete retained gradient identity from original binding fields")
        def snap(c,buffer=0):
            v={"parameter":inspect(c["n"],c["p"]),"gradient":inspect(c["n"],c["g"])}
            if buffer:v["buffer"]=inspect(c["n"],buffer)
            return v
        def numbers(observed):
            width=4 if case["dtype"]==0 else 8
            return[struct.unpack("<f"if width==4 else"<d",x.to_bytes(width,"little"))[0]for x in observed["logical_bits"]]
        def semantic(c,label,buffer=0,prior=None):
            config=CONFIGS[label];s,rows,after=record(c,label,sgd_packet(W,c["p"],buffer,config),0);bh=rows[0]["value"]
            if config[1]:
                need(bh!=0 and bh not in(c["p"],c["g"]),"distinct actual momentum tensor")
                if buffer:need(bh==buffer,"continued public momentum identity")
                else:c["live"].append(bh)
            else:need(bh==0,"plain SGD has no hidden public momentum result")
            value=snap(c,bh);base=prior or c["before"];compare_torch(report,label,value,oracles[label],base)
            expected,buf=W.expected_step(numbers(base["parameter"]),case["logical_gradient_values"],config,None if not buffer else numbers(base["buffer"]))
            if label=="undefined-gradient-no-op":expected=case["logical_parameter_values"]
            need(value["parameter"]["logical_bits"]==[W.scalar_bits(x,case["dtype"])for x in expected],"original independent dyadic assertion")
            need(value["gradient"]["logical_bits"]==c["before"]["gradient"]["logical_bits"]and value["gradient"]["version"]==0,"entire gradient data and version preserved")
            dump(c["out"]/(label+".SNAPSHOT.json"),value)
            return bh,value,after
        def run(name,image,action):return episode(name,image,case,a.output,P,wire,memory,lifetime,IO,W,deadline,report,action)
        def plain_action(c):
            semantic(c,"undefined-gradient-no-op");assign(c,True);bh,v,after=semantic(c,"candidate-version4-plain");return after
        current=manifest["images"]["current49"];old=manifest["images"]["original6e6"]
        plain=run("current-plain",current,plain_action);v3={}
        for label,image in(("original-version3",old),("candidate-unchanged-version3",current)):
            def action(c,label=label):
                assign(c);s,rows,after=record(c,label,sgd_packet(W,c["p"],version=3),None,3)
                if case["rank"]>4:need(s in(7,9),"old high-rank native v3 refusal retained")
                else:need(s==0,"original low-rank native v3 success")
                return dict(before=report["observations"][label]["before"],after=after["bytes"],request=sgd_packet(W,c["p"],version=3),response=rows,status=s)
            v3[label]=run(label,image,action)
        left,right=v3["original-version3"],v3["candidate-unchanged-version3"]
        need(left["status"]==right["status"]and left["request"]==right["request"]and left["response"]==right["response"]and left["after"]==right["after"],"complete old/current v3 request response and every Owner byte")
        need(gzip.decompress(Path(left["before"]["archive"]["path"]).read_bytes())==gzip.decompress(Path(right["before"]["archive"]["path"]).read_bytes()),"complete initial v3 Owner bytes")
        report["whole_old_new_v3_equal"]=True
        if case["rank"]<=4:need(plain["bytes"]==left["after"],"whole low-rank v4 Owner equals old v3");report["whole_lowrank_v4_v3_Owner_equal"]=True
        def momentum(c):
            assign(c);bh,v,_=semantic(c,"momentum-first");semantic(c,"momentum-continued-dampening",bh,v)
        run("current-momentum",current,momentum)
        for label in("nesterov-first","decay-maximize-first"):
            def action(c,label=label):assign(c);semantic(c,label)
            run("current-"+label,current,action)
        def errors(c):
            assign(c);n=c["n"];initial=n.s.owner()
            negative=[("negative-learning-rate",dict(config=(-.25,0,0,0,0,0)),7),("invalid-nesterov",dict(config=(.25,0,0,0,1,0)),7),("invalid-maximize",dict(config=(.25,0,0,0,0,2)),7),("reserved-word",dict(reserved=1),7),("misaligned-payload",dict(offset=97),100),("truncated-payload",dict(payload_length=40),100),("unknown-version",dict(version=99),7)]
            for label,kwargs,status in negative:
                record(c,label,sgd_packet(W,c["p"],**kwargs),status);need(n.s.owner()==initial,"all original errors keep entire assigned Owner unchanged")
            value=snap(c)
            need(value["parameter"]["logical_bits"]==c["before"]["parameter"]["logical_bits"]and value["parameter"]["version"]==0 and value["gradient"]["logical_bits"]==c["before"]["gradient"]["logical_bits"]and value["gradient"]["version"]==0,"all errors preserve complete data and versions")
            for r in ref["configuration_errors"]:need(r["exception"]["type"]=="ValueError"and report["observations"][r["label"]]["status"]==7,"native config refusal matches original Torch error category")
        run("current-seven-refusals",current,errors)
        need(set(report["observations"])==set(LABELS)and len(report["observations"])==16,"whole original16 semantic actions")
        need(len(report["comparisons"])==112 and all(x["equal"]for x in report["comparisons"]),"all original112 comparisons")
        bind_all(a.root,manifest);read(a.root/"INPUTS.json",INPUT_PIN)
        report["observations"]=[report["observations"][k]for k in LABELS];report["actual_episode_order"]=[r["name"]for r in report["episodes"]]
        report["semantic_order_note"]="Original16 labels are listed canonically; independent native episodes retain their actual order. No Owner is injected into a native process. Seven refusals share one actual state only after every prior refusal proves complete identity."
        report["status"]="PASS_ORIGINAL28_CASE_ACTUAL_NATIVE_AND_COMPLETE_OWNER"
    except BaseException:report["status"]="FAIL";report["failure"]=traceback.format_exc()
    finally:
        signal.alarm(0);report["wall_seconds"]=time.monotonic()-began;report["CPU_seconds_parent_plus_reaped_children"]=CPU()-cpu
        report["resource_observed"]=resource_snapshot();report["complete_child_censuses"]=dump(a.output/"COMPLETE_CHILD_CENSUSES.json",CHILD_CENSUSES)
        report["native_executed"]=True if any(r["native_executed"]is True for r in report["episodes"])else None if any(r["native_executed"]is None for r in report["episodes"])else False
        report["frames"]=sum(r.get("frames",0)for r in report["episodes"]);report["complete_Owner_endpoints"]=2*report["frames"];report["comparison_count"]=len(report["comparisons"])
        report["measured_resource_gate"]=report["wall_seconds"]<=120 and report["CPU_seconds_parent_plus_reaped_children"]<=90 and report["resource_observed"]["CPU"]==[90,90]and report["resource_observed"]["AS"]==[2147483648,2147483648]and report["resource_observed"]["nice"]==19 and report["resource_observed"]["children"]==[] and "child_census_error"not in report["resource_observed"]
        if not report["measured_resource_gate"]:report["semantic_status_before_resource_gate"]=report["status"];report["status"]="FAIL_MEASURED_ORIGINAL_RESOURCE_BOUND"
        report["controller"]=pin(Path(__file__).read_bytes());saved=dump(a.output/"REPORT.json",report)
        print(json.dumps(dict(case=a.case,status=report["status"],episodes=len(report["episodes"]),frames=report["frames"],comparisons=report["comparison_count"],CPU_seconds=report["CPU_seconds_parent_plus_reaped_children"],wall_seconds=report["wall_seconds"],report=saved,failure=report.get("failure")),sort_keys=True),flush=True)
    return int(not report["status"].startswith("PASS_"))
if __name__=="__main__":raise SystemExit(main())
