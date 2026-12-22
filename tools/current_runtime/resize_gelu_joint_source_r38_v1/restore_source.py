#!/usr/bin/env python3
"""Restore the fixed small source carrier and apply its exact three-layer patch."""
import argparse,base64,hashlib,io,json,lzma,os,stat,subprocess,sys,tarfile,time
from pathlib import Path,PurePosixPath
ARCHIVE={'bytes':122220,'sha256':'b34a626fe44a0a195a9f07390e1e2cea39f642dca58e5032385c1f04890b33fb'}
INDEX_BLOB='f5757a4531f87e51f10e8252e7c53be460a9795e'
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def save(p,b):
 if not isinstance(b,bytes):b=enc(b)
 p.parent.mkdir(mode=0o700,parents=True,exist_ok=True)
 with p.open('xb')as f:assert f.write(b)==len(b);f.flush();os.fsync(f.fileno())
 p.chmod(0o600)
def main():
 a=argparse.ArgumentParser(allow_abbrev=False);a.add_argument('--carrier',type=Path,default=Path(__file__).with_name('carrier-index.json'));a.add_argument('--base',type=Path,required=True);a.add_argument('--output',type=Path,required=True);args=a.parse_args();out=args.output;out.mkdir(mode=0o700,parents=True,exist_ok=False);seen={}
 def read(p,w=None):
  s=p.lstat();assert stat.S_ISREG(s.st_mode)and s.st_nlink==1 and not p.is_symlink(),str(p)
  keys=('st_dev','st_ino','st_mode','st_nlink','st_size','st_mtime_ns','st_ctime_ns','st_uid','st_gid');ph={k:str(getattr(s,k))for k in keys};b=p.read_bytes();assert ph=={k:str(getattr(p.lstat(),k))for k in keys}
  if w is not None:assert pin(b)=={k:w[k]for k in('bytes','sha256')}
  row={**pin(b),'current9':ph};assert str(p)not in seen or seen[str(p)]==row;seen[str(p)]=row;return b
 raw=read(args.carrier);assert hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()==INDEX_BLOB;index=json.loads(raw);assert index['archive']==ARCHIVE and len(index['parts'])==5
 parts=[]
 for i,p in enumerate(index['parts']):
  text=read(args.carrier.parent/p['file'],p);assert hashlib.sha1(b'blob '+str(len(text)).encode()+b'\0'+text).hexdigest()==p['git_blob'];row=json.loads(text)
  assert row['index']==i and row['parts']==5 and row['offset']==i*30000 and row['archive']==ARCHIVE
  b=base64.b64decode(row['base64'],validate=True);assert pin(b)==row['part']==p['decoded'];parts.append(b)
 archive=b''.join(parts);assert pin(archive)==ARCHIVE;save(out/'source-chain.tar.xz',archive);read(out/'source-chain.tar.xz',ARCHIVE)
 dec=lzma.LZMADecompressor();tar=dec.decompress(archive);assert dec.eof and not dec.unused_data
 members={};expected=index['package_files'];package=out/'package'
 with tarfile.open(fileobj=io.BytesIO(tar),mode='r:')as tf:
  for e in tf:
   rel=PurePosixPath(e.name);assert e.isfile()and not rel.is_absolute()and '..'not in rel.parts and str(rel)==e.name and e.name not in members
   assert e.mode==0o600 and e.uid==e.gid==e.mtime==0 and not e.uname and not e.gname
   b=tf.extractfile(e).read();assert len(b)==e.size and pin(b)==expected[e.name];save(package/e.name,b);read(package/e.name,expected[e.name]);members[e.name]=pin(b)
 assert members==expected and len(members)==index['package_file_count']==148 and sum(x['bytes']for x in members.values())==index['package_bytes']==1656793
 request={'argv':[sys.executable,'-I','-S','-B',str(package/'materialize_source.py'),'--base',str(args.base),'--output',str(out/'materialized')],'env':{'PATH':'','PYTHONDONTWRITEBYTECODE':'1'},'timeout_seconds':300};save(out/'request.json',request)
 start=time.monotonic();p=subprocess.Popen(request['argv'],env=request['env'],stdout=subprocess.PIPE,stderr=subprocess.PIPE);save(out/'started.json',{'pid':p.pid,'started_unix_ns':str(time.time_ns())});timed=False
 try:stdout,stderr=p.communicate(timeout=300)
 except subprocess.TimeoutExpired:p.kill();stdout,stderr=p.communicate();timed=True
 save(out/'stdout.bin',stdout);save(out/'stderr.bin',stderr);terminal={'exit_code':p.returncode,'timed_out':timed,'stdout_EOF':True,'stderr_EOF':True,'stdout':pin(stdout),'stderr':pin(stderr),'seconds':time.monotonic()-start};save(out/'terminal.json',terminal)
 assert p.returncode==0 and not timed and not stderr
 result=json.loads((out/'materialized/report.json').read_bytes());assert result['status']=='PASS_ALL_THREE_FULL_FUNCTION_LAYERS_AND_EXACT_INVERSES'
 for path,row in list(seen.items()):read(Path(path),row)
 save(out/'inputs-before-after.json',seen)
 report={'status':'PASS_FIXED_PUBLIC_CARRIERS_RESTORED_AND_THREE_SOURCE_LAYERS_REBUILT','archive':ARCHIVE,'package_files':len(members),'layers':result['layers'],'all_observed_index_part_and_restored_package_bytes_current9_unchanged':True,'compiler_executed':False,'native_executed':False,'Torch_executed':False,'source33':False,'original35':False,'default_changed':False}
 save(out/'report.json',report);print(json.dumps(report,sort_keys=True))
if __name__=='__main__':main()
