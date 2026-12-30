"""Reexecute complete genuine65 authority and source binding locally; no machine/native.

The only local substitutions are the path reader and source-directory inventory.
Every source byte, original parser, inverse, actual MCP string and predicate runs.
"""
import copy,hashlib,json,resource,signal,time,types
from pathlib import Path
W=Path('/workspace/scratch/d5c0a953b5f8/numeric-recovery-v2')
P=Path('/tmp/heptatorch-copy-phase64-machine-prepared-v2')
C=Path('/tmp/heptatorch-copy-phase64-supervised65-prepared-v1')
F=Path('/tmp/heptatorch-copy-phase64-supervised65-fixture-v1')
M=Path('/tmp/heptatorch-copy-materialization-prepared-v2')
BASE=Path('/tmp/heptatorch-numeric-copy-entry-v1/candidate')
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
class MissingLocalTool(Exception):pass
def main():
 resource.setrlimit(resource.RLIMIT_AS,(4294967296,4294967296));resource.setrlimit(resource.RLIMIT_CPU,(600,600));signal.alarm(600)
 started=time.monotonic();cpu=time.process_time()
 controller=(P/'CURRENT_MACHINE_READBACK.py').read_bytes();prefix=controller[:controller.index(b'need(sys.flags.isolated and sys.flags.no_site')]
 q=json.loads((P/'REQUEST.ready.json').read_bytes());cq=json.loads((C/'REQUEST.ready.json').read_bytes());cr=json.loads((W/'supervised65-actual-v1/REPORT.json').read_bytes());build=json.loads((W/'supervised65-actual-v1/build.json').read_bytes())
 packet=json.loads((M/'PACKET.json').read_bytes());mq=packet['request'];lookup={};reads=[]
 relation=json.loads((W/'COMPLETE110_RELATION.json').read_bytes());steps={x['path']:x for x in relation['whole_file_edits']+relation['client_edits']}
 metadata={mq[k]['path']:(W/n).read_bytes()for k,n in [('source_index','SOURCE_INDEX.json'),('origin_index','ORIGIN_SOURCE_INDEX.json'),('member_map','MEMBER_PATH_MAP.json'),('composition_index','COMPOSITION_INDEX.json')]}
 lookup.update(metadata);oldprefix=str(Path(mq['source_index']['path']).parent)+'/candidate/';newprefix=mq['output']+'/'
 for f in F.rglob('*'):
  if f.is_file():lookup[newprefix+f.relative_to(F).as_posix()]=f.read_bytes()
 for key,n in [('controller','SUPERVISED_ORIGINAL65.py'),('original_controller','ORIGINAL_PAGE_CURSOR_SUPERVISED65.py'),('controller_adaptation','COMPLETE_CONTROLLER_INVERSE.json'),('materializer','MATERIALIZE_SOURCE110.py'),('materializer_packet','MATERIALIZER_PACKET.json'),('source_binding','SMALLINT_SOURCE_BINDING.py')]:lookup[cq[key]['path']]=(C/n).read_bytes()
 lookup[q['cold_request']['path']]=(C/'REQUEST.ready.json').read_bytes();lookup[q['cold_execution']['launch']['path']]=(C/'LAUNCH.ready.json').read_bytes()
 for key,n in [('cold_report','REPORT.json'),('build','build.json'),('product_readback','ORIGINAL65_PRODUCT_READBACK.json')]:lookup[q[key]['path']]=(W/'supervised65-actual-v1'/n).read_bytes()
 for key in('start','status','streams'):lookup[q['cold_execution'][key]['path']]=(P/('SUPERVISED65_'+key.upper()+'.raw.json')).read_bytes()
 for key,n in [('readback_controller','CURRENT_MACHINE_READBACK.py'),('original_readback_controller','ORIGINAL_MACHINE_READBACK.py'),('controller_adaptation','MACHINE_ADAPTATION.json')]:lookup[q[key]['path']]=(P/n).read_bytes()
 inventories=[];sb_results=[]
 def read(row):
  path=row['path']
  if path in lookup:raw=lookup[path]
  else:
   if row in (cq['compiler'],cq['linker']):raise MissingLocalTool(row['path'])
   assert path.startswith(oldprefix),path
   n=path[len(oldprefix):];raw=(BASE/n).read_bytes()
   if n in steps:
    e=steps[n];a,b=e['before_utf8'].encode(),e['after_utf8'].encode();at=e['offset'];assert pin(raw)==e['whole_after'] and raw[at:at+len(b)]==b;raw=raw[:at]+a+raw[at+len(b):];assert pin(raw)==e['whole_before']
   if n=='source82/tools/current_runtime/source/manifest.json':raw=json.loads((W/'MANIFEST_WHOLE_INVERSE.json').read_bytes())['before_utf8'].encode()
  assert pin(raw)=={k:row[k]for k in('bytes','sha256')},path
  reads.append(dict(input=row,result=pin(raw)));return raw
 ns={'__name__':'_current_machine_metadata_local','__file__':q['readback_controller']['path']};exec(compile(prefix,q['readback_controller']['path'],'exec'),ns);ns['read']=read
 original_module=ns['module']
 def module(name,row,expected):
  m=original_module(name,row,expected)
  if row==cq['source_binding']:
   def local_verify(reader,request):
    def inventory(D,path,names):
     assert path==mq['output'];result=D.closed_tree(F,names);inventories.append(result);return result
    result=m.verify_inputs(reader,request,inventory);sb_results.append(result)
    lookup[cr['complete_source_relation']['path']]=enc(result['source_relation'])
    lookup[cr['actual_source_preparation']['path']]=enc(result['actual_preparation'])
    value=dict(schema='r54.copy-entry-phase64.supervised65.complete-input-binding.v1',source_index=request['source_index'],origin_index=request['origin_index'],member_path_map=request['member_path_map'],composition_index=request['composition_index'],source_relation=cr['complete_source_relation'],actual_source_preparation=cr['actual_source_preparation'],whole_input_rows=result['watched_inputs'],ordered_readback=result['ordered_readback'],source_only=True,full_SOURCE_admission=None,qualification=None)
    lookup[cr['complete_input_binding']['path']]=enc(value)
    return result
   m.verify=local_verify
  return m
 ns['module']=module
 index=json.loads(read(q['source_index']));builder=module('_original_builder_local',index['source82']['tools/current_runtime/build.py'],cq['builder'])
 local_full_returned=False
 try:
  fact=ns['verify_h_cold'](q,cr,build,index,builder);local_full_returned=True
 except MissingLocalTool as e:
  fact=dict(status='LOCAL_GENUINE_SOURCE_AND_AUTHORITY_REACHED_FINAL_WATCH_TOOL_ENTITY_MISSING',first_missing_path=str(e),missing_local_tool_rows=[cq['compiler'],cq['linker']],production_final_watch_code_unchanged=True,production_H_machine_must_read_all_original_tools=True)
 assert len(sb_results)==1 and len(sb_results[0]['watched_inputs'])==239 and len(sb_results[0]['ordered_readback'])==592
 assert len(inventories)==1 and len(inventories[0])==123
 # Original metadata-only prefix retains all launch, actual terminal and65 pair checks.
 start=prefix.index(b'def verify_h_cold(Q, CR, J, I, M):\n');stop=prefix.index(b'    adaptation = parse(read(request["controller_adaptation"]))\n',start)
 metadata=prefix[start:stop]+b'    return {"metadata_pairs": len(children), "job_id": job_id}\n'
 check={'__name__':'_actual65_metadata_negative'};exec(compile(prefix,q['readback_controller']['path'],'exec'),check);check['read']=read;exec(compile(metadata,'<complete-metadata-prefix>','exec'),check)
 assert check['verify_h_cold'](q,cr,build,index,builder)['metadata_pairs']==65
 negatives=[]
 def reject(name,qr,rr,jj,mutations=None):
  saved={}
  if mutations:
   for path,raw in mutations.items():saved[path]=lookup[path];lookup[path]=raw
  try:
   try:check['verify_h_cold'](qr,rr,jj,index,builder)
   except Exception as e:negatives.append(dict(name=name,error_type=type(e).__name__,error=str(e)))
   else:raise AssertionError('negative accepted: '+name)
  finally:lookup.update(saved)
 for key,value in [('status','FAIL_DIAGNOSTIC'),('all65_products_fully_read',False),('all6_source_changes_and104_unchanged_checked',False),('changed_client_files',0),('unchanged_client_files',28),('all64_imported_call_occurrences',26480),('original65_child_argv_cwd_env_runtime_observed',False),('previous_native_identity_inherited',True),('elapsed_seconds',601.0)]:
  bad=copy.deepcopy(cr);bad[key]=value;reject('cold-'+key,q,bad,build)
 for role,key,value in [('start','reused',True),('status','timed_out',True),('status','automatic_retry',True),('status','output_durable',False),('status','exit_code',1)]:
  badq=copy.deepcopy(q);row=badq['cold_execution'][role];v=json.loads(lookup[row['path']]);v[key]=value;raw=enc(v);row.update(pin(raw));reject('actual-'+role+'-'+key,badq,cr,build,{row['path']:raw})
 for path,value in [(('stdout','eof'),False),(('stdout','size'),0),(('stdout','next_offset'),1)]:
  badq=copy.deepcopy(q);row=badq['cold_execution']['streams'];v=json.loads(lookup[row['path']]);v[path[0]][path[1]]=value;raw=enc(v);row.update(pin(raw));reject('stream-'+path[1],badq,cr,build,{row['path']:raw})
 bad=copy.deepcopy(cr);bad['children'][0]['env']={'PATH':'/bin'};reject('child-environment',q,bad,build)
 bad=copy.deepcopy(build);bad['processes'][0]['stderr_EOF']=False;reject('compiler-stderr-EOF',q,cr,bad)
 bad=copy.deepcopy(q);bad['native']=dict(bad['native'],sha256='0'*64);reject('prior-native-cannot-bind',bad,cr,build)
 assert len(negatives)==20
 report=dict(schema='r54.copy-phase64.machine.complete-local-genuine-authority.v1',status='PASS_LOCAL_METADATA_AND_SOURCE_REPLAY_WITH_EXPLICIT_MISSING_LOCAL_TOOL_ENTITIES',actual_cold=q['cold_report'],actual_cold_authority_local_scope=fact,original_full_verify_h_cold_returned=local_full_returned,actual_three_MCP_raw_bytes_preserved=True,complete_source_binding_inputs=239,complete_source_binding_ordered_reads=592,all123_preparation_inventory_entries=inventories[0],all14_limits=cq['limits'],actual_report_source_recomputation=True,full_local_input_reads=reads,negative_controls=negatives,local_physical_reader_and_inventory_mapping_only=True,machine_decoding_executed=False,native_executed=False,compiler_linker_executed=False,full_SOURCE_qualification=None,elapsed_seconds=time.monotonic()-started,cpu_seconds=time.process_time()-cpu,max_rss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
 signal.alarm(0);raw=enc(report);(P/'LOCAL_GENUINE65_SOURCE_CHECK.json').write_bytes(raw);print(json.dumps(dict(status=report['status'],negatives=len(negatives),read_count=len(reads),report=pin(raw),elapsed_seconds=report['elapsed_seconds'],max_rss_kib=report['max_rss_kib']),sort_keys=True))

if __name__=='__main__':main()
