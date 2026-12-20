#!/usr/bin/env python3
"""Archive the complete desktop paired31 scan480 observation; execute no producer."""
from pathlib import Path
import base64,gzip,hashlib,io,json,os,stat,sys,tarfile,zlib
AUDIT={'process_attempts':0,'Torch_import_attempts':0}
def audit(event,args):
 if event in ('subprocess.Popen','os.system','os.fork','os.forkpty','os.posix_spawn','os.exec'):
  AUDIT['process_attempts']+=1;raise RuntimeError('archive process forbidden')
 if event=='import' and str(args[0]).split('.')[0]=='torch':
  AUDIT['Torch_import_attempts']+=1;raise RuntimeError('archive Torch forbidden')
sys.addaudithook(audit)
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return (json.dumps(v,indent=2,sort_keys=True,allow_nan=False)+'\n').encode()
def ident(s):return[s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
def read(p):
 s=p.lstat();need(stat.S_ISREG(s.st_mode)and not p.is_symlink()and s.st_nlink==1,'regular original')
 b=p.read_bytes();need(ident(s)==ident(p.lstat())and len(b)==s.st_size,'whole stable original');return b,s
def checked(p,want):
 b,s=read(p);need(pin(b)=={k:want[k]for k in('bytes','sha256')},'whole original pin '+str(p))
 if 'mode'in want:need(stat.S_IMODE(s.st_mode)==want['mode'],'whole original mode')
 if 'identity'in want:need(ident(s)==want['identity'],'whole original identity')
 return b,s
def save(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb')as f:f.write(b)
 p.chmod(0o644);need(p.read_bytes()==b,'complete new archive record')
def paths(root):
 need(root.is_dir()and not root.is_symlink(),'ordinary original root')
 out=[]
 for folder,dirs,files in os.walk(root,followlinks=False):
  dirs.sort()
  for name in dirs:need(not (Path(folder)/name).is_symlink(),'no directory symlink')
  for name in sorted(files):
   p=Path(folder)/name;need(stat.S_ISREG(p.lstat().st_mode)and not p.is_symlink(),'ordinary original leaf');out.append(p)
 return sorted(out,key=lambda p:p.relative_to(root).as_posix())
def main():
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'isolated archive')
 os.umask(0o022);spec=json.loads(Path(__file__).with_name('archive-request.json').read_bytes());out=Path(spec['output']);out.mkdir(parents=True,exist_ok=False)
 root=Path(spec['native_outer']['path']).parent;native_root=root/'native'
 outerraw,_=checked(root/'report.json',spec['native_outer']);outer=json.loads(outerraw)
 nr,_=checked(native_root/'report.json',spec['native_report']);native=json.loads(nr)
 pr,_=checked(Path(spec['pure']['path']),spec['pure']);pure=json.loads(pr)
 reference,_=checked(Path(spec['reference']['path']),spec['reference'])
 need(outer['status']==native['status']==pure['status']=='PASS','preserve actual complete full480 and pure25 PASS')
 need(outer['native_report']==pin(nr)and pure['native']==pin(nr)and pure['outer']==pin(outerraw)and pure['reference']==pin(reference),'complete native/pure/reference join')
 need(outer['native']==native['native']==pure['image']=={k:spec['image'][k]for k in('bytes','sha256')},'same original image')
 checked(Path(spec['image']['path']),spec['image'])
 need(outer['cases']==native['cases']==len(native['observations'])==pure['replayed_cases']==480 and pure['replayed_frames']==outer['frames']==40656,'all480 and40656 frames')
 need(not pure['replay_failures']and pure['negative_controls']['status']=='PASS'and pure['negative_controls']['count']==25,'complete original raw replay and25 controls')
 comparison=pure['comparison']
 need(comparison['difference_fields']==0 and comparison['missing_snapshots']==0 and len(comparison['failures'])==0 and comparison['compared_snapshots']==5976 and comparison['compared_fields']==83664,'all complete exact fields and no actual audit failures')
 need(pure['audit']==AUDIT and not pure['native_reexecuted']and not pure['reference_reexecuted']and pure['public31_gate_passed']and not pure['diagnostic_only']and not pure['production_qualification_granted'],'original pure/diagnostic scope')
 for path,row in pure['inputs'].items():checked(Path(path),row)
 for path,row in outer['inputs'].items():checked(Path(path),row)
 records=[];blobs={};all_paths=set();snapshots={}
 def add(p,relative,scope):
  need(relative not in all_paths,'unique record path');all_paths.add(relative)
  b,s=read(p);row=dict(path=relative,original_path=str(p),scope=scope,mode=stat.S_IMODE(s.st_mode),identity=ident(s),**pin(b));records.append(row);blobs.setdefault(row['sha256'],p)
 for label,folder in [('native-originals',root),('pure-originals',Path(spec['pure']['path']).parent),('observer-source',Path(spec['observer_root'])),('pure-source',Path(spec['pure_root']))]+[(label,Path(path))for label,path in sorted(spec['extra_roots'].items())]:
  members=paths(folder);snapshots[label]=(folder,[str(p)for p in members])
  for p in members:add(p,label+'/'+p.relative_to(folder).as_posix(),label)
 need({p.name for p in native_root.glob('case-*')if p.is_dir()}=={'case-%03d'%i for i in range(480)},'exact original480 folders')
 frame_sum=0
 for i,row in enumerate(native['observations']):
  folder=native_root/('case-%03d'%i)
  need(json.loads(read(folder/'result.json')[0])==row and row['index']==i,'whole combined/per-case join')
  need(row['transport']['native']==native['native'],'per-case image')
  for name in ('result.json','transport.json','frames.json','requests.frames.bin','responses.frames.bin','stderr.bin','stdout-after-eof.bin'):
   need('native-originals/native/case-%03d/%s'%(i,name)in all_paths,'complete original public records')
  frame_sum+=len(json.loads(read(folder/'frames.json')[0]))
 need(frame_sum==40656,'all complete frame ledgers')
 add(Path(spec['image']['path']),'image/heptatorch','exact-executed-image')
 add(Path(spec['reference']['path']),'reference/scan-ad-report.json','unchanged-original-reference')
 add(Path(spec['runner']['path']),'controller/original-native-run.py','whole-executed-controller')
 checked(Path(spec['runner']['path']),spec['runner'])
 for name,row in spec['supplemental'].items():
  b=base64.b64decode(row['base64'],validate=True);need(pin(b)=={k:row[k]for k in('bytes','sha256')},'controller original bytes')
  p=out/'controller'/name;save(p,b);add(p,'controller/'+name,'original-controller-or-sdk')
 manifest=dict(schema='scan3924-tracked-leaf-primary480-complete-records-v4',scope='PRIMARY_TRACKED_LEAF_CURRENT_PAIRED_IMAGE',desktop9e83_status='UNKNOWN',historical_physical_custody_transferred=False,native_job=spec['native_job'],pure_job=spec['pure_job'],files=records,native_outer=pin(outerraw),native_report=pin(nr),pure_report=pin(pr),reference=pin(reference),image=pure['image'],native_image_contents_archived=True,object_contents_archived=False,all_original480=True,replayed_frames=40656,numeric_status='PASS',difference_fields=0,missing_snapshots=0,observation_failures=0,compared_snapshots=5976,compared_fields=83664,producer_reexecuted=False,Torch_executed=False)
 mb=enc(manifest);save(out/'manifest.json',mb);archive=out/'complete-originals.tar.gz'
 with archive.open('xb')as stream:
  with gzip.GzipFile(fileobj=stream,mode='wb',mtime=0,filename='')as zipped:
   with tarfile.open(fileobj=zipped,mode='w|')as tar:
    def member(name,b):
     info=tarfile.TarInfo(name);info.size=len(b);info.mode=0o644;info.mtime=0;tar.addfile(info,io.BytesIO(b))
    member('manifest.json',mb)
    for digest,p in sorted(blobs.items()):
     b,_=read(p);need(hashlib.sha256(b).hexdigest()==digest,'archive original reread');member('blobs/'+digest,b)
 archive.chmod(0o644);compressed,_=read(archive);dec=zlib.decompressobj(31);tarraw=dec.decompress(compressed)+dec.flush()
 need(dec.eof and not dec.unused_data and not dec.unconsumed_tail,'gzip CRC/EOF')
 with tarfile.open(fileobj=io.BytesIO(tarraw),mode='r:')as tar:
  members=tar.getmembers();need(len(members)==len(blobs)+1 and {m.name for m in members}=={'manifest.json'}|{'blobs/'+d for d in blobs}and all(m.isfile()for m in members),'all unique members')
  need(tar.extractfile('manifest.json').read()==mb,'whole manifest readback')
  for digest,p in sorted(blobs.items()):
   b=tar.extractfile('blobs/'+digest).read();need(b==read(p)[0]and hashlib.sha256(b).hexdigest()==digest,'every complete archive member')
 for folder,original_paths in snapshots.values():need([str(p)for p in paths(folder)]==original_paths,'complete original directory census unchanged')
 for row in records:checked(Path(row['original_path']),row)
 for path,row in pure['inputs'].items():checked(Path(path),row)
 for path,row in outer['inputs'].items():checked(Path(path),row)
 parts=[]
 for offset in range(0,len(compressed),49152):
  chunk=compressed[offset:offset+49152];b=base64.b64encode(chunk);name='parts/part-%04d.b64'%len(parts);save(out/name,b)
  parts.append(dict(path=name,offset=offset,raw_bytes=len(chunk),git_blob=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest(),**pin(b)))
 index=dict(schema='scan3924-tracked-leaf-primary480-transport-v4',archive=pin(compressed),raw_tar=pin(tarraw),manifest=pin(mb),parts=parts);ib=enc(index);save(out/'transport-index.json',ib)
 report=dict(schema='scan3924-tracked-leaf-primary480-record-archive-v4',scope='PRIMARY_TRACKED_LEAF_CURRENT_PAIRED_IMAGE',status='PASS_RECORD_ARCHIVE',native_status='PASS',cases=480,frames=40656,whole_records=len(records),unique_blobs=len(blobs),original_bytes=sum(r['bytes']for r in records),archive=pin(compressed),raw_tar=pin(tarraw),manifest=pin(mb),transport_index=pin(ib),parts=len(parts),gzip_CRC_EOF_verified=True,every_member_readback=True,all_original_inputs_unchanged=True,all_directory_censuses_unchanged=True,audit=AUDIT,native_executed=False,reference_reexecuted=False,numerical_qualification_granted=False,public31_gate_passed=True,original35_qualified=False)
 need(AUDIT==dict(process_attempts=0,Torch_import_attempts=0),'no producer execution')
 save(out/'report.json',enc(report));print(json.dumps(report,sort_keys=True))
if __name__=='__main__':main()
