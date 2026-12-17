#!/usr/bin/env python3
import sys
AUDIT={"process_attempts":0,"original_path_read_attempts":0}
ORIGINAL_PATHS=None
def audit(event,args):
    if event in ("subprocess.Popen","os.system","os.fork","os.forkpty","os.posix_spawn","os.posix_spawnp") or event.startswith(("os.exec","os.spawn")):
        AUDIT["process_attempts"]+=1;raise RuntimeError("no process in complete physical restore")
    if event=="open" and ORIGINAL_PATHS is not None and args and isinstance(args[0],(str,bytes)):
        path=os.path.abspath(os.fsdecode(args[0]))
        if path in ORIGINAL_PATHS:
            AUDIT["original_path_read_attempts"]+=1;raise RuntimeError("original input tree forbidden")
sys.addaudithook(audit)
import argparse,base64,hashlib,io,json,os,stat,tarfile
from pathlib import Path,PurePosixPath
def need(v,m):
    if not v:raise AssertionError(m)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),blob=hashlib.sha1(("blob "+str(len(raw))+"\0").encode()+raw).hexdigest())
p=argparse.ArgumentParser();p.add_argument("--package",type=Path,required=True);p.add_argument("--packet-sha256",required=True);p.add_argument("--output",type=Path,required=True);a=p.parse_args()
need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"actual isolated complete physical restore")
package=a.package.resolve(strict=True);raw=(package/"packet.json").read_bytes();need(pin(raw)["sha256"]==a.packet_sha256,"caller fixes complete packet");packet=json.loads(raw)
raw=(package/"files.json").read_bytes();need(pin(raw)==packet["files"],"whole physical manifest")
manifest=json.loads(raw);ORIGINAL_PATHS={r["original_path"] for r in manifest["files"]};archive=bytearray()
need(len(ORIGINAL_PATHS)==len(manifest["files"]) and all(os.path.isabs(p) for p in ORIGINAL_PATHS),"complete exact ordinary original-file deny set")
for row in packet["parts"]:
    encoded=(package/row["path"]).read_bytes();need(pin(encoded)=={k:row[k] for k in ("bytes","sha256","blob")},"complete encoded segment")
    block=base64.b64decode(b"".join(encoded.split()),validate=True);need(pin(block)==row["raw"],"all raw segment bytes");archive.extend(block)
need(pin(archive)==packet["archive"],"whole original compressed archive")
out=a.output.absolute();need(all(not p.startswith(str(out)+"/") and p!=str(out) for p in ORIGINAL_PATHS),"new restore outside every selected original input");out.mkdir(parents=True,exist_ok=False)
rows={r["path"]:r for r in manifest["files"]};seen=set()
with tarfile.open(fileobj=io.BytesIO(archive),mode="r:xz") as tar:
    for member in tar:
        name=member.name;rel=PurePosixPath(name)
        need(member.isfile() and not rel.is_absolute() and ".." not in rel.parts and str(rel)==name and name in rows and name not in seen,"exact ordinary complete member census")
        row=rows[name];need(member.size==row["bytes"] and member.mode==row["mode"],"original archived extent and mode")
        data=tar.extractfile(member).read();need(pin(data)=={k:row[k] for k in ("bytes","sha256","blob")},"every original member byte")
        target=out/name;target.parent.mkdir(parents=True,exist_ok=True)
        with target.open("xb") as f:f.write(data)
        target.chmod(row["mode"]);need(pin(target.read_bytes())==pin(data) and stat.S_IMODE(target.stat().st_mode)==row["mode"],"complete restored bytes and original mode")
        seen.add(name)
need(seen==set(rows) and len(seen)==packet["file_count"] and sum(r["bytes"] for r in rows.values())==packet["logical_bytes"],"all originals present")
need(AUDIT==dict(process_attempts=0,original_path_read_attempts=0),"zero original-path reads or child processes")
report=dict(status="PASS_ALL_SELECTED_ORIGINAL_BYTES_AND_MODES_RESTORED_WITHOUT_ORIGINAL_PATH",files=len(seen),logical_bytes=packet["logical_bytes"],packet=pin((package/"packet.json").read_bytes()),audit=AUDIT,original_qualification_reexecuted=False)
with (out.parent/(out.name+"-restore-report.json")).open("x") as f:f.write(json.dumps(report,sort_keys=True,indent=2)+"\n")
print(json.dumps(report,sort_keys=True))
