#!/usr/bin/env python3
"""Actual F16 empty-view backward across all retained rank1, rank6 and dense transpose layouts."""
import gzip,hashlib,json,os,stat,sys,traceback,zipfile
from pathlib import Path
PREFIX=Path("/tmp/heptatorch-fixed-python312-install-c10d-v1/prefix")
WHEEL=Path("/tmp/heptatorch-fixed-python312-install-c10d-v1/environment/wheels/torch-2.15.0+cpu-cp312-cp312-manylinux_2_28_x86_64.whl")
WHEEL_SHA="0955c7e3446326293f48af18fad67872fa31dee5a36a87690eb9e5be8b465be3"
OUT=Path("/tmp/heptatorch-f16-empty348-c10d-v1")
SIZES=[16,17,32,33]
PATTERNS={"positive_signaling":[0x7c01],"negative_signaling":[0xfc01],
 "positive_quiet":[0x7e00],"positive_quiet_payload":[0x7e01],"negative_quiet":[0xffff],
 "mixed":[0x7e01,0xfe02,0x7c01,0xfc02,0x7c00,0xfc00,0,0x8000,1,0x8001,0x03ff,0x83ff,0x3c00,0xbc00,0x3555,0xb555]}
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
 report=dict(schema="heptatorch.reference-only.f16-empty348-asstrided-boundaries.v1",status="FAIL",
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
  def physical_words(tensor):
   length=tensor.untyped_storage().nbytes()//2
   with torch.no_grad():
    view=torch.empty(0,dtype=torch.float16).set_(tensor.untyped_storage(),0,(length,),(1,))
    return words(view)
  layouts=[dict(label="rank1",shape=(size,),stride=(stride,),offset=1)
   for stride in (1,2,3)for size in (31,32,33,63,64,65)]
  layouts.append(dict(label="rank6_injective_holes",shape=(2,)*6,stride=(2,3,4,8,16,32),offset=1))
  layouts.extend(dict(label="non_overlapping_dense_transpose",shape=(2,size),stride=(1,2),offset=1)
   for size in SIZES)
  layouts.extend(dict(label="non_overlapping_dense_outer_transpose",shape=(3,2,inner),
   stride=(inner,3*inner,1),offset=1)for inner in (31,32,33,63,64,65))
  empty_layouts=[dict(shape=(0,),stride=(1,),seed_stride=(2,)),
   dict(shape=(2,0,3),stride=(7,3,1),seed_stride=(12,3,1))]
  for layout in layouts:
   size=1
   for dimension in layout["shape"]:size*=dimension
   capacity=layout["offset"]+sum((n-1)*stride for n,stride in zip(layout["shape"],layout["stride"]))+1
   for empty_layout in empty_layouts:
    for name,pattern in PATTERNS.items():
     backing=torch.zeros(capacity,dtype=torch.float16)
     leaf=backing.as_strided(layout["shape"],layout["stride"],layout["offset"]).detach().requires_grad_()
     bits=[pattern[i%len(pattern)]for i in range(size)]
     seed=torch.tensor([signed(x,16)for x in bits],dtype=torch.int16).view(torch.float16).reshape(layout["shape"])
     need(words(seed)==bits,"exact initial incoming bits")
     incoming=[]
     def observe(gradient):
      incoming.append(dict(shape=list(gradient.shape),stride=list(gradient.stride()),
       storage_offset=gradient.storage_offset(),storage_bytes=gradient.untyped_storage().nbytes(),
       contiguous=gradient.is_contiguous(),version=gradient._version,words=words(gradient),physical_words=physical_words(gradient)))
      return None
     hook=leaf.register_hook(observe)
     first_graph=leaf.clone(memory_format=torch.preserve_format)
     first_graph.backward(seed,retain_graph=True)
     first=words(leaf.grad);version1=leaf.grad._version
     first_physical=physical_words(leaf.grad)
     first_grad_geometry=dict(shape=list(leaf.grad.shape),stride=list(leaf.grad.stride()),
      storage_offset=leaf.grad.storage_offset(),storage_bytes=leaf.grad.untyped_storage().nbytes(),
      contiguous=leaf.grad.is_contiguous())
     dense_control=leaf.grad.detach().clone(memory_format=torch.preserve_format)
     dense_control.add_(torch.zeros(layout["shape"],dtype=torch.float16))
     materialized_rhs=torch.zeros_like(leaf)
     materialized_control=leaf.grad.detach().clone(memory_format=torch.preserve_format)
     materialized_control.add_(materialized_rhs)
     empty=leaf.as_strided(empty_layout["shape"],empty_layout["stride"],layout["offset"])
     empty_graph=empty.clone(memory_format=torch.preserve_format)
     empty_seed=torch.empty_strided(empty_layout["shape"],empty_layout["seed_stride"],dtype=torch.float16)
     empty_graph.backward(empty_seed,retain_graph=True)
     second=words(leaf.grad);version2=leaf.grad._version;hook.remove()
     need(len(incoming)==2 and words(seed)==bits and words(leaf.detach())==[0]*size,
      "one complete first and empty backward, immutable seeds/leaf")
     report["cases"].append(dict(layout=layout,empty_layout=empty_layout,pattern=name,size=size,
      seed_words=bits,first_backward_words=first,second_backward_words=second,
      first_version=version1,second_version=version2,first_grad_geometry=first_grad_geometry,
      second_grad_strides=list(leaf.grad.stride()),dense_control_words=words(dense_control),
      first_grad_physical_words=first_physical,second_grad_physical_words=physical_words(leaf.grad),
      second_grad_storage_offset=leaf.grad.storage_offset(),second_grad_storage_bytes=leaf.grad.untyped_storage().nbytes(),
      incoming=incoming,materialized_control_words=words(materialized_control),
      materialized_rhs_strides=list(materialized_rhs.stride())))
  need(verify_core()==records,"all complete selected core inputs unchanged before and after the matrix")
  need(len(report["cases"])==348 and len(report["casts"])==0,"complete diagnostic population")
  need(identity(WHEEL)==wheel_before and identity(source)==source_before,"whole original wheel/source unchanged")
  for path,before in records.items():
   actual=identity(Path(path))
   need(all(actual[k]==before[k]for k in ("bytes","sha256","physical")),"all recorded core inputs unchanged")
  report["equalities"]=dict(
    first_backward_preserves_seed_bits=all(r["first_backward_words"]==r["seed_words"]for r in report["cases"]),
    second_backward_equals_dense_zero_add=all(r["second_backward_words"]==r["dense_control_words"]for r in report["cases"]),
    second_incoming_is_contiguous_zero=all(r["incoming"][1]["contiguous"] and
      r["incoming"][1]["shape"]==list(r["layout"]["shape"]) and
      r["incoming"][1]["words"]==[0]*r["size"]for r in report["cases"]),
    second_version_advances_once=all(r["second_version"]==r["first_version"]+1 for r in report["cases"]))
  report.update(status="PASS_FIXED_TORCH_F16_EMPTY348_OBSERVATIONS_ONLY",cases_count=348,casts_count=0,
    selected_complete_core_files=records,selected_core_files_verified_against_wheel=True,all_recorded_inputs_unchanged=True)
 except BaseException:report["error"]=traceback.format_exc()
 raw=enc(report);save("report.json",raw)
 compressed=gzip.compress(raw,compresslevel=9,mtime=0)
 need(gzip.decompress(compressed)==raw,"complete original report gzip roundtrip")
 save("report.json.gz",compressed)
 save("report-transport.json",enc(dict(raw_bytes=len(raw),raw_sha256=sha(raw),gzip_bytes=len(compressed),gzip_sha256=sha(compressed),all_original_report_bytes_retained=True)))
 print(json.dumps({k:report.get(k)for k in ("status","cases_count","casts_count","equalities","error")}),flush=True)
 return 0 if report["status"].startswith("PASS_") else 1
if __name__=="__main__":raise SystemExit(main())
