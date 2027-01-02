"""Capture the completed noargument clone reference and compare every original stage without rerunning Torch."""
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
    request=json.loads((root/"REQUEST.json").read_bytes())
    actual=root/"actual-reference44-v2";report=json.loads((actual/"result/REPORT.json").read_bytes());terminal=json.loads((actual/"process/TERMINAL.json").read_bytes())
    plan=json.loads(Path(request["plan"]["path"]).read_bytes())
    need(report["status"]=="PASS_COMPLETE_FIXED_TORCH_CLONE_COHORT" and report["completed_cases"]==report["passed_cases"]==44 and report["completed_stages"]==132,"original complete reference status")
    need(terminal["status"]=="PASS_COMPLETE_REQUESTED_COHORT_AND_ORIGINAL_TERMINAL" and terminal["exit_code"]==0 and terminal["stdout_EOF"] and terminal["stderr_EOF"] and terminal["cleanup_complete"],"strict original terminal")
    need(report["input_bindings_before"]==report["input_bindings_after"] and report["site_before"]==report["site_after"],"complete original input and site before/after observations")
    need(report["site_before"]["files"]==15400 and report["site_before"]["bytes"]==794430212,"exact original fixed site population")
    need(len(report["cases"])==len(plan["cases"])==44,"all cases")
    for spec,row in zip(plan["cases"],report["cases"]):
        original=json.loads((actual/"result"/("case-%03d.RESULT.json"%spec["case"])).read_bytes())
        need(row==original and row["spec"]==spec and len(row["stages"])==3 and row["status"]=="PASS_COMPLETE_REFERENCE_CASE","whole independent original case and all three observations")
    need((root/"ACTUAL_REFERENCE44_REPORT.v2.json").read_bytes()==(actual/"result/REPORT.json").read_bytes(),"complete persistent original report equality")
    selected=sorted(p for p in root.rglob("*") if p.is_file())
    manifest=Path(request["site_manifest"]["path"]);selected.append(manifest)
    need(len(selected)==len(set(selected)),"unique complete selected census")
    def member(p):return str(p.relative_to(root)) if p.is_relative_to(root) else "site/LOCALIZED_SITE_MANIFEST.json"
    selected=sorted(selected,key=member);before={member(p):identity(p) for p in selected}
    archive=out/"COMPLETE_REFERENCE44_ORIGINALS.zip"
    with zipfile.ZipFile(archive,"x",compression=zipfile.ZIP_DEFLATED,compresslevel=9,strict_timestamps=False) as z:
        for p in selected:
            name=member(p);info=zipfile.ZipInfo(name,(1980,1,1,0,0,0))
            info.compress_type=zipfile.ZIP_DEFLATED;info.create_system=3;info.external_attr=(stat.S_IFREG|before[name]["mode"])<<16
            with p.open("rb") as f,z.open(info,"w") as w:
                while b:=f.read(1<<20):w.write(b)
    after={member(p):identity(p) for p in selected};need(before==after,"every original unchanged after capture")
    with zipfile.ZipFile(archive) as z:
        need(z.namelist()==list(before),"all local/central members")
        for info in z.infolist():
            raw=z.read(info);want=before[info.filename]
            need(len(raw)==want["bytes"] and hashlib.sha256(raw).hexdigest()==want["sha256"] and
                 hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()==want["git_blob_sha"] and
                 ((info.external_attr>>16)&0o777)==want["mode"],"complete original CRC/content/mode roundtrip")
    index={"schema":"heptatorch.noarg-clone44.complete-reference-evidence-index.v1","root":str(root),"files":before,
           "archive":identity(archive),"ZIP_members":len(before),"expanded_bytes":sum(x["bytes"] for x in before.values()),
           "site_bodies_included":False,"site_complete_content_and_physical_manifest":"site/LOCALIZED_SITE_MANIFEST.json",
           "all_original_execution_files":True,"all_original_control_files":True,"all_44_specifications_and132_stages_equal":True}
    save(out/"INDEX.json",index)
    report={"status":"PASS_ALL_REFERENCE44_ORIGINALS_AND132_STAGES_COMPLETE_READBACK","ZIP_members":len(before),
            "expanded_bytes":index["expanded_bytes"],"archive":index["archive"],"all_originals_unchanged":True,
            "full_ZIP_CRC_SHA_GIT_mode_readback":True,"Torch_imported":False,"reference_executed":False,"limits":q["limits"]}
    save(out/"REPORT.json",report);signal.alarm(0);print(json.dumps(report),flush=True);return 0
if __name__=="__main__":raise SystemExit(main())
