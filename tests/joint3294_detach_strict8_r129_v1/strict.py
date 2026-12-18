#!/usr/bin/env python3
"""Join complete actual captures and replay the unchanged native observer without a new child."""
import argparse,gzip,hashlib,importlib.util,json,stat,struct,sys,traceback
from pathlib import Path
PUBLIC=('dtype','element_size','shape','strides','numel','storage_offset','storage_bytes','version','requires_grad','is_leaf','is_view','retains_grad','logical_hex','storage_hex')
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def load(p,n):
 s=importlib.util.spec_from_file_location(n,p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def save(p,v):p.write_text(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n')
def main():
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'isolated unchanged assertions')
 ap=argparse.ArgumentParser(allow_abbrev=False);ap.add_argument('--config',type=Path,required=True);ap.add_argument('--output',type=Path,required=True);a=ap.parse_args();q=json.loads(a.config.read_bytes());out=a.output;out.mkdir(parents=True,exist_ok=False);ledger={}
 def bind(p,w=None):
  p=Path(p);s=p.lstat();need(stat.S_ISREG(s.st_mode) and not p.is_symlink() and s.st_nlink==1,'whole single-link original '+str(p));b=p.read_bytes();z=p.lstat();need(all(getattr(s,k)==getattr(z,k) for k in ('st_dev','st_ino','st_size','st_mode','st_nlink','st_mtime_ns','st_ctime_ns')),'stable whole read');v=pin(b)
  if w is not None:need(v=={k:w[k] for k in ('bytes','sha256')},'entire bound input '+str(p))
  if str(p) in ledger:need(v==ledger[str(p)],'same input unchanged')
  ledger[str(p)]=v;return b
 def document(p,w=None):return json.loads(bind(p,w))
 def source(root,w):
  index=document(root/'source-index.json',w);need({p.relative_to(root).as_posix() for p in root.rglob('*') if p.is_file()}==set(index['files'])|{'source-index.json'},'complete source census')
  for name,expected in index['files'].items():bind(root/name,expected)
  return index
 def receipt(root,r,intent_name):
  need(r['started'] is True and r['pid']>0 and r['exit_code']==0 and r['stdout_EOF'] is True and r['stderr_EOF'] is True and not any(r.get(k) for k in ('timed_out','error','execution_error','forced_cleanup','cleanup_errors','terminated_process_groups','running_descendants_after_cleanup')),'whole original successful actual process')
  need(document(root/'runner.json')==r,'entire original actual receipt');intent=document(root/intent_name)
  need(intent['argv']==r['argv'] and intent['timeout_seconds']==r['timeout_seconds'],'entire actual intent')
  for ch in ('stdout','stderr'):bind(root/('runner.'+ch),dict(bytes=r[ch+'_bytes'],sha256=r[ch+'_sha256']))
  need(r['stderr_bytes']==0,'entire clean actual stderr')
  return intent
 result=dict(schema='heptatorch.joint3294.detach8.strict-complete-capture-join.r129.v1',status='FAIL',error=None,new_native_executed=False,new_Torch_executed=False,full_pytorch_rewrite_complete=False)
 try:
  bind(a.config);bind(Path(__file__).resolve());N=Path(q['native_root']);F=Path(q['fixed_root']);Oroot=Path(q['owner_root']);C=Path(q['paired'])
  ns=document(N/'suite-summary.json',q['native_summary']);need(ns['status']=='PASS_ACTUAL_DETACH8_NATIVE','actual native completed')
  receipt(N/'process',ns['process'],'request.json')
  native_source=source(N/'source',ns['source_index']);source(Oroot,q['owner_source_index'])
  bind(N/'source/admission.py',q['admission']);A=load(N/'source/admission.py','strict_whole_3294_admission');before=A.admit(C)
  need(before['source']==q['source'] and before['native']==q['native'],'exact same two-cold image')
  native=document(N/'actual-eight/report.json',ns['report'])
  need(native['status']=='PASS_NATIVE_DETACH8' and native['functions']==3294 and native['source']==q['source'] and native['native']==q['native'] and native['cases']==8 and not native['failed'] and native['frames']==484 and native['complete_Owner_endpoints']==968,'complete actual native-eight census')
  fs=document(F/'summary.json',q['fixed_summary']);need(fs['status']=='PASS_ACTUAL_FIXED_DETACH8_FULL_CAPTURE','actual fixed capture completed')
  receipt(F/'supervisor',fs['process'],'request-intent.json')
  suite=document(F/'actual-fixed8/report.json',fs['report']);need(suite['status']=='PASS_COMPLETE_FIXED_TORCH8_RANKN_DETACH_AND_FULL_CUSTODY' and suite['entire_before_after_custody_equal'] is True and suite['lock_released_before_join'] is True and suite['private_files']==17467 and suite['official_members']==12567 and suite['cases']==8,'complete fixed actual custody')
  intent=receipt(F/'actual-fixed8/process',suite['process'],'request-intent.json')
  source(F/'source-v1',suite['source_manifest'])
  before_custody=bind(suite['before']['path'],suite['before']);after_custody=bind(suite['after']['path'],suite['after']);need(before_custody==after_custody,'both complete12636109-byte custody reports equal');del before_custody,after_custody
  provenance=document(F/'actual-fixed8/actual-provenance/report.json',suite['actual_eleven_report']);data=document(F/'actual-fixed8/actual-provenance/elementary-matmul-report.json',suite['actual_elementary_matmul_report']);reference=document(F/'actual-fixed8/actual-provenance/native-reference.json',suite['actual_native_reference'])
  need(provenance['status']=='PASS_ALL_ELEVEN_UNCHANGED_ORIGINAL_FIXED_TORCH_PREDICATES' and provenance['actual_process']['pid']==suite['process']['pid'] and provenance['actual_process']['argv']==intent['argv'] and provenance['actual_process']['cwd']==intent['cwd'] and provenance['audit']==dict(process_attempts=0),'same actual private child and all unchanged eleven')
  need(reference['status']=='PASS' and reference['cases']==8 and reference['rows']==data['rows'] and reference['actual_process']==data['actual_process'] and reference['provenance']==provenance['oracle_provenance'] and reference['original_eleven_report']==suite['actual_eleven_report']==data['original_eleven_report'] and reference['case_source']==native['case_source']==q['cases'],'whole actual reference values directly bound')
  need(data['status']=='OBSERVED_ALL8_ACTUAL_FIXED_TORCH_RANKN_DETACH' and data['audit']==data['original_audit']==dict(process_attempts=0) and data['rng_unchanged'] is True and data['all_inputs_unchanged'] is True and data['actual_process']['pid']==suite['process']['pid'] and data['actual_process']['argv']==intent['argv'],'whole actual worker audit and identity')
  for group in (suite['inputs'],suite['fixed_sources'],provenance['inputs'],data['inputs']):
   for name,w in group.items():bind(name,w)
  common_path=Path(q['fixed_package'])/'common.py';bind(common_path,dict(bytes=4977,sha256='a2ae30cea112c9baa8678aaf970ca01d63e11b7255e885ff4c8958c75c10b471'));T=load(common_path,'strict_original_fixed_common')
  for group in (suite['inputs'],suite['fixed_sources'],provenance['inputs']):T.unchanged(group)
  cases_raw=bind(N/'source/cases.json',q['cases']);need(bind(F/'source-v1/cases.json',q['cases'])==cases_raw,'the same entire frozen literal plan');cases=json.loads(cases_raw)['cases']
  O=load(Oroot/'owner.py','strict_original_25file_Owner');need(O.INVERSE['whole_original_inverse'],'entire unchanged observer inverse')
  native_module=load(N/'source/native.py','strict_frozen_native_case');need(pin(bind(N/'source/native.py'))==q['native_driver'],'entire frozen native case')
  differences=[];joined=[];replays=[];owner_cache={};total_frames=0
  def unpack(raw,magic):
   rows=[];at=0
   while at<len(raw):
    need(at+16<=len(raw),'complete raw transport head');m,n=struct.unpack_from('<8sQ',raw,at);at+=16;need(m==magic and 32<=n<=1048576 and at+n<=len(raw),'complete raw transport body');rows.append(raw[at:at+n]);at+=n
   need(at==len(raw),'exact transport EOF');return rows
  for i,spec in enumerate(cases):
   nrow=native['rows'][i];rrow=reference['rows'][i];root=N/'actual-eight'/('%02d'%i)
   need(nrow==document(root/'report.json') and nrow['spec']==rrow['spec']==spec and nrow['name']==rrow['name']==spec['name'] and nrow['status']=='PASS_NATIVE_DETACH_ALIAS_AND_INDEPENDENT_GRAD' and rrow['status']=='OBSERVED_COMPLETE_RANKN_DETACH8_CASE' and nrow['error'] is None and nrow['native_exit_code']==0,'complete original row identity and status')
   need(not any(nrow.get(k) for k in ('cleanup_errors','finish_error')),'no hidden cleanup error')
   need(set(nrow['snapshots'])==set(rrow['snapshots'])==set(nrow['owner_snapshots']),'exact complete public snapshot population')
   for label in nrow['snapshots']:
    nv=nrow['snapshots'][label];rv=rrow['snapshots'][label];whole=nrow['owner_snapshots'][label]
    need(set(nv)==set(rv)==set(PUBLIC) and set(whole)==set(PUBLIC)|{'node_words','registered_geometry'} and {k:whole[k] for k in PUBLIC}==nv,'every original16 observed field retained, public14 exact')
    for field in PUBLIC:
     if type(nv[field]) is not type(rv[field]) or nv[field]!=rv[field]:differences.append(dict(case=spec['name'],snapshot=label,field=field,native=nv[field],Torch=rv[field]))
   frames=document(root/'frames.json');transport=document(root/'raw/transport.json');requests=unpack(bind(root/'raw/requests.frames.bin'),b'HTOWNR01');responses=unpack(bind(root/'raw/responses.frames.bin'),b'HTOWNS01')
   need(len(frames)==nrow['frames']==len(requests)==len(responses)==transport['frames'] and transport['exit_code']==0 and transport['pid']==nrow['actual_native_pid'] and transport['executable_sha256']==q['native']['sha256'] and transport['responses_before_stdin_eof'] is True,'every original raw frame and actual native identity')
   need(len(transport['rows'])==len(frames),'all native transport receipt rows')
   archive_paths=set()
   for j,(frame,req,res,tr) in enumerate(zip(frames,requests,responses,transport['rows'])):
    need(frame['frame']==tr['frame']==j+1 and pin(req)==frame['request'] and pin(res)==frame['response'] and tr['pid']==transport['pid'] and tr['response_bytes']==len(res) and tr['stdin_open'] is True,'every original request response frame bound')
    status,records=O.wire.parse(res);need(status==frame['status'],'all original wire responses parsed')
    for side in ('before','after'):
     ep=frame[side];p=Path(ep['archive']['path']);need(p.parent==root/'owners' and p.name==ep['raw']['sha256']+'.gz','exact original Owner path');archive_paths.add(p)
     if str(p) not in owner_cache:owner_cache[str(p)]=gzip.decompress(bind(p,ep['archive']))
     need(pin(owner_cache[str(p)])==ep['raw'] and len(owner_cache[str(p)])==ep['length'] and ep['live']==1 and ((ep['pointer']==0)==(ep['length']==0)),'whole decompressed actual Owner and mapping')
    if status:need(frame['before']==frame['after'],'entire rejected public operation Owner unchanged')
    if j:need(frames[j-1]['after']==frame['before'],'all complete native Owner endpoints chain')
   need({p for p in (root/'owners').iterdir() if p.is_file()}==archive_paths,'all and only original full Owner archives')
   class CapturedSession:
    def __init__(self,binary,*,directory=None,**kwargs):
     need(Path(binary)==C/'native-first/heptatorch' and not kwargs,'same exact binary in pure frozen replay');self.pid=transport['pid'];self.exit_code=None;self.index=0;self.phase='before'
     if directory is not None:Path(directory).mkdir();save(Path(directory)/'replay-source.json',dict(actual_original_directory=str(root/'raw'),native_executed=False,pid_is_from_capture=True))
    def owner(self):
     need(self.index<len(frames),'every replay Owner has an original frame');side=self.phase;ep=frames[self.index][side];value=dict(pointer=ep['pointer'],length=ep['length'],live=ep['live'],bytes=owner_cache[ep['archive']['path']])
     if side=='after':self.index+=1;self.phase='before'
     return value
    def exchange(self,packet):
     need(self.phase=='before' and self.index<len(frames) and packet==requests[self.index],'unchanged frozen case emits exact original complete request');self.phase='after';return responses[self.index]
    def finish(self):
     need(self.index==len(frames) and self.phase=='before','all and only original frames replayed');self.exit_code=transport['exit_code']
   original_session=O.wire.Session;O.wire.Session=CapturedSession
   try:replay=native_module.case(C/'native-first/heptatorch',out/('replay-%02d'%i),spec,O)
   finally:O.wire.Session=original_session
   need(replay['status']==nrow['status'] and replay['snapshots']==nrow['snapshots'] and replay['owner_snapshots']==nrow['owner_snapshots'] and replay['alias_ownership']==nrow['alias_ownership'] and replay['final_lifetime']==nrow['final_lifetime'] and replay['frames']==nrow['frames'] and replay['stale_source_refusal']==nrow['stale_source_refusal'] and not replay['error'],'all original case, geometry, graph, gradient, lifetime and refusal assertions replay exactly')
   joined.append(dict(name=spec['name'],snapshots=len(nrow['snapshots']),fields=14*len(nrow['snapshots']),all_16_Owner_fields_retained=True));replays.append(dict(name=spec['name'],frames=len(frames),complete_original_case_replayed=True,complete_original_Owner_replayed=True,actual_capture_pid=transport['pid'],new_native_executed=False));total_frames+=len(frames)
  need(total_frames==484 and sum(r['snapshots'] for r in joined)==116 and sum(r['fields'] for r in joined)==1624,'complete eight-case strict field census')
  need(A.admit(C)==before,'entire cold image and all inputs unchanged after pure join')
  for name,w in list(ledger.items()):need(pin(bind(name,w))==w,'all complete join inputs unchanged')
  save(out/'inputs.json',ledger);result.update(status='PASS_STRICT_DETACH8_ALL1624_FIELDS_AND_COMPLETE_OWNER_REPLAY' if not differences else 'FAIL_STRICT_DETACH8_DIFFERENCES_PRESERVED',source=q['source'],native=q['native'],cases=8,snapshots=116,fields=1624,differences=differences,difference_count=len(differences),rows=joined,complete_replays=replays,frames=484,complete_Owner_endpoints=968,complete_bound_inputs=len(ledger),inputs=pin((out/'inputs.json').read_bytes()),actual_native_report=ns['report'],actual_fixed_reference=suite['actual_native_reference'],actual_eleven_report=suite['actual_eleven_report'],entire_original_custody_equal=True,pure_replay_uses_only_existing_capture=True,no_tolerance=True,no_expected_value_recomputation=True)
 except BaseException:result['error']=traceback.format_exc()
 save(out/'report.json',result);print(json.dumps({k:result.get(k) for k in ('status','cases','snapshots','fields','difference_count','frames','complete_bound_inputs','error')},sort_keys=True),flush=True);return int(result['status']!='PASS_STRICT_DETACH8_ALL1624_FIELDS_AND_COMPLETE_OWNER_REPLAY')
if __name__=='__main__':raise SystemExit(main())
