#!/usr/bin/env python3
"""Prepare explicit original65 bindings to the actual newly built linker."""
import ast,copy,hashlib,json
from pathlib import Path
W=Path('/workspace/scratch/d5c0a953b5f8/numeric-recovery-v2')
OLD=Path('/tmp/heptatorch-copy-phase64-supervised65-prepared-v1')
TOOL=Path('/tmp/heptatorch-page-stack-tool-prepared-v1')
ACT=W/'page-stack-tool-actual-v1'
SOURCE=Path('/tmp/heptatorch-numeric-copy-phase64-v1/candidate/source82')
OUT=Path('/tmp/heptatorch-page-stack-supervised65-prepared-v1')
H='/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1'
N=H+'/r54-page-stack-supervised65-controls-v1'
O=H+'/r54-page-stack-supervised65-actual-v1'
T=H+'/r54-page-stack-linker-build-actual-v1'
NEW='9bfa0583f822697d54669542fbf3dd0f31893bee145384947a538114b4534322'
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def row(path,b):return dict(path=path,**pin(b))
def need(v,m):
 if not v:raise AssertionError(m)
def whole(before,changes,schema):
 value=before;steps=[]
 for a,b,label in changes:
  a,b=a.encode()if isinstance(a,str)else a,b.encode()if isinstance(b,str)else b
  need(value.count(a)==1 and a!=b,'one exact source edit '+label);at=value.index(a);current=value.replace(a,b,1)
  steps.append(dict(offset=at,removed=a.decode(),inserted=b.decode(),before=pin(value),after=pin(current),label=label));value=current
 inverse=dict(schema=schema,before=dict(**pin(before),whole_utf8=before.decode()),after=dict(**pin(value),whole_utf8=value.decode()),steps=steps)
 restored=value
 for e in reversed(steps):
  at=e['offset'];a=e['removed'].encode();b=e['inserted'].encode();need(restored[at:at+len(b)]==b,'whole inverse exact range');restored=restored[:at]+a+restored[at+len(b):]
 need(restored==before,'complete original bytes restored');return value,inverse
