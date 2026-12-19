#!/usr/bin/env python3
"""Materialize exactly357 frozen sources and24 actual source-only reports into a new root."""
import argparse,hashlib,json,os,stat,zlib
from pathlib import Path
ARCHIVE=dict(bytes=1469026,sha256='aec6600da3c10602d4ab778fc4f522aa6324a2820fc8bbbeec60c75f11864195')
RAW=dict(bytes=3246136,sha256='4646a45386d73a06a214b0173679b7c76dd38b6d58832e2dde7475f1a24c9cf7')
MANIFESTS={'f32':dict(bytes=28386,sha256='58bad63ab74b7b566e9aad5029e0914f48b28783baed97140233dc9e82dd079f'),'f64':dict(bytes=30597,sha256='cdbd546807fc38cf0b3c3f7d51a06acb18573adb209ba2015abab4cec6aeaa08')}
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def unique(pairs):
 out={}
 for key,value in pairs:
  if key in out:raise ValueError('duplicate JSON key')
  out[key]=value
 return out
def main():
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument('--archive',required=True,type=Path);p.add_argument('--output',required=True,type=Path);a=p.parse_args();os.umask(0o022)
 assert not a.output.exists() and not a.output.is_symlink()
 before=a.archive.lstat();assert stat.S_ISREG(before.st_mode) and before.st_nlink==1 and not a.archive.is_symlink()
 packed=a.archive.read_bytes();after=a.archive.lstat();assert all(getattr(before,k)==getattr(after,k) for k in ('st_dev','st_ino','st_mode','st_nlink','st_size','st_mtime_ns','st_ctime_ns'))
 assert pin(packed)==ARCHIVE;decoder=zlib.decompressobj(31);raw=decoder.decompress(packed)+decoder.flush()
 assert decoder.eof and not decoder.unused_data and not decoder.unconsumed_tail and pin(raw)==RAW
 doc=json.loads(raw,object_pairs_hook=unique);assert doc['schema']=='heptatorch.complete-utf8-source-bundle.v1'
 files,blobs=doc['files'],doc['blobs'];assert len(files)==382 and len(blobs)==114
 assert sum(n.startswith('sources/f32/') for n in files)==172 and sum(n.startswith('sources/f64/') for n in files)==185
 assert {n for group in doc['groups'].values() for n in group}==set(files)
 for digest,text in blobs.items():assert type(text) is str and hashlib.sha256(text.encode()).hexdigest()==digest
 for name,want in files.items():
  relative=Path(name);assert not relative.is_absolute() and '..' not in relative.parts and relative.as_posix()==name and '\\' not in name
  assert name.startswith(('sources/','actual-source-gates/')) and want['mode']==0o644
  assert pin(blobs[want['sha256']].encode())=={k:want[k] for k in ('bytes','sha256')}
 for variant,want in MANIFESTS.items():assert {k:files['sources/'+variant+'/source-manifest.json'][k] for k in ('bytes','sha256')}==want
 a.output.mkdir(parents=True,exist_ok=False)
 for name,want in files.items():
  target=a.output/name;target.parent.mkdir(parents=True,exist_ok=True)
  with target.open('xb') as stream:stream.write(blobs[want['sha256']].encode())
  target.chmod(0o644);assert pin(target.read_bytes())=={k:want[k] for k in ('bytes','sha256')}
  s=target.lstat();assert stat.S_ISREG(s.st_mode) and s.st_nlink==1 and stat.S_IMODE(s.st_mode)==0o644
 assert {f.relative_to(a.output).as_posix() for f in a.output.rglob('*') if f.is_file()}==set(files)
 report=dict(status='PASS_COMPLETE357_FROZEN_SOURCES_AND24_ACTUAL_SOURCE_ONLY_REPORTS_INSTALLED',archive=ARCHIVE,uncompressed=RAW,files=files,source_files=357,original_physical_inodes_claimed=False,source_gates_reexecuted=False,compiler_executed=False,native_executed=False,Torch_executed=False,numerical_qualification_granted=False)
 (a.output/'installation-report.json').write_text(json.dumps(report,sort_keys=True,indent=2)+'\n')
 print(json.dumps({k:report[k] for k in ('status','archive','uncompressed','source_files')}),flush=True)
if __name__=='__main__':main()
