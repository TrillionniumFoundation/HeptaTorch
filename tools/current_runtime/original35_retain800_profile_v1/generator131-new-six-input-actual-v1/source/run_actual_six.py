"""New six-input execution; historical six classifications remain unchanged."""
import argparse,ctypes,gzip,hashlib,json,pathlib,re,struct,sys,traceback
HERE=pathlib.Path(__file__).resolve().parent;sys.path[:0]=[str(HERE),str(HERE/'model')]
import entry_exclusion as e
import resource_prefix as resource
import native_bindings as binding
import owned_trace
COLD=pathlib.Path('/var/tmp/HeptaTorch-generator131-new-six-input-cold-build-v1')
DOMAIN=pathlib.Path('/var/tmp/HeptaTorch-original-generator131-resource-prefix-conditions-v1/input-domain')
SOURCE_MANIFEST=pathlib.Path('/var/tmp/HeptaTorch-generator131-current31-and-admission-preserved-v1/manifest.json')
CAPACITY_REPORT=pathlib.Path('/var/tmp/HeptaTorch-generator131-fixed-source-capacity-six-holds-v1/actual-v1/report.json')
def ident(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def need(ok,why):
 if not ok:raise ValueError(why)
def json_bytes(value):return (json.dumps(value,sort_keys=True,indent=2)+'\n').encode()
def main():
 p=argparse.ArgumentParser();p.add_argument('--root',type=pathlib.Path,required=True);root=p.parse_args().root.resolve(strict=True);actual=root/'actual';actual.mkdir(exist_ok=False);inputs=[];results=[];sessions=[]
 report=dict(schema='heptatorch.generator131.new-six-input.actual-allocation-and-Core-entry.v1',status='STARTED',inputs=inputs,records=results,sessions=sessions,error=None,original_six_classifications_upgraded=False,historical_processes_replayed=False,whole35_qualified=False,full_pytorch_rewrite_complete=False,general_classifier_complete=False)
 def read(path,pin=None):
  raw,physical=e.read_stable(pathlib.Path(path).absolute())
  if pin is not None:need(ident(raw)=={k:pin[k] for k in ('bytes','sha256')},'whole fixed input: '+str(path))
  inputs.append(dict(path=str(path),physical=physical,**ident(raw)));return raw
 def keep(name,raw):
  target=root/'inputs'/name;target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(raw);target.chmod(0o400);return target
 def update(): (actual/'report.json').write_bytes(json_bytes(report))
 code=1
 try:
  need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'fixed isolated assertion-enabled observer')
  cold_raw=read(COLD/'report.json',dict(bytes=57746,sha256='ffd7cc66af4dc76ffd1cf6195dec039dcb413d3cf586264f1433d3e7fec47765'));cold=json.loads(cold_raw);need(cold['status']=='PASS_NEW_EXACT_COLD_BUILD_NATIVE_NOT_YET_EXECUTED','new full cold build');keep('cold-build-report.json',cold_raw)
  abi=[]
  for item in cold['trace_abi_headers']:
   raw=read(pathlib.Path(item['copy']),item);keep('abi/'+str(pathlib.Path(item['copy']).relative_to(COLD/'trace-abi-headers')),raw);abi.append(dict(path=item['copy'],**ident(raw)))
  user=read(COLD/'trace-abi-headers/usr/include/x86_64-linux-gnu/sys/user.h',dict(bytes=5208,sha256='8aa4fe63635a6f321f0efcc7c4ab1e8e8190911472b7531304c59e59474f6c75')).decode()
  block=user.split('struct user_regs_struct',1)[1].split('};',1)[0];names=re.findall(r'unsigned long long int\s+([A-Za-z0-9_]+)\s*;',block);need(names==owned_trace.REG_NAMES,'all actual host register ABI field names and order')
  linux=read(COLD/'trace-abi-headers/usr/include/linux/ptrace.h',dict(bytes=5618,sha256='1874b9f511a3b8681642adeaa6d66e074c28efba533bddb8e7f6ce3197fd8325')).decode()
  need(re.search(r'#define PTRACE_GET_SYSCALL_INFO\s+0x420e',linux) and re.search(r'#define PTRACE_O_TRACESYSGOOD\s+1',linux) and re.search(r'#define PTRACE_O_EXITKILL\s+\(1 << 20\)',linux),'actual host tracing request constants')
  report['host_ABI']=dict(headers=abi,register_bytes=ctypes.sizeof(owned_trace.Registers),fp_bytes=ctypes.sizeof(owned_trace.FPRegisters),user_bytes=ctypes.sizeof(owned_trace.User),debug_register_offset=owned_trace.DR_OFFSET)
  manifest=read(SOURCE_MANIFEST,dict(bytes=253644,sha256='320fd46c5fe4125954bf19d3978a6fe0c16a1d7e6c15159fd9642accc61db31b'));manifest_path=keep('original-source-manifest.json',manifest)
  classifier=e.Classifier(COLD/'input/partition/units',manifest_path);report['complete_source_admission']=classifier.source_summary
  capacity_raw=read(CAPACITY_REPORT,dict(bytes=742695,sha256='2d2a876527f6cac15e93f7d2cc6377a0886281b303cff0d8e51fac302c5f8b0a'));capacity=json.loads(capacity_raw);keep('original-complete-source-capacity-proof.json',capacity_raw)
  need(capacity['derived_invocation_capacity']==1048576 and capacity['capacity_proof']['whole_native_identity']==owned_trace.NATIVE_PIN and capacity['capacity_proof']['capacity_is_from_original_source_and_fixed_actual_code'] is True,'source-derived capacity for exactly equal image bytes')
  report['source_capacity_proof']=dict(whole_report=ident(capacity_raw),same_entire_native_image=owned_trace.NATIVE_PIN,derived_invocation_capacity=1048576,physical_execution_qualification_transferred=False)
  bound=binding.bind(COLD,classifier);(actual/'native-bindings.json').write_bytes(json_bytes(bound));report['native_bindings']=ident((actual/'native-bindings.json').read_bytes())
  domain_raw=read(DOMAIN/'input-domain.json',dict(bytes=34017,sha256='7ab0218030fef880dbdd9875301e1e573cfcae2706b4f76c4f3b5722ae5ec0dd'));domain=json.loads(domain_raw);keep('original-input-domain.json',domain_raw);need(len(domain['records'])==6,'all six original held inputs')
  pins=json.loads((root/'inputs/nine-request-pins.json').read_bytes());need(len(pins)==9,'complete three-frame prefixes for three sessions');requests={}
  for row in pins:
   need(row['path'].startswith('attempts/v3/actual-v1/dispatch/native/') and row['path'].endswith('/request.bin'),'fixed successful original generation request path')
   raw=read(pathlib.Path(row['original_path']),row);case,frame,_=row['path'].split('/native/',1)[1].split('/');index=int(frame.removeprefix('frame-'));need(index in (0,1,2) and raw[:8]==b'HTOWNR01' and len(raw)==16+struct.unpack_from('<Q',raw,8)[0],'entire ordered original framed request');keep('requests/'+case+'/'+frame+'/request.bin',raw);requests.setdefault(case,{})[index]=raw
  need(set(requests)=={'002-tensor-owner-rejects-cg-create','003-tensor-owner-rejects-cg-system-seed','005-empty-cg-stats-then-tensor'} and all(set(frames)=={0,1,2} for frames in requests.values()),'exact required original prefix population')
  report['original_request_population']=pins;update()
  for case,frames in sorted(requests.items()):
   session_dir=actual/'sessions'/case;session=owned_trace.OwnedSession(case,[frames[i] for i in range(3)],session_dir,bound);observed=session.run();sessions.append(dict(case=case,report_path=str(session_dir/'report.json'),report=ident((session_dir/'report.json').read_bytes()),status=observed['status'],pid=observed.get('pid'),exit_code=observed.get('exit_code')));update()
   need(observed['status']=='PASS_NEW_OWNED_NATIVE_TRACE_COMPLETE','actual owned session completed: '+case)
   for row in domain['records']:
    if row['case']!=case[4:]:continue
    frame=observed['frames'][row['frame']];body=frames[row['frame']][16:];owner=gzip.decompress((session_dir/frame['before']['owner']['path']).read_bytes());need(ident(body)==row['request'] and ident(owner)==row['owner'] and row['output_capacity'] is None,'new actual request and entire Owner match one original held input')
    original_owner=read(DOMAIN/row['owner_blob']['path'],row['owner_blob']);need(owner==original_owner,'whole original Owner equality');keep('expected-owners/'+row['owner']['sha256']+'.bin',original_owner) if not (root/'inputs/expected-owners'/(row['owner']['sha256']+'.bin')).exists() else None
    events=observed['events'][frame['event_start']:frame['event_end']];scratch=[x for x in events if x['kind']=='scratch-allocation'];trials=[x for x in events if x['kind']=='trial-allocation'];entries=[x for x in events if x['kind']=='Core-entry'];need(len(scratch)==1,'one actual scratch allocation');first=scratch[0];need(first['allocation']['amount']==5056,'source exact scratch amount')
    proofs=[]
    if first['allocation']['ok']==0:
     need(not trials,'failed scratch cannot reach trial')
     flags=(False,None)
     for residual in (False,True):proofs.append(resource.evaluate(classifier,body,owner,resource.CapacityInterval(1048576,1048576),(False,residual)))
    else:
     need(trials and first['index']<trials[0]['index'],'first actual trial follows scratch');trial=trials[0];need(trial['allocation']['amount']==(305808 if not owner else len(owner)),'source exact first trial amount');flags=(True,bool(trial['allocation']['ok']));proofs.append(resource.evaluate(classifier,body,owner,resource.CapacityInterval(1048576,1048576),flags))
    expected={p['hypothetical_reached_core_entry'] for p in proofs};need(len(expected)==1 and all(p['opaque_callee_count']==0 for p in proofs),'complete source decision under only actually bound resource conditions');expected=expected.pop()
    need(expected==bool(entries),'independent actual hardware Core entry equals source-derived expectation')
    if entries:
     need(first['index']<trials[0]['index']<entries[0]['index'],'source-prefix observations precede first independent Core event')
     predicted={x['reference']:x for x in proofs[0]['terminal_buffers']};actual_trial=next(x for x in entries[0]['arguments'] if x['name']=='trial');need(actual_trial['complete']['raw']==predicted[5]['whole_bytes'],'complete actual initialized/cloned first trial agrees with pure source evaluation')
    try:classifier.classify(body,owner,None)
    except e.Hold:historical_hold=True
    else:historical_hold=False
    need(historical_hold,'old no-allocation-observation strict classifier still refuses')
    results.append(dict(case=row['case'],original_pid=row['pid'],original_frame=row['frame'],new_pid=observed['pid'],new_frame=frame['index'],request=ident(body),owner_before=ident(owner),original_output_capacity=None,new_source_bound_capacity=1048576,actual_allocation_conditions=list(flags),actual_source_allocation_events=[first]+trials,conditional_source_proofs=proofs,new_expected_reached_core_entry=expected,new_observed_reached_core_entry=bool(entries),new_observed_Core_entries=len(entries),new_classification='REACHED_CORE_ENTRY' if expected else 'NO_CORE_ENTRY',actual_response_or_owner_after_used_for_expectation=False,original_strict_classification_still_hold=True));update()
  need(len(results)==6,'all six new input classifications observed and matched')
  for row in inputs:
   raw,physical=e.read_stable(pathlib.Path(row['path']));need(ident(raw)=={k:row[k] for k in ('bytes','sha256')} and tuple(row['physical'])==physical,'all complete original inputs unchanged')
  report['status']='PASS_NEW_SIX_INPUT_ACTUAL_ALLOCATION_AND_CORE_ENTRY';report['original_six_remain_hold']=True;report['new_actual_source_cases']=6;report['new_prefix_frames']=9;code=0
 except BaseException as error:report['status']='FAIL_NEW_SIX_INPUT_OBSERVATION';report['error']=dict(type=type(error).__name__,message=str(error),traceback=traceback.format_exc())
 update();summary=dict(status=report['status'],report=dict(path=str(actual/'report.json'),**ident((actual/'report.json').read_bytes())),new_cases=len(results),new_sessions=len(sessions),historical_six_classifications_upgraded=False,error=report['error']);(actual/'summary.json').write_bytes(json_bytes(summary));print(json.dumps(summary,sort_keys=True));return code
if __name__=='__main__':raise SystemExit(main())
