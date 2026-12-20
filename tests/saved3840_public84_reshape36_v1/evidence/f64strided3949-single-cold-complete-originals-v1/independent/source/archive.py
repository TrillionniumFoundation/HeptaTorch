"""Seal every C independent replay product in the preallocated persistent file."""
from pathlib import Path
import base64,gzip,hashlib,io,json,os,stat,sys,tarfile,zlib
HERE=Path(__file__).resolve().parent
J=HERE.parent
R=Path('/run/heptatorch-f64-strided-independent-v1')
O=Path('/run/heptatorch-f64-strided-independent-products-archive-v1')
RESERVATION=Path('/run/heptatorch-f64-strided-ad84-reshape36-independent-v1-reservation.json')
EVENTS=[]
def audit(e,a):
 if e in('subprocess.Popen','os.system','os.fork','os.forkpty','os.posix_spawn','os.exec','socket.connect','ctypes.dlopen')or(e=='import'and a and str(a[0]).split('.')[0]=='torch'):
  EVENTS.append(e);raise RuntimeError('archive cannot execute producer, native, Torch or network')
sys.addaudithook(audit)
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def ident(s):return[s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
def read(p):
 s=p.lstat();need(stat.S_ISREG(s.st_mode)and s.st_nlink==1 and not p.is_symlink(),'ordinary full input');b=p.read_bytes();need(ident(s)==ident(p.lstat()),'whole stable input');return b,s
def save(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb')as f:f.write(b);f.flush();os.fsync(f.fileno())
 p.chmod(0o644);need(read(p)[0]==b,'whole saved bytes')
def main():
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'isolated original archiver');os.umask(0o022);O.mkdir(exist_ok=False)
 final_raw,_=read(R/'reports/report.json');need(pin(final_raw)==dict(bytes=6033,sha256='7749bca74ec2e3af58a5958151508be31a398e2336fc58e52339f307ba332c5c'),'whole independent terminal report');final=json.loads(final_raw)
 need(final['status']=='PASS_COMPLETE_C_ORIGINAL84_RESHAPE36_RECOVERY_AND_PURE_REPLAY'and final['data_files']==1342 and final['audit']==dict(process_attempts=0,Torch_import_attempts=0,network_attempts=0),'complete independently restored results')
 c=R/'control';t_raw,_=read(c/'terminal.json');t=json.loads(t_raw);need(t_raw==read(c/'runner.json')[0]and t['exit_code']==0 and t['stdout_EOF']and t['stderr_EOF']and t['timeout_seconds']==1200 and not t['forced_cleanup']and not t['cleanup_errors']and not t['running_descendants_after_cleanup'],'complete original natural recovery terminal')
 for stream in('stdout','stderr'):need(pin(read(c/('runner.'+stream))[0])==dict(bytes=t[stream+'_bytes'],sha256=t[stream+'_sha256']),'both entire recovery streams')
 records=[];blobs={};censuses={}
 def add(p,name):
  need(name not in{r['path']for r in records},'unique record');b,s=read(p);row=dict(path=name,original_path=str(p),mode=stat.S_IMODE(s.st_mode),physical=ident(s),**pin(b));records.append(row);blobs.setdefault(row['sha256'],p)
 for root,label in[(R/'restored/independent-pure','independent-pure'),(R/'reports','reports'),(R/'control','control'),(R/'sdk','sdk'),(HERE,'source')]:
  paths=sorted(p for p in root.rglob('*')if p.is_file());need(not any(p.is_symlink()for p in root.rglob('*')),'ordinary input directory');censuses[str(root)]=[str(p)for p in paths]
  for p in paths:add(p,label+'/'+p.relative_to(root).as_posix())
 add(RESERVATION,'reservation.json')
 manifest=dict(schema='f64strided3949.original84-36.independent-products.v1',scope=final['scope'],files=records,journal=final['journal'],complete_independent_pure_products=True,all_restored_input_bytes_preserved_in_complete_journal=True,restored_input_new_identities_recorded_in_complete_ledger=True,independent_recovery=pin(final_raw),results=final['results'],native_executed=False,Torch_executed=False,paired_qualification_granted=False,public_entry_qualification_granted=False,original35_qualified=False)
 payload=enc(manifest);save(O/'manifest.json',payload);reservation=json.loads(read(RESERVATION)[0]);archive=Path(reservation['path']);reserved,s=read(archive);need(ident(s)==reservation['physical']and len(reserved)==reservation['capacity']==8388608 and not any(reserved),'exact original unused reserved extent');del reserved
 with archive.open('r+b')as stream:
  class Bounded:
   def write(self,b):
    need(stream.tell()+len(b)<=reservation['capacity'],'compressed output within originally reserved capacity');return stream.write(b)
   def tell(self):return stream.tell()
   def flush(self):return stream.flush()
  with gzip.GzipFile(fileobj=Bounded(),mode='wb',compresslevel=1,mtime=0,filename='')as zipped:
   with tarfile.open(fileobj=zipped,mode='w|')as tar:
    def member(name,b):
     info=tarfile.TarInfo(name);info.size=len(b);info.mode=0o644;info.mtime=0;tar.addfile(info,io.BytesIO(b))
    member('manifest.json',payload)
    for d,p in sorted(blobs.items()):b,_=read(p);need(pin(b)['sha256']==d,'whole original reread');member('blobs/'+d,b)
  length=stream.tell();stream.truncate(length);stream.flush();os.fsync(stream.fileno())
 compressed,archive_stat=read(archive);dec=zlib.decompressobj(31);raw=dec.decompress(compressed)+dec.flush();need(dec.eof and not dec.unused_data and not dec.unconsumed_tail,'one complete gzip CRC and EOF')
 with tarfile.open(fileobj=io.BytesIO(raw),mode='r:')as tar:
  members=tar.getmembers();need(len(members)==len(blobs)+1 and{m.name for m in members}=={'manifest.json'}|{'blobs/'+d for d in blobs}and all(m.isfile()and m.mode==0o644 and m.mtime==0 and not m.issym()and not m.islnk()for m in members),'entire unique ordinary archive');need(tar.extractfile('manifest.json').read()==payload,'whole embedded manifest')
  for d,p in blobs.items():need(tar.extractfile('blobs/'+d).read()==read(p)[0],'every complete archived member')
 for row in records:
  b,s=read(Path(row['original_path']));need(pin(b)=={k:row[k]for k in('bytes','sha256')}and ident(s)==row['physical']and stat.S_IMODE(s.st_mode)==row['mode'],'all original bytes modes identities unchanged')
 for name,paths in censuses.items():need([str(p)for p in sorted(Path(name).rglob('*'))if p.is_file()]==paths,'all original directory censuses unchanged')
 parts=[]
 for offset in range(0,len(compressed),49152):
  chunk=compressed[offset:offset+49152];b=base64.b64encode(chunk);name='parts/part-%04d.b64'%len(parts);save(O/name,b);parts.append(dict(path=name,offset=offset,decoded=pin(chunk),git_blob=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest(),**pin(b)))
 index=dict(schema='f64strided3949.original84-36.independent-products-transport.v1',archive=pin(compressed),raw_tar=pin(raw),manifest=pin(payload),parts=parts);save(O/'transport-index.json',enc(index));report=dict(status='PASS_COMPLETE_C_INDEPENDENT_PRODUCTS_ARCHIVE',files=len(records),unique_blobs=len(blobs),original_bytes=sum(r['bytes']for r in records),archive_path=str(archive),archive=pin(compressed),archive_physical=ident(archive_stat),raw_tar=pin(raw),manifest=pin(payload),transport_index=pin(enc(index)),parts=len(parts),original_reserved_capacity=reservation['capacity'],all_original_bytes_modes_identities_unchanged=True,every_member_readback=True,forbidden_execution_events=EVENTS,native_executed=False,Torch_executed=False,paired_qualification_granted=False,public_entry_qualification_granted=False);need(not EVENTS,'no producer execution');save(O/'report.json',enc(report));print(json.dumps(report,sort_keys=True))
if __name__=='__main__':main()
