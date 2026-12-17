#!/usr/bin/env python3
"""Diagnostic raw F64 operand order only; no HIA qualification or expected-gradient replacement."""
import argparse,ctypes,fcntl,gc,hashlib,importlib.util,json,os,stat,sys,time,traceback
from pathlib import Path
HERE=Path(__file__).resolve().parent
P8=Path("/tmp/HeptaTorch-common2778-desktop-oracle-v8")
WHEEL=Path("/tmp/HeptaTorch-common2778-desktop-oracle-inputs-v4/torch-2.15.0+cpu-cp312-cp312-manylinux_2_28_x86_64.whl")
ORACLE=P8/"environment/bin/python"
LOCK=Path("/tmp/HeptaTorch-common2764-root-20261216/HeptaTorch/build/strict-oracle.lock")
LENGTHS=(1,3,4,7,8,9,17)
PAIRS=(
 ("010000000000f87f","000000000000f87f"),
 ("000000000000f8ff","000000000000f87f"),
 ("bc9a78563412f87f","000000000000f87f"),
 ("bc9a78563412f8ff","000000000000f87f"),
 ("010000000000f07f","000000000000f87f"),
 ("010000000000f07f","020000000000f07f"),
 ("bc9a78563412f87f","020000000000f07f"),
 ("bc9a78563412f0ff","bc9a78563412f87f"))
def need(x,m):
 if not x:raise ValueError(m)
def identity(p):
 p=Path(p);a=p.lstat();need(stat.S_ISREG(a.st_mode),"regular source")
 with p.open("rb") as stream:h=hashlib.file_digest(stream,"sha256").hexdigest()
 b=p.lstat();need(tuple(getattr(a,k) for k in ("st_dev","st_ino","st_size","st_mode","st_mtime_ns","st_ctime_ns"))==tuple(getattr(b,k) for k in ("st_dev","st_ino","st_size","st_mode","st_mtime_ns","st_ctime_ns")),"unchanged full input")
 return dict(path=str(p),bytes=a.st_size,sha256=h,device=a.st_dev,inode=a.st_ino,mode=stat.S_IMODE(a.st_mode),mtime_ns=a.st_mtime_ns,ctime_ns=a.st_ctime_ns)
def module(p,name):
 spec=importlib.util.spec_from_file_location(name,p);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
def save(p,value):
 with p.open("x") as stream:json.dump(value,stream,sort_keys=True,indent=2,allow_nan=False);stream.write(chr(10))
