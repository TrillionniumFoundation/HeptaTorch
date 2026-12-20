"""Preserve every independent pure-recovery product and both reader attempts."""
from pathlib import Path
import base64,gzip,hashlib,io,json,os,stat,sys,tarfile,zlib
Q=Path('/workspace/scratch/d5c0a953b5f8/HeptaTorch-public84-reshape36-tracked-leaf-v4')
V=Path('/run/heptatorch-scan3924-tracked-leaf-portable-v4')
O=Q/'independent-functional-products-archive-v1'
EVENTS=[]
def audit(e,a):
 if e in('subprocess.Popen','os.system','os.fork','os.forkpty','os.posix_spawn','os.exec','socket.connect','ctypes.dlopen')or(e=='import'and a and str(a[0]).split('.')[0]=='torch'):
  EVENTS.append(e);raise RuntimeError('archive forbids producer/native/network execution')
sys.addaudithook(audit)
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def ident(s):return[s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
def read(p):
 s=p.lstat();need(stat.S_ISREG(s.st_mode)and s.st_nlink==1 and not p.is_symlink(),'regular source');b=p.read_bytes();need(ident(s)==ident(p.lstat()),'stable source');return b,s
def save(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb')as f:f.write(b)
 p.chmod(420);need(read(p)[0]==b,'complete new saved bytes')
def main():
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'isolated archiver');O.mkdir(exist_ok=False)
 base=Q/'complete-functional-archive-v1';mb,_=read(base/'manifest.json');need(pin(mb)==dict(bytes=1190514,sha256='e50cc074ca4b0e9059dcb9b30109b5106032c0270ab608972127c36abde8d4a9'),'full original source archive');originals=json.loads(mb)['files'];failed=V/'functional-independent-recovery-v1';coverage=[]
 for row in originals:
  p=failed/'originals'/row['path'];b,s=read(p);need(pin(b)=={k:row[k]for k in('bytes','sha256')}and stat.S_IMODE(s.st_mode)==row['mode'],'complete failed-reader restored input');coverage.append(dict(path='originals/'+row['path'],source_archive_path=row['path'],mode=row['mode'],physical=ident(s),**pin(b)))
 z,s=read(failed/'reconstructed.tar.gz');need(pin(z)==dict(bytes=8016914,sha256='c2444e6070e6039237e48b330d3a7cc50c0f8c4ce716f7d2610da168476baebd'),'failed-reader reconstructed archive');coverage.append(dict(path='reconstructed.tar.gz',source_archive='complete-functional-archive-v1',mode=stat.S_IMODE(s.st_mode),physical=ident(s),**pin(z)));need({p.relative_to(failed).as_posix()for p in failed.rglob('*')if p.is_file()}=={r['path']for r in coverage},'all failed reader products covered by complete fixed archive')
 save(O/'failed-reader-coverage.json',enc(dict(status='PASS_COMPLETE_FAILED_READER_INPUT_COVERAGE',files=coverage,base_manifest=pin(mb),failed_reader_exit_code=1,source_error="KeyError: 'identity'",bytes_preserved_in_complete_base_archive=True,qualification_granted=False)))
 final=json.loads(read(Q/'functional-independent-recovery-report-v2/report.json')[0]);need(final['status']=='PASS_COMPLETE_ORIGINAL84_RESHAPE36_RECOVERY_AND_PURE_REPLAY'and final['files']==1345 and final['whole_shared_witness_joins']==792 and not final['forbidden_execution_events'],'complete actual independent result')
 records=[];blobs={};censuses={}
 def add(p,name):
  need(name not in{r['path']for r in records},'unique archive path');b,s=read(p);r=dict(path=name,original_path=str(p),mode=stat.S_IMODE(s.st_mode),physical=ident(s),**pin(b));records.append(r);blobs.setdefault(r['sha256'],p)
 roots=[(V/'functional-independent-recovery-v2/independent-pure','independent-pure'),(Q/'functional-independent-recovery-report-v2','reports-v2'),(Q/'functional-independent-recovery-report-v1','reports-v1'),(Q/'functional-independent-recovery-control-v1','control-v1'),(Q/'functional-independent-recovery-control-v2','control-v2'),(Q/'functional-independent-sdk-v1','sdk')]
 for root,label in roots:
  paths=sorted(p for p in root.rglob('*')if p.is_file());need(not any(p.is_symlink()for p in root.rglob('*')),'no source symlinks');censuses[str(root)]=[str(p)for p in paths]
  for p in paths:add(p,label+'/'+p.relative_to(root).as_posix())
 for name in('recover-functional-single-cold-v1.py','recover-functional-single-cold-v2.py','recover-functional-single-cold-v2-inverse.json','archive-independent-functional-v1.py'):add(Q/name,'source/'+name)
 add(O/'failed-reader-coverage.json','failed-reader-coverage.json')
 for v,code in [('v1',1),('v2',0)]:
  c=Q/('functional-independent-recovery-control-'+v);t=json.loads(read(c/'terminal.json')[0]);need(t['exit_code']==code and t['stdout_EOF']and t['stderr_EOF']and t['timeout_seconds']==1200 and not t['forced_cleanup']and not t['cleanup_errors']and not t['running_descendants_after_cleanup'],'actual complete original reader terminal');need(read(c/'terminal.json')[0]==read(c/'runner.json')[0],'whole original runner receipt')
  for stream in('stdout','stderr'):need(pin(read(c/('runner.'+stream))[0])==dict(bytes=t[stream+'_bytes'],sha256=t[stream+'_sha256']),'both complete reader streams')
 manifest=dict(schema='single-cold.original84-reshape36.independent-products.v1',scope=final['scope'],files=records,base_archive=dict(bytes=8016914,sha256='c2444e6070e6039237e48b330d3a7cc50c0f8c4ce716f7d2610da168476baebd'),base_manifest=pin(mb),shared_entry_archive=dict(bytes=60981436,sha256='a292eb4e98ffd60a4381d086933e469d017bbb0129833d1d9652814f43962f6c'),complete_independent_pure_products=True,failed_reader_input_coverage=pin(read(O/'failed-reader-coverage.json')[0]),results=final['results'],native_executed=False,Torch_executed=False,paired_qualification_granted=False,public_entry_qualification_granted=False,original35_qualified=False)
 payload=enc(manifest);save(O/'manifest.json',payload);archive=O/'complete-independent-products.tar.gz'
 with archive.open('xb')as stream:
  with gzip.GzipFile(fileobj=stream,mode='wb',compresslevel=1,mtime=0,filename='')as zipped:
   with tarfile.open(fileobj=zipped,mode='w|')as tar:
    def member(name,b):
     info=tarfile.TarInfo(name);info.size=len(b);info.mode=420;info.mtime=0;tar.addfile(info,io.BytesIO(b))
    member('manifest.json',payload)
    for d,p in sorted(blobs.items()):b,_=read(p);need(pin(b)['sha256']==d,'whole original reread');member('blobs/'+d,b)
 archive.chmod(420);compressed,_=read(archive);dec=zlib.decompressobj(31);raw=dec.decompress(compressed)+dec.flush();need(dec.eof and not dec.unused_data and not dec.unconsumed_tail,'complete gzip CRC/EOF')
 with tarfile.open(fileobj=io.BytesIO(raw),mode='r:')as tar:
  members=tar.getmembers();need(len(members)==len(blobs)+1 and {m.name for m in members}=={'manifest.json'}|{'blobs/'+d for d in blobs}and all(m.isfile()for m in members),'entire unique canonical archive');need(tar.extractfile('manifest.json').read()==payload,'whole manifest readback')
  for d,p in blobs.items():need(tar.extractfile('blobs/'+d).read()==read(p)[0],'every whole archived member')
 for r in records:
  b,s=read(Path(r['original_path']));need(pin(b)=={k:r[k]for k in('bytes','sha256')}and ident(s)==r['physical']and stat.S_IMODE(s.st_mode)==r['mode'],'every original byte mode and identity unchanged')
 for name,paths in censuses.items():need([str(p)for p in sorted(Path(name).rglob('*'))if p.is_file()]==paths,'all original directory censuses unchanged')
 parts=[]
 for offset in range(0,len(compressed),49152):
  chunk=compressed[offset:offset+49152];b=base64.b64encode(chunk);name='parts/part-%04d.b64'%len(parts);save(O/name,b);parts.append(dict(path=name,offset=offset,decoded=pin(chunk),git_blob=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest(),**pin(b)))
 index=dict(schema='single-cold.original84-reshape36.independent-products-transport.v1',archive=pin(compressed),raw_tar=pin(raw),manifest=pin(payload),parts=parts);save(O/'transport-index.json',enc(index));report=dict(status='PASS_COMPLETE_INDEPENDENT_PRODUCTS_ARCHIVE',files=len(records),unique_blobs=len(blobs),original_bytes=sum(r['bytes']for r in records),archive=pin(compressed),raw_tar=pin(raw),manifest=pin(payload),transport_index=pin(enc(index)),parts=len(parts),all_original_bytes_modes_identities_unchanged=True,every_member_readback=True,forbidden_execution_events=EVENTS,native_executed=False,Torch_executed=False,paired_qualification_granted=False,public_entry_qualification_granted=False);need(not EVENTS,'no producer execution');save(O/'report.json',enc(report));print(json.dumps(report,sort_keys=True))
if __name__=='__main__':main()
