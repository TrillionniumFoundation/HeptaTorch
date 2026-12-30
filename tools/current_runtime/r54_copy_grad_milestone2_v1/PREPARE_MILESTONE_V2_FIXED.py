"""Freeze full intermediate source functions, preserved failures and VM traces."""
import base64,hashlib,json,re,zlib
from pathlib import Path
HERE=Path(__file__).resolve().parent
TEMP=Path('/dev/shm/heptatorch-precision-copy112-resume-v1')
OUT=HERE/'milestone-v2-ready'
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def enc(v):return (json.dumps(v,sort_keys=True,indent=2)+'\n').encode()
def put(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb')as f:f.write(b)
def main():
 OUT.mkdir(exist_ok=False);rows=[];traces=[];calls=set()
 def add(name,p):
  b=p.read_bytes();b.decode('utf-8');rows.append({'name':name,'path':str(p),**pin(b),'git_blob_sha1':hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()})
 def envelope(name,b,decoded,kind):
  p=OUT/'envelopes'/(name+'.json');put(p,enc({'schema':'r54.complete-original-zlib-base64.v1','kind':kind,'compressed':pin(b),'decoded':decoded,'data_base64':base64.b64encode(b).decode(),'original_compressed_bytes_preserved':True,'native_executed':False}));add('envelopes/'+p.name,p)
 files=['PREPARE_LOW_F32_WORKSPACE.py','PREPARE_HIGH_VIEW_CAPTURE.py','PREPARE_LOW_BOUND_LEAF.py','PREPARE_COPY_GRADIENT_QUERY.py','DERIVE_BUILD_V3.py','BUILD_CAPTURED_FIXES.v2.py','BUILD_CAPTURED_FIXES.v3.py','BUILD_CAPTURED_FIXES_V3_INVERSE.json','BUILD_CAPTURED_FIXES.v4.py','BUILD_CAPTURED_FIXES.v4.py.inverse.json','DERIVE_PUBLIC_QUERY_CHECKS.py','PREPARE_TYPED_CFG_AND_FRAME_V2.py','DERIVE_TYPED_BOOL_V2.py','TYPED_CFG_VALIDATOR.py','TYPED_CFG_VALIDATOR_INVERSE.json','TYPED_CFG_VALIDATOR_V2.py','TYPED_CFG_BOOL_V2_INVERSE.json','CHECK_SIX_TYPED_CFG_V2_INVERSE.json','CHECK_SIX_TYPED_CFG.v2.py','CHECK_SEVEN_TYPED_CFG.py','CHECK_SEVEN_TYPED_CFG.py.inverse.json','CHECK_CAPTURED_PUBLIC_FRAME.py','CHECK_CAPTURED_PUBLIC_FRAME.v2.py','CHECK_CAPTURED_PUBLIC_FRAME_V2_INVERSE.json','CHECK_POST_BACKWARD_BINDING.py','CHECK_CAPTURED_ENTRY_BOUNDARY.py','CHECK_CAPTURED_ENTRY_BOUNDARY.v2.py','CHECK_CAPTURED_ENTRY_BOUNDARY.v2.py.inverse.json','CHECK_CAPTURED_ENTRY_BOUNDARY.v3.py','CHECK_CAPTURED_ENTRY_BOUNDARY_V3_INVERSE.json','CHECK_CAPTURED_ENTRY_BOUNDARY.v4.py','CHECK_CAPTURED_ENTRY_BOUNDARY_V4_INVERSE.json','VERIFY_DERIVED_GRADIENT_VALUES.py','CHECK_EXISTING_SCATTER_BRIDGE.py','SIX_FUNCTION_TYPED_CFG_V2.json','SEVEN_FUNCTION_TYPED_CFG.json']
 files += ['PREPARE_MILESTONE_V2.py','PREPARE_MILESTONE_V2.stderr.log']
 for rel in files:add(rel,HERE/rel)
 for n in (2,3,4):add(f'build-v{n}/COMPLETE_SOURCE_CHECK.json',HERE/f'build-v{n}/COMPLETE_SOURCE_CHECK.json')
 for prefix in ('BUILD_CAPTURED_FIXES_V3','BUILD_CAPTURED_FIXES_V3_RETRY','BUILD_CAPTURED_FIXES_V4','SECOND_BACKWARD_V4','SIX_TYPED_CFG','SIX_TYPED_CFG_V2'):
  for suffix in ('stdout','stderr'):add(prefix+'.'+suffix+'.log',HERE/(prefix+'.'+suffix+'.log'))
 for directory in ('low-f32-workspace-candidate-v1','high-view-capture-candidate-v1','low-bound-leaf-candidate-v1','copy-gradient-query-candidate-v1'):
  for p in sorted((HERE/directory).iterdir()):
   if p.is_file():add(directory+'/'+p.name,p)
 for name in ('LOCAL_RELOCATION.json','FIRST_BACKWARD_EXACT_VALUES.json','SECOND_BACKWARD_EXACT_VALUES.json'):add(name,TEMP/name)
 bases=[(f'first-frame-{i:02d}',HERE/f'public-frame-v1-050-r5-d0/{i:02d}')for i in range(6)]
 bases += [(f'second-candidate-frame-{i:02d}',HERE/f'public-frame-v2-050-r5-d0/{i:02d}')for i in range(5,8)]
 for name in ('view-get-v3','output-get-v3','output-get-v4','view-values-v4','output-values-v4','second-backward-v4','output-get-after-second-v4'):bases.append((name,TEMP/name/'COMPLETE'))
 for label,base in bases:
  meta_path=base.with_suffix('.meta.json');meta=json.loads(meta_path.read_bytes());packed=base.with_suffix('.json.zlib').read_bytes();d=zlib.decompressobj()
  whole=d.decompress(packed,meta['complete_record']['bytes']+1);whole+=d.flush()
  assert len(whole)<=meta['complete_record']['bytes'] and d.eof and not d.unused_data and not d.unconsumed_tail and pin(whole)==meta['complete_record']
  result=json.loads(whole);calls.update(result['calls']);state=base.with_suffix('.owner.raw').read_bytes();assert pin(state)==meta['owner_after']
  envelope(label+'.trace',packed,pin(whole),'whole_source_VM_trace');envelope(label+'.owner',zlib.compress(state,9),pin(state),'complete_source_derived_owner');add('trace-metadata/'+label+'.json',meta_path)
  traces.append({'label':label,'complete_record':pin(whole),'compressed':pin(packed),'owner_after':pin(state),'response_status':result['response_status'],'exception':result['exception'],'steps':result['steps'],'elapsed':result['elapsed']});del result,whole
 runtime=(HERE.parent/'precision-logical-not-v1/inputs/current110/source82/tools/current_runtime/source/runtime.hepta').read_bytes()
 bodies={m[1].decode():m[0]for m in re.finditer(rb'^fn ([A-Za-z0-9_]+)\([^\n]*\n.*?^end\n',runtime,re.M|re.S)}
 assert len(bodies)==4470 and calls<=bodies.keys()
 pack=enc({'schema':'r54.copy112.executed-original-complete-bodies.v1','runtime':pin(runtime),'original_population':len(bodies),'executed_population':len(calls),'functions':{n:{**pin(bodies[n]),'whole_utf8':bodies[n].decode()}for n in sorted(calls)},'claim':'Complete original bodies for every actually executed name; candidate overrides are separate.','native_executed':False})
 envelope('EXECUTED_ORIGINAL_BODIES',zlib.compress(pack,9),pin(pack),'whole_executed_original_functions')
 gate=json.loads((HERE/'build-v4/COMPLETE_SOURCE_CHECK.json').read_bytes())
 milestone={'schema':'r54.copy112.autograd-repair-intermediate.v2','status':'COMPLETE_SOURCE_VM_INTERMEDIATE_WITH_PRESERVED_FAILURES','baseline':pin(runtime),'source_gate':pin((HERE/'build-v4/COMPLETE_SOURCE_CHECK.json').read_bytes()),'changed_functions':gate['changed_functions'],'changed_files':gate['changed_files'],'unchanged_members':gate['unchanged_files'],'instruction_delta':gate['instruction_delta'],'block_delta':gate['block_delta'],'full_original64_and14':True,'first_backward_values':{'root':[2,0,2,0],'view':[2,2],'output':[2,2]},'second_backward_values':{'root':[4,0,4,0],'view':[4,4],'output':[4,4]},'records':traces,'executed_original_functions':len(calls),'remaining':['remaining original captured cases and malformed-state regressions','complete final public-lease release and audit','original native112 and16MiB machine gate'],'SOURCE_executed':False,'native_executed':False,'full_copy112_executed':False,'production_capacity_and_resource_limits_not_changed':True,'local_second_backward_budget':{'cpu_seconds':115,'alarm_seconds':120,'as_bytes':2048<<20}}
 put(OUT/'MILESTONE.json',enc(milestone));add('MILESTONE.json',OUT/'MILESTONE.json');add('PREPARE_MILESTONE_V2_FIXED.py',Path(__file__).resolve())
 assert len({x['name']for x in rows})==len(rows)
 put(OUT/'REQUEST.json',enc(rows));print(json.dumps({'files':len(rows),'bytes':sum(x['bytes']for x in rows),'traces':len(traces),'executed_original_functions':len(calls),'directory':str(OUT)}))
if __name__=='__main__':main()
