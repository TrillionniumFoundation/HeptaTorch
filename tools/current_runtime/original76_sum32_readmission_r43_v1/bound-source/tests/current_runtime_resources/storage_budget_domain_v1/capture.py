"""Bind original R4/BWD budgets to live pretarget owner and native frames.

The hook is read-only while the native child waits for its next request.
Original limits, commands, snapshots, assertions and recovery remain intact.
"""
import ast,gzip,hashlib,json,lzma,os,re,resource,stat,struct,types
from pathlib import Path
FIELDS=("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns")
SOURCE_LOCK="98779e710bd33c76fc318f211bc6788600a6e45b7e07c26679ac4183f8a1e70c"
ORIGINAL_STATE="7d98289bb7f827d12359839c40b0c2269af6c28e6aee147671b19534972ce77d"
ORIGINAL_OBSERVER="e54509ceba0ef3bf171f5fc1018665dc97e56eeccec0cba1e8c14f9a7ed81501"
ORIGINAL_SOURCE="c436e21c45355891f8423f174a47e7c40fc8e1d6aef9a112043fac8787255d7a"
ORIGINAL_IMAGE="0799496559ffdfb051e34bc7a543db238b81d09c970a5cb4a8235151e0335b74"
CASES={"r4":"result_allocation_oom_recovery","backward":"backward_private_preserve_allocation_oom_recovery"}
SETUPS={"r4":"oom_setup","backward":"allocation_setup"}
REFUSALS={"r4":"114_result_growth_OOM","backward":"backward_private_preserve_growth_OOM"}
QUERIES={"r4":"94 while growth denied","backward":"94 under constrained growth"}
RECOVERIES={"r4":"identical114 succeeds after restoring limit","backward":"identical backward after restoring limit"}
R4_ANCHOR="        c.check('same-capacity query under limit',c.one('94 while growth denied',94,x)['value'],0)\n"
R4_HOOK="        resource7_storage_capture(c, state, c.row['oom_setup'])\n"
BWD_ANCHOR="        c.check('same-capacity control under limit',c.one('94 under constrained growth',94,x)['value'],0)\n"
BWD_HOOK="        resource7_storage_capture(c, state, proof)\n"
def need(ok,message):
    if not ok:raise ValueError("original resource pretarget binding: "+message)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def canonical(value):return json.dumps(value,sort_keys=True,separators=(",",":"),allow_nan=False).encode()
def normalized(value):return json.loads(canonical(value))
def byte_pin(raw):return dict(bytes=len(raw),sha256=sha(raw))

class Files:
    def __init__(self,bind=None):self.watch={};self.bind=bind
    def read(self,path,expected=None,remember=True):
        path=Path(path)
        need(path.is_absolute()and not any(p.is_symlink()for p in(path,*path.parents)),"absolute paths without symbolic links")
        with os.fdopen(os.open(path,os.O_RDONLY|os.O_NOFOLLOW),"rb")as stream:
            before=os.fstat(stream.fileno())
            need(stat.S_ISREG(before.st_mode)and before.st_nlink==1,"ordinary unique file: "+str(path))
            physical={key:str(getattr(before,key))for key in FIELDS};raw=stream.read()
            need(physical=={key:str(getattr(os.fstat(stream.fileno()),key))for key in FIELDS},"descriptor changed during complete read")
        need(physical=={key:str(getattr(path.lstat(),key))for key in FIELDS},"path changed during complete read")
        pin=dict(path=str(path),**byte_pin(raw),mode=stat.S_IMODE(before.st_mode),physical=physical)
        if expected is not None:
            if isinstance(expected,str):need(pin["sha256"]==expected,"whole input SHA: "+str(path))
            else:need(all(pin[key]==value for key,value in expected.items()),"whole input pin: "+str(path))
        if remember:
            need(str(path)not in self.watch or self.watch[str(path)]==pin,"previously read bytes or nine physical fields changed")
            self.watch[str(path)]=pin
            if self.bind is not None:need(self.bind(path,pin["sha256"])==raw,"independent admission binding")
        return raw,pin
    def put(self,path,raw):
        path=Path(path);path.parent.mkdir(parents=True,exist_ok=True)
        need(not any(p.is_symlink()for p in(path,*path.parents)),"no output symbolic links")
        with path.open("xb")as stream:
            need(stream.write(raw)==len(raw),"complete write");stream.flush();os.fsync(stream.fileno())
        back,pin=self.read(path);need(back==raw,"complete saved artifact readback");return pin
    def document(self,path,value):return self.put(path,canonical(value)+b"\n")
    def unchanged(self):
        for path,pin in list(self.watch.items()):self.read(path,pin)

