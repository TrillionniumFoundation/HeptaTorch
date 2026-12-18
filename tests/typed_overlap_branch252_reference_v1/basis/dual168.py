#!/usr/bin/env python3
"""Independent fixed-Torch genuinely overlapping leaves and four genuinely overlapping views."""
import hashlib,itertools,json,math,os,stat,sys,traceback,zipfile
from pathlib import Path
PREFIX=Path("/tmp/heptatorch-fixed-python312-install-c10d-v1/prefix")
WHEEL=Path("/tmp/heptatorch-fixed-python312-install-c10d-v1/environment/wheels/torch-2.15.0+cpu-cp312-cp312-manylinux_2_28_x86_64.whl")
WHEEL_SHA="0955c7e3446326293f48af18fad67872fa31dee5a36a87690eb9e5be8b465be3"
OUT=Path("/tmp/heptatorch-typed-overlap-dual168-reference-c10d-v1")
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

def main():
 need(__debug__ and sys.flags.isolated and sys.flags.dont_write_bytecode,"isolated original flags")
 need(not OUT.exists(),"one new diagnostic attempt");OUT.mkdir()
 source=Path(__file__).resolve();source_before=identity(source);save("executed.py",source.read_bytes())
 report=dict(schema="heptatorch.reference-only.typed-overlap-dual168.v1",status="FAIL",
  native_HIA_executed=False,original_special4_executed=False,numerical_qualification_granted=False,
  full_pytorch_rewrite_complete=False,cases=[],casts=[],entire_reference_environment_qualification_claimed=False,
  original_overlap108_executed=False,original_overlap108_replaced=False,candidate2954_qualified=False,
  original_viewbounds216_executed=False,original_viewbounds216_replaced=False,candidate2960_qualified=False,
  original_prefix84_executed=False,original_prefix84_replaced=False,candidate2962_qualified=False,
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
    for view_layout in view_population(layout,extent):
     route='direct_view';view_shape=view_layout['shape'];view_strides=view_layout['stride'];view_offset=view_layout['offset'];view_count=math.prod(view_shape)
     view_addresses=[view_offset+sum(i*s for i,s in zip(coords,view_strides))for coords in itertools.product(*(range(n)for n in view_shape))]
     need(len(view_shape)!=len(shape)and len(view_addresses)==view_count,'every planned view has a different rank and exact logical size')
     need(0<=view_offset<offset+extent+3 and all(0<=v<offset+extent+3 for v in view_addresses),'all requested views fit the unchanged original physical storage')
     need(view_count>0 and len(set(view_addresses))<view_count,'all four planned view families are genuinely overlapping')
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
      report['last_requested_view']=dict(dtype=dtype_id,layout=layout,view_layout=view_layout,pattern=name,leaf_before=leaf_before,view_addresses=view_addresses)
      view=leaf.as_strided(view_shape,view_strides,view_offset);view_before=observe_tensor(view)
      current=view;clones=[]
      for unused in range(2):
       current=current.clone(memory_format=torch.preserve_format);current.retain_grad();clones.append(current)
      clone_before=[observe_tensor(t)for t in clones]
      report['last_observed_clone_geometry']=dict(dtype=dtype_id,layout=layout,view_layout=view_layout,route=route,pattern=name,clones=clone_before)
      for t in clone_before:
       clone_addresses=[sum(i*s for i,s in zip(coords,t['stride']))for coords in itertools.product(*(range(n)for n in view_shape))]
       need(t['shape']==view_shape and t['storage_offset']==0 and t['storage_bytes']==2*view_count and sorted(clone_addresses)==list(range(view_count)) and t['words']==view_before['words'] and [t['physical_words'][address]for address in clone_addresses]==t['words'],'actual preserve-format clone is independently stored, nonoverlapping dense and a complete exact logical copy; its strides are observed')
      row=dict(id='d%d-%s-%s-%s'%(dtype_id,layout['label'],view_layout['label'],name),dtype=dtype_id,layout=layout,view_layout=view_layout,route=route,pattern=name,size=count,view_size=view_count,physical_extent=extent,original_leaf_capacity_words=offset+extent+3,all_relative_physical_addresses=addresses,exact_integer_physical_multiplicities=counts,all_absolute_view_addresses=view_addresses,leaf=leaf_before,view=view_before,clones=clone_before,steps=[],actual_incoming=[])
      report['in_progress_case']=row
      held=[];seeds=[];seed_specs=[]
      for step,rotation in enumerate((0,5,11)):
       bits=[pattern[(i+rotation)%len(pattern)]for i in range(view_count)];seed_strides=[2*x for x in canonical(view_shape)]
       seed_addresses=[1+sum(i*s for i,s in zip(coords,seed_strides))for coords in itertools.product(*(range(n)for n in view_shape))]
       seed_physical=[0x3555]*(max(seed_addresses)+4 if seed_addresses else 4)
       for address,word in zip(seed_addresses,bits):seed_physical[address]=word
       seed_backing=torch.tensor([signed(x,16)for x in seed_physical],dtype=torch.int16).view(dtype)
       seed=seed_backing.as_strided(view_shape,seed_strides,1);before=observe_tensor(seed);seeds.append(seed);seed_specs.append(before)
       need(words(seed)==bits and before['physical_words']==seed_physical,'entire actual holey seed including all padding and Version')
       current.backward(seed,retain_graph=True)
       need(len(incoming)==step+1,'exactly one leaf hook per original backward without retaining its tensor')
       grads=[leaf.grad,*[t.grad for t in clones]]
       need(all(g is not None for g in grads),'all actual leaf and retained clone gradients exist')
       observations=[observe_tensor(g)for g in grads]
       expected_gradient_shapes=[shape,view_shape,view_shape]
       need(len(observations)==len(expected_gradient_shapes)==3 and all(t['shape']==wanted and t['stride']==canonical(wanted)and t['storage_offset']==0 and t['storage_bytes']==2*math.prod(wanted) for t,wanted in zip(observations,expected_gradient_shapes)),'actual overlapping leaf and both retained gradients obey their own complete contiguous gradient layouts')
       held.extend(grads)
       record=dict(index=step,seed=before,seed_words=bits,leaf=observations[0],clones=observations[1:],incoming=incoming[-1],held=[observe_tensor(g)for g in held],same_tensor_identity=[[a is b for b in held]for a in held],same_storage_identity=[[a.untyped_storage().data_ptr()==b.untyped_storage().data_ptr()for b in held]for a in held],same_storage_cdata_identity=[[a.untyped_storage()._cdata==b.untyped_storage()._cdata for b in held]for a in held])
       if step==1:
        leaf.grad=None
        for clone in clones:clone.grad=None
        record['cleared']=True
       row['steps'].append(record)
      hook.remove();row['actual_incoming']=incoming;row['held_final']=[observe_tensor(g)for g in held]
      row['leaf_after']=observe_tensor(leaf);row['view_after']=observe_tensor(view);row['clones_after']=[observe_tensor(t)for t in clones];row['seeds_after']=[observe_tensor(t)for t in seeds]
      need(row['leaf_after']==leaf_before and row['view_after']==view_before and row['clones_after']==clone_before and row['seeds_after']==seed_specs,'all original input leaf, view, clone and seed physical words, holes, geometry and Versions unchanged')
      row['inputs_unchanged']=True;report['cases'].append(row)
  need(verify_core()==records,"all seven entire core files equal before and after diagnostic")
  need(len(report["cases"])==168 and len(report["casts"])==0 and len({r["id"]for r in report["cases"]})==168,"complete distinct dual-overlap diagnostic population")
  need(identity(WHEEL)==wheel_before and identity(source)==source_before,"whole original wheel/source unchanged")
  for path,before in records.items():
   actual=identity(Path(path))
   need(all(actual[k]==before[k]for k in ("bytes","sha256","physical")),"all recorded core inputs unchanged")
  report["equalities"]=dict(all_actual_seed_leaf_and_clone_storage_unchanged=all(r["inputs_unchanged"]for r in report["cases"]),all_three_backwards_captured=all(len(r["steps"])==len(r["actual_incoming"])==3 for r in report["cases"]))
  need(all(report["equalities"].values()),"complete actual observations and input immutability")
  report.update(status="PASS_FIXED_TORCH_TYPED_OVERLAP_DUAL168_OBSERVATIONS_ONLY",cases_count=168,backward_calls=504,casts_count=0,
    selected_complete_core_files=records,selected_core_files_verified_against_wheel=True,all_recorded_inputs_unchanged=True)
 except BaseException:report["error"]=traceback.format_exc()
 save("report.json",enc(report))
 print(json.dumps({k:report.get(k)for k in ("status","cases_count","casts_count","equalities","error")}),flush=True)
 return 0 if report["status"].startswith("PASS_") else 1
if __name__=="__main__":raise SystemExit(main())
