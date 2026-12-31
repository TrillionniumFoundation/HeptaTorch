#!/usr/bin/env python3
"""Freeze all actual candidate source/model files without rerunning semantics."""
from pathlib import Path
import gzip,hashlib,io,json,os,resource,signal,tarfile,time,zlib
ROOT=Path(__file__).resolve().parent
OUT=Path('/tmp/heptatorch-numeric-external-owner-byte-compare-capsule-v1')
def need(x,m):
 if not x:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def put(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb')as f:f.write(b)
 need(p.read_bytes()==b,'complete create-only readback')
def main():
 resource.setrlimit(resource.RLIMIT_CPU,(90,90));resource.setrlimit(resource.RLIMIT_AS,(1<<30,1<<30));resource.setrlimit(resource.RLIMIT_CORE,(0,0));os.nice(19);signal.alarm(120);start=time.monotonic();need(not OUT.exists(),'fresh complete capsule destination');OUT.mkdir()
 files=sorted(p for p in ROOT.rglob('*')if p.is_file());need(all(not p.is_symlink()for p in files),'all source records are regular files')
 rows=[]
 for p in files:
  b=p.read_bytes();rows.append(dict(path=p.relative_to(ROOT).as_posix(),**pin(b),git_blob_sha1=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()))
 census=enc(dict(schema='heptatorch.external-owner-all-actual-source-and-model-file-census.v1',files=rows,file_count=len(rows),logical_bytes=sum(r['bytes']for r in rows)));put(OUT/'COMPLETE_FILE_CENSUS.json',census)
 target=OUT/'COMPLETE_SOURCE_MODEL.tar.gz'
 with target.open('xb')as raw:
  with gzip.GzipFile(filename='',fileobj=raw,mode='wb',compresslevel=9,mtime=0)as gz:
   with tarfile.open(fileobj=gz,mode='w|',format=tarfile.PAX_FORMAT)as tar:
    for name,b in [('COMPLETE_FILE_CENSUS.json',census)]+[(r['path'],p.read_bytes())for r,p in zip(rows,files)]:
     t=tarfile.TarInfo(name);t.size=len(b);t.mode=0o644;t.uid=t.gid=t.mtime=0;t.uname=t.gname='';tar.addfile(t,io.BytesIO(b))
 with tarfile.open(target,'r:gz')as tar:
  members=tar.getmembers();need([m.name for m in members]==['COMPLETE_FILE_CENSUS.json']+[r['path']for r in rows],'all complete tar members and ordering')
  need(tar.extractfile(members[0]).read()==census,'whole embedded census')
  for member,row,p in zip(members[1:],rows,files):
   b=tar.extractfile(member).read();need(pin(b)=={k:row[k]for k in('bytes','sha256')}and b==p.read_bytes(),'every complete source/model byte '+row['path'])
 packed=target.read_bytes();d=zlib.decompressobj(31);decoded=d.decompress(packed,64<<20);need(d.eof and not d.unused_data and not d.unconsumed_tail,'single complete gzip with original exact limit');decoded+=d.flush()
 result=dict(schema='heptatorch.external-owner-complete-source-model-capsule.v1',status='PASS_ALL_COMPLETE_FILES_READ_BACK',source_files=len(rows),logical_bytes=sum(r['bytes']for r in rows),tar_members=len(rows)+1,complete_census=pin(census),gzip=pin(packed),decoded_tar=pin(decoded),original_model_report=pin((ROOT/'model-v1/REPORT.json').read_bytes()),symbolic_proof=pin((ROOT/'SYMBOLIC_PROOF.json').read_bytes()),full_source_relation=pin((ROOT/'COMPLETE_SOURCE_RELATION.json').read_bytes()),native_executed=False,model_rerun=False,original_worker_rerun=False,elapsed_seconds=time.monotonic()-start)
 put(OUT/'CAPSULE_REPORT.json',enc(result));signal.alarm(0);print(json.dumps(result,sort_keys=True))
if __name__=='__main__':main()
