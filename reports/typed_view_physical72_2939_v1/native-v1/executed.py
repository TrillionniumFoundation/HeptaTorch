#!/usr/bin/env python3
"""Fixed Half first as-strided backward and the complete physical count-division domain."""
import hashlib,itertools,json,math,os,stat,sys,traceback,zipfile
from pathlib import Path
PREFIX=Path("/tmp/heptatorch-fixed-python312-install-c10d-v1/prefix")
WHEEL=Path("/tmp/heptatorch-fixed-python312-install-c10d-v1/environment/wheels/torch-2.15.0+cpu-cp312-cp312-manylinux_2_28_x86_64.whl")
WHEEL_SHA="0955c7e3446326293f48af18fad67872fa31dee5a36a87690eb9e5be8b465be3"
OUT=Path("/tmp/heptatorch-f16-physical-div36-c10d-v1")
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
def main():
 need(__debug__ and sys.flags.isolated and sys.flags.dont_write_bytecode,"isolated original flags")
 need(not OUT.exists(),"one new diagnostic attempt");OUT.mkdir()
 source=Path(__file__).resolve();source_before=identity(source);save("executed.py",source.read_bytes())
 report=dict(schema="heptatorch.reference-only.f16-physical-count-division36.v1",status="FAIL",
  native_HIA_executed=False,original_special4_executed=False,numerical_qualification_granted=False,
  full_pytorch_rewrite_complete=False,cases=[],casts=[],entire_reference_environment_qualification_claimed=False)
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
   need(t.dtype==torch.float16,"F16 output")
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
    view=torch.empty(0,dtype=torch.float16).set_(tensor.untyped_storage(),0,(length,),(1,))
    return words(view)
  def observe_tensor(tensor):
   return dict(shape=list(tensor.shape),stride=list(tensor.stride()),storage_offset=tensor.storage_offset(),
    storage_bytes=tensor.untyped_storage().nbytes(),version=tensor._version,words=words(tensor),physical_words=physical_words(tensor))
  def equal_values(left,right):
   return all(left[key]==right[key]for key in ('shape','stride','storage_offset','storage_bytes','words','physical_words'))
  layouts=[dict(label='contiguous64',shape=(64,),stride=(1,),offset=1),
   dict(label='transpose2x32',shape=(2,32),stride=(1,2),offset=1),
   dict(label='rank6_powers_two_holes',shape=(2,)*6,stride=(2,4,8,16,32,64),offset=1)]
  layouts.extend(dict(label='rank6_conservative_overlap_scale%d'%scale,shape=(2,)*6,
   stride=tuple(scale*s for s in (2,3,4,8,16,32)),offset=1)for scale in (1,2,3))
  for layout in layouts:
   shape=layout['shape'];strides=layout['stride'];offset=layout['offset'];size=math.prod(shape)
   addresses=[sum(i*s for i,s in zip(coords,strides))for coords in itertools.product(*(range(n)for n in shape))]
   need(len(addresses)==len(set(addresses))==size==64,'complete injective actual address domain')
   extent=max(addresses)+1;capacity=offset+extent+3
   maybe,overlap_steps=maybe_overlapping(shape,strides)
   for name,pattern in PATTERNS.items():
    leaf_physical=[0x3555]*capacity
    for i,address in enumerate(addresses):leaf_physical[offset+address]=(0x3c00,0xc000,0x4300,0x3400)[i%4]
    backing=torch.tensor([signed(x,16)for x in leaf_physical],dtype=torch.int16).view(torch.float16)
    leaf=backing.as_strided(shape,strides,offset).detach().requires_grad_()
    bits=[pattern[i%len(pattern)]for i in range(size)];seed_strides=[2*x for x in canonical(shape)]
    seed_addresses=[1+sum(i*s for i,s in zip(coords,seed_strides))for coords in itertools.product(*(range(n)for n in shape))]
    seed_physical=[0x3555]*(max(seed_addresses)+4)
    for address,word in zip(seed_addresses,bits):seed_physical[address]=word
    seed_backing=torch.tensor([signed(x,16)for x in seed_physical],dtype=torch.int16).view(torch.float16)
    seed=seed_backing.as_strided(shape,seed_strides,1)
    leaf_before=observe_tensor(leaf);seed_before=observe_tensor(seed)
    need(words(seed)==bits and seed_before['physical_words']==seed_physical,'exact holey seed including all physical holes')
    incoming=[]
    def observe(gradient):
     incoming.append(observe_tensor(gradient))
     return None
    hook=leaf.register_hook(observe)
    direct=leaf.as_strided(shape,strides,offset);clones=[];current=direct
    for unused in range(2):
     current=current.clone(memory_format=torch.preserve_format);current.retain_grad();clones.append(current)
    current.backward(seed,retain_graph=True);hook.remove()
    need(len(incoming)==1,'exactly one actual leaf hook without retaining its Tensor')
    actual_grad=observe_tensor(leaf.grad);actual_clone_grads=[observe_tensor(t.grad)for t in clones]
    storage=torch.zeros(extent,dtype=torch.float16);storage_zero=observe_tensor(storage)
    indices=torch.arange(extent,dtype=torch.int64).as_strided(shape,strides,0).reshape(-1)
    need(indices.tolist()==addresses,'every fixed-source flattened physical index')
    count=None;count_before=None;count_after=None;counterfactual=None
    if maybe:
     storage.index_add_(0,indices,seed.reshape(-1));before_div=observe_tensor(storage)
     count=torch.zeros_like(storage,memory_format=torch.contiguous_format);count_before=observe_tensor(count)
     count.index_add_(0,indices,torch.ones((1,),dtype=seed.dtype).expand_as(indices));count_after=observe_tensor(count)
     expected_count=[0]*extent
     for address in addresses:expected_count[address]=0x3c00
     need(count_after['physical_words']==expected_count,'F16 count is one at all and only actual addresses')
     compact=storage.as_strided(shape,strides,0).contiguous().reshape(-1).clone()
     compact_count=count.as_strided(shape,strides,0).contiguous().reshape(-1).clone()
     compact_before=observe_tensor(compact);compact.div_(compact_count)
     counterfactual=dict(label='logical64_compaction_before_division_is_not_the_original_storage_domain',
      before=compact_before,count=observe_tensor(compact_count),after=observe_tensor(compact))
     storage.div_(count)
    else:
     storage.as_strided(shape,strides,0).copy_(seed);before_div=None
    manual=storage.as_strided(shape,strides,0);manual_incoming=observe_tensor(manual)
    manual_grad=observe_tensor(manual.clone(memory_format=torch.preserve_format if sorted(addresses)==list(range(size)) else torch.contiguous_format))
    leaf_after=observe_tensor(leaf);seed_after=observe_tensor(seed)
    need(leaf_before==leaf_after and seed_before==seed_after,'all original leaf and seed words, holes, geometry and Version unchanged')
    row=dict(layout=layout,pattern=name,size=size,seed_words=bits,seed=seed_before,leaf=leaf_before,
     physical_extent=extent,all_relative_physical_addresses=addresses,maybe_overlap=maybe,
     original_conservative_predicate_steps=overlap_steps,actual_incoming=incoming[0],actual_leaf_grad=actual_grad,
     actual_retained_clone_gradients=actual_clone_grads,manual_storage_initial=storage_zero,
     manual_storage_before_division=before_div,manual_count_initial=count_before,manual_count=count_after,
     manual_storage_final=observe_tensor(storage),manual_incoming=manual_incoming,manual_leaf_grad=manual_grad,
     counterfactual=counterfactual,inputs_unchanged=True,
     actual_incoming_matches_manual=equal_values(incoming[0],manual_incoming),
     actual_leaf_grad_matches_manual=equal_values(actual_grad,manual_grad),
     incoming_version_matches_manual=incoming[0]['version']==manual_incoming['version'],
     historical_bf16_32_lane_prefix_elements=(extent//32)*32 if maybe else None,
     historical_bf16_32_lane_tail_elements=extent%32 if maybe else None)
    if counterfactual is not None:
     counterfactual['logical_result_equals_actual']=counterfactual['after']['words']==actual_grad['words']
    report['cases'].append(row)
  need(verify_core()==records,"all seven entire core files equal before and after diagnostic")
  need(len(report["cases"])==36 and len(report["casts"])==0,"complete diagnostic population")
  need(identity(WHEEL)==wheel_before and identity(source)==source_before,"whole original wheel/source unchanged")
  for path,before in records.items():
   actual=identity(Path(path))
   need(all(actual[k]==before[k]for k in ("bytes","sha256","physical")),"all recorded core inputs unchanged")
  report["equalities"]=dict(
    all_logical_and_physical_incoming_equal=all(r["actual_incoming_matches_manual"]for r in report["cases"]),
    all_logical_and_physical_leaf_grad_equal=all(r["actual_leaf_grad_matches_manual"]for r in report["cases"]),
    all_actual_seed_and_leaf_storage_unchanged=all(r["inputs_unchanged"]for r in report["cases"]),
    all_incoming_versions_equal=all(r["incoming_version_matches_manual"]for r in report["cases"]))
  need(all(report["equalities"].values()),"complete actual fixed-source manual equality including Versions")
  report.update(status="PASS_FIXED_TORCH_F16_PHYSICAL_DIVISION36_OBSERVATIONS_ONLY",cases_count=36,casts_count=0,
    selected_complete_core_files=records,selected_core_files_verified_against_wheel=True,all_recorded_inputs_unchanged=True)
 except BaseException:report["error"]=traceback.format_exc()
 save("report.json",enc(report))
 print(json.dumps({k:report.get(k)for k in ("status","cases_count","casts_count","equalities","error")}),flush=True)
 return 0 if report["status"].startswith("PASS_") else 1
if __name__=="__main__":raise SystemExit(main())
