#!/usr/bin/env python3
"""Observe AVX2 LeakyReLU NaN propagation with broadcast inputs and seeds."""
from pathlib import Path
import fcntl,hashlib,importlib.util,json,struct
B=Path("/home/qq/heptatorch-cbbf7222-20261208");R=B/"development";OUT=B/"leaky-binary64-broadcast-probe-v1"
def sha(raw):return hashlib.sha256(raw).hexdigest()
def load(path,name):
 spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
def f64(word):return struct.unpack("<d",struct.pack("<Q",word))[0]
def words(t):
 raw=bytes(t.contiguous().untyped_storage());return [f"{w:08x}" for w in struct.unpack("<"+"I"*(len(raw)//4),raw)]
def main():
 OUT.mkdir(exist_ok=False);(OUT/"oracle").mkdir()
 layout=load(R/"tools/current_runtime/opt_in_round_strided/qualify.py","leaky_broadcast_layout")
 mods=layout.dependencies(R);prod=mods["prod"]
 _,checks=prod.observe(R,OUT/"oracle",B/"pytorch-install.json",[])
 assert len(checks)==11 and all(checks.values())
 import torch
 assert torch.get_num_threads()==1 and torch.backends.cpu.get_cpu_capability()=="AVX2"
 slopes=(("positive-qnan",0x7ff8deadbeef1234),("negative-snan",0xfff123456789abcd),("finite-quarter",0x3fd0000000000000))
 inputs=(("qnan",0x7fc00042),("snan",0x7f800042),("positive",0x3f800000))
 seeds=(("qnan",0xffc000ef),("snan",0xff8000ef),("positive-qnan",0x7fc000ef))
 modes=(("contiguous",1,1),("input-broadcast",0,1),("seed-broadcast",1,0),("both-broadcast",0,0))
 rows=[]
 for n in (17,33):
  for mode,xs,gs in modes:
   for slope,alpha in slopes:
    for xf,xw in inputs:
     for gf,gw in seeds:
      xr=struct.pack("<"+"I"*(n if xs else 1),*([xw]*(n if xs else 1)))
      gr=struct.pack("<"+"I"*(n if gs else 1),*([gw]*(n if gs else 1)))
      px=torch.frombuffer(bytearray(xr),dtype=torch.float32).requires_grad_()
      pv=torch.as_strided(px,(n,),(xs,));pv.retain_grad()
      pg0=torch.frombuffer(bytearray(gr),dtype=torch.float32);pg=torch.as_strided(pg0,(n,),(gs,))
      py=torch.nn.functional.leaky_relu(pv,negative_slope=f64(alpha));py.backward(pg)
      rows.append({"n":n,"mode":mode,"input_stride":xs,"seed_stride":gs,"slope":slope,"slope_binary64":f"{alpha:016x}","input_family":xf,"input_word":f"{xw:08x}","seed_family":gf,"seed_word":f"{gw:08x}","output":words(py),"retained_gradient":words(pv.grad),"root_gradient":words(px.grad),"output_strides":list(py.stride()),"gradient_strides":list(pv.grad.stride())})
 assert len(rows)==216
 report={"schema":"heptatorch.leaky-binary64-broadcast-probe.v1","status":"OBSERVED_NOT_NATIVE_QUALIFICATION","native_executed":False,"pytorch_executed":True,"oracle_checks":checks,"cases":216,"torch":torch.__version__,"torch_git":torch.version.git_version,"torch_cpu":torch.backends.cpu.get_cpu_capability(),"torch_threads":torch.get_num_threads(),"script_sha256":sha(Path(__file__).read_bytes()),"rows":rows}
 (OUT/"report.json").write_text(json.dumps(report,indent=2,sort_keys=True)+"\n")
 summary=[]
 for r in rows:
  if r["n"]==17 and r["slope"]=="positive-qnan" and r["input_family"] in ("snan","positive") and r["seed_family"]=="snan":
   summary.append({k:r[k] for k in ("mode","input_family","output","retained_gradient")})
 print(json.dumps({"status":report["status"],"cases":216,"report_sha256":sha((OUT/"report.json").read_bytes()),"examples":summary}),flush=True)
if __name__=="__main__":
 with (B/"oracle.lock").open("a+b") as lock:
  fcntl.flock(lock.fileno(),fcntl.LOCK_EX);main()
