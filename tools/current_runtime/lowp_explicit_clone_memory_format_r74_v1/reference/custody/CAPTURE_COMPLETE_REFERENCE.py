#!/usr/bin/env python3
"""Preserve complete original clone44 files; no tensor/reference/native execution."""
import hashlib,json,os,resource,signal,stat,struct,time,zipfile,zlib
from pathlib import Path
resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));signal.alarm(15);os.nice(max(0,19-os.nice(0)))
cpu=time.process_time();wall=time.monotonic()
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
def physical(p):
 s=p.lstat();need(stat.S_ISREG(s.st_mode),'regular original');return[str(getattr(s,k))for k in('st_dev','st_ino','st_mode','st_size','st_mtime_ns','st_ctime_ns')]
def enc(v):return(json.dumps(v,sort_keys=True,indent=2)+'\n').encode()
def put(p,b):
 with p.open('xb')as f:need(f.write(b)==len(b),'whole create')
 need(p.read_bytes()==b,'whole readback');return pin(b)
B=Path(__file__).parent;O=B/'custody-reference44-v1';O.mkdir(exist_ok=False)
paths=sorted(set(p for folder in ['reference-controls-v1','actual-reference44-v1']for p in(B/folder).rglob('*')if p.is_file())|set(B.glob('*.json'))|{Path(__file__)})
members=[];original={}
for p in paths:
 v=physical(p);b=p.read_bytes();need(v==physical(p),'stable original')
 rel=p.relative_to(B).as_posix();need('..'not in Path(rel).parts,'safe archive path');original[rel]=(p,v,pin(b));members.append(dict(path=rel,content=pin(b),mode=str(stat.S_IMODE(p.stat().st_mode)),mtime_ns=str(p.stat().st_mtime_ns),physical_decimal_strings=v))
r=json.loads((B/'actual-reference44-v1/result/REPORT.json').read_bytes());t=json.loads((B/'actual-reference44-v1/process/TERMINAL.json').read_bytes())
need(r['status']=='PASS_COMPLETE_FIXED_TORCH_CLONE_COHORT'and r['completed_cases']==r['passed_cases']==44 and r['completed_stages']==132,'whole44 reference report')
need(t['status']=='PASS_COMPLETE_REQUESTED_COHORT_AND_ORIGINAL_TERMINAL'and t['exit_code']==0 and t['stdout_EOF']and t['stderr_EOF']and t['cleanup_complete']and t['protocol_pass'],'whole original terminal')
need(r['site_before']==r['site_after']and r['site_before']['files']==15400 and r['site_before']['bytes']==794430212,'complete two site audits')
need(len(r['cases'])==44 and sum(len(x['stages'])for x in r['cases'])==132,'every original observation')
for x in r['cases']:
 need(x['finish_ok']and x['status']=='PASS_COMPLETE_REFERENCE_CASE'and len(x['stages'])==3,'actual complete case')
 rp=B/'actual-reference44-v1/result'/('case-%03d.RESULT.json'%x['case']);need(json.loads(rp.read_bytes())==x,'whole case file equals original aggregate object')
Z=O/'COMPLETE_REFERENCE44.zip'
with zipfile.ZipFile(Z,'x',compression=zipfile.ZIP_DEFLATED,compresslevel=9,strict_timestamps=False)as f:
 for m in members:
  p,v,w=original[m['path']];b=p.read_bytes();need(physical(p)==v and pin(b)==w,'all original fields and bytes remain')
  z=zipfile.ZipInfo(m['path'],(1980,1,1,0,0,0));z.create_system=3;z.external_attr=(stat.S_IFREG|int(m['mode']))<<16;z.compress_type=zipfile.ZIP_DEFLATED;f.writestr(z,b)
zipraw=Z.read_bytes()
with zipfile.ZipFile(Z)as f:
 need(len(f.infolist())==len(members)and f.namelist()==[x['path']for x in members],'whole archive order and population')
 for m,z in zip(members,f.infolist()):
  b=f.read(z);need(pin(b)==m['content'],'all complete restored members')
  h=struct.unpack_from('<4s5H3I2H',zipraw,z.header_offset);need(h[0]==b'PK\x03\x04'and h[3]==8 and h[2]==z.flag_bits and not(h[2]&8),'exact local compression metadata')
  start=z.header_offset+30+h[-2]+h[-1];compressed=zipraw[start:start+z.compress_size];d=zlib.decompressobj(-15);restored=d.decompress(compressed)+d.flush()
  need(d.eof and not d.unused_data and not d.unconsumed_tail and restored==b and(zlib.crc32(b)&0xffffffff)==z.CRC,'raw whole DEFLATE EOF/CRC/inverse')
  p,v,w=original[m['path']];need(physical(p)==v and pin(p.read_bytes())==w,'no original changed during capture')
need(zipraw[-22:-18]==b'PK\x05\x06'and struct.unpack_from('<H',zipraw,len(zipraw)-2)[0]==0,'whole archive terminal EOCD')
index=dict(schema='heptatorch.clone44.complete-reference-custody.v1',status='PASS_ALL_ORIGINAL_MEMBERS_AND_COMPLETE_ZIP_INVERSE',source_root=str(B),archive=pin(zipraw),members=members,member_count=len(members),decoded_bytes=sum(x['content']['bytes']for x in members),cases=44,stages=132,reference_report=pin((B/'actual-reference44-v1/result/REPORT.json').read_bytes()),terminal=pin((B/'actual-reference44-v1/process/TERMINAL.json').read_bytes()),originals_unchanged=True,whole_DEFLATE_EOF_CRC_and_SHA_inverse=True,reference_rerun=False,native_execution=False)
ip=put(O/'INDEX.json',enc(index));report=dict(schema='heptatorch.clone44.custody-actual-report.v1',status=index['status'],index=ip,archive=index['archive'],members=len(members),decoded_bytes=index['decoded_bytes'],CPU_seconds=time.process_time()-cpu,wall_seconds=time.monotonic()-wall,limits=dict(CPU_seconds=10,alarm_seconds=15,AS_bytes=268435456,nice=19))
rp=put(O/'REPORT.json',enc(report));print(json.dumps(report|dict(report=rp)))
