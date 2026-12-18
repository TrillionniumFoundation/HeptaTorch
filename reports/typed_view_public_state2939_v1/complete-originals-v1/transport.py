#!/usr/bin/env python3
"""Transport two fixed completed 2939 archives as ordinary 1 MiB Git blobs.

The original artifacts remain byte-for-byte unchanged. No numerical process,
credential export, ref write, shell command, or automatic retry is performed.
"""
import base64,hashlib,io,json,stat,subprocess,sys,tarfile,time,traceback
from pathlib import Path
OUT=Path('/tmp/heptatorch-typedpublic2939-originals-git-transport-c10d-v1')
REPO='TrillionniumFoundation/HeptaTorch'
ARCHIVES=[
 dict(kind='cold',path='/tmp/heptatorch-typed-view-public2939-cold-originals-c10d-v1/HeptaTorch_TypedPublic2939_cold_CompleteOriginals_v1.tar.xz',bytes=10698776,sha256='30900297d49a16a7cdc0d5ae42742b9ec80474ea593acdbb518155fff75422d0',files=352,raw_bytes=147128048),
 dict(kind='regression',path='/tmp/heptatorch-empty2939-regression-originals-c10d-v1/HeptaTorch_TypedPublic2939_regression_CompleteOriginals_v1.tar.xz',bytes=3651676,sha256='d247f8cd01ef7fba4587639affb9df9370597e0034d91f0412b9690326b0e501',files=7293,raw_bytes=48347346),
]
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def git(b):return hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()
def save(p,b):
 with p.open('xb')as f:f.write(b)
def enc(o):return (json.dumps(o,sort_keys=True,indent=2)+'\n').encode()
def api(label,args,body=None):
 argv=['gh','api',*args];start=time.monotonic()
 with (OUT/(label+'.stdout')).open('xb')as out,(OUT/(label+'.stderr')).open('xb')as err:
  child=subprocess.run(argv,input=body,stdout=out,stderr=err,timeout=120,check=False)
 stdout=(OUT/(label+'.stdout')).read_bytes();stderr=(OUT/(label+'.stderr')).read_bytes()
 terminal=dict(argv=argv,exit_code=child.returncode,stdout_EOF=True,stderr_EOF=True,elapsed_seconds=time.monotonic()-start,stdout=pin(stdout),stderr=pin(stderr))
 save(OUT/(label+'.terminal.json'),enc(terminal));need(child.returncode==0,'original Git API process failed: '+label)
 return json.loads(stdout)
def complete_archive(spec):
 source=Path(spec['path']);need(source.resolve(strict=True)==source,'canonical original archive')
 before=source.stat();raw=source.read_bytes()
 need(stat.S_ISREG(before.st_mode)and before.st_nlink==1 and pin(raw)=={k:spec[k]for k in('bytes','sha256')},'whole fixed original XZ')
 with tarfile.open(fileobj=io.BytesIO(raw),mode='r:xz')as tar:
  members=tar.getmembers();need(len(members)==spec['files']+1 and len({x.name for x in members})==len(members)and all(x.isfile()for x in members),'entire original regular unique archive population')
  manifest_bytes=tar.extractfile('archive-manifest.json').read();manifest=json.loads(manifest_bytes)
  need(len(manifest['files'])==spec['files'] and manifest['file_count']==spec['files'] and manifest['total_bytes']==spec['raw_bytes'],'whole original manifest counts')
  need(set(x.name for x in members)==set(manifest['files'])|{'archive-manifest.json'},'complete bidirectional member census')
  for item in members:
   data=tar.extractfile(item).read()
   if item.name=='archive-manifest.json':need(data==manifest_bytes,'exact archived manifest')
   else:
    row=manifest['files'][item.name];need(pin(data)=={k:row[k]for k in('bytes','sha256')}and stat.S_IMODE(item.mode)==row['mode'],'each complete original member bytes and mode')
 need((source.parent/'manifest.json').read_bytes()==manifest_bytes,'independent saved manifest exact equality')
 return source,before,raw,dict(**spec,manifest=pin(manifest_bytes),all_original_archive_members_read=True,chunks=[])
def main():
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'isolated flags')
 need(not OUT.exists(),'fresh independent transport');OUT.mkdir()
 report=dict(schema='heptatorch.complete2939.archives-git-blobs.v1',status='FAIL',ref_changed=False,native_reexecuted=False,Torch_executed=False,archives=[])
 try:
  original=[complete_archive(spec)for spec in ARCHIVES]
  repo=api('00-repository',['repos/'+REPO]);need(repo['full_name']==REPO and repo.get('permissions',{}).get('push')is True,'existing authorized repository push permission')
  report['verified_existing_push_permission']=True
  for source,before,raw,row in original:
   report['archives'].append(row);kind=row['kind']
   for index,start in enumerate(range(0,len(raw),1<<20)):
    block=raw[start:start+(1<<20)];expected_git=git(block);name=kind+'.tar.xz.%03d'%index
    save(OUT/name,block)
    made=api(kind+'-%02d-post'%index,['--method','POST','repos/'+REPO+'/git/blobs','--input','-'],json.dumps(dict(content=base64.b64encode(block).decode(),encoding='base64')).encode())
    need(made['sha']==expected_git,'exact created Git blob')
    received=api(kind+'-%02d-get'%index,['repos/'+REPO+'/git/blobs/'+expected_git])
    need(received['sha']==expected_git and received['encoding']=='base64'and received['size']==len(block),'full ordinary Git blob metadata')
    actual=base64.b64decode(''.join(received['content'].split()),validate=True);need(actual==block and git(actual)==expected_git,'entire base64 Git blob readback')
    chunk=dict(name=name,offset=start,**pin(block),git_sha=expected_git,complete_remote_readback=True);row['chunks'].append(chunk);save(OUT/(kind+'-receipt-%03d.json'%index),enc(chunk))
   need(b''.join((OUT/c['name']).read_bytes()for c in row['chunks'])==raw,'complete contiguous archive chunk population')
   after=source.stat();fields=('st_dev','st_ino','st_size','st_mode','st_mtime_ns','st_ctime_ns','st_nlink')
   need(all(getattr(before,k)==getattr(after,k)for k in fields)and source.read_bytes()==raw,'whole original physical identity and bytes unchanged')
   row['whole_original_unchanged']=True
  report['status']='PASS_COMPLETE_TWO_ARCHIVES_BOUNDED_GIT_BLOB_TRANSPORT_NO_REF_CHANGE'
 except BaseException:report['error']=traceback.format_exc()
 save(OUT/'report.json',enc(report));print(json.dumps(report,sort_keys=True),flush=True)
 return 0 if report['status'].startswith('PASS_')else 1
if __name__=='__main__':raise SystemExit(main())
