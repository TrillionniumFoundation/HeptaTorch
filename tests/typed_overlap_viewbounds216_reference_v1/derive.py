#!/usr/bin/env python3
"""Prepare a distinct reference-only view-bounds population; never import Torch."""
import argparse,ast,hashlib,itertools,json,stat
from pathlib import Path

BASIS=Path(__file__).resolve().with_name('heptatorch-overlap-viewbounds216-source-c10d-v1-basis.py')
BASIS_SHA='31f029b2d0c478fe75b9147afab692b89b551547c11a1276f2463df85dc98c5b'
VIEW_FUNCTION="""def view_population(layout,extent):
 offset=layout['offset']
 return [
  dict(label='full_physical_span_1d',shape=[extent],stride=[1],offset=offset),
  dict(label='last_visible_scalar',shape=[],stride=[],offset=offset+extent-1),
  dict(label='before_base_scalar',shape=[],stride=[],offset=0),
  dict(label='after_base_padding_scalar',shape=[],stride=[],offset=offset+extent),
  dict(label='different_rank_all_zero',shape=[2,3,1],stride=[0,0,0],offset=offset),
  dict(label='different_rank_empty',shape=[2,0,3],stride=[3,3,1],offset=offset)]
"""
LAYOUTS=[
 dict(label='pair_collision',shape=[2,2],stride=[1,1],offset=1),
 dict(label='row_broadcast',shape=[2,3],stride=[0,1],offset=1),
 dict(label='holey_four_way_collision',shape=[4,4],stride=[2,2],offset=1),
 dict(label='rank6_binomial_counts',shape=[2]*6,stride=[1]*6,offset=1),
 dict(label='rank6_collision_vector_tail_holes',shape=[2]*6,stride=[1,1,2,4,8,32],offset=1),
 dict(label='rank6_all_zero',shape=[2]*6,stride=[0]*6,offset=1)]
