#!/usr/bin/env python3
"""Package complete immutable report bytes without rewriting their contents."""
import argparse
import base64
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import stat
import sys
import lzma

def need(value,rule):
 if not value:raise ValueError(rule)

def read_original(path):
 path=Path(path);before=path.lstat()
 need(stat.S_ISREG(before.st_mode) and not path.is_symlink(),'ordinary complete report source')
 with path.open('rb') as stream:
  opened=os.fstat(stream.fileno());raw=stream.read();closed=os.fstat(stream.fileno())
 after=path.lstat()
 fields=lambda s:(s.st_dev,s.st_ino,s.st_mode,s.st_size,s.st_mtime_ns,s.st_ctime_ns,s.st_nlink)
 need(fields(before)==fields(opened)==fields(closed)==fields(after) and len(raw)==before.st_size,
      'every source byte read through EOF from the same immutable file')
 need(json.loads(raw) is not None,'complete JSON original parses without a discarded suffix')
 return raw,dict(path=str(path.resolve(strict=True)),bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),
  mode=stat.S_IMODE(before.st_mode),device=before.st_dev,inode=before.st_ino,
  mtime_ns=before.st_mtime_ns,ctime_ns=before.st_ctime_ns,nlink=before.st_nlink)

def main():
 p=argparse.ArgumentParser(description=__doc__,allow_abbrev=False)
 p.add_argument('--selection',type=Path,required=True);p.add_argument('--output',type=Path,required=True)
 a=p.parse_args()
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
      'isolated unoptimized lossless report packaging')
 selection_raw,selection_identity=read_original(a.selection);selection=json.loads(selection_raw)
 need(selection['schema']=='heptatorch.retained2478.complete-report-selection.v1'
      and isinstance(selection['reports'],dict) and selection['reports'],'explicit nonempty frozen report selection')
 need(not a.output.exists(),'new independent bundle without replacement')
 sources,objects={},{}
 for name,path in sorted(selection['reports'].items()):
  relative=PurePosixPath(name)
  need(name==relative.as_posix() and not relative.is_absolute() and '..' not in relative.parts
       and relative.suffix=='.json','canonical relative report name')
  raw,pin=read_original(path);digest=pin['sha256'];packed=lzma.compress(raw,format=lzma.FORMAT_XZ,preset=9)
  need(lzma.decompress(packed)==raw,'entire encoded object recovers the original byte sequence')
  object_row=dict(bytes=len(raw),sha256=digest,compressed_bytes=len(packed),
   compressed_sha256=hashlib.sha256(packed).hexdigest(),codec='xz+base64',data=base64.b64encode(packed).decode())
  if digest in objects:need(objects[digest]==object_row,'same content identity has the same full encoded object')
  objects[digest]=object_row;sources[name]=pin
 for name,pin in sources.items():
  raw,current=read_original(pin['path'])
  need(current==pin and raw==lzma.decompress(base64.b64decode(objects[pin['sha256']]['data'],validate=True)),
       'all original bytes and identities remain stable after whole packaging')
 need(read_original(a.selection)[0]==selection_raw,'entire explicit report selection unchanged')
 result=dict(schema='heptatorch.retained2478.complete-lossless-reports.v1',
  status='PACKAGED_COMPLETE_ORIGINAL_REPORT_BYTES',selection=selection_identity,
  scope=selection['scope'],reports=sources,objects=objects,
  report_count=len(sources),unique_objects=len(objects),
  total_original_report_bytes=sum(v['bytes'] for v in sources.values()),
  unique_original_bytes=sum(v['bytes'] for v in objects.values()),
  all_original_json_bytes_retained=True,numerical_qualification_reexecuted=False,
  original_native_or_Torch_execution_by_packager=False,original_files_modified=False,
  producer=dict(path=str(Path(__file__).resolve()),bytes=Path(__file__).stat().st_size,
     sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest()))
 encoded=json.dumps(result,sort_keys=True,indent=2).encode()+b'\n'
 a.output.parent.mkdir(parents=True,exist_ok=True)
 with a.output.open('xb') as stream:stream.write(encoded)
 need(a.output.read_bytes()==encoded,'whole newly written bundle read back')
 print(json.dumps({k:result[k] for k in ('status','report_count','unique_objects','total_original_report_bytes')}
   |dict(bundle_bytes=len(encoded),bundle_sha256=hashlib.sha256(encoded).hexdigest()),sort_keys=True),flush=True)
if __name__=='__main__':main()
