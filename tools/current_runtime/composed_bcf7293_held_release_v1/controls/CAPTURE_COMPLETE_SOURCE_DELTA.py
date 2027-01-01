#!/usr/bin/env python3
"""Preserve exact five-file held-release delta and full original source relation, without executing any archived code."""
import base64,gzip,hashlib,json,os,resource,signal,stat,time,zlib
from pathlib import Path
ROOT=Path("/workspace/library-files/heptatorch-execution-cp175/source/bcf7293-held-release-composition-v1")
PARENT=Path("/workspace/library-files/heptatorch-execution-cp175/owner/adam-lowprecision-rankn-v1/actual-source-v2/result")
CLIENT_PARENT=Path("/workspace/library-files/heptatorch-execution-cp175/source/composed-alpha-held-release-v1/input-alpha-v1")
NEW=ROOT/"result";OUT=ROOT/"delta-transport-v1"
OLD_PROFILE={"bytes":29401,"sha256":"9def2c9ccb7bd1168838ba5f293fcdd3da7ad76b583aa791c84cd313b2ad452d"}
NEW_PROFILE={"bytes":32219,"sha256":"2517fdd137905bc37a66b6bc522003f71f481828845159c7826a6c1c5f9b107a"}
SOURCE_REPORT={"bytes":106760,"sha256":"c8fe033d8cd65f6aef90a6541cdc5d602d5ff2c6c948b990aa999f073bbe71a8"}
SOURCE_RELATION={"bytes":5380626,"sha256":"d98c6f6866b5c7431318f7ac4291547cc115e52760781df45bdb6cb006740bb9"}
RUNTIME="source82/tools/current_runtime/source/runtime.hepta"
UNIT04="source82/tools/current_runtime/source/units/scan3920v1_04.hepta"
UNIT18="source82/tools/current_runtime/source/units/scan3920v1_18.hepta"
MANIFEST="source82/tools/current_runtime/source/manifest.json"
WATCH={}
def need(x,m):
    if not x:raise ValueError(m)
def pin(b):
    return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest(),"git_blob_sha":hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()}
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def parse(b):
    def pairs(xs):
        r={}
        for k,v in xs:need(k not in r,"duplicate JSON key");r[k]=v
        return r
    return json.loads(b,object_pairs_hook=pairs,parse_constant=lambda x:(_ for _ in()).throw(ValueError(x)))
