#!/usr/bin/env python3
"""Independent full captured live-frame review; never launches native or Torch."""
import argparse,ast,hashlib,json,os,resource,signal,sys,time,traceback,types
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from common import need,pin,read,save,document,Capsule,Proof
from frames import Family
from population import complete_population
from families import original_calls,new_preludes,new_mixed,new_foreign_framing
from old_controls import original_pure_controls
from original_fixture_replay import replay_original_fixture
from source_gate import admit_sources,reference,explicit_boundary_plan,source_relations,producer_report,SOURCES,INDICES,CASE,ORACLE

PINS={
 'ORIGINAL_INDEPENDENT_READER.py':{'bytes':15364,'sha256':'8446ff897bb237612ace5634f2259c8c5d3429e3e773df7a54bbe847cbf47ec6'},
 'ORIGINAL_PROTOCOL_ADMISSION.py':{'bytes':6851,'sha256':'1a7f80c50f813994fc2527ac8183ca5818651ead16dd3a3a94a6b4f4d9a631b9'},
 'ORIGINAL_COMPLETE_HIA_MODEL.py':{'bytes':27185,'sha256':'7af35bd187ba36ff09a26ea55b47257ce04c5b2f2502ecdd60a4d5efa15b4045'},
 'COMPLETE_VALUE_CLOSURE.hepta':{'bytes':19512,'sha256':'5f6bc4948c8d6c5eb25f48f48250c98f5d80084cda1ca7e40ee66676b1f51b99'},
 'COMPLETE_ORIGINAL_PURETYPE_VALUE_CLOSURE.hepta':{'bytes':14097,'sha256':'1bf2aafb0202aa5df45a0652238ac565b2f14248825700850abab59c95971855'},
 'ScalarType.cpp':{'bytes':10416,'sha256':'1b04372058b867457e88a250a5230e0d821836bd8236bfd82ee4783572f62c4d'},
 'ScalarTypeEnum.h':{'bytes':17843,'sha256':'0361a037ae91cf72b21085fa06c92aacc276a07784328b00f8b9b83c278a57d2'}}
HISTORICAL={'bytes':5611449,'sha256':'6824e1852643c9632a4c8666c6cfdb4d117e80810709f885d42d5fc4ce8140f2'}

def module(raw,path,name):
 result=types.ModuleType(name);result.__file__=str(path);before={k:resource.getrlimit(k)for k in(resource.RLIMIT_AS,resource.RLIMIT_CPU)};exec(compile(raw,str(path),'exec'),result.__dict__)
 need({k:resource.getrlimit(k)for k in before}==before,'original unrelated main and resource limits never executed');return result
