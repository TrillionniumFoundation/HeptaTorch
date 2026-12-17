#!/usr/bin/env python3
"""Capture only complete, already-terminal correction source/cold reports as immutable text."""
import gzip,hashlib,json,os,stat,sys,time
from pathlib import Path
OUT=Path("/tmp/HeptaTorch-f64-saved-fix2812-report-capture-v1")
PATHS=[
 "/tmp/HeptaTorch-f64-saved-fix2812-native-v1/report.json",
 "/tmp/HeptaTorch-f64-saved-fix2812-adapter-preflight-v1/report.json",
 "/tmp/HeptaTorch-f64-saved-fix2812-adapter-preflight-v1/shared-source/report.json",
 "/tmp/HeptaTorch-f64-saved-fix2812-adapter-preflight-v1/full105-source/report.json",
 "/tmp/HeptaTorch-f64-saved-fix2812-adapter-preflight-v1/shared-source.stdout",
 "/tmp/HeptaTorch-f64-saved-fix2812-adapter-preflight-v1/shared-source.stderr",
 "/tmp/HeptaTorch-f64-saved-fix2812-adapter-preflight-v1/full105-source.stdout",
 "/tmp/HeptaTorch-f64-saved-fix2812-adapter-preflight-v1/full105-source.stderr"]
def identity(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def read(path):
 p=Path(path);a=p.lstat();assert stat.S_ISREG(a.st_mode)and not p.is_symlink()and a.st_size<8<<20
 raw=p.read_bytes();b=p.lstat();fields=("st_dev","st_ino","st_mode","st_size","st_mtime_ns","st_ctime_ns")
 assert all(getattr(a,k)==getattr(b,k)for k in fields)and len(raw)==a.st_size
 return raw,{k:getattr(a,k)for k in fields}
def main():
 assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
 OUT.mkdir(exist_ok=False);started=time.monotonic()
 assert os.statvfs(OUT).f_bavail*os.statvfs(OUT).f_frsize>=512<<20
 source={};original={}
 for path in PATHS:
  raw,physical=read(path);original[path]=(raw,physical)
  source[path]=dict(**identity(raw),physical=physical,text=raw.decode())
 assert sum(x["bytes"]for x in source.values())<8<<20
 envelope=(json.dumps(dict(schema="heptatorch.f64-saved-fix.report-capture.v1",original_complete_files=source,
   unchanged_original_report_bytes=True,native_executed_here=False,Torch_executed_here=False),sort_keys=True,indent=2)+chr(10)).encode()
 packed=gzip.compress(envelope,mtime=0);assert len(packed)<2<<20 and gzip.decompress(packed)==envelope
 (OUT/"reports.json.gz").write_bytes(packed)
 for path,expected in original.items():assert read(path)==expected
 result=dict(status="PASS_COMPLETE_TERMINAL_REPORT_CAPTURE_ONLY",inputs={p:{k:v[k]for k in("bytes","sha256","physical")}for p,v in source.items()},
   envelope=identity(envelope),archive=identity(packed),elapsed_seconds=time.monotonic()-started,
   all_original_file_bytes_and_physical_identities_unchanged=True,
   native_or_Torch_executed_here=False,numerical_qualification_claimed=False)
 (OUT/"report.json").write_text(json.dumps(result,sort_keys=True,indent=2)+chr(10))
 print(json.dumps({k:result[k]for k in("status","envelope","archive","elapsed_seconds")}),flush=True)
if __name__=="__main__":main()
