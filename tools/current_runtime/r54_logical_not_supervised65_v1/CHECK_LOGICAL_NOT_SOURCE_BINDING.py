"""Execute complete production three-endpoint binding on pinned whole local bytes."""
import copy,hashlib,json,resource,runpy,time
from pathlib import Path
W=Path(__file__).resolve().parent;P=W/'prepared';O=W/'original'
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def main():
 start=time.monotonic();cpu=time.process_time();X=runpy.run_path(str(W/'LOCAL_SOURCE_FIXTURE.py'))['recover']()
 q=json.loads((P/'REQUEST.ready.json').read_bytes());SB=runpy.run_path(str(P/'LOGICAL_NOT_SOURCE_BINDING.py'))
 original=(O/'PARENT_SOURCE_BINDING.py').read_bytes();current=(P/'LOGICAL_NOT_SOURCE_BINDING.py').read_bytes();assert current.startswith(original)
 result=SB['verify_inputs'](X['read'],q,X['inventory']);complete=result['source_relation']
 assert {k:len(v)for k,v in result['groups'].items()}==dict(source82=82,client14=14,canonical_client14=14)
 assert complete['all107_unchanged']is True and complete['all28_client_bytes_identical']is True and complete['changed_source_files']==3 and complete['changed_functions']==2
 rel=complete['complete110_relations'];assert len(rel)==110 and sum(r['byte_equal']for r in rel)==107
 assert sorted((r['group'],r['name'])for r in rel if not r['byte_equal'])==[('source82','tools/current_runtime/source/manifest.json'),('source82','tools/current_runtime/source/runtime.hepta'),('source82','tools/current_runtime/source/units/scan3920v1_08.hepta')]
 failures=[]
 def reject(name,call):
  n=len(X['read_records'])
  try:call()
  except(AssertionError,KeyError,ValueError,TypeError)as e:
   assert len(X['read_records'])==n;failures.append(dict(name=name,error_type=type(e).__name__,message=str(e),additional_reads=0));return
  raise AssertionError('accepted '+name)
 for key in('source_index','origin_index','member_path_map','source_preparation_report','source_preparation_handoff','candidate','materializer','materializer_packet','complete_source_custody','composition_index','composition_inverse'):
  bad=copy.deepcopy(q);bad[key]=copy.deepcopy(SB['UNIFIED_FROZEN'][key]);reject('prior endpoint cannot replace logical_not '+key,lambda bad=bad:SB['verify_inputs'](X['read'],bad,X['inventory']))
 for key in('functions','blocks','instructions','external_calls','unit_count'):
  bad=copy.deepcopy(q);bad['expected_source_counts'][key]+=1;reject('exact new population '+key,lambda bad=bad:SB['verify_inputs'](X['read'],bad,X['inventory']))
 for key in('image_bytes','stack_bytes'):
  bad=copy.deepcopy(q);bad['limits'][key]+=4096;reject('original upper limit '+key,lambda bad=bad:SB['verify_inputs'](X['read'],bad,X['inventory']))
 proof=result['preparation_proof'];actual=result['actual_preparation'];rows=actual['output_rows'];variants=[]
 b=copy.deepcopy(actual);b['runtime_input_readback'].pop();variants.append(('missing actual terminal read',b))
 b=copy.deepcopy(actual);b['runtime_input_readback'][0]['version']['st_size']+=1;variants.append(('actual file size mismatch',b))
 b=copy.deepcopy(actual);b['runtime_input_readback'][0]['version']['st_ino']=True;variants.append(('boolean inode is not integer identity',b))
 b=copy.deepcopy(actual);b['runtime_input_readback'][0]['result']['sha256']='0'*64;variants.append(('actual full content mismatch',b))
 b=copy.deepcopy(actual);b['runtime_input_readback'][0],b['runtime_input_readback'][1]=b['runtime_input_readback'][1],b['runtime_input_readback'][0];variants.append(('actual read order changed',b))
 b=copy.deepcopy(actual);b['runtime_input_readback'][-1]['version']['st_ctime_ns']+=1;variants.append(('actual terminal identity changed',b))
 b=copy.deepcopy(actual);b['materialization_resource']['cpu_seconds']+=1;variants.append(('original preparation budget changed',b))
 b=copy.deepcopy(actual);b['full_SOURCE_admission']=True;variants.append(('source qualification invented',b))
 b=copy.deepcopy(actual);b['output_rows'].pop(next(iter(b['output_rows'])));variants.append(('one actual output removed',b))
 for name,bad in variants:reject(name,lambda bad=bad:SB['verify_actual_logical_not_preparation'](bad,proof,rows))
 report=dict(schema='r54.logical-not.complete-local-source-binding-check.v1',status='PASS_ALL_THREE_COMPLETE110_SOURCE_BINDINGS_ONLY',original_verifier_prefix=pin(original),current_verifier=pin(current),actual_parent_read_populations=[342,345,345],actual_parent_input_populations=[114,115,115],whole_source_populations=[110,110,110],complete_source_relation=complete,complete_current_summary=complete['current_summary'],actual_reports={'numeric':SB['FROZEN']['source_preparation_report'],'unified':SB['UNIFIED_FROZEN']['source_preparation_report'],'logical_not':q['source_preparation_report']},complete_watched_inputs=result['watched_inputs'],complete_ordered_readback=result['ordered_readback'],returned_watched_inputs=len(result['watched_inputs']),returned_ordered_reads=len(result['ordered_readback']),negative_count=len(failures),complete_negative_results=failures,all_original14_limits=q['limits'],local_input_mode='Whole pinned local bytes and exact inventory callback. Stored real H records were verified; local work did not re-observe physical H identities.',all_production_source_predicates_executed=True,elapsed_seconds=time.monotonic()-start,cpu_seconds=time.process_time()-cpu,peak_rss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,new_original65_executed=False,new_native_identity=None,qualification=None,full_SOURCE_admission=None,original32_qualification=None,full3043_qualification=None)
 (P/'LOCAL_COMPLETE_SOURCE_BINDING_CHECK.json').write_bytes(enc(report));print(json.dumps({k:report[k]for k in('status','returned_watched_inputs','returned_ordered_reads','negative_count','elapsed_seconds','cpu_seconds','peak_rss_kib')},sort_keys=True))
if __name__=='__main__':main()
