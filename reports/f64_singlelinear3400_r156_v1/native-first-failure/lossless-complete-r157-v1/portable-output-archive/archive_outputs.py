#!/usr/bin/env python3
"""Package existing successful data-reader outputs without executing subjects."""
import argparse,base64,gzip,hashlib,io,json,os,stat,sys,tarfile,zlib
from pathlib import Path
AUDIT={"process_attempts":0,"network_attempts":0,"Torch_import_attempts":0}
def audit(event,args):
 if event.startswith("subprocess.") or event in ("os.system","os.fork","os.forkpty","os.posix_spawn","os.exec"):
  AUDIT["process_attempts"]+=1;raise RuntimeError("data archive refuses execution")
 if event.startswith("socket."):
  AUDIT["network_attempts"]+=1;raise RuntimeError("data archive refuses network")
 if event=="import" and args and (args[0]=="torch" or args[0].startswith("torch.")):
  AUDIT["Torch_import_attempts"]+=1;raise RuntimeError("data archive refuses Torch")
sys.addaudithook(audit)
def need(value,label):
 if not value:raise ValueError(label)
def pin(raw):return {"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest()}
def encode(v):return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def read(path):
 s=path.lstat();need(stat.S_ISREG(s.st_mode) and s.st_nlink==1 and s.st_size<=16*1024*1024,"bounded regular file")
 with path.open("rb") as f:raw=f.read(s.st_size+1);need(f.read(1)==b"","whole file EOF")
 q=path.lstat();need((s.st_dev,s.st_ino,s.st_size,s.st_mode,s.st_mtime_ns,s.st_ctime_ns)==(q.st_dev,q.st_ino,q.st_size,q.st_mode,q.st_mtime_ns,q.st_ctime_ns) and len(raw)==s.st_size,"stable whole read")
 return raw,stat.S_IMODE(s.st_mode)
def write(path,raw):
 with path.open("xb") as f:f.write(raw)
 need(read(path)[0]==raw,"whole created file readback")
 return pin(raw)
def main():
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument("--config",type=Path,required=True);p.add_argument("--sha256",required=True);a=p.parse_args()
 raw,_=read(a.config);need(pin(raw)["sha256"]==a.sha256,"whole config");C=json.loads(raw)
 need(pin(read(Path(__file__))[0])==C["copier"],"whole source")
 root=Path(C["source_root"]);out=Path(C["output_root"])
 need(root.is_absolute() and out.is_absolute() and root not in out.parents,"separate output")
 out.mkdir(mode=0o700,exist_ok=False)
 expected=C["files"];names=sorted(expected)
 need(len(names)==164 and {f"records/record-{i:03d}.json.gz" for i in range(160)}<=set(names),"all160 complete records")
 actual=sorted(str(p.relative_to(root)) for p in root.rglob("*") if p.is_file())
 need(actual==names and not any(p.is_symlink() for p in root.rglob("*")),"complete exact source tree")
 data={};rows=[]
 for name in names:
  b,mode=read(root/name);need(pin(b)==expected[name],"whole fixed source file "+name)
  data[name]=b;rows.append({"path":name,"mode":mode,**pin(b)})
 need(json.loads(data["report.json"])["status"]=="PASS_COMPLETE_FAILED_NATIVE160_REPORT_LOSSLESS_DATA_READBACK","actual successful data reader")
 raw_tar=io.BytesIO()
 with tarfile.open(fileobj=raw_tar,mode="w",format=tarfile.USTAR_FORMAT) as archive:
  for row in rows:
   t=tarfile.TarInfo(row["path"]);t.size=row["bytes"];t.mode=row["mode"];t.uid=t.gid=0;t.uname=t.gname="";t.mtime=0
   archive.addfile(t,io.BytesIO(data[row["path"]]))
 uncompressed=raw_tar.getvalue();need(len(uncompressed)<=16*1024*1024,"bounded complete tar")
 packed=gzip.compress(uncompressed,compresslevel=9,mtime=0);archive_pin=write(out/"complete-readback.tar.gz",packed)
 dec=zlib.decompressobj(16+zlib.MAX_WBITS);back=dec.decompress(packed,16*1024*1024+1);back+=dec.flush()
 need(dec.eof and not dec.unused_data and not dec.unconsumed_tail and back==uncompressed,"whole tar gzip CRC EOF and bytes")
 with tarfile.open(fileobj=io.BytesIO(back),mode="r:") as archive:
  members=archive.getmembers();need([m.name for m in members]==names,"whole exact member sequence")
  for m,row in zip(members,rows):
   need(m.isfile() and m.mode==row["mode"] and m.size==row["bytes"],"whole member mode and length")
   with archive.extractfile(m) as f:b=f.read();need(f.read(1)==b"","member EOF")
   need(b==data[m.name],"whole recovered member bytes")
 parts=[]
 for number,offset in enumerate(range(0,len(packed),65536)):
  b=packed[offset:offset+65536];text=base64.b64encode(b)+b"\n";name=f"part-{number:03d}.base64"
  p=write(out/name,text);need(base64.b64decode(text.strip(),validate=True)==b,"base64 whole chunk")
  parts.append({"path":name,"offset":offset,"chunk":pin(b),"encoded":p})
 for name in names:need(read(root/name)[0]==data[name],"all source bytes unchanged")
 manifest={"schema":"heptatorch.failed160.complete-data-output-archive.r157.v1","status":"PASS_ALL164_DATA_READER_OUTPUTS_ARCHIVED","source_root":str(root),"files":rows,"files_count":len(rows),"file_bytes":sum(r["bytes"] for r in rows),"archive":archive_pin,"raw_tar":pin(uncompressed),"chunks":parts,"all_members_bytes_and_modes_recovered":True,"original_runtime_or_reference_reexecuted":False,"audit":AUDIT}
 need(all(v==0 for v in AUDIT.values()),"zero subject/process/network/Torch")
 report_pin=write(out/"report.json",encode(manifest))
 print(json.dumps({"status":manifest["status"],"files":len(rows),"chunks":len(parts),"archive":archive_pin,"report":report_pin},sort_keys=True))
if __name__=="__main__":raise SystemExit(main())
