#!/usr/bin/env python3
"""Stream every complete archived original; do not open any original payload tree."""
import argparse,hashlib,importlib.util,json,lzma,os,sys,tarfile
from pathlib import Path
HERE=Path(__file__).resolve().parent
raw=(HERE/"common.py").read_bytes()
if hashlib.sha256(raw).hexdigest()!="a2ae30cea112c9baa8678aaf970ca01d63e11b7255e885ff4c8958c75c10b471":raise ValueError("whole common")
spec=importlib.util.spec_from_file_location("retained48_archive_verifier_common",HERE/"common.py")
C=importlib.util.module_from_spec(spec);spec.loader.exec_module(C)
def main():
 p=argparse.ArgumentParser(allow_abbrev=False)
 p.add_argument("--packet",type=Path,required=True);p.add_argument("--manifest-sha256",required=True);p.add_argument("--report",type=Path,required=True)
 a=p.parse_args();C.need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"actual -I -S -B")
 packet=a.packet.resolve(strict=True);raw=C.read(packet/"manifest.json")
 C.need(hashlib.sha256(raw).hexdigest()==a.manifest_sha256,"whole caller-fixed index")
 manifest=json.loads(raw);archive=packet/manifest["archive"]["name"]
 archive_before=C.identity(archive);C.need(C.simple(archive_before)==C.simple(manifest["archive"]),"entire compressed packet")
 roots=tuple(manifest["original_roots"].values());violations=[]
 def audit(event,args):
  if event=="subprocess.Popen" or event in ("os.system","os.exec") or event.startswith(("os.spawn","os.posix_spawn","os.fork")):
   violations.append(event);raise RuntimeError("archive verifier cannot start children")
  if event=="import" and str(args[0]).split(".")[0]=="torch":
   violations.append(event);raise RuntimeError("archive verifier cannot import Torch")
  if event=="open" and isinstance(args[0],(str,bytes)):
   path=os.path.abspath(os.fsdecode(args[0]))
   if any(path==root or path.startswith(root+os.sep) for root in roots):
    violations.append(path);raise RuntimeError("original payload reads forbidden")
 sys.addaudithook(audit)
 rows=manifest["files"]
 C.need(len(rows)==manifest["files_count"] and len({x["archive_path"] for x in rows})==len(rows)
     and len({x["original_path"] for x in rows})==len(rows),"entire unique member population")
 verified={}
 with lzma.open(archive,"rb") as decoded:
  with tarfile.open(fileobj=decoded,mode="r|") as tar:
   for row in rows:
    member=tar.next()
    C.need(member is not None and member.isfile() and not member.issym() and not member.islnk()
        and member.name==row["archive_path"] and member.size==row["bytes"] and member.mode==row["mode"],"whole ordered regular member and mode")
    stream=tar.extractfile(member);sha=hashlib.sha256();count=0
    while block:=stream.read(1048576):sha.update(block);count+=len(block)
    C.need(count==row["bytes"] and sha.hexdigest()==row["sha256"],"every original byte through member EOF")
    verified[row["original_path"]]=dict(bytes=count,sha256=sha.hexdigest(),mode=member.mode)
   C.need(tar.next() is None,"no unindexed member")
   while block:=tar.fileobj.read(1048576):C.need(not any(block),"only tar zero padding to decoded EOF")
  C.need(decoded.read()==b"","complete XZ footer and EOF")
 C.need(C.identity(archive)==archive_before and C.read(packet/"manifest.json")==raw and not violations,"all packet inputs unchanged")
 report=dict(status="PASS_COMPLETE_RETAINEDVIEW160_ALL_ARCHIVED_BYTES_MODES_NO_ORIGINAL_READS",
     files=len(rows),logical_bytes=sum(x["bytes"] for x in rows),originals=verified,
     original_payload_paths_read=False,original_roots_denied=roots,children_started=0,Torch_executed=False,
     native_executed=False,numerical_qualification_replayed=False,audit_violations=violations,
     archive=C.simple(archive_before),manifest_sha256=a.manifest_sha256)
 C.save(a.report,report)
 print(json.dumps({k:report[k] for k in ("status","files","logical_bytes","original_payload_paths_read","children_started")},sort_keys=True),flush=True)
if __name__=="__main__":main()
