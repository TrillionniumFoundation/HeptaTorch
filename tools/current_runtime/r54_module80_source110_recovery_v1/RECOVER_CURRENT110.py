import gzip, hashlib, io, json, os, re, resource, stat, sys, tarfile, time, traceback, types
from pathlib import Path

def need(ok, why):
    if not ok: raise ValueError(why)

def pin(raw):
    return {"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest()}

def enc(value):
    return (json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()

def unique(pairs):
    value={}
    for k,v in pairs:
        need(k not in value,"duplicate JSON key: "+k); value[k]=v
    return value

def parse(raw):
    return json.loads(raw,object_pairs_hook=unique,parse_constant=lambda x: (_ for _ in ()).throw(ValueError(x)))

def read(row):
    p=Path(row["path"]); before=p.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink==1,"regular single-link input: "+str(p))
    with os.fdopen(os.open(p,os.O_RDONLY|os.O_NOFOLLOW),"rb") as stream:
        a=os.fstat(stream.fileno()); raw=stream.read(row["bytes"]+1); b=os.fstat(stream.fileno())
    fields=lambda s:(s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns,s.st_ctime_ns)
    need(fields(before)==fields(a)==fields(b),"stable complete input: "+str(p))
    need(pin(raw)=={k:row[k] for k in ("bytes","sha256")},"entire input pin: "+str(p))
    return raw

def put(p,raw):
    with p.open("xb") as f:
        f.write(raw); f.flush(); os.fsync(f.fileno())
    row={"path":str(p),**pin(raw)}
    need(read(row)==raw,"entire output readback")
    return row

def tree(root, files):
    need(root.is_dir() and not root.is_symlink(),"actual candidate directory")
    found=set()
    for p in root.rglob("*"):
        need(not p.is_symlink(),"no source symlinks")
        if p.is_dir(): continue
        need(p.is_file(),"source member regular")
        found.add(p.relative_to(root).as_posix())
    need(found==set(files) and len(found)==110,"complete exact110 source directory")
    need([sum(n.startswith(g+"/") for n in found) for g in ("source82","client14","canonical-client14")]==[82,14,14],"82+14+14")

def main():
    started=time.monotonic(); cpu=time.process_time()
    resource.setrlimit(resource.RLIMIT_CPU,(15,15))
    need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize,"isolated unoptimized Python")
    qraw=sys.stdin.buffer.read(1048577); need(len(qraw)<=1048576,"bounded request"); q=parse(qraw)
    need(set(q)=={"schema","source_index","partial_candidate","capture_archive","source_tensor","missing","output","resource"},"recovery closed fields")
    need(q["schema"]=="r54.module80.exact-source110-recovery.request.v1" and q["resource"]=={"cpu_seconds":15,"timeout_seconds":30,"memory_max_bytes":536870912},"frozen recovery contract")
    index_raw=read(q["source_index"]); index=parse(index_raw); files=index["files"]
    need(pin(index_raw)=={"bytes":22935,"sha256":"2c09dfcb6810f219cc2f601c61cc36bfee7dedd26a78875dec8ab3f3a74a118e"},"entire current2c09 index")
    missing=set(q["missing"]); need(missing=={"canonical-client14/heptatorch/_tensor.py","client14/heptatorch/_tensor.py","client14/heptatorch/nn.py","source82/client/heptatorch/_tensor.py"},"fixed exact four missing members")
    source=Path(q["partial_candidate"]); found=set()
    need(source.is_dir() and not source.is_symlink(),"real source directory")
    for p in source.rglob("*"):
        need(not p.is_symlink(),"partial source no symlink")
        if p.is_dir(): continue
        need(p.is_file(),"partial source regular member")
        found.add(p.relative_to(source).as_posix())
    need(found==set(files)-missing and len(found)==106,"entire actual106 directory, exact four missing and zero extras")
    originals={n:{"path":str(source/n),**files[n]} for n in sorted(found)}
    complete={n:read(r) for n,r in originals.items()}
    archived=read(q["capture_archive"])
    need(pin(archived)=={"bytes":408900,"sha256":"ab7dd60a087c1118c610f628aa8eab4051cf278d1dfd5b00622aab506d1f8912"},"complete original374 capture archive")
    inventory={}; selected={}; archive_index=None
    with tarfile.open(fileobj=io.BytesIO(archived),mode="r:xz") as archive:
        for m in archive:
            need(m.isfile() and m.name not in inventory and not m.name.startswith("/") and ".." not in Path(m.name).parts,"unique safe ordinary frozen archive member")
            raw=archive.extractfile(m).read()
            need(len(raw)==m.size,"complete archive member bytes")
            inventory[m.name]=pin(raw)
            if m.name=="selected/SOURCE_INDEX.json": archive_index=raw
            if m.name.startswith(("selected/client14/","selected/canonical-client14/")):
                name=m.name[len("selected/"):]
                need(name in files and pin(raw)==files[name],"complete selected client binding")
                selected[name]=raw
    need(len(inventory)==2700 and sum(r["bytes"] for r in inventory.values())==17916862,"all original capture members")
    need(archive_index==index_raw and len(selected)==28,"original2c09 index and all28 selected client modules")
    recovered={}
    for n in sorted(missing-{"source82/client/heptatorch/_tensor.py"}):
        complete[n]=selected[n]; recovered[n]={"archive":q["capture_archive"],"member":"selected/"+n,"identity":pin(selected[n])}
    old_tensor=read(q["source_tensor"]); n="source82/client/heptatorch/_tensor.py"
    need(pin(old_tensor)==files[n]=={"bytes":89189,"sha256":"96f66d1da824872739d1c97bfc14fc50d773f13db5814aac34792841c664414a"},"complete unchanged source82 tensor")
    complete[n]=old_tensor; recovered[n]={"source":q["source_tensor"],"identity":pin(old_tensor)}
    need({n:pin(v) for n,v in complete.items()}==files and len(complete)==110,"all110 complete original source bytes")
    out=Path(q["output"]); need(not out.exists(),"create-only independent recovery output"); out.mkdir(mode=0o700)
    candidate=out/"candidate"; candidate.mkdir(mode=0o700)
    request=put(out/"REQUEST.actual.json",qraw)
    index_row=put(out/"ORIGINAL_SOURCE_INDEX.json",index_raw)
    actual={}
    for name,raw in sorted(complete.items()):
        p=candidate/name; p.parent.mkdir(parents=True,exist_ok=True)
        actual[name]=put(p,raw)
    tree(candidate,files)
    for n,row in originals.items(): need(read(row)==complete[n],"entire original106 unchanged")
    need(read(q["capture_archive"])==archived and read(q["source_tensor"])==old_tensor and read(q["source_index"])==index_raw,"all recovery sources final exact read")
    for n,row in actual.items(): need(read(row)==complete[n],"all110 fresh final read")
    tree(candidate,files)
    proof={"source_index":q["source_index"],"original106":originals,"exact_missing_four":sorted(missing),
           "recovered_four":recovered,"complete_archive_inventory":inventory,"all110":actual}
    raw=enc(proof); packed=gzip.compress(raw,mtime=0); proof_row=put(out/"COMPLETE_SOURCE110_RECOVERY.json.gz",packed)
    need(gzip.decompress(read(proof_row))==raw,"whole recovery evidence lossless")
    report={"schema":"r54.module80.exact-source110-recovery.result.v1","status":"PASS_EXACT_CURRENT2C09_SOURCE110_RECOVERY_ONLY",
            "request":request,"source_index":q["source_index"],"original_index_copy":index_row,"candidate":str(candidate),
            "original106_members":106,"missing_members":sorted(missing),"recovered_four":recovered,
            "complete_original_source110":len(actual),"complete_source_bytes":sum(len(v) for v in complete.values()),
            "all110_bytes_match_original_index":True,"actual_complete_closed_directory":True,
            "capture_archive":q["capture_archive"],"original_archive_members":len(inventory),
            "proof":{"compressed":proof_row,"decoded":pin(raw)},"native_executed":False,"compiler_executed":False,
            "source_gate_executed":False,"runtime_qualified":False,"full_pytorch_rewrite_complete":False,
            "elapsed_seconds":time.monotonic()-started,"cpu_seconds":time.process_time()-cpu,
            "maximum_rss_kib":resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,"resource":q["resource"]}
    row=put(out/"REPORT.json",enc(report))
    print(json.dumps({"status":report["status"],"report":row,"candidate":str(candidate),"proof":report["proof"]},sort_keys=True),flush=True)
if __name__=="__main__": main()
