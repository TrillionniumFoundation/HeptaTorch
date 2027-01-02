#!/usr/bin/env python3
"""Restore exact completed component originals into a new physical directory; execute none."""
import argparse,base64,hashlib,json,os,resource,signal,zlib
from pathlib import Path,PurePosixPath
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
def main():
 a=argparse.ArgumentParser(allow_abbrev=False);a.add_argument('--report',type=Path,required=True);a.add_argument('--parts',type=Path,required=True);a.add_argument('--output',type=Path,required=True);q=a.parse_args()
 resource.setrlimit(resource.RLIMIT_CPU,(30,30));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));signal.alarm(45)
 raw=q.report.read_bytes();assert len(raw)==14702 and hashlib.sha256(raw).hexdigest()=='47b10fb3ad331585d68e4d559650fb619f2915d20278a8a0f7b6355ad1030fc2';report=json.loads(raw);pieces=[]
 for i,row in enumerate(report['parts']):
  p=q.parts/Path(row['path']).name;b=p.read_bytes();assert pin(b)==row['carrier'];j=json.loads(b);d=base64.b64decode(j['data_base64'],validate=True)
  assert j['part']==row['part']==i and j['offset']==row['offset']==sum(map(len,pieces))and pin(d)==row['decoded'];pieces.append(d)
 compressed=b''.join(pieces);assert pin(compressed)==report['compressed'];decoder=zlib.decompressobj();packet=decoder.decompress(compressed)
 assert decoder.eof and not decoder.unused_data and not decoder.unconsumed_tail and pin(packet)==report['packet']
 obj=json.loads(packet);assert len(obj['originals'])==report['original_count']==27;assert len(set(x['path']for x in obj['originals']))==27
 q.output.mkdir(parents=True,exist_ok=False);new=[]
 for row in obj['originals']:
  relative=PurePosixPath(row['path']);assert not relative.is_absolute()and '..'not in relative.parts
  b=base64.b64decode(row['data_base64'],validate=True);assert pin(b)==row['content'];p=q.output/relative;p.parent.mkdir(parents=True,exist_ok=True)
  with p.open('xb')as f:assert f.write(b)==len(b);f.flush();os.fsync(f.fileno())
  assert p.read_bytes()==b;s=p.stat();new.append(dict(path=str(p),content=pin(b),new_physical_decimal_strings=[str(v)for v in(s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns,s.st_ctime_ns,s.st_mode)]))
 result=dict(status='PASS_EXACT_ORIGINAL_COMPONENT_BYTES_NEW_PHYSICAL_RESTORE',original_bytes=report['original_bytes'],files=new,native_executed=False,Torch_executed=False,source_VM_executed=False,old_physical_identity_inherited=False)
 (q.output/'RESTORE_REPORT.json').write_text(json.dumps(result,sort_keys=True,indent=2)+'\n');print(json.dumps(dict(status=result['status'],files=len(new))));return 0
if __name__=='__main__':raise SystemExit(main())
