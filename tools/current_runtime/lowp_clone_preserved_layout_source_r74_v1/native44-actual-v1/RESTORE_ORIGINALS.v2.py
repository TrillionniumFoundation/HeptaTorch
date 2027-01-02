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
 need(pin(cb)=={"bytes":1467567,"sha256":"38a343da862dfe709941e3bacbf7c0b10ce6b7716c70d4c96f3550de0c634bc6","git_blob_sha":"3742314045816d37bded2a0da1edcf7ef481c7e2"},'complete carrier')
 need(pin(ib)=={"bytes":167000,"sha256":"ad0f0cf5d503bd08a583168c5d95c50b88bcda18506339507af3b8e86e8d9330","git_blob_sha":"3fa1314129ed281a09561f242232c15bd653071a"},'complete index')
 carrier=json.loads(cb);index=json.loads(ib);raw=base64.b64decode(carrier['complete_base64'],validate=True)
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
 report=dict(schema='heptatorch.clone44.restored-originals.v2',status='PASS_COMPLETE325_RESTORED_BYTES_MODES_MTIME',application_job=index['application_job'],original_application_status='FAIL_32_OF_44_132_OF_132',files=rows,source_index=pin(ib),completed_native_processes_this_restore=0,old_physical_identity_inherited=False)
 encoded=(json.dumps(report,sort_keys=True,indent=2)+'\n').encode();(out/'RESTORE_REPORT.json').write_bytes(encoded);print(json.dumps(dict(status=report['status'],members=len(rows),decoded_bytes=total)))
if __name__=='__main__':main()