def setup(basis,proof):
 raws={name:read(basis/name,want)for name,want in PINS.items()};R=module(raws['ORIGINAL_INDEPENDENT_READER.py'],basis/'ORIGINAL_INDEPENDENT_READER.py','_fixed_original_independent_reader');P=module(raws['ORIGINAL_PROTOCOL_ADMISSION.py'],basis/'ORIGINAL_PROTOCOL_ADMISSION.py','_fixed_original_protocol_admission');M=module(raws['ORIGINAL_COMPLETE_HIA_MODEL.py'],basis/'ORIGINAL_COMPLETE_HIA_MODEL.py','_fixed_original_complete_HIA_model')
 functions={};closures=[]
 for name,count in [('COMPLETE_VALUE_CLOSURE.hepta',16),('COMPLETE_ORIGINAL_PURETYPE_VALUE_CLOSURE.hepta',11)]:
  raw=raws[name];parsed=M.parse(raw.decode());need(len(parsed)==count and b''.join(parsed[n]['text'].encode()for n in sorted(parsed))==raw.split(b'\n',1)[1]and all(set(f['calls'])<=set(parsed)for f in parsed.values()),'all complete original source bodies and full call closure')
  for key,body in parsed.items():
   if key in functions:need(functions[key]['text']==body['text'],'whole shared old puretype source identity')
   functions[key]=body
  closures.append(parsed)
 source=raws['ORIGINAL_INDEPENDENT_READER.py'].decode();hs=source.index('def actual_scalar_type(q):\n');he=source.index('def main():\n',hs);es=source.index("block=enum.split('#define AT_FORALL_SCALAR_TYPES_WITH_COMPLEX_AND_QINTS(_)')");ee=source.index(' trace=json.loads(',es);bs=source.index(' join=[];counts=collections.Counter()\n');be=source.index(" dump(out/'COMPLETE_JOIN.json',join)\n",bs)
 derived=('import collections,re\nfrom common import need\n'+source[hs:he]+'def original_complete_C10_join(n,cases,oracle,cpp,enum):\n '+source[es:ee]+source[bs:be]+' return join,dict(counts)\n').encode();need(read(HERE/'ORIGINAL_COMPLETE_C10_JOIN.py')==derived,'entire exact unchanged C10 join extraction')
 relation=document(read(HERE/'ORIGINAL_COMPLETE_C10_JOIN_INVERSE.json'));need(relation['before']=={'pin':PINS['ORIGINAL_INDEPENDENT_READER.py'],'whole_utf8':source}and relation['after']=={'pin':pin(derived),'whole_utf8':derived.decode()}and relation['ranges']=={'helpers':[hs,he],'enum_header':[es,ee],'complete_join':[bs,be]},'whole source inverse and exact extraction ranges')
 J=module(derived,HERE/'ORIGINAL_COMPLETE_C10_JOIN.py','_unchanged_original_C10_join');proof.add('complete-fixed-reader-basis',{'inputs':PINS,'source_functions':sorted(functions),'old_model_main_executed':False,'complete_join':pin(derived),'complete_join_inverse':pin(read(HERE/'ORIGINAL_COMPLETE_C10_JOIN_INVERSE.json'))})
 return R,P,M,J,closures[0],closures[1],raws

def materialize_original(cap,out):
 root=out/'fixed-original-observer';prefix='inputs/original-observer/';root.mkdir()
 for name in sorted(cap.census):
  if name.startswith(prefix):
   path=root/name[len(prefix):];path.parent.mkdir(parents=True,exist_ok=True);raw=cap.get(name)
   with path.open('xb')as stream:stream.write(raw);stream.flush();os.fsync(stream.fileno())
   need(read(path)==raw,'complete original immutable fixture source materialization')
 return root
def historical_prefix(cap,out,proof,setup_result):
 need(cap.pin==HISTORICAL,'exact complete historical real v1 failure capsule; diagnostic only');n=cap.json('output/native/REPORT.json');terminal=cap.json('output/TERMINAL.json')
 need(n['status']=='FAIL_COMPLETE_NATIVE_SCALAR_LIVE_FAMILIES'and len(n['families'])==1 and terminal['returncode']==1 and terminal['EOF']=={'stdout':True,'stderr':True},'preserve actual historical failure and incomplete family denominator')
 try:admit_sources(cap)
 except ValueError as error:expected_full_refusal=str(error)
 else:raise ValueError('historical nonformal failed capsule must never pass full current admission')
 R,P,M,J,functions,oldfunctions,raws=setup_result;cases,oracle=reference(cap,proof);F=Family(cap,217,R,proof);actual=n['families'][0]['original_full_family_result'];need(actual['status']=='FAIL'and len(F.trace)==20508,'exact actual historical stopped boundary and all frames preserved')
 original_calls(F,actual,complete=False);insertion=cap.json(F.prefix+'SCALAR_INSERTIONS.json');population=complete_population(F,insertion['original_complete_population'],cases,oracle,raws['ScalarType.cpp'].decode(),raws['ScalarTypeEnum.h'].decode(),P,M,functions,raws['COMPLETE_VALUE_CLOSURE.hepta'],raws['ORIGINAL_COMPLETE_HIA_MODEL.py'],str(HERE/'basis/ORIGINAL_COMPLETE_HIA_MODEL.py'),J)
 remaining=sorted(set(F.decoded)-set(F.bound));proof.add('historical-open-boundaries',{'unclassified_frames':remaining,'formal_admission_expected_refusal':expected_full_refusal,'second_family_executed':False,'old_original_fixture_not_complete':True})
 return {'status':'PASS_HISTORICAL_COMPLETE_POPULATION_PREFIX_ONLY','actual_historical_native_terminal_returncode':1,'historical_original_failure_preserved':True,'full_current_admission_rejected':expected_full_refusal,'complete_frames_raw_decoded':len(F.trace),'complete_Owner_endpoints_raw_decoded':2*len(F.trace),'complete_population':population,'unclassified_historical_frames':remaining,'complete_live_family_gate':False}
