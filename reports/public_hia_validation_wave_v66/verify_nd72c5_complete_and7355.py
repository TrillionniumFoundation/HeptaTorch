"""Verify original ND72c5 complete custody and original7355 terminal joins."""
from pathlib import Path
import argparse,base64,hashlib,json,stat
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def read(p):return p.read_bytes()
def doc(p):return json.loads(read(p))
def sdk(p):
 x=doc(p);need(not x.get('isError'),'successful original read '+str(p))
 return x.get('structuredContent') or json.loads(next(c['text'] for c in x['content'] if c['type']=='text'))
def authority(p,job,exit_code,sizes):
 a=sdk(p);need(a['job_id']==job and a['exit_code']==exit_code and a['output_complete'] and a['output_durable'] and a['terminal_publication_confirmed'] and not a['timed_out'] and not a['cancelled'],'entire durable terminal')
 for name,n in zip(('stdout','stderr'),sizes):need(a['log_bytes'][name]=={'seen':n,'stored':n} and a['log_synced'][name] and not a['log_truncated'][name] and a['log_errors'][name] is None,'entire original stream extent')
 return a
def binary(p,b):
 x=sdk(p);z=base64.b64decode(x['data_base64'],validate=True)
 need(x['offset']==0 and x['next_offset']==x['size']==len(z)==len(b) and x['eof'] and x['chunk_sha256']==pin(b)['sha256'] and z==b,'entire same-version original binary read')
 return {'path':x['path'],'version':x['version'],**pin(b)}
