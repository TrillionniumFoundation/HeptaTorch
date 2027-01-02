#!/usr/bin/env python3
"""Whole-read one completed MACHINE64 proof and bind it to the same admitted image."""
import argparse, hashlib, importlib.util, json, os, resource, signal, time, traceback, zlib
from pathlib import Path
D=Path("/home/qq/HeptaTorch-work/source-adagrad-f64-native17-r71-v1")
R=Path("/home/qq/HeptaTorch-work/root-dc5a9f6b-native-r70-v1")
M=R/'machine-controls-v1/result'
FIXED={
 'machine-controls-v1/process-v1/TERMINAL.json': [
  882,
  '00467165f20dddb91122103b45c9f5bf35efa06f9bebda512eb0bcf8f7854f22'
 ],
 'machine-controls-v1/process-v1/REQUEST.json': [
  571,
  '74c7a1a805a16f46d83c0c2e4533c9aa8e06e3f9dd86b209f362fb67a4fa0e06'
 ],
 'machine-controls-v1/process-v1/stdout': [
  702,
  '11b55b9cfd3851384bffa5f650cd2d4b34891b73f87b21074fe4e6d6bbbcb62b'
 ],
 'machine-controls-v1/process-v1/stderr': [
  0,
  'e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855'
 ],
 'machine-controls-v1/result/REPORT.json': [
  150327,
  '437d2cf6a294b46605a4196975a36f2ecac2825621972d5495c60b468772d205'
 ],
 'machine-controls-v1/result/COMPLETE_CURRENT_IMAGE_STARTUP_STACK.json': [
  98776,
  '9be1c70c190955bdd009e093e7aedd4c979485108a0175024692484e874f3f6c'
 ],
 'machine-controls-v1/result/CANONICAL_SOURCE_INDEX.json': [
  36655,
  'd4dc8c95eaacc8820266e1be92da706b86d6a136517a5c6a30b5e0e1f99090f7'
 ],
 'machine-controls-v1/RUN_MACHINE64.py': [
  17751,
  'e458323892a16dd2e694d4998c2b27b8100fe569e5c3c060619e7a5f96c0adc8'
 ],
 'machine-controls-v1/result/COMPLETE64_MACHINE_STACK_PROOF.json.zlib': [
  430996,
  'e279606ac3fbf874efab394261851cf708c165af868a4351ad10b27c07d99232'
 ]
}
BASE_PIN=(263597,'400ec812d7dc024c08be2c291919b5199d6fcc46df3a6accecafdf0b63fb24d7')
DECODED=(4239297,'64cb63e7a2c526987cb850a5086617030536d17f2296f12dcfec7d3d8f4c53a2')
COUNTS=dict(functions=4727,blocks=45815,instructions=217659,units_planned=64)
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def equal(a,b):return enc(a)==enc(b)
def put(p,b):
 with p.open('xb')as f:need(f.write(b)==len(b),'complete exclusive output')
 need(p.read_bytes()==b,'whole readback')
