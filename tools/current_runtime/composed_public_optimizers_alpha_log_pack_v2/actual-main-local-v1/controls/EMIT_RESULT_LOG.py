#!/usr/bin/env python3
"""Emit only complete newly observed allowlisted result bytes into the job log."""
import argparse,base64,hashlib,json,os,re,resource,signal,stat,sys,time,zlib
from pathlib import Path
PREFIX="tools/current_runtime/composed_public_optimizers_alpha_ci_v1"
CAP=8388608
CHUNK=24576
ENCODED_STDOUT_CAP=16777216 # bound on the existing base64/JSON framing, not a larger decoded payload allowance
TRANSCRIPT=[]
TRANSCRIPT_BYTES=0
PACK_STARTED=False
ALLOWLIST=(
 "control-preflight/REPORT.json",
 "control-preflight/COMPLETE_TRANSFORM_TEMPLATE_REVIEW.json",
 "preflight-process/REQUEST.json",
 "preflight-process/TERMINAL.json",
 "preflight-process/stdout",
 "preflight-process/stderr",
 "parent-restore-process/REQUEST.json",
 "parent-restore-process/TERMINAL.json",
 "parent-restore-process/stdout",
 "parent-restore-process/stderr",
 "alpha-restore-process/REQUEST.json",
 "alpha-restore-process/TERMINAL.json",
 "alpha-restore-process/stdout",
 "alpha-restore-process/stderr",
 "v6-restore-process/REQUEST.json",
 "v6-restore-process/TERMINAL.json",
 "v6-restore-process/stdout",
 "v6-restore-process/stderr",
 "source-process/REQUEST.json",
 "source-process/TERMINAL.json",
 "source-process/stdout",
 "source-process/stderr",
 "prepare-native-process/REQUEST.json",
 "prepare-native-process/TERMINAL.json",
 "prepare-native-process/stdout",
 "prepare-native-process/stderr",
 "prepare-machine-process/REQUEST.json",
 "prepare-machine-process/TERMINAL.json",
 "prepare-machine-process/stdout",
 "prepare-machine-process/stderr",
 "final-process/REQUEST.json",
 "final-process/TERMINAL.json",
 "final-process/stdout",
 "final-process/stderr",
 "parent-source/RESTORE_REPORT.json",
 "alpha-source/RESTORE_REPORT.json",
 "v6-restore/REPORT.json",
 "native/REQUEST.json",
 "native/EXECUTION_STARTED.json",
 "native/CGROUP_BEFORE.json",
 "native/CGROUP_AFTER.json",
 "native/CI_STAGE_REPORT.json",
 "launch-log/native.stdout",
 "launch-log/native.stderr",
 "launch-log/native.exit-code",
 "native-controls/PREPARE_REPORT.json",
 "machine/REQUEST.json",
 "machine/EXECUTION_STARTED.json",
 "machine/CGROUP_BEFORE.json",
 "machine/CGROUP_AFTER.json",
 "machine/CI_STAGE_REPORT.json",
 "launch-log/machine.stdout",
 "launch-log/machine.stderr",
 "launch-log/machine.exit-code",
 "machine-controls/PREPARE_REPORT.json",
 "native/result/REPORT.json",
 "native/result/builder.stdout",
 "native/result/builder.stderr",
 "native/result/cold/build.json",
 "machine-controls/COMPLETE_IMPORTED_CALL_CENSUS.json",
 "machine-controls/result/REPORT.json",
 "machine-controls/result/HANDOFF.json",
 "machine-controls/result/ACTUAL_LOCAL65_ROLE_ADAPTER.json",
 "machine-controls/result/COMPLETE_CURRENT_IMAGE_STARTUP_STACK.json",
 "machine-controls/result/COMPLETE64_MACHINE_STACK_PROOF.json.zlib",
 "final/REPORT.json",
)
def need(v,m):
    if not v:raise ValueError(m)
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def pin(b):return{"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest(),"git_blob_sha":hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()}
def parse(b):
    def pairs(xs):
        d={}
        for k,v in xs:need(k not in d,"duplicate JSON key");d[k]=v
        return d
    def bad(v):raise ValueError("nonfinite JSON")
    return json.loads(b,object_pairs_hook=pairs,parse_constant=bad)
def identity(s):return(s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns)
def whole(p,limit):
    before=p.lstat()
    need(stat.S_ISREG(before.st_mode) and not p.is_symlink(),"ordinary allowlisted file")
    need(0<=before.st_size<=limit,"explicit decoded-byte cap before allocation")
    fd=os.open(p,os.O_RDONLY|os.O_CLOEXEC|os.O_NOFOLLOW)
    with os.fdopen(fd,"rb")as f:
        need(identity(os.fstat(f.fileno()))==identity(before),"same opened physical file")
        b=f.read(before.st_size+1)
        need(len(b)==before.st_size and f.read(1)==b"","whole exact file and EOF")
        need(identity(os.fstat(f.fileno()))==identity(before),"opened file stable through EOF")
    need(identity(p.lstat())==identity(before),"same physical file after EOF")
    return b,identity(before)
def destination(root,name):
    parts=name.split("/")
    need(name in ALLOWLIST and all(x not in("","..",".")for x in parts),"literal allowlisted path only")
    parent=root
    for x in parts[:-1]:
        parent=parent/x
        try:s=parent.lstat()
        except FileNotFoundError:return None
        need(stat.S_ISDIR(s.st_mode)and not parent.is_symlink(),"ordinary allowlisted parent")
    p=parent/parts[-1]
    try:p.lstat()
    except FileNotFoundError:return None
    return p
def create(p,b):
    p.parent.mkdir(parents=True,exist_ok=True)
    with p.open("xb")as f:need(f.write(b)==len(b),"whole create-only result");f.flush();os.fsync(f.fileno())
    q,_=whole(p,len(b));need(q==b,"complete result readback")
def record(kind,body):
    global TRANSCRIPT_BYTES
    raw=("HEPTATORCH_COMPOSED_ALPHA_FULL65_TRANSPORT_V1 "+json.dumps({"record":kind,**body},sort_keys=True,separators=(",",":"),allow_nan=False)+"\n").encode("utf-8")
    need(TRANSCRIPT_BYTES+len(raw)<=ENCODED_STDOUT_CAP,"bounded encoded transcript before append")
    TRANSCRIPT.append(raw);TRANSCRIPT_BYTES+=len(raw)
def file_records(name,b):
    h=pin(b);count=(len(b)+CHUNK-1)//CHUNK
    record("FILE_BEGIN",{"path":name,**h,"chunk_count":count,"chunk_bytes":CHUNK})
    for sequence,offset in enumerate(range(0,len(b),CHUNK)):
        part=b[offset:offset+CHUNK]
        record("FILE_CHUNK",{"path":name,"sequence":sequence,"offset":offset,**pin(part),"base64":base64.b64encode(part).decode("ascii")})
    record("FILE_END",{"path":name,**h,"chunk_count":count,"EOF":True})
def pack_record(kind,body):
    print("HEPTATORCH_COMPOSED_ALPHA_FULL65_PACK_V2 "+json.dumps({"record":kind,**body},sort_keys=True,separators=(",",":"),allow_nan=False),flush=True)
def flush_pack(c0,start):
    global PACK_STARTED
    need(not PACK_STARTED,"one pack emission attempt")
    PACK_STARTED=True
    raw=b"".join(TRANSCRIPT)
    need(len(raw)==TRANSCRIPT_BYTES and 0<len(raw)<=ENCODED_STDOUT_CAP,"whole bounded original encoded stdout")
    packed=zlib.compress(raw,6)
    need(len(packed)<=ENCODED_STDOUT_CAP+65536,"bounded zlib transport")
    decoder=zlib.decompressobj();restored=decoder.decompress(packed,len(raw)+1)
    need(decoder.eof and not decoder.unused_data and not decoder.unconsumed_tail and restored==raw,"whole zlib reverse, exact EOF and no tail")
    raw_pin,packed_pin=pin(raw),pin(packed)
    count=(len(packed)+CHUNK-1)//CHUNK
    common={"schema":"heptatorch.composed-alpha.exact-stdout-zlib-pack.v2","encoding":"zlib+base64","raw_stdout":raw_pin,"compressed":packed_pin,"chunk_bytes":CHUNK,"chunk_count":count,"encoded_stdout_cap":ENCODED_STDOUT_CAP,"decoded_original_cap":CAP}
    pack_record("PACK_BEGIN",common)
    for sequence,offset in enumerate(range(0,len(packed),CHUNK)):
        block=packed[offset:offset+CHUNK]
        pack_record("PACK_CHUNK",{"sequence":sequence,"offset":offset,**pin(block),"base64":base64.b64encode(block).decode("ascii")})
    c2=resource.getrusage(resource.RUSAGE_SELF)
    cpu=(c2.ru_utime-c0.ru_utime)+(c2.ru_stime-c0.ru_stime);wall=time.monotonic()-start
    need(cpu<=30 and wall<=45,"original total emitter budget includes compression and complete output")
    pack_record("PACK_END",{**common,"whole_inner_stdout_roundtrip":True,"CPU_seconds":cpu,"wall_seconds":wall,"transport_complete":True})
def main():
    ap=argparse.ArgumentParser(allow_abbrev=False)
    for n in("repo","root"):ap.add_argument("--"+n,type=Path,required=True)
    ap.add_argument("--manifest-bytes",type=int,required=True);ap.add_argument("--manifest-sha256",required=True)
    ap.add_argument("--head",required=True);ap.add_argument("--run-id",required=True);ap.add_argument("--attempt",required=True)
    a=ap.parse_args();start=time.monotonic();c0=resource.getrusage(resource.RUSAGE_SELF)
    root=Path(os.path.abspath(a.root));repo=Path(os.path.abspath(a.repo));out=root/"log-transport"
    try:
        need(re.fullmatch(r"[0-9a-f]{40}",a.head)and re.fullmatch(r"[0-9]+",a.run_id)and a.attempt=="1","exact first-push identity")
        need(resource.getrlimit(resource.RLIMIT_CPU)==(30,30)and resource.getrlimit(resource.RLIMIT_AS)==(268435456,268435456)and os.getpriority(os.PRIO_PROCESS,0)==19,"independent bounded transport30CPU45wall256MiB nice19")
        signal.signal(signal.SIGALRM,lambda *_:(_ for _ in()).throw(TimeoutError("transport45wall")));signal.alarm(45)
        need(root.is_dir()and not root.is_symlink(),"existing ordinary isolated result root")
        manifest,mp=whole(repo/PREFIX/"CHECKOUT_INPUTS.json",262144)
        need(len(manifest)==a.manifest_bytes and pin(manifest)["sha256"]==a.manifest_sha256,"complete fixed checkout manifest")
        m=parse(manifest);own=[x for x in m["files"]if x["path"]==PREFIX+"/EMIT_RESULT_LOG.py"]
        need(len(own)==1,"one exact transport controller role")
        source,sp=whole(Path(__file__),65536);h=pin(source)
        need(all(h[k]==own[0][k]for k in("bytes","sha256","git_blob_sha")),"complete current transport controller")
        need(len(ALLOWLIST)==66 and len(set(ALLOWLIST))==66,"complete literal66 role census")
        captured=[];missing=[];total=0
        for name in ALLOWLIST:
            p=destination(root,name)
            if p is None:missing.append(name);continue
            b,physical=whole(p,CAP-total);total+=len(b)
            captured.append((name,b,physical))
        need(total<=CAP,"all decoded original bytes within8MiB")
        for name,b,physical in captured:
            p=destination(root,name);need(p is not None,"captured original still present")
            now,after=whole(p,len(b));need(now==b and after==physical,"whole pre-emission original binding")
        c1=resource.getrusage(resource.RUSAGE_SELF)
        cpu=(c1.ru_utime-c0.ru_utime)+(c1.ru_stime-c0.ru_stime)
        census={"schema":"heptatorch.composed-alpha.full65-ci.allowlisted-original-log-transport.v1","status":"PASS_EXACT_PRESENT_ORIGINAL_BYTES","head":a.head,"run_id":a.run_id,"attempt":1,"controller":h,"checkout_manifest":pin(manifest),"allowlist":list(ALLOWLIST),"present_count":len(captured),"missing":missing,"decoded_original_bytes":total,"decoded_original_cap":CAP,"chunk_bytes":CHUNK,"files":[{"path":n,**pin(b),"physical_decimal_strings":[str(x)for x in physical]}for n,b,physical in captured],"limits":{"CPU_seconds":30,"wall_seconds":45,"RLIMIT_AS_bytes":268435456,"nice":19},"CPU_seconds_before_emission":cpu,"wall_seconds_before_emission":time.monotonic()-start,"all_source_capsule_and_environment_reads_excluded_from_output":True,"missing_roles_are_not_success":True,"native_reexecuted":False,"stage_qualification_inherited":False}
        census_bytes=enc(census)
        need(len(census_bytes)<=65536 and total+len(census_bytes)<=CAP,"bounded complete census and entire decoded transport")
        create(out/"CENSUS.json",census_bytes)
        record("TRANSPORT_BEGIN",{"head":a.head,"run_id":a.run_id,"attempt":1,"census":pin(census_bytes),"original_file_count":len(captured),"decoded_original_bytes":total,"decoded_original_cap":CAP,"decoded_total_with_census":total+len(census_bytes),"decoded_transport_cap":CAP})
        for name,b,_ in captured:file_records(name,b)
        file_records("log-transport/CENSUS.json",census_bytes)
        for name,b,physical in captured:
            p=destination(root,name);need(p is not None,"captured original remains present")
            now,after=whole(p,len(b));need(now==b and after==physical,"complete final original reread")
        need(whole(repo/PREFIX/"CHECKOUT_INPUTS.json",262144)==(manifest,mp)and whole(Path(__file__),65536)==(source,sp),"final full control identity")
        c2=resource.getrusage(resource.RUSAGE_SELF)
        cpu=(c2.ru_utime-c0.ru_utime)+(c2.ru_stime-c0.ru_stime);wall=time.monotonic()-start
        need(cpu<=30 and wall<=45,"observed complete transport budget")
        record("TRANSPORT_END",{"head":a.head,"run_id":a.run_id,"attempt":1,"census":pin(census_bytes),"original_file_count":len(captured),"decoded_original_bytes":total,"decoded_total_with_census":total+len(census_bytes),"decoded_transport_cap":CAP,"all_final_whole_rereads":True,"CPU_seconds":cpu,"wall_seconds":wall,"transport_complete":True})
        flush_pack(c0,start)
        signal.alarm(0);return 0
    except BaseException as e:
        signal.alarm(0)
        failure={"schema":"heptatorch.composed-alpha.full65-ci.log-transport-failure.v1","status":"FAIL","error_type":type(e).__name__,"error":str(e),"transport_complete":False,"wall_seconds":time.monotonic()-start}
        try:create(out/"FAILURE.json",enc(failure))
        except BaseException:pass
        try:
            record("TRANSPORT_FAILURE",failure);flush_pack(c0,start)
        except BaseException as transport_error:
            pack_record("PACK_FAILURE",{"schema":"heptatorch.composed-alpha.exact-stdout-zlib-pack-failure.v2","status":"FAIL","error_type":type(transport_error).__name__,"error":str(transport_error),"transport_complete":False})
        return 1
if __name__=="__main__":raise SystemExit(main())
