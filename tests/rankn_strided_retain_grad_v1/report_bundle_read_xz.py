#!/usr/bin/env python3
"""Independently recover every original JSON report, with complete framing and EOF."""
import argparse
import base64
import hashlib
import json
from pathlib import Path, PurePosixPath
import stat
import sys
import lzma

def require(value,rule):
 if not value:raise ValueError(rule)

def exact(path):
 path=Path(path);before=path.lstat()
 require(stat.S_ISREG(before.st_mode) and not path.is_symlink(),'ordinary original or bundle file')
 value=path.read_bytes();after=path.lstat()
 keys=('st_dev','st_ino','st_mode','st_size','st_mtime_ns','st_ctime_ns','st_nlink')
 require(all(getattr(before,k)==getattr(after,k) for k in keys) and len(value)==before.st_size,
         'entire same regular file read through EOF')
 return value

def main():
 parser=argparse.ArgumentParser(description=__doc__,allow_abbrev=False)
 parser.add_argument('--bundle',type=Path,required=True)
 parser.add_argument('--output',type=Path,required=True)
 parser.add_argument('--check-originals',action='store_true')
 parser.add_argument('--extract',type=Path)
 args=parser.parse_args()
 require(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         'isolated unoptimized complete bundle reader')
 before=exact(args.bundle);document=json.loads(before)
 require(document['schema']=='heptatorch.retained2478.complete-lossless-reports.v1'
         and document['status']=='PACKAGED_COMPLETE_ORIGINAL_REPORT_BYTES'
         and document['all_original_json_bytes_retained'] is True
         and document['original_files_modified'] is False,'complete lossless report contract')
 reports,objects=document['reports'],document['objects']
 require(len(reports)==document['report_count']>0 and len(objects)==document['unique_objects']>0,
         'exact nonempty report and object populations')
 require(set(objects)=={pin['sha256'] for pin in reports.values()},'every and only referenced complete object exists')
 decoded={};observed={}
 for digest,item in sorted(objects.items()):
  require(item['codec']=='xz+base64' and item['sha256']==digest and 0<=item['bytes']<=256*1024*1024,
          'bound complete original report length and exact codec')
  compressed=base64.b64decode(item['data'],validate=True)
  require(len(compressed)==item['compressed_bytes']
          and hashlib.sha256(compressed).hexdigest()==item['compressed_sha256'],'all compressed object bytes')
  decoder=lzma.LZMADecompressor(format=lzma.FORMAT_XZ,memlimit=256*1024*1024);raw=decoder.decompress(compressed,item['bytes']+1)
  require(decoder.eof and decoder.unused_data==b''
          and len(raw)==item['bytes'] and hashlib.sha256(raw).hexdigest()==digest,
          'complete independent decompression, exact EOF and every original byte')
  # XZ footer completion plus unused_data rejects truncated or concatenated streams.
  value=json.loads(raw);decoded[digest]=raw
  observed[digest]=dict(bytes=len(raw),sha256=digest,json_type=type(value).__name__,
      original_status=value.get('status') if isinstance(value,dict) else None)
 require(sum(pin['bytes'] for pin in reports.values())==document['total_original_report_bytes']
         and sum(len(raw) for raw in decoded.values())==document['unique_original_bytes'],
         'all original byte totals agree with complete decoded objects')
 if args.extract is not None:args.extract.mkdir(parents=True,exist_ok=False)
 for name,pin in sorted(reports.items()):
  relative=PurePosixPath(name)
  require(relative.as_posix()==name and not relative.is_absolute() and '..' not in relative.parts
          and relative.suffix=='.json','canonical report-relative extraction path')
  raw=decoded[pin['sha256']]
  require(len(raw)==pin['bytes'],'each report uses its complete declared original object')
  if args.check_originals:require(exact(pin['path'])==raw,'all decoded original bytes equal the current originals')
  if args.extract is not None:
   destination=args.extract.joinpath(*relative.parts);destination.parent.mkdir(parents=True,exist_ok=True)
   with destination.open('xb') as stream:stream.write(raw)
   require(exact(destination)==raw,'entire independently extracted report readback')
 require(exact(args.bundle)==before,'entire source bundle unchanged after complete readback')
 result=dict(schema='heptatorch.retained2478.complete-lossless-reports-readback.v1',
  status='PASS_ALL_ORIGINAL_REPORT_BYTES_INDEPENDENTLY_RECOVERED',scope=document['scope'],
  bundle=dict(path=str(args.bundle.resolve()),bytes=len(before),sha256=hashlib.sha256(before).hexdigest()),
  report_count=len(reports),unique_objects=len(objects),
  total_original_report_bytes=sum(pin['bytes'] for pin in reports.values()),objects=observed,
  every_original_path=dict((name,{k:pin[k] for k in ('path','bytes','sha256')}) for name,pin in reports.items()),
  current_originals_compared=args.check_originals,all_original_bytes_recovered=True,
  numerical_qualification_reexecuted=False,original_files_modified=False,
  native_executed=False,Torch_executed=False)
 args.output.parent.mkdir(parents=True,exist_ok=True)
 with args.output.open('x') as stream:json.dump(result,stream,sort_keys=True,indent=2);stream.write('\n')
 print(json.dumps({k:result[k] for k in ('status','report_count','unique_objects','total_original_report_bytes')},sort_keys=True),flush=True)
if __name__=='__main__':main()