def load_module(raw,path,name):
    result=types.ModuleType(name);result.__file__=str(path)
    exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),result.__dict__);return result
def hia_functions(raw):
    matches=list(re.finditer(rb"^fn ([A-Za-z_][A-Za-z0-9_]*)\(.*?^end\n",raw,re.M|re.S))
    result={match[1].decode():match[0]for match in matches}
    need(len(result)==len(matches),"unique complete HIA functions");return result
def source_proof(root,actual,files):
    root=Path(root);raw,lock_pin=files.read(root/"INPUTS.json",SOURCE_LOCK);lock=json.loads(raw)
    need(lock["schema"]=="heptatorch.original-resource-storage-growth-inputs.v1"
         and len(lock["files"])==21 and lock["native_executed"]is False,"complete frozen source-only bridge")
    inputs={}
    for relative,pin in lock["files"].items():
        name=Path(relative);need(not name.is_absolute()and ".."not in name.parts,"bounded source input path")
        inputs[relative]=files.read(root/name,pin)[0]
    extension=load_module(inputs["guard.py"],root/"guard.py","resource_storage_guard")
    guard=extension.derive(inputs["bounded_guard.py"],root/"bounded_guard.py")
    capacity=load_module(inputs["capacity_growth_domain.py"],root/"capacity_growth_domain.py","resource_storage_capacity")
    historical={"storage_capacity":inputs["historical/storage_capacity.hepta"]};selected={}
    for name,pin in capacity.PINS.items():
        need(name in actual and byte_pin(actual[name])==pin
             and actual[name]==inputs["actual/"+name+".hepta"],"complete actual current source function: "+name)
        selected[name]=actual[name]
    proof=capacity.prove(selected,historical,guard,None)
    need(proof["status"]=="PASS_COMPLETE_R4_BWD_STORAGE_GROWTH_DOMAIN","complete actual source budget proof")
    for relative in("original/r4-obligations.json","original/bwd-obligations.json"):
        obligations=json.loads(inputs[relative])
        need(obligations["functions"]["storage_capacity"]==sha(historical["storage_capacity"]),"unchanged original storage_capacity obligation")
    need(json.loads(inputs["original/bwd-obligations.json"])["functions"]["so_extent_allocate"]
         ==sha(selected["so_extent_allocate"]),"complete original first-fit allocator")
    return capacity,normalized(dict(source_proof=proof,guard_inverse=guard.complete_source_inverse,
        source_lock=lock_pin,actual_functions={name:byte_pin(raw)for name,raw in selected.items()}))

def framed(raw,magic):
    at=0;bodies=[]
    while at<len(raw):
        need(at+16<=len(raw)and raw[at:at+8]==magic,"complete native frame header")
        size=struct.unpack_from("<Q",raw,at+8)[0]
        need(32<=size<=1<<20 and at+16+size<=len(raw),"complete bounded native frame body")
        bodies.append(raw[at+16:at+16+size]);at+=16+size
    need(at==len(raw),"complete native frame inventory");return bodies
def commands(packet):
    need(len(packet)>=32 and packet[:8]==b"HTORCH03","original v3 request")
    count,size,reserved=struct.unpack_from("<3Q",packet,8)
    need(size==len(packet)and reserved==0 and 0<count<=16383
         and 32+64*count<=size,"complete request record inventory")
    return[list(struct.unpack_from("<8Q",packet,32+64*index))for index in range(count)]
def response(packet):
    need(len(packet)>=32,"complete response header")
    magic,version,count,status=struct.unpack_from("<8s3Q",packet)
    need(magic==b"HTORSP03"and version==3,"original v3 response")
    if status:
        need(count==0 and len(packet)==32,"complete failure response without records");return status,[]
    at=32;records=[]
    for _ in range(count):
        need(at+32<=len(packet),"complete successful record header")
        opcode,error,value,size=struct.unpack_from("<4Q",packet,at);at+=32
        need(error==0 and at+size<=len(packet),"complete successful record payload")
        records.append((opcode,value,packet[at:at+size]));at+=size
    need(at==len(packet),"complete response record inventory");return 0,records
