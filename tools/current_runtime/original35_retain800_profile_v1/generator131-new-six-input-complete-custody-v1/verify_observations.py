"""Restore complete new-six originals and recompute source decisions without native execution."""
import argparse,base64,gzip,hashlib,importlib.abc,io,json,lzma,pathlib,stat,struct,subprocess,sys,tarfile,traceback
MASK=(1<<64)-1
COLD='/var/tmp/HeptaTorch-generator131-new-six-input-cold-build-v1'
NATIVE=COLD+'/actual/native/heptatorch'
def need(ok,why):
 if not ok:raise ValueError(why)
def ident(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def load(p):return json.loads(pathlib.Path(p).read_bytes())
def save(p,x):p.write_text(json.dumps(x,sort_keys=True,indent=2)+'\n')
def rel(p):
 q=pathlib.PurePosixPath(p);need(not q.is_absolute() and '..' not in q.parts and str(q)==p,'bounded relative member');return q
def read_saved(root,row):
 raw=(root/rel(row['path'])).read_bytes();need(ident(raw)==row['encoded'],'whole recorded encoded capture')
 data=gzip.decompress(raw) if row['compression']=='gzip' else raw
 need(row['compression'] in ('gzip',None) and ident(data)==row['raw'],'whole recorded decoded capture');return data
def snapshot(root,row):
 control=read_saved(root,row['control']);owner=read_saved(root,row['owner']);need(len(control)==264,'whole wrapper control')
 pointer,length=struct.unpack_from('<2Q',control,32);need(pointer==row['owner_pointer'] and length==row['owner_length']==len(owner),'control-to-whole-Owner binding');return owner
def restore(archive,index,out):
 raw=archive.read_bytes();need(ident(raw)==index['archive'],'entire fixed XZ archive')
 dec=lzma.LZMADecompressor();need(dec.decompress(raw,max_length=1) is not None,'XZ header')
 h=hashlib.sha256();size=0
 with lzma.open(archive,'rb') as f:
  for b in iter(lambda:f.read(1<<20),b''):size+=len(b);h.update(b)
 need(dict(bytes=size,sha256=h.hexdigest())==index['expanded_tar'],'whole decompressed tar identity')
 rows=index['members'];need(len(rows)==341 and len({r['path'] for r in rows})==341,'entire original member population');out.mkdir(exist_ok=False);seen=[]
 with tarfile.open(archive,'r|xz') as tar:
  for item in tar:
   need(len(seen)<len(rows),'no extra archive member');row=rows[len(seen)];need(item.name==row['path'] and item.isfile() and item.mode==row['mode'],'exact regular original member');p=out/rel(item.name);data=tar.extractfile(item).read();need(ident(data)=={k:row[k] for k in ('bytes','sha256')},'entire original member SHA');p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(data);p.chmod(item.mode);seen.append(item.name)
 need(len(seen)==len(rows) and sum(r['bytes'] for r in rows)==98978702,'all 98,978,702 original bytes restored')
def audit_session(root,session,bound):
 need(session['status']=='PASS_NEW_OWNED_NATIVE_TRACE_COMPLETE' and session['exit_code']==0 and session['EOF']==dict(stdout=True,stderr=True) and session['error'] is None,'actual new child exit and both EOF')
 need(session['ordinary_registers_written'] is False and session['application_code_or_data_written'] is False and session['external_process_attached'] is False,'read-only own-child application observation')
 need(session['argv']==[NATIVE] and int(read_saved(root,session['process_stat']).split(b' ',1)[0])==session['pid'] and read_saved(root,session['process_cmdline'])==NATIVE.encode()+b'\0','new process identity and actual executable')
 need(NATIVE.encode() in read_saved(root,session['process_maps']),'actual mapped fixed image')
 syscalls=session['syscalls'];events=session['events'];frames=session['frames'];points={x['kind']:x for x in bound['breakpoints']}
 for i,s in enumerate(syscalls):
  need(s['index']==i,'complete syscall ordering');raw=bytes.fromhex(s['entry_info_hex']);need(len(raw)>=80 and raw[0]==1 and struct.unpack_from('<I',raw,4)[0]==0xc000003e,'whole entry syscall ABI')
  ip,sp,number=struct.unpack_from('<3Q',raw,8);need((ip,sp,number)==(s['instruction_pointer'],s['stack_pointer'],s['number']) and list(struct.unpack_from('<6Q',raw,32))==s['args'],'independent whole kernel syscall entry')
  if 'exit_info_hex' in s:
   r=bytes.fromhex(s['exit_info_hex']);need(len(r)>=33 and r[0]==2,'whole syscall exit');value,error=struct.unpack_from('<qB',r,24);need(value==s['result'] and error in (0,1) and bool(error)==s['is_error'],'independent whole kernel syscall result')
  else:need(i==len(syscalls)-1 and s['number'] in (60,231),'only final process exit lacks return')
 for i,event in enumerate(events):
  point=points[event['kind']];regs=event['registers'];need(event['index']==i and event['address']==regs['rip']==point['address'] and regs['eflags']&(1<<16),'ordered source-bound hardware execution address')
  info=bytes.fromhex(event['siginfo_hex']);signo,errno,code=struct.unpack_from('<3i',info);need(len(info)==128 and signo==5 and code==4,'complete independent hardware-stop siginfo')
  need(event['debug_status']&15=={'Core-entry':1,'scratch-allocation':2,'trial-allocation':4}[event['kind']],'one actual independent execution breakpoint')
  if event['kind']!='Core-entry':
   a=event['allocation'];kernel=syscalls[event['syscall_index']];need(event['source_function']==point['source_function'] and event['source_line']==point['source_line'],'whole source allocation identity')
   need(kernel['number']==9 and kernel['instruction_pointer']==bound['allocator_syscall_next'] and kernel['owners_allocator_caller_return']==point['caller_return'],'specific source allocation helper syscall')
   need(a['ok'] in (0,1) and a['amount']>0 and kernel['args']==[0,a['amount']+16,3,34,MASK,0] and kernel['is_error']==(a['ok']==0),'source Boolean independently agrees with actual allocation syscall')
   need(a['pointer']==(0 if kernel['is_error'] else kernel['result']+16) and a['length']==(0 if kernel['is_error'] else a['amount']),'complete source buffer agrees with actual mapping')
  else:
   lanes=list(struct.unpack('<8Q',bytes.fromhex(event['argument_descriptor_hex'])));need(len(event['arguments'])==4,'all four actual Core buffers')
   for j,argument in enumerate(event['arguments']):
    need(argument['name']==['request','output','trial','scratch'][j] and [argument['pointer'],argument['length']]==lanes[2*j:2*j+2],'whole actual Core ABI descriptor')
    if j!=1:need(len(read_saved(root,argument['complete']))==argument['length'],'whole actual Core buffer')
   need(event['arguments'][1]['length']==1048576 and event['arguments'][3]['length']==5056,'actual source-bound capacities')
 need(len(frames)==3 and [f['index'] for f in frames]==[0,1,2] and all(f['status']=='COMPLETE' for f in frames),'all three original-prefix frames completed')
 responses=[];last=0
 for f in frames:
  need(f['event_start']==last and f['event_start']<=f['event_end']<=len(events),'whole frame event partition');last=f['event_end'];need(all(e['frame']==f['index'] for e in events[f['event_start']:f['event_end']]),'events belong to fixed frame')
  request=read_saved(root,f['request']);response=read_saved(root,f['response']);need(request[:8]==b'HTOWNR01' and len(request)==16+struct.unpack_from('<Q',request,8)[0] and response[:8]==b'HTOWNS01' and len(response)==16+struct.unpack_from('<Q',response,8)[0],'entire original native request/response framing')
  snapshot(root,f['before']);snapshot(root,f['after']);responses.append(response)
 need(last==len(events) and b''.join(responses)==read_saved(root,session['stdout']) and read_saved(root,session['stderr'])==b'','every actual output byte accounted for')
 return dict(pid=session['pid'],frames=len(frames),events=len(events),syscalls=len(syscalls),actual_exit_code=0)
def main():
 need(__debug__,'assertion-enabled verification');p=argparse.ArgumentParser();p.add_argument('--archive',type=pathlib.Path,required=True);p.add_argument('--index',type=pathlib.Path,required=True);p.add_argument('--output',type=pathlib.Path,required=True);args=p.parse_args();args.output.mkdir(parents=True,exist_ok=False);out=args.output;report=dict(schema='heptatorch.generator131.new-six.complete-restored-verification.v1',status='STARTED',native_executed=False,Torch_executed=False,original_six_classifications_upgraded=False,whole35_qualified=False,general_classifier_complete=False,full_pytorch_rewrite_complete=False,error=None)
 try:
  index_raw=args.index.read_bytes();need(ident(index_raw)==dict(bytes=249440,sha256='17bc1f1348e5fc63f5c9b1ffc90bea7838c05d905ff8a7405d3cabb84fc60adb'),'complete original archive index');index=json.loads(index_raw);root=out/'restored';restore(args.archive,index,root);cold=root/'cold-build';trace=root/'trace-v2';old=root/'trace-v1'
  expected=[('1a2920c7fde-774e-b723',0,642),('1a29218d0a4-774e-b7d0',1,306),('1a2921a2504-774e-b7eb',0,308)]
  for job,code,size in expected:
   d=root/'durable-jobs'/job;exit=load(d/'exit.json');need(exit['job_id']==job and exit['exit_code']==code and exit['output_complete'] and exit['output_durable'] and not exit['timed_out'] and not exit['cancelled'],'original durable actual terminal status')
   need(len((d/'stdout.log').read_bytes())==size and (d/'stderr.log').read_bytes()==b'','complete original durable streams')
  original_failure=load(old/'actual/report.json');need(original_failure['status']=='FAIL_NEW_SIX_INPUT_OBSERVATION' and original_failure['error']['type']=='PermissionError' and original_failure['records']==[] and original_failure['sessions']==[],'original pre-native header collision preserved')
  cold_report=load(cold/'report.json');need(cold_report['status']=='PASS_NEW_EXACT_COLD_BUILD_NATIVE_NOT_YET_EXECUTED' and cold_report['all_original_inputs_unchanged'] and cold_report['exit_code']==0 and not cold_report['native_executed'],'complete independent cold build')
  for row in cold_report['input_copies']:
   path=cold/rel(row['path'][len(COLD)+1:]);need(ident(path.read_bytes())=={k:row[k] for k in ('bytes','sha256')},'complete copied cold input')
  for row in cold_report['build_artifacts']:need(ident((cold/rel(row['path'])).read_bytes())=={k:row[k] for k in ('bytes','sha256')},'all 101 cold build artifacts')
  need(ident((cold/'actual/native/heptatorch').read_bytes())==dict(bytes=13352960,sha256='b689e489a4c3aae20161effccabfa24cea4a04051c8ef4806aba22d37489b057'),'entire newly built image')
  actual_raw=(trace/'actual/report.json').read_bytes();need(ident(actual_raw)==dict(bytes=292029,sha256='3524189fda338311e8e3c51b38e31bdd9bff683017a7f293819d60591797b8d0'),'complete actual six-input report');actual=json.loads(actual_raw)
  need(actual['status']=='PASS_NEW_SIX_INPUT_ACTUAL_ALLOCATION_AND_CORE_ENTRY' and actual['original_six_remain_hold'] is True and actual['original_six_classifications_upgraded'] is False and actual['whole35_qualified'] is False,'new actual qualification scope')
  blocked=[]
  def forbid(*a,**k):blocked.append('process');raise RuntimeError('no application process may execute during readback verification')
  for name in ('Popen','run','call','check_call','check_output'):setattr(subprocess,name,forbid)
  class NoTorch(importlib.abc.MetaPathFinder):
   def find_spec(self,fullname,path=None,target=None):
    if fullname=='torch' or fullname.startswith('torch.'):blocked.append(fullname);raise RuntimeError('no Torch import during readback verification')
  sys.meta_path.insert(0,NoTorch());sys.path[:0]=[str(trace/'source'),str(trace/'source/model')]
  import entry_exclusion as e
  import resource_prefix as resource
  import native_bindings
  classifier=e.Classifier(cold/'input/partition/units',trace/'inputs/original-source-manifest.json');bound=native_bindings.bind(cold,classifier);need(bound==load(trace/'actual/native-bindings.json'),'complete rederived source-to-native breakpoint binding')
  cap=(trace/'inputs/original-complete-source-capacity-proof.json').read_bytes();need(ident(cap)==dict(bytes=742695,sha256='2d2a876527f6cac15e93f7d2cc6377a0886281b303cff0d8e51fac302c5f8b0a') and json.loads(cap)['capacity_proof']['whole_native_identity']==bound['image'],'previous complete source capacity proof binds entire equal image')
  rows=[];negative=[];session_results=[]
  for record in actual['sessions']:
   name=record['case'];d=trace/'actual/sessions'/name;raw=(d/'report.json').read_bytes();need(ident(raw)==record['report'],'complete session report');session=json.loads(raw);session_results.append(audit_session(d,session,bound));need(session['pid']==record['pid'],'new process identity')
   for frame in session['frames']:
    target=[r for r in actual['records'] if (r['new_pid'],r['new_frame'])==(session['pid'],frame['index'])]
    body=read_saved(d,frame['request'])[16:];owner=snapshot(d,frame['before']);events=session['events'][frame['event_start']:frame['event_end']];entries=[x for x in events if x['kind']=='Core-entry']
    if not target:
     proof=classifier.classify(body,owner,1048576);need(proof['status']=='PROVED_NO_CORE_ENTRY' and not entries,'independent source-negative prefix and actual zero Core events');negative.append(dict(case=name,frame=frame['index'],source_proof=proof,observed_Core_events=0));continue
    need(len(target)==1,'one exact target input');r=target[0];need(r['request']==ident(body) and r['owner_before']==ident(owner) and r['original_output_capacity'] is None,'whole original six request/Owner identity')
    scratch=[x for x in events if x['kind']=='scratch-allocation'];trials=[x for x in events if x['kind']=='trial-allocation'];need(len(scratch)==1,'one actual first source resource condition');s=scratch[0]
    if not s['allocation']['ok']:
     need(not trials,'scratch failure excludes first trial');flags=[False,None];proofs=[resource.evaluate(classifier,body,owner,resource.CapacityInterval(1048576,1048576),(False,b)) for b in (False,True)]
    else:
     need(trials and s['index']<trials[0]['index'],'actual first trial follows scratch');flags=[True,bool(trials[0]['allocation']['ok'])];proofs=[resource.evaluate(classifier,body,owner,resource.CapacityInterval(1048576,1048576),tuple(flags))]
    decisions={x['hypothetical_reached_core_entry'] for x in proofs};need(len(decisions)==1 and proofs==r['conditional_source_proofs'] and flags==r['actual_allocation_conditions'],'complete independent source reevaluation under actual observed resource conditions');expected=decisions.pop()
    need(expected==bool(entries)==r['new_observed_reached_core_entry']==r['new_expected_reached_core_entry'] and len(entries)==r['new_observed_Core_entries'],'independent actual Core observation versus pure source expectation')
    if entries:
     need(s['index']<trials[0]['index']<entries[0]['index'],'resource observations precede actual entry');buffers={x['reference']:x for x in proofs[0]['terminal_buffers']};trial=next(x for x in entries[0]['arguments'] if x['name']=='trial');need(ident(read_saved(d,trial['complete']))==buffers[5]['whole_bytes'],'whole actual first trial bytes equal pure initialized/cloned source result')
    for capacity in (None,1048576):
     try:classifier.classify(body,owner,capacity)
     except e.Hold:pass
     else:raise ValueError('historical allocation-unknown classification must still refuse')
    rows.append(dict(case=name,frame=frame['index'],new_pid=session['pid'],actual_resource_conditions=flags,expected_reached_Core=expected,actual_Core_events=len(entries),historical_strict_classification_still_HOLD=True))
  need(len(rows)==6 and len(negative)==3 and len({r['pid'] for r in session_results})==3 and not blocked,'six source decisions plus three independent negative prefix controls')
  report.update(status='PASS_COMPLETE_RESTORED_NEW_SIX_SOURCE_AND_ACTUAL_OBSERVATIONS',archive_members=341,archive_original_bytes=98978702,archive=index['archive'],new_source_cases=rows,negative_prefix_controls=negative,sessions=session_results,complete_new_native_payload_included=True,previous_capacity_proof_reexecuted=False,previous_capacity_proof_whole_bytes_bound=True,original_six_still_HOLD=True,blocked_execution_attempts=blocked)
 except BaseException as error:report.update(status='FAIL_RESTORED_NEW_SIX_VERIFICATION',error=dict(type=type(error).__name__,message=str(error),traceback=traceback.format_exc()))
 save(out/'report.json',report);print(json.dumps(dict(status=report['status'],report=ident((out/'report.json').read_bytes()),error=report['error']),sort_keys=True));return 0 if report['status'].startswith('PASS') else 1
if __name__=='__main__':raise SystemExit(main())
