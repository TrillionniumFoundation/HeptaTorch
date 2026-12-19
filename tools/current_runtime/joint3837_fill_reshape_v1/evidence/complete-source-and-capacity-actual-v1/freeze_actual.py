#!/usr/bin/env python3
"""Preserve complete authoritative source and capacity reports without new execution."""
from pathlib import Path
import base64,hashlib,json
HERE=Path(__file__).resolve().parent
PREFIX='tools/current_runtime/joint3837_fill_reshape_v1/evidence/complete-source-and-capacity-actual-v1'
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def blob(b):return hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()
def unwrap(p):
 x=json.loads(p.read_bytes());return x.get('structuredContent')or json.loads(x['content'][0]['text'])
def main():
 files={}
 for sub in ('original','projection-original'):
  for p in sorted((HERE/sub).iterdir()):
   if p.is_file():files[sub+'/'+p.name]=p.read_bytes()
 for name in ('source-proof-readback.json','source-launch-sdk.json','source-terminal-sdk.json','source-streams-sdk.json','source-request.json','projection-launch-sdk.json','projection-terminal-sdk.json','projection-streams-sdk.json','projection-request.json'):
  files[name]=(HERE/name).read_bytes()
 for kind,job,stdout in [('source','1a28e58632d-774e-89df',1349),('projection','1a28e613475-774e-8a3f',3073)]:
  terminal=unwrap(HERE/(kind+'-terminal-sdk.json'));streams=unwrap(HERE/(kind+'-streams-sdk.json'));launch=unwrap(HERE/(kind+'-launch-sdk.json'))
  assert terminal['job_id']==streams['job_id']==launch['job']['id']==job
  assert terminal['state']=='succeeded'and terminal['exit_code']==0 and terminal['output_complete']and terminal['output_durable']
  assert not any(terminal.get(k)for k in ('timed_out','cancelled','automatic_retry'))
  for channel,size in [('stdout',stdout),('stderr',0)]:
   item=streams[channel];raw=bytes.fromhex(item['bytes_hex'])
   assert raw==item['text'].encode()and item['offset']==0 and item['next_offset']==item['size']==len(raw)==size and item['eof']
   assert terminal['log_bytes'][channel]==dict(seen=size,stored=size)and terminal['log_synced'][channel]and not terminal['log_truncated'][channel]and terminal['log_errors'][channel]is None
   files[kind+'-'+channel+'.bin']=raw
 proof=json.loads(files['original/source-admission.json']);cap=json.loads(files['projection-original/preflight-report.json']);old=json.loads(files['projection-original/old-admit-status-proof.json'])
 assert proof['source']==cap['source']==old['source']==dict(bytes=12572609,sha256='e8565547c6ae0882adf74c865305c7ab6d21f9072569f7046d54ce0ede906323')
 assert proof['functions']==3837 and cap['functions']==3633 and cap['partition_capacity']['units']==31 and cap['partition_capacity']['external_call_sites']==31560
 assert old['proof']['complete_closure_functions']==204 and old['proof']['old_admit_cannot_leave_error_state_before_fallback']and len(old['negative_controls'])==7
 summary=dict(schema='heptatorch.joint3837.complete-source-and-capacity-readback.v1',status='PASS_COMPLETE_AUTHORITATIVE_SOURCE_AND_CAPACITY_ONLY',source=proof['source'],source_proof=pin(files['original/source-admission.json']),capacity=pin(files['projection-original/preflight-report.json']),old_admit_status_proof=pin(files['projection-original/old-admit-status-proof.json']),functions=3837,projected_functions=3633,units=31,external_call_sites=31560,global_call_capacity=32768,source_job='1a28e58632d-774e-89df',projection_job='1a28e613475-774e-8a3f',whole_source_inputs=len(proof['inputs']),both_authorities_exit_zero=True,both_complete_streams_recovered=True,original_phase_timeout_seconds=1200,original_outer_timeout_seconds=3600,native_executed=False,Torch_executed=False,original84_qualified=False,original14_qualified=False,original35_qualified=False)
 files['readback-report.json']=(json.dumps(summary,sort_keys=True,indent=2)+'\n').encode()
 files['freeze_actual.py']=Path(__file__).read_bytes()
 manifest=dict(schema='heptatorch.publication-manifest.v1',description='Complete source89df and capacity8a3f original reports and authoritative streams; no numerical qualification.',files=[dict(path=PREFIX+'/'+name,**pin(raw),git_blob=blob(raw))for name,raw in sorted(files.items())])
 files['publication-manifest.json']=(json.dumps(manifest,sort_keys=True,indent=2)+'\n').encode()
 out=HERE/'publication';out.mkdir(exist_ok=False)
 rows=[]
 for name,raw in sorted(files.items()):
  p=out/name;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(raw);p.chmod(0o644)
  rows.append(dict(path=PREFIX+'/'+name,**pin(raw),git_blob=blob(raw),base64=base64.b64encode(raw).decode()))
 (HERE/'publication-rows.json').write_text(json.dumps(rows))
 (HERE/'publication-metadata.json').write_text(json.dumps({k:v for k,v in rows[-1].items()if k!='base64'}))
 print(json.dumps(dict(files=len(files),manifest=pin(files['publication-manifest.json']),total_bytes=sum(len(v)for v in files.values()),summary=summary),sort_keys=True))
if __name__=='__main__':main()
