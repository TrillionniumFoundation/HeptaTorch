#!/usr/bin/env python3
"""Publish one exact original failed216 archive blob with the existing Git credential."""
import base64,hashlib,io,json,lzma,stat,subprocess,sys,time,traceback,zipfile
from pathlib import Path,PurePosixPath
SOURCE=Path('/tmp/heptatorch-viewbounds216-original2954-failure-custody-c10d-v1/complete-originals.zip.xz')
MANIFEST=SOURCE.parent/'complete-file-manifest.json'
OUT=Path('/tmp/heptatorch-viewbounds216-original2954-failure-git-transport-c10d-v2')
REPO='TrillionniumFoundation/HeptaTorch'
def need(ok,message):
 if not ok:raise AssertionError(message)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def git(raw):return hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()
def enc(v):return(json.dumps(v,sort_keys=True,indent=2)+'\n').encode()
def save(path,raw):
 with path.open('xb')as f:f.write(raw)
def api(label,args,body=None):
 argv=['gh','api',*args];start=time.monotonic()
 with (OUT/(label+'.stdout')).open('xb')as stdout,(OUT/(label+'.stderr')).open('xb')as stderr:child=subprocess.run(argv,input=body,stdout=stdout,stderr=stderr,timeout=120,check=False)
 stdout=(OUT/(label+'.stdout')).read_bytes();stderr=(OUT/(label+'.stderr')).read_bytes();save(OUT/(label+'.terminal.json'),enc(dict(argv=argv,exit_code=child.returncode,stdout_EOF=True,stderr_EOF=True,stdout=pin(stdout),stderr=pin(stderr),elapsed_seconds=time.monotonic()-start)));need(child.returncode==0,'original Git API failed '+label);return json.loads(stdout)
def main():
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'isolated flags');OUT.mkdir(exist_ok=False);save(OUT/'executed.py',sys.stdin.buffer.read())
 report=dict(schema='heptatorch.original216-failure.git-transport.v1',status='FAIL',ref_changed=False,native_executed=False,Torch_executed=False,same_existing_credentials=True)
 try:
  need(SOURCE.resolve(strict=True)==SOURCE and MANIFEST.resolve(strict=True)==MANIFEST,'canonical original files');before=SOURCE.lstat();before_manifest=MANIFEST.lstat();need(stat.S_ISREG(before.st_mode)and before.st_nlink==1 and stat.S_ISREG(before_manifest.st_mode)and before_manifest.st_nlink==1,'single regular original archive and manifest')
  raw=SOURCE.read_bytes();need(pin(raw)==dict(bytes=825808,sha256='60b04653c55c7048a1adb8ead7159bdf2989a891c97571da6ee7f09cee2cead6'),'whole original archive');manifest_raw=MANIFEST.read_bytes();manifest=json.loads(manifest_raw);need(pin(manifest_raw)==dict(bytes=135483,sha256='2ba3c00d87569e691cb98b619f5bb43e8f261bb81753f090363f4d2ff64aec62'),'exact complete original manifest')
  decoder=lzma.LZMADecompressor();zip_raw=decoder.decompress(raw);need(decoder.eof and not decoder.unused_data and pin(zip_raw)==dict(bytes=22042571,sha256='aec6aa586a94cd21a02a08cfb555aab23c9260f21d146fd1b4a4666e452d7dfc'),'whole XZ CRC64/EOF and exact original ZIP')
  with zipfile.ZipFile(io.BytesIO(zip_raw))as archive:
   infos=archive.infolist();need(len(infos)==len(manifest)==311 and len({i.filename for i in infos})==311 and set(archive.namelist())==set(manifest),'all original paths bidirectionally')
   total=0
   for info in infos:
    name=PurePosixPath(info.filename);need(not name.is_absolute()and '..'not in name.parts and str(name)==info.filename and stat.S_ISREG(info.external_attr>>16),'regular original member');data=archive.read(info);row=manifest[info.filename];need(pin(data)=={k:row[k]for k in('bytes','sha256')}and stat.S_IMODE(info.external_attr>>16)==row['mode'],'every original member CRC/EOF/SHA/mode');total+=len(data)
   need(total==21968245 and archive.testzip()is None,'all original payload bytes and full CRC')
  report.update(original=pin(raw),zip=pin(zip_raw),manifest=pin(manifest_raw),files=311,original_bytes=total,all_original_members_verified=True)
  rate=api('00-natural-rate',['rate_limit'])['resources']['core'];need(rate['remaining']>=6,'existing natural quota available before writes');report['natural_core_quota']=rate
  repository=api('01-repository',['repos/'+REPO]);need(repository['full_name']==REPO and repository.get('permissions',{}).get('push')is True,'existing authorized repository push permission')
  expected=git(raw);made=api('02-post',['--method','POST','repos/'+REPO+'/git/blobs','--input','-'],json.dumps(dict(content=base64.b64encode(raw).decode(),encoding='base64')).encode());need(made['sha']==expected,'exact original blob created');report['git_sha']=expected
  fetched=api('03-get',['repos/'+REPO+'/git/blobs/'+expected]);need(fetched['sha']==expected and fetched['size']==len(raw)and fetched['encoding']=='base64','whole remote blob metadata');received=base64.b64decode(''.join(fetched['content'].split()),validate=True);need(received==raw and git(received)==expected,'complete remote original bytes')
  fields=('st_dev','st_ino','st_size','st_mode','st_mtime_ns','st_ctime_ns','st_nlink');after=SOURCE.lstat();after_manifest=MANIFEST.lstat();need(all(getattr(before,k)==getattr(after,k)and getattr(before_manifest,k)==getattr(after_manifest,k)for k in fields)and SOURCE.read_bytes()==raw and MANIFEST.read_bytes()==manifest_raw,'every original byte and physical identity unchanged')
  report.update(status='PASS_COMPLETE_ORIGINAL216_FAILURE_GIT_BLOB_NO_REF_CHANGE',complete_remote_readback=True,all_original_inputs_unchanged=True)
 except BaseException:report['error']=traceback.format_exc()
 save(OUT/'report.json',enc(report));print(json.dumps(report,sort_keys=True),flush=True);return 0 if report['status'].startswith('PASS_')else 1
if __name__=='__main__':raise SystemExit(main())