def main():
 ap=argparse.ArgumentParser(description=__doc__,allow_abbrev=False);ap.add_argument("--output",type=Path,required=True);args=ap.parse_args()
 need(__debug__ and sys.flags.isolated and sys.flags.dont_write_bytecode,"isolated unoptimized real collector")
 need(Path(sys.executable)==ORACLE and Path(sys.executable).resolve()==ORACLE.resolve(),"actual fixed P8 interpreter")
 out=args.output.absolute();out.mkdir(parents=True,exist_ok=False)
 lock=json.loads((HERE/"source-lock.json").read_bytes())
 inputs={name:identity(HERE/name) for name in lock["files"]}
 for name,pin in lock["files"].items():need({k:inputs[name][k] for k in ("bytes","sha256")}==pin,"entire fixed diagnostic source "+name)
 save(out/"sources-before.json",inputs)
 for name in lock["files"]:
  p=out/"producers"/name;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes((HERE/name).read_bytes())
 os.environ["ATEN_CPU_CAPABILITY"]="avx2"
 for key in ("OMP_NUM_THREADS","MKL_NUM_THREADS","OPENBLAS_NUM_THREADS","NUMEXPR_NUM_THREADS"):os.environ[key]="1"
 with LOCK.open("a+b") as oracle_lock:
  fcntl.flock(oracle_lock.fileno(),fcntl.LOCK_EX|fcntl.LOCK_NB)
  import torch
  torch.set_num_threads(1);torch.set_num_interop_threads(1)
  need(torch.get_num_threads()==torch.get_num_interop_threads()==1,"actual single-thread Torch")
  ri=module(HERE/"original-reference-identity.py","diagnostic_original_pinned_identity")
  cases=module(HERE/"original-cases.py","diagnostic_original_105_inputs")
  wheel=ri.wheel_members(WHEEL)
  loaded_before=ri.loaded_members(torch,wheel)
  installed=json.loads((P8/"verification/report.json").read_bytes())
  need(loaded_before==installed["loaded_members_before"]==installed["loaded_members_after"],"same complete physical original loaded files")
  (out/"loaded-before.maps").write_bytes(Path("/proc/self/maps").read_bytes())
  def bits(t):
   need(t.device.type=="cpu" and t.dtype==torch.float64 and t.is_contiguous(),"bounded contiguous actual F64 diagnostic")
   raw=ctypes.string_at(t.data_ptr(),t.numel()*8)
   return dict(shape=list(t.shape),strides=list(t.stride()),storage_offset=t.storage_offset(),numel=t.numel(),raw_little_endian_hex=raw.hex(),words_little_endian=[raw[i:i+8].hex() for i in range(0,len(raw),8)],version=t._version,requires_grad=t.requires_grad,alignment_mod64=t.data_ptr()%64)
  def tensor(words):
   raw=bytes.fromhex("".join(words));value=torch.frombuffer(bytearray(raw),dtype=torch.float64).clone()
   need(bits(value)["raw_little_endian_hex"]==raw.hex(),"original input raw bits unmodified by construction")
   return value
  records=0;primitive_calls=0;ad_backward_calls=0;began=time.monotonic()
  rows_path=out/"observations.jsonl"
  with rows_path.open("x") as rows:
   def emit(value):
    nonlocal records
    rows.write(json.dumps(value,sort_keys=True,separators=(",",":"),allow_nan=False)+chr(10));rows.flush();records+=1
   for n in LENGTHS:
    for pair_index in range(len(PAIRS)):
     for pattern in ("constant-pair","rotating-pairs"):
      selected=[PAIRS[pair_index if pattern=="constant-pair" else (pair_index+i)%len(PAIRS)] for i in range(n)]
      for direction in ("left-right","right-left"):
       left=[p[0 if direction=="left-right" else 1] for p in selected]
       right=[p[1 if direction=="left-right" else 0] for p in selected]
       a,b=tensor(left),tensor(right);a_before,b_before=bits(a),bits(b)
       added=torch.add(a,b);multiplied=torch.mul(a,b);inplace=a.clone();inplace_before=bits(inplace)
       returned=inplace.add_(b);need(returned is inplace and inplace._version==inplace_before["version"]+1,"actual in-place operation and one Version change")
       need(bits(a)==a_before and bits(b)==b_before,"both primitive original operands unchanged")
       emit(dict(kind="primitive-operands",length=n,pair_index=pair_index,pattern=pattern,direction=direction,left=a_before,right=b_before,add=bits(added),add_inplace=bits(inplace),mul=bits(multiplied)))
       primitive_calls+=3
   original=cases.cases()
   selected=[r for r in original if r["id"] in ("special/bits17/neg/none","special/bits17/square/none","special/bits17/mul/none")]
   need(len(selected)==3,"three complete original special-bit recipes")
   for n in LENGTHS:
    for sample in selected:
     raw=sample["recipe"]["physical_hex"];words=[raw[i:i+16] for i in range(0,len(raw),16)][:n]
     leaf=tensor(words).requires_grad_()
     if sample["operation"]=="neg":target=-leaf
     elif sample["operation"]=="square":target=torch.square(leaf)
     else:target=leaf*torch.full((),3.,dtype=torch.float64)
     target.retain_grad()
     hooks=[];held=[]
     def observe_incoming(gradient):
      hooks.append(bits(gradient))
      return None
     handle=leaf.register_hook(observe_incoming)
     seeds=[torch.full_like(target,x) for x in (float("inf"),float("nan"),-0.)]
     for index,seed in enumerate(seeds):
      if index==2:leaf.grad=None;target.grad=None
      old=None if leaf.grad is None else bits(leaf.grad)
      before_count=len(hooks)
      target.backward(seed,retain_graph=index<2);ad_backward_calls+=1
      need(len(hooks)==before_count+1 and leaf.grad is not None,"one actual direct leaf incoming contribution")
      actual=bits(leaf.grad);incoming=hooks[-1]
      replay=None
      if old is not None:
       a=tensor(old["words_little_endian"]);b=tensor(incoming["words_little_endian"])
       inplace=a.clone();inplace.add_(b)
       replay=dict(observed_old_gradient_left=bits(a),observed_new_contribution_right=bits(b),add=bits(torch.add(a,b)),add_inplace=bits(inplace))
      scaled=torch.mul(leaf.detach(),2.0)
      emit(dict(kind="observed-autograd-contribution",length=n,original_case=sample["id"],original_case_sha256=cases.digest(sample),operation=sample["operation"],backward_index=index,cleared_before=index==2,leaf_input=bits(leaf),target=bits(target),seed=bits(seed),old_gradient=old,incoming_gradient=incoming,actual_accumulated_gradient=actual,observed_input_replay=replay,twice_leaf=bits(scaled),seed_times_twice_leaf=bits(torch.mul(seed,scaled)),twice_leaf_times_seed=bits(torch.mul(scaled,seed)),hook_records_only_bytes_no_tensor_holds=True))
      held.extend([leaf.grad,target.grad])
     handle.remove();held.clear();hooks.clear();seeds.clear()
     del target,leaf
     gc.collect()
  loaded_after=ri.loaded_members(torch,wheel)
  need(loaded_after==loaded_before,"every original loaded physical member unchanged")
  (out/"loaded-after.maps").write_bytes(Path("/proc/self/maps").read_bytes())
  after={name:identity(HERE/name) for name in lock["files"]};need(after==inputs,"every complete diagnostic producer unchanged")
  save(out/"sources-after.json",after)
  report=dict(schema="heptatorch.f64.nan-operand-order.diagnostic.v1",status="PASS_COMPLETE_RAW_TORCH_DIAGNOSTIC_CAPTURE",primitive_rows=7*8*2*2,primitive_calls=primitive_calls,gradient_rows=7*3*3,actual_backward_calls=ad_backward_calls,rows=records,lengths=list(LENGTHS),all_pairs=[list(x) for x in PAIRS],source_inputs=inputs,observations=identity(rows_path),loaded_members_before=loaded_before,loaded_members_after=loaded_after,whole_wheel=wheel,interpreter=identity(Path(sys.executable).resolve()),actual_argv=sys.argv,actual_cpu_capability=torch.backends.cpu.get_cpu_capability(),threads=torch.get_num_threads(),interop_threads=torch.get_num_interop_threads(),actual_Torch_executed=True,native_executed=False,numerical_qualification_granted=False,old_expected_results_modified=False,diagnostic_hook_does_not_claim_original_gradient_allocation_or_Version_qualification=True,elapsed_compute_seconds=time.monotonic()-began)
  need(records==224+63 and primitive_calls==672 and ad_backward_calls==63,"entire unfiltered fixed diagnostic population")
  save(out/"report.json",report)
  print(json.dumps({k:report[k] for k in ("status","rows","primitive_calls","actual_backward_calls","elapsed_compute_seconds")}),flush=True)
if __name__=="__main__":main()
