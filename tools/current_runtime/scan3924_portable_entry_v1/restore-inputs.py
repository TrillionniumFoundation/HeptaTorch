#!/usr/bin/env python3
"""Restore exact immutable inputs under one fresh root; never inherit physical qualification."""
import argparse,base64,hashlib,io,json,lzma,os,stat,tarfile
from pathlib import Path,PurePosixPath
INDEX_PIN={'bytes':165643,'sha256':'20b9eb1fa98afe80eb2800099a8b6c21851f32d0072736be9f46e12db6b42cc7'}
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def encode(v):return(json.dumps(v,indent=2,sort_keys=True,allow_nan=False)+'\n').encode()
def identity(s):return[s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
def read(p,want=None):
 p=Path(p);s=p.lstat();need(stat.S_ISREG(s.st_mode)and not p.is_symlink()and s.st_nlink==1,'ordinary capsule file')
 b=p.read_bytes();need(identity(s)==identity(p.lstat())and len(b)==s.st_size,'stable complete capsule read')
 if want is not None:need(pin(b)==want,'complete immutable capsule pin '+str(p))
 return b
def save(p,b,mode=0o644):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb')as f:f.write(b)
 p.chmod(mode);s=p.lstat();need(read(p)==b and stat.S_IMODE(s.st_mode)==mode,'new physical complete materialization')
 return dict(**pin(b),mode=mode,identity=identity(s))
def relative(s):
 p=PurePosixPath(s);need(not p.is_absolute()and str(p)==s and '..'not in p.parts and s not in('','.'),'normalized capsule relative path');return p
def restore(capsule,output):
 capsule=Path(capsule).resolve(strict=True);output=Path(output).absolute()
 need(not output.exists()and not output.is_symlink(),'fresh independent portable input output')
 original=read(capsule/'capsule-index.json',INDEX_PIN);index=json.loads(original)
 need(index['schema']=='scan3924.portable-immutable-input-capsule.v1'and index['records']==177 and index['objects']==167,'complete fixed input population')
 need(not index['native_executed']and not index['reference_reexecuted']and not index['old_physical_qualification_transferred'],'immutable source/reference scope only')
 output.mkdir(parents=True);archive=output/'objects.tar.xz';position=0;digest=hashlib.sha256();partpaths=set()
 with archive.open('xb')as stream:
  for row in index['archive']['parts']:
   p=relative(row['path']);need(str(p)not in partpaths and row['offset']==position,'exact unique ordered transport parts');partpaths.add(str(p))
   encoded=read(capsule/p,row['encoded']);need(encoded.endswith(b'\n')and encoded.count(b'\n')==1,'one canonical transport line')
   b=base64.b64decode(encoded[:-1],validate=True);need(pin(b)==row['decoded'],'complete decoded transport chunk')
   stream.write(b);digest.update(b);position+=len(b)
 need(dict(bytes=position,sha256=digest.hexdigest())==index['archive']['xz'],'whole compressed XZ')
 rawtar=output/'objects.tar';dec=lzma.LZMADecompressor(format=lzma.FORMAT_XZ,memlimit=268435456);digest=hashlib.sha256();size=0
 with archive.open('rb')as stream,rawtar.open('xb')as target:
  while not dec.eof:
   chunk=stream.read(65536)if dec.needs_input else b''
   need(chunk or not dec.needs_input,'complete XZ input before EOF')
   b=dec.decompress(chunk,max_length=1048576);size+=len(b)
   need(size<=index['archive']['tar']['bytes'],'declared complete tar bound')
   target.write(b);digest.update(b)
  need(not dec.unused_data and stream.read(1)==b''and dec.check==lzma.CHECK_CRC64,'single XZ CRC64 and exact EOF')
 need(dict(bytes=size,sha256=digest.hexdigest())==index['archive']['tar'],'whole decompressed tar pin')
 rows=index['whole_inputs'];need(len(rows)==177 and len({r['path']for r in rows})==177,'all unique original paths')
 expected={}
 for row in rows:
  p=PurePosixPath(row['path']);need(p.is_absolute()and str(p)==row['path']and '..'not in p.parts and str(p)!='/','normalized original input path')
  need(type(row['mode'])is int and 0<=row['mode']<=0o777,'ordinary permission bits')
  value={k:row[k]for k in('bytes','sha256')}
  if row['sha256']in expected:need(expected[row['sha256']]==value,'same content identity')
  expected[row['sha256']]=value
 need(len(expected)==167 and sum(r['bytes']for r in expected.values())==102347572,'complete unique input byte population')
 seen=set()
 with tarfile.open(rawtar,'r:')as tf:
  for member in tf:
   need(member.isfile()and not member.issym()and not member.islnk(),'ordinary full tar object')
   name=relative(member.name);need(len(name.parts)==2 and name.parts[0]=='objects','declared object namespace')
   key=name.parts[1];need(key in expected and key not in seen and member.size==expected[key]['bytes'],'exact unique whole object member')
   b=tf.extractfile(member).read(member.size+1);need(pin(b)==expected[key],'complete immutable object bytes')
   save(output/'objects'/key,b,0o400);seen.add(key)
 need(seen==set(expected),'no missing or additional object')
 mapping={}
 for row in rows:
  original_path=PurePosixPath(row['path']);target=output/'tree'/str(original_path)[1:]
  b=read(output/'objects'/row['sha256'],{k:row[k]for k in('bytes','sha256')})
  record=save(target,b,row['mode'])
  mapping[row['path']]=dict(path=str(target),**record,groups=row['groups'])
 for old,row in mapping.items():
  p=Path(row['path']);s=p.lstat();need(read(p,{k:row[k]for k in('bytes','sha256')})is not None and identity(s)==row['identity'],'complete materialization readback')
 report=dict(schema='scan3924.portable-input-restore.v1',status='PASS_WHOLE_IMMUTABLE_INPUT_RESTORE',scope='NEW_PHYSICAL_MATERIALIZATION_ONLY',capsule_index=INDEX_PIN,archive=index['archive']['xz'],tar=index['archive']['tar'],records=len(rows),objects=len(seen),original_bytes=sum(r['bytes']for r in rows),mapping=mapping,XZ_CRC64_EOF_verified=True,all_whole_pins_and_modes_verified=True,old_physical_qualification_transferred=False,source_gate_executed=False,compiler_executed=False,native_executed=False,reference_reexecuted=False,numerical_qualification=False)
 save(output/'report.json',encode(report));return report
def main():
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument('--capsule',required=True,type=Path);p.add_argument('--output',required=True,type=Path);a=p.parse_args();os.umask(0o022)
 r=restore(a.capsule,a.output);print(json.dumps({k:v for k,v in r.items()if k!='mapping'},sort_keys=True))
if __name__=='__main__':main()
