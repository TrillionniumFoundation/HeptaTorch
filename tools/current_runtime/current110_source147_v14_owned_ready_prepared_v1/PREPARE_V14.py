"""Wait for the same owned Core preparation before the unchanged parent gate."""
from pathlib import Path
import ast,base64,hashlib,json,types,zlib
W=Path(__file__).resolve().parent;T=W.parent
OLD=Path('/tmp/heptatorch-source147-v13-live-recovery/working');OT=OLD.parent
FAILED=Path('/tmp/heptatorch-source147-v13-actual-source')
H='/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1'
WAIT='''  phase="owned Core preparation before parent physical gate"
  need(core_task.parent_pid==os.getpid()and type(core_task.pid)is int and core_task.pid>0 and not core_task.collected and not core_task.authorized and not core_task.closed_write,"wait only for the same owned uncollected unauthorized Core child")
  while not(core_task.root/"READY.json").is_file():
   ready_exit=os.waitid(os.P_PID,core_task.pid,os.WEXITED|os.WNOHANG|os.WNOWAIT)
   need(ready_exit is None,"owned Core exited before preparation readiness; original cleanup must collect it")
   time.sleep(0.005)
'''
ANCHOR='  phase="original64_14_SSA_CFG_current110"\n'
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def save(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 if p.exists():assert p.read_bytes()==b,str(p)
 else:p.write_bytes(b)
def once(s,a,b):
 assert s.count(a)==1,(a[:100],s.count(a));return s.replace(a,b)
def defs(raw):
 s=raw.decode()if isinstance(raw,bytes)else raw
 return {n.name:ast.get_source_segment(s,n)for n in ast.parse(s).body if isinstance(n,(ast.FunctionDef,ast.ClassDef))}
def main():
 old=(OLD/'prepared/MATERIALIZE_SOURCE147.v13.py').read_bytes()
 assert pin(old)==dict(bytes=227801,sha256='371b83dff8a421472d441b95dac1d926c807d8bc69b06566c9746cc9c7f23c35')
 report=json.loads((FAILED/'actual-source/COMPLETE_FAILED_RUN_READBACK.json').read_bytes())
 assert report['all_whole_pins_verified']and report['complete_files']==27 and report['full_SOURCE_admission']is None
 rows=[{k:r[k]for k in('path','bytes','sha256')}for r in report['files']]
 actual=H+'/r56-current110-source147-actual-v13';proposal=H+'/r56-current110-source147-proposal-v13'
 failure=[r for r in rows if r['path'].startswith(actual+'/')]
 memory=[r for r in rows if '/memory-lifetime/'in r['path']]
 partial=[r for r in rows if r not in failure+memory]
 controls=[dict(path=H+'/r56-current110-source147-controls-v13/'+p.name,**pin(p.read_bytes()))for p in sorted((OT/'derived-values/stage').iterdir())if p.is_file()]
 previous=dict(controls=controls,failure=failure,memory=memory,partial_children=partial,actual_directory=actual,
  actual_members=sorted(r['path'][len(actual)+1:]for r in failure),proposal_directory=proposal,
  missing_inner_reports=[proposal+'/REPORT.json',proposal+'/HANDOFF.json'],
  source_job='1a2cc87c8d3-13a23-4e20',unit_invocation='dc43ad79a575497ea53349cbd889239c')
 assert len(controls)==27 and len(failure)==11 and len(memory)==2 and len(partial)==14
 save(W/'inputs/V13_COMPLETE_PREDECESSOR.json',enc(previous))
 source_entity=Path('/workspace/heptatorch-source147-entity-repair-v5/actual-entity-observation/REPORT.json.zlib').read_bytes()
 z=zlib.decompressobj();entity=z.decompress(source_entity,2376843)
 assert z.eof and not z.unused_data and not z.unconsumed_tail and pin(entity)==dict(bytes=2376842,sha256='581ca7c75d73324990d38610c16a56ad1d96eba6b49c2e30c00d011e8c156539')
 save(W/'inputs/CURRENT_ENTITY_OBSERVATION_REPORT.json',entity)
 s=old.decode()
 for role in('controls','inputs','materialization','proposal','actual'):
  s=once(s,'r56-current110-source147-'+role+'-v13','r56-current110-source147-'+role+'-v14')
 s='V13_COMPLETE_PREDECESSOR='+repr(previous)+'\n'+s
 marker=' assignment("RUN_SOURCE_CURRENT.py","SOURCE_CURRENT",pin(stage["SOURCE_CURRENT.py"]))'
 s=once(s,marker,' change("SOURCE_CURRENT.py",'+repr(ANCHOR)+','+repr(WAIT+ANCHOR)+')\n'+marker)
 s=once(s,'"heptatorch-r56-current110-source147-full-source-v13"','"heptatorch-r56-current110-source147-full-source-v14"')
 marker='+V12_COMPLETE_PREDECESSOR["controls"]+V12_COMPLETE_PREDECESSOR["failure"]+V12_COMPLETE_PREDECESSOR["memory"]+V12_COMPLETE_PREDECESSOR["partial_children"]'
 s=once(s,marker,marker+'+V13_COMPLETE_PREDECESSOR["controls"]+V13_COMPLETE_PREDECESSOR["failure"]+V13_COMPLETE_PREDECESSOR["memory"]+V13_COMPLETE_PREDECESSOR["partial_children"]')
 marker=' values["metadata/INSTALL_SPEC.json"]=enc(spec)'
 s=once(s,marker,' spec["previous_source147_v13_failure"]=copy.deepcopy(V13_COMPLETE_PREDECESSOR)\n spec["closed_directories"][H+"/r56-current110-source147-controls-v13"]=sorted(stage)\n spec["closed_directories"][V13_COMPLETE_PREDECESSOR["actual_directory"]]=V13_COMPLETE_PREDECESSOR["actual_members"]\n'+marker)
 s=s.replace('retry_v13_complete_metadata_inverse','retry_v14_complete_metadata_inverse').replace('exact-pre-fork-gc-sharing-derivation.v13','exact-owned-Core-ready-wait-derivation.v14')
 s=once(s,'previous_source147_v12=V12_COMPLETE_PREDECESSOR,','previous_source147_v12=V12_COMPLETE_PREDECESSOR,previous_source147_v13=V13_COMPLETE_PREDECESSOR,\n   same_owned_Core_READY_wait_before_original_parent_gate=True,readiness_confers_no_gate_or_model_authority=True,')
 s=once(s,'automatic_gc_and_original_schedule_unchanged=True','automatic_gc_and_each_process_original_call_order_unchanged=True')
 start=s.index(' v12=spec["previous_source147_v12_failure"]');end=s.index('\ndef verify_current_entity_observation(',start)
 s=s[:end]+s[start:end].replace('v12','v13').replace('V12_COMPLETE_PREDECESSOR','V13_COMPLETE_PREDECESSOR')+s[end:]
 ast.parse(s);save(W/'prepared/MATERIALIZE_SOURCE147.v14.py',s.encode())
 q=json.loads((OLD/'prepared/MATERIALIZATION_REQUEST.v13.json').read_bytes())
 q['controller']=dict(path=H+'/r56-current110-source147-v14.MATERIALIZE.py',**pin(s.encode()))
 m=types.ModuleType('_prepare_v14_without_SOURCE_execution');m.__file__=q['controller']['path'];exec(compile(s,m.__file__,'exec'),m.__dict__)
 parts=[];offset=0
 for i,row in enumerate(q['bundle_parts']):
  e=json.loads((OT/'original-envelopes'/('BUNDLE.part%03d.json'%i)).read_bytes());b=base64.b64decode(e['data_base64'],validate=True)
  assert e['part']==i and e['offset']==offset and e['source']==row and pin(b)=={k:row[k]for k in('bytes','sha256')}
  parts.append(b);offset+=len(b)
 original=m.decode_bundle(parts,q);assert len(original)==88
 after,review=m.derive_source147_retry(original,q);q['retry_derivation']=pin(m.enc(review));q['spec']=pin(after['metadata/INSTALL_SPEC.json']);spec,preflight=m.preflight(after,q)
 for n,b in original.items():save(T/'original-values'/n,b)
 for n,b in after.items():save(T/'derived-values'/n,b)
 save(W/'prepared/DERIVATION.json',m.enc(review));save(W/'prepared/PREFLIGHT.json',m.enc(preflight))
 save(W/'prepared/MATERIALIZATION_REQUEST.v14.json',enc(q));save(W/'prepared/SOURCE_EXECUTION_ARGS.json',after['metadata/SOURCE_EXECUTION_ARGS.json'])
 launch=json.loads((OLD/'prepared/MATERIALIZATION_LAUNCH.json').read_bytes())
 launch['args']=['-I','-S','-B',q['controller']['path'],'--request',H+'/r56-current110-source147-v14.REQUEST.json','--request-sha256',pin(enc(q))['sha256']]
 launch['idempotency_key']='heptatorch-r56-current110-source147-materialize-owned-ready-wait-v14'
 save(W/'prepared/MATERIALIZATION_LAUNCH.json',enc(launch))
 prior=(OT/'derived-values/stage/SOURCE_CURRENT.py').read_bytes();current=after['stage/SOURCE_CURRENT.py']
 a,b=defs(prior),defs(current);assert a.keys()==b.keys()and once(b['main'],WAIT,'')==a['main']
 assert {k:v for k,v in a.items()if k not in('main','bind_ai_io')}=={k:v for k,v in b.items()if k not in('main','bind_ai_io')}
 oldtree,newtree=ast.parse(a['main']),ast.parse(b['main'])
 def memory(t):return [ast.dump(n,include_attributes=False)for n in ast.walk(t)if isinstance(n,ast.Call)and isinstance(n.func,ast.Name)and n.func.id=='memory_mark']
 assert memory(oldtree)==memory(newtree)and len(memory(newtree))==6
 protocols={}
 for name in ['CORE_GROUP_TASK_CURRENT.py','PAGE_CURSOR_QUERY_GROUP_TASK.py','CURRENT_TARGET_INTEGRATION.py','AI_SOURCE_IO.py','FULL_SEMANTIC_CORE_CURRENT.py']:
  left=(OT/'derived-values/stage'/name).read_bytes();right=after['stage/'+name]
  assert defs(left)==defs(right);protocols[name]=dict(before=pin(left),after=pin(right),all_function_and_class_bodies_byte_identical=True)
 inverse=dict(schema='heptatorch.source147.owned-Core-ready-wait-whole-source-inverse.v1',
  before=dict(pin(a['main'].encode()),whole_utf8=a['main']),after=dict(pin(b['main'].encode()),whole_utf8=b['main']),
  exact_added_block=WAIT,anchor=ANCHOR,complete_forward_reverse=True,all_original_parent_and_child_statements_retained_in_relative_order=True,
  original_single_gate_pipe_unchanged=True,all_six_original_memory_calls_unchanged=True,no_new_input_or_output_file_reads=True,
  no_new_timer_signal_handler_exception_handler_or_child_reaping=True,unmodified_protocols=protocols,full_SOURCE_admission=None)
 save(W/'WHOLE_OWNED_READY_WAIT_INVERSE.json',enc(inverse))
 save(W/'MATERIALIZER_V13_TO_V14_WHOLE_ENDPOINTS.json',enc(dict(before=dict(pin(old),whole_utf8=old.decode()),after=dict(pin(s.encode()),whole_utf8=s),complete_forward_reverse=True,full_SOURCE_admission=None)))
 names=['TEST_CHILD_PREPARED_LIFETIME.py','TEST_PARENT_PREPARED_LIFETIME.py','TEST_QUERY_CORE_SCHEDULE.py','TEST_PRE_FORK_GC_SHARING.py',
  'WHOLE_PARENT_PREPARED_LIFETIME_INVERSE.json','WHOLE_CHILD_PREPARED_LIFETIME_INVERSE.json','WHOLE_QUERY_SCHEDULING_MOVEMENT.json',
  'WHOLE_PRE_FORK_GC_INVERSE.json','COMPLETE_PREPARED_FIELD_DEPENDENCY_AUDIT.json']
 for name in names:save(W/name,(OLD/name).read_bytes())
 for name in ['H_START.raw.json','H_STATUS.raw.json','H_STREAMS.raw.json','LAUNCH.json']:save(W/'gc-startup'/name,(OLD/'gc-startup'/name).read_bytes())
 test=(OLD/'TEST_RETRY_V13.py').read_text().replace('heptatorch-source147-fork-gc-sharing-v13','heptatorch-source147-owned-ready-v14').replace('MATERIALIZE_SOURCE147.v13','MATERIALIZE_SOURCE147.v14').replace('MATERIALIZATION_REQUEST.v13','MATERIALIZATION_REQUEST.v14').replace('checks.v13','checks.v14')
 save(W/'TEST_RETRY_V14.py',test.encode())
 life=(OLD/'TEST_QUERY_CONTEXT_LIFETIME.py').read_text();marker=' current_main=ast.get_source_segment(source.decode(),fn)\n'
 extra=''' readiness=json.loads((ROOT/'WHOLE_OWNED_READY_WAIT_INVERSE.json').read_bytes())
 assert current_main==readiness['after']['whole_utf8'] and pin(current_main.encode())=={k:readiness['after'][k]for k in ['bytes','sha256']}
 statement=readiness['exact_added_block'];assert current_main.count(statement)==1;current_main=current_main.replace(statement,'')
 assert current_main==readiness['before']['whole_utf8'] and pin(current_main.encode())=={k:readiness['before'][k]for k in ['bytes','sha256']}
 checks.append(dict(name='whole_owned_readiness_wait_inverse_before_all_original_GC_lifetime_and_schedule_inverses',pass_=True))
'''
 changed=once(life,marker,marker+extra);save(W/'TEST_QUERY_CONTEXT_LIFETIME.py',changed.encode());assert changed.replace(extra,'')==life
 save(W/'LIFETIME_TEST_V13_TO_V14_WHOLE_INVERSE.json',enc(dict(before=dict(pin(life.encode()),whole_utf8=life),after=dict(pin(changed.encode()),whole_utf8=changed),exact_added_block=extra,complete_forward_reverse=True)))
 assert len(spec['fixed_inputs'])==2564 and len(spec['closed_directories'])==54
 print(json.dumps(dict(status='PASS_V14_COMPLETE_PREFLIGHT_AND_EXACT_OWNED_READY_WAIT_INVERSE',controller=pin(s.encode()),request=pin(enc(q)),source=pin(current),fixed_inputs=len(spec['fixed_inputs']),closed_directories=len(spec['closed_directories']),original27_stage_members=True,full_SOURCE_admission=None)))
if __name__=='__main__':main()
