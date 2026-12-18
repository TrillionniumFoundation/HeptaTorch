#!/usr/bin/env python3
"""Transport one fixed completed archive through bounded ordinary Git blobs; no ref changes."""
import base64,hashlib,io,json,shutil,stat,subprocess,sys,time,traceback,zipfile
from pathlib import Path
SOURCE=Path('/tmp/heptatorch-view-countdiv2937-original876-preservation-c10d-v2/HeptaTorch_ViewCountDiv2937_Original876_CompleteInputsColdAndRaw_v1.zip')
OUT=Path('/tmp/heptatorch-view-countdiv2937-original876-git-transport-c10d-v1')
REPO='TrillionniumFoundation/HeptaTorch'
EXPECTED=dict(bytes=43399895,sha256='fad68c799c48ef532bc18c6cb52328b1e6d32d1a8ca1ed4ee68cbf55e736612f')
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def git(b):return hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()
def save(p,b):
 with p.open('xb')as f:f.write(b)
def enc(v):return (json.dumps(v,indent=2,sort_keys=True)+'\n').encode()
def api(label,args,body=None):
 argv=['gh','api',*args];started=time.monotonic()
 with (OUT/(label+'.stdout')).open('xb')as out,(OUT/(label+'.stderr')).open('xb')as err:
  p=subprocess.run(argv,input=body,stdout=out,stderr=err,timeout=120,check=False)
 stdout=(OUT/(label+'.stdout')).read_bytes();stderr=(OUT/(label+'.stderr')).read_bytes()
 save(OUT/(label+'.terminal.json'),enc(dict(argv=argv,exit_code=p.returncode,stdout_EOF=True,stderr_EOF=True,elapsed_seconds=time.monotonic()-started,stdout=pin(stdout),stderr=pin(stderr))))
 need(p.returncode==0,'Git API process failed: '+label);return json.loads(stdout)
def main():
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'isolated source-only transport')
 need(shutil.disk_usage(OUT.parent).free>=20*(1<<30),'original20GiB disk floor')
 need(not OUT.exists(),'independent new transport output');OUT.mkdir()
 report=dict(schema='heptatorch.countdiv2937.completed-archive-git-transport.v1',status='FAIL_RETAINED',ref_changed=False,native_or_Torch_reexecuted=False,Library_created_by_this_task=False,chunks=[])
 try:
  need(SOURCE.resolve(strict=True)==SOURCE,'canonical source archive');before=SOURCE.stat();raw=SOURCE.read_bytes()
  need(stat.S_ISREG(before.st_mode)and before.st_nlink==1 and pin(raw)==EXPECTED,'complete fixed original ZIP')
  members=[]
  with zipfile.ZipFile(io.BytesIO(raw))as z:
   need(len(z.infolist())==4 and len(set(z.namelist()))==4,'all four fixed archive members')
   for info in z.infolist():
    data=z.read(info);members.append(dict(name=info.filename,mode=stat.S_IMODE(info.external_attr>>16),**pin(data),complete_ZIP_CRC_and_EOF_read=True))
  report.update(original=EXPECTED,original_members=members,transport_envelope_unchanged=True)
  repo=api('00-repository',['repos/'+REPO]);need(repo['full_name']==REPO and repo.get('permissions',{}).get('push')is True,'existing authorized repository push')
  report['verified_existing_repository_push_permission']=True
  for index,start in enumerate(range(0,len(raw),1<<20)):
   block=raw[start:start+(1<<20)];wanted=git(block);name='complete.zip.part-%03d.bin'%index;save(OUT/name,block)
   made=api('%02d-post'%(index+1),['--method','POST','repos/'+REPO+'/git/blobs','--input','-'],json.dumps(dict(content=base64.b64encode(block).decode(),encoding='base64')).encode())
   need(made['sha']==wanted,'exact created blob')
   got=api('%02d-get'%(index+1),['repos/'+REPO+'/git/blobs/'+wanted])
   need(got['sha']==wanted and got['encoding']=='base64'and got['size']==len(block),'whole blob metadata')
   actual=base64.b64decode(''.join(got['content'].split()),validate=True);need(actual==block and git(actual)==wanted,'entire ordinary Git blob readback')
   row=dict(name=name,offset=start,**pin(block),git_sha=wanted,entire_remote_readback=True);report['chunks'].append(row);save(OUT/('receipt-%03d.json'%index),enc(row))
  need(b''.join((OUT/r['name']).read_bytes()for r in report['chunks'])==raw,'complete contiguous archive')
  after=SOURCE.stat();fields=('st_dev','st_ino','st_size','st_mode','st_mtime_ns','st_ctime_ns','st_nlink')
  need(all(getattr(before,k)==getattr(after,k)for k in fields)and SOURCE.read_bytes()==raw,'entire original inode and bytes unchanged')
  report['status']='PASS_COMPLETE_ARCHIVE_GIT_BLOBS_FULL_READBACK_NO_REF_CHANGE'
 except BaseException:report['error']=traceback.format_exc()
 save(OUT/'report.json',enc(report));print(json.dumps(report,sort_keys=True),flush=True)
 return 0 if report['status'].startswith('PASS_')else 1
if __name__=='__main__':raise SystemExit(main())
