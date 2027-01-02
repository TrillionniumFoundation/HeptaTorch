#!/usr/bin/env python3
"""Restore every exact captured source original under a new physical identity."""
import argparse,hashlib,json,os,resource,signal,time,zipfile
from pathlib import Path,PurePosixPath
INDEX={'bytes':25899,'sha256':'f3d8aa589a97e4b409db388f84e2eea5f15ce5f7956a08bbc99941f360cf7a10'}
ARCHIVE={'bytes':533421,'sha256':'41a0cd6ae394de35fe8049850bde108ed7ed9d9bccd10268261cacfa8bab7bd0'}
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest(),'git_blob_sha':hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()}
def pair(b):return {k:pin(b)[k]for k in('bytes','sha256')}
def enc(x):return (json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def physical(p):
 s=p.stat();return [str(getattr(s,k))for k in('st_dev','st_ino','st_mode','st_size','st_mtime_ns','st_ctime_ns')]
def put(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb')as f:need(f.write(b)==len(b),'whole exclusive write');f.flush();os.fsync(f.fileno())
 need(p.read_bytes()==b,'whole new readback')
def main():
 ap=argparse.ArgumentParser(allow_abbrev=False)
 for n in('index','archive','output'):ap.add_argument('--'+n,type=Path,required=True)
 a=ap.parse_args();need(not a.output.exists(),'new physical root');a.output.mkdir()
 resource.setrlimit(resource.RLIMIT_CPU,(30,30));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));signal.alarm(45)
 cpu=time.process_time();wall=time.monotonic();need(os.nice(0)==19,'nice19')
 iv=physical(a.index);av=physical(a.archive);ir=a.index.read_bytes();ar=a.archive.read_bytes()
 need(pair(ir)==INDEX and pair(ar)==ARCHIVE,'full immutable input identities')
 index=json.loads(ir);rows=index['originals'];need(len(rows)==21,'exact original population')
 expected={x['name']:x for x in rows};need(len(expected)==21,'unique original names');written=[]
 with zipfile.ZipFile(a.archive,'r')as z:
  need(len(z.infolist())==21 and set(z.namelist())==set(expected)and z.testzip()is None,'whole member population and all CRC')
  for name,row in expected.items():
   q=PurePosixPath(name);need(not q.is_absolute()and '..'not in q.parts and ''not in q.parts,'relative original name')
   info=z.getinfo(name);need(not info.is_dir()and not((info.external_attr>>16)&0o170000)==0o120000,'regular member')
   data=z.read(name);need(pin(data)==row['content'],'full original member bytes/SHA/Git')
   target=a.output/'originals'/q;put(target,data)
   written.append({'name':name,'path':str(target),'content':pin(data),'physical_decimal_strings':physical(target)})
 for row in written:need(pin(Path(row['path']).read_bytes())==row['content'],'all restored whole final readbacks')
 need(a.index.read_bytes()==ir and a.archive.read_bytes()==ar and physical(a.index)==iv and physical(a.archive)==av,'whole stable original input final')
 used=time.process_time()-cpu;elapsed=time.monotonic()-wall;need(used<=30 and elapsed<=45,'original transport bounds')
 report={'status':'PASS_ALL21_CAPTURED_SOURCE_ORIGINALS_EXACT_RESTORE','originals':written,'archive':pin(ar),'index':pin(ir),'all_member_CRC_verified':True,'all_complete_originals_verified':True,'new_physical_identity':True,'old_physical_inherited':False,'full113_reconstructed_here':False,'native_or_VM_executed':False,'CPU_seconds':used,'wall_seconds':elapsed}
 put(a.output/'REPORT.json',enc(report));print(json.dumps({'status':report['status'],'report':pin(enc(report)),'files':len(written),'CPU_seconds':used,'wall_seconds':elapsed}),flush=True)
if __name__=='__main__':main()
