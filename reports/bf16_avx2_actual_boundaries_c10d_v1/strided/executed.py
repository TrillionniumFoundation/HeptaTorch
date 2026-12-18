#!/usr/bin/env python3
"""BF16 AVX2 length/tail diagnostics on the existing fixed Torch reference."""
import hashlib,json,os,stat,sys,traceback,zipfile
from pathlib import Path
PREFIX=Path("/tmp/heptatorch-fixed-python312-install-c10d-v1/prefix")
WHEEL=Path("/tmp/heptatorch-fixed-python312-install-c10d-v1/environment/wheels/torch-2.15.0+cpu-cp312-cp312-manylinux_2_28_x86_64.whl")
WHEEL_SHA="0955c7e3446326293f48af18fad67872fa31dee5a36a87690eb9e5be8b465be3"
OUT=Path("/tmp/heptatorch-bf16-avx2-strided-boundaries-c10d-v1")
SIZES=[1,2,3,4,7,8,15,16,17,31,32,33,63,64,65]
PATTERNS={"positive_signaling":[0x7f81],"negative_signaling":[0xff81],
 "positive_quiet":[0x7fc0],"negative_quiet":[0xffff],
 "mixed":[0x7f81,0xff81,0x7fc0,0xffff,0x7f80,0xff80,0,0x8000,0x3f80,0xbf80]}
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
 report=dict(schema="heptatorch.reference-only.bf16-avx2-strided-boundaries.v1",status="FAIL",
  native_HIA_executed=False,original_special4_executed=False,numerical_qualification_granted=False,
  full_pytorch_rewrite_complete=False,cases=[],casts=[],entire_reference_environment_qualification_claimed=False)
 try:
  need(os.environ.get("ATEN_CPU_CAPABILITY")=="avx2" and os.environ.get("OMP_NUM_THREADS")=="1"
   and os.environ.get("MKL_NUM_THREADS")=="1","explicit CPU settings")
  wheel_before=identity(WHEEL);need(wheel_before["bytes"]==209530490
   and wheel_before["sha256"]==WHEEL_SHA,"whole fixed official wheel")
  import torch
  torch.set_num_threads(1);torch.set_num_interop_threads(1)
  need(torch.__version__=="2.15.0+cpu" and torch.version.cuda is None
   and torch.backends.cpu.get_cpu_capability()=="AVX2"
   and torch.get_num_threads()==torch.get_num_interop_threads()==1,"actual fixed CPU reference")
  root=Path(torch.__file__).resolve().parent;need(root.is_relative_to(PREFIX),"existing fixed prefix")
  report["reference"]=dict(version=torch.__version__,git_version=torch.version.git_version,
   cpu_capability=torch.backends.cpu.get_cpu_capability(),threads=1,interop_threads=1,
   python=list(sys.version_info[:3]),executable=str(Path(sys.executable).resolve()),torch_root=str(root),wheel=wheel_before)
  def words(t):
   need(t.dtype==torch.bfloat16,"BF16 output")
   return [int(x)&0xffff for x in t.contiguous().view(torch.int16).tolist()]
  def signed(x,width):return x if x<(1<<(width-1)) else x-(1<<width)
  for stride in (2,3):
   for size in SIZES:
    for name,pattern in PATTERNS.items():
     bits=[pattern[i%len(pattern)]for i in range(size)]
     backing=torch.zeros((size-1)*stride+1,dtype=torch.bfloat16)
     seed=backing.as_strided((size,),(stride,))
     seed.copy_(torch.tensor([signed(x,16)for x in bits],dtype=torch.int16).view(torch.bfloat16))
     need(words(seed)==bits and seed.stride()==(stride,),"exact strided input bits")
     added=seed+seed;inplace=seed.clone();inplace.add_(seed)
     dense=seed.contiguous();dense_added=dense+dense
     leaf=torch.zeros(size,dtype=torch.bfloat16,requires_grad=True)
     leaf.backward(seed);first=words(leaf.grad);version1=leaf.grad._version
     leaf.backward(seed);second=words(leaf.grad);version2=leaf.grad._version
     need(words(seed)==bits,"incoming seed unchanged")
     report["cases"].append(dict(size=size,stride=stride,pattern=name,seed_words=bits,
      add_words=words(added),inplace_words=words(inplace),dense_control_words=words(dense_added),
      first_backward_words=first,second_backward_words=second,
      first_version=version1,second_version=version2,gradient_strides=list(leaf.grad.stride())))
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
  need(len(report["cases"])==150 and len(report["casts"])==0,"complete diagnostic population")
  need(identity(WHEEL)==wheel_before and identity(source)==source_before,"whole original wheel/source unchanged")
  for path,before in records.items():
   actual=identity(Path(path))
   need(all(actual[k]==before[k]for k in ("bytes","sha256","physical")),"all recorded core inputs unchanged")
  report["equalities"]=dict(add_equals_inplace=all(r["add_words"]==r["inplace_words"]for r in report["cases"]),
    second_backward_equals_add=all(r["second_backward_words"]==r["add_words"]for r in report["cases"]),
    first_backward_preserves_seed_bits=all(r["first_backward_words"]==r["seed_words"]for r in report["cases"]))
  report.update(status="PASS_FIXED_TORCH_BF16_STRIDED_BOUNDARY_DIAGNOSTICS_ONLY",cases_count=150,casts_count=0,
    selected_complete_core_files=records,selected_core_files_verified_against_wheel=True,all_recorded_inputs_unchanged=True)
 except BaseException:report["error"]=traceback.format_exc()
 save("report.json",enc(report))
 print(json.dumps({k:report.get(k)for k in ("status","cases_count","casts_count","equalities","error")}),flush=True)
 return 0 if report["status"].startswith("PASS_") else 1
if __name__=="__main__":raise SystemExit(main())