def role(row):return dict(path=row['path'],bytes=row['content']['bytes'],sha256=row['content']['sha256'])
def main():
 ap=argparse.ArgumentParser(allow_abbrev=False);ap.add_argument('--output',type=Path,required=True);a=ap.parse_args();a.output.mkdir(parents=True,exist_ok=False)
 resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));signal.alarm(15);os.nice(max(0,19-os.nice(0)))
 start,cpu=time.monotonic(),time.process_time();report=dict(schema='heptatorch.adagrad-f64.dc5a9f6b.complete-machine-admission.v1',status='FAIL',native_executed=False,Torch_executed=False,HIA_VM_executed=False,machine_reexecuted=False,application_qualification=False,aggregate_cgroup_qualification=False)
 try:
  hp=D/'controls/PROC_EXIT_NATIVE_HELPERS.v2.py';hb=hp.read_bytes();need((len(hb),pin(hb)['sha256'])==(43508,'1fffb931430480a70c57d31b1c4974c50eac401b2048572feb4fb87dcf6b4c13'),'whole original helper')
  sp=importlib.util.spec_from_file_location('adagrad_machine_join_helpers',hp);P=importlib.util.module_from_spec(sp);exec(compile(hb,str(hp),'exec'),P.__dict__)
  inputs={}
  def bind(p,want=None):
   r=P.binding(p,want);need(str(p)not in inputs or inputs[str(p)]==r,'same actual input identity');inputs[str(p)]=r;return r
  basepath=R/'native-binding-v1/NATIVE_IMAGE_BINDING.json';baserow=bind(basepath,BASE_PIN);base=json.loads(basepath.read_bytes())
  need(base['schema']=='heptatorch.exactdc5a9f6b.native65-image-binding.v1'and base['status']=='PASS_READONLY_COMPLETE_NEW_SOURCE_NATIVE65_BINDING'and equal(base['source_counts'],COUNTS),'complete prior source/native admission')
  need((base['runtime']['content']['bytes'],base['runtime']['content']['sha256'])==(16441535,'dc5a9f6b29c0acc4514cd71f981a2ef92757bf8cda1393d7845039089cbd45b9')and(base['profile']['content']['bytes'],base['profile']['content']['sha256'])==(50390,'541738d638b83827f8eb5f4bd6911e2b9feed6e39662605d0fb5c31816e78613'),'complete exact candidate source/profile role')
  for r in base['checked_inputs']:
   need(equal(bind(Path(r['path']),(r['content']['bytes'],r['content']['sha256'])),r),'same previous full65 physical input as canonical exact JSON')
  bind(hp);bind(Path(__file__).resolve())
  raw={}
  for rel,want in FIXED.items():bind(R/rel,want);raw[rel]=(R/rel).read_bytes()
  terminal=json.loads(raw['machine-controls-v1/process-v1/TERMINAL.json']);request=json.loads(raw['machine-controls-v1/process-v1/REQUEST.json']);stdout=json.loads(raw['machine-controls-v1/process-v1/stdout'])
  q=json.loads(raw['machine-controls-v1/result/REPORT.json'])
  need(terminal['schema']=='heptatorch.local.machine64-readback.actual-terminal.v1'and terminal['status']=='PASS'and terminal['exit_code']==0 and terminal['wait_returned']is True and terminal['stdout_EOF']is True and terminal['stderr_EOF']is True and terminal['timed_out']is False and terminal['actual_resources_pass']is True,'actual original complete MACHINE terminal')
  need(terminal['elapsed_seconds']<=600 and terminal['aggregate_cgroup_qualification']is False,'preserved diagnostic resource scope')
  for k in ('stdout','stderr'):
   b=raw['machine-controls-v1/process-v1/'+k];need(equal(terminal[k],dict(bytes=len(b),sha256=pin(b)['sha256'])),'actual terminal full stream '+k)
  rb=raw['machine-controls-v1/process-v1/REQUEST.json'];need(equal(terminal['request'],dict(bytes=len(rb),sha256=pin(rb)['sha256'])),'same original request')
  need(request['wall_seconds']==600 and request['RLIMIT_AS_bytes']==4294967296 and request['nice']==19 and request['cpu_seconds']is None and request['observed_RLIMIT_CPU']==[-1,-1]and request['aggregate_cgroup_qualification']is False,'unaltered actual MACHINE limits')
  need(request['argv'][-1]==str(R/'machine-controls-v1/RUN_MACHINE64.py')and request['argv'][1:4]==['-I','-S','-B'],'exact actual reader command')
  bind(R/'machine-controls-v1/RUN_MACHINE_ONCE.py',(request['wrapper']['bytes'],request['wrapper']['sha256']))
  need(q['status']==stdout['status']=='PASS_ALL64_DIAGNOSTIC_MACHINE_READBACK_ONLY'and q['error']is None and q['units_decoded']==stdout['units_decoded']==64,'same full64 actual report')
  need(equal(stdout['report'],role(inputs[str(M/'REPORT.json')])),'stdout names this exact complete report')
  handoff=stdout['handoff'];bind(Path(handoff['path']),(handoff['bytes'],handoff['sha256']))
  required=('all110_files_fully_read','all113_package_versions_rechecked','all14_limits_unchanged','all64_call_matrices_recomputed','all64_machine_frames_decoded','all65_products_fully_read','all_inputs_unchanged','all_new_metadata_versions_unchanged','complete_actual_header_HIA_model_replayed','original65_process_records_fully_verified','whole_stack_longest_path_recomputed')
  need(all(q[k]is True for k in required),'all original complete-machine gates observed')
  need(q['native_application_execution']is False and q['hard_resource_qualification']is False and q['whole_Owner_qualification']is False and q['cgroup_qualification']is None,'no inherited application/Owner/aggregate claims')
  need(equal(q['original14_limits'],P.ORIGINAL14)and equal(q['original_limits'],P.ORIGINAL14),'all original14 exact')
  need(equal(q['expected_source_counts'],dict(functions=4727,blocks=45815,instructions=217659,unit_count=64,external_calls=27976))and q['imported_call_occurrences']==27976,'whole new source/import population')
  need(equal(q['native'],role(base['image']))and equal(q['original65'],role(base['original_build_report']))and equal(q['actual_local65_report'],role(base['original_native_outer_report'])),'same image/build/native65 roles')
  for path,r in q['watched_inputs'].items():
   need(path==r['path'],'exact watched path');bind(Path(path),(r['bytes'],r['sha256']))
  zd=raw['machine-controls-v1/result/COMPLETE64_MACHINE_STACK_PROOF.json.zlib'];z=zlib.decompressobj();data=z.decompress(zd,DECODED[0]+1)
  need(z.eof and not z.unused_data and not z.unconsumed_tail and(len(data),pin(data)['sha256'])==DECODED,'full proof exact length/hash/zlib EOF/no tail')
  proof=json.loads(data);need(equal(q['complete_machine_proof']['compressed'],role(inputs[str(M/'COMPLETE64_MACHINE_STACK_PROOF.json.zlib')]))and equal(q['complete_machine_proof']['decoded'],dict(bytes=DECODED[0],sha256=DECODED[1])),'whole compressed/decoded proof binding')
  need(equal(proof['native'],q['native'])and equal(proof['original_build'],q['original65'])and equal(proof['actual_local65_report'],q['actual_local65_report']),'proof agrees with all exact observed native roles')
  build=json.loads(Path(base['original_build_report']['path']).read_bytes())
  need(equal(proof['original_processes'],build['processes'])and len(proof['original_processes'])==65,'all65 complete records in proof')
  need(len(proof['units'])==64 and equal(proof['original_limits'],P.ORIGINAL14),'complete unit population and caps')
  need(proof['all64_call_matrices_recomputed']is True and proof['all64_machine_frames_decoded']is True,'actual proof original computation gates')
  total_calls=0;counts=dict(functions=0,blocks=0,instructions=0)
  for u,o,process in zip(proof['units'],base['whole64_objects'],build['processes']):
   need(u['name']==process['name']and equal(u['object'],role(o['object']))and equal(u['cold_source'],role(o['source'])),'all64 ordered actual machine/source/object joins')
   need(u['original_source']['bytes']==u['cold_source']['bytes']and u['original_source']['sha256']==u['cold_source']['sha256'],'whole source physical role content agreement')
   bind(Path(u['original_source']['path']),(u['original_source']['bytes'],u['original_source']['sha256']))
   need(u['decoded']['object_sha256']==u['object']['sha256'],'complete decoder exact object')
   total_calls+=u['imported_call_occurrences']
   for k in counts:counts[k]+=u['counts'][k]
  need(total_calls==27976 and equal(counts,q['whole_machine_counts']),'entire64 imported occurrence and machine count sums')
  reqpath=Path(base['image']['path']).parent/'link.request.bin';need(equal(proof['complete_link_payload'],dict(bytes=inputs[str(reqpath)]['content']['bytes'],sha256=inputs[str(reqpath)]['content']['sha256'])),'same complete64 link request')
  need(all(proof['complete_stack'][k]==v for k,v in q['stack'].items())and q['stack']['required_stack_bytes']==472176 and q['stack']['maximum_path_bytes']+4096==472176,'full original stack report join')
  startup=json.loads(raw['machine-controls-v1/result/COMPLETE_CURRENT_IMAGE_STARTUP_STACK.json'])
  need(equal(proof['complete_current_startup'],startup)and equal(q['complete_current_image_startup_stack'],role(inputs[str(M/'COMPLETE_CURRENT_IMAGE_STARTUP_STACK.json')])),'complete startup source proof agreement')
  header=bytes.fromhex(startup['complete_header_hex']);imagepath=Path(base['image']['path'])
  with imagepath.open('rb')as f:actual_header=f.read(len(header))
  need(header==actual_header and startup['whole_actual_HIA_header_executed']is True and startup['required_stack_bytes']==472176,'actual header bytes and original startup result')
  index=json.loads(raw['machine-controls-v1/result/CANONICAL_SOURCE_INDEX.json']);need(equal(proof['source_index'],q['source_index'])and equal(q['source_index'],role(inputs[str(M/'CANONICAL_SOURCE_INDEX.json')])),'same complete source index')
  need(equal(index['original_limits'],P.ORIGINAL14),'source index original caps')
  initial=list(inputs.values())
  for r in initial:need(P.binding(Path(r['path']))==r,'all actual source/machine/image/proof inputs stable at end')
  output=dict(base);output.update(schema='heptatorch.adagrad-f64.native65-image-binding.v1',source_original_binding_schema=base['schema'],source_original_binding=baserow,checked_inputs=initial,complete_machine64_actual_admission=True,machine64_source_and_image_bound=True,whole_machine_readback_claimed=True,machine64_complete_report=inputs[str(M/'REPORT.json')],machine64_terminal=inputs[str(R/'machine-controls-v1/process-v1/TERMINAL.json')],machine64_proof=inputs[str(M/'COMPLETE64_MACHINE_STACK_PROOF.json.zlib')],machine64_proof_decoded=dict(bytes=DECODED[0],sha256=DECODED[1]),machine64_units=64,machine64_imported_calls=total_calls,machine64_stack=q['stack'],machine64_actual_result_scope='Completed exact local machine readback, no aggregate cgroup or numerical/application qualification inherited')
  body=enc(output);put(a.output/'NATIVE_MACHINE_IMAGE_BINDING.json',body)
  report.update(status='PASS_COMPLETE_NATIVE65_MACHINE64_SAME_SOURCE_IMAGE_ADMISSION',base_binding=baserow,result_binding=pin(body),inputs=initial,whole_proof_decoded=pin(data),units=64,imports=total_calls,stack=q['stack'],original14_limits=P.ORIGINAL14)
 except BaseException as ex:report['failure']=dict(type=type(ex).__name__,message=str(ex),traceback=traceback.format_exc())
 report.update(CPU_seconds=time.process_time()-cpu,wall_seconds=time.monotonic()-start,limits=dict(CPU=10,wall=15,outer=20,AS=268435456,nice=19))
 if report['status'].startswith('PASS_')and(report['CPU_seconds']>10 or report['wall_seconds']>15):report['semantic_status']=report['status'];report['status']='FAIL_OBSERVED_ORIGINAL_RESOURCE_BOUND'
 put(a.output/'REPORT.json',enc(report));print(json.dumps({k:report.get(k)for k in('status','CPU_seconds','wall_seconds','units','imports','failure')}),flush=True)
 return 0 if report['status'].startswith('PASS_')else 1
if __name__=='__main__':raise SystemExit(main())
