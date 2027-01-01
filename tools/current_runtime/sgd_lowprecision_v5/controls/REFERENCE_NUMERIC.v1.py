#!/usr/bin/env python3
"""Actual fixed-wheel low-precision SGD primitive composition observations."""
import argparse,hashlib,json,os,resource,signal,struct,sys,time,traceback
from pathlib import Path
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def bits(x):return int.from_bytes(struct.pack("<d",x),"little")
ap=argparse.ArgumentParser(allow_abbrev=False)
for k in("site","manifest","output"):ap.add_argument("--"+k,type=Path,required=True)
a=ap.parse_args();resource.setrlimit(resource.RLIMIT_CPU,(90,90));resource.setrlimit(resource.RLIMIT_AS,(2147483648,2147483648));signal.alarm(120);os.nice(max(0,19-os.nice(0)))
start=time.monotonic();cpu=time.process_time();a.output.mkdir(parents=True,exist_ok=False)
manifest_raw=a.manifest.read_bytes();manifest=json.loads(manifest_raw)
def check_site():
    for rel,w in manifest.items():
        p=a.site/rel;s=p.stat()
        assert p.is_file()and not p.is_symlink()and s.st_size==w["bytes"]
        with p.open("rb")as stream:h=hashlib.file_digest(stream,"sha256").hexdigest()
        assert h==w["sha256"]
    return dict(files=len(manifest),bytes=sum(x["bytes"]for x in manifest.values()),manifest=pin(manifest_raw))
report=dict(schema="heptatorch.actual-fixed-Torch.lowprecision-SGD-primitives.v1",status="FAIL",Torch_executed=False,source_VM_executed=False,native_HIA_executed=False,new_declaration_qualification=False,whole_optimizer_contract_qualified=False,rows=[])
try:
    report["site_before"]=check_site()
    for name in("OMP_NUM_THREADS","MKL_NUM_THREADS","OPENBLAS_NUM_THREADS","NUMEXPR_NUM_THREADS","VECLIB_MAXIMUM_THREADS"):os.environ[name]="1"
    os.environ["ATEN_CPU_CAPABILITY"]="avx2"
    sys.path.insert(0,str(a.site))
    import torch
    report["Torch_executed"]=True
    assert torch.__version__=="2.15.0+cpu"and torch.version.git_version=="d0f2af8b66b20da4baa50644c0cd3f887a2eae2e"
    torch.set_num_threads(1);torch.set_num_interop_threads(1)
    capability=torch._C._get_cpu_capability();assert capability=="AVX2"
    report["reference"]=dict(torch=torch.__version__,git=torch.version.git_version,source_target_commit="31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457",same_commit_claimed=False,python=sys.version,executable=sys.executable,capability=capability,threads=torch.get_num_threads(),interop_threads=torch.get_num_interop_threads(),cuda=torch.version.cuda)
    catalogue={5:[0,32768,1,3,1023,1024,15360,48128,13653,31743,64511,31744,64512,31745,65025,32767,32769],6:[0,32768,1,3,127,128,16256,49024,16043,32639,65407,32640,65408,32641,65473,32767,32769]}
    alphas=[0,1<<63,bits(.25),bits(.1),bits(.5),bits(1.),bits(-.25),bits(2.),bits(65504.),bits(65505.),bits(65536.),bits(1e20),0x47efe00000000000,0x47efffffe0000000,0x47efffffe0000001,bits(1e300),0x7ff0000000000000,0xfff0000000000000,0x7ff8000000000001,0xfff0000000000001]
    operations=[(0,0),(0,1),(0,2),(0,3),(1,0),(2,0),(3,0)]
    plan=dict(schema="heptatorch.lowprecision-primitive-predeclared-plan.v1",dtype_catalogue=catalogue,alpha64_bits=alphas,operations=[dict(op=op,flags=flags)for op,flags in operations],lengths=[1,33],input_rule="left catalogue[(index+alpha_index)%17], right catalogue[(3*index+5+alpha_index)%17]; exact uint16 payloads; complete 33 gives 32 vector slots and one scalar tail",expected_cases=2*len(alphas)*len(operations)*2)
    (a.output/"PREDECLARED_PLAN.json").write_bytes(enc(plan))
    def tensor(words,dtype):
        raw=bytearray(struct.pack("<"+"H"*len(words),*words));return torch.frombuffer(raw,dtype=dtype).clone()
    def words(t):return t.contiguous().view(torch.uint16).reshape(-1).tolist()
    for dtype,cat in catalogue.items():
        td=torch.float16 if dtype==5 else torch.bfloat16
        for ai,alpha_bits in enumerate(alphas):
            alpha=struct.unpack("<d",alpha_bits.to_bytes(8,"little"))[0]
            for length in plan["lengths"]:
                left=[cat[(i+ai)%len(cat)]for i in range(length)]
                right=[cat[(3*i+5+ai)%len(cat)]for i in range(length)]
                for op,flags in operations:
                    row=dict(case=len(report["rows"]),dtype=dtype,alpha64_bits=alpha_bits,op=op,flags=flags,length=length,left_bits=left,right_bits=right)
                    x,y=tensor(left,td),tensor(right,td)
                    before=(words(x),words(y),x._version,y._version)
                    try:
                        if op==0:
                            z=-x if flags&1 else x.clone()
                            if flags&2:z=z.add(y,alpha=alpha)
                        elif op==1:z=x.mul_(alpha)
                        elif op==2:z=x.add_(y,alpha=alpha)
                        elif op==3:z=x.add(y,alpha=alpha)
                        else:raise AssertionError("predeclared op")
                        row.update(status="RETURN",result_bits=words(z),result_shape=list(z.shape),result_strides=list(z.stride()),result_version=z._version,after_left=words(x),after_right=words(y),left_version=x._version,right_version=y._version)
                    except Exception as e:
                        row.update(status="ERROR",exception=dict(type=type(e).__name__,message=str(e)),after_left=words(x),after_right=words(y),left_version=x._version,right_version=y._version)
                    row["before_versions"]=list(before[2:]);report["rows"].append(row)
    assert len(report["rows"])==plan["expected_cases"]
    report["site_after"]=check_site();assert report["site_before"]==report["site_after"]
    report["rows_returned"]=sum(r["status"]=="RETURN"for r in report["rows"]);report["rows_exceptions"]=sum(r["status"]=="ERROR"for r in report["rows"])
    report["status"]="PASS_COMPLETE_FIXED_TORCH_PRIMITIVE_OBSERVATIONS_ONLY"
except BaseException as e:report["failure"]=dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc())
finally:
    report["CPU_seconds"]=time.process_time()-cpu;report["wall_seconds"]=time.monotonic()-start;report["limits"]=dict(CPU=90,wall=120,AS=2147483648,nice=19)
    raw=enc(report);(a.output/"REPORT.json").write_bytes(raw)
    print(json.dumps(dict(status=report["status"],report=pin(raw),rows=len(report["rows"]),CPU_seconds=report["CPU_seconds"],wall_seconds=report["wall_seconds"],failure=report.get("failure"))),flush=True)
raise SystemExit(0 if report["status"].startswith("PASS_")else 1)