def fields(s):return[s.st_dev,s.st_ino,s.st_mode,s.st_uid,s.st_gid,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
def read(p,want=None,watch=True):
    p=Path(os.path.abspath(p));need(not any(x.is_symlink()for x in(p,*p.parents)),"no symlinks")
    fd=os.open(p,os.O_RDONLY|os.O_NOFOLLOW|os.O_CLOEXEC)
    try:
        s=os.fstat(fd);need(stat.S_ISREG(s.st_mode),"ordinary original")
        with os.fdopen(os.dup(fd),"rb")as f:b=f.read()
        need(len(b)==s.st_size and fields(s)==fields(os.fstat(fd))==fields(p.lstat()),"whole stable EOF")
    finally:os.close(fd)
    row={"path":str(p),**pin(b),"nine_fields":fields(s),"mode":stat.S_IMODE(s.st_mode)}
    if want:need(all(row[k]==want[k]for k in("bytes","sha256","git_blob_sha")if k in want),"whole exact pin "+str(p))
    if watch:need(str(p)not in WATCH or WATCH[str(p)]==row,"unchanged repeat read");WATCH[str(p)]=row
    return b,row
def write(p,b):
    p.parent.mkdir(parents=True,exist_ok=True)
    with p.open("xb")as f:need(f.write(b)==len(b),"whole write");f.flush();os.fsync(f.fileno())
    out,row=read(p,pin(b),False);need(out==b,"whole output");return row
def census(p):
    need(p.is_dir(),"directory exists");out=[]
    for x in p.rglob("*"):
        need(not x.is_symlink(),"no symlink member")
        if x.is_file():out.append(x.relative_to(p).as_posix())
        else:need(x.is_dir(),"no special member")
    return sorted(out)
def profile_package(root,want):
    p,pr=read(root/"PROFILE.json",want);profile=parse(p);rows=dict(profile["files"])
    need(len(rows)==110,"complete110")
    for key in("builder","stack_inspector"):
        q=profile[key];need(q["path"]not in rows,"unique helper");rows[q["path"]]={k:q[k]for k in("bytes","sha256")}
    rows["PROFILE.json"]=want;need(len(rows)==113 and census(root)==sorted(rows),"exact complete113 physical census")
    data={};pins={};modes={}
    for name,w in sorted(rows.items()):
        b,r=read(root/name,w);data[name]=b;pins[name]={"path":name,**pin(b)};modes[name]=r["mode"]
    return profile,data,pins,modes
def transport(name,body):
    folder=OUT/name;folder.mkdir();z=gzip.compress(body,compresslevel=9,mtime=0)
    d=zlib.decompressobj(31);back=d.decompress(z,len(body)+1)
    need(d.eof and not d.unused_data and not d.unconsumed_tail and back==body,"complete gzip CRC/ISIZE/single EOF")
    parts=[]
    for i,offset in enumerate(range(0,len(z),196608)):
        chunk=z[offset:offset+196608];n=f"part-{i:04d}.json"
        raw=enc({"schema":"heptatorch.composed-held-source.complete-gzip-part.v1","index":i,"offset":offset,
                 "decoded":pin(chunk),"base64":base64.b64encode(chunk).decode()})
        write(folder/n,raw);parts.append({"name":n,"index":i,"offset":offset,"decoded":pin(chunk),"encoded":pin(raw)})
    tr={"schema":"heptatorch.composed-held-source.complete-gzip-transport.v1","original":pin(body),
        "gzip":pin(z),"parts":parts,"part_count":len(parts),"whole_gzip_CRC_ISIZE_single_EOF_inverse":True}
    rr=write(folder/"TRANSPORT.json",enc(tr));return{"transport":rr,**tr}
def main():
    need(resource.getrlimit(resource.RLIMIT_CPU)==(60,60)
         and resource.getrlimit(resource.RLIMIT_AS)==(536870912,536870912)
         and os.getpriority(os.PRIO_PROCESS,0)==19,"original60CPU90wall512MiB nice19")
    resource.setrlimit(resource.RLIMIT_CORE,(0,0));signal.alarm(90);start=time.monotonic();cpu=time.process_time()
    OUT.mkdir(parents=True,exist_ok=False)
    report_raw,_=read(NEW/"REPORT.json",SOURCE_REPORT);report=parse(report_raw)
    relation_raw,_=read(NEW/"COMPLETE_SOURCE_AND_PROFILE_RELATIONS.json",SOURCE_RELATION);relation=parse(relation_raw)
    terminal_raw,_=read(ROOT/"source-process-v1/TERMINAL.json");terminal=parse(terminal_raw)
    need(report["status"]=="PASS_COMPLETE113_ORIGINAL64_SOURCE_ONLY"and report["complete64_DAG_unchanged"]is True
         and report["original_and_new_unit04_total_declarations"]==report["original_and_new_unit18_total_declarations"]==256,"actual full source and declaration gate")
    need(terminal["status"]=="PASS"and terminal["exit_code"]==0 and terminal["stdout_EOF"]is True
         and terminal["stderr_EOF"]is True and terminal["wait_returned"]is True and terminal["actual_resources_pass"]is True
         and terminal["total_child_CPU_seconds"]<=10 and terminal["elapsed_seconds"]<=20,"entire source-process terminal")
    for n in("stdout","stderr"):read(ROOT/"source-process-v1"/n,terminal[n])
    op,old,old_pins,old_modes=profile_package(PARENT/"package",OLD_PROFILE)
    np,new,new_pins,new_modes=profile_package(NEW/"package",NEW_PROFILE)
    need(old_modes==new_modes and op["original14_limits"]==np["original14_limits"],"original modes and14caps")
    changed=sorted(n for n in old if old[n]!=new[n])
    need(changed==sorted([RUNTIME,UNIT04,UNIT18,MANIFEST,"PROFILE.json"]),"exactly five changed files")
    before,_=read(ROOT/"frozen/BEFORE.hepta",relation["functions"]["before"])
    after,_=read(ROOT/"frozen/AFTER.hepta",relation["functions"]["after"])
    need(old[RUNTIME].count(before)==new[RUNTIME].count(after)==1 and old[RUNTIME].replace(before,after,1)==new[RUNTIME]
         and new[RUNTIME].replace(after,before,1)==old[RUNTIME],"entire aggregate forward/inverse")
    need(relation["unit_before"].encode()==old[UNIT04]and relation["unit_after"].encode()==new[UNIT04]
         and relation["relocated_unit_before"].encode()==old[UNIT18]
         and relation["relocated_unit_after"].encode()==new[UNIT18],"both complete original unit inverses")
    for name,key in((MANIFEST,"manifest"),("PROFILE.json","profile")):
        need(relation[key+"_before"].encode()==old[name]and relation[key+"_after"].encode()==new[name],"entire "+key+" relation")
    oe,oe_row=read(PARENT/"ENTRY.py");ne,ne_row=read(NEW/"ENTRY.py")
    need(oe==relation["entry_before"].encode()and ne==relation["entry_after"].encode()
         and oe_row["mode"]==ne_row["mode"],"both exact entry roles")
    changes=[]
    for name in changed:
        q={"path":name,"before":pin(old[name]),"after":pin(new[name])}
        if name==RUNTIME:q.update(kind="replace_complete_function",old_body=before.decode(),new_body=after.decode())
        else:q.update(kind="replace_complete_file",before_text=old[name].decode(),after_text=new[name].decode())
        changes.append(q)
    clients=[];names=census(CLIENT_PARENT/"client")
    need(len(names)==15 and"FILES.json"in names,"whole14 client plus census")
    for name in names:
        b,r=read(CLIENT_PARENT/"client"/name);clients.append({"path":"client/"+name,**pin(b)})
    delta={"schema":"heptatorch.composed-bcf7293-held-release.complete113.delta.v1",
           "status":"PASS_COMPLETE113_EXACT_FORWARD_INVERSE_WITH_ORIGINAL_SOURCE_GATE",
           "source_before":[old_pins[n]for n in sorted(old_pins)],"source_after":[new_pins[n]for n in sorted(new_pins)],
           "changes":changes,"entry":{"before":pin(oe),"after":pin(ne),"before_text":oe.decode(),"after_text":ne.decode()},
           "unchanged_public_client":clients,"original14_limits":np["original14_limits"],
           "actual_source_report":pin(report_raw),"actual_source_terminal":pin(terminal_raw),
           "complete_original_source_relation":pin(relation_raw),"source_counts":np["source_counts"],
           "original_and_new_unit04_declarations":256,"original_and_new_unit18_declarations":256,"all64_DAG_unchanged":True,
           "historical36796_status":"UNKNOWN_NOT_REPLAYED","native_executed":False,"HIA_VM_executed":False,"runtime_qualified":False}
    delta_raw=enc(delta);dr=write(OUT/"COMPLETE113_DELTA.json",delta_raw)
    transports={"delta":transport("delta",delta_raw),"original_source_relation":transport("original-source-relation",relation_raw)}
    for path,row in list(WATCH.items()):
        _,now=read(Path(path),row,False);need(now==row,"every input unchanged final read")
    elapsed=time.monotonic()-start;spent=time.process_time()-cpu
    need(elapsed<=90 and spent<=60,"actual original capture bounds")
    result={"schema":"heptatorch.composed-bcf7293-held-release.delta-and-relation-capture.v1",
            "status":"PASS_COMPLETE113_FULL_INVERSE_AND_ALL_ORIGINAL_RELATION_BYTES",
            "complete_delta":dr,"transports":transports,"inputs":list(WATCH.values()),
            "all113_before_after_and14_client":True,"original_modes_and64bitns_preserved":True,
            "limits":{"CPU_seconds":60,"wall_seconds":90,"AS_bytes":536870912,"nice":19},
            "CPU_seconds":spent,"wall_seconds":elapsed,"native_or_VM_or_Torch_executed":False,
            "historical36796_status":"UNKNOWN_NOT_REPLAYED","runtime_qualified":False}
    rr=write(OUT/"REPORT.json",enc(result));signal.alarm(0)
    print(json.dumps({"status":result["status"],"report":rr,"delta":pin(delta_raw),"CPU_seconds":spent,"wall_seconds":elapsed},sort_keys=True),flush=True)
if __name__=="__main__":main()
