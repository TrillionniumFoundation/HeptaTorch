#!/usr/bin/env python3
from pathlib import Path,PurePosixPath
import base64,hashlib,io,json,lzma,os,stat,tarfile
ROOT=Path('/dev/shm/heptatorch_scope_saved60001_integration_v1')
def need(x,m):
 if not x:raise AssertionError(m)
def pin(raw):
 return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),git_blob_sha1=hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest())
def put(path,raw,mode=0o644):
 path.parent.mkdir(parents=True,exist_ok=True)
 fd=os.open(path,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,mode)
 with os.fdopen(fd,'wb')as s:os.fchmod(s.fileno(),mode);s.write(raw)
 need(path.read_bytes()==raw and path.lstat().st_nlink==1,'complete new local reconstruction')
cfg=json.loads((ROOT/'inputs/original-inputs.json').read_text())
for group in ('native','pure','parent_modules','formal'):
 for name,text in cfg[group].items():
  put(ROOT/'recovered-sources'/group/name,text.encode())
for name,row in cfg['official'].items():
 raw=row['text'].encode();need(pin(raw)=={k:row[k]for k in ('bytes','sha256','git_blob_sha1')},'official source full identity')
 put(ROOT/'recovered-sources/official'/name,raw)
put(ROOT/'recovered-sources/parent-workflow.yml',cfg['parent_workflow'].encode())
parts=[];offset=0
for index in range(2):
 p=json.loads((ROOT/'inputs'/('native-archive-part-'+str(index)+'.json')).read_text())
 raw=base64.b64decode(p['data_base64'],validate=True)
 need(p['offset']==offset and len(raw)==p['bytes'] and hashlib.sha256(raw).hexdigest()==p['sha256'],'whole original transport part')
 parts.append(raw);offset+=len(raw)
compressed=b''.join(parts)
manifest=json.loads((ROOT/'inputs/native-original-manifest.json').read_text())
need(pin(compressed)=={k:manifest['archive'][k]for k in ('bytes','sha256','git_blob_sha1')},'whole original native archive')
put(ROOT/'original-native20.tar.xz',compressed)
d=lzma.LZMADecompressor(format=lzma.FORMAT_XZ,memlimit=64<<20)
decoded=d.decompress(compressed,max_length=64<<20)
need(d.eof and not d.unused_data and len(decoded)<64<<20,'bounded complete single original archive')
out=ROOT/'original-native20'
need(not out.exists(),'fresh independent reconstruction')
out.mkdir()
seen={};total=0
with tarfile.open(fileobj=io.BytesIO(decoded),mode='r:')as tf:
 for member in tf:
  name=member.name;q=PurePosixPath(name)
  need(member.isreg() and not q.is_absolute() and '..'not in q.parts and str(q)==name and name not in seen,'unique original ordinary member')
  need(name in manifest['members'],'complete original membership')
  row=manifest['members'][name];raw=tf.extractfile(member).read()
  need(pin(raw)=={k:row[k]for k in ('bytes','sha256','git_blob_sha1')}and member.mode==row['mode'],'whole original bytes/mode')
  put(out/name,raw,member.mode);seen[name]=pin(raw);total+=len(raw)
need(set(seen)==set(manifest['members'])and len(seen)==manifest['files']==823 and total==manifest['bytes']==28030727,'complete823 original payload')
result=dict(status='PASS_READ_ONLY_NATIVE20_ARCHIVE_RECONSTRUCTION',archive=pin(compressed),files=len(seen),bytes=total,new_root=str(out),new_physical_identity_not_original=True,product_executed=False,Torch_executed=False)
put(ROOT/'restore-native20-report.json',(json.dumps(result,sort_keys=True,indent=2)+'\n').encode())
print(json.dumps(result,sort_keys=True))