def full_review(cap,out,proof,setup_result):
 request,terminal=admit_sources(cap);source_relations(cap);plan=explicit_boundary_plan(cap);n=producer_report(cap);R,P,M,J,functions,oldfunctions,raws=setup_result;cases,oracle=reference(cap,proof);original_root=materialize_original(cap,out);results=[];native_pids=[]
 for family,entry in zip((217,220),n['families']):
  F=Family(cap,family,R,proof);need(entry['name']==F.name and entry['actual_native_pid']==F.transport['pid']and entry['native_exit_code']==0 and entry['frames']==len(F.trace)and entry['complete_Owner_endpoints']==2*len(F.trace),'entire actual native family process/frame/endpoints binding')
  actual=cap.json(F.prefix+'type-interleaving-report.json');need(entry['original_full_family_result']==actual and actual['status']=='PASS_ORIGINAL_FAMILY_ISOLATION_WITH_PURE_TYPE_INTERLEAVING'and actual['error']is None and actual['name']==F.name and actual['actual_native_pid']==F.transport['pid']and actual['native_exit_code']==0 and actual['frames']==len(F.trace)and actual['complete_Owner_endpoints']==2*len(F.trace),'whole original actual fixture report and exact zero exit')
  insertion_raw=cap.get(F.prefix+'SCALAR_INSERTIONS.json');need(entry['Scalar_insertion']=={'path':F.name+'/SCALAR_INSERTIONS.json','pin':pin(insertion_raw)},'whole exact Scalar insertion source report binding');insertion=document(insertion_raw)
  need(insertion['family']==family and insertion['schema']=='heptatorch.scalar-result.complete-live-family-insertion.v1'and insertion['host_expected_Scalar_matrix_computed']is False and insertion['native_executed']is True and insertion['Torch_executed']is False and insertion['runtime_qualified']is False,'complete original insertion scope')
  original_calls(F,actual);new_preludes(F,insertion,M,functions)
  population=complete_population(F,insertion['original_complete_population'],cases,oracle,raws['ScalarType.cpp'].decode(),raws['ScalarTypeEnum.h'].decode(),P,M,functions,raws['COMPLETE_VALUE_CLOSURE.hepta'],raws['ORIGINAL_COMPLETE_HIA_MODEL.py'],str(HERE/'basis/ORIGINAL_COMPLETE_HIA_MODEL.py'),J)
  new_mixed(F,insertion,M,functions);new_foreign_framing(F,insertion);original_pure_controls(F,actual,plan,M,oldfunctions,functions)
  need(entry['counts']=={'matrix':7398,'default_transitions':2304,'default_mutation_rollbacks':2304,'protocol_refusals':3696}and entry['mixed']==146 and entry['foreign']==12 and entry['framing']==24,'complete outer actual population census')
  complete=F.complete();replay=replay_original_fixture(F,actual,original_root,out/('unchanged-original-fixture-replay-'+str(family)));results.append({'complete':complete,'Scalar_population':population,'unchanged_original_fixture_replay':replay});native_pids.append(F.transport['pid'])
 need(len(set(native_pids))==2,'two distinct actual original native family processes')
 return {'status':'PASS_COMPLETE_BOTH_LIVE_FAMILY_SOURCE_OWNER_DEFAULT_FRAME_REPLAY','families':results,'complete_frames':sum(r['complete']['frames']for r in results),'complete_Owner_endpoints':sum(r['complete']['complete_Owner_endpoints']for r in results),'real_C10_matrix_rows':7398*2,'full_C10_exceptions':1770*2,'all_original_Owner_refusals':50,'all_default_transitions':2304*2,'all_default_rollbacks':2304*2,'all_source_protocol_refusals':3696*2,'all_new_mixed_frames':146*2,'all_new_foreign_refusals':12*2,'all_new_framing_refusals':24*2,'all_new_unknown_refusals':3*2,'complete_live_family_gate':True,'producer_required_aggregate4GiB':True,'independent_outer_systemd_gate_in_this_capsule':False}

