#!/usr/bin/env python3
"""Observe the fixed Tensor/Tensor where population in the independently pinned CPU wheel."""
import hashlib,json,os,platform,resource,signal,struct,sys,time,traceback,warnings
from pathlib import Path
ROOT=Path(__file__).resolve().parent.parent
ORIGIN=Path("/tmp/heptatorch-sgd-pytorch-reference-v1")
SITE=ORIGIN/"site"
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def encode(o):return (json.dumps(o,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def checked(p,n,h):
 b=p.read_bytes();assert pin(b)=={"bytes":n,"sha256":h},str(p);return b
def stream_pin(p):
 a=p.stat();h=hashlib.sha256();n=0
 with p.open("rb") as f:
  while b:=f.read(1048576):h.update(b);n+=len(b)
 z=p.stat();assert (a.st_dev,a.st_ino,a.st_size,a.st_mtime_ns,a.st_ctime_ns)==(z.st_dev,z.st_ino,z.st_size,z.st_mtime_ns,z.st_ctime_ns)
 return {"bytes":n,"sha256":h.hexdigest()}
def tensor(spec):
 dtype={0:torch.float32,1:torch.bool,2:torch.int64,4:torch.float64,5:torch.float16,6:torch.bfloat16}[spec["dtype"]]
 b=bytearray.fromhex(spec["storage_hex"])
 base=torch.frombuffer(b,dtype=dtype) if b else torch.empty(0,dtype=dtype)
 return base.as_strided(tuple(spec["shape"]),tuple(spec["strides"]),storage_offset=spec["storage_offset"])
def snapshot(t):
 logical=bytes(t.detach().reshape(-1).contiguous().view(torch.uint8).tolist())
 storage=bytes(t.untyped_storage())
 return {"dtype":str(t.dtype),"shape":list(t.shape),"strides":list(t.stride()),"numel":t.numel(),"storage_offset":t.storage_offset(),"element_size":t.element_size(),"storage_nbytes":t.untyped_storage().nbytes(),"version":t._version,"requires_grad":t.requires_grad,"is_leaf":t.is_leaf,"grad_fn":None if t.grad_fn is None else type(t.grad_fn).__name__,"is_contiguous":t.is_contiguous(),"logical_hex":logical.hex(),"storage_hex":storage.hex()}
started=time.monotonic();cpu=time.process_time()
resource.setrlimit(resource.RLIMIT_CPU,(60,60));resource.setrlimit(resource.RLIMIT_AS,(4*1024**3,)*2);signal.alarm(90)
os.nice(19-os.nice(0))
for k in ("OMP_NUM_THREADS","MKL_NUM_THREADS","OPENBLAS_NUM_THREADS","NUMEXPR_NUM_THREADS"):os.environ[k]="1"
os.environ["ATEN_CPU_CAPABILITY"]="avx2"
out=ROOT/"actual/oracle";out.mkdir(exist_ok=False)
report={"status":"STARTED","scope":"actual fixed PyTorch Tensor/Tensor references; no HIA/native execution or qualification","resource_plan":{"CPU_seconds":60,"wall_seconds":90,"AS_bytes":4*1024**3,"nice":19,"cgroup_qualification":False},"cases":[]}
code=1
try:
 raw=checked(ROOT/"controls/FIXED_CASES.json",27581,"960ec5894a91e994d8d965623122a749e49132d9c9f81fec18bc72571339a090");plan=json.loads(raw);report["population"]=pin(raw)
 invraw=checked(ORIGIN/"INSTALLED_SITE_MANIFEST.json",3516644,"2e3f6c9667bc01773b0ab337d0cbc02fbd0f52e698eebc6d65d60209c665c2da");inv=json.loads(invraw);report["installed_site_manifest"]=pin(invraw)
 paths={}
 for p in sorted(SITE.rglob("*")):
  assert not p.is_symlink(),str(p)
  if p.is_file():paths[p.relative_to(SITE).as_posix()]=p
 assert set(paths)==set(inv["all_files"]) and len(paths)==15548
 for name,p in paths.items():assert stream_pin(p)==inv["all_files"][name],name
 report["actual_installed_site_recheck"]={"files":len(paths),"bytes":sum(x["bytes"] for x in inv["all_files"].values()),"all_actual_body_hashes_equal":True}
 sys.path.insert(0,str(SITE))
 with warnings.catch_warnings(record=True) as caught:
  warnings.simplefilter("always")
  import torch
 report["import_warnings"]=[{"category":w.category.__name__,"message":str(w.message)} for w in caught]
 torch.set_num_threads(1);torch.set_num_interop_threads(1)
 assert torch.__version__=="2.15.0+cpu" and torch.version.git_version=="d0f2af8b66b20da4baa50644c0cd3f887a2eae2e"
 assert torch.version.cuda is None and torch.version.hip is None and getattr(torch.version,"xpu",None) is None
 assert Path(torch.__file__).resolve().is_relative_to(SITE) and sys.version_info[:2]==(3,12)
 assert platform.system()=="Linux" and platform.machine()=="x86_64"
 assert torch.backends.cpu.get_cpu_capability()=="AVX2"
 report["environment"]={"version":torch.__version__,"build_git":torch.version.git_version,"python":sys.version,"platform":platform.platform(),"torch_file":torch.__file__,"cpu_capability":torch.backends.cpu.get_cpu_capability(),"threads":torch.get_num_threads(),"interop_threads":torch.get_num_interop_threads(),"config":torch.__config__.show(),"oracle_lock":pin((ORIGIN/"pytorch-oracle-lock.json").read_bytes()),"system_dynamic_library_closure_claimed":False,"dependency_wheels_pinned_before_install":False}
 for case in plan["cases"]:
  ts=[tensor(case[k]) for k in ("condition","left","right")];before=[snapshot(t) for t in ts]
  row={"index":case["index"],"name":case["name"],"before":before}
  try:
   result=torch.where(*ts);row.update(status="RETURNED",result=snapshot(result),result_storage_distinct=all(result.untyped_storage()._cdata!=x.untyped_storage()._cdata for x in ts))
  except Exception as e:row.update(status="RAISED",exception={"type":type(e).__name__,"message":str(e)})
  after=[snapshot(t) for t in ts];assert after==before
  row["after"]=after;row["all_input_metadata_storage_versions_equal"]=True
  report["cases"].append(row)
 report["cast_words"]=[]
 for h in plan["cast_source_words_hex"]:
  b=bytearray(bytes.fromhex(h)[::-1]);scalar=torch.frombuffer(b,dtype=torch.float64).reshape(())
  vector=torch.tensor([1.25,2.5],dtype=torch.float32);condition=torch.tensor([True,False])
  left=torch.where(condition,scalar,vector);right=torch.where(condition,vector,scalar);cast=scalar.to(torch.float32)
  cast_hex=snapshot(cast)["logical_hex"];assert snapshot(left)["logical_hex"][:8]==cast_hex and snapshot(right)["logical_hex"][8:]==cast_hex
  report["cast_words"].append({"source_word_hex":h,"cast_hex":cast_hex,"where_left_hex":snapshot(left)["logical_hex"],"where_right_hex":snapshot(right)["logical_hex"],"result_dtype":str(left.dtype)})
 assert len(report["cast_words"])==256
 report["AD_reference_only"]=[]
 for reverse in (False,True):
  left=torch.tensor([1.25,2.5],dtype=torch.float32,requires_grad=True);right=torch.tensor(3.75,dtype=torch.float64,requires_grad=True)
  before=[snapshot(left),snapshot(right)];z=torch.where(torch.tensor([True,False]),right,left) if reverse else torch.where(torch.tensor([True,False]),left,right)
  z.sum().backward()
  assert left.grad.dtype==torch.float32 and right.grad.dtype==torch.float64 and [snapshot(left),snapshot(right)]==before
  report["AD_reference_only"].append({"reverse":reverse,"result":snapshot(z),"float_gradient":snapshot(left.grad),"double_scalar_gradient":snapshot(right.grad),"input_state_preserved":True,"HIA_AD_support_added":False})
 report["Python_scalar_reference_only"]={"not_encoded_in_public_200":True,"result":snapshot(torch.where(torch.tensor([True,False]),torch.tensor([1.25,2.5],dtype=torch.float32),3.75))}
 report["status"]="PASS_ALL_FIXED_ACTUAL_PYTORCH_OBSERVATIONS";code=0
except Exception as e:report.update(status="FAIL_ACTUAL_REFERENCE",exception={"type":type(e).__name__,"message":str(e),"traceback":traceback.format_exc()})
finally:
 signal.alarm(0);report["wall_seconds"]=time.monotonic()-started;report["cpu_seconds"]=time.process_time()-cpu;report["maximum_rss_KiB"]=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss;report["program"]=pin(Path(__file__).read_bytes())
 if report["cpu_seconds"]>60 or report["wall_seconds"]>90:report["status"]="FAIL_OBSERVED_RESOURCE_BUDGET";code=1
 body=encode(report);(out/"REPORT.json").write_bytes(body);assert (out/"REPORT.json").read_bytes()==body
 print(json.dumps({"status":report["status"],"report":pin(body),"cases":len(report["cases"]),"casts":len(report.get("cast_words",[])),"wall_seconds":report["wall_seconds"],"cpu_seconds":report["cpu_seconds"]},sort_keys=True),flush=True)
raise SystemExit(code)
