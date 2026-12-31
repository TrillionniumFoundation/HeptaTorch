"""Release parent-only redundant construction roots after the real Core fork."""
from pathlib import Path
import ast,hashlib,json,types
W=Path(__file__).resolve().parent;T=W.parent
OLD=Path('/tmp/heptatorch-source147-core-lifetime-v11/working');OT=OLD.parent
H='/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1'
PROJECTION='  prepared=dict(endpoint=prepared["endpoint"],legacy=prepared["legacy"],physical_context=prepared["physical_context"],q=prepared["q"],fixed=dict(e09_index=prepared["fixed"]["e09_index"]))\n'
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
 old=(OLD/'prepared/MATERIALIZE_SOURCE147.v11.py').read_bytes();assert pin(old)==dict(bytes=189492,sha256='29f531fbcf2b783e75fec605aa8f521e1428e92124681153dd59581ba9b1eb10')
 report=json.loads((OLD/'actual-source/COMPLETE_FAILED_RUN_READBACK.json').read_bytes());assert report['all_whole_pins_verified']and report['complete_files']==27 and report['full_SOURCE_admission']is None
 rows=[{k:r[k]for k in('path','bytes','sha256')}for r in report['files']];actual=H+'/r56-current110-source147-actual-v11';proposal=H+'/r56-current110-source147-proposal-v11'
 failure=[r for r in rows if r['path'].startswith(actual+'/')];memory=[r for r in rows if '/memory-lifetime/'in r['path']];partial=[r for r in rows if r not in failure+memory]
 controls=[dict(path=H+'/r56-current110-source147-controls-v11/'+p.name,**pin(p.read_bytes()))for p in sorted((OT/'derived-values/stage').iterdir())if p.is_file()]
 previous=dict(controls=controls,failure=failure,memory=memory,partial_children=partial,actual_directory=actual,actual_members=sorted(r['path'][len(actual)+1:]for r in failure),proposal_directory=proposal,missing_inner_reports=[proposal+'/REPORT.json',proposal+'/HANDOFF.json'],source_job='1a2cbfe4bd0-13a23-43c9',unit_invocation='2a9bda2f71a348a2a2939af82fa4812d')
 assert len(controls)==27 and len(failure)==11 and len(memory)==2 and len(partial)==14
 save(W/'inputs/V11_COMPLETE_PREDECESSOR.json',enc(previous));save(W/'inputs/CURRENT_ENTITY_OBSERVATION_REPORT.json',(OLD/'inputs/CURRENT_ENTITY_OBSERVATION_REPORT.json').read_bytes())
 s=old.decode()
 for role in('controls','inputs','materialization','proposal','actual'):s=once(s,'r56-current110-source147-'+role+'-v11','r56-current110-source147-'+role+'-v12')
 s='V11_COMPLETE_PREDECESSOR='+repr(previous)+'\n'+s
 marker=' assignment("RUN_SOURCE_CURRENT.py","SOURCE_CURRENT",pin(stage["SOURCE_CURRENT.py"]))';phase='  phase="original64_14_SSA_CFG_current110"\n'
 s=once(s,marker,'\n change("SOURCE_CURRENT.py",'+repr(phase)+','+repr(PROJECTION+phase)+')\n'+marker)
 s=once(s,'"heptatorch-r56-current110-source147-full-source-v11"','"heptatorch-r56-current110-source147-full-source-v12"')
 marker='+V10_COMPLETE_PREDECESSOR["controls"]+V10_COMPLETE_PREDECESSOR["failure"]+V10_COMPLETE_PREDECESSOR["memory"]+V10_COMPLETE_PREDECESSOR["partial_children"]'
 s=once(s,marker,marker+'+V11_COMPLETE_PREDECESSOR["controls"]+V11_COMPLETE_PREDECESSOR["failure"]+V11_COMPLETE_PREDECESSOR["memory"]+V11_COMPLETE_PREDECESSOR["partial_children"]')
 marker=' values["metadata/INSTALL_SPEC.json"]=enc(spec)';s=once(s,marker,' spec["previous_source147_v11_failure"]=copy.deepcopy(V11_COMPLETE_PREDECESSOR)\n spec["closed_directories"][H+"/r56-current110-source147-controls-v11"]=sorted(stage)\n spec["closed_directories"][V11_COMPLETE_PREDECESSOR["actual_directory"]]=V11_COMPLETE_PREDECESSOR["actual_members"]\n'+marker)
 s=s.replace('retry_v11_complete_metadata_inverse','retry_v12_complete_metadata_inverse').replace('exact-child-only-construction-lifetime-derivation.v11','exact-parent-after-fork-lifetime-derivation.v12')
 s=once(s,'previous_source147_v10=V10_COMPLETE_PREDECESSOR,','previous_source147_v10=V10_COMPLETE_PREDECESSOR,previous_source147_v11=V11_COMPLETE_PREDECESSOR,\n   parent_after_actual_fork_keeps_all_physical_gate_fields=True,only_parent_unused_construction_roots_released_before_gate=True,')
 start=s.index(' v10=spec["previous_source147_v10_failure"]');end=s.index('\ndef verify_current_entity_observation(',start);old_check=s[start:end]
 new_check=old_check.replace('v10','v11').replace('V10_COMPLETE_PREDECESSOR','V11_COMPLETE_PREDECESSOR')
 new_check+='''
 core=parse(records[proposal+"/core-group-child/ACTUAL.json"])
 need(core["status"]=="FAIL_CORE_PREPARATION_OR_ORIGINAL_MODELS"and core["exit_code"]==1 and core["barrier_calls"]==0 and core["model_gate_authorized"]is False and core["error"]["type"]=="ParentCancelled","actual v11 partial Core original construction retained without model admission")
'''
 s=s[:end]+new_check+s[end:];ast.parse(s);save(W/'prepared/MATERIALIZE_SOURCE147.v12.py',s.encode())
 q=json.loads((OLD/'prepared/MATERIALIZATION_REQUEST.v11.json').read_bytes());q['controller']=dict(path=H+'/r56-current110-source147-v12.MATERIALIZE.py',**pin(s.encode()))
 m=types.ModuleType('_prepare_v12_without_SOURCE_execution');m.__file__=q['controller']['path'];exec(compile(s,m.__file__,'exec'),m.__dict__)
 original={p.relative_to(OT/'original-values').as_posix():p.read_bytes()for p in(OT/'original-values').rglob('*')if p.is_file()};assert len(original)==88
 after,review=m.derive_source147_retry(original,q);q['retry_derivation']=pin(m.enc(review));q['spec']=pin(after['metadata/INSTALL_SPEC.json']);spec,preflight=m.preflight(after,q)
 for n,b in original.items():save(T/'original-values'/n,b)
 for n,b in after.items():save(T/'derived-values'/n,b)
 save(W/'prepared/DERIVATION.json',m.enc(review));save(W/'prepared/PREFLIGHT.json',m.enc(preflight));save(W/'prepared/MATERIALIZATION_REQUEST.v12.json',enc(q));save(W/'prepared/SOURCE_EXECUTION_ARGS.json',after['metadata/SOURCE_EXECUTION_ARGS.json'])
 launch=json.loads((OLD/'prepared/MATERIALIZATION_LAUNCH.json').read_bytes());launch['args']=['-I','-S','-B',q['controller']['path'],'--request',H+'/r56-current110-source147-v12.REQUEST.json','--request-sha256',pin(enc(q))['sha256']];launch['idempotency_key']='heptatorch-r56-current110-source147-materialize-parent-lifetime-v12';save(W/'prepared/MATERIALIZATION_LAUNCH.json',enc(launch))
 a=defs((OT/'derived-values/stage/SOURCE_CURRENT.py').read_bytes())['main'];b=defs(after['stage/SOURCE_CURRENT.py'])['main'];assert once(b,PROJECTION,'')==a
 save(W/'WHOLE_PARENT_PREPARED_LIFETIME_INVERSE.json',enc(dict(schema='heptatorch.source147.parent-after-fork-lifetime-whole-inverse.v1',before=dict(pin(a.encode()),whole_utf8=a),after=dict(pin(b.encode()),whole_utf8=b),exact_added_statement=PROJECTION,complete_forward_reverse=True,all_original_six_memory_calls_unchanged=True,all_child_statements_byte_identical=True,all_parent_physical_gate_statements_unchanged=True)))
 source=after['stage/SOURCE_CURRENT.py'].decode();main=next(n for n in ast.parse(source).body if isinstance(n,ast.FunctionDef)and n.name=='main');body=next(n for n in main.body if isinstance(n,ast.Try)).body
 fork_index=next(i for i,n in enumerate(body)if isinstance(n,ast.Assign)and any(isinstance(t,ast.Name)and t.id=='core_task'for t in n.targets))
 projection=body[fork_index+1];assert ast.get_source_segment(source,projection)==PROJECTION.strip()
 tail=ast.Module(body=body[fork_index+2:],type_ignores=[]);parents={c:p for p in ast.walk(tail)for c in ast.iter_child_nodes(p)};keys=set();forward=[]
 for n in ast.walk(tail):
  if not isinstance(n,ast.Name)or n.id!='prepared'or not isinstance(n.ctx,ast.Load):continue
  p=parents[n]
  if isinstance(p,ast.Subscript)and p.value is n and isinstance(p.slice,ast.Constant)and type(p.slice.value)is str:
   keys.add(p.slice.value)
   if p.slice.value=='fixed':
    outer=parents[p];assert isinstance(outer,ast.Subscript)and outer.value is p and isinstance(outer.slice,ast.Constant)and outer.slice.value=='e09_index'
  else:
   assert isinstance(p,ast.Call)and isinstance(p.func,ast.Attribute)and isinstance(p.func.value,ast.Name)and p.func.value.id=='CT'and p.func.attr=='run_physical_gate'and p.args[0]is n
   forward.append('run_physical_gate')
 assert keys=={'endpoint','fixed'}and forward==['run_physical_gate']
 helper=after['stage/CURRENT_TARGET_INTEGRATION.py'].decode();ds={n.name:n for n in ast.parse(helper).body if isinstance(n,ast.FunctionDef)};gate=ds['run_physical_gate'];parent={c:p for p in ast.walk(gate)for c in ast.iter_child_nodes(p)};gatekeys=set()
 for n in ast.walk(gate):
  if isinstance(n,ast.Name)and n.id=='prepared'and isinstance(n.ctx,ast.Load):
   p=parent[n];assert isinstance(p,ast.Subscript)and p.value is n and isinstance(p.slice,ast.Constant)and type(p.slice.value)is str;gatekeys.add(p.slice.value)
 assert gatekeys=={'endpoint','legacy','physical_context','q'}
 protocols={}
 for name in('CORE_GROUP_TASK_CURRENT.py','PAGE_CURSOR_QUERY_GROUP_TASK.py','CURRENT_TARGET_INTEGRATION.py','AI_SOURCE_IO.py'):
  prior=(OT/'derived-values/stage'/name).read_bytes();now=after['stage/'+name];assert defs(prior)==defs(now);protocols[name]=dict(before=pin(prior),after=pin(now),all_function_and_class_bodies_byte_identical=True)
 save(W/'COMPLETE_PARENT_FIELD_DEPENDENCY_AUDIT.json',enc(dict(schema='heptatorch.source147.complete-parent-after-fork-prepared-dependency.v1',all_parent_after_fork_prepared_loads_audited=True,whole_prepared_forwarding=forward,parent_direct_fields=sorted(keys),parent_fixed_only_e09_index=True,physical_gate_fields=sorted(gatekeys),physical_gate_function=dict(pin(ast.get_source_segment(helper,gate).encode()),whole_utf8=ast.get_source_segment(helper,gate)),nested_gate_fields_kept_by_identity=True,unchanged_protocols=protocols,instantaneous_refcount_COW_peak_still_requires_actual_2GiB_run=True,full_SOURCE_admission=None)))
 save(W/'MATERIALIZER_V11_TO_V12_WHOLE_ENDPOINTS.json',enc(dict(before=dict(pin(old),whole_utf8=old.decode()),after=dict(pin(s.encode()),whole_utf8=s),full_SOURCE_admission=None)))
 for name in('TEST_CHILD_PREPARED_LIFETIME.py','TEST_QUERY_CORE_SCHEDULE.py','WHOLE_CHILD_PREPARED_LIFETIME_INVERSE.json','WHOLE_QUERY_SCHEDULING_MOVEMENT.json','COMPLETE_PREPARED_FIELD_DEPENDENCY_AUDIT.json'):save(W/name,(OLD/name).read_bytes())
 test=(OLD/'TEST_RETRY_V11.py').read_text().replace('heptatorch-source147-core-lifetime-v11','heptatorch-source147-parent-lifetime-v12').replace('MATERIALIZE_SOURCE147.v11','MATERIALIZE_SOURCE147.v12').replace('MATERIALIZATION_REQUEST.v11','MATERIALIZATION_REQUEST.v12').replace('checks.v11','checks.v12');save(W/'TEST_RETRY_V12.py',test.encode())
 life=(OLD/'TEST_QUERY_CONTEXT_LIFETIME.py').read_text();anchor=' current_main=ast.get_source_segment(source.decode(),fn)\n'
 extra=''' parent_lifetime=json.loads((ROOT/'WHOLE_PARENT_PREPARED_LIFETIME_INVERSE.json').read_bytes())
 assert current_main==parent_lifetime['after']['whole_utf8'] and pin(current_main.encode())=={k:parent_lifetime['after'][k]for k in ['bytes','sha256']}
 statement=parent_lifetime['exact_added_statement'];assert current_main.count(statement)==1;current_main=current_main.replace(statement,'')
 assert current_main==parent_lifetime['before']['whole_utf8'] and pin(current_main.encode())=={k:parent_lifetime['before'][k]for k in ['bytes','sha256']}
 checks.append(dict(name='whole_parent_after_fork_lifetime_inverse_before_all_prior_inverses',pass_=True))
'''
 changed=once(life,anchor,anchor+extra);save(W/'TEST_QUERY_CONTEXT_LIFETIME.py',changed.encode());assert changed.replace(extra,'')==life
 save(W/'LIFETIME_TEST_WHOLE_INVERSE.json',enc(dict(before=dict(pin(life.encode()),whole_utf8=life),after=dict(pin(changed.encode()),whole_utf8=changed),exact_added_block=extra,complete_forward_reverse=True)))
 print(json.dumps(dict(status='PASS_V12_FULL_PREFLIGHT_AND_COMPLETE_PARENT_DEPENDENCY',controller=pin(s.encode()),request=pin(enc(q)),fixed_inputs=len(spec['fixed_inputs']),closed_directories=len(spec['closed_directories']),original27_stage_members=True,full_SOURCE_admission=None)))
if __name__=='__main__':main()
