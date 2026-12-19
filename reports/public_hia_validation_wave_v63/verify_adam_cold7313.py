from pathlib import Path
import base64,hashlib,json
R=Path('/run/heptatorch-root-workbench');C=R/'wave49-evidence/checkout'
B=C/'tools/current_runtime/combined_core3700_adam_order_v1/evidence'
A=B/'complete-actual-H-cold-v1';O=R/'adam-order-cold-complete-root-recovery/original'
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def rd(p):return json.loads(p.read_bytes())
def sdk(p):
 d=rd(p)
 if isinstance(d.get('content'),list):
  assert not d.get('isError')
  return d.get('structuredContent') or json.loads(''.join(x['text'] for x in d['content'] if x['type']=='text'))
 return d
def authority(p,job,size):
 a=sdk(p);assert a['job_id']==job and a['state']=='succeeded' and a['exit_code']==0
 assert a['output_complete'] and a['output_durable'] and a['terminal_publication_confirmed']
 assert not a['timed_out'] and not a['cancelled']
 for k,n in [('stdout',size),('stderr',0)]:
  assert a['log_bytes'][k]=={'seen':n,'stored':n} and a['log_synced'][k] and not a['log_truncated'][k] and a['log_errors'][k] is None
 return a
def streams(p,job,n):
 s=sdk(p);assert s['job_id']==job
 out={}
 for channel,size in [('stdout',n),('stderr',0)]:
  d=s[channel];b=bytes.fromhex(d['bytes_hex']);assert b==d['text'].encode() and d['offset']==0 and d['size']==d['next_offset']==len(b)==size and d['eof'];out[channel]=b
 return out
a=authority(A/'authority7313.json','1a28c660fe6-774e-7313',4651)
s=streams(A/'streams7313.json',a['job_id'],4651)
assert a==sdk(B/'actual-H-paired-v1/authority.json') and sdk(A/'streams7313.json')==sdk(B/'actual-H-paired-v1/streams.json')
for k in ('stdout','stderr'):assert s[k]==(B/('actual-H-paired-v1/'+k+'.txt')).read_bytes()
for n in ('report.json','control/terminal.json','control/resource-report.json'):assert (B/'actual-H-paired-v1/original'/n).read_bytes()==(O/n).read_bytes()
recovery=(R/'adam-order-cold-complete-root-recovery/recovery-report.json').read_bytes()
assert recovery==(A/'primary-recovery-report.json').read_bytes()
collector=rd(A/'original-collector-report.json');authority(A/'collector-authority73ef.json','1a28c791d97-774e-73ef',579)
cs=streams(A/'collector-streams73ef.json','1a28c791d97-774e-73ef',579)
summary=json.loads(cs['stdout']);assert summary['status']==collector['status']
launch=sdk(A/'collector-launch73ef.json');req=rd(B/'H-cold-readback-request-v2/request.json')
assert launch['job']['id']=='1a28c791d97-774e-73ef' and launch['job']['request_digest']=='db7f5402ff6e0171d137ac9b65f6187505a8878e276f6025e334163e0f126a99'
for k in ('host','executable','args','cwd','idempotency_key'):assert launch['job'][k]==req[k]
assert (A/'read_complete.py').read_bytes()==(B/'H-cold-readback-request-v2/read_complete.py').read_bytes()
inverse=rd(B/'H-cold-readback-request-v2/whole-inverse.json')
old=(B/'H-cold-readback-request-v1/read_complete.py').read_bytes();new=(A/'read_complete.py').read_bytes()
assert old==(B/'H-cold-readback-request-v2/basis-read_complete-v1.py').read_bytes() and pin(old)==inverse['original'] and pin(new)==inverse['derived']
text=old.decode()
for e in inverse['edits']:assert text.count(e['before'])==e['count'];text=text.replace(e['before'],e['after'])
assert text.encode()==new and len(inverse['edits'])==1
for e in reversed(inverse['edits']):assert text.count(e['after'])==e['count'];text=text.replace(e['after'],e['before'])
assert text.encode()==old
assert (A/'original-source-request.json').read_bytes()==(O/'build/processes/source/request.json').read_bytes()
for row in collector['files']:
 assert pin((O/row['path']).read_bytes())=={k:row[k] for k in ('bytes','sha256')} and row['mode']==0o644
