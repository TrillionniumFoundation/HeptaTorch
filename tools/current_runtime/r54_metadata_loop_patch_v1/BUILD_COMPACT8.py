"""Apply exactly eight whole-function ordered loops to the genuine e1bc source."""
from pathlib import Path
import hashlib,importlib.util,json,re
HERE=Path(__file__).resolve().parent
BASE=Path('/tmp/heptatorch-copy112-complex-logical-not-source110-v1/candidate')
CANDIDATE=HERE/'candidate'
RUNTIME='source82/tools/current_runtime/source/runtime.hepta'
UNIT='source82/tools/current_runtime/source/units/scan3920v1_00.hepta'
MANIFEST='source82/tools/current_runtime/source/manifest.json'
BUILDER=Path('/workspace/scratch/d5c0a953b5f8/r54-smallint-classify-v1/ORIGINAL_BUILD.py')
def need(x,m):
 if not x:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(j):return (json.dumps(j,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def put(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 if p.exists():need(p.read_bytes()==b,'isolated existing output differs')
 else:
  with p.open('xb')as f:f.write(b)
def functions(raw):return {m[1].decode():m.group()for m in re.finditer(rb'^fn (\w+)[^\n]* entry\([^\n]*\)\n.*?^end\n',raw,re.M|re.S)}
def replace(raw,a,b,name):
 need(a!=b and raw.count(a)==1,'unique whole function input');off=raw.index(a);out=raw[:off]+b+raw[off+len(a):]
 need(out.count(b)==1 and out[:off]+a+out[off+len(b):]==raw,'whole container inverse')
 return out,dict(function=name,offset=off,whole_before=pin(raw),whole_after=pin(out))
index_raw=(HERE/'original/SOURCE_INDEX.actual.json').read_bytes();index=json.loads(index_raw)
need(pin(index_raw)==dict(bytes=43040,sha256='e1bc1fa97cebdde604129cff5dbf4cade487412b3d4f1df23cb25ca8a391a050'),'genuine e1bc index')
expected={d+'/'+n:e for g,d in [('source82','source82'),('client14','client14'),('canonical_client14','canonical-client14')]for n,e in index[g].items()}
need(len(expected)==110 and {p.relative_to(BASE).as_posix()for p in BASE.rglob('*')if p.is_file()}==set(expected),'whole closed actual110')
before={n:(BASE/n).read_bytes()for n in expected}
need(all(pin(b)=={k:expected[n][k]for k in('bytes','sha256')}for n,b in before.items()),'every original110 complete actual pin')
need(pin(before[RUNTIME])==dict(bytes=15742986,sha256='d267a849f892460ce9599205306575bca03f751e9ec788578bd8184f0c29d0c8'),'whole actual complex plus copy runtime')
old_functions=functions(before[RUNTIME]);need(len(old_functions)==4470,'original complete4470')
scope=json.loads(Path('/tmp/heptatorch-copy112-size-scope-v1/ORDERED_COMPACTION_CANDIDATES.json').read_bytes())
selected=[x for x in scope['functions']if x['function']!='rankn_cast_ad_header_r46_v1'];need(len(selected)==8,'one physical unit eight functions')
patch={}
for e in selected:
 name=e['function'];a=e['before']['whole_utf8'].encode();b=e['after']['whole_utf8'].encode();need(old_functions[name]==a,'full before equal on actual e1bc, no qualification transplant')
 steps=[dict(offset=s['offset'],before_utf8=s['before_utf8'],after_utf8=s['after_utf8'],whole_before=s['input'],whole_after=s['output'])for s in e['edits']]
 patch[name]=dict(before=pin(a),after=pin(b),before_utf8=a.decode(),after_utf8=b.decode(),edits=steps,ordered_read_offsets=[r['offset']for r in e['all51_effectful_reads']],included_ordinals=e['included_ordinals'],excluded_offsets=e['excluded_offsets'],packed_step_constants=e['packed_step_constants'],allow_mask=e['allow_mask'],original_assignment_count=e['original_assignment_count'],current_assignment_count=e['current_assignment_count'])
after=dict(before);file_rows={}
for name in (RUNTIME,UNIT):
 value=before[name];steps=[]
 for fn,e in patch.items():value,step=replace(value,e['before_utf8'].encode(),e['after_utf8'].encode(),fn);steps.append(step)
 file_rows[name]=dict(before=pin(before[name]),after=pin(value),edits=steps);after[name]=value
spec=importlib.util.spec_from_file_location('compact8_original_builder',BUILDER);B=importlib.util.module_from_spec(spec);spec.loader.exec_module(B)
m=json.loads(before[MANIFEST]);need(enc(m)==before[MANIFEST],'entire original manifest canonical bytes')
parsed=B.parse_source(after[RUNTIME]);m['runtime'].update({k:parsed[k]for k in('functions','blocks','instructions')});m['runtime']['sha256']=pin(after[RUNTIME])['sha256']
us=[u for u in m['units']if u['name']=='scan3920v1_00'];need(len(us)==1,'unique exact physical owner');us[0]['sha256']=pin(after[UNIT])['sha256'];after[MANIFEST]=enc(m)
file_rows[MANIFEST]=dict(before=pin(before[MANIFEST]),after=pin(after[MANIFEST]),before_utf8=before[MANIFEST].decode(),after_utf8=after[MANIFEST].decode())
reads=[];virtual=Path('/complete-compact8-current-source')
def check(files):
 def read(path,sha):
  n='source82/tools/current_runtime/source/'+str(path.relative_to(virtual));raw=files[n];need(pin(raw)['sha256']==sha,'original complete64 full input');reads.append(dict(member=n,**pin(raw)));return raw
 return B.check_sources(json.loads(files[MANIFEST]),virtual,read)
_,old_units,old_summary=check(before);_,new_units,new_summary=check(after)
need(old_summary['module_dependencies']==new_summary['module_dependencies'],'all complete64 DAG edges')
for (_,_,a),(_,_,b)in zip(old_units,new_units):need(a['signatures']==b['signatures'] and a['imports']==b['imports'] and a['exports']==b['exports'],'every complete ABI/import/ordered export unchanged')
external=lambda units:sum(sum(t.decode()in u['imports']for b in u['definitions'].values()for t in B.CALL.findall(b))for _,_,u in units)
before_external,after_external=external(old_units),external(new_units)
owner_before=[u for h,r,u in old_units if h['name']=='scan3920v1_00'];owner_after=[u for h,r,u in new_units if h['name']=='scan3920v1_00']
need(len(owner_before)==len(owner_after)==1 and all('getw'in u['definitions'] and 'getw'not in u['imports']for u in owner_before+owner_after),'all reduced getw sites are unit-local')
need(before_external==after_external==26562,'all original imported call occurrences unchanged')
need(tuple(new_summary[k]for k in('functions','blocks','instructions'))==(4470,44441,210404),'full original parser counts and original14limits')
new_functions=functions(after[RUNTIME]);changed=sorted(n for n in old_functions if old_functions[n]!=new_functions[n]);need(changed==sorted(patch),'only reviewed eight full function changes')
parent_patch_raw=(HERE/'original/PARENT_PATCH.json').read_bytes();parent_patch=json.loads(parent_patch_raw)
preserved_copy=parent_patch['preserved_copy_functions'];need(len(preserved_copy)==7,'all seven current copy functions')
preserved_complex={n:dict(pin=e['after'],whole_utf8=e['after_utf8'])for n,e in parent_patch['functions'].items()};need(len(preserved_complex)==3,'all three complex functions')
for name,e in dict(preserved_copy,**preserved_complex).items():need(old_functions[name]==new_functions[name]==e['whole_utf8'].encode() and pin(new_functions[name])==e['pin'],'complete seven copy plus three complex source retained')
members=[dict(member=n,before=pin(before[n]),after=pin(after[n]),changed=before[n]!=after[n])for n in sorted(before)]
need(sum(x['changed']for x in members)==3 and all(before[n]==after[n]for n in before if not n.startswith('source82/')),'three source containers only, all28 clients byte equal')
for n,b in after.items():put(CANDIDATE/n,b)
out=dict(schema='r54.copy112-complex-compact8.eight-whole-functions.v1',runtime=pin(before[RUNTIME]),actual_source_index=pin(index_raw),functions=patch,files=file_rows,container_step_encoding='function-reference-to-complete-function-endpoints',copy_seven_patch=parent_patch['copy_seven_patch'],preserved_copy_functions=preserved_copy,complex_three_patch=pin(parent_patch_raw),preserved_complex_functions=preserved_complex)
put(HERE/'prepared/PATCH_WITH_WHOLE_INVERSES.json',enc(out))
relation=dict(schema='r54.copy112-complex-compact8.complete110.v1',members=members,changed_members=3,unchanged_members=107,changed_functions=changed,unchanged_functions=4462,baseline=old_summary,candidate=new_summary,original14limits=B.LIMITS,original_builder=pin(BUILDER.read_bytes()),complete64_reads=reads,before_external_calls=before_external,after_external_calls=after_external,preserved_copy_functions=preserved_copy,copy_seven_patch=parent_patch['copy_seven_patch'],preserved_complex_functions=preserved_complex,complex_three_patch=pin(parent_patch_raw),SOURCE_qualified=False,native_qualified=False)
put(HERE/'prepared/COMPLETE110_RELATION.json',enc(relation))
for e in selected:e['runtime_source']=pin(before[RUNTIME])
put(HERE/'ORDERED_COMPACTION_CANDIDATES.json',enc(dict(schema='r54.copy112.metadata-ordered-loop-candidates.v1',source=pin(before[RUNTIME]),functions=selected,scope='ISOLATED_E1BC_EIGHT_FUNCTION_CANDIDATE',all_copy7_preserved=True,all_complex3_preserved=True)))
summary=dict(status='PASS_LOCAL_COMPLETE110_AND_ORIGINAL64_14_ONLY',functions=4470,blocks=44441,instructions=210404,external_calls=after_external,assignment_delta=-1336,block_delta=16,changed_functions=changed,changed_members=3,unchanged_members=107,copy7_preserved=True,complex3_preserved=True,source_index=pin(index_raw),runtime=pin(after[RUNTIME]),candidate=str(CANDIDATE),native_image=None,measured_size=None)
put(HERE/'prepared/BUILD_ACTUAL.json',enc(summary));print(json.dumps(summary,sort_keys=True))
