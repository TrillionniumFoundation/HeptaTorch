"""Read full paired streams and retained Owner references without execution.
New Owner raw bytes are not claimed as separately captured by this reader.
"""
from pathlib import Path
import argparse,hashlib,json,lzma,os,resource,signal,time,zipfile
BASE=Path('/dev/shm/heptatorch-zero-flags-prior-delivery-recovery-v1/restored/original')
TRANSPORT=Path('/dev/shm/heptatorch-zero-flags-prior-delivery-recovery-v1/transport/original')
ZIP=Path('/dev/shm/heptatorch-numeric-v9-archive-recovery-v1/complete.zip')
PREFIX='original3043-matching/result/actual/batches/0000/native/'
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def enc(j):return(json.dumps(j,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def unpack(b):
 d=lzma.LZMADecompressor();raw=d.decompress(b);need(d.eof and not d.unused_data,'whole single XZ and EOF');return raw
def alarm(a,b):raise TimeoutError('whole pair reader60second wall limit')
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--candidate',type=Path,required=True);ap.add_argument('--report-sha256',required=True);ap.add_argument('--native-sha256',required=True);ap.add_argument('--output',type=Path,required=True);a=ap.parse_args()
 need(not a.output.exists(),'fresh readback output');a.output.mkdir(parents=True)
 resource.setrlimit(resource.RLIMIT_CPU,(60,60));resource.setrlimit(resource.RLIMIT_AS,(1<<30,1<<30));resource.setrlimit(resource.RLIMIT_CORE,(0,0));os.nice(19);signal.signal(signal.SIGALRM,alarm);signal.alarm(60);start=time.monotonic()
 watched={}
 def read(p):
  b=p.read_bytes();watched[str(p)]=pin(b);return b
 def put(name,b):
  p=a.output/name;p.parent.mkdir(parents=True,exist_ok=True)
  with p.open('xb')as f:f.write(b)
  need(p.read_bytes()==b,'whole output readback')
 envelope=read(TRANSPORT/'COMPLETE_STAGE.envelope.json')
 need(pin(envelope)=={'bytes':4575,'sha256':'8fc920bc4332739085262392066c42855460283ce5e9d71cf52e4eb2efec878c'},'whole frozen baseline envelope')
 manifest=read(TRANSPORT/'MANIFEST.json');need(pin(manifest)==json.loads(envelope)['complete_manifest'],'whole frozen manifest')
 m=json.loads(manifest);need(len(m['files'])==m['files_count']==150,'all150 baseline files')
 for row in m['files']:need(pin(read(BASE/row['logical']))=={k:row[k]for k in('bytes','sha256')},'whole baseline '+row['logical'])
 old_raw=read(BASE/'REPORT.json');old=json.loads(old_raw);new_raw=read(a.candidate/'REPORT.json');new=json.loads(new_raw)
 need(pin(new_raw)['sha256']==a.report_sha256,'fixed actual candidate report')
 need(old['status']==new['status']=='PASS_DIAGNOSTIC_ONLY','actual complete diagnostic reports')
 need(old['original_prefix_frames']==new['original_prefix_frames']==11812,'same original11812 prefix')
 need(new['native']['sha256']==a.native_sha256 and pin(read(a.candidate/'diagnostic-native'))==new['native'],'whole actual candidate image')
 streams=[]
 for name in ('requests.frames.bin','responses.frames.bin','frames.jsonl','stderr.bin','stdout-after-responses.bin'):
  before=read(BASE/'trace'/name);after=read(a.candidate/'trace'/name);need(before==after,'entire paired stream '+name);streams.append({'name':name,**pin(after)})
 events=[json.loads(line)for line in read(a.candidate/'trace/frames.jsonl').splitlines()]
 need(len(events)==12220 and [e['frame']for e in events]==list(range(1,12221)),'whole12220 frame order')
 need(old['native_boundary_controls']==new['native_boundary_controls']and new['native_boundary_controls']['boundary_count']==24,'all24 whole boundaries and byte deltas')
 need([{k:v for k,v in r.items()if k!='nanoseconds'}for r in old['repeat_controls']]==[{k:v for k,v in r.items()if k!='nanoseconds'}for r in new['repeat_controls']],'all repeated read contracts except recorded timing')
 terminal=json.loads(read(a.candidate/'trace/transport.json'));need(terminal==new['terminal'],'whole terminal binding')
 need(terminal['exit_code']==0 and terminal['clean_eof']and terminal['process_stopped']and terminal['error']is None and terminal['cleanup_errors']==[]and terminal['stderr']['bytes']==0 and terminal['stdout_after_responses']['bytes']==0,'complete native closure')
 need(pin(read(ZIP))=={'bytes':239660211,'sha256':'163486394f239d0fa426b62151428ed60fec9afaa5a2257af73a5ddd75865e9e'},'whole original archive')
 ownership=[]
 with zipfile.ZipFile(ZIP)as z:
  index_raw=z.read(PREFIX+'owners/index.json');index=json.loads(index_raw);selected=[r for r in index if r['frame']<=11812]
  need(len(selected)==len(old['original_owner_observations'])==len(new['original_owner_observations'])==140,'all140 Owner observations')
  put('original-owner-reference/INDEX.json',index_raw)
  for i,(row,previous,current)in enumerate(zip(selected,old['original_owner_observations'],new['original_owner_observations'])):
   expected=z.read(PREFIX+'owners/'+row['raw']);raw=unpack(expected)
   need(pin(raw)=={'bytes':row['length'],'sha256':row['sha256']},'whole original expected Owner')
   old_capture=read(BASE/previous['complete_actual_snapshot']['path']);need(pin(old_capture)=={k:previous['complete_actual_snapshot'][k]for k in('bytes','sha256')},'whole old actual capture pin')
   need(unpack(old_capture)==raw,'old actual and original expected whole Owner equal')
   observed={'frame':row['frame'],'label':row['label'],**pin(raw)}
   need(set(current)==set(observed)|{'complete_actual_snapshot'},'exact current observation fields with actual capture')
   need({k:previous[k]for k in observed}=={k:current[k]for k in observed}==observed,'new observation bound to whole original Owner')
   captured=read(a.candidate/current['complete_actual_snapshot']['path'])
   need(pin(captured)=={k:current['complete_actual_snapshot'][k]for k in('bytes','sha256')}and unpack(captured)==raw,'whole candidate driver actual captured Owner')
   current_path=f'candidate-driver-actual-owners/{i:04d}.owner.xz'
   put(current_path,captured)
   op=f'older-baseline-actual-owners/{i:04d}.owner.xz';ep=f'original-owner-reference/{i:04d}.owner.xz'
   put(op,old_capture);put(ep,expected)
   ownership.append({'index':i,'actual_candidate_observation':current,'archived_expected':{'path':ep,**pin(expected)},'older_baseline_actual_capture':{'path':op,**pin(old_capture)},'candidate_raw_Owner_captured_by_this_reader':False,'candidate_driver_actual_capture':{'path':current_path,**pin(captured)}})
 need(pin(read(a.candidate/'boundary-baseline.owner.zlib'))==new['native_boundary_controls']['packed_baseline'],'whole boundary baseline')
 put('COMPLETE_BOUNDARY_REPORT.json',enc(new['native_boundary_controls']))
 for path,expected in list(watched.items()):need(pin(Path(path).read_bytes())==expected,'whole read-only input unchanged '+path)
 result={'schema':'heptatorch.capacity-composition.complete-pair-readback.v1','status':'PASS_WHOLE_FIVE_STREAMS_AND_ALL140_OWNERS_24_BOUNDARIES','candidate_native':new['native'],'candidate_actual_report':pin(new_raw),'older_actual_report':pin(old_raw),'original11812_frames':11812,'repeated_reads':384,'boundary_frames':24,'total_frames':12220,'streams':streams,'complete_owner_observations':ownership,'all150_older_actual_files_read':True,'terminal':terminal,'all_inputs_unchanged':True,'native_executed_by_reader':False,'candidate_Owner_bytes_directly_captured_by_reader':False,'candidate_driver_actual_raw_Owners_verified':140,'original3043_qualification':None,'same_attempt_speedup_claim':False,'candidate_observed_elapsed_seconds':new['elapsed_seconds'],'older_observed_elapsed_seconds':old['elapsed_seconds'],'complete_input_readbacks':watched,'elapsed_seconds':time.monotonic()-start}
 signal.alarm(0);raw=enc(result);put('REPORT.json',raw);print(json.dumps({'status':result['status'],'report':pin(raw),'all_frames':12220,'Owners':140,'boundary_cases':24,'elapsed_seconds':result['elapsed_seconds']},sort_keys=True))
if __name__=='__main__':main()
