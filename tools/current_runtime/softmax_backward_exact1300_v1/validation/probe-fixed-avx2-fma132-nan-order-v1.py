#!/usr/bin/env python3
"""Independent hardware ISA diagnostic only; no HeptaTorch/Torch/reference qualification."""
import hashlib,json,os,shutil,subprocess,sys
from pathlib import Path
O=Path("/home/qq/heptatorch-work/20261210-96be4b2d/softmax-fixed-avx2-fma132-nan-order-v1")
CSOURCE="#include <stdint.h>\n#include <stdio.h>\nextern void probe_fma132(const uint32_t*,const uint32_t*,const uint32_t*,uint32_t*);\nint main(void) {\n const uint32_t w[]={0,0x80000000,1,0x807fffff,0x00800000,0x3f800000,0xbf800000,0x7f800000,0xff800000,0x7fc00123,0xffc00456,0x7f800111,0xff800222,0xffffffff};\n uint32_t a[8],b[8],c[8],o[8];\n for(unsigned i=0;i<14;i++)for(unsigned j=0;j<14;j++)for(unsigned k=0;k<14;k++){\n  for(int lane=0;lane<8;lane++){a[lane]=w[i];b[lane]=w[j];c[lane]=w[k];}\n  probe_fma132(a,b,c,o);\n  for(int lane=1;lane<8;lane++)if(o[lane]!=o[0])return 2;\n  printf(\"%08x %08x %08x %08x\\n\",w[i],w[j],w[k],o[0]);\n }\n return 0;\n}\n"
ASM=".intel_syntax noprefix\n.text\n.globl probe_fma132\n.type probe_fma132,@function\nprobe_fma132:\n vmovups ymm0,[rdi]\n vmovups ymm2,[rsi]\n vmovups ymm1,[rdx]\n vfmadd132ps ymm0,ymm1,ymm2\n vmovups [rcx],ymm0\n vzeroupper\n ret\n.size probe_fma132,.-probe_fma132\n.section .note.GNU-stack,\"\",@progbits\n"
def sha(x):return hashlib.sha256(x).hexdigest()
def write(p,b):
 with p.open("xb")as f:f.write(b)
 return dict(path=str(p),bytes=len(b),sha256=sha(b))
def save(p,x):return write(p,(json.dumps(x,sort_keys=True,indent=2)+"\n").encode())
def main():
 assert sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and "torch"not in sys.modules
 temporary=Path("/home/qq/heptatorch-work/20261210-96be4b2d/vector-fma-instruction-probe-tmp-v1");temporary.mkdir(exist_ok=False)
 O.mkdir(exist_ok=False);write(O/"probe.c",CSOURCE.encode());write(O/"probe.S",ASM.encode())
 compiler=Path(shutil.which("cc")).resolve(strict=True);objdump=Path(shutil.which("objdump")).resolve(strict=True)
 tools={str(p):dict(bytes=p.stat().st_size,sha256=sha(p.read_bytes()))for p in(compiler,objdump)}
 commands=[]
 for label,cmd in[("compile",[str(compiler),"-O0","-mavx2","-mfma","-fno-fast-math","-ffp-contract=off",str(O/"probe.c"),str(O/"probe.S"),"-o",str(O/"probe")]),("disassembly",[str(objdump),"-d","-M","intel",str(O/"probe")]),("instruction-only-execution",[str(O/"probe")])]:
  r=subprocess.run(cmd,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=60,check=False,env={**os.environ,"TMPDIR":str(temporary)});a=write(O/(label+".stdout"),r.stdout);b=write(O/(label+".stderr"),r.stderr)
  commands.append(dict(role=label,command=cmd,exit_code=r.returncode,stdout=a,stderr=b));assert r.returncode==0
 if " avx2 "not in(" "+Path("/proc/cpuinfo").read_text().replace("\n"," ")+" "):raise AssertionError("AVX2 physical CPU")
 observed=[tuple(int(w,16)for w in line.split())for line in(O/"instruction-only-execution.stdout").read_text().splitlines()]
 assert len(observed)==2744 and all(len(row)==4 for row in observed)
 def nan(w):return w&0x7fffffff>0x7f800000
 priorities=[]
 import itertools
 for order in itertools.permutations(range(3)):
  if all(next((row[i]|0x00400000 for i in order if nan(row[i])),row[3])==row[3]for row in observed):priorities.append(order)
 invalid=[r for r in observed if not any(nan(x)for x in r[:3])and nan(r[3])]
 summary=dict(triples=len(observed),uniform_lanes=8,all_nan_priorities=priorities,generated_invalid_words=sorted(set(r[3]for r in invalid)),sample_all_nan=[list(r)for r in observed if all(nan(x)for x in r[:3])][:4])
 result={"status":"PASS_FIXED_AVX2_INSTRUCTION_OPERAND_OBSERVATION_ONLY","tools":tools,"commands":commands,"instruction_results":summary,"HeptaTorch_candidate_executed":False,"Torch_executed":False,"original_reference_modified":False,"new_reference_qualification":False}
 save(O/"report.json",result);print(json.dumps(result,sort_keys=True),flush=True)
if __name__=="__main__":main()
