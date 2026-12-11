#!/usr/bin/env python3
"""Observe the fixed library's actual SLEEF vector-log entry points."""
import argparse,ctypes,fcntl,hashlib,importlib.util,json,os,struct,subprocess,sys,time
from pathlib import Path
def sha(b):return hashlib.sha256(b).hexdigest()
def dump(p,x):p.write_text(json.dumps(x,sort_keys=True,indent=2)+"\n")
def load(p,n):
 raw=p.read_bytes();s=importlib.util.spec_from_file_location(n,p);m=importlib.util.module_from_spec(s);exec(compile(raw,str(p),"exec"),m.__dict__);return m,raw
SHIM='''#include <immintrin.h>
#include <stdint.h>
typedef __m256 (*vector_operation)(__m256);
void observe_log(const float *input, float *output, uint64_t count, vector_operation operation) {
  for (uint64_t i = 0; i < count; i += 8)
    _mm256_storeu_ps(output + i, operation(_mm256_loadu_ps(input + i)));
}
'''
def main():
 a=argparse.ArgumentParser()
 for name in ("workspace","input-reference","output"):a.add_argument("--"+name,type=Path,required=True)
 args=a.parse_args()
 assert sys.flags.isolated and sys.flags.dont_write_bytecode and not sys.flags.optimize and "torch" not in sys.modules
 assert os.environ.get("ATEN_CPU_CAPABILITY")=="avx2"
 B=args.workspace.resolve();R=B/"HeptaTorch";O=args.output.resolve();O.mkdir(exist_ok=False)
 original_raw=args.input_reference.read_bytes();original=json.loads(original_raw)
 assert original["status"]=="PREPARED_ACTUAL_PINNED_TORCH_LOG_POSITIVE_WORDS"
 words=original["input_words"];assert len(words)==5504 and len(words)%8==0 and all(0x3f800000<=w<0x7f800000 for w in words)
 frames=(args.input_reference.parent/"requests.frames.bin").read_bytes();assert sha(frames)==original["requests_sha256"]
 lock=(B/"native-activation-oracle-v1/strict-oracle.lock").open("a");fcntl.flock(lock,fcntl.LOCK_EX)
 custody,cr=load(R/"tests/pinned_reference_custody.py","sleef_fixed_custody")
 assert sha(cr)=="fa91a644b8743493ed6ed8f29da966494983cf5eed7300faa715ee4e08c7212e"
 anchor=custody.wheel_anchor(R);site=B/"native-activation-oracle-v1/oracle/lib/python3.12/site-packages"
 before=custody._installation_observation(R,site,anchor);assert len(before)==12567
 import torch
 torch.set_num_threads(1);torch.set_num_interop_threads(1)
 assert torch.version.git_version=="d0f2af8b66b20da4baa50644c0cd3f887a2eae2e" and torch.backends.cpu.get_cpu_capability()=="AVX2"
 library=site/"torch/lib/libtorch_cpu.so";library_sha=sha(library.read_bytes())
 assert library_sha=="afe839bc112b41f97b82776675a0fc44425f7d755c58db700fe75efee0a36170"
 (O/"shim.c").write_text(SHIM)
 argv=["/usr/bin/cc","-O2","-Wall","-Wextra","-Werror","-shared","-fPIC","-mavx2","-mfma","-fno-fast-math","-ffp-contract=off",str(O/"shim.c"),"-o",str(O/"shim.so")]
 compiler_sha=sha(Path("/usr/bin/cc").resolve().read_bytes())
 start=time.monotonic();result=subprocess.run(argv,capture_output=True,timeout=120)
 (O/"compile.stdout").write_bytes(result.stdout);(O/"compile.stderr").write_bytes(result.stderr)
 dump(O/"compile.json",dict(argv=argv,compiler_sha256=compiler_sha,exit_code=result.returncode,stdout_EOF=True,stderr_EOF=True,stdout_bytes=len(result.stdout),stderr_bytes=len(result.stderr),stdout_sha256=sha(result.stdout),stderr_sha256=sha(result.stderr),seconds=time.monotonic()-start))
 assert result.returncode==0 and not result.stderr
 lib=ctypes.CDLL(str(library));shim=ctypes.CDLL(str(O/"shim.so"))
 shim.observe_log.argtypes=[ctypes.c_void_p,ctypes.c_void_p,ctypes.c_uint64,ctypes.c_void_p];shim.observe_log.restype=None
 inp=(ctypes.c_uint32*len(words))(*words);outputs={}
 for name in ("Sleef_logf8_u10","Sleef_logf8_u10avx2"):
  out=(ctypes.c_uint32*len(words))();operation=ctypes.cast(getattr(lib,name),ctypes.c_void_p)
  shim.observe_log(inp,out,len(words),operation)
  values=list(out);assert all(w<0x7f800000 for w in values)
  (O/(name+".words.bin")).write_bytes(bytes(out));outputs[name]=values
 expected=outputs["Sleef_logf8_u10"];assert expected==outputs["Sleef_logf8_u10avx2"],"dispatcher differs from fixed AVX2 entry"
 (O/"requests.frames.bin").write_bytes(frames)
 after=custody._installation_observation(R,site,anchor);assert before==after and sha(library.read_bytes())==library_sha
 assert args.input_reference.read_bytes()==original_raw
 report=dict(status="PREPARED_ACTUAL_PINNED_SLEEF_LOG_POSITIVE_WORDS",source_kind="Direct fixed libtorch_cpu.so Sleef_logf8_u10 vector calls through ABI-only C transport",torch_version=torch.__version__,torch_git_version=torch.version.git_version,cpu_capability=torch.backends.cpu.get_cpu_capability(),mkl_available=torch.backends.mkl.is_available(),installed_members_checked_before_and_after=len(before),installation_unchanged=True,input_words=words,expected_words=expected,cases=len(words),unique_inputs=original["unique_inputs"],requests_sha256=sha(frames),requests_bytes=len(frames),library_sha256=library_sha,generic_and_avx2_words_identical=True,symbols=list(outputs),public_torch_log_different_words=sum(x!=y for x,y in zip(expected,original["expected_words"])),original_public_torch_log_report_sha256=sha(original_raw),script_sha256=sha(Path(__file__).read_bytes()),shim_source_sha256=sha(SHIM.encode()),shim_sha256=sha((O/"shim.so").read_bytes()),HIA_executed=False,full_pytorch_rewrite_complete=False)
 dump(O/"report.json",report);print(json.dumps({k:report[k] for k in ("status","cases","mkl_available","generic_and_avx2_words_identical","public_torch_log_different_words","library_sha256")},sort_keys=True),flush=True)
if __name__=="__main__":main()
