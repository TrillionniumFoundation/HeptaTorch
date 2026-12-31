#!/usr/bin/env python3
"""Whole ZIP/custody validation and bounded extraction of SGD164 audit dependencies."""
import argparse,binascii,gzip,hashlib,json,os,stat,zipfile
from pathlib import Path,PurePosixPath
EXPECTED=dict(bytes=58913447,sha256='95f21504262e55b302d45400451c74cc236186faaf2e98e3341d90e23d22778a')
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def need(ok,msg):
 if not ok:raise AssertionError(msg)
def version(s):return(s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns)
def archive(path,output):
 need(not path.is_symlink()and path.is_file(),'ordinary archive')
 before=version(path.stat());h=hashlib.sha256();n=0
 with path.open('rb')as f:
  for b in iter(lambda:f.read(262144),b''):h.update(b);n+=len(b)
 need(dict(bytes=n,sha256=h.hexdigest())==EXPECTED,'fixed complete ZIP identity')
 output.mkdir(exist_ok=False);inv=[];extracted=[]
 with zipfile.ZipFile(path)as z:
  infos=z.infolist();need(len(infos)==11787,'complete fixed archive population');names=set()
  for i in infos:
   name=i.filename;q=PurePosixPath(name)
   need(name and '\x00'not in name and '\\'not in name and not q.is_absolute()and all(x not in ('','.','..')for x in name.rstrip('/').split('/'))and str(q)==name.rstrip('/'),'canonical safe ZIP member')
   need(name not in names,'unique ZIP member');names.add(name)
   mode=(i.external_attr>>16)&0xffff;need(not i.flag_bits&1 and (stat.S_IFMT(mode)in(0,stat.S_IFREG,stat.S_IFDIR)),'unencrypted ordinary ZIP member')
   need(not i.is_dir(),'fixed artifact contains only regular members')
   for a in q.parents:
    if str(a)!='.':need(str(a)not in names,'no file ancestor collision')
  for name in names:
   for ancestor in PurePosixPath(name).parents:
    if str(ancestor)!='.':need(str(ancestor)not in names,'no file ancestor collision in complete closed name set')
  for i in infos:
   selected=i.filename.startswith(('sgd-lifecycle/','machine/','native/','source/'))or i.filename=='sgd-lifecycle-tests.log'
   target=output.joinpath(*PurePosixPath(i.filename).parts)if selected else None
   if target is not None:target.parent.mkdir(parents=True,exist_ok=True)
   stream=target.open('xb')if target is not None else None
   h=hashlib.sha256();crc=0;size=0
   try:
    with z.open(i)as f:
     for b in iter(lambda:f.read(262144),b''):
      h.update(b);crc=binascii.crc32(b,crc);size+=len(b)
      need(size<=i.file_size,'bounded complete member')
      if stream is not None:stream.write(b)
   finally:
    if stream is not None:stream.close()
   need(size==i.file_size and crc&0xffffffff==i.CRC,'complete member size/CRC')
   row=dict(path=i.filename,bytes=size,sha256=h.hexdigest(),crc32=f'{i.CRC:08x}',compressed_bytes=i.compress_size,compression=i.compress_type)
   inv.append(row)
   if target is not None:
    need(pin(target.read_bytes())=={k:row[k]for k in('bytes','sha256')},'complete extracted bytes')
    extracted.append(i.filename)
 need(sum(x['bytes']for x in inv)==415101391,'complete original decoded archive bytes')
 need(version(path.stat())==before,'ZIP unchanged across complete read')
 raw=b''.join(json.dumps(x,sort_keys=True,separators=(',',':')).encode()+b'\n'for x in inv)
 (output.parent/'COMPLETE_ZIP_INVENTORY.jsonl').write_bytes(raw)
 (output.parent/'COMPLETE_ZIP_INVENTORY.jsonl.gz').write_bytes(gzip.compress(raw,mtime=0))
 result=dict(schema='heptatorch.sgd164.archive-independent-whole-read.v1',status='PASS_ALL_ORIGINAL_ZIP_MEMBERS',run_id=52870759385,artifact_id=18291037669,archive=EXPECTED,members=len(inv),all_member_bytes=sum(x['bytes']for x in inv),all_CRC_and_SHA_verified=True,complete_unique_safe_names=True,inventory=pin(raw),extracted_members=len(extracted),extracted_bytes=sum(x['bytes']for x in inv if x['path']in set(extracted)),archive_version=list(before),native_execution=False,numerical_qualification=None)
 (output.parent/'ARCHIVE_RESULT.json').write_bytes(enc(result));return result
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--archive',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();print(json.dumps(archive(a.archive,a.output),sort_keys=True))
