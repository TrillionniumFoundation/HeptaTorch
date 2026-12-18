from pathlib import Path
import importlib.util,json,hashlib,copy
root=Path('/workspace/scratch/c10d27f434b9/branch252-successor3485-admission-c10d-v1')
p=root/'derive_adapter.py';s=importlib.util.spec_from_file_location('source_only_adapter',p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m)
b=Path('/workspace/scratch/c10d27f434b9/branch252-native2962-launch-c10d-v1/fixed-source')
f=(b/'fixture/branch252.py').read_bytes();w=(b/'run_bound.py').read_bytes()
identity=lambda name:{'bytes':len(name),'sha256':hashlib.sha256(name.encode()).hexdigest()}
profile={'schema':'heptatorch.branch252.successor3485.build-profile.v1','image_label':'factory3485','native':identity('synthetic-native-only'),'binder':identity('synthetic-binder-only'),'source':identity('synthetic-source-only'),'complete_build_report':identity('synthetic-build-only'),'complete_binding_report':identity('synthetic-binding-only'),'binding_status':'PASS_SYNTHETIC_SOURCE_CONTROL_ONLY','binding_api':'bind(build_json, binary)','original252_factory_opcode':147,'build_schema':'synthetic.build.v1','partition_name':'synthetic','symbol_prefix':'synthetic','object_count':1,'native_process_count':2,'input_count':3,'artifact_count':4,'source_and_cold_actual_evidence_complete':True}
a,c,proof=m.derive(f,w,profile)
assert len(proof['fixture_edits'])==2 and len(proof['wrapper_edits'])==8
result={'status':'PASS_SYNTHETIC_ADAPTER_SOURCE_CONTROLS','scope':'Only synthetic profile values exercise pure byte transformations. No actual3485 profile exists or is qualified by this control.','producer':m.pin(p.read_bytes()),'original_fixture':m.pin(f),'original_wrapper':m.pin(w),'positive':{'whole_two_file_inverse':True,'fixture_edits':2,'wrapper_edits':8,'whole_original_owner_pointer_cleanup':True},'rejections':[],'native_executed':False,'Torch_executed':False,'actual3485_qualified':False}
def reject(name,fn):
 try:fn()
 except (AssertionError,KeyError) as e:result['rejections'].append({'name':name,'error':str(e)});return
 raise AssertionError(name)
for key,value in [('schema','other'),('image_label','2962'),('binding_status','PASS_COMPLETE_TYPED_LEAF_OVERLAP2962_BUILD_BINDING'),('binding_api','bind(binary)'),('original252_factory_opcode',60029),('source_and_cold_actual_evidence_complete',False)]:
 q=copy.deepcopy(profile);q[key]=value;reject(key,lambda q=q:m.derive(f,w,q))
q=copy.deepcopy(profile);q['native']['sha256']=m.ORIGINAL_NATIVE;reject('old native identity',lambda:m.derive(f,w,q))
reject('changed original fixture',lambda:m.derive(f+b'\n',w,profile));reject('changed original wrapper',lambda:m.derive(f,w+b'\n',profile))
with (root/'synthetic-source-controls.json').open('x') as out:json.dump(result,out,sort_keys=True,indent=2);out.write('\n')
print(json.dumps({'status':result['status'],'positive':1,'rejected':len(result['rejections']),'actual3485_qualified':False}))