assert len(collector['files'])==28 and collector['all_actual_products_and_inputs_reread'] and not collector['compiler_linker_or_HIA_execution_requested']
assert collector['source_proof']==pin((O/'build/source/source-admission.json').read_bytes())
assert collector['physical_admission']==pin((O/'build/complete-source-admission.json').read_bytes())
assert collector['paired_report']==pin((O/'build/report.json').read_bytes())
transport=rd(A/'transport.json');packed=(A/'complete-originals.json.gz').read_bytes()
offset=0;versions=set()
for q in transport['chunks']:
 assert q['offset']==offset and q['size']==len(packed) and q['path']==transport['source_path']
 data=packed[offset:q['next_offset']];assert len(data)<=65536 and pin(data)['sha256']==q['chunk_sha256']
 offset=q['next_offset'];assert q['eof']==(offset==len(packed));versions.add(q['version'])
assert offset==len(packed) and len(versions)==1 and len(transport['chunks'])==6
ret=rd(B/'H-cold-readback-request-v2/old73b5/retirement.json')
assert ret['job_id']=='1a28c73aae4-774e-73b5' and ret['request_digest']=='d0271fe84e2935ac4b7235c9129bc8d74e3b06f8e2384ec42151bd30eaa0a70f'
assert ret['future_original_launch_fenced'] and ret['retirement_publication_confirmed'] and ret['original_request_must_not_be_replayed']
assert ret['historical_execution_outcome']=='unknown' and ret['current_process_quiescence_verified'] is False
svc=rd(B/'H-cold-readback-request-v2/old73b5/service-status.json')['services'];assert len(svc)==1
assert svc[0]['resolution']=='not_found' and svc[0]['resolution_complete']
assert {x['scope'] for x in svc[0]['observations']}=={'system','user'}
for x in svc[0]['observations']:assert x['observation_complete'] and x['properties']['LoadState']=='not-found' and x['properties']['MainPID']=='0'
rollup=rd(B/'complete-cold-rollup-v1/rollup.json')
assert len(rollup['files'])==43 and len(rollup['publications'])==7
for row in rollup['files']:
 b=(C/row['path']).read_bytes();assert pin(b)=={k:row[k] for k in ('bytes','sha256')}
 assert hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()==row['git_blob']
out={'schema':'heptatorch.root-complete-cold7313-review.v1','status':'PASS_COMPLETE28_ORIGINALS_AND_ACTUAL7313_73ef_CUSTODY','build_job':a['job_id'],'collector_job':launch['job']['id'],'complete_build_streams':[4651,0],'complete_collector_streams':[579,0],'archive':pin(packed),'root_recovery_report':pin(recovery),'root_recovery_report_exact_original':True,'original_reports':28,'units':32,'products_per_build':103,'compiler_link_processes':66,'resource_samples':219,'paired_inputs':584,'physical_inputs':564,'rollup_files':43,'rollup_publications':7,'whole_archive_chunk_pins_joined':6,'whole_readonly_collector_inverse':True,'old73b5_historical_outcome':'UNKNOWN','old73b5_future_original_launch_fenced':True,'old73b5_current_process_quiescence_claimed':False,'image':collector['native'],'source':collector['source'],'actual_source_proof':collector['source_proof'],'actual_physical_proof':collector['physical_admission'],'individual_object_and_ELF_contents_in_archive':False,'native_numeric_qualification':False,'original14_and_full35':'OPEN'}
(R/'wave49-evidence/adam-cold7313-root-review.json').write_text(json.dumps(out,sort_keys=True,indent=2)+'\n')
print(json.dumps(out,sort_keys=True))
