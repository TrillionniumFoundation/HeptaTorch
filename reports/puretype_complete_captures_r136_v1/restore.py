#!/usr/bin/env python3
"""Restore every original capture byte from the immutable in-repository parts."""
import argparse,base64,hashlib,json,stat,zipfile
from pathlib import Path
HERE=Path(__file__).resolve().parent
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def read(path):
 p=Path(path);a=p.lstat()
 if not stat.S_ISREG(a.st_mode) or p.is_symlink() or a.st_nlink!=1:raise ValueError('ordinary complete input required')
 b=p.read_bytes();z=p.lstat()
 if len(b)!=a.st_size or any(getattr(a,k)!=getattr(z,k) for k in ('st_dev','st_ino','st_mode','st_nlink','st_size','st_mtime_ns','st_ctime_ns')):raise ValueError('input changed')
 return b
def main():
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument('--output',type=Path,required=True);p.add_argument('--extract',action='store_true');a=p.parse_args()
 plan_raw=read(HERE/'transport-plan.json');plan=json.loads(plan_raw)
 manifest_raw=read(HERE/'manifest.json')
 assert pin(manifest_raw)=={k:plan['manifest'][k] for k in ('bytes','sha256')}
 manifest=json.loads(manifest_raw);whole=bytearray();inputs={}
 for part in plan['parts']:
  rel=Path(part['path']);assert not rel.is_absolute() and '..' not in rel.parts
  data=read(HERE/rel);assert pin(data)==part['encoded']
  raw=base64.b64decode(data,validate=True);assert pin(raw)==part['raw'] and len(whole)==part['offset']
  assert hashlib.sha1(b'blob '+str(len(data)).encode()+b'\0'+data).hexdigest()==part['git_blob']
  whole.extend(raw);inputs[str(rel)]=pin(data)
 assert len(plan['parts'])==42 and pin(whole)=={k:plan['archive'][k] for k in ('bytes','sha256')} and manifest['archive']==plan['archive']
 assert manifest['files']==len(manifest['entries'])==323 and manifest['uncompressed_bytes']==sum(e['bytes'] for e in manifest['entries'])==26137801
 a.output.mkdir(parents=True,exist_ok=False);target=a.output/Path(plan['archive']['path']).name
 with target.open('xb') as f:f.write(whole)
 with zipfile.ZipFile(target) as z:
  assert z.testzip() is None and z.namelist()==[e['path'] for e in manifest['entries']]
  for e in manifest['entries']:
   name=Path(e['path']);assert not name.is_absolute() and '..' not in name.parts
   raw=z.read(e['path']);assert pin(raw)=={k:e[k] for k in ('bytes','sha256')} and stat.S_IMODE(z.getinfo(e['path']).external_attr>>16)==e['mode']
   if a.extract:
    out=a.output/'contents'/name;out.parent.mkdir(parents=True,exist_ok=True)
    with out.open('xb') as f:f.write(raw)
    out.chmod(e['mode']);assert pin(read(out))=={k:e[k] for k in ('bytes','sha256')}
 for rel,w in inputs.items():assert pin(read(HERE/rel))==w
 assert read(HERE/'manifest.json')==manifest_raw and read(HERE/'transport-plan.json')==plan_raw
 report=dict(status='PASS_COMPLETE_ORIGINAL_CAPTURE_RESTORE',archive=dict(path=str(target),**pin(read(target))),files=323,uncompressed_bytes=26137801,all_original_bytes_and_modes_verified=True,extracted=a.extract,native_executed=False,Torch_executed=False)
 (a.output/'restore-report.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report))
if __name__=='__main__':main()
