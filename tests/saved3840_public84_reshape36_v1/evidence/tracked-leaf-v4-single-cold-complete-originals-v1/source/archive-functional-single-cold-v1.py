"""Archive all original84/36 bytes and join every single-cold input witness to complete custody."""
from pathlib import Path
import argparse,base64,gzip,hashlib,io,json,os,stat,sys,tarfile,zlib
HERE=Path(__file__).resolve().parent
PERSIST=HERE.parent/'HeptaTorch-tracked-leaf-v4-portable-v1'
EVENTS=[]
def audit(event,args):
 if event in('subprocess.Popen','os.system','os.fork','os.forkpty','os.posix_spawn','os.exec','socket.connect','ctypes.dlopen')or(event=='import'and str(args[0]).split('.')[0]=='torch'):
  EVENTS.append(event);raise RuntimeError('complete functional custody forbids execution')
sys.addaudithook(audit)
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def ident(s):return[s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
def read(p,w=None):
 s=p.lstat();need(stat.S_ISREG(s.st_mode)and not p.is_symlink()and s.st_nlink==1,'ordinary whole artifact');b=p.read_bytes();need(ident(s)==ident(p.lstat())and len(b)==s.st_size,'stable whole artifact')
 if w is not None:need(pin(b)=={k:w[k]for k in('bytes','sha256')},'whole expected artifact '+str(p))
 return b,s
def save(p,b,mode=420):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb')as f:f.write(b)
 p.chmod(mode);need(p.read_bytes()==b,'complete fresh archive record')
def census(root):
 need(root.is_dir()and not root.is_symlink()and not any(p.is_symlink()for p in root.rglob('*')),'whole ordinary root');return sorted(p for p in root.rglob('*')if p.is_file())
def main():
 ap=argparse.ArgumentParser(allow_abbrev=False);ap.add_argument('--output',type=Path,required=True);a=ap.parse_args();os.umask(0o022);need(not a.output.exists(),'fresh complete functional archive');a.output.mkdir(parents=True)
 suite=HERE/'functional-single-cold-v2';source=json.loads(read(suite/'source/report.json')[0]);need(source['status']=='PASS_ORIGINAL_SOURCE_GATES_AND_SINGLE_COLD_WITNESS_ONLY'and source['legacy_source_gate']['source_files']==78 and source['legacy_source_gate']['complete_original3838_source_gate']['source_files']==38 and source['legacy_source_gate']['all_original14_limits_preserved'],'all original source gates')
 locked=read(suite/'package/source-lock.json',dict(bytes=29991,sha256='57e979ed000b37f649566f83a893554f7fd7004646f357fdcec3564d94c9faea'))[0];lock=json.loads(locked);need(len(lock['files'])==149,'entire current150 source package')
 for row in lock['files']:read(suite/'package'/row['path'],row)
 preserved=PERSIST/'entry86359-complete-extant-archive-v1';mb=read(preserved/'manifest.json',dict(bytes=614274,sha256='55771ff4d2b631637d4cdac09733793d6dab9fa287be433df0095d3d098ef5f7'))[0];shared=json.loads(mb);byoriginal={r['original_path']:r for r in shared['files']};need(len(byoriginal)==1138,'complete unique shared original paths');input_joins=[];results={};witnesses=[]
 for kind,n,frames,snaps,fields,controls in [('ad84',84,3198,504,7056,18),('reshape36',36,942,179,2240,21)]:
  native=suite/(kind+'-native');pure=suite/(kind+'-compare');raw=read(native/'observation/report.json')[0];d=json.loads(raw);need(read(native/'report.json')[0]==raw and d['cases']==n and len(d['rows'])==n and d['frames']==frames and d['snapshots']==snaps,'whole actual complete native population')
  before=read(native/'single-cold-before.json')[0];after=read(native/'single-cold-after.json')[0];need(before==after and pin(before)==d['single_cold_before']==d['single_cold_after'],'whole before after current-input witnesses');w=json.loads(before);witnesses.append(before)
  for path,row in w['inputs'].items():
   old=byoriginal[path];need({k:old[k]for k in('bytes','sha256','mode','physical')}==row,'every observed input whole bytes/mode/identity present in shared failed-entry archive');input_joins.append(dict(kind=kind,original_path=path,archive_path=old['path'],**row))
  p=json.loads(read(pure/'report.json')[0]);strict=json.loads(read(pure/'original-strict-result.json')[0]);replay=json.loads(read(pure/'raw-replay/report.json')[0])
  need(p['status']=='PASS_SINGLE_COLD_ORIGINAL_NUMERICAL_FUNCTIONS'and p['passed']==n and p['failed']==p['differences']==0 and p['frames']==frames and p['snapshots']==snaps and p['fields']==fields and p['negative_controls']==controls,'whole original strict pure results')
  need(strict['failed']==strict['difference_count']==0 and len(strict['negative_controls'])==controls and not strict['forbidden_execution_events']and replay['frames']==frames and replay['cases']==n and replay['all_generated_requests_byte_identical']and replay['all_original_results_byte_semantically_equal']and replay['all_responses_pid_exit_eof_verified'],'entire original replay and controls')
  if kind=='ad84':need(strict['successful_backward']==72 and strict['Saved_errors']==12,'all original72 backward and12 Saved observations')
  else:need(strict['exact_refusals']==12 and strict['negative_atomic_fields']==126,'all original12 refusals and126 atomic fields')
  need(not p['paired_qualification_granted']and not p['public_entry_qualification_granted']and not d['paired_qualification_granted']and not d['public_entry_qualification_granted'],'explicit single cold functional scope')
  results[kind]=dict(cases=n,passed=n,failed=0,differences=0,frames=frames,snapshots=snaps,fields=fields,negative_controls=controls,native_report=pin(raw),comparison_report=pin(read(pure/'report.json')[0]),strict_report=pin(read(pure/'original-strict-result.json')[0]),replay_report=pin(read(pure/'raw-replay/report.json')[0]))
 need(witnesses[0]==witnesses[1],'same complete current source and single-cold identity across both populations')
 for name in ('source','ad84-native','ad84-compare','reshape36-native','reshape36-compare'):
  control=suite/(name+'-control');raw=read(control/'terminal.json')[0];need(read(control/'runner.json')[0]==raw,'whole original1200 terminal join');r=json.loads(raw);need(r['timeout_seconds']==1200 and r['exit_code']==0 and r['stdout_EOF']and r['stderr_EOF']and not r['forced_cleanup']and not r['cleanup_errors']and not r['running_descendants_after_cleanup'],'all original1200 phase terminals')
  for stream in('stdout','stderr'):read(control/('runner.'+stream),dict(bytes=r[stream+'_bytes'],sha256=r[stream+'_sha256']))
 old=suite.with_name('functional-single-cold-v1')/'source-control';failed=json.loads(read(old/'terminal.json')[0]);need(failed['exit_code']==1 and failed['stdout_EOF']and failed['stderr_EOF'],'entire failed initial wrapper preserved')
 roots={'failed-functional-v1':HERE/'functional-single-cold-v1','actual-functional-v2':suite,'sdk-custody':HERE/'functional-sdk-custody-v1'};records=[];blobs={};before_censuses={}
 def add(p,name):
  b,s=read(p);row=dict(path=name,original_path=str(p),mode=stat.S_IMODE(s.st_mode),physical=ident(s),**pin(b));records.append(row);blobs.setdefault(row['sha256'],p)
 for prefix,root in roots.items():
  files=census(root);before_censuses[prefix]=[str(p)for p in files]
  for p in files:add(p,prefix+'/'+p.relative_to(root).as_posix())
 for name in ('single-cold-witness-draft-v1.py','functional-controller-draft-v1.py','prepare-functional-single-cold-v1.py','prepare-functional-single-cold-v2.py'):add(HERE/name,'preparation/'+name)
 for p,n in [(PERSIST/'supervise-phase.py','supervision/supervise-phase.py'),(PERSIST/'original-supervisor-v2/basis-process.py','supervision/basis-process.py'),(HERE/'ad84-recovered-v1/originals/ad84/fixed-reference-complete-originals.tar.gz','reference/ad84-originals.tar.gz'),(HERE/'reshape36-recovered-v1/originals/reshape36/fixed-reference-complete-originals.tar.gz','reference/reshape36-originals.tar.gz')]:add(p,n)
 for name in ('manifest.json','transport-index.json','report.json'):add(preserved/name,'shared-input-custody/'+name)
 for name in ('before.json','original-files.json','report.json'):add(PERSIST/'entry86359-retirement-v2'/name,'shared-input-retirement/'+name)
 add(Path(__file__),'archive-controller/archive.py');need(len({r['path']for r in records})==len(records),'whole unique functional file census')
 shared_dependency=dict(manifest=pin(mb),transport_index=pin(read(preserved/'transport-index.json')[0]),archive=dict(bytes=60981436,sha256='a292eb4e98ffd60a4381d086933e469d017bbb0129833d1d9652814f43962f6c'),repository_prefix='tools/current_runtime/scan3924_portable_entry_v1/evidence/entry86359-complete-extant-failure-v1/archive',original_entry_still_failed=True,physical_qualification_transferred=False)
 manifest=dict(schema='single-cold.original84-reshape36.complete-custody.v1',scope='SINGLE_COLD_FUNCTIONAL_ONLY_PAIRED_AND_PUBLIC_ENTRY_UNQUALIFIED',status='COMPLETE_ORIGINAL_FUNCTIONAL_EVIDENCE',results=results,source_index=pin(locked),shared_input_dependency=shared_dependency,all_witness_inputs_joined_to_complete_shared_custody=input_joins,files=records,paired_qualification_granted=False,public_entry_qualification_granted=False,original35_qualified=False,native_executed=False,Torch_executed=False)
 mb2=enc(manifest);save(a.output/'manifest.json',mb2);archive=a.output/'complete-functional-originals.tar.gz'
 with archive.open('xb')as raw:
  with gzip.GzipFile(fileobj=raw,mode='wb',compresslevel=1,mtime=0,filename='')as gz:
   with tarfile.open(fileobj=gz,mode='w|')as tar:
    def member(name,b):
     m=tarfile.TarInfo(name);m.size=len(b);m.mode=420;m.mtime=0;tar.addfile(m,io.BytesIO(b))
    member('manifest.json',mb2)
    for digest,p in sorted(blobs.items()):
     b=read(p)[0];need(pin(b)['sha256']==digest,'whole complete unique blob');member('blobs/'+digest,b)
 archive.chmod(420);compressed=read(archive)[0];dec=zlib.decompressobj(31);tarraw=dec.decompress(compressed)+dec.flush();need(dec.eof and not dec.unused_data and not dec.unconsumed_tail,'whole gzip EOF CRC and no trailing member')
 with tarfile.open(fileobj=io.BytesIO(tarraw),mode='r:')as tar:
  members=tar.getmembers();need(len(members)==len(blobs)+1 and all(m.isfile()for m in members)and{m.name for m in members}=={'manifest.json'}|{'blobs/'+s for s in blobs},'all unique complete archive members');need(tar.extractfile('manifest.json').read()==mb2,'whole manifest archive join')
  for digest,p in sorted(blobs.items()):need(tar.extractfile('blobs/'+digest).read()==read(p)[0],'every original whole byte independently read from archive')
 for prefix,root in roots.items():need([str(p)for p in census(root)]==before_censuses[prefix],'all completed original directory populations unchanged')
 for row in records:
  b,s=read(Path(row['original_path']),row);need(ident(s)==row['physical']and stat.S_IMODE(s.st_mode)==row['mode'],'all original complete bytes and physical identities unchanged')
 parts=[]
 for offset in range(0,len(compressed),49152):
  chunk=compressed[offset:offset+49152];b=base64.b64encode(chunk);name='parts/part-%04d.b64'%len(parts);save(a.output/name,b);parts.append(dict(path=name,offset=offset,decoded=pin(chunk),git_blob=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest(),**pin(b)))
 ir=enc(dict(schema='single-cold.original84-reshape36.complete-transport.v1',archive=pin(compressed),raw_tar=pin(tarraw),manifest=pin(mb2),parts=parts));save(a.output/'transport-index.json',ir);need(not EVENTS,'no execution while archiving')
 report=dict(status='PASS_COMPLETE_ORIGINAL84_36_SINGLE_COLD_CUSTODY',files=len(records),unique_blobs=len(blobs),original_bytes=sum(r['bytes']for r in records),archive=pin(compressed),raw_tar=pin(tarraw),manifest=pin(mb2),transport_index=pin(ir),parts=len(parts),results=results,all_original_bytes_modes_identities_and_censuses_verified=True,shared_input_dependency=shared_dependency,witness_input_joins=len(input_joins),failed_initial_source_attempt_preserved=True,paired_qualification_granted=False,public_entry_qualification_granted=False,original35_qualified=False,producer_reexecuted=False,forbidden_execution_events=EVENTS)
 save(a.output/'report.json',enc(report));print(json.dumps(report,sort_keys=True))
if __name__=='__main__':main()
