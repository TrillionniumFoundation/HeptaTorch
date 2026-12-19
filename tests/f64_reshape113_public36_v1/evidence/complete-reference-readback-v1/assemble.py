#!/usr/bin/env python3
"""Reassemble and independently restore every original reference byte."""
from pathlib import Path,PurePosixPath
import argparse,base64,hashlib,importlib.util,json,stat
INDEX={"bytes":13879,"sha256":"6c27b3e969277dc512e1adb00f9bcad9de2c0040af795be5f722b3e478b58ce3"}
READER={"bytes":6502,"sha256":"d158a8bc4d876ee616c8d9d96c6fcd04cbbd84d9cbd2984eee8dbc7450461547"}
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def read(p):
 s=p.lstat();need(stat.S_ISREG(s.st_mode)and not p.is_symlink()and s.st_nlink==1 and stat.S_IMODE(s.st_mode)==0o644,"regular0644 input");b=p.read_bytes();need(all(getattr(s,k)==getattr(p.lstat(),k)for k in("st_dev","st_ino","st_size","st_mode","st_mtime_ns","st_ctime_ns","st_nlink"))and len(b)==s.st_size,"whole stable input");return b
def main():
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument("--package",type=Path,required=True);p.add_argument("--output",type=Path,required=True);a=p.parse_args();index_raw=read(a.package/"archive-index.json");need(pin(index_raw)==INDEX,"whole frozen index");index=json.loads(index_raw);blocks=[];position=0;seen=set()
 for row in index["parts"]:
  name=PurePosixPath(row["path"]);need(not name.is_absolute()and ".."not in name.parts and str(name)==row["path"]and str(name)not in seen,"unique bounded part");seen.add(str(name));raw=read(a.package/str(name));need(pin(raw)=={k:row[k]for k in("bytes","sha256")}and raw.endswith(b"\n")and raw.count(b"\n")==1,"whole base64 part");block=base64.b64decode(raw[:-1],validate=True);need(pin(block)==dict(bytes=row["decoded_bytes"],sha256=row["chunk_sha256"])and row["version"]==index["file_version"]and row["offset"]==position and row["next_offset"]==position+len(block),"whole same-version contiguous source chunk");position+=len(block);blocks.append(block)
 need(len(blocks)==30 and index["parts"][-1]["eof"]and not any(row["eof"]for row in index["parts"][:-1]),"complete exact thirty chunks");archive=b"".join(blocks);need(pin(archive)==index["archive"],"whole compressed archive");source=read(a.package/"reference_recover.py");need(pin(source)==READER,"whole exact reference reader");a.output.mkdir(parents=True,exist_ok=False);target=a.output/"complete-originals.tar.gz"
 with target.open("xb")as f:f.write(archive)
 target.chmod(0o644);need(read(target)==archive,"whole local archive writeback");spec=importlib.util.spec_from_file_location("complete_actual_reshape24_reference",a.package/"reference_recover.py");R=importlib.util.module_from_spec(spec);spec.loader.exec_module(R);report=R.recover(target,a.output/"reference-originals");report["transport_parts"]=30;report["complete_file_version"]=index["file_version"];report["source_reader"]=READER;report["transport_index"]=INDEX;(a.output/"report.json").write_text(json.dumps(report,sort_keys=True,indent=2)+"\n");need(read(a.package/"archive-index.json")==index_raw and read(a.package/"reference_recover.py")==source,"source reread");print(json.dumps(report,sort_keys=True))
if __name__=="__main__":main()
