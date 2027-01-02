#!/usr/bin/env python3
"""Capture every original byte from the completed new strict-pass reference identity."""
import base64,hashlib,json,os,resource,signal,stat,struct,time,zipfile,zlib
from pathlib import Path
ROOT=Path('/workspace/library-files/heptatorch-execution-cp175/owner/optimizer-scheduler-v1/polynomial-lr-v1/threaded-reference24-v3')
OUT=ROOT.parent/'threaded-reference24-v3-custody'
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
def phys(p):
 s=p.lstat();need(stat.S_ISREG(s.st_mode) and not p.is_symlink(),'ordinary original file')
 return {k:str(getattr(s,k)) for k in ('st_dev','st_ino','st_mode','st_nlink','st_uid','st_gid','st_size','st_mtime_ns','st_ctime_ns')}
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def put(p,b):
 with p.open('xb') as f:need(f.write(b)==len(b),'complete exclusive record')
 need(p.read_bytes()==b,'whole saved output');return pin(b)
def main():
 resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));signal.alarm(15);start=time.monotonic();cpu=time.process_time()
 need(not OUT.exists(),'new custody identity');OUT.mkdir()
 report_raw=(ROOT/'result/REPORT.json').read_bytes();terminal_raw=(ROOT/'process/TERMINAL.json').read_bytes()
 need(pin(report_raw)['git_blob_sha']=='e12bb31cc7eb4d030d2907484bdb73da4d6d6334' and pin(terminal_raw)['git_blob_sha']=='e0d5275358306ef586e5a696a6c5afb11d5820ad','original complete actual reports')
 report=json.loads(report_raw);terminal=json.loads(terminal_raw)
 need(report['completed_cases']==report['passed_cases']==24 and report['completed_stages']==199 and terminal['status']=='PASS_COMPLETE_REQUESTED_COHORT_AND_ORIGINAL_TERMINAL' and terminal['exit_code']==0,'actual functional observations and strict process pass')
 originals=sorted(p for p in ROOT.rglob('*') if p.is_file());need(len(list((ROOT/'result').glob('case-*.json')))==24,'all24 original cases')
 rows=[]
 archive=OUT/'COMPLETE_ORIGINAL_REFERENCE.zip'
 with zipfile.ZipFile(archive,'x',compression=zipfile.ZIP_DEFLATED,compresslevel=6,allowZip64=False) as z:
  for p in originals:
   need(not any(x.is_symlink() for x in(p,*p.parents)),'ordinary source path')
   before=phys(p);raw=p.read_bytes();need(phys(p)==before and len(raw)==int(before['st_size']),'whole stable original')
   name=p.relative_to(ROOT).as_posix();i=zipfile.ZipInfo(name,(1980,1,1,0,0,0));i.compress_type=zipfile.ZIP_DEFLATED;i.external_attr=int(before['st_mode'])<<16
   z.writestr(i,raw,compresslevel=6);rows.append(dict(path=name,content=pin(raw),physical_decimal_strings=before))
 whole=archive.read_bytes()
 with zipfile.ZipFile(archive) as z:
  need(len(z.infolist())==len(rows) and len({x.filename for x in z.infolist()})==len(rows),'whole ZIP population')
  for i,row in zip(z.infolist(),rows):
   need(i.filename==row['path'],'exact member order');off=i.header_offset
   need(whole[off:off+4]==b'PK\x03\x04','local header');nl,el=struct.unpack_from('<HH',whole,off+26);at=off+30+nl+el
   comp=whole[at:at+i.compress_size];d=zlib.decompressobj(-15);b=d.decompress(comp);b+=d.flush()
   need(d.eof and not d.unused_data and not d.unconsumed_tail and len(b)==i.file_size and zlib.crc32(b)&0xffffffff==i.CRC,'complete raw DEFLATE EOF/CRC/extent')
   need(pin(b)==row['content'] and z.read(i)==b,'independent whole ZIP member hash')
   original=ROOT/row['path'];need(phys(original)==row['physical_decimal_strings'] and original.read_bytes()==b,'all original files unchanged after capture')
 carrier=enc(dict(schema='heptatorch.polynomial.reference24.original-archive-carrier.v1',encoding='base64',archive=pin(whole),base64=base64.b64encode(whole).decode()))
 cp=put(OUT/'ARCHIVE_CARRIER.json',carrier)
 index=dict(schema='heptatorch.polynomial.reference24.original-custody.v1',status='PASS_COMPLETE_BYTE_CUSTODY_OF_REFERENCE_PASS',original_execution=46974,original_outer_status='PASS_COMPLETE_REQUESTED_COHORT_AND_ORIGINAL_TERMINAL',original_exit_code=0,completed_observations=dict(cases=24,stages=199),original_REPORT=pin(report_raw),original_TERMINAL=pin(terminal_raw),files=rows,file_count=len(rows),decoded_bytes=sum(x['content']['bytes'] for x in rows),archive=pin(whole),carrier=cp,all_original_bytes_preserved=True,all_original_physical_and_content_after_equal=True,all_member_crc_sha_git_and_deflate_eof=True,reference_or_native_executed_again=False,CPU_seconds=time.process_time()-cpu,wall_seconds=time.monotonic()-start)
 ip=put(OUT/'INDEX.json',enc(index));signal.alarm(0);print(json.dumps(dict(status=index['status'],files=len(rows),decoded_bytes=index['decoded_bytes'],archive=index['archive'],carrier=cp,index=ip,CPU_seconds=index['CPU_seconds'],wall_seconds=index['wall_seconds'])),flush=True)
if __name__=='__main__':main()
