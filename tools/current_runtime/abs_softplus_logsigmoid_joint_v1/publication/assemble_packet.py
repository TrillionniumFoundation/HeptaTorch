"""Assemble the public Joint3892 entry from exact frozen readers and new restoration code."""
import argparse,hashlib,json,os,stat,sys
from pathlib import Path
def pin(raw):return {"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest()}
def encoded(value):return(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
FIELDS=("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns","st_uid","st_gid")
def physical(path):
 s=path.lstat();assert stat.S_ISREG(s.st_mode)and s.st_nlink==1 and not path.is_symlink()
 return {key:str(getattr(s,key))for key in FIELDS}
def save(path,raw):
 path.parent.mkdir(parents=True,exist_ok=True)
 with path.open("xb")as stream:assert stream.write(raw)==len(raw);stream.flush();os.fsync(stream.fileno())
 assert path.read_bytes()==raw
 return pin(raw)
def main():
 ap=argparse.ArgumentParser(allow_abbrev=False)
 for name in ("packet","source-root","payload-report","recovery-report","output-report"):ap.add_argument("--"+name,type=Path,required=True)
 ap.add_argument("--recovery-report-bytes",type=int,required=True);ap.add_argument("--recovery-report-sha256",required=True)
 a=ap.parse_args();assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
 packet=a.packet.resolve(strict=True);root=a.source_root.resolve(strict=True)
 assert packet.is_dir()and not(packet/"EXECUTION_INPUTS.json").exists()
 pins_raw=(root/"source-pins.json").read_bytes();pins=json.loads(pins_raw);observations=[]
 def copy(source,target,want=None):
  before=physical(source);raw=source.read_bytes();assert physical(source)==before
  if want is not None:assert pin(raw)==want,(str(source),pin(raw),want)
  save(packet/target,raw);observations.append({"source":str(source),"target":target,**pin(raw),"physical":before})
 for name in ("run.py","restore.py"):copy(root/name,name,pins[name])
 for name in ("build_payload.py","assemble_packet.py"):copy(root/name,"publication/"+name,pins[name])
 for name in ("evidence/scientific-handoff.json","evidence/qualification-summary.json","README.md"):copy(root/name,name,pins[name])
 save(packet/"publication/SOURCE_INPUTS.json",pins_raw)
 payload=json.loads(a.payload_report.read_bytes());assert payload["status"]=="PASS_SELF_CONTAINED_SCIENTIFIC_PAYLOAD"
 assert(payload["scientific_files"],payload["scientific_bytes"])==(96765,2237663503)
 copy(a.payload_report,"evidence/payload-assembly-report.json")
 copy(a.recovery_report,"evidence/scientific-recovery-report.json",{"bytes":a.recovery_report_bytes,"sha256":a.recovery_report_sha256})
 for row in observations:
  path=Path(row["source"]);assert physical(path)==row["physical"]and pin(path.read_bytes())=={key:row[key]for key in("bytes","sha256")}
 files=[]
 for path in sorted(packet.rglob("*")):
  assert not path.is_symlink()
  if not path.is_file():continue
  physical(path);raw=path.read_bytes();raw.decode("utf-8","strict")
  files.append({"path":path.relative_to(packet).as_posix(),**pin(raw),"git_oid":hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()})
 index={"schema":"heptatorch.abs-softplus-logsigmoid-joint.public-execution-inputs.v1","files":files,"files_excluding_this_index":len(files),"bytes_excluding_this_index":sum(row["bytes"]for row in files)}
 save(packet/"EXECUTION_INPUTS.json",encoded(index))
 result={"status":"PASS_PUBLIC_ENTRY_ASSEMBLY","packet":str(packet),"files":len(files)+1,"bytes":sum(path.stat().st_size for path in packet.rglob("*")if path.is_file()),"execution_index":pin((packet/"EXECUTION_INPUTS.json").read_bytes()),"source_inputs":observations,"new_native_Torch_compiler_execution":False}
 save(a.output_report,encoded(result));print(json.dumps(result,sort_keys=True))
if __name__=="__main__":main()