def padded(words):
    need(1<=len(words)<=8,"one bounded command");return list(words)+[0]*(8-len(words))
def vm_size(raw):
    rows=re.findall(rb"^VmSize:\s+([0-9]+)\s+kB\s*$",raw,re.M)
    need(len(rows)==1,"one actual native VmSize");return int(rows[0])*1024
def limits(raw):
    rows=re.findall(rb"^Max address space\s+(\S+)\s+(\S+)\s+bytes\s*$",raw,re.M)
    need(len(rows)==1,"one actual address-space limit")
    return[resource.RLIM_INFINITY if word==b"unlimited"else int(word)for word in rows[0]]
def leaf(name):
    need(isinstance(name,str)and Path(name).name==name and name not in("",".",".."),"original artifact basename");return name
def original_owner(directory,reference,files):
    compressed,pin=files.read(Path(directory)/leaf(reference["path"]),reference["archive_sha256"])
    need(reference["path"]==reference["sha256"]+".owner.xz"
         and 0<=reference["bytes"]<=64<<20,"complete original owner reference")
    decoder=lzma.LZMADecompressor();raw=decoder.decompress(compressed,max_length=reference["bytes"]+1)
    need(decoder.eof and not decoder.unused_data and byte_pin(raw)==
         {key:reference[key]for key in("bytes","sha256")},"complete original raw owner")
    return raw,pin
def original_snapshot(directory,item,observer,files):
    raw,owner_pin=original_owner(directory,item["owner"],files)
    packed,snapshot_pin=files.read(Path(directory)/leaf(item["snapshot_file"]))
    encoded=gzip.decompress(packed)
    need(len(encoded)<=32*len(raw)+65536 and sha(encoded)==item["snapshot_sha256"],"complete original committed snapshot")
    snapshot=json.loads(encoded);actual=observer.decode_owner(raw,snapshot["pointer"]);observer.verify_snapshot(actual)
    need(canonical(actual)==encoded,"complete unchanged original decoder and all owner equations")
    return raw,snapshot,dict(owner_archive=owner_pin,snapshot_archive=snapshot_pin,snapshot=byte_pin(encoded))

def derive_original(proof,adaptation,filename,original_sha,replacements,files):
    candidates=[row for row in proof["edits"]if row["derived_path"]==filename]
    need(len(candidates)==1,"one original helper derivation: "+filename);ledger=candidates[0]
    before=files.read(Path(ledger["original_path"]),original_sha)[0]
    after=files.read(Path(adaptation)/filename,ledger["derived_sha256"])[0]
    need(sha(before)==ledger["original_sha256"],"complete original helper identity");expected=before
    for old,new in replacements:
        old,new=old.encode(),new.encode();count=expected.count(old)
        need(count>0,"present original literal identity");expected=expected.replace(old,new)
    need(expected==after,"only exact original literal identities derived");inverse=after
    for entry in reversed(ledger["edits"]):
        old,new=bytes.fromhex(entry["before_hex"]),bytes.fromhex(entry["after_hex"])
        need(inverse.count(new)==entry["count"],"whole helper inverse cardinality");inverse=inverse.replace(new,old,entry["count"])
    need(inverse==before,"whole helper inverse")
    return load_module(after,Path(adaptation)/filename,"storage_independent_"+filename[:-3])
def verify_hook(proof,adaptation,suite,source_root,files):
    name="resource7_r4_driver.py"if suite=="r4"else"resource7_backward_driver.py"
    function="result_allocation_oom_recovery"if suite=="r4"else"run_case"
    original_name="original/r4-driver.py"if suite=="r4"else"original/bwd-driver.py"
    original=files.read(Path(source_root)/original_name)[0]
    rows=[row for row in proof["edits"]if row["derived_path"]==name];need(len(rows)==1,"one original recipe derivation");row=rows[0]
    actual=files.read(Path(adaptation)/name,row["derived_sha256"])[0]
    need(files.read(Path(row["original_path"]),row["original_sha256"])[0]==original,"whole original recipe frozen bytes")
    def body(raw):
        text=raw.decode();entries=[node for node in ast.parse(text).body if isinstance(node,ast.FunctionDef)and node.name==function]
        need(len(entries)==1,"one complete original recipe function");return ast.get_source_segment(text,entries[0])
    before,after=body(original),body(actual)
    anchor,hook=(R4_ANCHOR,R4_HOOK)if suite=="r4"else(BWD_ANCHOR,BWD_HOOK)
    insertion=anchor+hook
    need(before.count(anchor)==1 and after==before.replace(anchor,insertion,1),
         "complete original recipe differs only by one read-only capture call")
    return dict(original_sha256=sha(original),derived_sha256=sha(actual),function=function,
                complete_original_recipe_inverse=True,thresholds_and_assertions_unchanged=True)

