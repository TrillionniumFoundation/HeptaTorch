"""Freeze a create-only complete110 producer retaining the original limits."""
from pathlib import Path
import ast,hashlib,json
D=Path(__file__).resolve().parent
BASE=Path('/tmp/heptatorch-copy112-complex-logical-not-source110-v1/candidate')
NEW=D/'candidate'
H='/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1'
def need(x,m):
 if not x:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(j):return (json.dumps(j,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def put(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 if p.exists():need(p.read_bytes()==b,'existing isolated prepared output differs: '+str(p))
 else:
  with p.open('xb')as f:f.write(b)
def main():
 original=(D/'original/MATERIALIZE_COMPLEX_COPY_SOURCE110.py').read_bytes()
 need(pin(original)==dict(bytes=49882,sha256='0db80edf2557a7c3c45901948e970815293b824d1fa6d1eb58d5337af456f5b4'),'entire current actual complex source materializer')
 patch_raw=(D/'prepared/PATCH_WITH_WHOLE_INVERSES.json').read_bytes();prepared_raw=(D/'prepared/COMPLETE110_RELATION.json').read_bytes()
 patch,prepared=json.loads(patch_raw),json.loads(prepared_raw)
 report_raw=(D/'original/SOURCE_REPORT.actual.json').read_bytes();report=json.loads(report_raw)
 index_raw=(D/'original/SOURCE_INDEX.actual.json').read_bytes();old=json.loads(index_raw)
 need(pin(index_raw)=={k:report['source_index'][k]for k in('bytes','sha256')},'actual entire source index')
 q=dict(schema='r54.copy112-complex-compact8.complete110-materialization-request.v1',parent=H,
  output=H+'/r54-copy112-complex-compact8-source110-v1',staging=H+'/r54-copy112-complex-compact8-source110-v1.staging',
  source_index=report['source_index'],origin_index=report['origin_index'],member_map=report['member_path_map'],
  parent_materialization=dict(path=H+'/r54-copy112-complex-logical-not-source110-v1/REPORT.json',**pin(report_raw)),
  parent_source_relation=report['derivation'],index_keys=sorted(old),limits=old['limits'],
  counts={k:old[k]for k in('functions','blocks','instructions','unit_count','external_calls')},
  after_counts={k:prepared['candidate'][k]for k in('functions','blocks','instructions')},after_external_calls=prepared['after_external_calls'],
  builder=prepared['original_builder'],patch=pin(patch_raw),prepared_relation=pin(prepared_raw),
  before_member_bytes=sum(r['before']['bytes']for r in prepared['members']),after_member_bytes=sum(r['after']['bytes']for r in prepared['members']))
 packet=dict(request=q,patch_utf8=patch_raw.decode(),prepared_relation_utf8=prepared_raw.decode());packet_raw=enc(packet)
 need(len(packet_raw)<=1048576,'unchanged original one-MiB stdin cap')
 put(D/'prepared/REQUEST.json',enc(q));put(D/'prepared/PACKET.json',packet_raw)
 current=original;steps=[]
 def edit(a,b):
  nonlocal current
  if isinstance(a,str):a=a.encode()
  if isinstance(b,str):b=b.encode()
  need(a!=b and current.count(a)==1,'unique whole controller span')
  at=current.index(a);before=current;current=current[:at]+b+current[at+len(a):]
  steps.append(dict(offset=at,before=a.decode(),after=b.decode(),whole_before=pin(before),whole_after=pin(current)))
 text=current.decode();edit(text[text.index('def derive('):text.index('\nclass Reader:')],(D/'COMPACT8_DERIVE.py').read_bytes())
 edit('r54.copy112-complex-logical-not.complete110-materialization-handoff.v1','r54.copy112-complex-compact8.complete110-materialization-handoff.v1')
 line=next(x for x in current.decode().splitlines(keepends=True)if x.startswith('FROZEN='));edit(line,'FROZEN=json.loads('+repr(json.dumps(q,sort_keys=True,separators=(',',':')))+')\n')
 line=next(x for x in current.decode().splitlines(keepends=True)if x.startswith('PACKET_PIN='));edit(line,'PACKET_PIN='+repr(pin(packet_raw))+'\n')
 ns={'__name__':'compact8_source_local_derivation'};exec(compile(current,'MATERIALIZE_COMPACT8_SOURCE110.py','exec'),ns)
 mapping={q['source_index']['path']:D/'original/SOURCE_INDEX.actual.json',q['origin_index']['path']:D/'original/ORIGIN_SOURCE_INDEX.json',q['member_map']['path']:D/'original/MEMBER_PATH_MAP.json',q['parent_materialization']['path']:D/'original/SOURCE_REPORT.actual.json',q['parent_source_relation']['path']:D/'original/COMPLETE110_SOURCE_RELATION.json'}
 for g,d,c in ns['GROUPS']:
  need(len(old[g])==c,'entire original source index population')
  for n,e in old[g].items():mapping[e['path']]=BASE/d/n
 reads=[]
 def read(e):
  raw=mapping[e['path']].read_bytes();need(pin(raw)=={k:e[k]for k in('bytes','sha256')},'whole genuine source input');reads.append(e);return raw
 files,proof=ns['derive'](read,packet)
 need(len(files)==121 and len(mapping)==115 and len(reads)==230,'entire original input/output/read populations')
 for n,b in files.items():
  if n.startswith('candidate/'):need((NEW/n[len('candidate/'):]).read_bytes()==b,'entire independent candidate agreement')
  else:put(D/'prepared/expected'/n,b)
 outputs={n:pin(b)for n,b in sorted(files.items())}
 line=next(x for x in current.decode().splitlines(keepends=True)if x.startswith('EXPECTED_OUTPUTS='));edit(line,'EXPECTED_OUTPUTS=json.loads('+repr(json.dumps(outputs,sort_keys=True,separators=(',',':')))+')\n')
 ast.parse(current);compile(current,'MATERIALIZE_COMPACT8_SOURCE110.py','exec')
 inverse=dict(schema='r54.copy112-complex-compact8.materializer-whole-inverse.v1',before=dict(**pin(original),whole_utf8=original.decode()),after=dict(**pin(current),whole_utf8=current.decode()),edits=steps)
 need(ns['inverse'](inverse,current)['edits']==5,'five entire controller inverse steps')
 helpers=['need','pin','unique','parse','ordinary','fsync_dir','ident','whole','inverse','encoded','row','relative','metadata_inverse','Reader','write','publish','closed_tree']
 def bodies(raw):
  t=raw.decode();return {n.name:ast.get_source_segment(t,n)for n in ast.parse(t).body if isinstance(n,(ast.FunctionDef,ast.ClassDef))}
 a,b=bodies(original),bodies(current);need(all(a[n]==b[n]for n in helpers),'all17 safety read and publication helpers identical')
 put(D/'prepared/MATERIALIZE_COMPACT8_SOURCE110.py',current);put(D/'prepared/MATERIALIZER_WHOLE_INVERSE.json',enc(inverse))
 put(D/'prepared/LOCAL_DERIVATION.json',enc(dict(status='PASS_LOCAL_ALL110_ORIGINAL64_14_SOURCE_DERIVATION_ONLY',controller=pin(current),packet=pin(packet_raw),complete_output_rows=outputs,proof=proof,local_fixture_map={k:str(v)for k,v in mapping.items()},helpers_equal=helpers,H_operations=0,native_executed=False)))
 old_launch_raw=(D/'original/MATERIALIZATION_LAUNCH.original.json').read_bytes();old_launch=json.loads(old_launch_raw)
 need(old_launch['args'][:4]==['-I','-S','-B','-c']and old_launch['args'][4].encode()==original and old_launch['timeout_seconds']==35 and old_launch['memory_max_bytes']==268435456,'entire original source resource envelope')
 launch=dict(old_launch,args=old_launch['args'][:4]+[current.decode()],stdin=packet_raw.decode(),idempotency_key='r54-copy112-complex-compact8-source110-materialization-v1');launch_raw=enc(launch)
 li=ns['metadata_inverse'](old_launch_raw,launch_raw);need({tuple(e['path'])for e in li['edits']}=={('args',),('stdin',),('idempotency_key',)},'only complete launch command stdin and unique identity changes')
 put(D/'prepared/MATERIALIZATION_LAUNCH.json',launch_raw);put(D/'prepared/LAUNCH_WHOLE_INVERSE.json',enc(li))
 contract=dict(schema='r54.copy112-complex-compact8.source-only-producer.v1',controller=pin(current),packet=pin(packet_raw),launch=pin(launch_raw),source_index=proof['source_index'],origin_index=proof['origin_index'],member_map=proof['member_path_map'],continuation=proof['unbound_continuation'],input_population=115,source_population=110,payload_outputs=121,actual_outputs=124,changed_members=3,unchanged_members=107,changed_functions=8,unchanged_functions=4462,preserved_copy_functions=patch['preserved_copy_functions'],preserved_complex_functions=patch['preserved_complex_functions'],before_counts=q['counts'],after_counts=dict(q['after_counts'],external_calls=q['after_external_calls'],unit_count=64),original14_limits=q['limits'],materialization_budget=dict(cpu_seconds=15,alarm_seconds=30,outer_seconds=35,memory_max_bytes=268435456,nice=19),native_image=None,original112_actual=None,public_api112_actual=None,full_SOURCE=None,qualification_inherited=False)
 put(D/'prepared/PRODUCER_CONTRACT.json',enc(contract))
 print(json.dumps(dict(status='PASS_LOCAL_COMPLETE_COMPACT8_SOURCE_PRODUCER',controller=pin(current),packet=pin(packet_raw),launch=pin(launch_raw),source_index=proof['source_index'],counts=q['after_counts'],imports=q['after_external_calls']),sort_keys=True),flush=True)
if __name__=='__main__':main()
