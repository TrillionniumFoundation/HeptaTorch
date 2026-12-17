#!/usr/bin/env python3
"""Restore every actual original11 file and original mode using only this Git capsule."""
import argparse,base64,hashlib,io,json,lzma,stat,sys,tarfile
from pathlib import Path,PurePosixPath
HERE=Path(__file__).resolve().parent
def need(ok,message):
 if not ok:raise ValueError(message)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def assemble(parts,expected):
 raw=bytearray()
 for part in parts:
  name=PurePosixPath(part["path"])
  need(not name.is_absolute() and len(name.parts)==1 and name.name==part["path"],"safe fixed Git part")
  text=(HERE/name).read_bytes()
  need(len(text)==part["text_bytes"] and sha(text)==part["text_sha256"],"whole Git part bytes")
  chunk=base64.b64decode(text.strip(),validate=True)
  need(part["offset"]==len(raw) and len(chunk)==part["decoded_bytes"] and sha(chunk)==part["decoded_sha256"],"ordered complete decoded part")
  raw.extend(chunk)
 result=bytes(raw)
 need(len(result)==expected["bytes"] and sha(result)==expected["sha256"],"whole complete transport")
 return result
def decompress(packed,maximum):
 decoder=lzma.LZMADecompressor(format=lzma.FORMAT_XZ)
 raw=decoder.decompress(packed,max_length=maximum+1)
 need(decoder.eof and not decoder.unused_data and len(raw)<=maximum,"one complete bounded XZ stream")
 return raw
def main():
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,"real isolated assertion-enabled restoration")
 p=argparse.ArgumentParser(description=__doc__);p.add_argument("--output",type=Path,required=True);a=p.parse_args()
 out=a.output.absolute();need(not out.exists() and out.resolve()==out,"fresh canonical restore directory")
 original=(HERE/"manifest.json").read_bytes();manifest=json.loads(original);members=manifest["files"]
 need(manifest["schema"]=="heptatorch.generator131.original11.complete-pure-physical.v1"
      and len(members)==manifest["file_count"]==13 and manifest["payload_bytes"]==11147344
      and manifest["actual_pure_exit"]==0 and manifest["original_cases"]==11
      and manifest["frames"]==1715 and manifest["complete_Owner_endpoints"]==3430
      and manifest["actual_reference_processes"]==98 and manifest["actual_kernel_observations"]==33
      and manifest["native_executed"] is False and manifest["Torch_executed"] is False
      and manifest["original131_qualified"] is False,"complete original pure13 scope")
 forbidden={str(Path(row["original_path"]).absolute()) for row in members.values()};attempted=[]
 def audit(event,args):
  if event=="open" and args and isinstance(args[0],str) and str(Path(args[0]).absolute()) in forbidden:
   attempted.append(args[0]);raise RuntimeError("original pure path forbidden")
  if event in {"subprocess.Popen","os.system","os.fork","os.forkpty","os.exec","os.posix_spawn","os.posix_spawnp"}:
   raise RuntimeError("physical restoration starts no child")
 sys.addaudithook(audit)
 archive=manifest["archive"];raw=decompress(assemble(archive["parts"],archive),manifest["payload_bytes"]+len(members)*4096+1048576)
 out.mkdir(parents=True);seen=set()
 with tarfile.open(fileobj=io.BytesIO(raw),mode="r:") as source:
  for member in source:
   name=PurePosixPath(member.name)
   need(not name.is_absolute() and ".." not in name.parts and str(name)==member.name
        and "\\" not in member.name and member.isfile() and member.name in members and member.name not in seen,
        "unique safe complete original member")
   row=members[member.name]
   need(member.mode==row["mode"] and member.size==row["bytes"] and member.uid==member.gid==member.mtime==0,"original complete metadata")
   body=source.extractfile(member).read();need(len(body)==row["bytes"] and sha(body)==row["sha256"],"complete original bytes")
   path=out.joinpath(*name.parts);path.parent.mkdir(parents=True,exist_ok=True)
   with path.open("xb") as target:target.write(body)
   path.chmod(row["mode"]);seen.add(member.name)
  need(all(value==0 for value in raw[source.offset:]),"only canonical zero tar padding")
 need(seen==set(members),"all complete original files")
 for name,row in members.items():
  path=out/name;body=path.read_bytes()
  need(not path.is_symlink() and path.stat().st_nlink==1 and stat.S_IMODE(path.stat().st_mode)==row["mode"]
       and len(body)==row["bytes"] and sha(body)==row["sha256"],"second full physical re-read")
 receipt=json.loads((out/"authority/runner.json").read_bytes());request=json.loads((out/"authority/request.json").read_bytes())
 need(receipt["argv"]==request["argv"] and receipt["exit_code"]==0 and receipt["pid"]==5
      and receipt["started"] and not receipt["forced_cleanup"] and not receipt["cleanup_errors"]
      and not receipt["terminated_process_groups"] and not receipt["running_descendants_after_cleanup"],"complete original real pure terminal")
 for stream in ("stdout","stderr"):
  body=(out/("authority/runner."+stream)).read_bytes()
  need(receipt[stream+"_EOF"] and len(body)==receipt[stream+"_bytes"] and sha(body)==receipt[stream+"_sha256"],"actual full original pure streams")
 pure=json.loads((out/"pure/report.json").read_bytes())
 need(pure["status"]=="PASS_COMPLETE_ORIGINAL11_ASSERTIONS_AND_RAW_OWNER_REPLAY" and pure["cases"]==11
      and pure["frames"]==1715 and pure["complete_Owner_endpoints"]==3430
      and pure["native_executed"] is False and pure["original131_qualified"] is False,"complete original independent pure report")
 need(not attempted and (HERE/"manifest.json").read_bytes()==original,"no original reads and unchanged manifest")
 report=dict(status="PASS_ALL13_COMPLETE_ORIGINAL_PURE_FILES_AND_MODES",files=13,payload_bytes=11147344,
   original_path_read_attempts=attempted,original_actual_pure_exit=0,original_cases=11,frames=1715,
   Owner_endpoints=3430,native_executed=False,new_pure_reexecution_performed=False,original131_qualified=False)
 with out.with_name(out.name+"-restore-report.json").open("x") as target:
  target.write(json.dumps(report,sort_keys=True,indent=2)+"\n")
 print(json.dumps(report,sort_keys=True));return 0
if __name__=="__main__":raise SystemExit(main())