def replay(actual_root,events,suite,observer,State,capacity,files,source,image):
    raw,actual_pin=files.read(Path(actual_root)/"report.json");actual=json.loads(raw)
    need(suite in CASES,"fixed original resource suite")
    if actual["status"]=="PREPARED_NOT_RUN":
        need(actual["native_executed"]is False and actual["cases"]==[]and events==[],"prepare-only execution earns no native credit")
        return dict(status="PREPARED_NOT_RUN",native_executed=False,captures=0,source_sha256=source,native_sha256=image,original_report=actual_pin)
    need(actual["status"]=="PASS"and actual["native_executed"]is True
         and actual["source_sha256"]==source and actual["native_sha256"]==image,"same actual original native report")
    cases=[case for case in actual["cases"]if case["name"]==CASES[suite]]
    need(len(cases)==len(events)==1,"one original target allocation per selected suite");case=cases[0]
    need(case["status"]=="PASS"and case["EOF_exit_code"]==0
         and case["original_limit_restored"]is True,"original refusal, restoration and exit succeeded")
    directory=Path(actual_root)/CASES[suite]
    event_raw,event_pin=files.read(Path(events[0]["path"]),events[0]);event=json.loads(event_raw)
    need(case["storage_budget_capture"]==dict(file=event_pin["path"],bytes=event_pin["bytes"],sha256=event_pin["sha256"]),
         "original case binds the complete capture receipt")
    need(event["schema"]=="heptatorch.resource7.pretarget-capture.v1"and event["suite"]==suite
         and event["case"]==CASES[suite]and event["source_sha256"]==source
         and event["native_sha256"]==image and event["read_only_capture"]is True
         and event["original_snapshot_added"]is False and event["native_command_sent"]is False
         and event["original_capacity_query_completed"]is True,
         "exact read-only pretarget capture domain")
    ordinal=event["snapshot_ordinal"]
    need(type(ordinal)is int and 0<=ordinal<len(case["snapshots"])-1,"original pretarget snapshot ordinal")
    need(case["snapshots"][ordinal]["label"]==QUERIES[suite],"capture follows the original successful capacity query")
    owner,snapshot,original_pin=original_snapshot(directory,case["snapshots"][ordinal],observer,files)
    need(original_pin==event["original_snapshot"]and byte_pin(owner)==event["owner"]
         and snapshot["pointer"]==event["owner_control"]["pointer"]
         and snapshot["length"]==event["owner_control"]["length"]==len(owner)
         and event["owner_control"]["live"]==1,"complete captured physical owner and pointer")
    state=State(owner);setup=event["setup"];actual_setup=case[SETUPS[suite]]
    need(actual_setup==setup,"unchanged complete original post-query allocation setup")
    budget=normalized(capacity.actual_budget_state(state,suite,setup))
    need(budget==event["budget"],"independent complete original allocation-budget replay")
    rng=state.rng(event["generator"]);need(len(rng)==5056 and byte_pin(rng)==event["rng"],"entire original Generator state")
    request_raw,request_pin=files.read(directory/"transport/requests.frames.bin")
    response_raw,response_pin=files.read(directory/"transport/responses.frames.bin")
    request_prefix=files.read(Path(event["request_prefix"]["path"]),event["request_prefix"])[0]
    response_prefix=files.read(Path(event["response_prefix"]["path"]),event["response_prefix"])[0]
    need(request_raw.startswith(request_prefix)and response_raw.startswith(response_prefix),
         "complete final native streams retain the exact captured prefixes")
    requests,responses=framed(request_raw,b"HTOWNR01"),framed(response_raw,b"HTOWNS01");frame=event["frames"]
    need(type(frame)is int and frame>0 and len(framed(request_prefix,b"HTOWNR01"))==
         len(framed(response_prefix,b"HTOWNS01"))==frame and len(requests)==len(responses),
         "complete captured and final frame denominators")
    ledger_raw,ledger_pin=files.read(directory/"transport/transport.json");ledger=json.loads(ledger_raw)
    need(ledger["pid"]==event["pid"]and ledger["executable_sha256"]==image
         and ledger["exit_code"]==0 and ledger["frames"]==len(requests)==case["frames_before_EOF"]
         and len(ledger["rows"])==len(requests)and ledger["responses_before_stdin_eof"]is True
         and ledger["rows"][:frame]==event["transport_rows"],"original child and complete native transport ledger")
    for index,row in enumerate(ledger["rows"]):
        need(row==dict(frame=index+1,pid=event["pid"],response_bytes=len(responses[index]),stdin_open=True),
             "exact original frame row and response size")
        commands(requests[index]);response(responses[index])
    if suite=="r4":
        query=padded([94,state.node(setup["source_node"])[24]])
        target=padded([114,query[1],0x3ff0000000000000])
    else:
        query=padded([94,state.node(setup["leaf_node"])[24]])
        target=padded([58,state.node(setup["output_node"])[24],state.node(setup["seed_node"])[24],1])
        need(case["exact_backward_command"]==target[:4],"identical original backward command")
    need(frame+1<=len(requests)and len(requests[frame-1])==len(requests[frame])==96
         and commands(requests[frame-1])==[query]and commands(requests[frame])==[target],
         "last captured same-capacity query then immediate original first-growth target")
    query_status,query_records=response(responses[frame-1])
    need(query_status==0 and len(query_records)==1 and query_records[0][:2]==(94,0),
         "original query succeeds under the actual limit")
    need(response(responses[frame])==(3,[]),"original exact target native allocation refusal")
    item=case["snapshots"][ordinal+1];after,current_snapshot,_=original_snapshot(directory,item,observer,files)
    need(item["label"]==REFUSALS[suite]and after==owner and current_snapshot["pointer"]==snapshot["pointer"],
         "whole physical owner and pointer unchanged through failed target")
    failures=[row for row in case["events"]if row["name"]==REFUSALS[suite]]
    need(len(failures)==1 and failures[0]["status"]==failures[0]["expected"]==3,"one exact original refusal event")
    need(original_owner(directory,failures[0]["before"],files)[0]==
         original_owner(directory,failures[0]["after"],files)[0]==owner,
         "independent whole-owner rollback before and after native refusal")
    maps_before=files.read(directory/(REFUSALS[suite]+".maps-before"))[0]
    maps_after=files.read(directory/(REFUSALS[suite]+".maps-after"))[0]
    captured_maps=files.read(Path(event["maps"]["path"]),event["maps"])[0]
    need(maps_before==maps_after==captured_maps,"complete original mappings unchanged through refusal")
    status_before=files.read(directory/"before-limit.status")[0]
    captured_status=files.read(Path(event["status"]["path"]),event["status"])[0]
    captured_limits=files.read(Path(event["limits"]["path"]),event["limits"])[0]
    limited=files.read(directory/"limited.limits")[0];original_limit=actual_setup["original_limit"]
    expected_soft=vm_size(status_before)+budget["original_transaction_headroom"]
    soft_key="soft_limit"if suite=="r4"else"temporary_soft_limit"
    need(vm_size(status_before)==vm_size(captured_status)==actual_setup["current_vm"]
         and original_limit==event["original_limit"]
         and actual_setup[soft_key]==expected_soft
         and limits(captured_limits)==event["temporary_limit"]==limits(limited)==[expected_soft,original_limit[1]],
         "unchanged original OS limit, VmSize and transaction headroom")
    recovery_frames=[index for index in range(frame+1,len(requests))
                     if len(requests[index])==96 and commands(requests[index])==[target]]
    need(len(recovery_frames)==1,"one later identical native target recovery");recovery=recovery_frames[0]
    recovery_status,records=response(responses[recovery])
    need(recovery_status==0 and len(records)==1 and records[0][0]==target[0],"original identical native target succeeds")
    if suite=="backward":
        need(records[0][1]==0 and len(records[0][2])==32
             and struct.unpack("<4Q",records[0][2])[0]==0
             and case["recovery_diagnostics"]==list(struct.unpack("<4Q",records[0][2])),
             "complete original backward recovery diagnostics")
    recoveries=[item for item in case["snapshots"]if item["label"]==RECOVERIES[suite]]
    need(len(recoveries)==1,"one original committed recovery snapshot")
    recovered,recovered_snapshot,recovered_pin=original_snapshot(directory,recoveries[0],observer,files)
    need(State(recovered).pool>state.pool,"original successful recovery grew actual pool")
    return normalized(dict(status="PASS_ORIGINAL_STORAGE_PRETARGET_AND_RECOVERY",native_executed=True,
        captures=1,suite=suite,source_sha256=source,native_sha256=image,original_report=actual_pin,
        capture=event_pin,original_snapshot=original_pin,budget=budget,complete_rng=byte_pin(rng),
        child_pid=event["pid"],pretarget_frames=frame,refusal_frame=frame+1,recovery_frame=recovery+1,
        request_stream=request_pin,response_stream=response_pin,transport_ledger=ledger_pin,
        recovery_snapshot=recovered_pin,original_limit_restored=True,
        original_numeric_thresholds_unchanged=True,original_recipe_assertions_unchanged=True,
        complete_owner_pointer_maps_rollback=True,full_pytorch_rewrite_complete=False))

