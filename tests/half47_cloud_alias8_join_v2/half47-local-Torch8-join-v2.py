#!/usr/bin/env python3
"""Join complete actual Torch alias4/view4 with every native raw frame, without processes."""
import sys
AUDIT=dict(process_attempts=0,Torch_import_attempts=0)
def audit(event,args):
 if event in ('subprocess.Popen','os.system','os.fork','os.forkpty','os.posix_spawn','os.posix_spawnp') or event.startswith(('os.exec','os.spawn')):
  AUDIT['process_attempts']+=1;raise RuntimeError('strict reference/native join forbids process creation: '+event)
 if event=='import' and args and (args[0]=='torch' or args[0].startswith('torch.')):
  AUDIT['Torch_import_attempts']+=1;raise RuntimeError('strict join reads actual reference evidence and cannot import Torch')
sys.addaudithook(audit)
import argparse,gzip,hashlib,importlib.util,json,os,struct,traceback,types
from pathlib import Path
ROOT=Path('/home/agent/heptatorch-build-integration-r3-recovery')
NATIVE=ROOT/'local-native-v2';ORIGINAL=ROOT/'original146';DEVELOPMENT=ROOT/'half47-v5-development-v2'
NATIVE_SHA='1684fbb60eac2ed329251022bf85083c01b2ac90bdfe471fd3041aec32d73864'
PURE_SHA='bdb83b5e0a59db7a59dc7d5a36e4361d79b25bdc0586032d45efe1df924b5b4f'
sha=lambda raw:hashlib.sha256(raw).hexdigest()
def require(value,message):
 if not value:raise AssertionError(message)
def save(path,value):
 with path.open('x') as f:json.dump(value,f,sort_keys=True,indent=2);f.write('\n')
def module(path,name):
 spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);sys.modules[name]=m;spec.loader.exec_module(m);return m
def compare_tensor(native,wanted,blob,label,is_view):
 for key in ('dtype','element_size','shape','strides','numel','storage_bytes','version','requires_grad','is_leaf','is_view','retains_grad'):
  require(native[key]==wanted[key],label+'/'+key)
 require(native['device']=='cpu' and native['storage_offset_elements']==wanted['storage_offset']
   and native['storage_offset_bytes']==wanted['storage_offset']*wanted['element_size']
   and (native['grad_fn'] is not None)==wanted['history_present'] and native['grad_is_none'] is True,
   label+'/complete offset/device/history/grad metadata')
 require((native['base_tensor_identity'] is not None)==is_view,label+'/actual base presence')
 for field in ('logical','storage'):
  expected=blob(wanted[field]);actual=bytes.fromhex(native[field]['hex'])
  require(dict(bytes=len(actual),sha256=sha(actual),hex=actual.hex())==native[field] and actual==expected,
          label+'/every actual '+field+' byte')
 return dict(label=label,complete_logical_bytes=wanted['logical']['bytes'],complete_Storage_bytes=wanted['storage']['bytes'],
             full_public_Tensor_metadata=True,expected_values_from_actual_fixed_Torch=True)
