"""Run all five original production source gates on whole pinned local inputs."""
import copy,hashlib,json,resource,runpy,signal,time
from pathlib import Path
W=Path(__file__).resolve().parent
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def main():
 resource.setrlimit(resource.RLIMIT_CPU,(115,115));resource.setrlimit(resource.RLIMIT_AS,(2<<30,2<<30));signal.alarm(120)
 started=time.monotonic();cpu=time.process_time();X=runpy.run_path(str(W/'LOCAL_FIVE_SOURCE_FIXTURE.py'))['recover']()
 SB=runpy.run_path(str(W/'ready/COMPLEX_COPY_SOURCE_BINDING.py'));q=X['current_request']
 result=SB['verify_inputs'](X['read'],q,X['inventory']);relation=result['source_relation']
 assert {k:len(v)for k,v in result['groups'].items()}==dict(source82=82,client14=14,canonical_client14=14)
 assert relation['all107_unchanged']and relation['all28_client_bytes_identical']and relation['changed_functions']==3 and relation['changed_source_files']==3 and relation['all_seven_copy_bodies_retained']
 assert len(relation['complete110_relations'])==110 and sum(r['byte_equal']for r in relation['complete110_relations'])==107
 assert relation['genuine_materialization_execution']['job_id']=='1a2c8960259-49c7-2721d'
 failures=[]
 def reject(name,call,external=False):
  count=len(X['read_records'])
  try:call()
  except(AssertionError,ValueError,KeyError,TypeError)as e:
   if not external:assert len(X['read_records'])==count
   failures.append(dict(name=name,type=type(e).__name__,message=str(e),additional_reads=len(X['read_records'])-count));return
  raise AssertionError('accepted '+name)
 for key in('source_index','origin_index','member_path_map','candidate','source_preparation_report','source_preparation_handoff','materializer','materializer_packet','composition_index','composition_inverse','complete_source_custody'):
  bad=copy.deepcopy(q);bad[key]=copy.deepcopy(SB['COPY112_FROZEN'][key]);reject('no copy112 endpoint transfer: '+key,lambda b=bad:SB['verify_inputs'](X['read'],b,X['inventory']))
 for key in q['expected_source_counts']:
  bad=copy.deepcopy(q);bad['expected_source_counts'][key]+=1;reject('exact current population: '+key,lambda b=bad:SB['verify_inputs'](X['read'],b,X['inventory']))
 for key in q['limits']:
  bad=copy.deepcopy(q);bad['limits'][key]+=1;reject('all original limits: '+key,lambda b=bad:SB['verify_inputs'](X['read'],b,X['inventory']))
 for key in('ready','actual_source_job','source_preparation_execution'):
  bad=copy.deepcopy(q);bad[key]=None;reject('genuine source execution required: '+key,lambda b=bad:SB['verify_inputs'](X['read'],b,X['inventory']))
 actual=result['actual_preparation'];proof=result['preparation_proof'];rows=actual['output_rows']
 mutations=[]
 for field in('st_dev','st_ino','st_size','st_mtime_ns','st_ctime_ns'):
  bad=copy.deepcopy(actual);bad['runtime_input_readback'][-1]['version'][field]+=1;mutations.append(('changed final '+field,bad))
 bad=copy.deepcopy(actual);bad['runtime_input_readback'][0]['version']['st_ino']=True;mutations.append(('boolean file identity',bad))
 bad=copy.deepcopy(actual);bad['runtime_input_readback'].pop();mutations.append(('missing one of345 reads',bad))
 bad=copy.deepcopy(actual);bad['output_rows'].pop(next(iter(bad['output_rows'])));mutations.append(('missing one of121 outputs',bad))
 bad=copy.deepcopy(actual);bad['full_SOURCE_admission']=True;mutations.append(('invented full SOURCE qualification',bad))
 for name,bad in mutations:reject(name,lambda b=bad:SB['verify_actual_complex_copy_preparation'](b,proof,rows))
 execution=q['source_preparation_execution'];raws={k:X['read'](execution[k])for k in('launch','start','status','streams')}
 def changed_receipt(key,change):
  data=SB['complex_copy_tool_json'](raws[key]);change(data);replacement=enc(data)
  def reader(e):
   for k in raws:
    if e==execution[k]:return replacement if k==key else raws[k]
   raise AssertionError('unlisted receipt')
  return reader
 cases=[('reused source job','start',lambda x:x.update(reused=True)),('unknown launch','start',lambda x:x['job'].update(launch_state='launch_unknown')),('wrong actual job','status',lambda x:x.update(job_id='different')),('timeout','status',lambda x:x.update(timed_out=True)),('nonzero source exit','status',lambda x:x.update(exit_code=1)),('incomplete durable output','status',lambda x:x.update(output_durable=False)),('truncated source stream','status',lambda x:x['log_truncated'].update(stdout=True)),('missing stdout EOF','streams',lambda x:x['stdout'].update(eof=False)),('source stdout bytes changed','streams',lambda x:x['stdout'].update(bytes_hex='00')),('source stream job changed','streams',lambda x:x.update(job_id='different')),('source budget changed','launch',lambda x:x.update(memory_max_bytes=536870912)),('source cwd changed','launch',lambda x:x.update(cwd='/tmp'))]
 code=(W/'ready/MATERIALIZE_COMPLEX_COPY_SOURCE110.py').read_bytes();packet=(W/'ready/COMPLEX_COPY_MATERIALIZER_PACKET.json').read_bytes()
 for name,key,change in cases:
  reader=changed_receipt(key,change);reject(name,lambda reader=reader:SB['verify_complex_copy_execution'](reader,q,actual,code,packet))
 report=dict(schema='r54.complex-copy.five-complete-source-bindings.local.v1',status='PASS_ALL_FIVE_COMPLETE110_PRODUCTION_SOURCE_BINDINGS',current_job=q['actual_source_job'],source_binding=pin((W/'ready/COMPLEX_COPY_SOURCE_BINDING.py').read_bytes()),actual_reports=[SB['FROZEN']['source_preparation_report'],SB['UNIFIED_FROZEN']['source_preparation_report'],SB['LOGICAL_NOT_FROZEN']['source_preparation_report'],SB['COPY112_FROZEN']['source_preparation_report'],q['source_preparation_report']],actual_source_input_populations=[114,115,115,115,115],actual_source_read_populations=[342,345,345,345,345],complete_source_relation=relation,current_summary=relation['current_summary'],complete_watched_inputs=result['watched_inputs'],complete_ordered_readback=result['ordered_readback'],watched_inputs=len(result['watched_inputs']),ordered_reads=len(result['ordered_readback']),negative_count=len(failures),negative_results=failures,original14_limits=q['limits'],local_scope='All original production source predicates executed on complete pinned local bytes and exact inventory sets; genuine stored H identities checked, no new H observation and no forged positive.',H_operations=0,new_original65_executed=False,new_native=None,original112_native_qualification=None,elapsed_seconds=time.monotonic()-started,cpu_seconds=time.process_time()-cpu,peak_rss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
 (W/'LOCAL_COMPLETE_SOURCE_BINDING_CHECK.json').write_bytes(enc(report));signal.alarm(0)
 print(json.dumps({k:report[k]for k in('status','watched_inputs','ordered_reads','negative_count','elapsed_seconds','cpu_seconds','peak_rss_kib')},sort_keys=True))
if __name__=='__main__':main()