class Monitor:
    def __init__(self,source_root,output,suite,bind,decode,verify,State,actual,source,image):
        need(suite in CASES,"fixed capture suite")
        self.root,self.output,self.suite=Path(source_root),Path(output),suite
        self.source,self.image,self.State=source,image,State
        self.observer=types.SimpleNamespace(decode_owner=decode,verify_snapshot=verify)
        self.files,self.events=Files(bind),[]
        self.files.read(Path(__file__).resolve())
        self.capacity,self.proof=source_proof(self.root,actual,self.files)
        self.proof_pin=self.files.document(self.output/"storage-budget/source-proof.json",self.proof)
    def capture(self,case,state,setup):
        need(case.row["name"]==CASES[self.suite]and self.events==[],"one capture in the original target recipe")
        before=case.s.owner()
        need(before["bytes"]==state.raw and before["live"]==1 and before["length"]==len(state.raw),
             "passed original State equals complete actual live owner")
        frame,rows=case.s.frames,normalized(case.s.rows)
        need(frame>0 and len(rows)==frame and case.s.binary_sha256==self.image,"actual native image and live frame count")
        original=case.row["snapshots"][-1]
        raw,snapshot,snapshot_pin=original_snapshot(case.out,original,self.observer,self.files)
        need(raw==before["bytes"]and snapshot["pointer"]==before["pointer"],
             "last original committed snapshot is the exact live pretarget owner")
        request,_=self.files.read(case.out/"transport/requests.frames.bin",remember=False)
        response_bytes,_=self.files.read(case.out/"transport/responses.frames.bin",remember=False)
        need(len(framed(request,b"HTOWNR01"))==len(framed(response_bytes,b"HTOWNS01"))==frame,
             "complete flushed original frame prefixes")
        current_limit=list(resource.prlimit(case.s.pid,resource.RLIMIT_AS));proc=Path("/proc")/str(case.s.pid)
        status,limit_bytes,maps=(proc/"status").read_bytes(),(proc/"limits").read_bytes(),(proc/"maps").read_bytes()
        need(limits(limit_bytes)==current_limit,"live original OS limit")
        budget=normalized(self.capacity.actual_budget_state(state,self.suite,setup))
        soft_key="soft_limit"if self.suite=="r4"else"temporary_soft_limit"
        need(current_limit==[setup[soft_key],setup["original_limit"][1]]
             and vm_size(status)==setup["current_vm"]
             and case.row["snapshots"][-1]["label"]==QUERIES[self.suite],
             "actual original capacity query completed under the exact original allocation limit")
        rng=state.rng(case.gen);need(len(rng)==5056,"complete actual Generator state")
        base=self.output/"storage-budget"
        event=dict(schema="heptatorch.resource7.pretarget-capture.v1",suite=self.suite,
            case=CASES[self.suite],source_sha256=self.source,native_sha256=self.image,
            pid=case.s.pid,frames=frame,transport_rows=rows,snapshot_ordinal=len(case.row["snapshots"])-1,
            original_snapshot=snapshot_pin,owner=byte_pin(raw),
            owner_control={key:value for key,value in before.items()if key!="bytes"},
            setup=normalized(setup),budget=budget,generator=case.gen,rng=byte_pin(rng),
            original_limit=normalized(setup["original_limit"]),temporary_limit=current_limit,
            request_prefix=self.files.put(base/"requests.before-target.bin",request),
            response_prefix=self.files.put(base/"responses.before-target.bin",response_bytes),
            status=self.files.put(base/"native.before-target.status",status),
            limits=self.files.put(base/"native.before-target.limits",limit_bytes),
            maps=self.files.put(base/"native.before-target.maps",maps),
            read_only_capture=True,original_snapshot_added=False,native_command_sent=False,original_capacity_query_completed=True)
        need(case.s.owner()==before and case.s.frames==frame and normalized(case.s.rows)==rows
             and len(case.row["snapshots"])-1==event["snapshot_ordinal"]
             and self.files.read(case.out/"transport/requests.frames.bin",remember=False)[0]==request
             and self.files.read(case.out/"transport/responses.frames.bin",remember=False)[0]==response_bytes
             and list(resource.prlimit(case.s.pid,resource.RLIMIT_AS))==current_limit
             and(proc/"maps").read_bytes()==maps,"capture changed no owner, frame, snapshot, limit or mapping")
        receipt=self.files.document(base/"capture.json",event);self.events.append(receipt)
        case.row["storage_budget_capture"]=dict(file=receipt["path"],bytes=receipt["bytes"],sha256=receipt["sha256"])
    def finish(self,actual_root):
        result=replay(actual_root,self.events,self.suite,self.observer,self.State,self.capacity,self.files,self.source,self.image)
        replay_pin=self.files.document(self.output/"storage-budget/replay.json",result);self.files.unchanged()
        receipt=self.files.document(self.output/"storage-budget/report.json",
            dict(schema="heptatorch.resource7.storage-budget-binding.v1",suite=self.suite,
                 status=result["status"],native_executed=result["native_executed"],captures=result["captures"],
                 source_sha256=self.source,native_sha256=self.image,source_proof=self.proof_pin,
                 events=self.events,replay=replay_pin,all_bound_bytes_and_nine_physical_fields_unchanged=True,
                 original_recipe_assertions_unchanged=True,full_pytorch_rewrite_complete=False))
        return dict(status=result["status"],native_executed=result["native_executed"],captures=result["captures"],report=receipt)