def main():
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument('--repository',type=Path,required=True);p.add_argument('--recovery',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
 ev=a.repository/'tests/class_index_common3692_reference_generation3_admission_v1/evidence'
 small=ev/'actual-complete-reference-admission-v1';arc=ev/'complete-original-reference-admission-records-v1'
 summary=doc(arc/'reassembly.json');capsule_raw=read(a.recovery/'complete-originals.json');c=doc(a.recovery/'complete-originals.json')
 need(pin(capsule_raw)==summary['plain'] and pin(read(a.recovery/'complete-originals.json.gz'))==summary['compressed'],'whole immutable twelve-file archive')
 need(len(c['files'])==12 and len(c['contents_base64'])==11,'all original twelve files/eleven unique contents')
 root='/data/heptatorch-fixed215-r33-gh-transport-v4/nd192-reference-generation3-v1/reference-admission-resource-v1'
 files={}
 for path,row in c['files'].items():
  q=a.recovery/'files'/path.lstrip('/');b=read(q);files[path]=b
  need(pin(b)=={k:row[k] for k in ('bytes','sha256')} and b==base64.b64decode(c['contents_base64'][row['content_sha256']],validate=True),'every complete original record')
  need(stat.S_IMODE(q.stat().st_mode)==row['mode']==stat.S_IMODE(row['physical']['st_mode']) and row['physical']['st_nlink']==1 and row['physical']['st_size']==len(b),'every original mode and unrounded physical record')
 f=lambda rel:files[root+'/'+rel]
 proof_raw=f('observed/admission/complete-reference-admission.json');proof=json.loads(proof_raw)
 outer=json.loads(f('observed/report.json'));inner=json.loads(f('observed/admission/report.json'));resource=json.loads(f('observed/control/resource-report.json'));terminal=json.loads(f('observed/control/terminal.json'))
 for actual,relative in [('config.json','original/config.json'),('observed/report.json','original/report.json'),('observed/admission/report.json','original/admission/report.json'),('observed/control/resource-report.json','original/control/resource-report.json'),('observed/control/runner.stdout','original/control/runner.stdout')]:
  need(f(actual)==read(small/relative),'complete archive and independently read original agree')
 need(inner['complete_reference_admission']==pin(proof_raw)=={'bytes':13886491,'sha256':'91caf8b73f1539f70bdb31ce4d3b5b55ae63a2971c4afc4bb346e9099e41f241'},'complete large admission pin')
 need(outer['reference_admission_report']==pin(f('observed/admission/report.json')) and outer['resource_report']==pin(f('observed/control/resource-report.json')) and outer['config']==pin(f('config.json')),'all outer child report pins')
 need(outer['process']==terminal==json.loads(f('observed/control/runner.json')),'whole actual original terminal copies')
 need(terminal['started'] and terminal['exit_code']==0 and not terminal['forced_cleanup'] and not terminal['cleanup_errors'] and not terminal['running_descendants_after_cleanup'] and terminal['timeout_seconds']==3600,'original complete child completion')
 for k in ('stdout','stderr'):
  b=f('observed/control/runner.'+k);need(terminal[k+'_EOF'] and pin(b)=={'bytes':terminal[k+'_bytes'],'sha256':terminal[k+'_sha256']},'complete original child '+k)
 need(resource['sample_count']==outer['sample_count']==24 and resource['profile']['timeout_seconds']==3600 and resource['actual_process_resource_violation'] is None and resource['final_resource_violation'] is None,'24 complete original resource samples')
 job='1a28c5dab88-774e-72c5';authority(small/'authority-sdk.json',job,0,(66080,0))
 launch=sdk(small/'launch-sdk.json')['job'];request=doc(small/'request.json')
 need(launch['id']==job and launch['request_digest']=='2319a28d3aceef8fdd08ea760f4c4f2ef5391d130c40a712cf4a4d08dda22577','actual original request identity')
 for k in ('host','executable','args','cwd','idempotency_key'):need(launch[k]==request[k],'whole request '+k)
 stream=bytearray();stream_versions=[]
 for offset in (0,16384,32768,49152,65536):
  s=sdk(small/f'streams/{offset:05d}-sdk.json');v=s['stdout'];b=bytes.fromhex(v['bytes_hex'])
  need(s['job_id']==job and v['offset']==len(stream)==offset and v['next_offset']==offset+len(b) and v['size']==66080 and v['text'].encode()==b and s['stderr']['size']==0 and s['stderr']['eof'],'whole ordered official pages')
  stream.extend(b)
 need(v['eof'] and bytes(stream)==read(small/'original/stdout') and not read(small/'original/stderr'),'both complete official streams')
 need(bytes(stream).startswith(f('observed/control/runner.stdout')),'entire original child stream in official output')
 need(inner['source_admission']==pin(f('observed/admission/source-admission.json')) and f('observed/admission/source-admission.json')==read(ev/'actual-H-source88-v1/original/source-admission.json'),'same exact actual72aa complete88 source proof')
 need(proof['status']=='PASS_COMPLETE_HISTORICAL_REFERENCE_WITH_EXPLICIT_NEW_CUSTODY' and (proof['cases'],proof['cycles'],proof['snapshots'])==(192,384,2850),'whole reference-only result')
 for k in ('Torch_executed','native_executed','old_current_custody_restored','reference_recollected'):need(proof[k] is False,'unchanged reference-only scope '+k)
 need(proof['reference']==inner['historical_reference']=={'bytes':3860028,'sha256':'1397c8fd38af5df781fcc211b2bebb035196a971992197166bf0a7974c8deeeb'},'original historical mathematics unchanged')
 custody=proof['complete_current_custody'];custody_raw=(json.dumps(custody,indent=2,sort_keys=True)+'\n').encode()
 need(pin(custody_raw)=={'bytes':13179663,'sha256':'e0cab6b08b685fad20f5fbef43b322cc75b05c579b08617daa087b80d468a8ea'},'all complete current custody bytes equal original e0cab record')
 need(custody['files']==len(custody['whole_private_installation'])==17467 and custody['official_members']==len(custody['whole_official_member_comparisons'])==12567 and len(custody['whole_source_inputs'])==499,'complete original inventories')
 total=0
 for name,row in custody['whole_private_installation'].items():
  need(row['path']==custody['private_prefix']+'/'+name and row['identity'][2]==row['bytes'] and stat.S_IMODE(row['identity'][3])==row['mode'] and row['nlink']==1,'every exact original private identity/mode')
  total+=row['bytes']
 need(total==custody['logical_bytes']==1143467578,'entire private byte extent')
 for name,row in custody['whole_official_member_comparisons'].items():
  installed=custody['whole_private_installation']['lib/python3.12/site-packages/'+name]
  need(row['bytes']==installed['bytes'] and row['sha256']==installed['sha256'] and row['installed_original_CI_mode']==installed['mode'],'every official installed member and original mode')
 for path,row in custody['whole_source_inputs'].items():need(path==row['path'] and row['identity'][2]==row['bytes'] and stat.S_IMODE(row['identity'][3])==row['mode'] and row['nlink']==1,'all499 exact original source identities')
 need(len(proof['source_corruptions_reexecuted'])==26 and all(r['status']=='REJECTED' for r in proof['source_corruptions_reexecuted']),'all original26 source corruptions')
 successor=proof['explicit_reference_environment_successor']
 need(successor['negative_controls']==inner['negative_controls'] and len(inner['negative_controls'])==14 and all(r['status']=='REJECTED' for r in inner['negative_controls']),'all14 original current-environment controls')
 need(successor['complete_member_bijection']==inner['complete_member_bijection'] and successor['new_environment']==inner['current_environment'],'complete current successor joins')
 provenance=successor['full_provenance_source_gate'];fixed=provenance['actual_original_eleven_fixed_sources'];source88=json.loads(f('observed/admission/source-admission.json'))
 need(len(fixed)==11,'complete original eleven-source provenance population')
 for path,row in fixed.items():
  need(row==custody['whole_source_inputs'][path] and {k:row[k] for k in ('bytes','sha256')}==source88['inputs']['basis-fixed215/'+Path(path).name],'every exact original producer source, mode and physical identity')
 additional=provenance['historical_additional_source_gate']
 need(additional['status']=='PASS_ADAM_DEFAULT_STEP_REFERENCE_SOURCE_ONLY' and additional['files']==20 and additional['cases']==16 and additional['cycles']==128 and additional['planned_snapshots']==3104 and additional['all_inputs_unchanged'] and not additional['Torch_executed'] and not additional['native_executed'] and not additional['numerically_qualified'],'whole historical additional source-only provenance scope')
 need(additional['case_source']=={'bytes':50144,'sha256':'df2acae232d181da2bf6d40c51de05d15f662c472edfd8ec7fb3fb3910ec1e55'} and all(additional['complete_original_controller_inverses'].values()),'unchanged original reference case plan and controller inverses')
 need(not successor['historical_reference_observations_recollected'] and not successor['new_Adam_mathematical_observations_used_for_ND192'] and successor['actual_original_eleven_math_cases']==0,'no replacement mathematical reference')
 need(inner['audit']=={'Torch_import_attempts':0,'process_attempts':0} and not inner['public_numerical_qualification_granted'] and not inner['original_fourteen_field_qualification'],'unexecuted comparison scope')
 oldbase=a.repository/'tests/class_index_common3692_public192_generation3_pure_v1/evidence'
 old=oldbase/'actual-7355-argv-precondition-failure-v1';new=oldbase/'complete-original-controller-terminals-v1';out=read(old/'complete-original-stdout.txt');at=0;phases=[]
 need(len(out)==40150 and not read(old/'complete-original-stderr.txt'),'complete original7355 streams')
 for phase,exit_code,timeout in [('source',0,300),('pure',1,3600)]:
  t_raw=read(new/f'original/{phase}-process-terminal.json');q_raw=read(new/f'original/{phase}-process-request.json');t=json.loads(t_raw);q=json.loads(q_raw)
  b1=binary(new/f'readback/{phase}-terminal-sdk.json',t_raw);b2=binary(new/f'readback/{phase}-request-sdk.json',q_raw)
  need(t['argv']==q['argv'] and t['timeout_seconds']==q['timeout_seconds']==timeout and t['exit_code']==exit_code and t['started'] and t['stdout_EOF'] and t['stderr_EOF'] and not t['forced_cleanup'] and not t['cleanup_errors'] and not t['running_descendants_after_cleanup'],'whole original7355 terminal/argv')
  n=t['stdout_bytes'];piece=out[at:at+n];need(pin(piece)=={'bytes':n,'sha256':t['stdout_sha256']} and t['stderr_bytes']==0 and t['stderr_sha256']==hashlib.sha256(b'').hexdigest(),'whole contiguous original child stream')
  phases.append({'phase':phase,'terminal':pin(t_raw),'request':pin(q_raw),'stdout_offset':at,'stdout':pin(piece),'exit_code':exit_code,'timeout_seconds':timeout,'readback':[b1,b2]});at+=n
 need(at==39338 and len(out)-at==812,'all original child streams and retained outer tail')
 report={'schema':'heptatorch.root.ND72c5-complete-custody-and7355-terminals.v1','status':'PASS_ROOT_ALL12_ORIGINALS_AND_COMPLETE_REFERENCE_CUSTODY_AND_7355_CHILD_TERMINALS','archive':summary['compressed'],'raw_capsule':summary['plain'],'original_records':12,'complete_reference_admission':pin(proof_raw),'complete_current_custody':pin(custody_raw),'private_members':17467,'official_members':12567,'source_inputs':499,'logical_private_bytes':total,'source_corruptions_rejected':26,'current_environment_controls_rejected':14,'actual_job':job,'official_stdout':pin(bytes(stream)),'child_stdout':pin(f('observed/control/runner.stdout')),'original_resource_samples':24,'historical_reference':proof['reference'],'original7355':{'phases':phases,'outer_tail':pin(out[at:]),'original_failure_retained':True},'new_producer_executions':0,'old_current_custody_restored':False,'public_numerical_qualification_granted':False,'original_fourteen_field_qualification':False,'whole_PyTorch_rewrite_complete':False}
 a.output.parent.mkdir(parents=True,exist_ok=True);a.output.write_text(json.dumps(report,indent=2,sort_keys=True)+'\n');a.output.chmod(0o644)
 print(json.dumps({'status':report['status'],'report':pin(read(a.output))}))
if __name__=='__main__':main()
