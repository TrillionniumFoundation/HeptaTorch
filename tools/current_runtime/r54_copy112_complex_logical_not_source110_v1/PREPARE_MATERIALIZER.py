"""Freeze the merged-source create-only producer; no remote execution."""
from pathlib import Path
import ast,hashlib,json

HERE=Path(__file__).resolve().parent
OLD=HERE.parent/'logical-not-source110-v1'
BASE=Path('/tmp/heptatorch-copy112-logical-not-combined-v1/candidate')
NEW=Path('/tmp/heptatorch-copy112-complex-logical-not-source110-v1/candidate')
H='/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1'

def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def put(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 if p.exists():need(p.read_bytes()==b,'existing isolated output differs: '+str(p))
 else:
  with p.open('xb')as f:f.write(b)

def main():
 original=(OLD/'prepared/MATERIALIZE_LOGICAL_NOT_SOURCE110.py').read_bytes()
 need(pin(original)==dict(bytes=48140,sha256='0c1564f086d7ae6e52bd27eb606884459e4a03715d735944f093421c7b793b23'),'entire actual original source materializer')
 patch_raw=(HERE/'prepared/PATCH_WITH_WHOLE_INVERSES.json').read_bytes();prepared_raw=(HERE/'prepared/COMPLETE110_RELATION.json').read_bytes()
 patch,prepared=json.loads(patch_raw),json.loads(prepared_raw)
 report_raw=(HERE/'original/SOURCE_REPORT.actual.json').read_bytes();report=json.loads(report_raw)
 index_raw=(HERE/'original/SOURCE_INDEX.actual.json').read_bytes();old=json.loads(index_raw)
 need(pin(index_raw)=={k:report['source_index'][k]for k in('bytes','sha256')},'actual whole source index equality')
 q=dict(schema='r54.copy112-complex-logical-not.complete110-materialization-request.v1',parent=H,
   output=H+'/r54-copy112-complex-logical-not-source110-v1',staging=H+'/r54-copy112-complex-logical-not-source110-v1.staging',
   source_index=report['source_index'],origin_index=report['origin_index'],member_map=report['member_path_map'],
   parent_materialization=dict(path=H+'/r54-copy112-autograd-source110-v1/REPORT.json',**pin(report_raw)),
   parent_source_relation=report['derivation'],index_keys=sorted(old),limits=old['limits'],
   counts={k:old[k]for k in('functions','blocks','instructions','unit_count','external_calls')},
   after_counts={k:prepared['candidate'][k]for k in('functions','blocks','instructions')},
   after_external_calls=prepared['after_external_calls'],builder=prepared['original_builder'],patch=pin(patch_raw),prepared_relation=pin(prepared_raw),
   before_member_bytes=sum(r['before']['bytes']for r in prepared['members']),after_member_bytes=sum(r['after']['bytes']for r in prepared['members']))
 packet=dict(request=q,patch_utf8=patch_raw.decode(),prepared_relation_utf8=prepared_raw.decode());packet_raw=enc(packet)
 need(len(packet_raw)<=1048576,'original one-MiB stdin cap')
 put(HERE/'prepared/REQUEST.json',enc(q));put(HERE/'prepared/PACKET.json',packet_raw)
 current=original;steps=[]
 def edit(a,b):
  nonlocal current
  if isinstance(a,str):a=a.encode()
  if isinstance(b,str):b=b.encode()
  need(a!=b and current.count(a)==1,'unique entire controller edit')
  at=current.index(a);before=current;current=current[:at]+b+current[at+len(a):]
  steps.append(dict(offset=at,before=a.decode(),after=b.decode(),whole_before=pin(before),whole_after=pin(current)))
 text=current.decode();edit(text[text.index('def derive('):text.index('\nclass Reader:')],(HERE/'COMPLEX_COPY_DERIVE.py').read_bytes())
 edit('r54.logical-not.complete110-materialization-handoff.v1','r54.copy112-complex-logical-not.complete110-materialization-handoff.v1')
 line=next(x for x in current.decode().splitlines(keepends=True)if x.startswith('FROZEN='));edit(line,'FROZEN=json.loads('+repr(json.dumps(q,sort_keys=True,separators=(',',':')))+')\n')
 line=next(x for x in current.decode().splitlines(keepends=True)if x.startswith('PACKET_PIN='));edit(line,'PACKET_PIN='+repr(pin(packet_raw))+'\n')
 ns={'__name__':'copy112_complex_logical_not_local_derivation'};exec(compile(current,'MATERIALIZE_COMPLEX_COPY_SOURCE110.py','exec'),ns)
 mapping={q['source_index']['path']:HERE/'original/SOURCE_INDEX.actual.json',q['origin_index']['path']:HERE/'original/ORIGIN_SOURCE_INDEX.json',q['member_map']['path']:HERE/'original/MEMBER_PATH_MAP.json',q['parent_materialization']['path']:HERE/'original/SOURCE_REPORT.actual.json',q['parent_source_relation']['path']:HERE/'original/COMPLETE110_SOURCE_RELATION.json'}
 for group,d,count in ns['GROUPS']:
  need(len(old[group])==count,'entire actual source index population')
  for name,e in old[group].items():mapping[e['path']]=BASE/d/name
 reads=[]
 def read(e):
  raw=mapping[e['path']].read_bytes();need(pin(raw)=={k:e[k]for k in('bytes','sha256')},'whole actual fixed input');reads.append(e);return raw
 files,proof=ns['derive'](read,packet)
 need(len(files)==121 and len(mapping)==115 and len(reads)==230,'entire original input output and read populations')
 for name,raw in files.items():
  if name.startswith('candidate/'):need((NEW/name[len('candidate/'):]).read_bytes()==raw,'complete independent candidate agreement')
  else:put(HERE/'prepared/expected'/name,raw)
 outputs={n:pin(b)for n,b in sorted(files.items())}
 line=next(x for x in current.decode().splitlines(keepends=True)if x.startswith('EXPECTED_OUTPUTS='));edit(line,'EXPECTED_OUTPUTS=json.loads('+repr(json.dumps(outputs,sort_keys=True,separators=(',',':')))+')\n')
 ast.parse(current);compile(current,'MATERIALIZE_COMPLEX_COPY_SOURCE110.py','exec')
 inverse=dict(schema='r54.copy112-complex-logical-not.materializer-whole-inverse.v1',before=dict(**pin(original),whole_utf8=original.decode()),after=dict(**pin(current),whole_utf8=current.decode()),edits=steps)
 need(ns['inverse'](inverse,current)['edits']==5,'five entire controller inverse steps')
 helpers=['need','pin','unique','parse','ordinary','fsync_dir','ident','whole','inverse','encoded','row','relative','metadata_inverse','Reader','write','publish','closed_tree']
 def bodies(raw):
  text=raw.decode();return{n.name:ast.get_source_segment(text,n)for n in ast.parse(text).body if isinstance(n,(ast.FunctionDef,ast.ClassDef))}
 aa,bb=bodies(original),bodies(current);need(all(aa[n]==bb[n]for n in helpers),'all17 safety read and publication helpers identical')
 put(HERE/'prepared/MATERIALIZE_COMPLEX_COPY_SOURCE110.py',current)
 put(HERE/'prepared/MATERIALIZER_WHOLE_INVERSE.json',enc(inverse))
 put(HERE/'prepared/LOCAL_DERIVATION.json',enc(dict(status='PASS_LOCAL_ALL110_ORIGINAL64_14_SOURCE_DERIVATION_ONLY',controller=pin(current),packet=pin(packet_raw),complete_output_rows=outputs,proof=proof,local_fixture_map={k:str(v)for k,v in mapping.items()},helpers_equal=helpers,H_operations=0,native_executed=False)))
 old_launch_raw=(OLD/'prepared/MATERIALIZATION_LAUNCH.json').read_bytes();old_launch=json.loads(old_launch_raw)
 need(old_launch['args'][:4]==['-I','-S','-B','-c']and old_launch['args'][4].encode()==original and old_launch['timeout_seconds']==35 and old_launch['memory_max_bytes']==268435456,'whole original resource envelope')
 launch=dict(old_launch,args=old_launch['args'][:4]+[current.decode()],stdin=packet_raw.decode(),idempotency_key='r54-copy112-complex-logical-not-source110-materialization-v1');launch_raw=enc(launch)
 li=ns['metadata_inverse'](old_launch_raw,launch_raw);need({tuple(e['path'])for e in li['edits']}=={('args',),('stdin',),('idempotency_key',)},'only complete launch command stdin and unique identity change')
 put(HERE/'prepared/MATERIALIZATION_LAUNCH.json',launch_raw);put(HERE/'prepared/LAUNCH_WHOLE_INVERSE.json',enc(li))
 contract=dict(schema='r54.copy112-complex-logical-not.source-only-producer.v1',controller=pin(current),packet=pin(packet_raw),launch=pin(launch_raw),source_index=proof['source_index'],origin_index=proof['origin_index'],member_map=proof['member_path_map'],continuation=proof['unbound_continuation'],input_population=115,source_population=110,payload_outputs=121,actual_outputs=124,changed_members=3,unchanged_members=107,changed_functions=3,unchanged_functions=4467,preserved_copy_functions=patch['preserved_copy_functions'],before_counts=q['counts'],after_counts=dict(q['after_counts'],external_calls=q['after_external_calls'],unit_count=64),original14_limits=q['limits'],materialization_budget=dict(cpu_seconds=15,alarm_seconds=30,outer_seconds=35,memory_max_bytes=268435456,nice=19),native_image=None,original112_actual=None,public_api112_actual=None,full_SOURCE=None,qualification_inherited=False)
 put(HERE/'prepared/PRODUCER_CONTRACT.json',enc(contract))
 print(json.dumps(dict(status='PASS_LOCAL_COMPLETE_MERGED_SOURCE_PRODUCER',controller=pin(current),packet=pin(packet_raw),launch=pin(launch_raw),source_index=proof['source_index'],counts=q['after_counts'],imports=q['after_external_calls']),sort_keys=True),flush=True)

if __name__=='__main__':main()
