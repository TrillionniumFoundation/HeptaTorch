"""Run the complete production source binding on whole local copies and real reports."""
import ast,copy,hashlib,json,resource,runpy,time
from pathlib import Path
W=Path(__file__).resolve().parent;P=W/'prepared';O=W/'original'
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def main():
 start=time.monotonic();cpu=time.process_time()
 X=runpy.run_path(str(W/'LOCAL_SOURCE_FIXTURE.py'))['recover']()
 q=json.loads((P/'REQUEST.ready.json').read_bytes());C=str(Path(q['controller']['path']).parent)
 for f in sorted(P.rglob('*')):
  if f.is_file():
   b=f.read_bytes();X['add'](dict(path=C+'/'+f.relative_to(P).as_posix(),**pin(b)),b)
 SB=runpy.run_path(str(P/'UNIFIED_SOURCE_BINDING.py'))
 original=(O/'PAGE_STACK_SMALLINT_SOURCE_BINDING.py').read_bytes();current=(P/'UNIFIED_SOURCE_BINDING.py').read_bytes()
 assert current[:len(original)]==original
 result=SB['verify_inputs'](X['read'],q,X['inventory'])
 assert len(result['groups']['source82'])==82 and len(result['groups']['client14'])==len(result['groups']['canonical_client14'])==14
 assert result['source_relation']['all82_physical_inputs_byte_identical']is True
 assert result['source_relation']['all14_canonical_clients_byte_identical']is True
 assert result['source_relation']['new_matching_client_bytes']==199374
 rel=result['source_relation']['complete110_relations'];assert len(rel)==110 and sum(x['byte_equal']for x in rel)==109
 assert [x['name']for x in rel if not x['byte_equal']]==['heptatorch/_tensor.py']
 no_reads=[]
 def reject(name,call,reads_must_be_zero=False):
  n=len(X['read_records'])
  try:call()
  except(AssertionError,KeyError,ValueError,TypeError)as e:
   if reads_must_be_zero:assert len(X['read_records'])==n
   no_reads.append(dict(name=name,error_type=type(e).__name__,message=str(e),additional_reads=len(X['read_records'])-n));return
  raise AssertionError('accepted negative '+name)
 for key in ('source_index','origin_index','member_path_map','source_preparation_report','source_preparation_handoff','candidate','materializer','materializer_packet','complete_source_custody','composition_index'):
  bad=copy.deepcopy(q);bad[key]=copy.deepcopy(SB['FROZEN'][key]);reject('prior endpoint cannot replace unified '+key,lambda bad=bad:SB['verify_inputs'](X['read'],bad,X['inventory']),True)
 for key in ('functions','blocks','instructions','external_calls','unit_count'):
  bad=copy.deepcopy(q);bad['expected_source_counts'][key]+=1;reject('exact original count '+key,lambda bad=bad:SB['verify_inputs'](X['read'],bad,X['inventory']),True)
 for key in ('image_bytes','stack_bytes'):
  bad=copy.deepcopy(q);bad['limits'][key]+=4096;reject('original upper bound '+key,lambda bad=bad:SB['verify_inputs'](X['read'],bad,X['inventory']),True)
 proof=result['preparation_proof'];actual=result['actual_preparation'];rows=actual['output_rows']
 variants=[]
 b=copy.deepcopy(actual);b['runtime_input_readback']=b['runtime_input_readback'][:-1];variants.append(('missing real terminal read',b))
 b=copy.deepcopy(actual);b['runtime_input_readback'][0]['version']['st_size']+=1;variants.append(('actual size identity mismatch',b))
 b=copy.deepcopy(actual);b['runtime_input_readback'][0]['version']['st_ino']=True;variants.append(('boolean inode is not integer identity',b))
 b=copy.deepcopy(actual);b['runtime_input_readback'][0]['result']['sha256']='0'*64;variants.append(('actual content pin mismatch',b))
 b=copy.deepcopy(actual);b['runtime_input_readback'][0],b['runtime_input_readback'][1]=b['runtime_input_readback'][1],b['runtime_input_readback'][0];variants.append(('actual read order changed',b))
 b=copy.deepcopy(actual);b['runtime_input_readback'][-1]['version']['st_ctime_ns']+=1;variants.append(('terminal physical identity changed',b))
 b=copy.deepcopy(actual);b['materialization_resource']['cpu_seconds']+=1;variants.append(('original preparation resource changed',b))
 b=copy.deepcopy(actual);b['full_SOURCE_admission']=True;variants.append(('source qualification invented',b))
 b=copy.deepcopy(actual);b['output_rows'].pop(next(iter(b['output_rows'])));variants.append(('one original output removed',b))
 for name,bad in variants:reject(name,lambda bad=bad:SB['verify_actual_unified_preparation'](bad,proof,rows),True)
 complete=result['source_relation'];summary=dict(schema='r54.unified-page-stack.complete-local-source-binding-check.v1',status='PASS_COMPLETE_ORIGINAL_AND_UNIFIED_LOCAL_SOURCE_CHECKS',original_verifier_prefix=pin(original),current_verifier=pin(current),numeric_original_reads=342,unified_actual_reads=345,numeric_original_inputs=114,unified_actual_inputs=115,original_and_unified_members=[110,110],source82_whole_equal=complete['all82_physical_inputs_byte_identical'],canonical14_whole_equal=complete['all14_canonical_clients_byte_identical'],matching_other13_whole_equal=complete['other13_matching_clients_byte_identical'],matching_tensor=pin(result['groups']['client14']['heptatorch/_tensor.py']),complete_current_summary=complete['current_summary'],all_original14_limits=q['limits'],returned_watched_inputs=len(result['watched_inputs']),returned_ordered_reads=len(result['ordered_readback']),negative_count=len(no_reads),negative_results=no_reads,actual_reports={'numeric':SB['FROZEN']['source_preparation_report'],'unified':q['source_preparation_report']},local_input_mode='Pinned full byte copies with local closed-tree inventory callback; no physical H identity was re-observed locally.',all_source_predicates_executed=True,actual_H_cold_executed=False,previous_native_full_byte_comparison_executed=False,local_elapsed_seconds=time.monotonic()-start,local_cpu_seconds=time.process_time()-cpu,local_peak_rss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,qualification=None,full_SOURCE_admission=None,original32_qualification=None,full3043_qualification=None)
 (P/'LOCAL_COMPLETE_SOURCE_BINDING_CHECK.json').write_bytes(enc(summary))
 print(json.dumps({k:summary[k]for k in('status','negative_count','returned_watched_inputs','returned_ordered_reads','local_elapsed_seconds','local_cpu_seconds','local_peak_rss_kib')},sort_keys=True))
if __name__=='__main__':main()
