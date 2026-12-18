#!/usr/bin/env python3
"""Losslessly transport a fixed completed archive as bounded ordinary Git blobs; no ref writes."""
import base64,hashlib,io,json,lzma,stat,subprocess,sys,time,traceback,zipfile
from pathlib import Path
SOURCE=Path('/tmp/heptatorch-f16-empty348-complete-originals-c10d-v1/complete.zip')
OUT=Path('/tmp/heptatorch-f16-empty348-originals-git-transport-c10d-v1')
REPO='TrillionniumFoundation/HeptaTorch'
EXPECTED=dict(bytes=9111290,sha256='f122f1cd31e95699c82e441dce562eef1e302dda107334d9fcc9e56358226516')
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
def main():
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'isolated flags')
 need(not OUT.exists(),'fresh independent transport');OUT.mkdir()
 report=dict(schema='heptatorch.complete-half348-archive-git-blobs.v1',status='FAIL',ref_changed=False,native_reexecuted=False,chunks=[])
 try:
  need(SOURCE.resolve(strict=True)==SOURCE,'canonical original archive');before=SOURCE.stat();raw=SOURCE.read_bytes()
  need(stat.S_ISREG(before.st_mode)and before.st_nlink==1 and pin(raw)==EXPECTED,'whole fixed original ZIP')
  with zipfile.ZipFile(io.BytesIO(raw))as z:
   manifest=json.loads(z.read('manifest.json'));need(len(manifest['files'])==7284 and len(z.namelist())==7285,'entire original archive population')
   for name,row in manifest['files'].items():
    info=z.getinfo('files/'+name);data=z.read(info);need(pin(data)=={k:row[k]for k in ('bytes','sha256')}and stat.S_IMODE(info.external_attr>>16)==row['mode'],'each complete original member')
  packed=lzma.compress(raw,format=lzma.FORMAT_XZ,preset=7);need(lzma.decompress(packed)==raw,'entire new lossless transport envelope')
  save(OUT/'complete.zip.xz',packed);report.update(original=EXPECTED,transport=pin(packed),whole_original_member_count=7284)
  repo=api('00-repository',['repos/'+REPO]);need(repo['full_name']==REPO and repo.get('permissions',{}).get('push')is True,'existing authorized repository push permission')
  report['verified_existing_push_permission']=True
  for index,start in enumerate(range(0,len(packed),1<<20)):
   block=packed[start:start+(1<<20)];expected_git=git(block);name='complete.zip.xz.%03d'%index
   save(OUT/name,block)
   made=api('%02d-post'%(index+1),['--method','POST','repos/'+REPO+'/git/blobs','--input','-'],json.dumps(dict(content=base64.b64encode(block).decode(),encoding='base64')).encode())
   need(made['sha']==expected_git,'exact created Git blob')
   received=api('%02d-get'%(index+1),['repos/'+REPO+'/git/blobs/'+expected_git])
   need(received['sha']==expected_git and received['encoding']=='base64'and received['size']==len(block),'full ordinary Git blob metadata')
   actual=base64.b64decode(''.join(received['content'].split()),validate=True);need(actual==block and git(actual)==expected_git,'entire base64 Git blob readback')
   row=dict(name=name,offset=start,**pin(block),git_sha=expected_git,complete_remote_readback=True);report['chunks'].append(row);save(OUT/('receipt-%03d.json'%index),enc(row))
  need(b''.join((OUT/r['name']).read_bytes()for r in report['chunks'])==packed,'complete contiguous transport population')
  after=SOURCE.stat();fields=('st_dev','st_ino','st_size','st_mode','st_mtime_ns','st_ctime_ns','st_nlink')
  need(all(getattr(before,k)==getattr(after,k)for k in fields)and SOURCE.read_bytes()==raw,'whole original physical identity and bytes unchanged')
  report['status']='PASS_COMPLETE_ARCHIVE_BOUNDED_GIT_BLOB_TRANSPORT_NO_REF_CHANGE'
 except BaseException:report['error']=traceback.format_exc()
 save(OUT/'report.json',enc(report));print(json.dumps(report,sort_keys=True),flush=True)
 return 0 if report['status'].startswith('PASS_')else 1
if __name__=='__main__':raise SystemExit(main())
