"""Preserve pre-fork GC metadata sharing with the complete original SOURCE schedule."""
from pathlib import Path
import ast,hashlib,json,types
W=Path(__file__).resolve().parent;T=W.parent
OLD=Path('/tmp/heptatorch-source147-parent-lifetime-v12/working');OT=OLD.parent
H='/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1'
QUERY='  query_task=QTASK.QueryGroupTask(query_work,\n'
CORE='  core_task=CTASK.CoreGroupTask(core_work,'
IMPORT='import argparse,ast,concurrent.futures,copy,hashlib,json,os,resource,stat,sys,time,traceback,types,zlib\n'
HEADER='def main():\n global read\n'
OWN_CHECK=' need(gc.get_freeze_count()==0,"isolated SOURCE owns its previously empty GC permanent generation")\n'
FINAL_STATS='  R.update(finished_ns=time.time_ns(),elapsed_seconds=time.monotonic()-clock,cpu_nanoseconds=time.process_time_ns()-cpu,maxrss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,phases=phases)\n'
RESTORE='  gc.unfreeze()\n'
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def save(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 if p.exists():assert p.read_bytes()==b,str(p)
 else:p.write_bytes(b)
def once(s,a,b):
 assert s.count(a)==1,(a[:120],s.count(a));return s.replace(a,b)
def defs(b):
 s=b.decode()if isinstance(b,bytes)else b
 return {n.name:ast.get_source_segment(s,n)for n in ast.parse(s).body if isinstance(n,(ast.FunctionDef,ast.ClassDef))}
def main():
 old=(OLD/'prepared/MATERIALIZE_SOURCE147.v12.py').read_bytes();assert pin(old)==dict(bytes=208229,sha256='d15c2485c92b4cbf1a9be4c98fae010d8229c37284e813ecb40171ebaea65bd9')
 report=json.loads((OLD/'actual-source/COMPLETE_FAILED_RUN_READBACK.json').read_bytes());assert report['all_whole_pins_verified']and report['complete_files']==27 and report['full_SOURCE_admission']is None
 rows=[{k:r[k]for k in('path','bytes','sha256')}for r in report['files']];actual=H+'/r56-current110-source147-actual-v12';proposal=H+'/r56-current110-source147-proposal-v12'
 failure=[r for r in rows if r['path'].startswith(actual+'/')];memory=[r for r in rows if '/memory-lifetime/'in r['path']];partial=[r for r in rows if r not in failure+memory]
 controls=[dict(path=H+'/r56-current110-source147-controls-v12/'+p.name,**pin(p.read_bytes()))for p in sorted((OT/'derived-values/stage').iterdir())if p.is_file()]
 previous=dict(controls=controls,failure=failure,memory=memory,partial_children=partial,actual_directory=actual,actual_members=sorted(r['path'][len(actual)+1:]for r in failure),proposal_directory=proposal,missing_inner_reports=[proposal+'/REPORT.json',proposal+'/HANDOFF.json'],source_job='1a2cc17f3d2-13a23-46cb',unit_invocation='032cea1e88784d8091ba300bd7b05aef')
 assert len(controls)==27 and len(failure)==11 and len(memory)==2 and len(partial)==14
 save(W/'inputs/V12_COMPLETE_PREDECESSOR.json',enc(previous));save(W/'inputs/CURRENT_ENTITY_OBSERVATION_REPORT.json',(OLD/'inputs/CURRENT_ENTITY_OBSERVATION_REPORT.json').read_bytes())
 s=old.decode()
 for role in('controls','inputs','materialization','proposal','actual'):s=once(s,'r56-current110-source147-'+role+'-v12','r56-current110-source147-'+role+'-v13')
 s='V12_COMPLETE_PREDECESSOR='+repr(previous)+'\n'+s
 source_changes=[(IMPORT,IMPORT.replace('copy,hashlib','copy,gc,hashlib')),(QUERY,'  gc.freeze()\n'+QUERY),(CORE,'  gc.freeze()\n'+CORE),(HEADER,HEADER+OWN_CHECK),(FINAL_STATS,RESTORE+FINAL_STATS)]
 marker=' assignment("RUN_SOURCE_CURRENT.py","SOURCE_CURRENT",pin(stage["SOURCE_CURRENT.py"]))'
 added='\n'+''.join(' change("SOURCE_CURRENT.py",'+repr(a)+','+repr(b)+')\n'for a,b in source_changes)
 s=once(s,marker,added+marker)
 s=once(s,'"heptatorch-r56-current110-source147-full-source-v12"','"heptatorch-r56-current110-source147-full-source-v13"')
 marker='+V11_COMPLETE_PREDECESSOR["controls"]+V11_COMPLETE_PREDECESSOR["failure"]+V11_COMPLETE_PREDECESSOR["memory"]+V11_COMPLETE_PREDECESSOR["partial_children"]'
 s=once(s,marker,marker+'+V12_COMPLETE_PREDECESSOR["controls"]+V12_COMPLETE_PREDECESSOR["failure"]+V12_COMPLETE_PREDECESSOR["memory"]+V12_COMPLETE_PREDECESSOR["partial_children"]')
 marker=' values["metadata/INSTALL_SPEC.json"]=enc(spec)'
 s=once(s,marker,' spec["previous_source147_v12_failure"]=copy.deepcopy(V12_COMPLETE_PREDECESSOR)\n spec["closed_directories"][H+"/r56-current110-source147-controls-v12"]=sorted(stage)\n spec["closed_directories"][V12_COMPLETE_PREDECESSOR["actual_directory"]]=V12_COMPLETE_PREDECESSOR["actual_members"]\n'+marker)
 s=s.replace('retry_v12_complete_metadata_inverse','retry_v13_complete_metadata_inverse').replace('exact-parent-after-fork-lifetime-derivation.v12','exact-pre-fork-gc-sharing-derivation.v13')
 s=once(s,'previous_source147_v11=V11_COMPLETE_PREDECESSOR,','previous_source147_v11=V11_COMPLETE_PREDECESSOR,previous_source147_v12=V12_COMPLETE_PREDECESSOR,\n   gc_only_two_pre_fork_freezes_and_parent_final_restore=True,automatic_gc_and_original_schedule_unchanged=True,')
 start=s.index(' v11=spec["previous_source147_v11_failure"]');end=s.index('\ndef verify_current_entity_observation(',start)
 s=s[:end]+s[start:end].replace('v11','v12').replace('V11_COMPLETE_PREDECESSOR','V12_COMPLETE_PREDECESSOR')+s[end:]
 ast.parse(s);save(W/'prepared/MATERIALIZE_SOURCE147.v13.py',s.encode())
 q=json.loads((OLD/'prepared/MATERIALIZATION_REQUEST.v12.json').read_bytes());q['controller']=dict(path=H+'/r56-current110-source147-v13.MATERIALIZE.py',**pin(s.encode()))
 m=types.ModuleType('_prepare_v13_without_SOURCE_execution');m.__file__=q['controller']['path'];exec(compile(s,m.__file__,'exec'),m.__dict__)
 original={p.relative_to(OT/'original-values').as_posix():p.read_bytes()for p in(OT/'original-values').rglob('*')if p.is_file()};assert len(original)==88
 after,review=m.derive_source147_retry(original,q);q['retry_derivation']=pin(m.enc(review));q['spec']=pin(after['metadata/INSTALL_SPEC.json']);spec,preflight=m.preflight(after,q)
 for n,b in original.items():save(T/'original-values'/n,b)
 for n,b in after.items():save(T/'derived-values'/n,b)
 save(W/'prepared/DERIVATION.json',m.enc(review));save(W/'prepared/PREFLIGHT.json',m.enc(preflight));save(W/'prepared/MATERIALIZATION_REQUEST.v13.json',enc(q));save(W/'prepared/SOURCE_EXECUTION_ARGS.json',after['metadata/SOURCE_EXECUTION_ARGS.json'])
 launch=json.loads((OLD/'prepared/MATERIALIZATION_LAUNCH.json').read_bytes());launch['args']=['-I','-S','-B',q['controller']['path'],'--request',H+'/r56-current110-source147-v13.REQUEST.json','--request-sha256',pin(enc(q))['sha256']];launch['idempotency_key']='heptatorch-r56-current110-source147-materialize-fork-gc-sharing-v13';save(W/'prepared/MATERIALIZATION_LAUNCH.json',enc(launch))
 prior=(OT/'derived-values/stage/SOURCE_CURRENT.py').read_bytes();current=after['stage/SOURCE_CURRENT.py'];a,b=defs(prior),defs(current);assert a.keys()==b.keys()
 main_inverse=b['main']
 for anchor in [QUERY,CORE]:main_inverse=once(main_inverse,'  gc.freeze()\n'+anchor,anchor)
 main_inverse=once(once(main_inverse,OWN_CHECK,''),RESTORE,'');assert main_inverse==a['main']
 assert {k:v for k,v in a.items()if k not in('main','bind_ai_io')}=={k:v for k,v in b.items()if k not in('main','bind_ai_io')}
 assert any(x.name=='gc'for n in ast.parse(current).body if isinstance(n,ast.Import)for x in n.names)
 source=current.decode();main_node=next(n for n in ast.parse(source).body if isinstance(n,ast.FunctionDef)and n.name=='main');body=next(n for n in main_node.body if isinstance(n,ast.Try)).body;freezes=[]
 for i,n in enumerate(body):
  if isinstance(n,ast.Expr)and isinstance(n.value,ast.Call)and isinstance(n.value.func,ast.Attribute)and isinstance(n.value.func.value,ast.Name)and n.value.func.value.id=='gc':
   assert n.value.func.attr=='freeze'and not n.value.args and not n.value.keywords;next_node=body[i+1];assert isinstance(next_node,ast.Assign)and len(next_node.targets)==1 and isinstance(next_node.targets[0],ast.Name);freezes.append(dict(statement=ast.get_source_segment(source,n),immediately_before=next_node.targets[0].id))
 assert freezes==[dict(statement='gc.freeze()',immediately_before='query_task'),dict(statement='gc.freeze()',immediately_before='core_task')]
 protocol={}
 for name in ['CORE_GROUP_TASK_CURRENT.py','PAGE_CURSOR_QUERY_GROUP_TASK.py','CURRENT_TARGET_INTEGRATION.py','AI_SOURCE_IO.py']:
  old_program=(OT/'derived-values/stage'/name).read_bytes();new_program=after['stage/'+name];assert defs(old_program)==defs(new_program);protocol[name]=dict(before=pin(old_program),after=pin(new_program),all_function_and_class_bodies_byte_identical=True)
 inverse=dict(schema='heptatorch.source147.pre-fork-gc-whole-source-inverse.v1',main_before=dict(pin(a['main'].encode()),whole_utf8=a['main']),main_after=dict(pin(b['main'].encode()),whole_utf8=b['main']),original_wrapper=dict(pin(a['run_explicit_ai_source'].encode()),whole_utf8=a['run_explicit_ai_source']),original_wrapper_byte_identical=True,exact_main_added_statement='  gc.freeze()\n',main_anchors=[QUERY,CORE],ownership_precondition=OWN_CHECK,cleanup_restore=RESTORE,import_edit=dict(before=IMPORT,after=IMPORT.replace('copy,hashlib','copy,gc,hashlib')),complete_forward_reverse=True,automatic_gc_never_disabled=True,all_six_original_memory_calls_unchanged=True,original_parent_child_schedule_unchanged=True,unmodified_protocols=protocol,full_SOURCE_admission=None)
 save(W/'WHOLE_PRE_FORK_GC_INVERSE.json',enc(inverse))
 save(W/'MATERIALIZER_V12_TO_V13_WHOLE_ENDPOINTS.json',enc(dict(before=dict(pin(old),whole_utf8=old.decode()),after=dict(pin(s.encode()),whole_utf8=s),full_SOURCE_admission=None)))
 save(W/'GC_FORK_SHARING_DESIGN.json',enc(dict(schema='heptatorch.source147.pre-fork-gc-sharing-design.v1',primary_source='https://docs.python.org/3.13/library/gc.html#gc.freeze',hypothesis_only='Avoid cycle-collector metadata writes to long-lived inherited objects; no claim that reference-count writes or the actual 2 GiB peak are already fixed.',two_actual_fork_sites=freezes,no_object_serialization_or_projection_change=True,automatic_gc_remains_enabled_for_new_objects=True,no_gc_threshold_change=True,all_models_and_gates_unchanged=True,parent_unfreezes_after_original_child_cleanup=True,original_wrapper_and_function_whitelist_unchanged=True,preexisting_external_permanent_generation_rejected=True,original_resources=dict(inner_seconds=180,outer_seconds=420,memory_bytes=2147483648),full_SOURCE_admission=None)))
 for name in ['TEST_CHILD_PREPARED_LIFETIME.py','TEST_PARENT_PREPARED_LIFETIME.py','TEST_QUERY_CORE_SCHEDULE.py','WHOLE_PARENT_PREPARED_LIFETIME_INVERSE.json','WHOLE_CHILD_PREPARED_LIFETIME_INVERSE.json','WHOLE_QUERY_SCHEDULING_MOVEMENT.json','COMPLETE_PREPARED_FIELD_DEPENDENCY_AUDIT.json']:
  save(W/name,(OLD/name).read_bytes())
 test=(OLD/'TEST_RETRY_V12.py').read_text().replace('heptatorch-source147-parent-lifetime-v12','heptatorch-source147-fork-gc-sharing-v13').replace('MATERIALIZE_SOURCE147.v12','MATERIALIZE_SOURCE147.v13').replace('MATERIALIZATION_REQUEST.v12','MATERIALIZATION_REQUEST.v13').replace('checks.v12','checks.v13');save(W/'TEST_RETRY_V13.py',test.encode())
 life=(OLD/'TEST_QUERY_CONTEXT_LIFETIME.py').read_text();anchor=' current_main=ast.get_source_segment(source.decode(),fn)\n'
 extra=''' gc_lifetime=json.loads((ROOT/'WHOLE_PRE_FORK_GC_INVERSE.json').read_bytes())
 assert current_main==gc_lifetime['main_after']['whole_utf8'] and pin(current_main.encode())=={k:gc_lifetime['main_after'][k]for k in ['bytes','sha256']}
 for anchor in gc_lifetime['main_anchors']:
  statement=gc_lifetime['exact_main_added_statement']+anchor;assert current_main.count(statement)==1;current_main=current_main.replace(statement,anchor)
 for statement in [gc_lifetime['ownership_precondition'],gc_lifetime['cleanup_restore']]:
  assert current_main.count(statement)==1;current_main=current_main.replace(statement,'')
 assert current_main==gc_lifetime['main_before']['whole_utf8'] and pin(current_main.encode())=={k:gc_lifetime['main_before'][k]for k in ['bytes','sha256']}
 checks.append(dict(name='whole_pre_fork_gc_inverse_before_all_original_lifetime_and_schedule_inverses',pass_=True))
'''
 changed=once(life,anchor,anchor+extra);save(W/'TEST_QUERY_CONTEXT_LIFETIME.py',changed.encode());assert changed.replace(extra,'')==life
 save(W/'LIFETIME_TEST_WHOLE_INVERSE.json',enc(dict(before=dict(pin(life.encode()),whole_utf8=life),after=dict(pin(changed.encode()),whole_utf8=changed),exact_added_block=extra,complete_forward_reverse=True)))
 assert len(spec['fixed_inputs'])==2510 and len(spec['closed_directories'])==52
 print(json.dumps(dict(status='PASS_V13_FULL_PREFLIGHT_AND_EXACT_GC_SOURCE_INVERSIONS',controller=pin(s.encode()),request=pin(enc(q)),source=pin(current),fixed_inputs=len(spec['fixed_inputs']),closed_directories=len(spec['closed_directories']),original27_stage_members=True,full_SOURCE_admission=None)))
if __name__=='__main__':main()
