#!/usr/bin/env python3
"""Prepare actual pinned torch.log_softmax words and real descriptor/storage fixtures."""
import argparse,fcntl,hashlib,importlib.util,json,os,sys
from pathlib import Path
def sha(x):return hashlib.sha256(x).hexdigest()
def load(p,n):
 r=p.read_bytes();s=importlib.util.spec_from_file_location(n,p);m=importlib.util.module_from_spec(s);exec(compile(r,str(p),"exec"),m.__dict__);return m,r
def main():
 p=argparse.ArgumentParser();p.add_argument("--workspace",required=True,type=Path);p.add_argument("--output",required=True,type=Path);a=p.parse_args()
 assert sys.flags.isolated and sys.flags.dont_write_bytecode and not sys.flags.optimize and "torch" not in sys.modules
 assert os.environ.get("ATEN_CPU_CAPABILITY")=="avx2"
 B=a.workspace.resolve();R=B/"HeptaTorch";H=Path(__file__).resolve().parent;O=a.output.resolve();O.mkdir(exist_ok=False)
 fixture,fr=load(H/"fixture.py","fixture")
 regression_raw=(H.parent/"softmax_lastdim_reduction_f32/evidence/model-report.json").read_bytes();regression=json.loads(regression_raw)
 assert regression["source_sha256"]=="4a4b3690548c4d838e5a06f5c18bc4754c21516858ce217931dcd6200fcaf0bf"
 lock=(B/"native-activation-oracle-v1/strict-oracle.lock").open("a");fcntl.flock(lock,fcntl.LOCK_EX)
 custody,cr=load(R/"tests/pinned_reference_custody.py","custody")
 assert sha(cr)=="fa91a644b8743493ed6ed8f29da966494983cf5eed7300faa715ee4e08c7212e"
 anchor=custody.wheel_anchor(R);site=B/"native-activation-oracle-v1/oracle/lib/python3.12/site-packages"
 before=custody._installation_observation(R,site,anchor);assert len(before)==12567
 import torch
 torch.set_num_threads(1);torch.set_num_interop_threads(1)
 assert torch.version.git_version=="d0f2af8b66b20da4baa50644c0cd3f887a2eae2e" and torch.backends.cpu.get_cpu_capability()=="AVX2"
 def tensor(w):return torch.tensor([v if v<0x80000000 else v-0x100000000 for v in w],dtype=torch.int32).view(torch.float32)
 def words(t):return [v&0xffffffff for v in t.contiguous().view(torch.int32).reshape(-1).tolist()]
 inputs=[(f"finite-{r['length']}","finite_regression",r["input_words"]) for r in regression["softmax_math_regressions"]];assert len(inputs)==15
 for n in (1,3,7,8,9,15,16,17,32,33):
  patterns={"positive-zero":[0]*n,"negative-zero":[0x80000000]*n,"negative-inf-with-zero":[0]+[0xff800000]*(n-1),"positive-inf-front":[0x7f800000]+[0]*(n-1),"all-negative-inf":[0xff800000]*n,"all-positive-inf":[0x7f800000]*n,"quiet-nan-front":[0x7fc12345]+[0]*(n-1),"negative-nan-last":[0]*(n-1)+[0xffc54321],"signaling-nan-front":[0x7f812345]+[0]*(n-1)}
  mixed=[0]*n
  for pos,w in ((0,0x7fc00001),(1,0x7fc12345),(2,0xffc54321),(4,0x7f812345),(n-1,0xff854321)):
   if pos<n:mixed[pos]=w
  patterns["mixed-nan-lanes"]=mixed
  inputs.extend((f"{name}-{n}","actual_logsoftmax_boundary",value) for name,value in patterns.items())
 rows=[];digest=hashlib.sha256();total=0
 with (O/"requests.frames.bin").open("xb") as f:
  for name,kind,values in inputs:
   n=len(values)
   for mode in (0,1,2):
    state,frame,matrix=fixture.build(values,mode)
    reference=words(torch.log_softmax(tensor(matrix).reshape(3,n),dim=1))
    expected=[fixture.SENTINEL]*(3*n);expected[n:2*n]=reference[n:2*n]
    rows.append(dict(name=f"{name}-mode{mode}",kind=kind,length=n,mode=mode,group=1,input_words=values,matrix_words=matrix,expected_words=expected,torch_logsoftmax_row_words=reference[n:2*n],fixture_sha256=sha(state),request_frame_sha256=sha(frame),frame_offset=total,frame_bytes=len(frame)))
    f.write(frame);digest.update(frame);total+=len(frame)
 after=custody._installation_observation(R,site,anchor);assert before==after
 report=dict(status="PREPARED_ACTUAL_PINNED_TORCH_LOGSOFTMAX_FIXTURES",reference_kind="actual torch.log_softmax on 3-by-N Float32 tensor, dim=1",torch_version=torch.__version__,torch_git_version=torch.version.git_version,torch_cpu_capability=torch.backends.cpu.get_cpu_capability(),installed_members_checked_before_and_after=len(before),installation_unchanged=True,fixture_source_sha256=sha(fr),script_sha256=sha(Path(__file__).read_bytes()),frozen_regression_report_sha256=sha(regression_raw),requests_sha256=digest.hexdigest(),requests_bytes=total,cases=rows,case_count=len(rows),input_patterns=len(inputs),finite_regression_cases=sum(r["kind"]=="finite_regression" for r in rows),HIA_executed=False,native_executed=False,full_pytorch_rewrite_complete=False)
 (O/"report.json").write_text(json.dumps(report,sort_keys=True,indent=2)+"\n")
 print(json.dumps({k:report[k] for k in ("status","case_count","input_patterns","finite_regression_cases","requests_bytes","requests_sha256")},sort_keys=True),flush=True)
if __name__=="__main__":main()
