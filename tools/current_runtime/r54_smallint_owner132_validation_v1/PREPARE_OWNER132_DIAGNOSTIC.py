"""Derive the full Owner diagnostic from its exact previously executed controller."""
import ast,copy,hashlib,json
from pathlib import Path
D=Path(__file__).resolve().parent
H='/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1'
CONTROL=H+'/r54-smallint-owner-validation-controls-v1'
OUTPUT=H+'/r54-smallint-original-owner-complete-v1'
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def body(b):return dict(**pin(b),whole_utf8=b.decode())
def write(name,b):
 p=D/name
 if p.exists():need(p.read_bytes()==b,'existing whole prepared artifact '+name)
 else:p.write_bytes(b)
 return dict(path=str(p),**pin(b),git_blob_sha=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
def main():
 original=(D/'R54_C8FD_ORIGINAL_OWNER130_DIAGNOSTIC.v1.py').read_bytes()
 need(pin(original)==dict(bytes=14716,sha256='d0b360e718a40d9d8e8bd8483ba4920c2c9432cbc70f3f4bebf1aaacffac536c'),'exact original actual Owner controller')
 source=original.decode();tree=ast.parse(source)
 qnode=next(x for x in tree.body if isinstance(x,ast.Assign)and any(isinstance(t,ast.Name)and t.id=='Q'for t in x.targets))
 oldq=json.loads(ast.literal_eval(qnode.value.args[0]));q=copy.deepcopy(oldq)
 actual=(D.parent/'actual-construction-v1/REPORT.json').read_bytes()
 need(pin(actual)==dict(bytes=173701,sha256='a7367b30c1e5c32b57067b59c6e88dbe821e71148acaead54315eb92a3de723f'),'entire genuine current construction report')
 r=json.loads(actual);n=json.loads((D.parent/'NEXT_OWNER_REQUIRED_INPUTS.json').read_bytes())
 q['schema']='r54.smallint.original-owner-current132-diagnostic-input.v1';q['output']=OUTPUT
 q['files']['baseline']=r['historical_inputs']['baseline']['actual'];q['files']['projection']=r['historical_inputs']['projection']['actual']
 for key in('semantic','union'):q['files'][key]=r['outputs'][key]
 q['files']['delta']=r['outputs']['source_relation']['compressed'];q['delta_decoded']=r['outputs']['source_relation']['decoded']
 q['files']['report']=dict(path=H+'/r54-smallint-semantic-construction-v1/REPORT.json',**pin(actual))
 q['files']['factory']=r['factory'];q['files']['factory_request']=r['outputs']['request']
 q['files']['construction_controller']=r['controller'];q['files']['physical_binder']=r['physical_binder'];q['files']['original_reader']=r['original_reader']
 q['files']['recovery_report']=r['genuine_recovery_report'];q['files']['prior_index']=r['prior_reference_index']
 q['files']['previous_union']=r['outputs']['previous_c8fd_union'];q['files']['previous_semantic']=r['outputs']['previous_c8fd_semantic']
 q['files']['negative_controls']=r['outputs']['negative_controls']['compressed'];q['negative_decoded']=r['outputs']['negative_controls']['decoded']
 q['files']['physical_binding_proof']=r['outputs']['physical_binding']['compressed'];q['physical_binding_decoded']=r['outputs']['physical_binding']['decoded']
 q['files']['aliases']=dict(path=H+'/ai-current-source-inputs-v2/READ_ALIASES.json',bytes=871023,sha256='1d995af43b0759dbb6076d3fad60298de203acee5670d8e4d71439508ee61442')
 q['files']['old_owner']=dict(**n['previous_c8fd_current_result']['compressed'],decoded=n['previous_c8fd_current_result']['decoded'])
 q['owner_logical_rows']=n['original_owner_five_logical_rows']
 for name,row in q['owner_logical_rows'].items():
  q['files'][name]=dict(row,path=H+'/ai-current-source-inputs-v1/logical'+row['path'])
  need(pin((D/name).read_bytes())=={k:row[k]for k in('bytes','sha256')},'entire actual original model or fixture '+name)
 q['current_endpoint']=r['current_endpoint'];q['current_union_counts']=dict(functions=132,helpers=14);q['changed_functions']=r['changed_functions']
 need(q['resources']==dict(cpu_seconds=115,wall_alarm_seconds=120,memory_max_bytes=2147483648),'original Owner internal resource unchanged')
 steps=[]
 def edit(label,before,after):
  nonlocal source
  need(source.count(before)==1,'unique exact source edit '+label);i=source.index(before);a=source.encode();source=source[:i]+after+source[i+len(before):];b=source.encode()
  steps.append(dict(label=label,offset=len(a[:i]),before_utf8=before,after_utf8=after,input=pin(a),output=pin(b)))
 edit('explicit current132 diagnostic scope','"""Original complete Owner verifier on exact current130+14 union; diagnostic only."""','"""Original complete Owner verifier on exact smallint132+14 union; diagnostic only."""')
 oldline=ast.get_source_segment(original.decode(),qnode)
 edit('all exact genuine smallint source and original model input rows',oldline,'Q=json.loads('+json.dumps(json.dumps(q,separators=(',',':')))+')')
 addition=(D/'SMALLINT_OWNER_BINDING_ADDITION.py.txt').read_text()
 ast.parse(addition)
 edit('complete source rebinding and result metadata relation functions','def main():\n',addition+'\ndef main():\n')
 start=source.index('  F=module("_actual_current130_factory"')
 end=source.index('  transport=dict(',start)
 oldblock=source[start:end]
 newblock='''  F=module("_actual_smallint132_factory",inputs["factory"],Q["files"]["factory"]["path"])
  R=module("_original_nine_field_reader",inputs["original_reader"],Q["files"]["original_reader"]["path"]);current_reader=R.Reader()
  actual_definitions,source_binding=prepare_smallint_owner(Q,inputs,F,R,current_reader)
  result["current_source_binding"]=source_binding
'''
 edit('recompute full actual110 construction and complete16 controls before original model',oldblock,newblock)
 edit('complete original specification transport identity','schema="r54.c8fd.complete-current130-union-utf8-transport.v1"','schema="r54.smallint.complete-current132-union-utf8-transport.v1"')
 edit('whole result population declaration','"all130 complete inverse and14 helper identities"','"all132 complete inverse and14 helper identities"')
 marker='  result["difference_count"]=len(diffs);result["difference_paths"]=[d["path"]for d in diffs]\n'
 extra='''  relation=complete_source_metadata_relation(previous,current,bounded(inputs["old_owner"],Q["files"]["old_owner"]["decoded"]),cr,inputs["previous_union"],inputs["union"],Q["changed_functions"])
  relation_raw=enc(relation);relation_compressed=zlib.compress(relation_raw,1)
  need(bounded(relation_compressed,pin(relation_raw))==relation_raw,"whole strict current132-to130 result relation inverse")
  result["current132_to_prior130_relation"]=dict(compressed=put(out/"COMPLETE_CURRENT132_TO_PRIOR130_OWNER_RELATION.json.zlib",relation_compressed),decoded=pin(relation_raw))
  result["complete_original_model_reexecuted"]=True
  result["all_other_functional_call_step_memory_lifetime_fields_identical"]=True
'''
 edit('all unchanged original result fields and complete forward inverse',marker,marker+extra)
 edit('explicit current report schema','schema="r47.current47.exact-original-owner-union-diagnostic.v1"','schema="r54.smallint.exact-original-owner-current132-diagnostic.v1"')
 edit('explicit initial current failure state','status="FAIL_CURRENT_OWNER_DIAGNOSTIC"','status="FAIL_SMALLINT_CURRENT_OWNER_DIAGNOSTIC"')
 edit('explicit genuine original model success state','result["status"]="PASS_ORIGINAL_COMPLETE_OWNER_CURRENT_UNION_DIAGNOSTIC_ONLY"','result["status"]="PASS_ORIGINAL_COMPLETE_OWNER_SMALLINT_UNION_DIAGNOSTIC_ONLY"')
 edit('exact matching successful terminal status','return 0 if result["status"]=="PASS_ORIGINAL_COMPLETE_OWNER_CURRENT_UNION_DIAGNOSTIC_ONLY"else 1','return 0 if result["status"]=="PASS_ORIGINAL_COMPLETE_OWNER_SMALLINT_UNION_DIAGNOSTIC_ONLY"else 1')
 final=source.encode();ast.parse(final);module={"__name__":"_prepared_smallint_owner","__file__":CONTROL+'/RUN_SMALLINT_OWNER_DIAGNOSTIC.py'};exec(compile(final,module['__file__'],'exec'),module)
 need(module['Q']==q,'actual full controller import and exact request')
 def funcs(s):return {n.name:ast.get_source_segment(s,n)for n in ast.walk(ast.parse(s))if isinstance(n,ast.FunctionDef)}
 of=funcs(original.decode());nf=funcs(source)
 unchanged={name:pin(body.encode())for name,body in of.items()if name!='main'}
 for name in unchanged:need(of[name]==nf[name],'whole original helper or recursive result comparison '+name)
 call='  current=owner.verify(inputs["baseline"],inputs["union"],inputs["SOURCE_MODEL.original.py"],inputs["ACTUAL_CASE991_SNAPSHOT.json"],inputs["ACTUAL_CASE991_WIRE.json"],inputs["ACTUAL_NAMED_CASES.json"])\n'
 need(original.decode().count(call)==source.count(call)==1,'entire original model call with unchanged six inputs')
 for literal in ['resource.setrlimit(resource.RLIMIT_CPU,(115,115))','resource.setrlimit(resource.RLIMIT_AS,(2147483648,2147483648))','signal.alarm(120)']:
  need(original.decode().count(literal)==source.count(literal)==1,'unchanged original internal resource statement')
 rebuilt=original
 for s in steps:
  need(pin(rebuilt)==s['input'],'whole forward input');old=s['before_utf8'].encode();new=s['after_utf8'].encode();i=s['offset']
  need(rebuilt[i:i+len(old)]==old,'entire forward exact span');rebuilt=rebuilt[:i]+new+rebuilt[i+len(old):];need(pin(rebuilt)==s['output'],'whole forward output')
 need(rebuilt==final,'entire final controller forward')
 for s in reversed(steps):
  old=s['before_utf8'].encode();new=s['after_utf8'].encode();i=s['offset'];need(pin(rebuilt)==s['output']and rebuilt[i:i+len(new)]==new,'entire inverse preimage');rebuilt=rebuilt[:i]+old+rebuilt[i+len(new):];need(pin(rebuilt)==s['input'],'entire inverse output')
 need(rebuilt==original,'entire original actual controller recovered')
 outputs=[]
 outputs.append(write('RUN_SMALLINT_OWNER_DIAGNOSTIC.py',final));outputs.append(write('REQUEST.json',enc(q)))
 inverse=dict(schema='r54.smallint.original-owner-controller-whole-inverse.v1',before=body(original),after=body(final),steps=steps,all_complete_forward_inverse=True)
 outputs.append(write('COMPLETE_CONTROLLER_INVERSE.json',enc(inverse)))
 launch=dict(host='ai395',executable='/usr/bin/python3',args=['-I','-S','-B',CONTROL+'/RUN_SMALLINT_OWNER_DIAGNOSTIC.py'],cwd=H,stdin='',idempotency_key='r54-smallint-original-owner132-diagnostic-v1',timeout_seconds=125,memory_max_bytes=2147483648,nice=19)
 outputs.append(write('EXECUTION_ARGS.json',enc(launch)))
 check=dict(schema='r54.smallint.owner132-controller-prepared-check.v1',status='PASS_WHOLE_INVERSE_AST_IMPORT_AND_ORIGINAL_MODEL_CALL_ONLY',original_controller=pin(original),controller=pin(final),whole_edit_count=len(steps),unchanged_complete_helpers=unchanged,original_model=pin((D/'OWNER_MODEL.py').read_bytes()),original_VM=pin((D/'SOURCE_MODEL.original.py').read_bytes()),original_five_inputs={name:pin((D/name).read_bytes())for name in q['owner_logical_rows']},original_internal_resource=q['resources'],new_explicit_outer_timeout_seconds=125,original_outer_launch_recovered=False,original_model_executed=False,SOURCE_executed=False,native_executed=False,full_SOURCE_admission=None)
 outputs.append(write('PREPARED_CHECK.json',enc(check)))
 files={name:dict(target=CONTROL+'/'+name,whole_utf8=(D/name).read_text(),**pin((D/name).read_bytes()))for name in('RUN_SMALLINT_OWNER_DIAGNOSTIC.py','REQUEST.json','COMPLETE_CONTROLLER_INVERSE.json')}
 delivery=dict(schema='r54.smallint.owner132-create-only-delivery.v1',directory=CONTROL,create_only=True,complete_files=files,execution=launch,execution_is_original_complete_Owner_model=True,all_original_populations_and_internal_limits_retained=True,explicit_new_outer_bound=125,original_outer_not_reconstructed=True,ready_for_actual_root_scheduled_execution=True,actual_execution=None,full_SOURCE_admission=None)
 outputs.append(write('EXACT_CREATE_ONLY_DELIVERY.json',enc(delivery)))
 print(json.dumps(dict(status=check['status'],steps=len(steps),outputs=outputs),sort_keys=True))
if __name__=='__main__':main()
