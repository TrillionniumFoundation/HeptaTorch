"""Observe grouped and duplicate typed SGD directly with the fixed official CPU Torch."""
import argparse,gc,hashlib,importlib.util,json,os,struct,sys,time,warnings
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
CUSTODY_SHA="1709f322b35d4a55dd06c0a7345ebfe5691a659b1bc00528d4ddedaab1009d49"
def load(path,name):
    spec=importlib.util.spec_from_file_location(name,path)
    mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod);return mod
def save(path,obj):
    with path.open("x") as f:json.dump(obj,f,sort_keys=True,indent=2,allow_nan=False);f.write("\n")
def image(t):
    return dict(raw16=bytes(t.detach().contiguous().untyped_storage()).hex(),version=t._version,
        shape=list(t.shape),strides=list(t.stride()),offset=t.storage_offset(),numel=t.numel(),
        storage_bytes=t.untyped_storage().nbytes(),requires_grad=t.requires_grad,
        is_leaf=t.is_leaf,is_view=t._is_view(),has_base=t._base is not None)
def observe(torch,code,count,rank):
    dtype={5:torch.float16,6:torch.bfloat16}[code];shape=[count]+[1]*(rank-1)
    pa,pb,pn=[torch.nn.Parameter(torch.ones(shape,dtype=dtype)) for _ in range(3)]
    huge=struct.unpack("<f",struct.pack("<I",0x7f7fffff))[0]
    with warnings.catch_warnings(record=True) as seen:
        warnings.simplefilter("always")
        opt=torch.optim.SGD([dict(params=[pa,pa],weight_decay=1.),dict(params=[pn],weight_decay=huge)],
            lr=.25,momentum=1.,dampening=0.,weight_decay=0.,nesterov=False,maximize=False,
            foreach=False,fused=False,differentiable=False)
    warnings_seen=[dict(category=type(x.message).__name__,message=str(x.message)) for x in seen]
    events=[];gradients=[];kept=None
    def capture(label):
        return dict(label=label,parameters=[image(p) for p in (pa,pb,pn)],
            gradients=[image(g) for g in gradients],momentum=None if kept is None else image(kept),
            state_entries=None if opt is None else len(opt.state),
            state_none_absent=True if opt is None else pn not in opt.state,
            state_plain_absent=True if opt is None else pb not in opt.state)
    original=[image(p) for p in (pa,pb,pn)]
    opt.step();assert original==[image(p) for p in (pa,pb,pn)] and len(opt.state)==0
    events.append(capture("all-none-step"))
    opt.add_param_group(dict(params=[pb],momentum=0.,weight_decay=.5,maximize=True))
    assert opt.param_groups[0]["params"][0] is pa and opt.param_groups[0]["params"][1] is pa
    for p in (pa,pb):
        v=p.as_strided(shape,[1]*rank,0)
        v.backward(torch.full(shape,.25,dtype=dtype),retain_graph=True)
        assert p.grad is not None and p.grad._version==1
        gradients.append(p.grad)
    grad_images=[image(g) for g in gradients]
    events.append(capture("bound"))
    for number in (1,2):
        opt.step()
        current=opt.state[pa]["momentum_buffer"]
        if kept is not None:assert current is kept
        kept=current
        assert grad_images==[image(g) for g in gradients]
        assert pn.grad is None and pn._version==0 and pn not in opt.state and pb not in opt.state
        events.append(capture("step-"+str(number)))
    opt.zero_grad(set_to_none=True)
    before=capture("later-none-step")
    opt.step();after=capture("later-none-step");assert before==after
    events.append(after)
    opt=None;gc.collect();events.append(capture("retained-after-drop"))
    return dict(id=f"d{code}-n{count}",dtype=code,count=count,rank=rank,warnings=warnings_seen,events=events,
        actual_torch_executed=True,arithmetic_model_executed=False,
        first_duplicate_occurrences_capture_no_buffer_independently=True)
def main():
    p=argparse.ArgumentParser();p.add_argument("--wheel",type=Path,required=True);p.add_argument("--output",type=Path,required=True);a=p.parse_args()
    assert __debug__ and sys.flags.isolated and sys.flags.dont_write_bytecode
    a.output.mkdir(parents=True,exist_ok=False)
    source=ROOT/"tests/unified_owned_sgd_v1/gate_support.py"
    assert hashlib.sha256(source.read_bytes()).hexdigest()==CUSTODY_SHA
    custody=load(source,"wd_group_custody");inputs=custody.Inputs()
    for path in (Path(__file__).absolute(),source):inputs.read(path)
    for key in ("OMP_NUM_THREADS","MKL_NUM_THREADS","OPENBLAS_NUM_THREADS"):os.environ[key]="1"
    torch,helper,anchor,before=custody.actual_torch(inputs,a.wheel.absolute())
    save(a.output/"installed-before.json",before)
    rows=[observe(torch,d,n,64 if n==0 else 5) for d in (5,6) for n in (0,1,33)]
    save(a.output/"observations.json",rows)
    after=helper.installed_members(torch,anchor);assert before==after
    save(a.output/"installed-after.json",after);inputs.recheck()
    report=dict(schema="heptatorch.typed-owned-weight-decay.groups-actual.v1",status="PASS_ACTUAL_TORCH_GROUPED_DUPLICATE_REFERENCE",
        cases=len(rows),actual_torch_executed=True,native_executed=False,arithmetic_model_executed=False,
        torch_version=str(torch.__version__),torch_git=torch.version.git_version,
        cpu_capability=torch.backends.cpu.get_cpu_capability(),wheel=custody.WHEEL,
        immutable_installed_members=before["count"],immutable_members_before_after_equal=True,
        exact_official_wheel_and_installed_members_verified=True,
        foreach=False,fused=False,differentiable=False,gradient_installation="identity_as_strided_backward",
        input_files=inputs.records,observations=custody.identity((a.output/"observations.json").read_bytes()),
        process=dict(argv=sys.orig_argv,executable=sys.executable,prefix=sys.prefix),full_pytorch_rewrite_complete=False)
    save(a.output/"report.json",report);print(json.dumps({k:v for k,v in report.items() if k not in ("input_files","process")}),flush=True)
if __name__=="__main__":main()
