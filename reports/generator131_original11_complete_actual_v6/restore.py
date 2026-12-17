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
 original_index=(HERE/"index.json").read_bytes();index=json.loads(original_index)
 need(index["schema"]=="heptatorch.generator131.original11.complete-transport.v1","fixed complete transport schema")
 manifest_raw=decompress(assemble(index["manifest"]["parts"],index["manifest"]["compressed"]),index["manifest"]["bytes"])
 need(len(manifest_raw)==index["manifest"]["bytes"] and sha(manifest_raw)==index["manifest"]["sha256"],"whole original manifest")
 manifest=json.loads(manifest_raw);members=manifest["files"]
 need(manifest["schema"]=="heptatorch.generator131.original11.complete-physical.v1"
      and manifest["file_count"]==len(members)==21486 and manifest["payload_bytes"]==214963389
      and manifest["native_actual_exit"]==0 and manifest["original_native_cases"]==11
      and manifest["original_native_frames"]==1715 and manifest["original_native_values"]==121611
      and manifest["independent_pure_replay_complete"] is False and manifest["original131_qualified"] is False,
      "exact complete original native11 scope")
 forbidden={str(Path(row["original_path"]).absolute()) for row in members.values()}
 attempted=[]
 def audit(event,args):
  if event=="open" and args and isinstance(args[0],(str,bytes)):
   path=str(Path(args[0]).absolute())
   if path in forbidden:
    attempted.append(path);raise RuntimeError("original input read forbidden in Git-only restoration")
  if event in {"subprocess.Popen","os.system","os.fork","os.forkpty","os.exec","os.posix_spawn","os.posix_spawnp"}:
   raise RuntimeError("restoration starts no subprocess")
 sys.addaudithook(audit)
 archive=manifest["archive"];packed=assemble(archive["parts"],archive)
 raw=decompress(packed,manifest["payload_bytes"]+len(members)*4096+1048576)
 out.mkdir(parents=True);seen=set()
 with tarfile.open(fileobj=io.BytesIO(raw),mode="r:") as source:
  for member in source:
   name=PurePosixPath(member.name)
   need(not name.is_absolute() and ".." not in name.parts and str(name)==member.name
        and "\\" not in member.name and member.isfile() and member.name in members
        and member.name not in seen,"unique declared safe regular member")
   row=members[member.name]
   need(member.size==row["bytes"] and member.mode==row["mode"] and member.uid==member.gid==member.mtime==0,
        "exact original member metadata")
   body=source.extractfile(member).read()
   need(len(body)==row["bytes"] and sha(body)==row["sha256"],"complete original member bytes")
   path=out.joinpath(*name.parts);path.parent.mkdir(parents=True,exist_ok=True)
   with path.open("xb") as stream:stream.write(body)
   path.chmod(row["mode"]);seen.add(member.name)
  need(all(value==0 for value in raw[source.offset:]),"only zero canonical tar padding")
 need(seen==set(members),"all original files restored")
 for name,row in members.items():
  path=out/name;body=path.read_bytes()
  need(not path.is_symlink() and path.stat().st_nlink==1 and stat.S_IMODE(path.stat().st_mode)==row["mode"]
       and len(body)==row["bytes"] and sha(body)==row["sha256"],"second complete read of every original byte and mode")
 need(not attempted and (HERE/"index.json").read_bytes()==original_index,"Git-only complete read without original access")
 (out/"complete-original-manifest.json").write_bytes(manifest_raw)
 report=dict(status="PASS_ALL21486_COMPLETE_ORIGINAL11_FILES_AND_MODES_FROM_GIT_CAPSULE",
  files=len(members),payload_bytes=manifest["payload_bytes"],manifest_sha256=sha(manifest_raw),
  original_path_read_attempts=attempted,native11_actual_exit=0,original_native_cases=11,
  native_executed=False,independent_pure_replay_complete=False,original131_qualified=False,original35_qualified=False)
 with out.with_name(out.name+"-restore-report.json").open("x") as stream:
  stream.write(json.dumps(report,sort_keys=True,indent=2)+"\n")
 print(json.dumps(report,sort_keys=True));return 0
if __name__=="__main__":raise SystemExit(main())
