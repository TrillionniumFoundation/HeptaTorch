#!/usr/bin/env python3
"""Reconstruct only the two immutable original captures into fresh directories."""
from pathlib import Path,PurePosixPath
import argparse,hashlib,json,os,stat,tarfile
def need(ok,msg):
 if not ok:raise AssertionError(msg)
def signature(s):
 return (s.st_dev,s.st_ino,s.st_size,s.st_mode,s.st_mtime_ns,s.st_ctime_ns,s.st_nlink)
def pin(raw):
 return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
FIXED={"first":{"manifest":{"bytes":90638,"sha256":"89c8e74649df674ecdbac9feffd714f19723c8c9464802ba4d4b83d94440a1e2"},"archive":{"bytes":95836,"sha256":"6b7a90479a8237b1a6caacbadf712456c34969348413d32d8205a557bea7dbbd"},"files":205,"bytes":1539685},"tail":{"manifest":{"bytes":40760,"sha256":"870a58ed3677268ddb6c88847150cebfa21c9e8154a896d0e8f17bf1b36d60b1"},"archive":{"bytes":58128,"sha256":"372c273d1eec174562ce88da3a8b0f30290eb528ca45dbbb0d6c25758dcd8925"},"files":92,"bytes":643297}}
def main():
 p=argparse.ArgumentParser()
 for n in ('input','output'):p.add_argument('--'+n,type=Path,required=True)
 a=p.parse_args();root=a.input.resolve(strict=True);out=a.output.resolve()
 need(not out.exists(),'new restored identity; no original directory changes')
 out.mkdir(parents=True);results={}
 for group,wanted in FIXED.items():
  manifest_raw=(root/(group+'-manifest.json')).read_bytes()
  need(pin(manifest_raw)==wanted['manifest'],'whole original lossless manifest')
  manifest=json.loads(manifest_raw)
  archive=root/(group+'.tar.xz');before=archive.stat();raw=archive.read_bytes()
  need(pin(raw)==wanted['archive']and stat.S_ISREG(before.st_mode)and before.st_nlink==1,'whole compressed original archive')
  target=out/group;target.mkdir();seen=set();total=0
  with tarfile.open(archive,'r:xz')as tar:
   members=tar.getmembers();need(len(members)==wanted['files'],'full original member count')
   for member in members:
    name=member.name;parts=PurePosixPath(name)
    need(member.isfile()and not parts.is_absolute()and '..'not in parts.parts and str(parts)==name
         and name not in seen and name in manifest['members'],'fixed regular relative original member')
    row=manifest['members'][name];need(member.size==row['bytes']and member.mode==row['mode'],'complete member size and mode')
    stream=tar.extractfile(member);body=stream.read();need(pin(body)=={k:row[k]for k in ('bytes','sha256')},'whole original member')
    need(hashlib.sha1(b'blob '+str(len(body)).encode()+b'\0'+body).hexdigest()==row['git_blob_sha1'],'whole member Git identity')
    path=target.joinpath(*parts.parts);path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('xb')as f:f.write(body)
    os.chmod(path,row['mode']);state=path.stat()
    need(state.st_nlink==1 and pin(path.read_bytes())==pin(body)
         and stat.S_IMODE(state.st_mode)==row['mode'],'each new restored body independently reread')
    seen.add(name);total+=len(body)
  need(seen==set(manifest['members'])and len(seen)==manifest['files']==wanted['files']
       and total==manifest['bytes']==wanted['bytes'],'complete original census')
  need(signature(archive.stat())==signature(before) and archive.read_bytes()==raw,'compressed original unchanged')
  actual=set()
  for path in target.rglob('*'):
   s=path.lstat()
   if stat.S_ISREG(s.st_mode):
    need(s.st_nlink==1,'separate restored regular file');actual.add(path.relative_to(target).as_posix())
   else:need(stat.S_ISDIR(s.st_mode),'no extra symlink or special entry')
  need(actual==seen,'all restored regular files exactly present')
  results[group]=dict(files=len(seen),bytes=total,original_archive=wanted['archive'],original_manifest=wanted['manifest'])
 result=dict(schema='heptatorch.saved219.controls-original-restoration.v1',status='PASS_ALL_ORIGINAL_MEMBERS',
  groups=results,restored_files_have_new_physical_identity=True,native_executed=False,Torch_executed=False)
 with(out/'restoration.json').open('x')as f:f.write(json.dumps(result,sort_keys=True,indent=2)+'\n')
 print(json.dumps(result,sort_keys=True))
if __name__=='__main__':main()