def install(source_root,output,suite,bind,decode,verify,State,actual,source,image):
    return Monitor(source_root,output,suite,bind,decode,verify,State,actual,source,image)
def qualify(actual_root,adaptation,proof,bind,source_root,actual_source):
    files=Files(bind);files.read(Path(__file__).resolve())
    raw,pin=files.read(Path(proof["storage_budget_domain"]["report"]["path"]),proof["storage_budget_domain"]["report"])
    receipt=json.loads(raw);source,image,suite=receipt["source_sha256"],receipt["native_sha256"],receipt["suite"]
    need(source==proof["source_sha256"]and image==proof["native_sha256"]
         and receipt["all_bound_bytes_and_nine_physical_fields_unchanged"]is True,"same source, native and physical read receipts")
    source_raw=files.read(Path(actual_source),source)[0]
    capacity,actual_proof=source_proof(source_root,hia_functions(source_raw),files)
    saved_proof=json.loads(files.read(Path(receipt["source_proof"]["path"]),receipt["source_proof"])[0])
    need(actual_proof==saved_proof,"independent complete actual source proof")
    State=derive_original(proof,adaptation,"owner_state.py",ORIGINAL_STATE,
        [("HTVSHP02","HTSINT02"),("HTOVSHP2","HTOSIN02")],files).State
    observer=derive_original(proof,adaptation,"owner_view05.py",ORIGINAL_OBSERVER,
        [(ORIGINAL_SOURCE,source),(ORIGINAL_IMAGE,image),("wrapped-scalar07b-658","current800-resource7-"+suite),
         ("HTVSHP02","HTSINT02"),("HTOVSHP2","HTOSIN02")],files)
    hook=verify_hook(proof,adaptation,suite,source_root,files)
    result=replay(actual_root,receipt["events"],suite,observer,State,capacity,files,source,image)
    expected=json.loads(files.read(Path(receipt["replay"]["path"]),receipt["replay"])[0])
    need(result==expected and result["status"]==receipt["status"]==proof["storage_budget_domain"]["status"],
         "independent exact native pretarget replay")
    files.unchanged()
    return dict(status=result["status"],native_executed=result["native_executed"],captures=result["captures"],
                report=pin,source_proof=receipt["source_proof"],complete_original_recipe=hook,
                complete_source_and_physical_budget_replayed=True,original_rollback_limit_recovery_verified=True,
                all_bound_bytes_and_nine_physical_fields_unchanged=True)
