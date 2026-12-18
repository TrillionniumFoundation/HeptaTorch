#!/usr/bin/env python3
"""Preserve every original failed frozen216 file without executing native or Torch."""
import gzip,hashlib,json,lzma,os,stat,sys,zipfile
from pathlib import Path
ROOT=Path('/tmp/heptatorch-typed-overlap-viewbounds216-native2954-c10d-v1')
OUT=Path('/tmp/heptatorch-viewbounds216-original2954-failure-custody-c10d-v1')
def need(ok,message):
 if not ok:raise AssertionError(message)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def enc(value):return (json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def stable(path):
 need(path.resolve(strict=True)==path,'canonical original path')
 a=path.lstat();need(stat.S_ISREG(a.st_mode) and a.st_nlink==1,'one regular original file')
 raw=path.read_bytes();b=path.lstat();fields=('st_dev','st_ino','st_size','st_mode','st_mtime_ns','st_ctime_ns','st_nlink')
 need(all(getattr(a,k)==getattr(b,k)for k in fields),'original input stable')
 return raw,dict(**pin(raw),mode=stat.S_IMODE(a.st_mode),physical={k:getattr(a,k)for k in fields})
def main():
 need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and __debug__,'isolated flags')
 need(os.statvfs(ROOT).f_bavail*os.statvfs(ROOT).f_frsize>=20*(1<<30),'retain original free floor')
 OUT.mkdir(exist_ok=False)
 raw,actual_pin=stable(ROOT/'full216/actual/report.json')
 need(actual_pin['bytes']==943685 and actual_pin['sha256']=='707767f4a72a2e7c0c1212d2656bce20533fba2166e8917568432e14b1cc388f','entire pinned original failed216 report')
 actual=json.loads(raw);need(actual['cases']==6 and actual['planned_cases']==216 and actual['planned_backward_calls']==648 and len(actual['failures'])==1 and actual['failures'][0]['id']=='d5-pair_collision-before_base_scalar-positive_integers' and actual['complete216_reference_population_passed']is False,'complete original failed216 population')
 gzip_raw=gzip.compress(raw,compresslevel=9,mtime=0);(OUT/'actual-report.json.gz').write_bytes(gzip_raw)
 need(gzip.decompress(gzip_raw)==raw,'whole actual report compression CRC/EOF')
 bound_raw,bound_pin=stable(ROOT/'full216/report.json');bound=json.loads(bound_raw)
 need(bound['status']=='FAIL_NATIVE_OR_POST_BINDING' and bound['native_observer_exit']==1 and bound['complete216_qualified']is False,'actual original wrapper')
 before,before_pin=stable(ROOT/'full216/binding-before.json');after,after_pin=stable(ROOT/'full216/binding-after.json')
 need(before==after and pin(before)==dict(bytes=2175864,sha256='7738f401a3215ac1e8747eee1cd63fb7226b9de086e7ba58ac8601582b030f6d'),'entire original cold bindings equal')
 manifest={};entries=sorted(ROOT.rglob('*'));need(all(not p.is_symlink()for p in entries),'no omitted symlink files or directories')
 members=[p for p in entries if not p.is_dir()];need(members,'all original files present')
 archive_path=OUT/'complete-originals.zip'
 with zipfile.ZipFile(archive_path,'x',compression=zipfile.ZIP_STORED,allowZip64=True)as archive:
  for path in members:
   content,record=stable(path);name=path.relative_to(ROOT).as_posix();manifest[name]=record
   info=zipfile.ZipInfo(name);info.create_system=3;info.external_attr=(stat.S_IFREG|record['mode'])<<16;info.compress_type=zipfile.ZIP_STORED
   archive.writestr(info,content)
 with zipfile.ZipFile(archive_path)as archive:
  need(archive.namelist()==list(manifest) and len(set(archive.namelist()))==len(manifest),'complete archive inventory')
  for info in archive.infolist():
   original=manifest[info.filename];need(pin(archive.read(info))=={k:original[k]for k in('bytes','sha256')} and stat.S_IMODE(info.external_attr>>16)==original['mode'],'every original complete member CRC/EOF/hash/mode')
  need(archive.testzip()is None,'whole archive CRC')
 for path in members:
  unused,again=stable(path);need(again==manifest[path.relative_to(ROOT).as_posix()],'every original input unchanged after archival')
 need(sorted(p.relative_to(ROOT).as_posix()for p in ROOT.rglob('*')if not p.is_dir())==sorted(manifest),'entire directory inventory unchanged')
 zip_raw=archive_path.read_bytes();xz_raw=lzma.compress(zip_raw,format=lzma.FORMAT_XZ,preset=6,check=lzma.CHECK_CRC64)
 (OUT/'complete-originals.zip.xz').write_bytes(xz_raw);decoder=lzma.LZMADecompressor();decoded=decoder.decompress(xz_raw)
 need(decoder.eof and not decoder.unused_data and decoded==zip_raw,'whole XZ CRC64/EOF and every ZIP byte')
 (OUT/'complete-file-manifest.json').write_bytes(enc(manifest))
 small={k:v for k,v in actual.items()if k not in('results','inputs')}
 summary=dict(schema='heptatorch.viewbounds216.original2954-failure.complete-originals.v1',status='PASS_COMPLETE_ORIGINAL216_FAILURE_ARCHIVE_ONLY',native_executed_here=False,Torch_executed_here=False,files=len(manifest),original_bytes=sum(x['bytes']for x in manifest.values()),archive=pin(zip_raw),xz=pin(xz_raw),actual_report={k:actual_pin[k]for k in('bytes','sha256')},actual_report_gzip=pin(gzip_raw),binding_before={k:before_pin[k]for k in('bytes','sha256')},binding_after={k:after_pin[k]for k in('bytes','sha256')},original_bound_report={k:bound_pin[k]for k in('bytes','sha256')},actual_summary=small,all_original_files_stable=True,all_original_members_completely_reread=True,original_h_job_id='1a28733da5b-774e-423c',full_pytorch_rewrite_complete=False)
 (OUT/'summary.json').write_bytes(enc(summary));(OUT/'executed.py').write_bytes(Path(__file__).read_bytes())
 print(json.dumps(summary,sort_keys=True),flush=True)
if __name__=='__main__':main()