def main():
 OUT.mkdir(exist_ok=True)
 q=json.loads((OLD/'REQUEST.ready.json').read_bytes());original=(OLD/'SUPERVISED_ORIGINAL65.py').read_bytes()
 installed=json.loads((TOOL/'ALL_INSTALLED_FILES.json').read_bytes())
 authority=(W/'PAGE_STACK_TOOL_AUTHORITY.template.py').read_bytes()
 need(authority.count(b'EXPECTED_FILES=None')==1,'one explicit14 source identity binding')
 authority=authority.replace(b'EXPECTED_FILES=None',('EXPECTED_FILES=json.loads('+repr(json.dumps(installed,sort_keys=True,separators=(',',':')))+')').encode())
 ast.parse(authority)
 builder=(SOURCE/'tools/current_runtime/build.py').read_bytes();old='LINKER = "63ccc847f9e0ae61f2642922d8023e3e75d71ae5a37d66d7a994ee009947fc68"';new='LINKER = "'+NEW+'"'
 derived,bi=whole(builder,[(old,new,'bind real actual new linker, every algorithm byte unchanged')],'r54.page-stack.builder-one-constant-whole-inverse.v1')
 bi=dict(schema=bi['schema'],before=bi['before'],after=bi['after'],edits=[{k:v for k,v in bi['steps'][0].items()if k!='label'}])
 files={'TOOL_AUTHORITY.py':authority,'tools/current_runtime/build.py':derived,'BUILDER_WHOLE_INVERSE.json':enc(bi),
  'tools/stack_budget/inspect_stack.py':(SOURCE/'tools/stack_budget/inspect_stack.py').read_bytes(),
  'ORIGINAL_PAGE_CURSOR_SUPERVISED65.py':(OLD/'ORIGINAL_PAGE_CURSOR_SUPERVISED65.py').read_bytes(),
  'SMALLINT_SOURCE_BINDING.py':(OLD/'SMALLINT_SOURCE_BINDING.py').read_bytes()}
 for name in('START.raw.json','STATUS.raw.json','STREAMS.raw.json'):files['H_LINKER_'+name]=(ACT/name).read_bytes()
 builder_old=''' builder_raw=source["tools/current_runtime/build.py"];assert pin(builder_raw)==q["builder"]
 builder_path=Path(rows["source82"]["tools/current_runtime/build.py"]["path"])
 M=types.ModuleType("unchanged_original_runtime_builder");M.__file__=str(builder_path);exec(compile(builder_raw,str(builder_path),"exec"),M.__dict__)
'''
 builder_new=''' original_builder_raw=source["tools/current_runtime/build.py"];assert pin(original_builder_raw)==q["builder"]
 tool_authority_raw=read(q["tool_authority_module"]);assert pin(tool_authority_raw)==AUTHORITY_PIN
 TB=types.ModuleType("complete_actual_new_linker_authority");TB.__file__=q["tool_authority_module"]["path"];exec(compile(tool_authority_raw,TB.__file__,"exec"),TB.__dict__)
 tool_authority=TB.verify(read,q["tool_authority"]);assert q["linker"]==tool_authority["candidate"]
 tool_authority_entry=put(O/"COMPLETE_ACTUAL_LINKER_AUTHORITY.json",tool_authority)
 builder_raw,builder_relation=TB.builder_relation(read,q,original_builder_raw,source["tools/stack_budget/inspect_stack.py"])
 builder_relation_entry=put(O/"COMPLETE_EXECUTED_BUILDER_RELATION.json",builder_relation)
 builder_path=Path(q["derived_builder"]["path"])
 M=types.ModuleType("one_constant_derived_runtime_builder");M.__file__=str(builder_path);exec(compile(builder_raw,str(builder_path),"exec"),M.__dict__)
 assert M.LINKER==q["linker"]["sha256"] and str(M.ROOT)==str(builder_path.parents[2])
 result.update(actual_linker_authority=tool_authority_entry,executed_builder_relation=builder_relation_entry,executed_builder=q["derived_builder"],all_original_builder_algorithms_unchanged=True)
'''.replace('AUTHORITY_PIN',repr(pin(authority)))
 image_check=''' prior_build=parse(read(q["prior_build"]));prior_image=read(q["prior_native"])
 assert prior_build["status"]=="PASS_NATIVE_BUILD_ONLY" and prior_build["all_inputs_unchanged"]is True and prior_build["objects_reused"]is False
 assert prior_build["units"]==J["units"] and len(J["units"])==64 and prior_build["stack"]==J["stack"] and prior_build["limits"]==J["limits"]
 assert pin(prior_image)==dict(bytes=prior_build["native_bytes"],sha256=prior_build["native_sha256"])==dict(bytes=16773120,sha256="a124e74ce721726eecc800a92857529f5876d44f2dccd92e1b7634392947734b")
 image_relation=TB.image_transition(prior_image,nb,J["stack"]["maximum_path_bytes"],J["stack"]["required_stack_bytes"])
 image_relation_entry=put(O/"COMPLETE_IMAGE_FOUR_IMMEDIATE_RELATION.json",image_relation)
 assert J["inputs"][q["derived_builder"]["path"]]==pin(builder_raw) and J["inputs"][q["derived_inspector"]["path"]]==pin(source["tools/stack_budget/inspect_stack.py"])
 result.update(prior_build=q["prior_build"],prior_native=q["prior_native"],all64_object_records_identical=True,complete_image_relation=image_relation_entry,actual_reserved_usable_stack_bytes=image_relation["reserved_usable_bytes"],original_24MiB_test_unchanged=True)
'''
 edits=[
  ('Fresh original65 build after the copy-entry and phase64 HIA changes; complete SOURCE remains separate.','Fresh original65 with the actual page-rounded-stack linker; unchanged110 application source.', 'scope'),
  ('r54.copy-entry-phase64.complete110.supervised-original65-request.v1','r54.page-stack.complete110.supervised-original65-request.v1','new exact request'),
  ('r54.copy-entry-phase64.original65.whole-controller-inverse.v1','r54.page-stack.original65.whole-controller-inverse.v1','explicit complete controller derivation'),
  (builder_old,builder_new,'whole actual linker authority plus one-constant physical builder'),
  (' product=put(O/"ORIGINAL65_PRODUCT_READBACK.json",',image_check+' product=put(O/"ORIGINAL65_PRODUCT_READBACK.json",','actual64 object equality and whole-image four-field inverse'),
  ('schema="r54.copy-entry-phase64.supervised-original65-build.v1"','schema="r54.page-stack.supervised-original65-build.v1"','new actual result scope')]
 controller,ci=whole(original,edits,'r54.page-stack.current65-controller-whole-inverse.v1')
 ast.parse(controller);files['SUPERVISED_ORIGINAL65.py']=controller
 cumulative=json.loads((OLD/'COMPLETE_CONTROLLER_INVERSE.json').read_bytes());need(cumulative['after']==pin(original),'entire prior20 controller derivation')
 for e in ci['steps']:
  cumulative['edits'].append(dict(offset=e['offset'],before_utf8=e['removed'],after_utf8=e['inserted'],input=e['before'],output=e['after'],label=e['label']))
 cumulative['after']=pin(controller);cumulative['schema']='r54.page-stack.original65.whole-controller-inverse.v1'
 cumulative['source_binding_scope']='Unchanged complete7fc1 application110; actual four-tool9bfa authority; one-constant physical builder; entire old/new image four-field inverse.'
 for b in cumulative['preserved_blocks']:
  raw=b['whole_utf8'].encode();need(controller.count(raw)==1 and pin(raw)==b['identity'],'entire original preserved65 core block');b['current_offset']=controller.index(raw)
 files['COMPLETE_CONTROLLER_INVERSE.json']=enc(cumulative)
 q['schema']='r54.page-stack.complete110.supervised-original65-request.v1';q['output']=O
 for key,name in(('controller','SUPERVISED_ORIGINAL65.py'),('controller_adaptation','COMPLETE_CONTROLLER_INVERSE.json'),('original_controller','ORIGINAL_PAGE_CURSOR_SUPERVISED65.py'),('source_binding','SMALLINT_SOURCE_BINDING.py'),('tool_authority_module','TOOL_AUTHORITY.py'),('derived_builder','tools/current_runtime/build.py'),('derived_inspector','tools/stack_budget/inspect_stack.py'),('builder_inverse','BUILDER_WHOLE_INVERSE.json')):q[key]=row(N+'/'+name,files[name])
 q['linker']=dict(path=T+'/candidate-linker',bytes=450560,sha256=NEW)
 q['tool_authority']=dict(ready=True,report=row(T+'/build.json',(ACT/'build.json').read_bytes()),custody=row(T+'/custody.json',(ACT/'custody.json').read_bytes()),launch=row(H+'/r54-page-stack-linker-controls-v1/BUILD_LAUNCH.ready.json',(TOOL/'BUILD_LAUNCH.ready.json').read_bytes()),**{k:row(N+'/H_LINKER_'+name,files['H_LINKER_'+name])for k,name in(('h_start','START.raw.json'),('h_status','STATUS.raw.json'),('h_streams','STREAMS.raw.json'))})
 q['prior_build']=row(H+'/r54-smallint-copy-phase64-supervised65-actual-v1/cold/build.json',(W/'supervised65-actual-v1/build.json').read_bytes())
 q['prior_native']=dict(path=H+'/r54-smallint-copy-phase64-supervised65-actual-v1/cold/heptatorch',bytes=16773120,sha256='a124e74ce721726eecc800a92857529f5876d44f2dccd92e1b7634392947734b')
 qraw=enc(q);files['REQUEST.ready.json']=qraw
 launch=json.loads((OLD/'LAUNCH.ready.json').read_bytes());launch['args'][-1]=q['controller']['path'];launch['stdin']=qraw.decode();launch['idempotency_key']='r54-page-stack-supervised-original65-v1';files['LAUNCH.ready.json']=enc(launch)
 for name,b in files.items():
  p=OUT/name;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(b)
 extra={'CONTROLLER_CURRENT_WHOLE_INVERSE.json':enc(ci),'ORIGINAL_SUPERVISED65.py':original,'ORIGINAL_RUNTIME_BUILD.py':builder,'ORIGINAL_REQUEST.ready.json':(OLD/'REQUEST.ready.json').read_bytes(),'ORIGINAL_LAUNCH.ready.json':(OLD/'LAUNCH.ready.json').read_bytes(),'ACTUAL_NEW_TOOL_BUILD.json':(ACT/'build.json').read_bytes(),'ACTUAL_NEW_TOOL_CUSTODY.json':(ACT/'custody.json').read_bytes()}
 for name,b in extra.items():(OUT/name).write_bytes(b)
 report=dict(schema='r54.page-stack.supervised65-prepared.v1',status='PREPARED_ACTUAL_LINKER_BOUND_ORIGINAL65_NOT_EXECUTED',files={n:row(N+'/'+n,b)for n,b in files.items()},whole_controller_edits=len(cumulative['edits']),new_controller_edits=len(ci['steps']),whole_builder_edits=1,unchanged_original_core_blocks=3,source_index=q['source_index'],linker=q['linker'],resource=q['resource'],native=None,source_qualification=None,numerical_qualification=None)
 (OUT/'PREPARED_REPORT.json').write_bytes(enc(report));(OUT/'INSTALL_FILES.json').write_bytes(enc(list(files)))
 print(json.dumps(dict(files=len(files),total_bytes=sum(map(len,files.values())),controller=pin(controller),authority=pin(authority),builder=pin(derived),request=pin(qraw),launch=pin(files['LAUNCH.ready.json']),inverse_steps=len(cumulative['edits'])),sort_keys=True))
if __name__=='__main__':main()
