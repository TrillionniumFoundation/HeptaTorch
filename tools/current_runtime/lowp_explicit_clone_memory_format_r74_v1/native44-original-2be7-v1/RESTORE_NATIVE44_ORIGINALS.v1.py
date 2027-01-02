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
 need(pin(cb)=={"bytes":1258144,"sha256":"c187e154837c92bce4a4285d3ce3282c9fdf8ed60e16334af4d955a4166c5a4d","git_blob_sha":"97c9d20cb2b3636522021001cb9c4040b55c7c3d"},'complete carrier')
 need(pin(ib)=={"bytes":167970,"sha256":"dc21279c70d667735592a1717facc6097a8f43542213c85e9e8c4f29b5f318f4","git_blob_sha":"5a5a769505f8e7e7cd1d8f9a4a1cd119e9bfa5a7"},'complete index')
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
 report=dict(schema='heptatorch.clone44.restored-originals.v1',status='PASS_COMPLETE327_RESTORED_BYTES_MODES_MTIME',application_job=index['application_job'],original_application_status='FAIL_26_OF_44_96_OF_132',files=rows,source_index=pin(ib),completed_native_processes_this_restore=0,old_physical_identity_inherited=False)
 encoded=(json.dumps(report,sort_keys=True,indent=2)+'\n').encode();(out/'RESTORE_REPORT.json').write_bytes(encoded);print(json.dumps(dict(status=report['status'],members=len(rows),decoded_bytes=total)))
if __name__=='__main__':main()
