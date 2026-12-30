"""Read all 110 exact local candidates and parse all 64 units; no process/H/native."""
from pathlib import Path
import hashlib,json,types
R=Path(__file__).resolve().parent
M=R.parent/'logical-not-machine-next-v2'
S=R.parents[1]/'precision-logical-not-v1/candidate'
PREFIX='/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-logical-not-source110-v1/candidate/'
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(x):return (json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
raw=(M/'original/SOURCE_ORIGINAL_BUILDER.py').read_bytes()
assert pin(raw)==dict(bytes=18797,sha256='7cf056553670ee4c179e449dcfd91cea7c69f8e90ca5ded85a67c6f9c776cd46')
B=types.ModuleType('original_full_parser');B.__file__=str(M/'original/SOURCE_ORIGINAL_BUILDER.py');exec(compile(raw,B.__file__,'exec'),B.__dict__)
ix=(M/'original/SOURCE_INDEX.actual.json').read_bytes()
assert pin(ix)==dict(bytes=41254,sha256='f7ecf1f932293354c7e696b9d2376f19e3755b8dac9ef84bd9dd467f8c79540e')
I=json.loads(ix);units=[];seen={}
for group in ['source82','client14','canonical_client14']:
 for name,row in I[group].items():
  assert row['path'].startswith(PREFIX)
  rel=row['path'][len(PREFIX):];p=S/rel
  assert '..' not in Path(rel).parts and rel not in seen
  data=p.read_bytes();assert pin(data)=={k:row[k]for k in ('bytes','sha256')},(group,name)
  seen[rel]=dict(group=group,name=name,local=str(p),original_H_row=row)
  if group=='source82' and name.startswith('tools/current_runtime/source/units/'):
   v=B.parse_source(data,unit=True)
   units.append(dict(name=name,**pin(data),all_declarations=len(v['signatures']),local_definitions=len(v['definitions']),imports=len(v['imports'])))
assert len(seen)==110 and len(units)==64
for rel,row in seen.items():assert pin((S/rel).read_bytes())=={k:row['original_H_row'][k]for k in ('bytes','sha256')}
out=dict(schema='r54.logical-not.all64-declaration-counts.v1',status='PASS_PINNED_SOURCE_DECLARATION_CENSUS_ONLY',actual_source_index=pin(ix),original_parser=pin(raw),all110_input_pins_verified=True,complete_local_inputs=list(seen.values()),complete_local_final_reads=110,units_count=len(units),all_declarations=sum(u['all_declarations']for u in units),local_definitions=sum(u['local_definitions']for u in units),imports=sum(u['imports']for u in units),units=units,machine_execution=None)
assert (out['all_declarations'],out['local_definitions'],out['imports'])==(8361,4498,3863)
with (R/'LOCAL_ALL64_DECLARATION_COUNTS.json').open('xb')as f:f.write(enc(out))
print(json.dumps({k:out[k]for k in ['units_count','all_declarations','local_definitions','imports','all110_input_pins_verified']},sort_keys=True))
