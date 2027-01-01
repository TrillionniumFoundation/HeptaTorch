#!/usr/bin/env python3
"""Observe all 28 predeclared SGD cases in the actual fixed PyTorch site.
This independently executes Torch; it does not execute HIA or grant qualification.
"""
import argparse, hashlib, json, os, platform, resource, signal, struct, sys, time, traceback, warnings
from pathlib import Path
CASE_PIN=(37254,"5128ca6a166dca9287937e4af118f564516bf8caf53e608a11490e1303330aa7")
MANIFEST_PIN=(3516644,"2e3f6c9667bc01773b0ab337d0cbc02fbd0f52e698eebc6d65d60209c665c2da")
INSTALL_PIN=(102286,"c9e0f6e6f3d55ac087962912dd85f8441b5cdbf039e2aeb399a6d8d8eeb42a3e")
LOCK_PIN=(5018,"ca2e54ce65083bbe0ab3d47b6878971271765ab35a9dd70725fa345fceed3944")
METADATA="8bbf94c86c3be6cf586385861d476b78cb66d19b67fef49ece4f7d68ca428cc3"
VERSION="2.15.0+cpu"
BUILD="d0f2af8b66b20da4baa50644c0cd3f887a2eae2e"
def need(ok,label):
    if not ok:raise AssertionError(label)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(d):return (json.dumps(d,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def fixed(p,w):
    b=p.read_bytes();need((len(b),hashlib.sha256(b).hexdigest())==w,"fixed whole "+str(p));return b
def physical(p):
    s=p.stat();return dict(device=s.st_dev,inode=s.st_ino,size=s.st_size,mtime_ns=s.st_mtime_ns,ctime_ns=s.st_ctime_ns)
def save(p,d):
    b=enc(d)
    with p.open("xb") as f:f.write(b);f.flush();os.fsync(f.fileno())
    need(p.read_bytes()==b,"whole result readback");return pin(b)
def alarm(signum,frame):raise TimeoutError("original reference wall budget")
def snapshot(t,dtype):
    v=t.detach().reshape(-1).tolist()
    bits=[int.from_bytes(struct.pack("<f" if dtype==0 else "<d",x),"little") for x in v]
    return dict(shape=list(t.shape),strides=list(t.stride()),rank=t.dim(),numel=t.numel(),
        dtype=str(t.dtype),dtype_code=dtype,device=str(t.device),element_size=t.element_size(),
        storage_offset=t.storage_offset(),storage_nbytes=t.untyped_storage().nbytes(),
        complete_storage_hex=bytes(t.untyped_storage()).hex(),logical_values=v,logical_bits=bits,
        is_contiguous=t.is_contiguous(),requires_grad=t.requires_grad,is_leaf=t.is_leaf,
        version=t._version,grad_fn=None if t.grad_fn is None else type(t.grad_fn).__name__)
def create(spec,role):
    dtype={0:torch.float32,4:torch.float64}[spec["dtype"]]
    strides=spec["parameter_strides" if role=="parameter" else "gradient_strides"]
    vals=spec["logical_parameter_values" if role=="parameter" else "logical_gradient_values"]
    t=torch.empty_strided(tuple(spec["shape"]),tuple(strides),dtype=dtype,device="cpu")
    if vals:
        count=t.untyped_storage().nbytes()//t.element_size()
        t.as_strided((count,),(1,),0).fill_(-8)
        t.copy_(torch.tensor(vals,dtype=dtype).reshape(tuple(spec["shape"])))
    if role=="parameter":t.requires_grad_(True)
    need(list(t.stride())==strides and list(t.shape)==spec["shape"],"exact source fixture geometry")
    return t
def observe_case(spec):
    rows=[];dtype=spec["dtype"]
    def one(label,cfg,continued=None,undefined=False):
        p=create(spec,"parameter");g=create(spec,"gradient")
        initial=dict(parameter=snapshot(p,dtype),gradient=snapshot(g,dtype))
        if not undefined:p.grad=g
        opt=torch.optim.SGD([p],lr=cfg[0],momentum=cfg[1],dampening=cfg[2],
            weight_decay=cfg[3],nesterov=bool(cfg[4]),maximize=bool(cfg[5]),
            foreach=False,differentiable=False,fused=False)
        row=dict(label=label,config=list(cfg),before=initial,gradient_is_none=undefined,
            grad_assignment_preserves_identity=(p.grad is g) if not undefined else p.grad is None,
            parameter_object_identity_retained=opt.param_groups[0]["params"][0] is p)
        ret=opt.step();buf=opt.state[p].get("momentum_buffer") if p in opt.state else None
        row["after"]=dict(parameter=snapshot(p,dtype),gradient=snapshot(g,dtype),buffer=None if buf is None else snapshot(buf,dtype))
        row["step_return_is_none"]=ret is None
        row["gradient_object_identity_retained"]=(p.grad is g) if not undefined else p.grad is None
        row["buffer_is_parameter"]=buf is p;row["buffer_is_gradient"]=buf is g
        row["parameter_version_delta"]=p._version-initial["parameter"]["version"]
        row["gradient_version_delta"]=g._version-initial["gradient"]["version"]
        rows.append(row)
        if continued is not None:
            need(buf is not None,"actual first momentum buffer")
            before=dict(parameter=snapshot(p,dtype),gradient=snapshot(g,dtype),buffer=snapshot(buf,dtype))
            for key,value in zip(("lr","momentum","dampening","weight_decay","nesterov","maximize"),continued):
                opt.param_groups[0][key]=bool(value) if key in ("nesterov","maximize") else value
            ret2=opt.step();newbuf=opt.state[p]["momentum_buffer"]
            rows.append(dict(label="momentum-continued-dampening",config=list(continued),before=before,
                after=dict(parameter=snapshot(p,dtype),gradient=snapshot(g,dtype),buffer=snapshot(newbuf,dtype)),
                step_return_is_none=ret2 is None,buffer_object_identity_retained=newbuf is buf,
                gradient_object_identity_retained=p.grad is g,
                parameter_version_delta=p._version-before["parameter"]["version"],
                gradient_version_delta=g._version-before["gradient"]["version"],
                buffer_version_delta=newbuf._version-before["buffer"]["version"]))
    one("undefined-gradient-no-op",(.25,0,0,0,0,0),undefined=True)
    one("candidate-version4-plain",(.25,0,0,0,0,0))
    one("momentum-first",(.25,.5,0,0,0,0),continued=(.25,.5,.25,0,0,0))
    one("nesterov-first",(.25,.5,0,0,1,0))
    one("decay-maximize-first",(.25,.5,0,.125,0,1))
    errors=[]
    for label,kwargs in (("negative-learning-rate",dict(lr=-.25)),("invalid-nesterov",dict(lr=.25,nesterov=True,momentum=0))):
        p=create(spec,"parameter");before=snapshot(p,dtype);failure=None
        try:torch.optim.SGD([p],foreach=False,fused=False,**kwargs)
        except Exception as e:failure=dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc())
        need(failure is not None,"actual predeclared PyTorch configuration refusal")
        after=snapshot(p,dtype);need(before==after,"configuration refusal preserves complete parameter")
        errors.append(dict(label=label,kwargs=kwargs,exception=failure,before=before,after=after))
    need(len(rows)==6 and len(errors)==2,"complete reference scenario population")
    return dict(case=spec["case"],exact_source_fixture_spec=spec,scenarios=rows,configuration_errors=errors,
        wire_only_refusals_not_equated_to_python=["invalid-maximize","reserved-word","misaligned-payload","truncated-payload","unknown-version"],
        source_public92_model_not_executed=True,status="PASS_ACTUAL_TORCH_OBSERVATIONS_ONLY")
def main():
    ap=argparse.ArgumentParser(allow_abbrev=False)
    for k in ("cases","installed-root","output"):ap.add_argument("--"+k,type=Path,required=True)
    a=ap.parse_args();a.output.mkdir(parents=True,exist_ok=False)
    resource.setrlimit(resource.RLIMIT_CPU,(60,60));resource.setrlimit(resource.RLIMIT_AS,(4294967296,4294967296))
    os.nice(max(0,19-os.nice(0)));signal.signal(signal.SIGALRM,alarm);signal.alarm(90)
    for k in ("OMP_NUM_THREADS","MKL_NUM_THREADS","OPENBLAS_NUM_THREADS","NUMEXPR_NUM_THREADS"):os.environ[k]="1"
    start=time.monotonic();cpu=time.process_time()
    report=dict(schema="heptatorch.pinned-torch.rankn-public-sgd28-reference.v1",status="FAIL",cases=[],
        HIA_executed=False,native_HIA_executed=False,aggregate_cgroup_enforced=False,
        full_rewrite_complete=False,new_declaration_qualification=False,
        system_dynamic_library_closure_claimed=False,dependency_wheels_pinned_before_installation=False,
        limits=dict(CPU_seconds=60,alarm_seconds=90,outer_seconds=110,AS_bytes=4294967296,nice=19,threads=1))
    try:
        casesraw=fixed(a.cases,CASE_PIN);spec=json.loads(casesraw);need(len(spec["cases"])==28,"all fixed 28 cases")
        mb=fixed(a.installed_root/"INSTALLED_SITE_MANIFEST.json",MANIFEST_PIN);manifest=json.loads(mb)
        install=fixed(a.installed_root/"PIP_INSTALL_REPORT.json",INSTALL_PIN)
        lock=fixed(a.installed_root/"pytorch-oracle-lock.json",LOCK_PIN)
        site=a.installed_root/"site";expected=manifest["all_files"];actual={}
        need(len(expected)==15548 and manifest["file_bytes"]==795766615,"original installed site population")
        for name,pn in expected.items():
            pp=Path(name);need(not pp.is_absolute() and ".." not in pp.parts,"safe site member")
            p=site/pp;need(p.is_file() and not p.is_symlink(),"ordinary site member")
            before=physical(p);body=p.read_bytes();after=physical(p)
            need(before==after and pin(body)==pn,"whole site physical and byte identity "+name)
            actual[name]=pn
        found={p.relative_to(site).as_posix() for p in site.rglob("*") if p.is_file()}
        need(found==set(expected),"complete installed file census")
        report["installed_environment_binding"]=dict(manifest=pin(mb),pip_install_report=pin(install),
            original_torch_lock=pin(lock),complete_case_spec=pin(casesraw),
            file_count=len(actual),file_bytes=sum(x["bytes"] for x in actual.values()),
            all_files_whole_read_before_import=True,torch_wheel_pinned_before_installation=True,
            dependencies_recorded_after_installation=True,system_dynamic_libraries_verified=False)
        save(a.output/"ACTUAL_SITE_BINDING.json",report["installed_environment_binding"])
        sys.path.insert(0,str(site))
        global torch
        import torch
        torch.set_num_threads(1);torch.set_num_interop_threads(1)
        need(torch.__version__==VERSION and torch.version.git_version==BUILD,"exact torch version/build")
        need(torch.version.cuda is None and torch.version.hip is None and getattr(torch.version,"xpu",None) is None,"CPU wheel")
        need(Path(torch.__file__).resolve().is_relative_to(site.resolve()),"fixed import site")
        metadata=(site/("torch-"+VERSION+".dist-info")/"METADATA").read_bytes()
        need(hashlib.sha256(metadata).hexdigest()==METADATA,"whole installed torch metadata")
        need(sys.version_info[:2]==(3,12) and platform.system()=="Linux" and platform.machine()=="x86_64","fixed platform")
        report["environment"]=dict(python=sys.version,executable=sys.executable,python_executable=pin(Path(sys.executable).read_bytes()),
            torch_version=torch.__version__,torch_build=torch.version.git_version,torch_file=torch.__file__,
            metadata=pin(metadata),torch_config=torch.__config__.show(),platform=platform.platform(),
            threads=torch.get_num_threads(),interop_threads=torch.get_num_interop_threads())
        for i,c in enumerate(spec["cases"]):
            need(c["case"]==i,"ordered fixed complete cases")
            t=time.monotonic()
            with warnings.catch_warnings(record=True) as ww:
                warnings.simplefilter("always");row=observe_case(c)
                row["warnings"]=[dict(category=w.category.__name__,message=str(w.message),filename=w.filename,lineno=w.lineno) for w in ww]
            row["elapsed_seconds"]=time.monotonic()-t
            fp=save(a.output/("case-%02d.json"%i),row);report["cases"].append(dict(case=i,report=fp,status=row["status"]))
            print(json.dumps(dict(case=i,status=row["status"],report=fp),sort_keys=True),flush=True)
        need(fixed(a.installed_root/"INSTALLED_SITE_MANIFEST.json",MANIFEST_PIN)==mb,"manifest remains exact")
        report["status"]="PASS_ALL_28_ACTUAL_FIXED_TORCH_CASES_ONLY"
    except BaseException as e:
        report["failure"]=dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc())
    finally:
        signal.alarm(0);report["elapsed_seconds"]=time.monotonic()-start;report["cpu_seconds"]=time.process_time()-cpu
        report["maximum_rss_KiB"]=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
        report["program"]=pin(Path(__file__).read_bytes())
        report["resource_observed"]=dict(CPU=list(resource.getrlimit(resource.RLIMIT_CPU)),AS=list(resource.getrlimit(resource.RLIMIT_AS)),nice=os.nice(0))
        fp=save(a.output/"REPORT.json",report);print(json.dumps(dict(status=report["status"],report=fp,failure=report.get("failure")),sort_keys=True),flush=True)
    return 0 if report["status"].startswith("PASS_") else 1
if __name__=="__main__":raise SystemExit(main())
