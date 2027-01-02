#!/usr/bin/env python3
"""Whole original archive and pure fixed-cohort re-audit; never execute native, VM or Torch."""
import argparse,base64,binascii,hashlib,io,json,os,resource,runpy,signal,stat,struct,time,types,zipfile,zlib
from pathlib import Path,PurePosixPath
COHORTS={'exponential12':(12,105,'EXPONENTIAL','CHECK_NATIVE_EXPONENTIAL12.v2.py'),'rrelu18':(18,52,'RRELU','CHECK_RRELU.v2.py'),'steplr6':(6,47,'STEPLR','CHECK_NATIVE_STEPLR6.v1.py'),'steplr8':(8,81,'STEPLR','CHECK_NATIVE_STEPLR8.v2.py')}
IMAGE=(16384000,'dc7da3f55fe58a7ce9512760f89ce2d5bc2e5426822659d5fe13f6cb2f94e9c4')
RUNTIME=(16237479,'240d43410815cfb9c57d0c18c70e176330b4a2b5bcec9bf3c1fc62978e9d74b7')
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
def enc(v):return(json.dumps(v,indent=2,sort_keys=True,allow_nan=False)+'\n').encode()
def put(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb')as f:assert f.write(b)==len(b)
 assert p.read_bytes()==b
def safe(s):
 p=PurePosixPath(s);assert s==p.as_posix()and not p.is_absolute()and '..'not in p.parts and '\\'not in s;return p
def main():
 ap=argparse.ArgumentParser(allow_abbrev=False);ap.add_argument('--frozen',type=Path,required=True);ap.add_argument('--index-sha256',required=True);ap.add_argument('--output',type=Path,required=True);a=ap.parse_args()
 resource.setrlimit(resource.RLIMIT_CPU,(60,60));resource.setrlimit(resource.RLIMIT_AS,(512<<20,512<<20));signal.alarm(90);os.nice(max(0,19-os.nice(0)));start,cpu=time.monotonic(),time.process_time()
 assert a.output.is_absolute()and not a.output.exists();a.output.mkdir(parents=True)
 raw=(a.frozen/'INDEX.json').read_bytes();assert pin(raw)['sha256']==a.index_sha256;index=json.loads(raw);assert index['schema']=='heptatorch.d7.recovered-complete-custody-index.v1'and index['status']=='PASS_COMPLETE_BYTE_CUSTODY'
 name=index['name'];cases,stages,kind,workername=COHORTS[name];parts=[];offset=0
 for i,row in enumerate(index['parts']):
  b=(a.frozen/safe(row['path'])).read_bytes();assert pin(b)==row['content'];p=json.loads(b);assert p['index']==row['index']==i and p['offset']==row['offset']==offset
  body=base64.b64decode(p['base64'],validate=True);assert pin(body)==p['content']==row['decoded'];parts.append(body);offset+=len(body)
 carrier=b''.join(parts);del parts;assert pin(carrier)==index['archive'];tail=struct.unpack_from('<IHHHHIIH',carrier,len(carrier)-22);population=index['ZIP_members']
 assert tail[:5]==(0x06054b50,0,0,population,population)and tail[-1]==0 and tail[5]+tail[6]==len(carrier)-22
 with zipfile.ZipFile(io.BytesIO(carrier))as z:
  infos=z.infolist();assert len(infos)==len(set(z.namelist()))==population and z.start_dir==tail[6]
  mb=z.read('MANIFEST.json');assert pin(mb)==index['manifest'];m=json.loads(mb);assert m['name']==name and m['cohort']==dict(cases=cases,stages=stages)and m['original_native_session']==index['original_native_session']
  records={r['path']:r for r in m['records']};assert len(records)==index['logical_files']==population-1 and set(z.namelist())==set(records)|{'MANIFEST.json'}
  cursor=0
  for zi in sorted(infos,key=lambda v:v.header_offset):
   safe(zi.filename);assert zi.header_offset==cursor and not zi.is_dir()and zi.flag_bits==0
   h=struct.unpack_from('<IHHHHHIIIHH',carrier,cursor);assert h[0]==0x04034b50 and h[2]==0 and h[3]==zi.compress_type and(h[6],h[7],h[8])==(zi.CRC,zi.compress_size,zi.file_size)
   ns=cursor+30;assert carrier[ns:ns+h[9]]==zi.filename.encode();cs=ns+h[9]+h[10];ce=cs+zi.compress_size;assert ce<=z.start_dir;c=carrier[cs:ce]
   if zi.compress_type==8:
    d=zlib.decompressobj(-15);b=d.decompress(c,zi.file_size+1)+d.flush();assert d.eof and not d.unused_data and not d.unconsumed_tail
   else:assert zi.compress_type==0;b=c
   assert len(b)==zi.file_size and binascii.crc32(b)&0xffffffff==zi.CRC and z.read(zi.filename)==b
   if zi.filename=='MANIFEST.json':assert b==mb
   else:
    r=records[zi.filename];assert pin(b)==r['content']and '%08x'%zi.CRC==r['CRC32'];mode=int(r['physical']['st_mode']);assert stat.S_ISREG(mode)and zi.external_attr>>16==mode
    p=a.output/'restored'/safe(zi.filename);put(p,b);os.chmod(p,stat.S_IMODE(mode));assert pin(p.read_bytes())==r['content']
   cursor=ce
  assert cursor==z.start_dir and sum(i.file_size for i in infos)==index['expanded_bytes'];put(a.output/'ORIGINAL_MANIFEST.json',mb)
 root=a.output/'restored';controls=root/'controls';output=root/'execution/result';process=root/'execution/process';qraw=(controls/'REQUEST.json').read_bytes();q=json.loads(qraw)
 assert(process/'REQUEST.json').read_bytes()==qraw and q['cohort']==dict(cases=cases,stages=stages)
 helper=controls/'PROC_EXIT_NATIVE_HELPERS.v2.py';assert pin(helper.read_bytes())==dict(bytes=43508,sha256='1fffb931430480a70c57d31b1c4974c50eac401b2048572feb4fb87dcf6b4c13',git_blob_sha='3bab5a762ac47b6c0f9d614cf5bcb8d5fbed8e73')
 worker=controls/workername;assert pin(worker.read_bytes())==q['worker']['content'];W=runpy.run_path(str(worker),run_name='pure_recovered_wire_stage_reader');P=types.SimpleNamespace(**runpy.run_path(str(helper),run_name='pure_original_stream_helpers'))
 native=json.loads((output/'REPORT.json').read_bytes());reference=json.loads((root/'external/REFERENCE_REPORT.json').read_bytes());nt=json.loads((process/'TERMINAL.json').read_bytes());plan=json.loads((root/'external/PLAN.json').read_bytes())
 assert native['status']==q['expected_worker_status']and reference['Torch_executed']is True and len(native['cases'])==len(reference['cases'])==len(plan['cases'])==cases
 assert native['completed_cases']==native['passed_cases']==reference['completed_cases']==reference['passed_cases']==cases and native['completed_stages']==reference['completed_stages']==stages
 assert native['ordinary_public_API_only']is True and native['Torch_executed']is False and native['source_VM_executed']is False and native['observed_original_resource_bounds']is True
 assert native['observed_aggregate_CPU_seconds']<=90 and native['wall_seconds']<=120 and native['whole_inputs_before']==native['whole_inputs_after']
 assert nt['status']=='PASS_COMPLETE_REQUESTED_COHORT_AND_ORIGINAL_TERMINAL'and nt['exit_code']==0 and nt['stdout_EOF']is True and nt['stderr_EOF']is True and nt['cleanup_complete']is True and nt['protocol_pass']is True
 assert nt['whole_worker_result_pass']and nt['actual_child_CPU_seconds']<=90 and nt['final_readback_within_original_outer_bound']and nt['complete_final_readback_elapsed_seconds']<=150
 assert nt['worker_report']==pin((output/'REPORT.json').read_bytes())and nt['request']==pin(qraw)
 for stream in('stdout.original.log','stderr.original.log'):assert pin((process/stream).read_bytes())==nt[stream]
 binding=json.loads((root/'external/NATIVE_IMAGE_BINDING.json').read_bytes());machine=json.loads((root/'provenance/HISTORICAL_MACHINE_REPORT.json').read_bytes())
 assert binding['schema']=='heptatorch.integrated240d4341.restored-native-image-binding.v1'and binding['status']=='PASS_COMPLETE_NEW_SOURCE_RELEASE_AND_ORIGINAL_NATIVE_ARCHIVE_READBACK'
 assert(binding['runtime']['content']['bytes'],binding['runtime']['content']['sha256'])==RUNTIME and(binding['image']['content']['bytes'],binding['image']['content']['sha256'])==IMAGE
 assert binding['source_counts']==dict(functions=4671,blocks=45335,instructions=215204,units_planned=64)and binding['original14_limits']==P.ORIGINAL14
 assert binding['completed_native_processes_this_recovery']==0 and binding['machine_execution_this_recovery']is False and binding['original_physical_identity_inherited']is False and binding['native_application_execution_inherited']is False
 assert binding['historical_native_build']['completed_native_processes']==65 and binding['historical_native_build']['objects_reused']is False
 assert len(binding['checked_inputs'])==348 and len(binding['whole64_objects'])==64 and binding['installed_source_members']==113 and binding['installed_client_members']==16 and binding['restored_original_native_members']==204
 assert machine['status']=='PASS_ALL64_DIAGNOSTIC_MACHINE_READBACK_ONLY'and machine['units_decoded']==64 and machine['imported_call_occurrences']==27476 and machine['original14_limits']==binding['original14_limits']
 assert machine['native']['sha256']==IMAGE[1]and pin((root/'provenance/HISTORICAL_MACHINE_REPORT.json').read_bytes())==binding['historical_machine_report']['content']
 cm=json.loads((root/'external/CLIENT_MANIFEST.json').read_bytes());assert len(cm)==16 and set(cm)=={p.relative_to(root/'client/heptatorch').as_posix()for p in(root/'client/heptatorch').rglob('*.py')}
 for name_,want in cm.items():assert pin((root/'client/heptatorch'/safe(name_)).read_bytes())==want
 wr=json.loads((controls/'COMPLETE_WORKER_RELATION.json').read_bytes());forward=wr['original']['text']
 for e in wr['edits']:assert forward.count(e['before'])==1;forward=forward.replace(e['before'],e['after'])
 assert forward.encode()==worker.read_bytes();reverse=forward
 for e in reversed(wr['edits']):assert reverse.count(e['after'])==1;reverse=reverse.replace(e['after'],e['before'])
 assert reverse==wr['original']['text']and reverse.encode()==(controls/'ORIGINAL_WORKER.py').read_bytes()
 if name=='rrelu18':
  C=types.SimpleNamespace(**runpy.run_path(str(controls/'JOIN_COMMON.py'),run_name='pure_rrelu_stage_helpers'));assert native['native_HIA_executed']is True and native['final_children']==[]and reference['status']=='PASS_ACTUAL_FIXED_TORCH_ALL18_RRELU_CASES'
  assert native['source_binding']['content']==pin((root/'external/NATIVE_IMAGE_BINDING.json').read_bytes())
 else:
  assert W['IMAGE']==IMAGE and W['RUNTIME']==RUNTIME and native['native_executed']is True and native['final_direct_children']==[]and native['damaged_Owner_or_malformed_wire_tests']is False
  assert reference['status']=='PASS_ACTUAL_FIXED_TORCH_'+kind+'_REFERENCE'and reference['HIA_executed']is False and P.strict_equal(native['image_binding'],binding)
  for arg,body in(('PLAN',root/'external/PLAN.json'),('REFERENCE',root/'external/REFERENCE_REPORT.json')):assert W[arg]==(len(body.read_bytes()),pin(body.read_bytes())['sha256'])
 proof=[];observed_stages=frames=schedules=updates=audits=rrelu_calls=backwards=0
 for actual,expected,spec in zip(native['cases'],reference['cases'],plan['cases']):
  assert actual['case']==expected['case']==spec['case']and P.strict_equal(actual['spec'],expected['spec'])and P.strict_equal(actual['spec'],spec)
  assert P.strict_equal(json.loads((output/('case-%02d.RESULT.json'%actual['case'])).read_bytes()),actual)and len(actual['stages'])==len(expected['stages'])
  if name=='rrelu18':
   assert actual['finished_observation_and_close']is True and actual['remaining_children']==[] and actual['status']=='PASS_ACTUAL_NATIVE_RRELU_CASE'
   for lhs,rhs in zip(actual['stages'],expected['stages']):assert lhs['label']==rhs['label']and C.differences(lhs['observation'],rhs['observation'])==[]and lhs['differences']==[]
   assert C.differences(actual['module'],expected['module'])==[]and C.differences(actual['warnings'],expected['warnings'])==[]
   wire=W['audit_wire'](C,P,output/('case-%02d.trace'%actual['case']),actual,binding['image']['content']);rrelu_calls+=len(wire['rrelu_calls']);backwards+=len(wire['backwards'])
  else:
   assert actual['finish_ok']is True
   for lhs,rhs in zip(actual['stages'],expected['stages']):assert W['differences'](lhs,rhs)==[]
   wire=W['audit_trace'](P,output/('case-%02d'%actual['case']),actual);schedules+=len(wire['scheduler_commands']);updates+=len(wire['SGD_updates'])
  assert P.strict_equal(wire,actual['wire']);observed_stages+=len(actual['stages']);frames+=wire['frames'];audits+=len(wire['public53_frames']);proof.append(dict(case=actual['case'],stages=len(actual['stages']),wire=wire,all_type_sensitive_complete_stages_equal=True))
 assert observed_stages==stages==audits and frames==native['frames']and audits==native['public53_successes']
 if name=='rrelu18':assert rrelu_calls==18 and backwards==16
 else:assert(schedules,updates)==tuple(native[k]for k in('scheduler_commands','SGD_updates'))
 complete=dict(schema='heptatorch.d7.recovered-independent-complete-wire-stage-proof.v1',name=name,cases=proof,stages=stages,frames=frames,scheduler_commands=schedules,SGD_updates=updates,rrelu_calls=rrelu_calls,backwards=backwards,public53_successes=audits,original_native_session=index['original_native_session'],new_native_Torch_VM_execution=False);put(a.output/'COMPLETE_READONLY_WIRE_STAGE_PROOF.json',enc(complete))
 elapsed,total=time.monotonic()-start,time.process_time()-cpu;assert elapsed<=90 and total<=60
 report=dict(schema='heptatorch.d7.recovered-independent-complete-readback.v1',status='PASS_COMPLETE_BYTES_FIXED_STAGES_AND_WIRE',name=name,archive=index['archive'],manifest=index['manifest'],logical_files=index['logical_files'],ZIP_members=population,expanded_bytes=index['expanded_bytes'],all_CRC_SHA_Git_DEFLATE_EOF_full_readback=True,all_type_sensitive_stages_equal=True,stages=stages,frames=frames,scheduler_commands=schedules,SGD_updates=updates,rrelu_calls=rrelu_calls,backwards=backwards,public53_successes=audits,CPU_seconds=total,wall_seconds=elapsed,limits=dict(CPU=60,wall=90,AS=512<<20),original_physical_identity_inherited=False,original_native_session=index['original_native_session'],model_native_Torch_executed=False)
 put(a.output/'REPORT.json',enc(report));signal.alarm(0);print(json.dumps(report,sort_keys=True))
if __name__=='__main__':main()