def need(v,message):
 if not v:raise AssertionError(message)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def encode(j):return (json.dumps(j,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def main():
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
 need(not a.output.exists(),'one new preparation directory')
 before=BASIS.read_bytes();need(len(before)==13166 and hashlib.sha256(before).hexdigest()==BASIS_SHA,'entire executed overlap108 producer')
 text=before.decode();edits=[]
 def change(old,new,role):
  nonlocal text
  need(text.count(old)==1,'one original edit '+role);at=text.index(old)
  text=text[:at]+new+text[at+len(old):];edits.append(dict(role=role,offset=at,before=old,after=new))
 change('"""Fixed actual Half/BF16 overlapping leaf, identity clone and direct-view observations."""','"""Independent fixed-Torch overlapping leaf views: altered rank, span, offset and empty views."""','description')
 change('OUT=Path("/tmp/heptatorch-typed-overlap108-reference-c10d-v2")','OUT=Path("/tmp/heptatorch-typed-overlap-viewbounds216-reference-c10d-v1")','independent output')
 change('def main():\n',VIEW_FUNCTION+'\ndef main():\n','explicit six view geometries')
 change('schema="heptatorch.reference-only.typed-overlap108.v1"','schema="heptatorch.reference-only.typed-overlap-viewbounds216.v1"','independent schema')
 change('  full_pytorch_rewrite_complete=False,cases=[],casts=[],entire_reference_environment_qualification_claimed=False)','  full_pytorch_rewrite_complete=False,cases=[],casts=[],entire_reference_environment_qualification_claimed=False,\n  original_overlap108_executed=False,original_overlap108_replaced=False,candidate2954_qualified=False,\n  held_storage_matrix_definitions=dict(same_storage_identity="original data_ptr equality, including common zero pointers for empty storages",same_storage_cdata_identity="actual StorageImpl identity from _cdata; suitable for semantic empty-storage alias relations"))','scope and empty identity definitions')
 start=text.index('  layouts=[\n');end=text.index('  for dtype_id,',start)
 old=text[start:end];new='  layouts='+repr(LAYOUTS)+'\n'
 change(old,new,'six fixed original leaf layouts')
 change("    for route in ('identity','direct_view'):\n     for name,pattern in patterns.items():",
"""    for view_layout in view_population(layout,extent):
     route='direct_view';view_shape=view_layout['shape'];view_strides=view_layout['stride'];view_offset=view_layout['offset'];view_count=math.prod(view_shape)
     view_addresses=[view_offset+sum(i*s for i,s in zip(coords,view_strides))for coords in itertools.product(*(range(n)for n in view_shape))]
     need(len(view_shape)!=len(shape)and len(view_addresses)==view_count,'every planned view has a different rank and exact logical size')
     need(0<=view_offset<offset+extent+3 and all(0<=v<offset+extent+3 for v in view_addresses),'all requested views fit the unchanged original physical storage')
     for name,pattern in patterns.items():""",'full view population without extra leaf padding')
 change("      view=leaf if route=='identity' else leaf.as_strided(shape,strides,offset)",
"""      report['last_requested_view']=dict(dtype=dtype_id,layout=layout,view_layout=view_layout,pattern=name,leaf_before=leaf_before,view_addresses=view_addresses)
      view=leaf.as_strided(view_shape,view_strides,view_offset);view_before=observe_tensor(view)""",'actual independent direct view')
 change("      report['last_observed_clone_geometry']=dict(dtype=dtype_id,layout=layout,route=route,pattern=name,clones=clone_before)","      report['last_observed_clone_geometry']=dict(dtype=dtype_id,layout=layout,view_layout=view_layout,route=route,pattern=name,clones=clone_before)",'failed attempt geometry')
 start=text.index('      for t in clone_before:\n');end=text.index('      row=dict(',start);old=text[start:end]
 new=old.replace('range(n)for n in shape','range(n)for n in view_shape').replace("t['shape']==shape","t['shape']==view_shape").replace('2*count','2*view_count').replace('range(count)','range(view_count)').replace("leaf_before['words']","view_before['words']")
 change(old,new,'complete preserve-format clone observation at actual view shape')
 old=next(line for line in text.splitlines(keepends=True)if line.startswith('      row=dict('))
 new="""      row=dict(id='d%d-%s-%s-%s'%(dtype_id,layout['label'],view_layout['label'],name),dtype=dtype_id,layout=layout,view_layout=view_layout,route=route,pattern=name,size=count,view_size=view_count,physical_extent=extent,original_leaf_capacity_words=offset+extent+3,all_relative_physical_addresses=addresses,exact_integer_physical_multiplicities=counts,all_absolute_view_addresses=view_addresses,leaf=leaf_before,view=view_before,clones=clone_before,steps=[],actual_incoming=[])
      report['in_progress_case']=row
"""
 change(old,new,'record all distinct leaf and view observations')
 old="""       bits=[pattern[(i+rotation)%len(pattern)]for i in range(count)];seed_strides=[2*x for x in canonical(shape)]
       seed_addresses=[1+sum(i*s for i,s in zip(coords,seed_strides))for coords in itertools.product(*(range(n)for n in shape))]
       seed_physical=[0x3555]*(max(seed_addresses)+4)
"""
 new="""       bits=[pattern[(i+rotation)%len(pattern)]for i in range(view_count)];seed_strides=[2*x for x in canonical(view_shape)]
       seed_addresses=[1+sum(i*s for i,s in zip(coords,seed_strides))for coords in itertools.product(*(range(n)for n in view_shape))]
       seed_physical=[0x3555]*(max(seed_addresses)+4 if seed_addresses else 4)
"""
 change(old,new,'complete three seeds at view shape including empty')
 change('       seed=seed_backing.as_strided(shape,seed_strides,1);before=observe_tensor(seed);seeds.append(seed);seed_specs.append(before)','       seed=seed_backing.as_strided(view_shape,seed_strides,1);before=observe_tensor(seed);seeds.append(seed);seed_specs.append(before)','actual seed view')
 change("       need(all(t['shape']==shape and t['stride']==canonical(shape)and t['storage_offset']==0 and t['storage_bytes']==2*count for t in observations),'actual overlapping leaf and both retained gradients obey contiguous gradient layout')",
"""       expected_gradient_shapes=[shape,view_shape,view_shape]
       need(len(observations)==len(expected_gradient_shapes)==3 and all(t['shape']==wanted and t['stride']==canonical(wanted)and t['storage_offset']==0 and t['storage_bytes']==2*math.prod(wanted) for t,wanted in zip(observations,expected_gradient_shapes)),'actual overlapping leaf and both retained gradients obey their own complete contiguous gradient layouts')""",'separate complete leaf and view gradient layouts')
 change("same_storage_identity=[[a.untyped_storage().data_ptr()==b.untyped_storage().data_ptr()for b in held]for a in held])",
"same_storage_identity=[[a.untyped_storage().data_ptr()==b.untyped_storage().data_ptr()for b in held]for a in held],same_storage_cdata_identity=[[a.untyped_storage()._cdata==b.untyped_storage()._cdata for b in held]for a in held])",'retain original pointer matrix and distinguish empty StorageImpl identity')
 change("      row['leaf_after']=observe_tensor(leaf);row['clones_after']=[observe_tensor(t)for t in clones];row['seeds_after']=[observe_tensor(t)for t in seeds]","      row['leaf_after']=observe_tensor(leaf);row['view_after']=observe_tensor(view);row['clones_after']=[observe_tensor(t)for t in clones];row['seeds_after']=[observe_tensor(t)for t in seeds]",'final physical direct view')
 change("      need(row['leaf_after']==leaf_before and row['clones_after']==clone_before and row['seeds_after']==seed_specs,'all original input leaf, clone and seed physical words, holes, geometry and Versions unchanged')","      need(row['leaf_after']==leaf_before and row['view_after']==view_before and row['clones_after']==clone_before and row['seeds_after']==seed_specs,'all original input leaf, view, clone and seed physical words, holes, geometry and Versions unchanged')",'full view immutability in addition to original inputs')
 change('  need(len(report["cases"])==108 and len(report["casts"])==0,"complete diagnostic population")','  need(len(report["cases"])==216 and len(report["casts"])==0 and len({r["id"]for r in report["cases"]})==216,"complete distinct view-bounds diagnostic population")','complete new population')
 change('  report.update(status="PASS_FIXED_TORCH_TYPED_OVERLAP108_OBSERVATIONS_ONLY",cases_count=108,backward_calls=324,casts_count=0,','  report.update(status="PASS_FIXED_TORCH_TYPED_OVERLAP_VIEWBOUNDS216_OBSERVATIONS_ONLY",cases_count=216,backward_calls=648,casts_count=0,','new actual-reference verdict')
 ast.parse(text);inverse=text
 for e in reversed(edits):
  i=e['offset'];need(inverse[i:i+len(e['after'])]==e['after'],'complete inverse span');inverse=inverse[:i]+e['before']+inverse[i+len(e['after']):]
 need(inverse.encode()==before,'entire original108 source inverse')
 forward=before.decode()
 for e in edits:
  i=e['offset'];need(forward[i:i+len(e['before'])]==e['before'],'complete forward span');forward=forward[:i]+e['after']+forward[i+len(e['before']):]
 need(forward==text,'whole forward reproduction')
 def function(t,name):
  ns=[n for n in ast.walk(ast.parse(t))if isinstance(n,ast.FunctionDef)and n.name==name];need(len(ns)==1,'one function '+name);n=ns[0];return ''.join(t.splitlines(keepends=True)[n.lineno-1:n.end_lineno])
 unchanged={}
 for name in ('need','sha','enc','identity','save','words','signed','verify_core','canonical','maybe_overlapping','physical_words','observe_tensor','equal_values'):
  old=function(before.decode(),name);new=function(text,name);need(old==new,'entire original function '+name);unchanged[name]=pin(old.encode())
 # Independently enumerate the source population metadata; never import/execute producer.
 population=[]
 for dtype in (5,6):
  for layout in LAYOUTS:
   addresses=[sum(i*s for i,s in zip(coords,layout['stride']))for coords in itertools.product(*(range(n)for n in layout['shape']))];extent=max(addresses)+1;offset=layout['offset'];capacity=offset+extent+3
   variants=[('full_physical_span_1d',[extent],[1],offset),('last_visible_scalar',[],[],offset+extent-1),('before_base_scalar',[],[],0),('after_base_padding_scalar',[],[],offset+extent),('different_rank_all_zero',[2,3,1],[0,0,0],offset),('different_rank_empty',[2,0,3],[3,3,1],offset)]
   for label,shape,strides,at in variants:
    view_addresses=[at+sum(i*s for i,s in zip(c,strides))for c in itertools.product(*(range(n)for n in shape))]
    need(len(shape)!=len(layout['shape'])and all(0<=v<capacity for v in view_addresses),'static actual storage bounds')
    leaf_addresses={offset+x for x in addresses}
    for pattern in ('positive_integers','mixed_special','signed_zero'):
     population.append(dict(id='d%d-%s-%s-%s'%(dtype,layout['label'],label,pattern),dtype=dtype,leaf_layout=layout,leaf_capacity_words=capacity,view_layout=dict(label=label,shape=shape,stride=strides,offset=at),view_absolute_addresses=view_addresses,view_addresses_outside_leaf_logical_address_set=sorted(set(view_addresses)-leaf_addresses),view_addresses_before_leaf_offset=[v for v in view_addresses if v<offset],view_addresses_after_leaf_last=[v for v in view_addresses if v>offset+extent-1],pattern=pattern,backward_calls=3,retained_clones=2,clear_after_backward=1))
 need(len(population)==216 and len({r['id']for r in population})==216,'all planned cases')
 need(BASIS.read_bytes()==before,'original producer unchanged')
 a.output.mkdir(parents=True)
 artifacts={
 'producer.py':text.encode(),
 'overlap108-original.py':before,
 'source-inverse.json':encode(dict(status='PASS_COMPLETE_SOURCE_INVERSE_ONLY',basis_path=str(BASIS),basis=pin(before),derived=pin(text.encode()),edits=edits,entire_inverse=True,entire_forward=True,unchanged_functions=unchanged,native_executed=False,Torch_executed=False,new_reference_executed=False)),
 'population.json':encode(dict(status='PLANNED_REFERENCE_ONLY_NOT_EXECUTED',cases=216,backward_calls=648,leaf_layouts=6,view_geometries_per_leaf=6,dtypes=[5,6],patterns=['positive_integers','mixed_special','signed_zero'],original108_replaced=False,leaf_capacity_unchanged=True,items=population))}
 for name,raw in artifacts.items():
  p=a.output/name
  with p.open('xb')as f:f.write(raw)
  need(p.read_bytes()==raw,'whole prepared artifact reread')
 manifest=dict(status='PASS_STATIC_PREPARATION_ONLY',files={name:pin(raw)for name,raw in artifacts.items()},producer_executed=False,Torch_executed=False,HIA_executed=False,new_remote_job_started=False,original108_source_unchanged=True,planned_cases=216,planned_backward_calls=648)
 with(a.output/'manifest.json').open('xb')as f:f.write(encode(manifest))
 print(json.dumps(manifest,sort_keys=True))
if __name__=='__main__':main()
