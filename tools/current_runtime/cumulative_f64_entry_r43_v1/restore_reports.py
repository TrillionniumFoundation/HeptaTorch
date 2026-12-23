#!/usr/bin/env python3
"""Restore complete selected frozen reports without executing native workloads."""
import argparse,base64,hashlib,io,json,lzma,sys,tarfile,types
from pathlib import Path
HERE=Path(__file__).absolute().parent
INDEX_SHA256="b4286f5b194735baa978f4ce3283437f51475ed2dd0ea756e5bfb2542bb42b0b"
BUILD_SHA256="796e2135d64c68b16461c5230334795e4b82f25170a5a69e042e96f46e98921c"
def main():
 assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument("--output",type=Path,required=True);a=p.parse_args()
 b=(HERE/"public/build.py").read_bytes();assert hashlib.sha256(b).hexdigest()==BUILD_SHA256
 m=types.ModuleType("fixed_cumulative_source_reader");m.__file__=str(HERE/"public/build.py");exec(compile(b,m.__file__,"exec"),m.__dict__)
 output=m.clean(a.output.absolute());m.require(not output.exists(),"absent report destination")
 index=json.loads(m.read(HERE/"qualification/INPUTS.json",INDEX_SHA256));m.require(index["schema"]=="heptatorch.cumulative.frozen-report-archive.r43.v1","fixed evidence schema")
 text=[]
 for part in index["parts"]:
  raw=m.read(m.relative(HERE,part["path"]),part);m.require(raw.endswith(b"\n")and b"\n"not in raw[:-1],"one canonical base64 line");text.append(raw[:-1])
 compressed=base64.b64decode(b"".join(text),validate=True);m.require(m.pin(compressed)==index["compressed"],"whole compressed reports")
 d=lzma.LZMADecompressor();raw=d.decompress(compressed,max_length=index["tar"]["bytes"]+1);m.require(d.eof and not d.unused_data and m.pin(raw)==index["tar"],"whole one-stream reports archive")
 output.mkdir(parents=True,mode=0o700)
 with tarfile.open(fileobj=io.BytesIO(raw),mode="r:")as archive:
  entries=archive.getmembers();m.require(len(entries)==index["count"]and[i.name for i in entries]==sorted(index["members"]),"exact report membership")
  for i in entries:
   e=index["members"][i.name];m.require(i.isfile()and not i.pax_headers and i.size==e["bytes"]and i.mode==e["mode"]==0o600 and i.uid==i.gid==i.mtime==0 and i.uname==i.gname=="","ordinary deterministic report")
   value=archive.extractfile(i).read();m.require(m.pin(value)=={k:e[k]for k in("bytes","sha256")}and hashlib.sha1(b"blob "+str(len(value)).encode()+b"\0"+value).hexdigest()==e["git_blob"],"complete report bytes and Git identity");m.write(m.relative(output,i.name),value)
 m.require(m.membership(output)==sorted(index["members"]),"all restored report members");m.stable()
 print(json.dumps({"status":"PASS_COMPLETE_SELECTED_REPORT_RESTORE","files":index["count"],"bytes":index["uncompressed_bytes"],"output":str(output),"native_processes":0,"full_raw_history_included":False},sort_keys=True))
if __name__=="__main__":main()
