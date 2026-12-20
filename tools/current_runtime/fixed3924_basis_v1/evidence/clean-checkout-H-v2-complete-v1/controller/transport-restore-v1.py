"""Losslessly transport the sealed H originals, then restore every original independently."""
from pathlib import Path, PurePosixPath
import gzip, hashlib, json, lzma, os, shutil, stat, sys, tarfile, time, traceback

ORIGINAL=Path('/var/tmp/HeptaTorch-fixed3924-wrapper-H-v2')
P=Path('/var/tmp/HeptaTorch-fixed3924-wrapper-H-v2-transport-v1')
GZ=ORIGINAL/'archive'/'complete-originals.tar.gz'
GZ_PIN=dict(bytes=44432504,sha256='335326a61f7157d6f3ea792525e968bed5e3dd26dd638a977bf9b09b6fbac717')
RAW_PIN=dict(bytes=272885760,sha256='78bd0e4d7670d1c203ec14f415f7cfecd2973764545fb6882281090f95db1b0c')
MANIFEST_PIN=dict(bytes=1398728,sha256='b24325bacde8bca4ba8c3248c70f73a19266de6f6967e133c971b470c6b3922d')
IMAGE=dict(bytes=13774848,sha256='393661764a92a71e63155589a9f5f357e4146744fdcd0b459afd79daa09cde91')
def need(v,m):
 if not v:raise ValueError(m)
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def identity(s):return[s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
def read(p):
 s=p.lstat();need(stat.S_ISREG(s.st_mode)and s.st_nlink==1 and not p.is_symlink(),'regular immutable read')
 b=p.read_bytes();need(identity(s)==identity(p.lstat()),'unchanged original read');return b,dict(**pin(b),mode=stat.S_IMODE(s.st_mode),physical=identity(s))
def filepin(p):
 s=p.lstat();need(stat.S_ISREG(s.st_mode)and s.st_nlink==1 and not p.is_symlink(),'regular whole file')
 h=hashlib.sha256();n=0
 with p.open('rb')as src:
  for b in iter(lambda:src.read(1024*1024),b''):h.update(b);n+=len(b)
 need(identity(s)==identity(p.lstat()),'unchanged whole file')
 return dict(bytes=n,sha256=h.hexdigest()),identity(s)
def save(p,b,mode=0o644):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb')as dst:dst.write(b);dst.flush();os.fsync(dst.fileno())
 p.chmod(mode);need(read(p)[0]==b,'complete saved byte readback')
def relative(n):
 p=PurePosixPath(n);need(type(n)is str and n and not p.is_absolute()and'..'not in p.parts and'.'not in p.parts and p.as_posix()==n,'closed complete relative path');return p
def main():
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'use -I -S -B')
 os.umask(0o022);(P/'control').mkdir(exist_ok=False);started=time.monotonic()
 try:
  original_pin,original_identity=filepin(GZ);need(original_pin==GZ_PIN,'sealed original gzip bytes')
  mem=Path('/proc/meminfo').read_text();available=int(next(line.split()[1]for line in mem.splitlines()if line.startswith('MemAvailable:')))*1024
  preset=9 if available>=2*1024**3 else 6
  save(P/'control'/'request.json',enc(dict(original=str(GZ),original_pin=GZ_PIN,original_physical=original_identity,raw_tar=RAW_PIN,manifest=MANIFEST_PIN,meminfo=mem,disk=shutil.disk_usage(P)._asdict(),xz_preset=preset,native_or_Torch_or_network_executed=False,source_gate_limits_modified=False)))
  xz=P/'complete-originals.tar.xz';rh=hashlib.sha256();rn=0
  print('Encoding the exact sealed raw tar with XZ.',flush=True)
  with gzip.open(GZ,'rb')as src,lzma.open(xz,'xb',format=lzma.FORMAT_XZ,check=lzma.CHECK_CRC64,preset=preset)as dst:
   for b in iter(lambda:src.read(1024*1024),b''):rh.update(b);rn+=len(b);dst.write(b)
  xz.chmod(0o644)
  with xz.open('rb')as out:os.fsync(out.fileno())
  need(dict(bytes=rn,sha256=rh.hexdigest())==RAW_PIN,'complete original gzip CRC/EOF and exact raw tar')
  need(identity(GZ.lstat())==original_identity,'sealed gzip untouched during transport')
  xz_pin,xz_identity=filepin(xz)
  # Independent strict XZ decode, including checksum and the only stream end.
  d=lzma.LZMADecompressor(format=lzma.FORMAT_XZ);h=hashlib.sha256();n=0
  with xz.open('rb')as src:
   while True:
    c=src.read(65536)
    if not c:break
    b=d.decompress(c);h.update(b);n+=len(b)
    if d.eof:
     need(not d.unused_data and not src.read(1),'no trailing XZ transport bytes');break
  need(d.eof and d.check==lzma.CHECK_CRC64 and dict(bytes=n,sha256=h.hexdigest())==RAW_PIN,'strict complete XZ raw tar equality')
  print('Restoring every sealed original into a new directory.',flush=True)
  cas=P/'cas';cas.mkdir();restored=P/'restored';restored.mkdir();seen=set();manifest=None;rows=None
  with tarfile.open(xz,'r|xz')as tar:
   for member in tar:
    need(member.isfile()and member.mode==0o644 and member.mtime==0 and member.name not in seen,'closed regular unique CAS member');seen.add(member.name)
    raw=tar.extractfile(member).read();need(len(raw)==member.size,'complete CAS member read')
    if member.name=='manifest.json':
     need(manifest is None and len(seen)==1 and pin(raw)==MANIFEST_PIN,'first exact complete manifest')
     manifest=json.loads(raw);rows=manifest['files']
     need(manifest['logical_files']==len(rows)==3544 and manifest['logical_bytes']==390521208 and manifest['unique_blobs']==2244,'whole original inventory')
     save(P/'manifest.json',raw);continue
    need(manifest is not None and member.name.startswith('blobs/'),'CAS follows manifest')
    digest=member.name[6:];need(len(digest)==64 and all(c in'0123456789abcdef'for c in digest)and hashlib.sha256(raw).hexdigest()==digest,'full addressed blob')
    save(cas/digest,raw,0o444)
  need(rows is not None and len({r['path']for r in rows})==3544 and sum(r['bytes']for r in rows)==390521208,'complete unique original paths')
  expected={'manifest.json'}|{'blobs/'+r['sha256']for r in rows}
  need(seen==expected and len(seen)==2245,'closed exact CAS set')
  ledger=[]
  for row in rows:
   name=relative(row['path']);need(type(row['mode'])is int and 0<=row['mode']<=0o777,'ordinary recorded original mode')
   b,_=read(cas/row['sha256']);need(pin(b)=={k:row[k]for k in('bytes','sha256')},'every logical original bytes')
   target=restored/name;save(target,b,row['mode']);new=read(target)[1]
   need(new['physical']!=row['physical'],'restored file has independent physical identity')
   ledger.append(dict(path=row['path'],bytes=row['bytes'],sha256=row['sha256'],mode=row['mode'],original_physical=row['physical'],restored_physical=new['physical']))
  lraw=enc(dict(schema='heptatorch.fixed3924.H-independent-restoration-ledger.v1',complete_original_files=3544,logical_bytes=390521208,files=ledger))
  save(P/'restoration-ledger.json',lraw)
  public_raw,_=read(restored/'actual'/'build'/'report.json');public=json.loads(public_raw)
  need(public['status']=='PASS_SOURCE_NATIVE_COLD_PAIR_AND_363_CASES'and public['numerical_cases']==363 and public['tool_processes']==64 and public['units_per_build']==31 and public['compared_native_products']==34 and public['native']==IMAGE,'complete preserved actual public report')
  need(public['all_inputs_unchanged']and not public['old_physical_qualification_transferred']and not public['default_runtime_promoted']and not public['full_pytorch_rewrite_complete'],'original finite qualification remains unchanged')
  pair_raw,_=read(restored/'actual'/'build'/'paired-readback.json');need(pin(pair_raw)==public['paired_report'],'complete paired report join')
  first,_=read(restored/'actual'/'build'/'native-first'/'heptatorch');second,_=read(restored/'actual'/'build'/'native-second'/'heptatorch')
  need(first==second and pin(first)==IMAGE,'entire two preserved native images')
  actual_source=public['source_report'];need(any({k:r[k]for k in('bytes','sha256')}==actual_source for r in rows),'complete final source report present')
  for row in ledger:
   current=read(restored/row['path'])[1]
   need(current==dict(bytes=row['bytes'],sha256=row['sha256'],mode=row['mode'],physical=row['restored_physical']),'every restored original remains unchanged')
  need(filepin(GZ)==(GZ_PIN,original_identity)and filepin(xz)==(xz_pin,xz_identity),'complete original and transport identity unchanged')
  report=dict(schema='heptatorch.fixed3924.H-independent-restoration.v1',status='PASS_COMPLETE_LOSSLESS_TRANSPORT_AND_INDEPENDENT_RESTORATION',original_gzip=GZ_PIN,transport_xz=xz_pin,raw_tar=RAW_PIN,manifest=MANIFEST_PIN,restoration_ledger=pin(lraw),original_files=3544,original_logical_bytes=390521208,unique_blobs=2244,complete_byte_and_mode_restore=True,strict_xz_crc_and_single_eof=True,original_gzip_retained_unchanged=True,preserved_public_report=pin(public_raw),preserved_paired_report=pin(pair_raw),preserved_public_cases=363,preserved_actual_tool_processes=64,preserved_units_per_build=31,preserved_paired_products=34,preserved_native=IMAGE,archive_restoration_only=True,native_or_Torch_or_network_executed=False,new_physical_qualification_transferred=False,default_runtime_promoted=False,full_pytorch_rewrite_complete=False,elapsed_seconds=time.monotonic()-started)
  save(P/'report.json',enc(report));print(json.dumps(report,sort_keys=True),flush=True);return 0
 except BaseException:
  failure=dict(status='FAIL_LOSSLESS_TRANSPORT_OR_INDEPENDENT_RESTORATION',traceback=traceback.format_exc(),native_or_Torch_or_network_executed=False,qualification_transferred=False)
  save(P/'failure.json',enc(failure));print(json.dumps(failure,sort_keys=True),flush=True);return 1
if __name__=='__main__':raise SystemExit(main())

