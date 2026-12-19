#!/usr/bin/env python3
"""Recover the exact original gzip and original945 transport chunks from publication chunks."""
import argparse,base64,hashlib,json,stat,sys,zlib
from pathlib import Path
INDEX={"bytes":792343,"sha256":"b5ec0bcddab1da18b7d16677fbc6bbb3051a4cc1a7cbf806dd0d1524b591d2cf"}
INDEX_GZIP={"bytes":133626,"sha256":"0c12f573c0a962b342aae8d642539dc954c209a613e010df3c2323358ffb6540"}
ARCHIVE={"bytes":42492110,"sha256":"27e07d13e4052b59c30fd7ba1d5a2fabdb532d86ab04f447829c60b250aaaef8"}
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def ident(s):return [s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
def read(p):
 a=p.lstat();need(stat.S_ISREG(a.st_mode) and not p.is_symlink() and a.st_nlink==1 and stat.S_IMODE(a.st_mode)==0o644,"ordinary publication file")
 raw=p.read_bytes();need(ident(a)==ident(p.lstat()) and len(raw)==a.st_size,"whole stable file");return raw
def decode(text):
 need(text.endswith(b"\n") and b"\n" not in text[:-1],"one base64 line")
 raw=base64.b64decode(text[:-1],validate=True);need(base64.b64encode(raw)+b"\n"==text,"canonical base64");return raw
def save(p,raw):
 with p.open("xb") as f:f.write(raw)
 p.chmod(0o644);need(read(p)==raw,"whole saved output")
def main():
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"isolated publication preparation")
 ap=argparse.ArgumentParser(allow_abbrev=False);ap.add_argument("--package",type=Path,required=True);ap.add_argument("--output",type=Path,required=True);a=ap.parse_args()
 need(not a.output.exists() and not a.output.is_symlink(),"new independent transport output")
 compressed=decode(read(a.package/"index.json.gz.b64"));need(pin(compressed)==INDEX_GZIP,"entire original index gzip")
 z=zlib.decompressobj(31);iraw=z.decompress(compressed)+z.flush();need(z.eof and not z.unused_data and not z.unconsumed_tail and pin(iraw)==INDEX,"index CRC/EOF/full raw identity")
 original=json.loads(iraw);need(original["archive_gzip"]==ARCHIVE and len(original["parts"])==945,"original full transport index")
 publication=json.loads(read(a.package/"publication-parts.json"))
 need(publication["schema"]=="heptatorch.complete-original-gzip-publication-parts.v1" and publication["original_archive_gzip"]==ARCHIVE and publication["original_index"]==INDEX and publication["original_transport_parts"]==945 and len(publication["parts"])==71,"explicit reversible publication partition")
 names={f"archive-part-{i:04d}.b64" for i in range(71)}
 need({p.name for p in a.package.glob("archive-part-*.b64")}==names,"exact71 publication parts")
 a.output.mkdir();parts=a.output/"parts";parts.mkdir();save(a.output/"index.json",iraw)
 gzip_path=a.output/"complete-originals.json.gz";digest=hashlib.sha256();offset=0
 with gzip_path.open("xb") as f:
  for i,row in enumerate(publication["parts"]):
   need(row["path"]==f"archive-part-{i:04d}.b64" and row["offset"]==offset and row["decoded"]["bytes"]==(600000 if i<70 else 492110),"complete ordered new partition")
   text=read(a.package/row["path"]);need(pin(text)==row["text"] and len(text)<=1048576,"full <=1MiB publication part")
   raw=decode(text);need(pin(raw)==row["decoded"],"entire decoded part")
   f.write(raw);digest.update(raw);offset+=len(raw)
 gzip_path.chmod(0o644);need(dict(bytes=offset,sha256=digest.hexdigest())==ARCHIVE,"whole original gzip unchanged by repartition")
 with gzip_path.open("rb") as f:
  for i,row in enumerate(original["parts"]):
   need(row["path"]==f"part-{i:04d}.b64" and row["offset"]==45000*i,"original complete partition")
   raw=f.read(45000);need(pin(raw)==row["decoded"],"each original decoded chunk")
   text=base64.b64encode(raw)+b"\n";need(pin(text)==row["text"],"every original full transport text")
   save(parts/row["path"],text)
  need(not f.read(1),"whole original EOF")
 report=dict(schema="heptatorch.complete-original-publication-unpartition.v1",status="PASS_EXACT_ORIGINAL_GZIP_AND_ALL_945_TRANSPORT_PARTS",publication_parts=71,original_parts=945,archive_gzip=ARCHIVE,index=INDEX,original_gzip_recompressed=False,original_bytes_changed=False,producer_executed=False,Torch_executed=False,native_executed=False)
 save(a.output/"report.json",(json.dumps(report,sort_keys=True,indent=2)+"\n").encode());print(json.dumps(report),flush=True)
if __name__=="__main__":main()
