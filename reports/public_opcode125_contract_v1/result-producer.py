#!/usr/bin/env python3
"""Read all nine retained failures and explain exact2350 opcode125's assigned contract."""
import hashlib
import json
from pathlib import Path
import re
import struct

B=Path('/data/heptatorch-26f138-recovery/native_gap')
OUT=B/'opcode125-contract-diagnosis-v2'
INPUT_ROOT=B/'opcode125-contract-diagnosis-v1'
SOURCE=Path('/data/heptatorch-26f138-shared2350-v2/paired-v1/native-first/runtime.hepta')
SOURCE_SHA='2b48bb6dfd8b71a9f0bb8eea3e2b19c95aed34873c42d9a8db4618193688cf2a'
NATIVE_SHA='f9e3001839932a2938efe893b2e62e23e7bfc0fcaa99dc8d042f2a80fc26896e'
INPUTS={
 'public2541':('public-diagnosis.json','e125115b5e332ea5edb858747d3baf7bf84052bf',5),
 'same5088':('same-diagnosis.json','61a3a1331d5577de5e9710b35fbee0ea80c1fb62',4),
}

def need(value,rule):
 if not value:raise ValueError(rule)

def pin(path):
 path=Path(path);before=path.stat();raw=path.read_bytes();after=path.stat()
 fields=lambda x:(x.st_dev,x.st_ino,x.st_size,x.st_mtime_ns,x.st_ctime_ns)
 need(not path.is_symlink() and fields(before)==fields(after) and len(raw)==before.st_size,'complete stable regular source bytes')
 return raw,dict(path=str(path),bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())

def frames(path,expected,magic_expected):
 raw,identity=pin(path)
 need(identity['bytes']==expected['bytes'] and identity['sha256']==expected['sha256'],'complete unchanged original framed stream')
 result=[];offset=0
 while offset<len(raw):
  need(offset+16<=len(raw),'complete original stream prefix')
  magic,length=struct.unpack_from('<8sQ',raw,offset);offset+=16
  need(magic==magic_expected and 32<=length<=len(raw)-offset,'complete original frame envelope')
  result.append(raw[offset:offset+length]);offset+=length
 need(offset==len(raw),'all original framed bytes through EOF')
 return result,identity

