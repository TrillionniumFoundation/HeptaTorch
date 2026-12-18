#!/usr/bin/env python3
"""Preserve complete finished BF16 diagnostic reports without numerical execution."""
import gzip,hashlib,json,os,stat,sys,traceback,zlib
from pathlib import Path
OUT=Path("/tmp/heptatorch-bf16-empty-original-pack-c10d-v1")
INPUTS=[
 ("empty",Path("/tmp/heptatorch-bf16-empty-view-boundaries-c10d-v1/report.json"),228,
  "021f97ed26243a0af2bf11f58c80c6934ea265df2bdcfe7f19f61ff0c22cdf4f"),
 ("nod",Path("/tmp/heptatorch-bf16-empty-nod-boundaries-c10d-v1/report.json"),120,None)]
def need(ok,message):
 if not ok:raise ValueError(message)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def identity(path):
 s=path.lstat();need(stat.S_ISREG(s.st_mode)and s.st_nlink==1 and path.resolve(strict=True)==path,"regular canonical file")
 return {k:getattr(s,k)for k in ("st_dev","st_ino","st_mode","st_size","st_mtime_ns","st_ctime_ns","st_nlink")}
def save(path,raw):
 with path.open("xb")as f:f.write(raw)
def main():
 need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"stdlib-only isolation")
 OUT.mkdir();source=Path(__file__).resolve();source_before=source.read_bytes();save(OUT/"executed.py",source_before)
 rows=[]
 for name,path,count,expected in INPUTS:
  before=identity(path);raw=path.read_bytes();need(identity(path)==before,"stable entire original")
  digest=sha(raw);need(expected is None or digest==expected,"previous complete empty original")
  report=json.loads(raw);need(report["status"].startswith("PASS_")and len(report["cases"])==count
   and report["cases_count"]==count and not report["native_HIA_executed"]and
   report["all_recorded_inputs_unchanged"],"one completed original finite report")
  packed=gzip.compress(raw,compresslevel=9,mtime=0)
  need(gzip.decompress(packed)==raw,"whole gzip round-trip and checksum")
  target=OUT/(name+"-report.json.gz");save(target,packed)
  reread=target.read_bytes();need(reread==packed and gzip.decompress(reread)==raw,"complete written archive EOF")
  need(identity(path)==before and path.read_bytes()==raw,"original unchanged after archive")
  rows.append(dict(name=name,source=str(path),raw_bytes=len(raw),raw_sha256=digest,
   raw_crc32=zlib.crc32(raw)&0xffffffff,source_physical=before,archive=str(target),
   archive_bytes=len(packed),archive_sha256=sha(packed),cases=count,all_original_bytes_preserved=True))
 need(source.read_bytes()==source_before,"executed packaging source unchanged")
 result=dict(status="PASS_COMPLETE_EXISTING_BF16_ORIGINALS_PRESERVED_ONLY",files=rows,
  numerical_jobs_started=0,Torch_imported=False,HIA_executed=False,source_sha256=sha(source_before))
 save(OUT/"report.json",(json.dumps(result,sort_keys=True,indent=2)+"\n").encode())
 print(json.dumps(result),flush=True)
 return 0
if __name__=="__main__":raise SystemExit(main())
