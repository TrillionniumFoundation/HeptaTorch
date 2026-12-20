"""Seal complete independent-restoration metadata; leave all original inputs unchanged."""
from pathlib import Path
import hashlib,io,json,lzma,os,stat,sys,tarfile,time
A=Path('/var/tmp/HeptaTorch-fixed3924-wrapper-H-v2')
B=Path('/var/tmp/HeptaTorch-fixed3924-wrapper-H-v2-transport-v1')
Q=Path('/var/tmp/HeptaTorch-fixed3924-wrapper-H-v2-metadata-v2')
def need(v,m):
 if not v:raise ValueError(m)
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def ident(s):return[s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
def read(p):
 s=p.lstat();need(stat.S_ISREG(s.st_mode)and s.st_nlink==1 and not p.is_symlink(),'ordinary whole metadata')
 b=p.read_bytes();need(ident(s)==ident(p.lstat()),'unchanged metadata read');return b,dict(**pin(b),mode=stat.S_IMODE(s.st_mode),physical=ident(s))
def save(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb')as f:f.write(b);f.flush();os.fsync(f.fileno())
 need(p.read_bytes()==b,'whole saved metadata')
def main():
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'use -I -S -B');os.umask(0o022)
 started=time.monotonic();need(json.loads(read(B/'report.json')[0])['status']=='PASS_COMPLETE_LOSSLESS_TRANSPORT_AND_INDEPENDENT_RESTORATION','complete independent terminal report')
 sources=[
 ('original-result.json',A/'result.json'),
 ('original-archive-readback.json',A/'archive'/'readback.json'),
 ('original-manifest.json',B/'manifest.json'),
 ('independent-restoration/report.json',B/'report.json'),
 ('independent-restoration/ledger.json',B/'restoration-ledger.json'),
 ('independent-restoration/request.json',B/'control'/'request.json'),
 ('source/transport.py',B/'source'/'transport.py'),
 ('source/package.py',Path(__file__).resolve()),
 ]
 rows=[];content={}
 for name,p in sources:
  raw,row=read(p);row.update(path=name,original_path=str(p));rows.append(row);content[name]=raw
 manifest=dict(schema='heptatorch.fixed3924.H-independent-metadata-archive.v1',files=rows,logical_files=len(rows),logical_bytes=sum(r['bytes']for r in rows),original_inputs_unchanged=True,native_or_Torch_executed=False)
 mraw=enc(manifest);save(Q/'metadata-manifest.json',mraw)
 output=Q/'complete-independent-metadata.tar.xz'
 with lzma.open(output,'xb',format=lzma.FORMAT_XZ,check=lzma.CHECK_CRC64,preset=6)as dst:
  with tarfile.open(mode='w|',fileobj=dst,format=tarfile.USTAR_FORMAT)as tar:
   for name,raw,mode in [('metadata-manifest.json',mraw,0o644)]+[(r['path'],content[r['path']],r['mode'])for r in rows]:
    info=tarfile.TarInfo(name);info.size=len(raw);info.mode=mode;info.mtime=0;tar.addfile(info,io.BytesIO(raw))
 output.chmod(0o644)
 with output.open('rb')as f:os.fsync(f.fileno())
 expected={'metadata-manifest.json'}|set(content);seen=set()
 with tarfile.open(output,'r:xz')as tar:
  for member in tar.getmembers():
   need(member.isfile()and member.name not in seen,'regular unique metadata member');seen.add(member.name);raw=tar.extractfile(member).read()
   want=mraw if member.name=='metadata-manifest.json'else content[member.name]
   need(raw==want and member.size==len(want),'complete metadata bytes')
   mode=0o644 if member.name=='metadata-manifest.json'else next(r['mode']for r in rows if r['path']==member.name)
   need(member.mode==mode,'complete metadata mode')
 need(seen==expected,'complete metadata membership')
 for row in rows:
  raw,now=read(Path(row['original_path']));need(raw==content[row['path']]and now=={k:row[k]for k in('bytes','sha256','mode','physical')},'every metadata source remains unchanged')
 raw,ap=read(output)
 report=dict(schema='heptatorch.fixed3924.H-independent-metadata-readback.v1',status='PASS_COMPLETE_INDEPENDENT_METADATA_ARCHIVE_READBACK',archive=pin(raw),manifest=pin(mraw),logical_files=len(rows),logical_bytes=manifest['logical_bytes'],all_complete_members_read_back=True,all_modes_checked=True,all_original_inputs_unchanged=True,native_or_Torch_executed=False,elapsed_seconds=time.monotonic()-started)
 save(Q/'report.json',enc(report));print(json.dumps(report,sort_keys=True))
if __name__=='__main__':main()


