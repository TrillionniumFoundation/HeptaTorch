"""Restore the complete 51-file offline div48 proof from its exact published parts."""
import argparse,base64,hashlib,io,json,os,stat,tarfile,zlib
from pathlib import Path,PurePosixPath
MANIFEST=dict(bytes=9501,sha256="b7def1b0ded97fb59256a3a2971eac699d86a942a45dff3fa1854d8e8e867c30")
def need(x,m):
 if not x:raise ValueError(m)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def read(path):
 first=path.lstat();need(stat.S_ISREG(first.st_mode) and first.st_nlink==1,"regular single-link input")
 raw=path.read_bytes();last=path.lstat()
 need((first.st_dev,first.st_ino,first.st_size,first.st_mtime_ns,first.st_ctime_ns,first.st_mode,first.st_nlink)==
      (last.st_dev,last.st_ino,last.st_size,last.st_mtime_ns,last.st_ctime_ns,last.st_mode,last.st_nlink)
      and len(raw)==first.st_size,"complete stable input")
 return raw
def main():
 p=argparse.ArgumentParser();p.add_argument("--archive",type=Path,required=True);p.add_argument("--output",type=Path,required=True);a=p.parse_args()
 need(not a.output.exists(),"fresh restoration directory")
 raw=read(a.archive/"portable-manifest.json");need(pin(raw)==MANIFEST,"whole exact published manifest")
 m=json.loads(raw);need(m["output_files"]==len(m["files"])==51 and m["output_bytes"]==9767039 and len(m["parts"])==5,"exact full report population")
 inputs={"portable-manifest.json":MANIFEST};fragments=[];position=0
 for row in m["parts"]:
  name=PurePosixPath(row["path"]);need(str(name)==row["path"] and name.parts[0]=="parts" and len(name.parts)==2 and row["base64_offset"]==position,"exact complete fragment order")
  data=read(a.archive/str(name));need(pin(data)=={k:row[k] for k in ("bytes","sha256")} and data.endswith(b"\n"),"whole fragment bytes")
  text=data[:-1].decode("ascii");need("\n" not in text and "\r" not in text,"canonical complete base64 fragment")
  fragments.append(text);position+=len(text);inputs[str(name)]=pin(data)
 packed=base64.b64decode("".join(fragments),validate=True)
 need(pin(packed)==m["complete_gzip"],"entire reconstructed gzip")
 d=zlib.decompressobj(16+zlib.MAX_WBITS);tar=d.decompress(packed,9809921)
 need(d.eof and not d.unused_data and not d.unconsumed_tail,"one bounded complete gzip with CRC/EOF")
 tar+=d.flush();need(pin(tar)==m["complete_tar"] and len(tar)==9809920,"whole exact tar bytes")
 members={}
 with tarfile.open(fileobj=io.BytesIO(tar),mode="r:") as tf:
  last_end=0
  for item in tf:
   name=PurePosixPath(item.name);need(len(name.parts)==1 and str(name)==item.name and name.name not in ("",".","..") and item.isfile() and not item.linkname,"only regular expected top-level report names")
   need(item.name not in members and item.name in m["files"],"no duplicate or unexpected reports")
   data=tf.extractfile(item).read();need(len(data)==item.size and dict(**pin(data),mode=item.mode)==m["files"][item.name] and item.mode==0o600,"every complete original report and mode")
   members[item.name]=data;last_end=(item.offset_data+item.size+511)//512*512
  need(tar[last_end:] and not any(tar[last_end:]),"complete zero-filled terminal tar blocks")
 need(set(members)==set(m["files"]),"every original complete report restored")
 a.output.mkdir(mode=0o700,parents=True);out=a.output/"artifacts";out.mkdir(mode=0o700)
 for name,data in members.items():
  path=out/name;fd=os.open(path,os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600)
  with os.fdopen(fd,"wb") as f:f.write(data)
  need(read(path)==data and stat.S_IMODE(path.lstat().st_mode)==0o600,"every restored byte and mode reread")
 for name,want in inputs.items():need(pin(read(a.archive/name))==want,"all complete published inputs reread")
 report=dict(status="PASS_ALL51_COMPLETE_PHYSICAL_REPORTS_RESTORED_FROM_PUBLISHED_PARTS",inputs=inputs,files=m["files"],complete_tar=m["complete_tar"],complete_gzip=m["complete_gzip"],output_bytes=sum(len(x) for x in members.values()),original_runtime_or_reference_or_replay_rerun=False)
 data=(json.dumps(report,indent=2,sort_keys=True)+"\n").encode();(a.output/"report.json").write_bytes(data);need(read(a.output/"report.json")==data,"whole restoration report reread")
 print(json.dumps(dict(status=report["status"],files=51,output_bytes=report["output_bytes"],report=pin(data)),sort_keys=True))
if __name__=="__main__":main()
