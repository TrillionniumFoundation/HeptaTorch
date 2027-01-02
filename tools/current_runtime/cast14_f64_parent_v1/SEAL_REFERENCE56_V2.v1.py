#!/usr/bin/env python3
"""Preserve all actual F64 reference-v2 records without Torch/native execution."""
import base64,hashlib,json,os,resource,signal,stat,time,zipfile
from pathlib import Path
ROOT=Path('/workspace/library-files/heptatorch-execution-cp175/owner/cast14-f64-parent-v1')
REPORT=(386501,'4b37c54cd363d14c600fb3d56126d8ab4dd00ac7fe9024c5cb3b4efd6adb4fc7')
TERMINAL=(2966,'cc902991592a68079ca01bfc6c83db49b842946c5f523acc497fa12dfb01d970')
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def put(p,b):
 with p.open('xb')as f:need(f.write(b)==len(b),'complete custody write')
 need(p.read_bytes()==b,'custody readback')
def physical(s):return [str(s.st_dev),str(s.st_ino),str(s.st_size),str(s.st_mtime_ns),str(s.st_ctime_ns)]
def main():
 resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));signal.alarm(15);os.nice(max(0,19-os.nice(0)));start=(time.monotonic(),time.process_time())
 original=ROOT/'actual-reference-v2';out=ROOT/'reference-v2-custody-v1';out.mkdir(exist_ok=False)
 raw=(original/'result/REPORT.json').read_bytes();terminal=(original/'process/TERMINAL.json').read_bytes()
 need((len(raw),pin(raw)['sha256'])==REPORT and(len(terminal),pin(terminal)['sha256'])==TERMINAL,'whole fixed actual report and terminal')
 r=json.loads(raw);t=json.loads(terminal)
 need(r['status']=='PASS_COMPLETE_FIXED_TORCH_CAST_COHORT'and r['completed_cases']==r['passed_cases']==56 and r['completed_stages']==168,'whole observed finite reference')
 need(t['status']=='PASS_COMPLETE_REQUESTED_COHORT_AND_ORIGINAL_TERMINAL'and t['exit_code']==0 and t['stdout_EOF']is t['stderr_EOF']is t['cleanup_complete']is t['child_reaped']is True and t['worker_report']==pin(raw),'strict original terminal and report binding')
 need(t['actual_child_CPU_seconds']<=90 and t['elapsed_seconds']<=150 and t['complete_final_readback_elapsed_seconds']<=150 and t['retry_count']==0,'original resource and retry bounds')
 need(r['site_before']==r['site_after']and r['site_before']['files']==15400 and r['site_before']['bytes']==794430212,'full identical two site audits')
 records=[];paths=sorted(original.rglob('*'));need(not any(p.is_symlink()for p in paths),'original regular file tree')
 files=[p for p in paths if p.is_file()];need(len(files)==62,'whole original population')
 cases={x['case']:x for x in r['cases']};need(len(cases)==56,'all unique actual cases')
 for p in files:
  before=p.stat();b=p.read_bytes();need(p.stat()==before,'stable whole original')
  rel=p.relative_to(original).as_posix()
  if rel.startswith('result/case-')and rel.endswith('.RESULT.json'):
   obj=json.loads(b);need(obj==cases[obj['case']],'whole case equals report row')
  records.append(dict(path=rel,absolute_original_path=str(p),content=pin(b),mode=stat.S_IMODE(before.st_mode),mtime_ns=str(before.st_mtime_ns),physical_decimal_strings=physical(before)))
 archive=out/'ORIGINAL_REFERENCE_V2.zip'
 with zipfile.ZipFile(archive,'x',compression=zipfile.ZIP_DEFLATED,compresslevel=9,allowZip64=True)as z:
  for row in records:
   b=Path(row['absolute_original_path']).read_bytes();need(pin(b)==row['content'],'original unchanged at archive')
   info=zipfile.ZipInfo(row['path'],(1980,1,1,0,0,0));info.compress_type=zipfile.ZIP_DEFLATED;info.external_attr=(stat.S_IFREG|row['mode'])<<16
   z.writestr(info,b,compress_type=zipfile.ZIP_DEFLATED,compresslevel=9)
 with zipfile.ZipFile(archive,'r')as z:
  need(z.namelist()==[x['path']for x in records]and z.testzip()is None,'whole archive population and CRC')
  for row in records:
   with z.open(row['path'])as f:b=f.read();need(f.read()==b'','member EOF')
   need(pin(b)==row['content']and b==Path(row['absolute_original_path']).read_bytes(),'whole archive inverse')
 ab=archive.read_bytes();transport=dict(schema='heptatorch.complete-zip-base64-transport.v1',original=pin(ab),base64=base64.b64encode(ab).decode())
 need(base64.b64decode(transport['base64'],validate=True)==ab,'whole transport inverse')
 put(out/'ORIGINAL_REFERENCE_V2.zip.base64.json',enc(transport))
 index=dict(schema='heptatorch.cast14.f64-reference-v2.complete-original-index.v1',status='PASS_COMPLETE_62_ORIGINALS_AND_ARCHIVE_INVERSE',files=records,archive=pin(ab),total_files=len(records),total_decoded_bytes=sum(x['content']['bytes']for x in records),original_report=pin(raw),original_terminal=pin(terminal))
 put(out/'INDEX.json',enc(index))
 need({p.relative_to(original).as_posix()for p in original.rglob('*')if p.is_file()}=={x['path']for x in records},'same final population')
 for row in records:
  p=Path(row['absolute_original_path']);need(pin(p.read_bytes())==row['content']and physical(p.stat())==row['physical_decimal_strings'],'full original unchanged after custody')
 report=dict(schema='heptatorch.cast14.f64-reference-v2.custody-report.v1',status='PASS_COMPLETE_CUSTODY_READBACK',original_files=62,original_decoded_bytes=index['total_decoded_bytes'],archive=pin(ab),index=pin((out/'INDEX.json').read_bytes()),transport=pin((out/'ORIGINAL_REFERENCE_V2.zip.base64.json').read_bytes()),CPU_seconds=time.process_time()-start[1],wall_seconds=time.monotonic()-start[0],limits=dict(CPU_seconds=10,alarm_seconds=15,AS_bytes=268435456,nice=19),source_or_native_execution=False)
 need(report['CPU_seconds']<=10 and report['wall_seconds']<=15,'original custody limits')
 put(out/'REPORT.json',enc(report));print(json.dumps(report,sort_keys=True),flush=True)
if __name__=='__main__':main()
