#!/usr/bin/env python3
"""Restore frozen clone44 originals into a new directory; no model or native execution."""
import argparse,base64,hashlib,io,json,os,resource,signal,stat,zipfile,zlib
from pathlib import Path
resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));signal.alarm(15)
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
def main():
 a=argparse.ArgumentParser();a.add_argument('--carrier',required=True);a.add_argument('--index',required=True);a.add_argument('--output',required=True);q=a.parse_args()
 cb=Path(q.carrier).read_bytes();ib=Path(q.index).read_bytes()
 need(pin(cb)=={"bytes":1463061,"sha256":"45817d01c3e629a32030a031fc4de4e563f01278f8fbbd9f6274b8c0c818a989","git_blob_sha":"dd292f20187aa2f3a48c62dbc5c10db78369bd84"},'complete carrier')
 need(pin(ib)=={"bytes":166997,"sha256":"2126d32364f6834d79994dee4ee4ae2cf074945f28d7e9a5dc2109e6d073a03a","git_blob_sha":"095bb16295cb151a0c9b81cb004ba5278a59eae5"},'complete index')
 carrier=json.loads(cb);index=json.loads(ib);raw=base64.b64decode(carrier['base64'],validate=True)
 need(pin(raw)==index['archive'],'whole ZIP')
 out=Path(q.output);need(out.is_absolute()and not out.exists(),'new absolute output');out.mkdir(parents=True)
 original={r['path']:r for r in index['members']};rows=[];total=0
 with zipfile.ZipFile(io.BytesIO(raw))as archive:
  entries=archive.infolist();need(len(entries)==index['member_count']and len(original)==len(entries),'complete unique population')
  for member in entries:
   name=member.filename;need(name in original and not name.startswith('/')and '..'not in Path(name).parts and not member.is_dir(),'safe exact member')
   expected=original[name];body=archive.read(member);need(pin(body)==expected['content'],'whole member pin')
   need((member.external_attr>>16)&4095==int(expected['mode']),'whole original mode')
   path=out/name;path.parent.mkdir(parents=True,exist_ok=True)
   with path.open('xb')as f:need(f.write(body)==len(body),'whole write')
   os.chmod(path,int(expected['mode']));stamp=int(expected['mtime_ns']);os.utime(path,ns=(stamp,stamp))
   need(path.read_bytes()==body,'complete readback');s=path.stat();rows.append(dict(path=name,content=pin(body),new_physical_decimal_strings=[str(getattr(s,k))for k in('st_dev','st_ino','st_mode','st_size','st_mtime_ns','st_ctime_ns')]))
   total+=len(body)
 need(total==index['decoded_bytes'],'all decoded bytes')
 report=dict(schema='heptatorch.clone44.restored-originals.v2',status='PASS_COMPLETE325_RESTORED_BYTES_MODES_MTIME',application_job=index['application_job'],original_application_status='PASS_44_OF_44_132_OF_132',files=rows,source_index=pin(ib),completed_native_processes_this_restore=0,old_physical_identity_inherited=False)
 encoded=(json.dumps(report,sort_keys=True,indent=2)+'\n').encode();(out/'RESTORE_REPORT.json').write_bytes(encoded);print(json.dumps(dict(status=report['status'],members=len(rows),decoded_bytes=total)))
if __name__=='__main__':main()
