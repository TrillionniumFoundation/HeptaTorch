#!/usr/bin/env python3
"""Restore only the exact archived bytes/modes; original identities remain historical."""
import argparse,base64,hashlib,json,os,stat,zlib
from pathlib import Path
INDEX=dict(bytes=624246,sha256="12a9b005742ec970d40e727ff82811cf85ca2964344259a67d6673db59cd69f3")
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def main():
 ap=argparse.ArgumentParser(allow_abbrev=False);ap.add_argument("--package",type=Path,required=True);ap.add_argument("--output",type=Path,required=True);a=ap.parse_args();os.umask(0o022)
 raw=(a.package/"archive-index.json").read_bytes();need(pin(raw)==INDEX,"exact entire archive index");index=json.loads(raw)
 chunks=[];at=0
 for row in index["parts"]:
  text=(a.package/row["path"]).read_bytes();need(pin(text)==row["encoded"] and text.endswith(b"\n"),"complete encoded part")
  b=base64.b64decode(text[:-1],validate=True);need(pin(b)==row["raw"] and row["offset"]==at,"complete contiguous raw part");chunks.append(b);at+=len(b)
 compressed=b"".join(chunks);need(pin(compressed)==index["archive"],"complete original gzip")
 d=zlib.decompressobj(16+zlib.MAX_WBITS);payload=d.decompress(compressed)+d.flush();need(d.eof and not d.unused_data and not d.unconsumed_tail and pin(payload)==index["uncompressed"],"complete gzip CRC/EOF and whole payload")
 data=json.loads(payload);need(data["schema"]=="heptatorch.complete-original-deduplicated-files.v1" and data["files"]==index["files"],"whole original records")
 need(len(data["files"])==index["file_count"]==1225 and len(data["blobs"])==index["blob_count"]==465,"all original records and blobs")
 need(len({r["path"] for r in data["files"]})==len(data["files"]) and {r["sha256"] for r in data["files"]}==set(data["blobs"]),"unique closed original member/blob coverage")
 decoded={}
 for sha,text in data["blobs"].items():
  b=base64.b64decode(text,validate=True);need(hashlib.sha256(b).hexdigest()==sha,"complete decoded blob SHA");decoded[sha]=b
 a.output.mkdir(parents=True,exist_ok=False);root=a.output/"original";root.mkdir();materialized=0
 for row in data["files"]:
  rel=Path(row["path"]);need(not rel.is_absolute() and ".." not in rel.parts and "\\" not in row["path"],"safe exact archive member")
  b=decoded[row["sha256"]];need(pin(b)=={k:row[k] for k in ("bytes","sha256")},"whole member bytes")
  p=root/rel;p.parent.mkdir(parents=True,exist_ok=True)
  with p.open("xb") as f:f.write(b)
  p.chmod(row["mode"]);s=p.lstat();need(stat.S_ISREG(s.st_mode) and not p.is_symlink() and s.st_nlink==1 and stat.S_IMODE(s.st_mode)==row["mode"] and p.read_bytes()==b,"actual restored ordinary complete bytes/mode")
  materialized+=len(b)
 need({p.relative_to(root).as_posix() for p in root.rglob("*") if p.is_file()}=={r["path"] for r in data["files"]},"complete restored population")
 need(materialized==index["materialized_bytes"],"complete materialized extent")
 pair=json.loads((root/"actual/native-v2/build/paired.json").read_bytes());outer=json.loads((root/"actual/native-v2/report.json").read_bytes())
 need(pin((root/"actual/native-v2/build/paired.json").read_bytes())==outer["paired_report"],"whole original outer/pair relationship")
 for row in pair["products"]:
  p=root/"actual/native-v2/build/native-first"/row["path"];q=root/"actual/native-v2/build/native-second"/row["path"]
  need(p.read_bytes()==q.read_bytes() and pin(p.read_bytes())=={k:row[k] for k in ("bytes","sha256")} and stat.S_IMODE(p.stat().st_mode)==stat.S_IMODE(q.stat().st_mode)==row["mode"],"all66 complete restored pair products")
 report=dict(schema="heptatorch.scalar67.actual-full-archive-reassembly.v1",status="PASS_ACTUAL_COMPLETE_ARCHIVE_REASSEMBLY",archive=index["archive"],uncompressed=index["uncompressed"],index=INDEX,files=1225,blobs=465,parts=len(index["parts"]),materialized_bytes=materialized,paired_products=66,native=pair["native"],source=pair["source"],original_physical_identities_preserved_as_records=True,restored_files_are_new_physical_objects=True,compiler_executed=False,native_executed=False,Torch_executed=False,numerical_qualification_granted=False)
 with (a.output/"report.json").open("x") as f:f.write(json.dumps(report,sort_keys=True,indent=2)+"\n")
 print(json.dumps(report,sort_keys=True))
if __name__=="__main__":main()
