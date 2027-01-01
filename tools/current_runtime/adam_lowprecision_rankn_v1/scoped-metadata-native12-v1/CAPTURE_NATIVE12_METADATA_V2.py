#!/usr/bin/env python3
"""Losslessly retain the completed scoped-metadata success; no application rerun."""
import base64,hashlib,json,os,resource,signal,stat,struct,time,zipfile,zlib
from pathlib import Path
B=Path('/workspace/library-files/heptatorch-execution-cp175/owner/adam-lowprecision-rankn-v1')
SOURCE=B/'actual-native12-metadata-v2';OUT=B/'custody-native12-metadata-v2'
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
def physical(p):
 s=p.lstat();need(stat.S_ISREG(s.st_mode),'regular original');return {k:getattr(s,k)for k in ('st_dev','st_ino','st_mode','st_nlink','st_uid','st_gid','st_size','st_mtime_ns','st_ctime_ns')}
def read(p):
 before=physical(p)
 with p.open('rb')as f:b=f.read();need(f.read()==b'','original EOF')
 need(physical(p)==before,'original identity unchanged');return b,before
def enc(v):return(json.dumps(v,indent=2,sort_keys=True)+'\n').encode()
def put(p,b):
 with p.open('xb')as f:need(f.write(b)==len(b),'complete create-only output')
 need(p.read_bytes()==b,'complete written readback')
def main():
 resource.setrlimit(resource.RLIMIT_CPU,(60,60));resource.setrlimit(resource.RLIMIT_AS,(2147483648,2147483648));signal.alarm(90)
 start=time.monotonic();cpu=time.process_time();need(not OUT.exists(),'new evidence directory');OUT.mkdir()
 files=sorted(p for p in SOURCE.rglob('*')if p.is_file());need(len(files)==90,'exact completed original90')
 original={};members=[]
 for p in files:
  b,ph=read(p);name=p.relative_to(SOURCE).as_posix();original[name]=b;members.append(dict(path=name,content=pin(b),physical=ph))
 terminal=json.loads(original['TERMINAL.json']);report=json.loads(original['result/REPORT.json'])
 need(terminal['status']=='PASS_COMPLETE_REQUESTED_COHORT_AND_ORIGINAL_TERMINAL'and terminal['exit_code']==0 and terminal['stdout_EOF'] is True and terminal['stderr_EOF'] is True and terminal['cleanup_complete'] is True,'preserve actual complete successful terminal')
 need(report['status']=='PASS_ACTUAL_NATIVE_ADAM_LOWP_RANKN12_ALL108_FIXED_TORCH_STAGES'and report['completed_cases']==12 and report['passed_cases']==12 and report['completed_stages']==108,'preserve actual12pass108stage population')
 archive=OUT/'ORIGINAL_NATIVE12.zip'
 with zipfile.ZipFile(archive,'x',compression=zipfile.ZIP_DEFLATED,compresslevel=6,allowZip64=False)as z:
  for row in members:
   i=zipfile.ZipInfo(row['path'],date_time=(1980,1,1,0,0,0));i.compress_type=zipfile.ZIP_DEFLATED;i.create_system=3;i.external_attr=(row['physical']['st_mode']&65535)<<16;z.writestr(i,original[row['path']],compress_type=zipfile.ZIP_DEFLATED,compresslevel=6)
 raw=archive.read_bytes();e=raw.rfind(b'PK\x05\x06');need(e>=0 and e+22==len(raw),'whole ZIP end and no trailing carrier bytes')
 parsed=struct.unpack_from('<4s4H2IH',raw,e);need(parsed[3]==parsed[4]==len(members) and parsed[5]+parsed[6]==e and parsed[7]==0,'complete single-disk central directory')
 with zipfile.ZipFile(archive)as z:
  need(z.namelist()==[r['path']for r in members],'complete ordered90 member population')
  for row,i in zip(members,z.infolist()):
   need(i.compress_type==8 and i.flag_bits&8==0,'explicit normal DEFLATE records');off=i.header_offset
   fields=struct.unpack_from('<4s5H3I2H',raw,off);need(fields[0]==b'PK\x03\x04','whole local header')
   at=off+30+fields[-2]+fields[-1];compressed=raw[at:at+i.compress_size];d=zlib.decompressobj(-15);body=d.decompress(compressed)+d.flush()
   need(d.eof and not d.unused_data and not d.unconsumed_tail,'complete raw DEFLATE EOF')
   need(len(body)==i.file_size and zlib.crc32(body)&0xffffffff==i.CRC and body==original[row['path']],'complete original body/CRC/exact inverse')
   with z.open(i)as f:need(f.read()==body and f.read()==b'','independent ZIP member EOF')
   row['zip']=dict(header_offset=off,body_offset=at,compressed_bytes=i.compress_size,CRC32=i.CRC)
 for row in members:
  b,ph=read(SOURCE/row['path']);need(b==original[row['path']] and ph==row['physical'],'all actual originals unchanged after transport')
 need(sorted(p.relative_to(SOURCE).as_posix()for p in SOURCE.rglob('*')if p.is_file())==sorted(r['path']for r in members),'whole original final path population')
 parts=[]
 for n,at in enumerate(range(0,len(raw),65536)):
  b=raw[at:at+65536];name='part-%04d.json'%n;payload=dict(schema='heptatorch.lossless.bytes-part.v1',index=n,offset=at,bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),base64=base64.b64encode(b).decode())
  pr=enc(payload);put(OUT/name,pr);parts.append(dict(path=name,content=pin(pr),decoded=pin(b),offset=at))
 index=dict(schema='heptatorch.adam-lowp-rankn.native12-complete-original-custody.v1',original_root=str(SOURCE),original_terminal_content=pin(original['TERMINAL.json']),original_report_content=pin(original['result/REPORT.json']),original_status='PASS',members=members,member_count=90,original_bytes=sum(len(b)for b in original.values()),archive=pin(raw),parts=parts,all_original_bytes_preserved=True,all_original_physical_fields_preserved=True,complete_member_CRC_DEFLATE_EOF_readback=True,execution_repeated=False)
 put(OUT/'INDEX.json',enc(index))
 result=dict(schema='heptatorch.adam-lowp-rankn.native12-capture-report.v1',status='PASS_COMPLETE_CUSTODY_OF_NEW_METADATA_SUCCESS',member_count=90,original_bytes=index['original_bytes'],archive=pin(raw),parts=len(parts),index=pin((OUT/'INDEX.json').read_bytes()),original_run_status='PASS',cases=12,passed_cases=12,completed_stages=108,native_or_VM_or_Torch_reexecuted=False,CPU_seconds=time.process_time()-cpu,wall_seconds=time.monotonic()-start,limits=dict(CPU=60,wall=90,AS=2147483648))
 put(OUT/'REPORT.json',enc(result));print(json.dumps(result,sort_keys=True))
if __name__=='__main__':main()
