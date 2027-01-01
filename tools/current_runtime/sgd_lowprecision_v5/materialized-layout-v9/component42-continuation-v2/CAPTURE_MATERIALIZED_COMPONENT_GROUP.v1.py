#!/usr/bin/env python3
"""Seal completed ordinary components with all failures, streams and decoded proof identities."""
import argparse,base64,gzip,hashlib,json,os,resource,shutil,signal,stat,time,zipfile
from pathlib import Path,PurePosixPath
def need(v,m):
    if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def physical(p):
    s=p.lstat();need(stat.S_ISREG(s.st_mode)and not p.is_symlink(),"regular ended input");return{k:getattr(s,"st_"+k)for k in("dev","ino","size","mtime_ns","ctime_ns","mode","nlink")}
def read(p):
    before=physical(p);b=p.read_bytes();need(physical(p)==before,"stable full read");return b,dict(content=pin(b),physical=before)
def save(p,b):
    with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
    need(p.read_bytes()==b,"complete output readback");return pin(b)
def main():
    ap=argparse.ArgumentParser(allow_abbrev=False)
    for k in("root","output"):ap.add_argument("--"+k,type=Path,required=True)
    ap.add_argument("--kind",choices=("old-schema","new-component"),required=True)
    for k in("first","last"):ap.add_argument("--"+k,type=int,required=True)
    a=ap.parse_args();resource.setrlimit(resource.RLIMIT_CPU,(30,30));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));signal.alarm(45);os.nice(max(0,19-os.nice(0)));start,cpu=time.monotonic(),time.process_time()
    need(shutil.disk_usage(a.root).free>=67108864,"original64MiB free disk");a.output.mkdir(parents=True,exist_ok=False)
    if a.kind=="old-schema":need((a.first,a.last)==(0,41),"whole original remaining41");indices=[0,*range(2,42)];base=a.root/"actual-materialized-components-v1"
    else:need(2<=a.first<=a.last<=41 and a.last-a.first<6,"bounded complete group");indices=list(range(a.first,a.last+1));base=a.root/"actual-materialized-components-v2"
    paths={};observed=[]
    for i in indices:
        case=base/("case-%02d"%i);tr,trow=read(case/"TERMINAL.json");T=json.loads(tr);rr,rrow=read(case/"result/REPORT.json");R=json.loads(rr)
        need(T["reaped"]is True and T["stdout_EOF"]is True and T["stderr_EOF"]is True and T["retry_count"]==0,"actual complete child boundary")
        need(R["reference_index"]==i and T["limits"]==dict(CPU=90,child_wall=120,outer_wall=150,AS=2147483648,nice=19),"original case identity and limits")
        need(R["Torch_reexecuted"]is False and R["native_HIA_executed"]is False and R["damaged_Owner_tests_executed"]is False and R["malformed_wire_tests_executed"]is False,"ordinary source component scope")
        if a.kind=="old-schema"and i>=2:need(R["status"]=="FAIL"and R["failure"]["type"]=="KeyError"and R["failure"]["message"]=="'rank'"and R.get("steps")is None and R["phases"]==[],"exact original pre-VM schema failure")
        for name in("stdout","stderr"):raw,_=read(case/(name+".bin"));need(pin(raw)==T[name],"complete actual stream")
        for f in R["files"]:
            p=PurePosixPath(f["path"]);need(not p.is_absolute()and str(p)==f["path"]and".."not in p.parts,"normalized role");raw,_=read(case/"result"/p);need(pin(raw)==f["content"],"complete reported file")
            if"decoded"in f:need(pin(gzip.decompress(raw))==f["decoded"],"whole proof CRC/EOF and decoded identity")
        observed.append(dict(reference_index=i,status=R["status"],steps=R.get("steps"),report=rrow,terminal=trow,wait_CPU=T["child_total_CPU_seconds"],original_resource_gate_pass=T["original_resource_gate_pass"]))
        for p in sorted(case.rglob("*")):
            if p.is_dir():continue
            name="case-%02d/"%i+p.relative_to(case).as_posix();need(name not in paths,"unique member");paths[name]=p
    if a.kind=="old-schema":
        batch=base/"batch-remaining41-v1";raw,_=read(batch/"REPORT.json");need(pin(raw)["git_blob_sha"]=="c7486515f8f650ce277e9fc5aecaa421df125abd","original completed batch")
        for p in sorted(batch.rglob("*")):
            if not p.is_dir():paths["old-batch/"+p.relative_to(batch).as_posix()]=p
    names=("CHECK_MATERIALIZED_COMPONENT.v1.py","CHECK_MATERIALIZED_COMPONENT.v2.py","CHECK_MATERIALIZED_COMPONENT.v3.py","CHECK_MATERIALIZED_COMPONENT.v1_v2_FULL_INVERSE.json","CHECK_MATERIALIZED_COMPONENT.v2_v3_FULL_INVERSE.json","MATERIALIZED_COMPONENT42_PLAN.v1.json","MATERIALIZED_COMPONENT39_CONTINUATION.v2.json","RUN_MATERIALIZED_REMAINING41.v1.py","RUN_MATERIALIZED_REMAINING39.v2.py","RUN_MATERIALIZED_REMAINING41_v1_REMAINING39_v2_FULL_INVERSE.json","RUN_BOUNDED.py",Path(__file__).name)
    for name in names:paths["controls/"+name]=a.root/"controls"/name
    entries=[];decoded=0;zp=a.output/"complete.zip"
    with zipfile.ZipFile(zp,"x",compression=zipfile.ZIP_DEFLATED,compresslevel=6,allowZip64=False)as z:
        for name,p in sorted(paths.items()):
            raw,row=read(p);decoded+=len(raw);need(decoded<=268435456,"original256MiB decoded cap");info=zipfile.ZipInfo(name,date_time=(1980,1,1,0,0,0));info.compress_type=zipfile.ZIP_DEFLATED;info.external_attr=0o100644<<16;z.writestr(info,raw);entries.append(dict(path=name,input=str(p),**row))
    zb=zp.read_bytes();need(len(zb)<=33554432,"original32MiB ZIP cap")
    with zipfile.ZipFile(zp)as z:
        need(z.namelist()==[r["path"]for r in entries]and len(z.namelist())==len(set(z.namelist())),"all unique ordered members")
        for r in entries:
            info=z.getinfo(r["path"]);raw=z.read(info);need(pin(raw)==r["content"]and info.file_size==len(raw),"whole member CRC/SHA/Git/EOF");r["CRC32"]=info.CRC;r["compressed_bytes"]=info.compress_size
    for r in entries:need(read(Path(r["input"]))[1]==dict(content=r["content"],physical=r["physical"]),"all ended inputs final physical whole read")
    parts=[]
    for i,off in enumerate(range(0,len(zb),524288)):
        b=zb[off:off+524288];raw=enc(dict(schema="heptatorch.complete-zip-byte-part.v1",index=i,offset=off,total_bytes=len(zb),ZIP=pin(zb),content=pin(b),base64=base64.b64encode(b).decode()));name="part-%03d.json"%i;identity=save(a.output/name,raw);parts.append(dict(path=name,transport=identity,decoded=pin(b),offset=off))
    need(b"".join(base64.b64decode(json.loads((a.output/p["path"]).read_bytes())["base64"],validate=True)for p in parts)==zb,"whole transport inverse")
    index=dict(schema="heptatorch.materialized-components.complete-group-custody.v1",kind=a.kind,indices=indices,observed=observed,ZIP=pin(zb),members=len(entries),decoded_bytes=decoded,complete_members=entries,parts=parts,all_member_CRC_SHA_Git_EOF=True,all_original_files_retained=True,all_inputs_after_full_read_equal=True,no_model_or_native_executed=True,new_qualification=False)
    ih=save(a.output/"INDEX.json",enc(index));report=dict(status="PASS_COMPLETE_ENDED_COMPONENT_GROUP_CUSTODY",kind=a.kind,indices=indices,ZIP=pin(zb),index=ih,members=len(entries),decoded_bytes=decoded,parts=len(parts),CPU_seconds=time.process_time()-cpu,wall_seconds=time.monotonic()-start,limits=dict(CPU=30,wall=45,outer=60,AS=268435456,nice=19,ZIP=33554432,decoded=268435456,minimum_disk=67108864))
    need(report["CPU_seconds"]<=30 and report["wall_seconds"]<=45,"original custody budgets");rh=save(a.output/"REPORT.json",enc(report));print(json.dumps(dict(**report,report=rh)),flush=True)
if __name__=="__main__":main()
