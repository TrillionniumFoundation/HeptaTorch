#!/usr/bin/env python3
"""Independent fixed-Torch shared overlapping leaves with two retained clone branches."""
import hashlib,itertools,json,math,os,stat,sys,traceback,zipfile
from pathlib import Path
PREFIX=Path("/tmp/heptatorch-fixed-python312-install-c10d-v1/prefix")
WHEEL=Path("/tmp/heptatorch-fixed-python312-install-c10d-v1/environment/wheels/torch-2.15.0+cpu-cp312-cp312-manylinux_2_28_x86_64.whl")
WHEEL_SHA="0955c7e3446326293f48af18fad67872fa31dee5a36a87690eb9e5be8b465be3"
OUT=Path("/tmp/heptatorch-typed-overlap-branch252-reference-c10d-v1")
PATTERNS={"positive_signaling":[0x7c01],"negative_signaling":[0xfc01],
 "positive_quiet":[0x7e00],"positive_quiet_payload":[0x7e01],"negative_quiet":[0xffff],
 "mixed":[0x7e01,0xfe02,0x7c01,0xfc02,0x7c00,0xfc00,0,0x8000,0x0001,0x8001,0x03ff,0x83ff,0x3c00,0xbc00,0x3555,0xb555]}
def need(ok,message):
 if not ok:raise ValueError(message)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def enc(value):return (json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def identity(path):
 path=Path(path);need(path.resolve(strict=True)==path,"canonical input")
 a=path.lstat();need(stat.S_ISREG(a.st_mode) and a.st_nlink==1,"one regular input")
 with path.open("rb")as file:digest=hashlib.file_digest(file,"sha256").hexdigest()
 b=path.lstat();fields=("st_dev","st_ino","st_mode","st_size","st_mtime_ns","st_ctime_ns","st_nlink")
 need(all(getattr(a,n)==getattr(b,n)for n in fields),"whole stable input")
 return dict(bytes=a.st_size,sha256=digest,physical={n:getattr(a,n)for n in fields})
def save(name,raw):
 with (OUT/name).open("xb")as file:file.write(raw)
def view_population(layout,extent):
 return [
  dict(label='wide_overlap_zero_origin',shape=[2,extent+1,1],stride=[1,1,1],offset=0),
  dict(label='wide_overlap_leaf_origin',shape=[2,extent+1,1],stride=[1,1,1],offset=1),
  dict(label='step2_overlap_zero_origin',shape=[2,2,1],stride=[2,2,1],offset=0),
  dict(label='tail_overlap',shape=[2,2,1],stride=[1,1,1],offset=extent)]

def branch_population(layout,extent):
 views=view_population(layout,extent)
 return [dict(pair_index=i,view_indices=list(indices),views=[views[j]for j in indices])
  for i,indices in enumerate(itertools.combinations(range(len(views)),2))]

def main():
 need(__debug__ and sys.flags.isolated and sys.flags.dont_write_bytecode,"isolated original flags")
 need(not OUT.exists(),"one new diagnostic attempt");OUT.mkdir()
 source=Path(__file__).resolve();source_before=identity(source);save("executed.py",source.read_bytes())
 report=dict(schema="heptatorch.reference-only.typed-overlap-branch252.v1",status="FAIL",
  native_HIA_executed=False,original_special4_executed=False,numerical_qualification_granted=False,
  full_pytorch_rewrite_complete=False,cases=[],casts=[],entire_reference_environment_qualification_claimed=False,
  original_overlap108_executed=False,original_overlap108_replaced=False,candidate2954_qualified=False,
  original_viewbounds216_executed=False,original_viewbounds216_replaced=False,candidate2960_qualified=False,
  original_prefix84_executed=False,original_prefix84_replaced=False,candidate2962_qualified=False,
  original_dual168_executed=False,original_dual168_replaced=False,shared_leaf_branch_count=2,backward_branch_sequence=[0,1,0],
  held_storage_matrix_definitions=dict(same_storage_identity="original data_ptr equality, including common zero pointers for empty storages",same_storage_cdata_identity="actual StorageImpl identity from _cdata; suitable for semantic empty-storage alias relations"))
 try:
  need(os.environ.get("ATEN_CPU_CAPABILITY")=="avx2" and os.environ.get("OMP_NUM_THREADS")=="1"
   and os.environ.get("MKL_NUM_THREADS")=="1","explicit CPU settings")
  wheel_before=identity(WHEEL);need(wheel_before["bytes"]==209530490
   and wheel_before["sha256"]==WHEEL_SHA,"whole fixed official wheel")
  import torch
  torch.set_num_threads(1);torch.set_num_interop_threads(1)
  need(torch.__version__=="2.15.0+cpu" and torch.version.git_version=="d0f2af8b66b20da4baa50644c0cd3f887a2eae2e" and torch.version.cuda is None
   and torch.backends.cpu.get_cpu_capability()=="AVX2"
   and torch.get_num_threads()==torch.get_num_interop_threads()==1,"actual fixed CPU reference")
  root=Path(torch.__file__).resolve().parent;need(root.is_relative_to(PREFIX),"existing fixed prefix")
  report["reference"]=dict(version=torch.__version__,git_version=torch.version.git_version,
   cpu_capability=torch.backends.cpu.get_cpu_capability(),threads=1,interop_threads=1,
   python=list(sys.version_info[:3]),executable=str(Path(sys.executable).resolve()),torch_root=str(root),wheel=wheel_before)
  def words(t):
   need(t.dtype in (torch.float16,torch.bfloat16),"fixed typed output")
   return [int(x)&0xffff for x in t.contiguous().view(torch.int16).reshape(-1).tolist()]
  def signed(x,width):return x if x<(1<<(width-1)) else x-(1<<width)
  def verify_core():
   selected=[root/"__init__.py",Path(torch._C.__file__).resolve(),root/"_tensor.py",
     root/"autograd/__init__.py",root/"lib/libtorch_cpu.so",root/"lib/libc10.so",root/"lib/libtorch_python.so"]
   records={}
   with zipfile.ZipFile(WHEEL)as archive:
    for path in selected:
     before=identity(path);member="torch/"+path.relative_to(root).as_posix()
     info=archive.getinfo(member);digest=hashlib.sha256();count=0
     with archive.open(info)as stream:
      while True:
       chunk=stream.read(1<<20)
       if not chunk:break
       digest.update(chunk);count+=len(chunk)
     need(count==info.file_size==before["bytes"] and digest.hexdigest()==before["sha256"],
      "entire actual core member matches official wheel: "+member)
     need(identity(path)==before,"whole core member unchanged")
     records[str(path)]=dict(member=member,zip_crc32=info.CRC,**before)
   return records
  records=verify_core()
  def canonical(shape):
   result=[];extent=1
   for size in reversed(shape):result.insert(0,extent);extent*=max(size,1)
   return result
  def maybe_overlapping(shape,strides):
   maximum=0;steps=[]
   for axis in sorted((i for i,n in enumerate(shape)if n>1),key=lambda i:strides[i]):
    overlap=strides[axis]<=maximum
    steps.append(dict(axis=axis,size=shape[axis],stride=strides[axis],previous_maximum=maximum,overlap=overlap))
    if overlap:return True,steps
    maximum+=strides[axis]*(shape[axis]-1)
   return False,steps
  def physical_words(tensor):
   length=tensor.untyped_storage().nbytes()//2
   with torch.no_grad():
    view=torch.empty(0,dtype=tensor.dtype).set_(tensor.untyped_storage(),0,(length,),(1,))
    return words(view)
  def observe_tensor(tensor):
   return dict(shape=list(tensor.shape),stride=list(tensor.stride()),storage_offset=tensor.storage_offset(),
    storage_bytes=tensor.untyped_storage().nbytes(),version=tensor._version,words=words(tensor),physical_words=physical_words(tensor))
  def equal_values(left,right):
   return all(left[key]==right[key]for key in ('shape','stride','storage_offset','storage_bytes','words','physical_words'))
  layouts=[{'label': 'pair_collision', 'shape': [2, 2], 'stride': [1, 1], 'offset': 1}, {'label': 'row_broadcast', 'shape': [2, 3], 'stride': [0, 1], 'offset': 1}, {'label': 'holey_four_way_collision', 'shape': [4, 4], 'stride': [2, 2], 'offset': 1}, {'label': 'rank6_binomial_counts', 'shape': [2, 2, 2, 2, 2, 2], 'stride': [1, 1, 1, 1, 1, 1], 'offset': 1}, {'label': 'rank6_collision_vector_tail_holes', 'shape': [2, 2, 2, 2, 2, 2], 'stride': [1, 1, 2, 4, 8, 32], 'offset': 1}, {'label': 'rank6_all_zero', 'shape': [2, 2, 2, 2, 2, 2], 'stride': [0, 0, 0, 0, 0, 0], 'offset': 1}, {'label': 'rank6_visible_vector_boundary', 'shape': [2, 2, 2, 2, 2, 2], 'stride': [1, 1, 2, 4, 8, 16], 'offset': 1}]
  for dtype_id,dtype,finite_words,mixed in (
   (5,torch.float16,[0x3c00,0xc000,0x4300,0x3400],[0x7e01,0xfe02,0x7c01,0xfc02,0x7c00,0xfc00,0,0x8000,1,0x8001,0x03ff,0x83ff,0x3c00,0xbc00,0x3555,0xb555]),
   (6,torch.bfloat16,[0x3f80,0xc000,0x4060,0x3e80],[0x7fc1,0xffc2,0x7f81,0xff82,0x7f80,0xff80,0,0x8000,1,0x8001,0x007f,0x807f,0x3f80,0xbf80,0x3eab,0xbeab])):
   positives=[int(x)&0xffff for x in torch.tensor([1,2,3,4],dtype=dtype).view(torch.int16).tolist()]
   patterns=dict(positive_integers=positives,mixed_special=mixed,signed_zero=[0,0x8000])
   for layout in layouts:
    shape=layout['shape'];strides=layout['stride'];offset=layout['offset'];count=math.prod(shape)
    addresses=[sum(i*s for i,s in zip(coords,strides))for coords in itertools.product(*(range(n)for n in shape))]
    extent=max(addresses)+1;counts=[addresses.count(i)for i in range(extent)]
    need(len(addresses)==count and len(set(addresses))<count and sum(counts)==count,'complete genuinely overlapping leaf domain')
    for pair in branch_population(layout,extent):
     route='branched_direct_view';view_layouts=pair['views']
     need(len(view_layouts)==2 and len(set(pair['view_indices']))==2,'two distinct original view families')
     view_shapes=[v['shape']for v in view_layouts];view_strides=[v['stride']for v in view_layouts];view_offsets=[v['offset']for v in view_layouts]
     view_counts=[math.prod(s)for s in view_shapes];view_addresses=[]
     for view_shape,view_stride,view_offset,view_count in zip(view_shapes,view_strides,view_offsets,view_counts):
      actual=[view_offset+sum(i*s for i,s in zip(coords,view_stride))for coords in itertools.product(*(range(n)for n in view_shape))]
      need(len(view_shape)!=len(shape)and len(actual)==view_count,'every planned view has a different rank and exact logical size')
      need(0<=view_offset<offset+extent+3 and all(0<=v<offset+extent+3 for v in actual),'all requested views fit the unchanged original physical storage')
      need(view_count>0 and len(set(actual))<view_count,'both planned view families are genuinely overlapping')
      view_addresses.append(actual)
     for name,pattern in patterns.items():
      leaf_physical=[0x3555]*(offset+extent+3)
      for address in set(addresses):leaf_physical[offset+address]=finite_words[address%4]
      backing=torch.tensor([signed(x,16)for x in leaf_physical],dtype=torch.int16).view(dtype)
      leaf=backing.as_strided(shape,strides,offset).detach().requires_grad_()
      need(leaf.is_leaf and leaf.requires_grad,'actual detached overlapping leaf')
      leaf_before=observe_tensor(leaf)
      incoming=[]
      def observe(gradient):
       incoming.append(observe_tensor(gradient))
       return None
      hook=leaf.register_hook(observe)
      report['last_requested_view_pair']=dict(dtype=dtype_id,layout=layout,view_pair=pair,pattern=name,leaf_before=leaf_before,view_addresses=view_addresses)
      views=[];branches=[];clones=[];view_before=[];clone_before=[]
      for branch_index,(view_shape,view_stride,view_offset,view_count)in enumerate(zip(view_shapes,view_strides,view_offsets,view_counts)):
       view=leaf.as_strided(view_shape,view_stride,view_offset);views.append(view);view_before.append(observe_tensor(view))
       current=view;branch_clones=[]
       for unused in range(2):
        current=current.clone(memory_format=torch.preserve_format);current.retain_grad();branch_clones.append(current);clones.append(current)
       branches.append(branch_clones)
       observed=[observe_tensor(t)for t in branch_clones];clone_before.extend(observed)
       report['last_observed_clone_geometry']=dict(dtype=dtype_id,layout=layout,view_pair=pair,route=route,pattern=name,clones=clone_before,observed_branches=branch_index+1)
       for t in observed:
        clone_addresses=[sum(i*s for i,s in zip(coords,t['stride']))for coords in itertools.product(*(range(n)for n in view_shape))]
        need(t['shape']==view_shape and t['storage_offset']==0 and t['storage_bytes']==2*view_count and sorted(clone_addresses)==list(range(view_count)) and t['words']==view_before[branch_index]['words'] and [t['physical_words'][address]for address in clone_addresses]==t['words'],'actual preserve-format clone is independently stored, nonoverlapping dense and a complete exact logical copy; its strides are observed')
      report['last_observed_clone_geometry']=dict(dtype=dtype_id,layout=layout,view_pair=pair,route=route,pattern=name,clones=clone_before)
      targets=[leaf,*clones];target_names=['leaf','branch0-clone0','branch0-clone1','branch1-clone0','branch1-clone1']
      expected_gradient_shapes=[shape,view_shapes[0],view_shapes[0],view_shapes[1],view_shapes[1]]
      incoming_by_target=[incoming,[],[],[],[]]
      def clone_hook(target_index):
       def observe_branch(gradient):
        incoming_by_target[target_index].append(observe_tensor(gradient))
        return None
       return observe_branch
      clone_hooks=[clone.register_hook(clone_hook(i+1))for i,clone in enumerate(clones)]
      need(views[0]is not views[1],'two distinct actual view Tensor objects, even when two original families share metadata')
      input_objects=[leaf,*views,*clones]
      input_tensor_before=[[a is b for b in input_objects]for a in input_objects]
      input_storage_before=[[a.untyped_storage()._cdata==b.untyped_storage()._cdata for b in input_objects]for a in input_objects]
      row=dict(id='d%d-%s-p%d-%s__%s-%s'%(dtype_id,layout['label'],pair['pair_index'],view_layouts[0]['label'],view_layouts[1]['label'],name),dtype=dtype_id,layout=layout,view_pair=pair,route=route,pattern=name,size=count,view_sizes=view_counts,physical_extent=extent,original_leaf_capacity_words=offset+extent+3,all_relative_physical_addresses=addresses,exact_integer_physical_multiplicities=counts,all_absolute_view_addresses=view_addresses,leaf=leaf_before,views=view_before,clones=clone_before,target_names=target_names,branch_sequence=[0,1,0],steps=[],actual_incoming=[],input_same_tensor_identity_before=input_tensor_before,input_storage_cdata_identity_before=input_storage_before,view_metadata_equal=view_layouts[0]['shape']==view_layouts[1]['shape']and view_layouts[0]['stride']==view_layouts[1]['stride']and view_layouts[0]['offset']==view_layouts[1]['offset'])
      report['in_progress_case']=row
      held=[];held_labels=[];seeds=[];seed_specs=[];visited_since_clear=[False,False]
      for step,(branch_index,rotation)in enumerate(zip((0,1,0),(0,5,11))):
       view_shape=view_shapes[branch_index];view_count=view_counts[branch_index]
       bits=[pattern[(i+rotation)%len(pattern)]for i in range(view_count)];seed_strides=[2*x for x in canonical(view_shape)]
       seed_addresses=[1+sum(i*s for i,s in zip(coords,seed_strides))for coords in itertools.product(*(range(n)for n in view_shape))]
       seed_physical=[0x3555]*(max(seed_addresses)+4 if seed_addresses else 4)
       for address,word in zip(seed_addresses,bits):seed_physical[address]=word
       seed_backing=torch.tensor([signed(x,16)for x in seed_physical],dtype=torch.int16).view(dtype)
       seed=seed_backing.as_strided(view_shape,seed_strides,1);before=observe_tensor(seed);seeds.append(seed);seed_specs.append(before)
       need(words(seed)==bits and before['physical_words']==seed_physical,'entire actual holey seed including all padding and Version')
       before_grads=[t.grad for t in targets];before_observations=[None if g is None else observe_tensor(g)for g in before_grads]
       hook_counts_before=[len(x)for x in incoming_by_target]
       pending=dict(index=step,branch_index=branch_index,seed=before,seed_words=bits,gradients_before=before_observations,hook_counts_before=hook_counts_before)
       row['in_progress_step']=pending
       branches[branch_index][-1].backward(seed,retain_graph=True)
       hook_deltas=[len(x)-n for x,n in zip(incoming_by_target,hook_counts_before)]
       visited_targets=[0,1+2*branch_index,2+2*branch_index]
       visited_since_clear[branch_index]=True
       expected_presence=[True,visited_since_clear[0],visited_since_clear[0],visited_since_clear[1],visited_since_clear[1]]
       grads=[t.grad for t in targets]
       pending['gradient_presence']=[g is not None for g in grads]
       observations=[None if g is None else observe_tensor(g)for g in grads]
       pending.update(gradients=observations,hook_counts_after=[len(x)for x in incoming_by_target],target_hook_deltas=hook_deltas,actual_incoming_by_target=incoming_by_target)
       need(len(incoming)==step+1,'exactly one leaf hook per original backward without retaining its tensor')
       need(hook_deltas==[int(i in visited_targets)for i in range(5)],'only the leaf and selected branch receive one read-only hook each')
       need(len(grads)==5 and pending['gradient_presence']==expected_presence,'all five targets preserve exact visited/unvisited None state since clear')
       need(all(t is None or (t['shape']==wanted and t['stride']==canonical(wanted)and t['storage_offset']==0 and t['storage_bytes']==2*math.prod(wanted))for t,wanted in zip(observations,expected_gradient_shapes)),'all present leaf and retained clone gradients obey their own complete contiguous gradient layouts')
       unvisited_targets=[1+2*(1-branch_index),2+2*(1-branch_index)]
       need(all(grads[i]is before_grads[i]and observations[i]==before_observations[i]for i in unvisited_targets),'the unvisited branch preserves None or the exact prior Tensor, full physical words, geometry and Version')
       for target_index,g in enumerate(grads):
        if g is not None:
         held.append(g);held_labels.append(dict(step=step,target_index=target_index,target=target_names[target_index]))
       record=dict(index=step,branch_index=branch_index,visited_targets=visited_targets,unvisited_targets=unvisited_targets,gradients_before=before_observations,gradient_presence=[g is not None for g in grads],gradients=observations,seed=before,seed_words=bits,leaf=observations[0],clones=observations[1:],incoming=incoming[-1],target_hook_deltas=hook_deltas,target_incoming=[incoming_by_target[i][-1]if i in visited_targets else None for i in range(5)],held_labels=list(held_labels),held=[observe_tensor(g)for g in held],same_tensor_identity=[[a is b for b in held]for a in held],same_storage_identity=[[a.untyped_storage().data_ptr()==b.untyped_storage().data_ptr()for b in held]for a in held],same_storage_cdata_identity=[[a.untyped_storage()._cdata==b.untyped_storage()._cdata for b in held]for a in held],unvisited_branch_unchanged=True)
       if step==1:
        for target in targets:target.grad=None
        need(all(t.grad is None for t in targets),'leaf and all four clones actually cleared')
        record['cleared']=True;record['gradients_after_clear']=[None if t.grad is None else observe_tensor(t.grad)for t in targets]
        record['held_after_clear']=[observe_tensor(g)for g in held]
        need(record['held_after_clear']==record['held'],'clearing every target preserves all held gradient payloads and Versions')
        visited_since_clear=[False,False]
       row['steps'].append(record);del row['in_progress_step']
      hook.remove()
      for handle in clone_hooks:handle.remove()
      row['actual_incoming']=incoming;row['actual_incoming_by_target']=incoming_by_target
      row['actual_target_hook_counts']=[len(x)for x in incoming_by_target]
      need(row['actual_target_hook_counts']==[3,2,2,1,1],'complete three leaf and six branch hook observations')
      row['held_labels_final']=held_labels;row['held_final']=[observe_tensor(g)for g in held]
      row['held_final_same_tensor_identity']=[[a is b for b in held]for a in held]
      row['held_final_same_storage_identity']=[[a.untyped_storage().data_ptr()==b.untyped_storage().data_ptr()for b in held]for a in held]
      row['held_final_same_storage_cdata_identity']=[[a.untyped_storage()._cdata==b.untyped_storage()._cdata for b in held]for a in held]
      row['gradients_final']=[None if t.grad is None else observe_tensor(t.grad)for t in targets]
      row['leaf_after']=observe_tensor(leaf);row['views_after']=[observe_tensor(v)for v in views];row['clones_after']=[observe_tensor(t)for t in clones];row['seeds_after']=[observe_tensor(t)for t in seeds]
      row['input_same_tensor_identity_after']=[[a is b for b in input_objects]for a in input_objects]
      row['input_storage_cdata_identity_after']=[[a.untyped_storage()._cdata==b.untyped_storage()._cdata for b in input_objects]for a in input_objects]
      need(row['leaf_after']==leaf_before and row['views_after']==view_before and row['clones_after']==clone_before and row['seeds_after']==seed_specs and row['input_storage_cdata_identity_after']==input_storage_before and row['input_same_tensor_identity_after']==input_tensor_before,'all original input leaf, both views, all four clones and seed physical words, holes, geometry, StorageImpl relations and Versions unchanged')
      need([s['gradient_presence']for s in row['steps']]==[[True,True,True,False,False],[True,True,True,True,True],[True,True,True,False,False]]and len(held)==11,'complete fixed branch visitation and all eleven actual gradient holdings')
      row['inputs_unchanged']=True;report['cases'].append(row)
  need(verify_core()==records,"all seven entire core files equal before and after diagnostic")
  need(len(report["cases"])==252 and len(report["casts"])==0 and len({r["id"]for r in report["cases"]})==252,"complete distinct two-branch shared-leaf diagnostic population")
  need(identity(WHEEL)==wheel_before and identity(source)==source_before,"whole original wheel/source unchanged")
  for path,before in records.items():
   actual=identity(Path(path))
   need(all(actual[k]==before[k]for k in ("bytes","sha256","physical")),"all recorded core inputs unchanged")
  report["equalities"]=dict(all_actual_seed_leaf_and_clone_storage_unchanged=all(r["inputs_unchanged"]for r in report["cases"]),all_three_backwards_captured=all(len(r["steps"])==len(r["actual_incoming"])==3 for r in report["cases"]))
  report['equalities'].update(all_five_gradient_targets_observed=all(len(s['gradients'])==5 for r in report['cases']for s in r['steps']),all_unvisited_branches_unchanged=all(s['unvisited_branch_unchanged']for r in report['cases']for s in r['steps']),all_branch_hook_counts_exact=all(r['actual_target_hook_counts']==[3,2,2,1,1]for r in report['cases']),all_eleven_gradient_holdings_captured=all(len(r['held_final'])==len(r['held_labels_final'])==11 for r in report['cases']))
  need(all(report["equalities"].values()),"complete actual observations and input immutability")
  report.update(status="PASS_FIXED_TORCH_TYPED_OVERLAP_BRANCH252_OBSERVATIONS_ONLY",cases_count=252,backward_calls=756,casts_count=0,
    selected_complete_core_files=records,selected_core_files_verified_against_wheel=True,all_recorded_inputs_unchanged=True)
 except BaseException:report["error"]=traceback.format_exc()
 save("report.json",enc(report))
 print(json.dumps({k:report.get(k)for k in ("status","cases_count","casts_count","equalities","error")}),flush=True)
 return 0 if report["status"].startswith("PASS_") else 1
if __name__=="__main__":raise SystemExit(main())
