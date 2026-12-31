#!/usr/bin/env python3
"""Recheck the complete actual installation against the frozen original payload."""
import hashlib,json,resource,signal,stat,time,zlib
from pathlib import Path
ROOT=Path(__file__).resolve().parent
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def read_json(p):return json.loads(p.read_bytes())
def exact_preflight(a,b):
 assert type(a)is dict and type(b)is dict and set(a)==set(b)
 for value in(a,b):
  assert type(value['AST'])is list and len(value['AST'])==16 and len({x['name']for x in value['AST']})==16
 # The unchanged materializer obtains this inventory from a set of stage names.
 # Keep the original report intact and compare every unique whole AST member.
 assert {**a,'AST':sorted(a['AST'],key=lambda x:x['name'])}=={**b,'AST':sorted(b['AST'],key=lambda x:x['name'])}
def main():
 resource.setrlimit(resource.RLIMIT_CPU,(15,15));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));signal.alarm(30)
 started=time.monotonic_ns();cpu=time.process_time_ns();out=ROOT/'actual-install';prepared=ROOT/'prepared'
 rb=(out/'REPORT.json').read_bytes();zb=(out/'REPORT.json.zlib').read_bytes()
 assert pin(rb)==dict(bytes=7294096,sha256='561765f1287f6904f4f324d4d28fbf3af64da373dd025213a055caf8a5fe1ea4')
 assert pin(zb)==dict(bytes=853147,sha256='cde4234e517a208cdb1d5439a8abd10e6c3804593fc8fbbcc69dfbd50a339d4c')
 d=zlib.decompressobj();assert d.decompress(zb,len(rb)+1)==rb and d.eof and not d.unused_data and not d.unconsumed_tail
 r=json.loads(rb);h=read_json(out/'HANDOFF.json');qraw=(prepared/'MATERIALIZATION_REQUEST.v13.json').read_bytes();q=json.loads(qraw)
 code=(prepared/'MATERIALIZE_SOURCE147.v13.py').read_bytes();assert pin(code)=={k:q['controller'][k]for k in('bytes','sha256')}
 ns={'__name__':'_actual_materialization_exact_original_checker','__file__':q['controller']['path']};exec(compile(code,ns['__file__'],'exec'),ns)
 parts=[(Path('/tmp/heptatorch-source147-stage-repair-v2/transport')/('BUNDLE.part%03d.bin'%i)).read_bytes()for i in range(len(q['bundle_parts']))]
 values=ns['decode_bundle'](parts,q);values,retry_review=ns['derive_source147_retry'](values,q);assert pin(ns['enc'](retry_review))==q['retry_derivation'];spec,review=ns['preflight'](values,q);review['retry_derivation']=q['retry_derivation']
 exact_preflight(r['complete_preflight'],review);assert len(review['AST'])==16 and review['source_stage_files']==27
 assert r['schema']=='heptatorch.current110.source147.materialization-report.v1' and r['status']=='PASS_COMPLETE_SOURCE147_CONTROLS_MATERIALIZED_ONLY'
 assert r['resource']==ns['RESOURCE'] and r['controller']==q['controller']
 request_row=dict(path=ns['H']+'/r56-current110-source147-v13.REQUEST.json',**pin(qraw));assert r['request']==request_row
 entity_report=read_json(ROOT/'inputs/CURRENT_ENTITY_OBSERVATION_REPORT.json');entity_index={x['logical']['path']:x['actual']for x in entity_report['initial_all1046_reads']}
 expected_calls=[request_row,q['controller']]+q['bundle_parts']+spec['fixed_inputs']+[spec['previous_source147_failure']['report'],spec['previous_source147_failure']['handoff']]+spec['previous_source147_v2_failure']['failure']+spec['previous_source147_v3_failure']['failure']+spec['previous_source147_v4_failure']['failure']+spec['previous_source147_v5_failure']['failure']+spec['previous_source147_v6_failure']['failure']+spec['previous_source147_v7_failure']['failure']+[spec['previous_source147_v7_failure']['complete_static_verification']]+spec['previous_source147_v8_failure']['failure']+spec['previous_source147_v8_failure']['memory']+spec['previous_source147_v8_failure']['completed_query']+spec['previous_source147_v8_failure']['core_preparation_logs']+spec['previous_source147_v9_failure']['failure']+spec['previous_source147_v9_failure']['memory']+spec['previous_source147_v9_failure']['partial_children']+spec['previous_source147_v10_failure']['failure']+spec['previous_source147_v10_failure']['memory']+spec['previous_source147_v10_failure']['partial_children']+spec['previous_source147_v11_failure']['failure']+spec['previous_source147_v11_failure']['memory']+spec['previous_source147_v11_failure']['partial_children']+spec['previous_source147_v12_failure']['failure']+spec['previous_source147_v12_failure']['memory']+spec['previous_source147_v12_failure']['partial_children']+list(spec['current_entity_observation']['documents'].values())+[x['actual']for x in entity_report['initial_all1046_reads']]+[entity_index[x['logical']]for x in entity_report['final_all1046_reads']]+[spec['query_materialization_report']]+[x['source']for x in spec['copies']]+spec['fixed_inputs']
 calls=r['all_input_calls'];assert len(calls)==len(expected_calls)==7340
 def descriptor(s,row):
  assert type(s)is list and len(s)==9 and all(type(x)is int for x in s)
  assert s[0]>=0 and s[1]>0 and stat.S_ISREG(s[2]) and s[3]==1 and s[4]>=0 and s[5]>=0 and s[6]==row['bytes'] and s[7]>0 and s[8]>0
 unique={}
 for actual,expected in zip(calls,expected_calls):
  assert set(actual)=={'row','stat','whole_read'} and actual['row']==expected and actual['whole_read']is True
  descriptor(actual['stat'],expected);rec=dict(row=expected,stat=actual['stat'])
  assert expected['path']not in unique or unique[expected['path']]==rec
  unique[expected['path']]=rec
 assert len(unique)==2525 and r['all_unique_input_records']==[unique[p]for p in sorted(unique)]
 assert len(spec['fixed_inputs'])==2510 and r['all_fixed_before_records']==[unique[x['path']]for x in spec['fixed_inputs']]
 entity_keys=('st_dev','st_ino','st_mode','st_nlink','st_uid','st_gid','st_size','st_mtime_ns','st_ctime_ns')
 for observed in entity_report['initial_all1046_reads']:
  assert unique[observed['actual']['path']]['stat']==[observed['actual_entity'][k]for k in entity_keys]
 expected_dirs={p:dict(path=p,count=len(names),files=sorted(names))for p,names in spec['closed_directories'].items()}
 assert len(expected_dirs)==52 and r['complete_existing_directory_memberships']==expected_dirs
 outputs=[dict(name=n,row=row)for n,row in spec['outputs'].items()]+[dict(name='copy/'+Path(x['output']['path']).name,row=x['output'])for x in spec['copies']]
 assert len(outputs)==len(r['published_outputs'])==72
 for actual,expected in zip(r['published_outputs'],outputs):
  assert set(actual)=={'name','row','stat','entire_bytes_equal'} and actual['name']==expected['name'] and actual['row']==expected['row'] and actual['entire_bytes_equal']is True
  descriptor(actual['stat'],actual['row'])
  if actual['name']in values:assert pin(values[actual['name']])=={k:actual['row'][k]for k in('bytes','sha256')}
 expected_inputs=sorted([str(Path(row['path']).relative_to(ns['INPUTROOT']))for n,row in spec['outputs'].items()if n.startswith('inputs/')]+[str(Path(x['output']['path']).relative_to(ns['INPUTROOT']))for x in spec['copies']])
 expected_stage=sorted(Path(row['path']).name for n,row in spec['outputs'].items()if n.startswith('stage/'))
 assert r['exact_output_directories']=={ns['INPUTROOT']:expected_inputs,ns['STAGE']:expected_stage}
 source=(out/'SOURCE_EXECUTION_ARGS.json').read_bytes();assert source==values['metadata/SOURCE_EXECUTION_ARGS.json']==(prepared/'SOURCE_EXECUTION_ARGS.json').read_bytes()
 assert json.loads(source)==spec['source_execution_args'] and r['source_execution_args']==dict(path=ns['AUDIT']+'/SOURCE_EXECUTION_ARGS.json',**pin(source))
 assert h['report']==dict(path=ns['AUDIT']+'/REPORT.json',**pin(rb)) and h['report_compressed']==dict(path=ns['AUDIT']+'/REPORT.json.zlib',**pin(zb))
 assert h['status']==r['status'] and h['source_execution_args']==r['source_execution_args'] and h['source_stage_files']==27 and h['total_output_files']==72 and h['stage']==ns['STAGE'] and h['input_root']==ns['INPUTROOT']
 for k in('all_original1833_inputs_preserved','all_original26_closures_preserved','all_original1192_reader_rows_preserved','failure_atomic_executable_stage'):assert r[k]is True
 for k in('source_executed','model_executed','native_executed'):assert r[k]is False
 assert r['full_SOURCE_admission']is r['original32_admission']is h['full_SOURCE_admission']is h['original32_admission']is None
 assert r['original_SOURCE_resource']==dict(timeout_seconds=180,memory_max_bytes=2147483648) and r['original_outer_resource']==dict(timeout_seconds=420,memory_max_bytes=2147483648,nice=19)
 status=read_json(out/'H_STATUS_01.raw.json');streams=read_json(out/'H_STREAMS_01.raw.json');start=read_json(out/'H_START.raw.json')
 job='1a2cc64ffda-13a23-4c02';assert start['job']['id']==status['job_id']==streams['job_id']==job and start['reused']is False and start['launch']['ok']is True
 launch=read_json(prepared/'MATERIALIZATION_LAUNCH.json');assert all(start['job'][k]==launch[k]for k in('args','cwd','executable','host','idempotency_key'))
 assert status['state']=='succeeded' and status['exit_code']==0 and status['timed_out']is False and status['cancelled']is False
 assert all(status[k]is True for k in('output_complete','output_durable','terminal_publication_confirmed'))
 for name,size in(('stdout',835),('stderr',0)):
  s=streams[name];raw=bytes.fromhex(s['bytes_hex']);assert s['offset']==0 and s['next_offset']==s['size']==size and s['eof']is True and raw==s['text'].encode()
  assert status['log_bytes'][name]==dict(seen=size,stored=size) and status['log_synced'][name]is True and status['log_truncated'][name]is False and status['log_errors'][name]is None
 assert json.loads(streams['stdout']['text'])==dict(status=r['status'],report=h['report'],report_compressed=h['report_compressed'],handoff=dict(path=ns['AUDIT']+'/HANDOFF.json',**pin((out/'HANDOFF.json').read_bytes())))
 assert type(r['cpu_ns'])is int and 0<r['cpu_ns']<15_000_000_000 and type(r['elapsed_ns'])is int and 0<r['elapsed_ns']<30_000_000_000 and 0<r['maxrss_kib']<262144
 result=dict(schema='heptatorch.current110.source147.actual-installation-whole-review.v1',status='PASS_COMPLETE_ACTUAL_INSTALLATION_AND_UNCHANGED_SOURCE_LAUNCH',job_id=job,report=pin(rb),report_compressed=pin(zb),handoff=pin((out/'HANDOFF.json').read_bytes()),source_execution_args=pin(source),all_ordered_reads=7340,all_unique_input_records=2525,fixed_inputs_read_twice=2510,complete_closed_directories=52,all_original1833_inputs_preserved=True,all_original26_closures_preserved=True,original_reader_rows_preserved=1192,current_reader_rows=review['current_rows'],exact_new_file_aliases=44,whole_published_outputs=72,source_stage_files=27,AST=16,full_source_inverse_checks=len(review['full_source_inverses']),all1046_current_entities_match_fresh_actual_observations=True,additional_entity_configuration_inverse_checked=True,all_nine_POSIX_descriptor_integers_preserved=True,all_repeated_input_descriptors_equal=True,actual_cpu_ns=r['cpu_ns'],actual_elapsed_ns=r['elapsed_ns'],actual_maxrss_kib=r['maxrss_kib'],source_executed=False,full_SOURCE_admission=None,original32_admission=None,checker_cpu_ns=time.process_time_ns()-cpu,checker_elapsed_ns=time.monotonic_ns()-started)
 b=(json.dumps(result,sort_keys=True,indent=2)+'\n').encode();(out/'COMPLETE_ACTUAL_INSTALL_REVIEW.json').write_bytes(b);signal.alarm(0);print(b.decode(),end='')
if __name__=='__main__':main()
