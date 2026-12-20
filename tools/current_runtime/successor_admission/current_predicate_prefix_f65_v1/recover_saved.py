"""Restore every saved independent replay record; no tensor computation is performed."""
import argparse,base64,hashlib,json,os,shutil,stat,tarfile,time,traceback
from pathlib import Path,PurePosixPath
def need(ok,message):
    if not ok:raise ValueError("saved predicate replay: "+message)
def sha(b):return hashlib.sha256(b).hexdigest()
def pin(p):
    h=hashlib.sha256();size=0
    with p.open("rb") as f:
        while b:=f.read(65536):h.update(b);size+=len(b)
    return dict(bytes=size,sha256=h.hexdigest())
def physical(p):
    s=p.lstat();need(stat.S_ISREG(s.st_mode) and s.st_nlink==1,"regular complete file")
    return dict(dev=s.st_dev,ino=s.st_ino,mode=s.st_mode,nlink=s.st_nlink,bytes=s.st_size,
                mtime_ns=s.st_mtime_ns,ctime_ns=s.st_ctime_ns)
def safe(name):
    p=PurePosixPath(name)
    need(name==p.as_posix() and not p.is_absolute() and p.parts
         and all(x not in ("",".","..") for x in p.parts),"exact relative path")
    return p
def save(p,v):
    with p.open("x") as f:json.dump(v,f,indent=2,sort_keys=True);f.write("\n");f.flush();os.fsync(f.fileno())
def main():
    p=argparse.ArgumentParser(allow_abbrev=False)
    p.add_argument("--basis",type=Path,required=True,help="prefix directory produced by recover_all.py")
    p.add_argument("--output",type=Path,required=True)
    args=p.parse_args();out=args.output.absolute();out.mkdir(parents=True,exist_ok=False)
    here=Path(__file__).resolve().parent;basis=args.basis.absolute();start=time.monotonic()
    try:
        index=json.loads((here/"saved-review/index.json").read_text())
        need(index["schema"]=="heptatorch.predicate-prefix.saved-replay-custody.v1","exact saved scope")
        rows=index["files"];need(len(rows)==index["member_count"] and len({r["path"] for r in rows})==len(rows)
             and sum(r["bytes"] for r in rows)==index["logical_bytes"],"whole saved denominator")
        cas=index["cas"];archive=out/"saved-cas.tar.gz";size=0
        with archive.open("xb") as target:
            for part in cas["parts"]:
                raw=(here/safe(part["path"])).read_bytes()
                need(len(raw)==part["bytes"] and sha(raw)==part["sha256"] and raw.endswith(b"\n"),"whole encoded saved part")
                b=base64.b64decode(raw[:-1],validate=True)
                need(size==part["offset"] and len(b)==part["decoded_bytes"]
                     and sha(b)==part["decoded_sha256"],"whole contiguous decoded saved part")
                target.write(b);size+=len(b)
            target.flush();os.fsync(target.fileno())
        need(pin(archive)==cas["archive"],"complete saved archive")
        expected={r["sha256"]:r["bytes"] for r in cas["members"]}
        need(len(expected)==len(cas["members"]),"unique saved content members")
        blobs=out/"blobs";blobs.mkdir();found=set()
        with tarfile.open(archive,"r|gz") as tar:
            for m in tar:
                digest=m.name[6:]
                need(m.isfile() and m.name=="blobs/"+digest and digest in expected and digest not in found
                     and m.mode==0o644 and m.size==expected[digest],"exact saved content member")
                target=blobs/digest
                with tar.extractfile(m) as src,target.open("xb") as dst:
                    shutil.copyfileobj(src,dst,65536);dst.flush();os.fsync(dst.fileno())
                need(pin(target)==dict(bytes=m.size,sha256=digest),"whole saved member")
                found.add(digest)
        need(found==set(expected),"all saved content members recovered")
        root=out/"restored";root.mkdir();identities={}
        for row in rows:
            name=row["path"];safe(name);storage=row["storage"]
            if storage["kind"]=="complete-original-member":
                src=basis/"originals"/safe(storage["member"])
            elif storage["kind"]=="complete-compressed-archive":src=basis/"originals.tar.gz"
            elif storage["kind"]=="published-file":src=here/safe(storage["path"])
            else:
                need(storage["kind"]=="saved-cas" and storage["sha256"] in expected,"closed exact content reference")
                src=blobs/storage["sha256"]
            before=physical(src)
            need(pin(src)==dict(bytes=row["bytes"],sha256=row["sha256"]),"complete saved source bytes")
            if storage["kind"]!="saved-cas":
                need(stat.S_IMODE(before["mode"])==row["mode"],"complete referenced original mode")
            target=root/safe(name);target.parent.mkdir(parents=True,exist_ok=True)
            with src.open("rb") as source,target.open("xb") as dest:
                shutil.copyfileobj(source,dest,65536);dest.flush();os.fsync(dest.fileno())
            os.chmod(target,row["mode"])
            need(pin(target)==dict(bytes=row["bytes"],sha256=row["sha256"])
                 and stat.S_IMODE(target.stat().st_mode)==row["mode"] and physical(src)==before,"whole saved copy and stable input")
            identities[name]=dict(bytes=row["bytes"],sha256=row["sha256"],mode=row["mode"],
                new_physical=physical(target),original_physical_is_provenance_only=row["original_physical"])
        save(out/"restore-identities.json",dict(files=identities,member_count=len(rows),
             complete_bytes_modes_and_fresh_identities=True))
        for name,row in identities.items():
            target=root/name
            need(pin(target)==dict(bytes=row["bytes"],sha256=row["sha256"])
                 and physical(target)==row["new_physical"],"all complete saved originals stable after recovery")
        report=dict(status="PASS_COMPLETE_SAVED_REPLAY_RECOVERY",member_count=len(rows),
            logical_bytes=index["logical_bytes"],cas_members=len(found),archive=cas["archive"],
            complete_all_bytes_modes_and_fresh_identities=True,new_execution_not_original_physical_identity=True,
            native_executed=False,Torch_executed=False,source33_qualified=False,
            full_predicate_population_qualified=False,default_promoted=False,elapsed_seconds=time.monotonic()-start)
        save(out/"report.json",report);print(json.dumps(report,sort_keys=True),flush=True)
    except Exception as error:
        save(out/"failure.json",dict(status="FAIL",exception=type(error).__name__,message=str(error),
            traceback=traceback.format_exc(),elapsed_seconds=time.monotonic()-start))
        raise
if __name__=="__main__":main()
