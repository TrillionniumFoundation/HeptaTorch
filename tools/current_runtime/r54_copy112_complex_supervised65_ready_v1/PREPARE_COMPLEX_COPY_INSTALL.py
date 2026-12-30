"""Derive the original-budget create-only installer for the fifth source."""
import ast,base64,hashlib,json,runpy,zlib
from pathlib import Path
W=Path(__file__).resolve().parent
P=W.parents[1]/'precision-copy112-supervised65-v1'
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def function_texts(b):
 lines=b.splitlines(keepends=True)
 return{n.name:b''.join(lines[n.lineno-1:n.end_lineno])for n in ast.parse(b).body if isinstance(n,ast.FunctionDef)}
def save(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 if p.exists():assert p.read_bytes()==b
 else:
  with p.open('xb')as f:f.write(b)
def main():
 F=runpy.run_path(str(W/'PREPARE_COMPLEX_COPY_ORIGINAL65.py'))
 assets={n:(W/'factory-inputs'/n).read_bytes()for n in F['INPUT_PINS']}
 actual={k:(W/'actual-source'/n).read_bytes()for k,n in [('report','REPORT.json'),('handoff','HANDOFF.json'),('source_index','SOURCE_INDEX.json'),('start','H_SOURCE_START.raw.json'),('status','H_SOURCE_STATUS.raw.json'),('streams','H_SOURCE_STREAMS.raw.json')]}
 files,contract=F['derive'](assets,actual)
 assert len(files)==26 and all((W/'ready'/n).read_bytes()==b for n,b in files.items())
 files['FROZEN_SOURCE_PREPARATION_PROOF.json']=assets['PREPARED_SOURCE_DERIVATION.json']
 identities={n:dict(**pin(b),git_blob=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())for n,b in sorted(files.items())}
 data=enc(dict(schema='r54.copy112-complex-logical-not.supervised65-exact-controls.v1',files={n:dict(**pin(b),whole_utf8=b.decode())for n,b in sorted(files.items())}))
 packed=zlib.compress(data,9);assert len(packed)<=1048576 and len(data)<16<<20
 request=enc(dict(schema='r54.copy112-complex-logical-not.supervised65-create-only-installation.v1',root=F['C'],package=dict(compressed=pin(packed),decoded=pin(data),data_base64=base64.b64encode(packed).decode()),resources=dict(cpu_seconds=15,alarm_seconds=30,outer_seconds=35,memory_max_bytes=256<<20,nice=19)))
 assert len(request)<=1048576
 before=(P/'installation/INSTALL.py').read_bytes();old_functions=(P/'COPY112_INSTALL_FUNCTIONS.py').read_bytes()
 text=old_functions.decode();edits=[]
 def change(label,a,b,count=1):
  nonlocal text
  assert a!=b and text.count(a)==count,(label,text.count(a),count)
  text=text.replace(a,b);edits.append(dict(label=label,removed=a,inserted=b,occurrences=count))
 change('exact fifth schemas','r54.copy112-autograd.','r54.copy112-complex-logical-not.',6)
 change('exact source binder filename','COPY112_SOURCE_BINDING.py','COMPLEX_COPY_SOURCE_BINDING.py',5)
 change('current frozen endpoint','COPY112_FROZEN','COMPLEX_COPY_FROZEN',3)
 change('immediate parent endpoint','LOGICAL_NOT_FROZEN','COPY112_FROZEN',3)
 change('current source materializer','MATERIALIZE_COPY112_SOURCE110.py','MATERIALIZE_COMPLEX_COPY_SOURCE110.py',3)
 change('current entire packet','COPY112_MATERIALIZER_PACKET.json','COMPLEX_COPY_MATERIALIZER_PACKET.json',3)
 change('current report verifier','verify_actual_copy112_preparation','verify_actual_complex_copy_preparation')
 change('current execution verifier','verify_copy112_execution','verify_complex_copy_execution')
 change('new controller inverse name','SUPERVISED65_COPY112_WHOLE_INVERSE.json','SUPERVISED65_COMPLEX_COPY_WHOLE_INVERSE.json')
 change('one new actual identity','r54-copy112-autograd-supervised-original65-v1','r54-copy112-complex-logical-not-supervised-original65-v1')
 change('all original plus new controller edits',"len(inv['edits'])==61,'all61 complete original controller edits'","len(inv['edits'])==71,'all71 complete original controller edits'")
 change('entire preceding four-endpoint binder',"dict(bytes=35063,sha256='ee2892a425d33cfb103c41863b760c895d7157d74b0fd5c6b5a48ae9cba12fee'),'complete original three-parent verifier byte prefix retained'","dict(bytes=51618,sha256='f82aafc0abb95ac74bb38fb216d5cc9d573654650d8cd7e0c2d9818a79b165b1'),'complete original four-parent verifier byte prefix retained'")
 change('entire original61 cumulative prefix',"len(parent_inv['edits'])==50 and parent_inv['edits']==inv['edits'][:50],'entire original50 controller edit records retained'","len(parent_inv['edits'])==61 and parent_inv['edits']==inv['edits'][:61],'entire original61 controller edit records retained'")
 change('new complete source counts','dict(functions=4470,blocks=44423,instructions=211711,external_calls=26562,unit_count=64)','dict(functions=4470,blocks=44425,instructions=211740,external_calls=26562,unit_count=64)')
 change('actual three changed complete source members',"len(expected_changes)==6,'exactly six changed source members;104 whole-byte equal'","len(expected_changes)==3,'exactly three changed source members;107 whole-byte equal'")
 change('actual entire preparation population',"actual['changed_members']==6 and actual['unchanged_members']==104","actual['changed_members']==3 and actual['unchanged_members']==107")
 change('precise source identity facts','changed_source_files=6,unchanged_source_and_client_files=104','changed_source_files=3,unchanged_source_and_client_files=107')
 change('all five gates at actual65','complete_four_source_derivation_deferred_to_original65=True','complete_five_source_derivation_deferred_to_original65=True')
 new_functions=text.encode();old_fn=function_texts(before);new_fn=function_texts(new_functions)
 assert set(new_fn)=={'decode_payload','check_control_relations','payload'}
 helper_changes=[('complete '+n,function_texts(old_functions)[n],new_fn[n])for n in ['decode_payload','check_control_relations','payload']]
 recovered,helper_inverse=F['whole_edits'](old_functions,helper_changes);assert recovered==new_functions
 helper_inverse['exact_fixed_replacements']=edits
 original_lines=before.splitlines(keepends=True);changes=[]
 for name,new in [('REQUEST_PIN',repr(pin(request))),('OUTPUT_ROOT',repr(F['C'])),('EXACT_FILES','json.loads('+repr(json.dumps(identities,sort_keys=True,separators=(',',':')))+')')]:
  line=next(l for l in original_lines if l.startswith((name+'=').encode()));changes.append(('complete exact '+name,line,(name+'='+new+'\n').encode()))
 for name in ['decode_payload','check_control_relations','payload']:changes.append(('complete fifth endpoint '+name,old_fn[name],new_fn[name]))
 original_report=next(l for l in original_lines if l.startswith(b'report=dict(schema='))
 report=b"report=dict(schema='r54.copy112-complex-logical-not.supervised65-installation.actual.v1',status='PASS_ACTUAL_COMPLEX_COPY_SOURCE_AND_LINKER_BOUND_ORIGINAL65_CONTROLS_ONLY',files=written,python_AST_and_compile=syntax,controller_inverse_steps=71,incremental_controller_inverse_steps=10,source_binding_append_steps=1,tool_authority_inverse_steps=0,tool_authority_whole_bytes_unchanged=True,builder_inverse_steps=1,whole_original_core_blocks=3,whole53_tool_outputs=True,all15_tool_inputs=True,actual_tool_authority=ap,source_identity=sp,executed_builder_relation=builder_relation,complete_inputs=watch,resources=q['resources'],native_processes_started=0,new_application_identity=None,numerical_qualification=None,SOURCE_qualification=None)\n"
 changes.append(('accurate whole fifth installation facts',original_report,report))
 controller,inverse=F['whole_edits'](before,changes)
 now=function_texts(controller);protected={n:pin(b)for n,b in old_fn.items()if n not in new_fn}
 assert len(protected)==11 and all(now[n]==old_fn[n]for n in protected)
 inverse.update(original11_helpers=protected,original15CPU_30alarm_35outer_256MiB_unchanged=True)
 original_launch=(P/'installation/INSTALL_LAUNCH.json').read_bytes();launch=json.loads(original_launch)
 assert launch['args']==['-I','-S','-B','-c',before.decode()]
 launch.update(args=['-I','-S','-B','-c',controller.decode()],stdin=request.decode(),idempotency_key='r54-copy112-complex-logical-not-supervised65-install-v1')
 assert launch['timeout_seconds']==35 and launch['memory_max_bytes']==268435456 and launch['nice']==19
 launch_raw=enc(launch);launch_inverse=F['object_inverse'](original_launch,launch_raw)
 assert {tuple(e['path'])for e in launch_inverse['edits']}=={('args',),('stdin',),('idempotency_key',)}
 ast.parse(controller);compile(controller,'INSTALL.py','exec',dont_inherit=True,optimize=0)
 save(W/'original/INSTALL.py',before);save(W/'original/INSTALL_LAUNCH.json',original_launch)
 save(W/'original/COPY112_INSTALL_FUNCTIONS.py',old_functions)
 save(W/'COMPLEX_COPY_INSTALL_FUNCTIONS.py',new_functions)
 save(W/'INSTALL_FUNCTIONS_WHOLE_INVERSE.json',enc(helper_inverse))
 payloads={'INSTALL.py':controller,'INSTALL_REQUEST.json':request,'INSTALL_LAUNCH.json':launch_raw,'INSTALL_WHOLE_INVERSE.json':enc(inverse),'INSTALL_LAUNCH_WHOLE_INVERSE.json':enc(launch_inverse),'ALL27_EXACT_FILES.json':enc(identities),'FROZEN_SOURCE_PREPARATION_PROOF.json':files['FROZEN_SOURCE_PREPARATION_PROOF.json']}
 for n,b in payloads.items():save(W/'installation'/n,b)
 contract=dict(schema='r54.complex-copy.supervised65-installation-prepared-contract.v1',status='PREPARED_CREATE_ONLY_INSTALLATION_UNEXECUTED',controls=F['C'],cold_output=F['A'],actual_source_job=contract['actual_source_job'],actual_source_report=contract['actual_source_report'],installed_files=27,installed_bytes=sum(map(len,files.values())),compressed_payload=pin(packed),decoded_payload=pin(data),controller=pin(controller),request=pin(request),launch=pin(launch_raw),controller_inverse_steps=len(inverse['steps']),launch_inverse_fields=3,original11_helpers=protected,installation_resources=json.loads(request)['resources'],cold_resources=json.loads(files['REQUEST.ready.json'])['resource'],parent6bac_link_failure_under_separate_diagnosis=True,new65_not_scheduled=True,actual_cold=None,actual_native=None,new_original112_qualification=None,H_processes_started=0)
 save(W/'installation/INSTALL_CONTRACT.json',enc(contract))
 print(json.dumps({k:contract[k]for k in ['status','installed_files','installed_bytes','controller','request','launch','controller_inverse_steps']},sort_keys=True))
if __name__=='__main__':main()