def main():
 need(not (OUT/'contract-audit.json').exists(),'new audit without replacing any old result')
 source,source_pin=pin(SOURCE);need(source_pin['sha256']==SOURCE_SHA and len(source)==7315323,'exact old2350 source only')
 native,native_pin=pin(SOURCE.parent/'heptatorch');need(native_pin['sha256']==NATIVE_SHA,'exact old2350 native only')
 text=source.decode();matches=list(re.finditer(r'^fn ([A-Za-z0-9_]+)\(',text,re.M))
 functions={m.group(1):text[m.start():matches[i+1].start() if i+1<len(matches) else len(text)] for i,m in enumerate(matches)}
 need(len(functions)==len(matches)==2350,'entire source has exactly2350 unique functions')
 index_raw,index_pin=pin(B/'opcode125-source-audit-v1/complete-functions-v2.json');index=json.loads(index_raw)
 need(index['source']==source_pin,'all extracted functions bind exact source')
 for row in index['functions']:
  raw=functions[row['name']].encode();need(len(raw)==row['bytes'] and hashlib.sha256(raw).hexdigest()==row['sha256'],'every extracted whole function identity')
  need(pin(row['path'])[0]==raw,'each extraction equals its entire original function')
 route=index['route'];need(route[0]=='command' and route[-1]=='softmin_protocol_previous_command','public command source path')
 for previous,current in zip(route,route[1:]):need('"function":"'+current+'"' in functions[previous],'every source call edge exists')
 router=functions['softmin_protocol_previous_command']
 need('bias_opcode:u64 = const() {"value":125}' in router and 'is_bias:bool = compare.eq(v6,bias_opcode)' in router,
      'opcode125 is explicitly assigned before the generic unknown-command fallback')
 need('block b138(' in router and '"function":"conv_bias_forward"' in router,'assigned opcode dispatches to convolution with bias')
 conv=functions['conv_bias_forward'];f32=functions['public_f32'];error=functions['terror']
 need('x:u64 = call(a,xpub) {"function":"public_f32"}' in conv and conv.index('x:u64 = call')<conv.index('w:u64 = call'),
      'source dtype admission occurs before later zero weight and bias handles')
 need('v12:u64 = call(v8,v10) {"function":"tensor_dtype"}' in f32 and 'v13:u64 = const() {"value":0}' in f32
      and 'v14:bool = compare.ne(v12,v13)' in f32 and 'v21:u64 = const() {"value":7}' in f32,
      'public_f32 rejects a non-F32 dtype with status7')
 need('v4:bool = compare.eq(v3,v2)' in error and 'branch v4 b1(v0,v1) b3(v0)' in error,
      'terror preserves the first nonzero error instead of replacing it with later invalid handles')
 originals=[];sessions=[];input_proofs={};total_frames=0
 for group,(filename,git_sha,population) in INPUTS.items():
  raw,identity=pin(INPUT_ROOT/filename);need(hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()==git_sha,'entire published original diagnostic Git identity')
  original=json.loads(raw);need(original['source_sha256']==SOURCE_SHA and original['native_sha256']==NATIVE_SHA
   and len(original['sessions'])==population and original['failures_reclassified'] is False,'same original failing population without reclassification')
  input_proofs[group]=identity|dict(git_blob=git_sha)
  for item in original['sessions']:
   requests,request_pin=frames(item['whole_request_stream']['path'],item['whole_request_stream'],b'HTOWNR01')
   responses,response_pin=frames(item['whole_response_stream']['path'],item['whole_response_stream'],b'HTOWNS01')
   need(len(requests)==len(responses)==len(item['frames']),'every request has its retained response')
   for number,(request,response,frame) in enumerate(zip(requests,responses,item['frames']),1):
    need(frame['frame']==number and len(request)==frame['request']['bytes'] and len(response)==frame['response']['bytes'],
     'whole original frame numbering and lengths')
    need(hashlib.sha256(request).hexdigest()==frame['request']['sha256'] and hashlib.sha256(response).hexdigest()==frame['response']['sha256'],
     'entire original frame bytes agree with previous independent diagnostic')
    need(request[:8]==b'HTORCH03' and response[:8]==b'HTORSP03','original protocol magic')
    n,declared,reserved=struct.unpack_from('<3Q',request,8)
    need(declared==len(request) and reserved==0 and 32+64*n<=len(request),'original complete command region')
    commands=[list(struct.unpack_from('<8Q',request,32+i*64)) for i in range(n)]
    need(commands==frame['commands'],'complete u64 commands without lossy integer conversion')
    version,records,status=struct.unpack_from('<3Q',response,8)
    need(version==3 and records==frame['response_records'] and status==frame['status'],'original exact response status and record count')
   last=item['frames'][-1];tail=last['commands'][-1]
   need(tail[0]==125 and tail[2:]==[0]*6 and item['original_expected_status']==4 and item['observed_final_status']==7
    and last['status']==7 and last['response_records']==0,'unchanged exact125 request and old expected4 actual7')
   need(requests[-1].hex()==item['last_request_hex'] and responses[-1].hex()==item['last_response_hex'],'all last frame bytes retained')
   factories=[c for frame in item['frames'] for c in frame['commands'] if c[0]==97]
   need(factories and factories[0][1]==4,'original first source factory is F64')
   if group=='public2541' and item['name']=='case-2532':
    need(last['commands'][0][0:2]==[97,4] and tail[1]==0xfe000001,'same-frame deferred F64 source constructor retained')
   else:need(last['commands'][0][0]==2 and last['commands'][0][1] in (1,2,3,4),'successful arithmetic prefix is unchanged')
   observation=Path(item['whole_request_stream']['path']).parent.parent/'observation.json';obsraw,obspin=pin(observation)
   need(obspin['bytes']==item['original_observation']['bytes'] and obspin['sha256']==item['original_observation']['sha256']
    and json.loads(obsraw)['status']=='FAIL','original failure observation still FAIL and unchanged')
   sessions.append(dict(group=group,name=item['name'],frames=len(requests),original_expected_status=4,actual_status=7,
    original_status='FAIL',original_assertion=item['original_assertion'],last_commands=last['commands'],
    request_stream=request_pin,response_stream=response_pin,observation=obspin,
    all_frames_read_to_EOF=True,source_factory_dtype=4))
   originals.extend([(request_pin,Path(request_pin['path']).read_bytes()),(response_pin,Path(response_pin['path']).read_bytes()),(obspin,obsraw)])
   total_frames+=len(requests)
 need(len(sessions)==9 and total_frames==305,'all nine original failures and all305 frames')
 for identity,raw in originals:need(pin(identity['path'])==(raw,identity),'every bound original remains byte-identical after full read')
 need(pin(SOURCE)[0]==source and pin(SOURCE.parent/'heptatorch')[0]==native,'complete source and ELF unchanged after audit')
 result=dict(schema='heptatorch.exact2350.opcode125.assigned-contract-audit.v1',
  status='CONFIRMED_OLD_UNKNOWN_OPCODE125_SENTINEL_COLLIDES_WITH_ASSIGNED_CONVOLUTION',
  scope='Pure read-only source and retained-wire audit of exact2350; no new native or actual Torch execution, no oracle changes, and no transfer to another image.',
  source=source_pin,native=native_pin,inputs=input_proofs,functions=index['functions'],source_route=route,
  exact_assigned_function='conv_bias_forward',source_dtype_admission='public_f32',first_error_preserver='terror',
  explanation='Opcode125 is an assigned convolution-with-bias command. These retained inputs first pass an F64 source, so public_f32 records status7 before checking zero weight/bias handles. terror keeps that first error. The original tests instead assume125 is unassigned and require4. This is an outdated unknown-opcode sentinel assumption, not evidence that the preceding arithmetic failed.',
  original_tests_modified=False,original_expected_status_modified=False,original_failures_reclassified=False,
  original_numerical_comparators_modified=False,native_executed=False,Torch_executed=False,
  new_image_qualification=False,later_unexecuted_original_controls_inferred=False,
  sessions=sessions,failed_cases=9,complete_request_response_frame_pairs=total_frames,
  complete_original_streams_read=18,complete_original_failure_observations_read=9,
  selected_entire_source={n:functions[n] for n in ['conv_bias_forward','public_f32','terror']},
  next_step='Keep all old FAIL reports. Any successor unknown-opcode transaction test must use a separately proven unassigned opcode and be run in a new immutable test population; do not rewrite the old expected4 into7.',
  producer=pin(Path(__file__))[1])
 (OUT/'contract-audit.json').write_text(json.dumps(result,sort_keys=True,indent=2)+'\n')
 print(json.dumps({k:result[k] for k in ['status','failed_cases','complete_request_response_frame_pairs','complete_original_streams_read','complete_original_failure_observations_read']},sort_keys=True),flush=True)

if __name__=='__main__':main()
