"""Restore the complete original80 fixed reference without running Torch or native."""
from pathlib import Path,PurePosixPath
import argparse,base64,hashlib,json,lzma,os,stat,tarfile,sys
HERE=Path(__file__).resolve().parent
MANIFEST=dict(bytes=10670,sha256='4d8f3c79a771b1ec2d4d58d0a73dfad8398575566516552b13bedeca553f797d')
ORIGINAL=dict(bytes=31377,sha256='cf1237b40b7168c325ec261cce43cb0c936b48553163ce533c03e6ad92889472')
ARCHIVE=dict(bytes=10050432,sha256='5e00eb530a9101d5cba1ce310b4c851e57cd949a5b1cf9d84440f52c5c7b5da6')
def need(v,m):
 if not v:raise ValueError(m)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def ident(s):return[s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
def relative(name):
 p=PurePosixPath(name);need(not p.is_absolute()and'..'not in p.parts and str(p)==name and'\\'not in name,'bounded original member');return Path(*p.parts)
def main():
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'run with -I -S -B')
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument('--output',type=Path,required=True);a=p.parse_args();out=a.output.absolute()
 need(not out.exists()and not out.is_symlink(),'new independent original restoration');inputs={}
 def read(path,want):
  s=path.lstat();need(stat.S_ISREG(s.st_mode)and not path.is_symlink()and s.st_nlink==1 and stat.S_IMODE(s.st_mode)==420,'complete original Git file')
  raw=path.read_bytes();need(ident(s)==ident(path.lstat())and pin(raw)=={k:want[k]for k in('bytes','sha256')},'whole stable Git input')
  inputs[str(path.resolve())]=dict(**pin(raw),mode=420,physical=ident(s));return raw
 mr=read(HERE/'archive-manifest.json',MANIFEST);m=json.loads(mr);original_raw=read(HERE/'original80-manifest.json',ORIGINAL);original=json.loads(original_raw)
 need(m['archive']==ARCHIVE and m['original_files']==80 and m['original_bytes']==169573639 and len(m['parts'])==20,'complete original archive')
 rows=original['files'];need(len(rows)==80 and len({r['path']for r in rows})==80 and sum(r['bytes']for r in rows)==169573639,'complete80 original population')
 os.umask(0o022);out.mkdir(parents=True,exist_ok=False);archive=out/'original80.tar.xz';sha=hashlib.sha256();size=0
 with archive.open('xb')as stream:
  for index,row in enumerate(m['parts']):
   need(row['index']==index and row['offset']==size,'exact part sequence and offsets')
   encoded=read(HERE/relative(row['path']),row['encoded']);need(encoded.endswith(b'\n')and encoded.count(b'\n')==1,'canonical whole base64 part')
   raw=base64.b64decode(encoded[:-1],validate=True);need(pin(raw)=={k:row['raw'][k]for k in('bytes','sha256')},'every decoded original part')
   need(hashlib.sha1(b'blob '+str(len(encoded)).encode()+bytes([0])+encoded).hexdigest()==row['encoded']['git_sha'],'whole Git blob')
   stream.write(raw);sha.update(raw);size+=len(raw)
 archive.chmod(420);need(dict(bytes=size,sha256=sha.hexdigest())==ARCHIVE,'entire original archive SHA')
 decoder=lzma.LZMADecompressor(format=lzma.FORMAT_XZ);expanded=0
 with archive.open('rb')as stream:
  while True:
   chunk=stream.read(65536)
   if not chunk:break
   need(not decoder.eof,'one complete XZ stream');expanded+=len(decoder.decompress(chunk,max_length=65536))
   while not decoder.needs_input and not decoder.eof:expanded+=len(decoder.decompress(b'',max_length=65536))
   if decoder.eof:need(not decoder.unused_data and stream.read()==b'','no trailing archive bytes')
 need(decoder.eof and not decoder.unused_data and decoder.check==lzma.CHECK_CRC64,'complete XZ CRC64 and EOF')
 target=out/'originals';target.mkdir();captured=[];total=0
 with tarfile.open(archive,'r:xz')as tar:
  for member in tar:
   need(len(captured)<80,'no additional tar members');row=rows[len(captured)]
   need(member.name==row['path']and member.isfile()and member.size==row['bytes']and member.mode==row['mode']
    and member.uid==member.gid==0 and member.mtime==0,'exact original ordered regular member and mode')
   path=target/relative(member.name);path.parent.mkdir(parents=True,exist_ok=True);digest=hashlib.sha256();n=0;f=tar.extractfile(member)
   with path.open('xb')as stream:
    while True:
     chunk=f.read(65536)
     if not chunk:break
     stream.write(chunk);digest.update(chunk);n+=len(chunk);need(n<=row['bytes'],'bounded exact member length')
   need(n==row['bytes']and digest.hexdigest()==row['sha256'],'entire original member SHA')
   path.chmod(row['mode']);s=path.lstat();need(stat.S_ISREG(s.st_mode)and s.st_nlink==1 and stat.S_IMODE(s.st_mode)==row['mode'],'exact restored original mode')
   captured.append(dict(original=row,current=dict(path=str(path),physical=ident(s),bytes=n,sha256=digest.hexdigest(),mode=row['mode']),physical_identity_transfer_granted=False));total+=n
 need(len(captured)==80 and total==169573639,'all original members restored')
 for row in captured:
  p=Path(row['current']['path']);s=p.lstat();sha=hashlib.sha256()
  with p.open('rb')as stream:
   for chunk in iter(lambda:stream.read(65536),b''):sha.update(chunk)
  need(ident(s)==row['current']['physical']==ident(p.lstat())and sha.hexdigest()==row['original']['sha256'],'whole restored readback and separate actual identity')
 for name,row in list(inputs.items()):
  read(Path(name),row);need(ident(Path(name).lstat())==row['physical'],'all original Git inputs unchanged')
 report=dict(schema='heptatorch.complete-original80.git-restoration.v1',status='PASS_ALL80_ORIGINAL_BYTES_MODES_AND_FULL_ARCHIVE',archive=ARCHIVE,original_manifest=ORIGINAL,
  files=captured,file_count=80,total_original_bytes=total,inputs=inputs,whole_XZ_CRC64_EOF=True,tar_member_order_exact=True,
  all_actual_restored_bytes_modes_rechecked=True,source_physical_identities_preserved_as_history=True,physical_identity_transfer_granted=False,
  Torch_executed=False,native_executed=False,numerical_qualification_granted=False)
 data=(json.dumps(report,sort_keys=True,indent=2,allow_nan=False)+'\n').encode();p=out/'report.json'
 with p.open('xb')as stream:stream.write(data)
 p.chmod(420);need(p.read_bytes()==data,'whole restoration report')
 print(json.dumps(dict(status=report['status'],files=80,bytes=total,archive=ARCHIVE,report=pin(data),Torch_executed=False,native_executed=False),sort_keys=True),flush=True)
if __name__=='__main__':main()
