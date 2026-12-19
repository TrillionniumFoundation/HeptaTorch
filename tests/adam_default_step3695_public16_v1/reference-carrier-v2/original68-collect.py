#!/usr/bin/env python3
"""Run unchanged eleven predicates, then independently preregistered Adam lerp controls."""
import sys
AUDIT={"process_attempts":0}
def audit(event,args):
    if event in ("subprocess.Popen","os.system","os.fork","os.forkpty","os.posix_spawn","os.posix_spawnp") or event.startswith(("os.exec","os.spawn")):
        AUDIT["process_attempts"]+=1
        raise RuntimeError("reference collector cannot launch a process: "+event)
sys.addaudithook(audit)
import argparse,hashlib,importlib.util,json,os,struct,traceback
from pathlib import Path
HERE=Path(__file__).resolve().parent
PACKAGE=Path("/data/heptatorch-fixed215-r33-gh-transport-v4/fixed_torch_ci_v2")
def pin(raw):return {"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest()}
def need(value,message):
    if not value:raise ValueError(message)
def f32(x):return struct.unpack("<f",struct.pack("<f",x))[0]
def frombits(x):return struct.unpack("<f",struct.pack("<I",x))[0]
def main():
    ap=argparse.ArgumentParser(allow_abbrev=False)
    ap.add_argument("--environment",type=Path,required=True)
    ap.add_argument("--environment-sha256",required=True)
    ap.add_argument("--output",type=Path,required=True)
    a=ap.parse_args()
    original=PACKAGE/"observe.py"
    need(pin(original.read_bytes())=={"bytes":7112,"sha256":"c16cdfffe3ac83bfc3bdc481b87d6af306f52044258b8ce99002e41efb648ddd"},"complete original observer")
    spec=importlib.util.spec_from_file_location("amsgrad_unchanged_original_eleven",original)
    O=importlib.util.module_from_spec(spec);spec.loader.exec_module(O)
    # The unchanged original parser accepts precisely these same three options.
    # Real sys.orig_argv, sys.argv, executable, flags and physical module paths
    # are never replaced. Its actual report correctly identifies this worker.
    need(O.main()==0,"actual unchanged eleven predicates")
    import torch
    T=O.common
    provenance_raw=T.read(a.output/"report.json");provenance=json.loads(provenance_raw)
    source_raw=T.read(HERE/"source-index.json");source=json.loads(source_raw)
    input_rows={}
    for name,want in source["files"].items():
        p=HERE/name;T.read(p,want);input_rows[str(p)]=T.identity(p)
    input_rows[str(HERE/"source-index.json")]=T.identity(HERE/"source-index.json")
    raw=T.read(HERE/"cases.json");specs=json.loads(raw)
    before_rng=torch.get_rng_state().clone()
    report={"schema":"heptatorch.owned-adam-lerp3424.actual-fixed-reference.v1","status":"FAIL",
       "original_eleven_report":pin(provenance_raw),"source_manifest":pin(source_raw),"case_source":pin(raw),
       "actual_process":provenance["actual_process"],"native_executed":False,
       "full_pytorch_rewrite_complete":False,"rows":[]}
    def snapshot(t):
        if t is None:return None
        return {"shape":list(t.shape),"strides":list(t.stride()),"dtype":str(t.dtype),
           "requires_grad":bool(t.requires_grad),"is_leaf":bool(t.is_leaf),
           "version":int(t._version),"storage_offset":int(t.storage_offset()),
           "storage_bytes":int(t.untyped_storage().nbytes()),
           "bits":[int(x)&0xffffffff for x in t.detach().contiguous().reshape(-1).view(torch.int32).tolist()]}
    try:
        for case in specs["cases"]:
            initial=torch.tensor(case["initial"],dtype=torch.float32).reshape(case["base_shape"])
            if case["transpose"]:initial=initial.transpose(0,1)
            p=torch.nn.Parameter(initial)
            options=dict(case["options"]);options["betas"]=tuple(options["betas"])
            if case["scalar_mode"]=="wire_f32":
                for name in ("lr","eps","weight_decay"):options[name]=f32(options[name])
                options["betas"]=tuple(f32(x) for x in options["betas"])
            opt=getattr(torch.optim,case["algorithm"])([p],foreach=False,fused=False,capturable=False,differentiable=False,**options)
            row={"name":case["name"],"spec":case,"actual_options":options,"cycles":[]}
            for index,gradient in enumerate(case["gradients"]):
                mutations=[]
                for change in case.get("mutations",[]):
                    if change["before_step"]==index:
                        target=opt.state[p][change["state"]]
                        with torch.no_grad():target.add_(frombits(change["add_bits"]))
                        mutations.append({"spec":change,"after":snapshot(target)})
                if gradient is None:p.grad=None
                else:
                    values=[frombits(x) for x in gradient["bits"]] if isinstance(gradient,dict) else gradient
                    p.grad=None
                    seed=torch.tensor(values,dtype=torch.float32).reshape(p.shape)
                    torch.autograd.backward(p,grad_tensors=seed)
                opt.step()
                state=opt.state.get(p,{})
                row["cycles"].append({"index":index,"gradient_is_None":gradient is None,"observed_gradient":snapshot(p.grad),"parameter":snapshot(p),
                    "state":{name:snapshot(state[name]) for name in ("step","exp_avg","exp_avg_sq","max_exp_avg_sq") if name in state},
                    "mutations":mutations})
            report["rows"].append(row)
        pattern=[(0,0x80000000),(0x80000000,0),(0x7fc00001,0),(0,0x7fc00002),
                 (0x7fc00001,0x7fc00002),(0x7f800001,0x3f800000),(0x3f800000,0x7f800001),
                 (0x7f800000,0xff800000),(0xff800000,0x7f800000)]
        probes=[]
        def tensor_bits(bits):
            signed=[x if x<0x80000000 else x-(1<<32) for x in bits]
            return torch.tensor(signed,dtype=torch.int32).view(torch.float32)
        for size in (1,2,7,8,15,16,17,31,32,33):
            ab=[pattern[i%len(pattern)] for i in range(size)]
            left=tensor_bits([x for x,y in ab]);right=tensor_bits([y for x,y in ab]);out=torch.empty_like(left)
            torch.maximum(left,right,out=out)
            probes.append({"size":size,"left_bits":[x for x,y in ab],"right_bits":[y for x,y in ab],
                           "output_bits":snapshot(out)["bits"],"out_version":int(out._version)})
        report["maximum_semantics"]=probes
        need(torch.equal(before_rng,torch.get_rng_state()),"reference does not alter RNG")
        need(AUDIT==O.AUDIT=={"process_attempts":0},"no original or extended worker process creation")
        need(list(sys.orig_argv)==provenance["actual_process"]["argv"] and os.getpid()==provenance["actual_process"]["pid"],"actual same original process")
        need(torch.backends.cpu.get_cpu_capability()=="AVX2" and torch.get_num_threads()==1,"original CPU settings")
        T.unchanged(input_rows);T.unchanged(provenance["inputs"])
        report.update(status="OBSERVED_FIXED_TORCH_ADAM_LERP_TRACES",cases=len(report["rows"]),
            snapshots=sum(len(row["cycles"]) for row in report["rows"]),audit=AUDIT,original_audit=O.AUDIT,
            rng_unchanged=True,inputs_unchanged=True,inputs=input_rows,
            runtime_profile={"torch_version":str(torch.__version__),"torch_build_config":torch.__config__.show(),
                             "cpu_capability":torch.backends.cpu.get_cpu_capability(),"threads":torch.get_num_threads()})
    except BaseException:report["error"]=traceback.format_exc()
    T.save(a.output/"amsgrad-report.json",report)
    print(json.dumps({k:report.get(k) for k in ("status","cases","snapshots","error")}),flush=True)
    return int(report["status"]!="OBSERVED_FIXED_TORCH_ADAM_LERP_TRACES")
if __name__=="__main__":raise SystemExit(main())
