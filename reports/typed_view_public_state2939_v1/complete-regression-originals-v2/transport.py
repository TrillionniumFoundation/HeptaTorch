#!/usr/bin/env python3
"""Four ordinary Git blobs for one fixed completed BF16 archive; no ref change."""
import base64,hashlib,io,json,lzma,stat,subprocess,sys,tarfile,time,traceback
from pathlib import Path,PurePosixPath
SOURCE=Path('/tmp/heptatorch-empty2939-regression-originals-c10d-v1/HeptaTorch_TypedPublic2939_regression_CompleteOriginals_v1.tar.xz')
OUT=Path('/tmp/heptatorch-typedpublic2939-regression-git-transport-c10d-v2')
REPO='TrillionniumFoundation/HeptaTorch'
EXPECTED=dict(bytes=3651676,sha256='d247f8cd01ef7fba4587639affb9df9370597e0034d91f0412b9690326b0e501')
MANIFEST=dict(bytes=1723707,sha256='6442581b564e90bf2d714b0baa7010bbfe08d237aab84ce539dcc0122974298f')
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def git(b):return hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()
def enc(o):return (json.dumps(o,sort_keys=True,indent=2)+'\n').encode()
def save(p,b):
 with p.open('xb')as f:f.write(b)
def api(label,args,body=None):
 argv=['gh','api',*args];start=time.monotonic()
 with (OUT/(label+'.stdout')).open('xb')as out,(OUT/(label+'.stderr')).open('xb')as err:
  child=subprocess.run(argv,input=body,stdout=out,stderr=err,timeout=120,check=False)
 stdout=(OUT/(label+'.stdout')).read_bytes();stderr=(OUT/(label+'.stderr')).read_bytes()
 receipt=dict(argv=argv,exit_code=child.returncode,stdout_EOF=True,stderr_EOF=True,elapsed_seconds=time.monotonic()-start,stdout=pin(stdout),stderr=pin(stderr))
 save(OUT/(label+'.terminal.json'),enc(receipt));need(child.returncode==0,'original Git API process failed: '+label)
 return json.loads(stdout)
def verify_archive(raw):
 need(pin(raw)==EXPECTED,'whole fixed original archive')
 decoder=lzma.LZMADecompressor();tar_bytes=decoder.decompress(raw)
 need(decoder.eof and not decoder.unused_data,'entire XZ CRC and EOF')
 found={};last=0
 with tarfile.open(fileobj=io.BytesIO(tar_bytes),mode='r:')as archive:
  members=archive.getmembers();names=[m.name for m in members]
  need(len(names)==len(set(names))and names.count('archive-manifest.json')==1,'complete unique original population')
  manifest_raw=archive.extractfile('archive-manifest.json').read();need(pin(manifest_raw)==MANIFEST,'entire fixed original manifest')
  manifest=json.loads(manifest_raw)
  need(manifest['mode']=='regression'and manifest['file_count']==len(manifest['files'])==7293 and manifest['total_bytes']==48347346,'original full manifest')
  for m in members:
   path=PurePosixPath(m.name);need(m.isfile()and not m.issym()and not m.islnk()and not path.is_absolute()and '..'not in path.parts and str(path)==m.name,'original regular member')
   body=archive.extractfile(m).read();need(len(body)==m.size,'complete member');last=max(last,m.offset_data+(m.size+511)//512*512)
   if m.name=='archive-manifest.json':continue
   row=dict(**pin(body),mode=m.mode);need(row==manifest['files'][m.name],'whole member SHA, bytes and mode');found[m.name]=row
 need(set(found)==set(manifest['files'])and sum(x['bytes']for x in found.values())==48347346,'bidirectional complete original population')
 trailer=tar_bytes[last:];need(len(trailer)>=1024 and len(trailer)%512==0 and not any(trailer),'entire TAR EOF')
 return dict(files=len(found),raw_bytes=48347346,manifest=MANIFEST,uncompressed_tar=pin(tar_bytes))
def main():
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'isolated flags')
 need(not OUT.exists(),'fresh independent output');OUT.mkdir()
 report=dict(schema='heptatorch.fixed-bf16-regression-git-transport.v2',status='FAIL',ref_changed=False,native_reexecuted=False,Torch_executed=False,original_http_403_history_preserved=True,H_verified_prefix_preserved=True,chunks=[])
 try:
  need(SOURCE.resolve(strict=True)==SOURCE,'canonical original');before=SOURCE.stat()
  need(stat.S_ISREG(before.st_mode)and before.st_nlink==1,'single-link regular original')
  raw=SOURCE.read_bytes();report['original']=EXPECTED;report['complete_original_readback']=verify_archive(raw)
  rate=api('00-natural-rate',['rate_limit']);core=rate['resources']['core']
  need(type(core['remaining'])is int and core['remaining']>=12,'original credential natural quota available before writes')
  report['observed_natural_core_quota']=core
  repo=api('01-repository',['repos/'+REPO]);need(repo['full_name']==REPO and repo.get('permissions',{}).get('push')is True,'existing authorized repository push permission')
  report['verified_existing_push_permission']=True
  for index,start in enumerate(range(0,len(raw),1<<20)):
   block=raw[start:start+(1<<20)];expected_git=git(block);name='complete.tar.xz.%03d'%index
   save(OUT/name,block)
   row=dict(name=name,offset=start,**pin(block),git_sha=expected_git,complete_remote_readback=False);report['chunks'].append(row)
   made=api('%02d-post'%(index+2),['--method','POST','repos/'+REPO+'/git/blobs','--input','-'],json.dumps(dict(content=base64.b64encode(block).decode(),encoding='base64')).encode())
   need(made['sha']==expected_git,'exact created Git blob');row['created_git_sha']=made['sha']
   received=api('%02d-get'%(index+2),['repos/'+REPO+'/git/blobs/'+expected_git])
   need(received['sha']==expected_git and received['encoding']=='base64'and received['size']==len(block),'complete remote blob metadata')
   actual=base64.b64decode(''.join(received['content'].split()),validate=True)
   need(actual==block and git(actual)==expected_git,'whole ordinary remote readback')
   row['complete_remote_readback']=True;save(OUT/('receipt-%03d.json'%index),enc(row))
  need(len(report['chunks'])==4 and b''.join((OUT/r['name']).read_bytes()for r in report['chunks'])==raw,'four exact contiguous parts')
  after=SOURCE.stat();fields=('st_dev','st_ino','st_size','st_mode','st_mtime_ns','st_ctime_ns','st_nlink')
  need(all(getattr(before,k)==getattr(after,k)for k in fields)and SOURCE.read_bytes()==raw,'whole original physical identity and bytes unchanged')
  report['status']='PASS_COMPLETE_FIXED_REGRESSION_ARCHIVE_FOUR_GIT_BLOBS_NO_REF_CHANGE'
 except BaseException:report['error']=traceback.format_exc()
 save(OUT/'report.json',enc(report));print(json.dumps(report,sort_keys=True),flush=True)
 return 0 if report['status'].startswith('PASS_')else 1
if __name__=='__main__':raise SystemExit(main())
