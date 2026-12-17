#!/usr/bin/env python3
"""Restore only complete packet bytes; reject any original-path or process access."""
import argparse,hashlib,json,os,stat,sys,tarfile
from pathlib import Path
def need(c,m):
    if not c:raise ValueError(m)
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def main():
    ap=argparse.ArgumentParser(allow_abbrev=False);ap.add_argument("--package",type=Path,required=True);ap.add_argument("--manifest-sha256",required=True);ap.add_argument("--output",type=Path,required=True);ap.add_argument("--report",type=Path,required=True);a=ap.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,"real isolated restore")
    raw=(a.package/"manifest.json").read_bytes();need(pin(raw)["sha256"]==a.manifest_sha256,"whole manifest")
    m=json.loads(raw);need(m["schema"]=="heptatorch.f64-sgd2975-2977-originals-cas.v1","schema")
    paths={x["member"] for x in m["files"]};need(len(paths)==len(m["files"]),"unique destination members")
    need(all(not Path(n).is_absolute() and ".." not in Path(n).parts for n in paths),"safe members")
    forbidden={x["path"] for x in m["files"]};audit={"original_path_reads":0,"process_attempts":0,"Torch_imports":0}
    def watch(event,args):
        if event=="open" and args and isinstance(args[0],(str,bytes)) and os.fsdecode(args[0]) in forbidden:
            audit["original_path_reads"]+=1;raise RuntimeError("original path prohibited")
        if event in ("subprocess.Popen","os.system","os.fork","os.forkpty","os.posix_spawn","os.posix_spawnp") or event.startswith(("os.exec","os.spawn")):
            audit["process_attempts"]+=1;raise RuntimeError("process prohibited")
        if event=="import" and args and str(args[0]).split(".")[0]=="torch":
            audit["Torch_imports"]+=1;raise RuntimeError("Torch prohibited")
    sys.addaudithook(watch)
    need(pin((a.package/"payload.tar.xz").read_bytes())==m["archive"],"whole archive")
    groups={}
    for r in m["files"]:groups.setdefault(r["sha256"],[]).append(r)
    a.output.mkdir(parents=True,exist_ok=False);seen=set()
    with tarfile.open(a.package/"payload.tar.xz","r:xz") as tf:
        for item in tf:
            need(item.isfile() and not item.issym() and not item.islnk(),"ordinary CAS entry")
            parts=Path(item.name).parts;need(len(parts)==2 and parts[0]=="blobs" and parts[1].endswith(".bin"),"exact CAS name")
            sha=parts[1][:-4];need(sha in groups and sha not in seen,"all and only unique CAS")
            b=tf.extractfile(item).read();need(pin(b)=={"bytes":groups[sha][0]["bytes"],"sha256":sha},"whole payload bytes")
            for row in groups[sha]:
                need(len(b)==row["bytes"],"same complete blob size");p=a.output/row["member"];p.parent.mkdir(parents=True,exist_ok=True)
                with p.open("xb") as f:f.write(b)
                p.chmod(row["mode"])
            seen.add(sha)
    need(seen==set(groups),"entire payload census")
    for n,d in m["directories"].items():(a.output/n).mkdir(parents=True,exist_ok=True);(a.output/n).chmod(d["mode"])
    actual={x.relative_to(a.output).as_posix() for x in a.output.rglob("*") if x.is_file()};need(actual==paths,"complete restored file population")
    total=0
    for row in m["files"]:
        p=a.output/row["member"];b=p.read_bytes();s=p.lstat()
        need(pin(b)=={k:row[k] for k in ("bytes","sha256")} and stat.S_IMODE(s.st_mode)==row["mode"] and stat.S_ISREG(s.st_mode) and s.st_nlink==1,"all complete bytes, modes and private files")
        total+=len(b)
    need(audit=={"original_path_reads":0,"process_attempts":0,"Torch_imports":0} and "torch" not in sys.modules,"pure restore")
    report={"schema":"heptatorch.f64-sgd2975-2977-complete-original-restore.v1","status":"PASS_COMPLETE_PHYSICAL_RESTORE","manifest":pin(raw),"archive":m["archive"],"files":len(paths),"bytes":total,"unique_blobs":len(groups),"all_original_file_modes":True,"audit":audit,"original_native_status":"FAIL26_PASS6","original_statuses_changed":False,"qualification_transferred":False}
    with a.report.open("x") as f:json.dump(report,f,sort_keys=True,indent=2);f.write("\n")
    print(json.dumps(report),flush=True)
if __name__=="__main__":main()
