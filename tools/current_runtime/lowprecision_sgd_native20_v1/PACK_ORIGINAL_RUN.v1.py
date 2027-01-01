#!/usr/bin/env python3
"""Freeze all original native502 run files; exact ZIP and every deflate EOF, no execution."""
import base64,gzip,hashlib,io,json,os,resource,signal,stat,struct,time,zipfile,zlib
from pathlib import Path
ROOT=Path('/workspace/library-files/heptatorch-execution-cp175/owner/native-lowprecision-public20-v1')
SOURCE=ROOT/'preparation-502-v1/actual-v1'
OUT=ROOT/'run502-complete-carrier-v1'
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def physical(p):
 s=p.lstat();need(stat.S_ISREG(s.st_mode)and not p.is_symlink(),'ordinary original file')
 return{k:getattr(s,k)for k in('st_dev','st_ino','st_mode','st_uid','st_gid','st_nlink','st_size','st_mtime_ns','st_ctime_ns')}
def put(p,b):
 with p.open('xb')as f:need(f.write(b)==len(b),'whole new carrier write');f.flush()
 need(p.read_bytes()==b,'whole carrier readback')
def main():
 OUT.mkdir(parents=True,exist_ok=False);resource.setrlimit(resource.RLIMIT_CPU,(30,30));resource.setrlimit(resource.RLIMIT_AS,(1073741824,1073741824));signal.alarm(60);start,cpu=time.monotonic(),time.process_time()
 files=sorted(p for p in SOURCE.rglob('*')if p.is_file());need(len(files)==146,'complete original146');rows=[];data={}
 for p in files:
  before=physical(p);b=p.read_bytes();need(before==physical(p)and before['st_size']==len(b),'full original stable')
  name=str(p.relative_to(SOURCE));data[name]=b;rows.append(dict(path=name,content=pin(b),physical=before))
 f=io.BytesIO()
 with zipfile.ZipFile(f,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=6)as z:
  for r in rows:
   i=zipfile.ZipInfo(r['path'],date_time=(1980,1,1,0,0,0));i.compress_type=zipfile.ZIP_DEFLATED;i.external_attr=0o100600<<16;z.writestr(i,data[r['path']],compresslevel=6)
 raw=f.getvalue();put(OUT/'ORIGINAL146.zip',raw)
 with zipfile.ZipFile(io.BytesIO(raw))as z:
  need(len(z.infolist())==len(rows),'complete ZIP population')
  for i in z.infolist():
   need(z.read(i)==data[i.filename],'ZIP complete CRC/body')
   pos=i.header_offset;h=struct.unpack_from('<IHHHHHIIIHH',raw,pos);need(h[0]==0x04034b50,'local header')
   off=pos+30+h[-2]+h[-1];d=zlib.decompressobj(-15);b=d.decompress(raw[off:off+i.compress_size])+d.flush()
   need(d.eof and not d.unused_data and not d.unconsumed_tail and b==data[i.filename],'complete raw deflate EOF and exact body')
 for r in rows:need(physical(SOURCE/r['path'])==r['physical']and(SOURCE/r['path']).read_bytes()==data[r['path']],'whole final originals unchanged')
 pages=[]
 for index,offset in enumerate(range(0,len(raw),196608)):
  b=raw[offset:offset+196608];item=dict(index=index,offset=offset,content=pin(b),base64=base64.b64encode(b).decode());body=enc(item);name='part-%04d.json'%index;put(OUT/name,body);pages.append(dict(path=name,content=pin(body),decoded=item['content'],offset=offset))
 rebuilt=b''.join(base64.b64decode(json.loads((OUT/p['path']).read_bytes())['base64'],validate=True)for p in pages);need(rebuilt==raw,'all transport whole inverse')
 report=dict(schema='heptatorch.native502-SGD20.complete-original146-carrier.v1',status='PASS_COMPLETE_BYTES_ONLY',original_native_status='FAIL',original_execution_not_repeated=True,archive_is_new_evidence_carrier=True,archive=pin(raw),files=rows,expanded_bytes=sum(len(b)for b in data.values()),parts=pages,CPU_seconds=time.process_time()-cpu,wall_seconds=time.monotonic()-start,limits=dict(CPU=30,wall=60,AS=1073741824))
 put(OUT/'INDEX.json',enc(report));signal.alarm(0);print(json.dumps(dict(status=report['status'],files=len(rows),expanded_bytes=report['expanded_bytes'],archive=report['archive'],parts=len(pages))),flush=True)
if __name__=='__main__':main()
