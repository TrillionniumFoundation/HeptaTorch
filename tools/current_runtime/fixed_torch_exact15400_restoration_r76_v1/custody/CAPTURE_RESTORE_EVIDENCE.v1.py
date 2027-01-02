"""Capture all original restoration controls/results; wheels and site stay external read-only inputs."""
import hashlib,json,os,signal,stat,sys,time,zipfile
from pathlib import Path
def need(ok,message):
    if not ok:raise AssertionError(message)
def save(p,value):
    with Path(p).open("x") as f:json.dump(value,f,indent=2,sort_keys=True);f.write("\n")
def identity(p):
    a=p.lstat();need(stat.S_ISREG(a.st_mode) and not p.is_symlink(),"regular evidence")
    h=hashlib.sha256();g=hashlib.sha1(b"blob "+str(a.st_size).encode()+b"\0")
    with p.open("rb") as f:
        while b:=f.read(1<<20):h.update(b);g.update(b)
    z=p.lstat();keys=("st_dev","st_ino","st_mode","st_size","st_mtime_ns","st_ctime_ns")
    need([getattr(a,k) for k in keys]==[getattr(z,k) for k in keys],"stable evidence")
    return {"bytes":z.st_size,"sha256":h.hexdigest(),"git_blob_sha":g.hexdigest(),"mode":stat.S_IMODE(z.st_mode),
            "physical_decimal_strings":[str(getattr(z,k)) for k in keys]}
def timeout(signum,frame):raise TimeoutError("capture bound")
def main():
    q=json.loads(Path(sys.argv[1]).read_bytes());signal.signal(signal.SIGALRM,timeout);signal.alarm(q["limits"]["worker_wall_seconds"])
    root=Path(q["root"]);out=Path(q["output"]);out.mkdir(parents=True,exist_ok=False)
    selected=[]
    for rel in ["controls","inputs","download-v1/process","download-v1/result/records","download-v2/process","download-v2/result/records","restore-v1/process","noarg44-reference-v2/controls"]:
        selected.extend(p for p in (root/rel).rglob("*") if p.is_file())
    for rel in ["download-v2/result/REPORT.json","restore-v1/result/REPORT.json","restore-v1/result/LOCALIZED_SITE_MANIFEST.json",
                "restore-v1/result/METADATA_DERIVATION.json","restore-v1/result/GENERATED_ORIGINAL_BYTES.json","restore-v1/result/FILE_SOURCE_INDEX.json",
                "noarg44-reference-v2/REQUEST.json","noarg44-reference-v2/COMPLETE_REQUEST_INVERSE.json","noarg44-reference-v2/PREPARATION_REPORT.json"]:
        selected.append(root/rel)
    need(len(selected)==len(set(selected)),"unique complete selected census")
    selected=sorted(selected);before={str(p.relative_to(root)):identity(p) for p in selected}
    archive=out/"COMPLETE_RESTORATION_EVIDENCE.zip"
    with zipfile.ZipFile(archive,"x",compression=zipfile.ZIP_DEFLATED,compresslevel=9,strict_timestamps=False) as z:
        for p in selected:
            name=str(p.relative_to(root));info=zipfile.ZipInfo(name,(1980,1,1,0,0,0))
            info.compress_type=zipfile.ZIP_DEFLATED;info.create_system=3;info.external_attr=(stat.S_IFREG|before[name]["mode"])<<16
            with p.open("rb") as f,z.open(info,"w") as w:
                while b:=f.read(1<<20):w.write(b)
    after={str(p.relative_to(root)):identity(p) for p in selected};need(before==after,"every original unchanged after capture")
    with zipfile.ZipFile(archive) as z:
        need(z.namelist()==list(before),"all local/central members")
        for info in z.infolist():
            raw=z.read(info);want=before[info.filename]
            need(len(raw)==want["bytes"] and hashlib.sha256(raw).hexdigest()==want["sha256"] and
                 hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()==want["git_blob_sha"] and
                 ((info.external_attr>>16)&0o777)==want["mode"],"complete original CRC/content/mode roundtrip")
    index={"schema":"heptatorch.fixed-reference-site.complete-evidence-index.v1","root":str(root),"files":before,
           "archive":identity(archive),"ZIP_members":len(before),"expanded_bytes":sum(x["bytes"] for x in before.values()),
           "wheel_bodies_and_installed_site_bodies_included":False,
           "external_exact10_archive_locations_and_pins":"controls/RESTORE_REQUEST.v1.json",
           "external_exact15400_site_contents_and_new_physical":"restore-v1/result/LOCALIZED_SITE_MANIFEST.json"}
    save(out/"INDEX.json",index)
    report={"status":"PASS_ALL_RESTORATION_EVIDENCE_ZIP_COMPLETE_READBACK","ZIP_members":len(before),
            "expanded_bytes":index["expanded_bytes"],"archive":index["archive"],"all_originals_unchanged":True,
            "full_ZIP_CRC_SHA_GIT_mode_readback":True,"Torch_imported":False,"reference_executed":False,"limits":q["limits"]}
    save(out/"REPORT.json",report);signal.alarm(0);print(json.dumps(report),flush=True);return 0
if __name__=="__main__":raise SystemExit(main())
