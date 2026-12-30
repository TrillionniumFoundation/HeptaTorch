"""Full local read-only binding replay using the real H materialization report.

Only physical reader paths and the inventory root are mapped to local files.
All 114 original inputs, 120 outputs, source gates and actual342 read records
remain complete. No compiler, linker, model, Torch or native is executed.
"""
import ast,copy,hashlib,json,resource,signal,time,types
from pathlib import Path
W=Path('/workspace/scratch/d5c0a953b5f8/numeric-recovery-v2')
P=Path('/tmp/heptatorch-copy-phase64-supervised65-prepared-v1')
M=Path('/tmp/heptatorch-copy-materialization-prepared-v2')
BASE=Path('/tmp/heptatorch-numeric-copy-entry-v1/candidate')

def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def mod(raw,path,name):
 m=types.ModuleType(name);m.__file__=str(path);exec(compile(raw,str(path),'exec'),m.__dict__);return m

def main():
 resource.setrlimit(resource.RLIMIT_AS,(4294967296,4294967296));resource.setrlimit(resource.RLIMIT_CPU,(600,600));signal.alarm(600)
 started=time.monotonic();cpu=time.process_time()
 packet_raw=(M/'PACKET.json').read_bytes();packet=json.loads(packet_raw);mq=packet['request']
 q=json.loads((P/'REQUEST.ready.json').read_bytes())
 D=mod((M/'MATERIALIZE_SOURCE110.py').read_bytes(),M/'MATERIALIZE_SOURCE110.py','local_materializer')
 relation=json.loads((W/'COMPLETE110_RELATION.json').read_bytes())
 steps={r['path']:r for r in relation['whole_file_edits']+relation['client_edits']}
 oldmanifest=json.loads((W/'MANIFEST_WHOLE_INVERSE.json').read_bytes())['before_utf8'].encode()
 metadata={mq[k]['path']:(W/n).read_bytes()for k,n in [('source_index','SOURCE_INDEX.json'),('origin_index','ORIGIN_SOURCE_INDEX.json'),('member_map','MEMBER_PATH_MAP.json'),('composition_index','COMPOSITION_INDEX.json')]}
 prefix=str(Path(mq['source_index']['path']).parent)+'/candidate/'
 records=[];lookup=dict(metadata)
 def read(e):
  if e['path']in lookup:b=lookup[e['path']]
  else:
   assert e['path'].startswith(prefix)
   n=e['path'][len(prefix):];b=(BASE/n).read_bytes()
   if n in steps:
    s=steps[n];a,z=s['before_utf8'].encode(),s['after_utf8'].encode();at=s['offset'];assert pin(b)==s['whole_after']and b[at:at+len(z)]==z
    b=b[:at]+a+b[at+len(z):];assert pin(b)==s['whole_before']
   if n=='source82/tools/current_runtime/source/manifest.json':b=oldmanifest
  assert pin(b)=={k:e[k]for k in ('bytes','sha256')};records.append(dict(input=e,result=pin(b)));return b
 files,proof=D.derive(read,packet)
 assert len(files)==120 and {n:pin(b)for n,b in files.items()}==D.EXPECTED_OUTPUTS
 fixture=Path('/tmp/heptatorch-copy-phase64-supervised65-fixture-v1');fixture.mkdir(exist_ok=False)
 for n,b in files.items():
  lookup[mq['output']+'/'+n]=b;p=fixture/n;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(b)
 for key,name in [('materializer','MATERIALIZE_SOURCE110.py'),('materializer_packet','MATERIALIZER_PACKET.json')]:lookup[q[key]['path']]=(P/name).read_bytes()
 for key,name in [('source_preparation_report','REPORT.json'),('source_preparation_handoff','HANDOFF.json')]:
  b=(W/'materialization-v2-actual'/name).read_bytes();assert pin(b)=={k:q[key][k]for k in ('bytes','sha256')};lookup[q[key]['path']]=b;(fixture/name).write_bytes(b)
 lookup[mq['output']+'/REQUEST.original.json']=packet_raw;(fixture/'REQUEST.original.json').write_bytes(packet_raw)
 SB=mod((P/'SMALLINT_SOURCE_BINDING.py').read_bytes(),P/'SMALLINT_SOURCE_BINDING.py','local_actual_source_binding')
 inventories=[]
 def inventory(module,logical,names):
  assert logical==mq['output'];v=module.closed_tree(fixture,names);inventories.append(v);return v
 result=SB.verify_inputs(read,q,inventory)
 assert len(result['rows']['source82'])==82 and len(result['rows']['client14'])==len(result['rows']['canonical_client14'])==14
 assert len(inventories)==1 and len(inventories[0])==123
 actual=json.loads((W/'materialization-v2-actual/REPORT.json').read_bytes());negative=[]
 def reject(name,fn,mutation):
  try:fn()
  except Exception as e:negative.append(dict(name=name,error_type=type(e).__name__,error=str(e),mutation=mutation))
  else:raise AssertionError('accepted '+name)
 for key,value in [('candidate',q['candidate']+'-wrong'),('expected_source_counts',dict(q['expected_source_counts'],external_calls=26480)),('limits',dict(q['limits'],image_bytes=33554432)),('source_preparation_report',dict(q['source_preparation_report'],sha256='0'*64))]:
  bad=copy.deepcopy(q);bad[key]=value;reject('endpoint-'+key,lambda bad=bad:SB.verify_inputs(read,bad,inventory),dict(path=[key],before=q[key],after=value))
 changes=[(['all_outputs_whole_readback'],False),(['source_members'],109),(['changed_members'],5),(['unchanged_members'],105),(['materialization_resource','cpu_seconds'],16),(['full_SOURCE_admission'],True),(['output_rows','SOURCE_INDEX.json','sha256'],'0'*64),(['runtime_input_readback',0,'result','bytes'],1),(['runtime_input_readback',0,'version','st_size'],1),(['runtime_input_readback',114,'version','st_ctime_ns'],0),(['whole_reads'],227),(['runtime_input_readback'],actual['runtime_input_readback'][:-1])]
 for i,(path,value)in enumerate(changes):
  bad=copy.deepcopy(actual);node=bad
  for key in path[:-1]:node=node[key]
  before=node[path[-1]];node[path[-1]]=copy.deepcopy(value)
  reject('actual-preparation-'+str(i),lambda bad=bad:SB.verify_actual_preparation(bad,proof,actual['output_rows']),dict(path=path,before=before,after=value,complete_mutant=pin(enc(bad))))
 assert len(negative)==16
 report=dict(schema='r54.copy-phase64.supervised65.full-local-binding.v1',status='PASS_FULL_ACTUAL_SOURCE_BINDING_NO_BUILD',
  actual_report=q['source_preparation_report'],complete_actual_report_equals_fresh_derivation=True,
  source_inputs=114,actual_recorded_reads=342,current_output_files=123,complete_local_read_records=records,
  binding_unique_inputs=len(result['watched_inputs']),binding_ordered_reads=len(result['ordered_readback']),complete_binding_reads=result['ordered_readback'],
  complete_input_rows=result['watched_inputs'],source_counts={k:result['index'][k]for k in ('functions','blocks','instructions','external_calls','unit_count')},
  all14_limits=result['index']['limits'],negative_controls=negative,complete_fixture_inventory=inventories[0],
  local_physical_reader_and_inventory_mapping_only=True,H_execution=False,native_execution=False,compiler_linker_execution=False,
  full_SOURCE_admission=None,qualification=None,elapsed_seconds=time.monotonic()-started,cpu_seconds=time.process_time()-cpu,max_rss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
 signal.alarm(0);raw=enc(report);(P/'LOCAL_COMPLETE_SOURCE_BINDING_CHECK.json').write_bytes(raw)
 print(json.dumps(dict(status=report['status'],inputs=report['binding_unique_inputs'],reads=report['binding_ordered_reads'],negatives=len(negative),report=pin(raw),elapsed_seconds=report['elapsed_seconds'],max_rss_kib=report['max_rss_kib']),sort_keys=True))

if __name__=='__main__':main()
