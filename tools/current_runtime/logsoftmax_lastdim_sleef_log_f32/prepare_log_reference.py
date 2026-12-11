#!/usr/bin/env python3
"""Observe fixed actual torch.log words for the positive-normal SLEEF helper."""
import argparse,fcntl,hashlib,importlib.util,json,os,struct,sys
from pathlib import Path
def sha(raw):return hashlib.sha256(raw).hexdigest()
def load(path,name):
 raw=path.read_bytes();s=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(s);exec(compile(raw,str(path),"exec"),m.__dict__);return m,raw
def main():
 a=argparse.ArgumentParser();a.add_argument("--workspace",required=True,type=Path);a.add_argument("--output",required=True,type=Path);p=a.parse_args()
 assert sys.flags.isolated and sys.flags.dont_write_bytecode and not sys.flags.optimize and "torch" not in sys.modules
 assert os.environ.get("ATEN_CPU_CAPABILITY")=="avx2"
 B=p.workspace.resolve();R=B/"HeptaTorch";O=p.output.resolve();O.mkdir(exist_ok=False)
 words=[];seen=set()
 def add(w):
  assert 0x3f800000<=w<0x7f800000
  if w not in seen:words.append(w);seen.add(w)
 for n in range(1,258):add(struct.unpack("<I",struct.pack("<f",n))[0])
 for exponent in range(127,255):
  center=(exponent<<23)|0x400000
  for delta in (-2,-1,0,1,2):add(center+delta)
  for mantissa in (0,1,0x7ffffe,0x7fffff):add((exponent<<23)|mantissa)
 state=0x17061211
 for _ in range(4096):
  state=(1664525*state+1013904223)&0xffffffff
  add(((127+((state>>24)&127))<<23)|(state&0x7fffff))
 unique=len(words)
 while len(words)%32:words.append(0x3f800000)
 lock=(B/"native-activation-oracle-v1/strict-oracle.lock").open("a");fcntl.flock(lock,fcntl.LOCK_EX)
 custody,raw=load(R/"tests/pinned_reference_custody.py","fixed_custody")
 assert sha(raw)=="fa91a644b8743493ed6ed8f29da966494983cf5eed7300faa715ee4e08c7212e"
 anchor=custody.wheel_anchor(R);site=B/"native-activation-oracle-v1/oracle/lib/python3.12/site-packages"
 before=custody._installation_observation(R,site,anchor);assert len(before)==12567
 import torch
 torch.set_num_threads(1);torch.set_num_interop_threads(1)
 assert torch.version.git_version=="d0f2af8b66b20da4baa50644c0cd3f887a2eae2e" and torch.backends.cpu.get_cpu_capability()=="AVX2"
 x=torch.tensor(words,dtype=torch.int32).view(torch.float32)
 y=torch.log(x);expected=[v&0xffffffff for v in y.view(torch.int32).tolist()]
 assert torch.isfinite(y).all().item() and len(expected)==len(words)
 frames=b"".join(b"HTOWNR01"+struct.pack("<Q",4)+struct.pack("<I",w) for w in words)
 (O/"requests.frames.bin").write_bytes(frames)
 after=custody._installation_observation(R,site,anchor);assert before==after
 report=dict(status="PREPARED_ACTUAL_PINNED_TORCH_LOG_POSITIVE_WORDS",source_kind="actual torch.log on one contiguous Float32 tensor whose length is a multiple of32",torch_version=torch.__version__,torch_git_version=torch.version.git_version,cpu_capability=torch.backends.cpu.get_cpu_capability(),installed_members_checked_before_and_after=len(before),installation_unchanged=True,input_words=words,expected_words=expected,cases=len(words),unique_inputs=unique,requests_sha256=sha(frames),requests_bytes=len(frames),script_sha256=sha(Path(__file__).read_bytes()),native_executed=False,full_pytorch_rewrite_complete=False)
 (O/"report.json").write_text(json.dumps(report,sort_keys=True,indent=2)+"\n")
 print(json.dumps({k:report[k] for k in ("status","cases","unique_inputs","requests_sha256","requests_bytes")},sort_keys=True),flush=True)
if __name__=="__main__":main()
