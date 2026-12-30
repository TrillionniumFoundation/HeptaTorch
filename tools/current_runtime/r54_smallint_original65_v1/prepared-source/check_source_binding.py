import copy,hashlib,json,tarfile,time,types
from pathlib import Path
ROOT=Path(__file__).resolve().parent;OUT=ROOT/'prepared';MAT=ROOT.parent/'smallint-materialize-v1'
W=Path('/workspace/scratch/d5c0a953b5f8')
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def module(raw,path,name):
 m=types.ModuleType(name);m.__file__=str(path);exec(compile(raw,str(path),'exec'),m.__dict__);return m
started=time.monotonic();q=json.loads((OUT/'REQUEST.ready.json').read_bytes())
D=module((OUT/'MATERIALIZE_SOURCE110.py').read_bytes(),OUT/'MATERIALIZE_SOURCE110.py','local_complete_source_derivation')
packet_raw=(OUT/'MATERIALIZER_PACKET.json').read_bytes();packet=json.loads(packet_raw);lookup={}
old=W/'sgd-original3043-performance-audit-v1/integration/expected'
for name,key in [('SOURCE_INDEX','source_index'),('ORIGIN_SOURCE_INDEX','origin_index'),('MEMBER_PATH_MAP','member_map')]:
 raw=json.loads((old/(name+'_WHOLE_METADATA_INVERSE.json')).read_bytes())['before']['whole_utf8'].encode();e=packet['request'][key]
 assert pin(raw)=={k:e[k]for k in ('bytes','sha256')};lookup[e['path']]=raw
patch=json.loads(packet['patch_utf8'])
archive=(W/'type54-static/SOURCE.tar.xz').read_bytes();assert pin(archive)==patch['baseline_archive']
with tarfile.open(W/'type54-static/SOURCE.tar.xz','r:xz')as ar:
 ms=ar.getmembers();assert len(ms)==110 and all(m.isfile()for m in ms)
 source={m.name:ar.extractfile(m).read()for m in ms}
assert {n:pin(b)for n,b in source.items()}==patch['all110_before']
ix=json.loads(lookup[packet['request']['source_index']['path']])
for g,d,c in D.GROUPS:
 for name,e in ix[g].items():lookup[e['path']]=source[d+'/'+name]
assert len(lookup)==113
def read(e):
 b=lookup[e['path']];assert pin(b)=={k:e[k]for k in ('bytes','sha256')};return b
files,proof=D.derive(read,packet)
local_tree=ROOT/'local-current-tree';local_tree.mkdir(exist_ok=True)
for n,b in files.items():
 lookup[packet['request']['output']+'/'+n]=b;p=local_tree/n;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(b)
for key,name in [('materializer','MATERIALIZE_SOURCE110.py'),('materializer_packet','MATERIALIZER_PACKET.json')]:lookup[q[key]['path']]=(OUT/name).read_bytes()
for key,name in [('source_preparation_report','ACTUAL_SOURCE_REPORT.json'),('source_preparation_handoff','ACTUAL_SOURCE_HANDOFF.json')]:
 b=(ROOT/name).read_bytes();assert pin(b)=={k:q[key][k]for k in ('bytes','sha256')};lookup[q[key]['path']]=b
 (local_tree/('REPORT.json'if key=='source_preparation_report'else'HANDOFF.json')).write_bytes(b)
lookup[packet['request']['output']+'/REQUEST.original.json']=packet_raw;(local_tree/'REQUEST.original.json').write_bytes(packet_raw)
SB=module((OUT/'SMALLINT_SOURCE_BINDING.py').read_bytes(),OUT/'SMALLINT_SOURCE_BINDING.py','local_smallint_source_binding')
inventories=[]
def inventory(mod,logical,names):
 assert logical==packet['request']['output'];actual=mod.closed_tree(local_tree,names);inventories.append(actual);return actual
P=SB.verify_inputs(read,q,inventory)
assert len(P['rows']['source82'])==82 and len(P['rows']['client14'])==len(P['rows']['canonical_client14'])==14 and len(inventories)==1 and len(inventories[0])==123
actual=json.loads((ROOT/'ACTUAL_SOURCE_REPORT.json').read_bytes());expected_rows=actual['output_rows'];negative=[]
def reject(name,fn,mutation):
 try:fn()
 except Exception as e:negative.append(dict(name=name,error_type=type(e).__name__,error=str(e),mutation=mutation))
 else:raise AssertionError('accepted negative '+name)
for key,value in [('candidate',q['candidate']+'-wrong'),('expected_source_counts',dict(q['expected_source_counts'],instructions=211357)),('limits',dict(q['limits'],image_bytes=33554432)),('source_preparation_report',dict(q['source_preparation_report'],sha256='0'*64))]:
 bad=copy.deepcopy(q);bad[key]=value;reject('endpoint-'+key,lambda bad=bad:SB.verify_inputs(read,bad,inventory),dict(path=[key],before=q[key],after=value))
changes=[(['all_outputs_whole_readback'],False),(['source_members'],109),(['changed_members'],3),(['unchanged_members'],107),(['materialization_resource','cpu_seconds'],61),(['full_SOURCE_admission'],True),(['output_rows','SOURCE_INDEX.json','sha256'],'0'*64),(['runtime_input_readback',0,'result','bytes'],1),(['runtime_input_readback',0,'version','st_size'],1),(['runtime_input_readback',113,'version','st_ctime_ns'],0),(['whole_reads'],225),(['runtime_input_readback'],actual['runtime_input_readback'][:-1])]
for number,(path,value)in enumerate(changes):
 bad=copy.deepcopy(actual);node=bad
 for key in path[:-1]:node=node[key]
 before=node[path[-1]];node[path[-1]]=copy.deepcopy(value)
 reject('actual-preparation-'+str(number),lambda bad=bad:SB.verify_actual_preparation(bad,proof,expected_rows),dict(path=path,before=before,after=value,complete_mutant=pin(enc(bad))))
assert len(negative)==16
result=dict(schema='r54.smallint-classify.supervised65.local-source-binding-check.v1',status='PASS_LOCAL_FULL_SOURCE_BINDING_ONLY',actual_source_report=q['source_preparation_report'],complete_actual_report_compared_to_fresh_derivation=True,source_inputs=113,actual_recorded_readbacks=339,current_output_files=123,unique_binding_inputs=len(P['watched_inputs']),ordered_binding_reads=len(P['ordered_readback']),closed_local_fixture_inventory=pin(enc(inventories[0])),complete_source_counts={k:P['index'][k]for k in ('functions','blocks','instructions','external_calls','unit_count')},negative_controls=negative,production_inventory_code_unchanged=True,local_fixture_path_mapping_explicit=True,H_executed=False,compiler_executed=False,native_executed=False,qualification=None,elapsed_seconds=time.monotonic()-started)
(OUT/'LOCAL_SOURCE_BINDING_CHECK.json').write_bytes(enc(result))
print(json.dumps({k:v for k,v in result.items()if k!='negative_controls'},sort_keys=True))