def main():
 need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize,'isolated assertion-enabled complete independent reader')
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument('--capsule',type=Path,required=True);p.add_argument('--output',type=Path,required=True);p.add_argument('--mode',choices=('complete','historical-v1-prefix'),default='complete');a=p.parse_args();need(not a.output.exists(),'fresh independent complete readback output');a.output.mkdir(parents=True)
 if os.getpriority(os.PRIO_PROCESS,0)<19:os.nice(19-os.getpriority(os.PRIO_PROCESS,0))
 started=time.monotonic();sources={str(path.relative_to(HERE)):pin(read(path))for path in sorted(HERE.glob('*.py'))};sources.update({str(path.relative_to(HERE)):pin(read(path))for path in sorted((HERE/'basis').iterdir())if path.is_file()});sources['ORIGINAL_COMPLETE_C10_JOIN_INVERSE.json']=pin(read(HERE/'ORIGINAL_COMPLETE_C10_JOIN_INVERSE.json'));save(a.output/'READER_INPUTS.json',sources)
 blocked=[]
 def audit(event,args):
  if event in('subprocess.Popen','os.fork','os.forkpty','os.posix_spawn','os.exec','os.system','socket.connect'):
   blocked.append(event);raise RuntimeError('complete captured reader cannot launch a process or network request: '+event)
 sys.addaudithook(audit)
 def timeout(signum,frame):raise TimeoutError('independent complete reader1500-second child deadline')
 signal.signal(signal.SIGALRM,timeout);signal.alarm(1500);proof=Proof(a.output/'COMPLETE_PROOF.jsonl.gz');result={};error=None;cap=None
 try:
  cap=Capsule(a.capsule);save(a.output/'COMPLETE_CAPSULE_CENSUS.json',{'archive':cap.pin,'members':list(cap.census.values()),'member_count':len(cap.census),'decoded_bytes':cap.decoded_bytes,'all_member_CRC_SHA256_GitSHA_EOF':True});basis=setup(HERE/'basis',proof)
  result=historical_prefix(cap,a.output,proof,basis)if a.mode=='historical-v1-prefix'else full_review(cap,a.output,proof,basis);cap.verify_unchanged()
  need(not blocked,'no native/Torch/external process or network action attempted')
  for name,want in sources.items():read(HERE/name,want)
 except BaseException:error=traceback.format_exc()
 finally:
  signal.alarm(0)
  try:proof_result=proof.finish()
  except BaseException:proof_result={'full_readback_failed':traceback.format_exc()};error=(error or '')+'\n'+proof_result['full_readback_failed']
 report={'schema':'heptatorch.scalar-result.complete-independent-live-reader.v1','status':'FAIL_COMPLETE_INDEPENDENT_LIVE_READER'if error else result['status'],'mode':a.mode,'error':error,'result':result,'capsule':cap.pin if cap is not None else None,'complete_proof':proof_result,'sources':sources,'elapsed_seconds':time.monotonic()-started,'actual_reader_nice':os.getpriority(os.PRIO_PROCESS,0),'actual_reader_child_deadline_seconds':1500,'blocked_execution_attempts':blocked,'observer_imported':False,'unchanged_original_fixture_replay_uses_captured_real_bytes':a.mode=='complete'and error is None,'native_executed':False,'Torch_executed':False,'whole_frontend_qualified':False,'runtime_qualified':False,'production_registry_changed':False,'global_qualification_counts_changed':False,'declaration_denominator':2590,'derivative_denominator':688,'functionalization_denominator':17}
 save(a.output/'REPORT.json',report);print(json.dumps(report,sort_keys=True),flush=True);return int(error is not None)
if __name__=='__main__':raise SystemExit(main())