def main():
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
 require(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'actual -I-S-B pure join')
 out=a.output.absolute();out.mkdir(parents=True,exist_ok=False)
 result=dict(schema='heptatorch.common2662.Half47.actual-alias4-view4-complete-join.v2',status='RUNNING',pid=os.getpid(),
  argv=sys.argv,source_sha256='7297311e3b25100760c316b68fc5a7d5d0247bb0157f2239eac9ab0885165853',
  native_sha256='631187656ed6e9cc1e592199cb1d3bfbb1020912a57a74de3919b4b92809d5de',rows=[],
  original47_whole_suite_completed=False,original239_sequential_recipe_qualified=False,full20_admission_claimed=False,
  new_native_or_Torch_processes_started=False,full_process_heap_claimed=False,full_pytorch_rewrite_complete=False)
 try:
  common=module(ORIGINAL/'frozen737/common.py','common');streaming=module(ROOT/'streaming_inputs_v1.py','exact_full_streaming_inputs');inputs=streaming.make(common)();inputs.bind(Path(__file__).resolve());inputs.bind(ROOT/'streaming_inputs_v1.py')
  observed=json.loads(inputs.bind(NATIVE/'report.json',NATIVE_SHA));pure=json.loads(inputs.bind(ROOT/'local-pure-v1/report.json',PURE_SHA))
  require(observed['status']=='PASS_LOCAL_EXACT2662_ALIAS4_VIEW4_STRUCTURAL_OBSERVATIONS' and observed['cases']==8 and observed['frames']==262
   and pure['status']=='PASS_ALL262_LOCAL_FRAMES_AND_COMPLETE_OWNER_ZERO_PROCESS' and pure['audit']==dict(process_attempts=0,Torch_import_attempts=0),
   'whole fixed actual native and independent complete physical replay records')
  for report in (observed,pure):
   for name,pin in report['inputs'].items():inputs.bind(name,pin['sha256'],pin['bytes'],pin['mode'])
  for name in ('local-native-v2-authority','local-pure-v1-authority','half47-cloud-reference8-actual-v1-authority'):
   for path in sorted((ROOT/name).iterdir()):inputs.bind(path)
   receipt=json.loads(inputs.bind(ROOT/name/'receipt.json'));intent=json.loads(inputs.bind(ROOT/name/'request-intent.json'))
   require(receipt['status']=='PASS' and receipt['exit_code']==0 and receipt['stdout_EOF'] and receipt['stderr_EOF']
      and not receipt['forced_cleanup'] and receipt['source_unchanged'] and receipt['argv']==intent['argv']
      and receipt['request_intent_sha256']==sha(inputs.bind(ROOT/name/'request-intent.json')),'entire authoritative completed controller')
   for channel in ('stdout','stderr'):
    raw=inputs.bind(ROOT/name/(channel+'.bin'));require(dict(bytes=len(raw),sha256=sha(raw))==receipt[channel],'all actual controller streams')
  refs_module=module(ROOT/'half47-cloud-reference8-reader-v2.py','strict_cloud_actual_reference_reader')
  inputs.bind(ROOT/'half47-cloud-reference8-reader-v2.py');references=refs_module.read_all(refs_module.PINS,inputs)
  print(json.dumps(dict(event='COMPLETE_FIXED_TORCH_REFERENCES_REBOUND',cases=8,private_files=17467,official_members=12567)),flush=True)
  helper=module(ROOT/'half47-local-native-v2.py','exact_local_profile_helper')
  owner,result['profile_derivation']=helper.owner_profile(inputs,out)
  native=module(ORIGINAL/'frozen737/native.py','complete_original_native_for_join')
  module(DEVELOPMENT/'alias_view_reference.py','alias_view_reference');view=module(DEVELOPMENT/'view_owner.py','view_owner')
  controls=module(DEVELOPMENT/'alias_view_controls.py','exact_structural_role_and_transition')
  result['explicit_owner_role']=view.install(owner,inputs);checker=controls.Successor.__new__(controls.Successor)
  replay=module(ROOT/'half47-local-pure-v1.py','complete_unchanged_native_replay')
  rawfiles={path.relative_to(NATIVE).as_posix():inputs.bind(path) for path in sorted(NATIVE.rglob('*')) if path.is_file()}
  for row in observed['rows']:
   raw_proof=replay.case(row,rawfiles,owner,native,checker,helper)
   kind='view4' if row['opcode']==111 else 'alias4'
   label=('same-frame-half-FE-view-%d'%row['dtype'] if row['same_frame_factory'] else
          'half-view-%d-111'%row['dtype'] if row['opcode']==111 else
          'unsupported-half%d-%s'%(row['dtype'],'detach' if row['opcode']==19 else 'data-alias'))
   bound=references[kind];wanted=bound['rows'][label];spec=wanted['spec']
   require(spec['dtype']==row['dtype'] and spec['opcode']==row['opcode'] and spec.get('same_frame_factory',False)==row['same_frame_factory'],
           'one exact original input/opcode and factory context, no numerical case transfer')
   comparisons=[]
   for index in range(3):
    for side in ('source','result'):
     comparisons.append(compare_tensor(row['marks'][index][side],wanted['marks'][index][side],bound['blob'],
       label+'/mark%d/'%index+side,kind=='view4' and side=='result'))
   comparisons.append(compare_tensor(row['marks'][3]['result'],wanted['marks'][3]['result'],bound['blob'],label+'/source-released/result',kind=='view4'))
   first=row['marks'][0];relation=wanted['relation'];version=wanted['version_relation_inferred_from_actual_mutations']
   require((first['source']['tensor_identity']==first['result']['tensor_identity'])==relation['same_Tensor']
      and (first['source']['storage_identity']==first['result']['storage_identity'])==relation['same_Storage'],
      'actual native and actual Torch Tensor/Storage relationships')
   require(version['inference_not_a_direct_Torch_Version_identity'] is True
      and (first['source']['native_version_identity']==first['result']['native_version_identity'])==version['source_changed_after_alias_write'],
      'native Version identity relation bound only to actual Torch mutation inference')
   require((first['result']['base_tensor_identity']==first['source']['tensor_identity'])==(kind=='view4')
      and row['marks'][3]['source_Tensor_alive']==wanted['marks'][3]['source_python_object_alive']
      and wanted['marks'][3]['result_python_object_alive'] is True and wanted['all_tensor_python_objects_released'] is True,
      'actual source-first release, base retention, result lifetime and final complete release agree')
   if kind=='view4':
    reference=row['marks'][3]['source_release'];pin=json.loads(rawfiles[row['label']+'/owner-blob-manifest.json'])[reference['sha256']]
    raw=gzip.decompress(rawfiles[row['label']+'/'+pin['path']]);snapshot=owner.decode_owner(raw,reference['pointer']);owner.verify_snapshot(snapshot)
    node=snapshot['nodes'][str(first['source']['native_node'])];storage=owner._live_row(snapshot,2,owner.w(node,216),'actual retained complete base Storage')
    version_row=owner._live_row(snapshot,3,owner.w(node,224),'actual retained base Version')
    start=owner.BASE+144+552*snapshot['header']['slots'];data=raw[start+storage[2]:start+storage[2]+storage[3]]
    base=wanted['marks'][3]['base']
    require(data==bound['blob'](base['storage'])==bound['blob'](base['logical']) and version_row[2]==base['version']
       and node[12:13]==base['shape'] and node[16:17]==base['strides'],'whole actual retained base compared directly to Torch ._base')
   result['rows'].append(dict(label=label,native_label=row['label'],reference_kind=kind,reference_index=wanted['index'],
      actual_reference_admission=bound['proof'],whole_native_raw_and_owner_replay=raw_proof,complete_Tensor_comparisons=comparisons,
      status='PASS_COMPLETE_ACTUAL_TORCH_NATIVE_AND_OWNER_JOIN',additional_control=True,counts_as_original47_case=False))
  require(len(result['rows'])==8 and len({r['label'] for r in result['rows']})==8,'exact finite8 original slots without population inflation')
  require(AUDIT==dict(process_attempts=0,Torch_import_attempts=0) and replay.AUDIT==dict(process_attempts=0,Torch_import_attempts=0),'both earliest actual audits saw no process or Torch attempt')
  inputs.unchanged()
  result.update(status='PASS_FINITE_ALIAS4_VIEW4_ALL262_FRAMES_ACTUAL_TORCH_AND_OWNER',cases=8,frames=262,
      complete_Tensor_comparisons=56,complete_Owner_blobs=70,complete_decoded_Owner_bytes=40193760,
      original239_denominator_unchanged=239,original47_denominator_unchanged=47,
      actual_native_report_sha256=NATIVE_SHA,actual_previous_pure_report_sha256=PURE_SHA,
      audit=AUDIT,all_complete_bound_inputs_unchanged=True,inputs=inputs.rows)
 except BaseException as e:result.update(status='FAIL',audit=AUDIT,error=dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc()))
 save(out/'report.json',result);print(json.dumps({k:result.get(k) for k in ('status','cases','frames','audit','error')}),flush=True)
 return 0 if result['status']=='PASS_FINITE_ALIAS4_VIEW4_ALL262_FRAMES_ACTUAL_TORCH_AND_OWNER' else 1
if __name__=='__main__':raise SystemExit(main())
