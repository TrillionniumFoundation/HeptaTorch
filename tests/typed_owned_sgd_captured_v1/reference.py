#!/usr/bin/env python3
"""Actual Torch SGD caught exceptions, partial updates and state lifetimes."""
import argparse,gc,gzip,hashlib,importlib.util,json,os,sys,traceback,warnings
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
CORE_SHA="e69372ae94d2c646d00a33e31522a49180e201b8c3467b210ba628fc0b1a12f4"
def load(path,name):
    spec=importlib.util.spec_from_file_location(name,path)
    m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
def need(ok,message):
    if not ok:raise AssertionError(message)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def save(path,value):
    with path.open("x") as stream:json.dump(value,stream,sort_keys=True,indent=2,allow_nan=False);stream.write("\n")
def configuration(value,fixtures):
    return {**{k:fixtures.f32_value(value[k+"_f32_bits"]) for k in ("lr","momentum","dampening","weight_decay")},
            **{k:value[k] for k in ("nesterov","maximize")}}
def execute(torch,sample,fixtures,core):
    specs={p["name"]:p for p in sample["parameters"]}
    params={name:torch.nn.Parameter(core.tensor(torch,{5:torch.float16,6:torch.bfloat16}[p["dtype"]],
        p["shape"],p["parameter_raw16"])) for name,p in specs.items()}
    tensors={};codes={};stable={};active={name:None for name in params};serial={name:0 for name in params}
    for name,p in params.items():
        tensors["parameter:"+name]=p
        tensors["alias:"+name]=p.as_strided(specs[name]["shape"],specs[name]["strides"],0)
        codes["parameter:"+name]=codes["alias:"+name]=specs[name]["dtype"]
    groups=[dict(params=[params[n] for n in g["parameters"]],**configuration(g["config"],fixtures)) for g in sample["groups"]]
    with warnings.catch_warnings(record=True) as warning_list:
        warnings.simplefilter("always")
        optimizer=torch.optim.SGD(groups,**configuration(sample["defaults"],fixtures),
            foreach=False,fused=False,differentiable=False)
    constructor_warnings=[dict(type=type(w.message).__name__,message=str(w.message)) for w in warning_list]
    buffer_roles={};events=[];steps=[]
    def states():
        if optimizer is None:return None
        result={}
        for name,p in params.items():
            state=optimizer.state.get(p);role=None
            if state is not None and "momentum_buffer" in state:
                value=state["momentum_buffer"]
                if value._cdata not in buffer_roles:
                    key=f"momentum:{len(buffer_roles)}";buffer_roles[value._cdata]=key
                    tensors[key]=value;codes[key]=specs[name]["dtype"]
                    tensors["view:"+key]=value.as_strided(specs[name]["shape"],specs[name]["strides"],0)
                    codes["view:"+key]=specs[name]["dtype"]
                role=buffer_roles[value._cdata]
            result[name]=dict(present=state is not None,fields=None if state is None else sorted(state),buffer_role=role)
        return result
    def images():
        states();result={}
        names={value._cdata:key for key,value in tensors.items()}
        storage_classes={}
        for key,value in tensors.items():storage_classes.setdefault(value.untyped_storage()._cdata,[]).append(key)
        for key,value in tensors.items():
            identity=(value._cdata,value.untyped_storage()._cdata)
            stable.setdefault(key,identity);need(stable[key]==identity,"retained actual Tensor/Storage identity")
            result[key]=dict(core.snapshot(value,codes[key]),identity_stable=True,
                base_role=None if value._base is None else names[value._base._cdata],
                storage_alias_class=min(storage_classes[value.untyped_storage()._cdata]))
        return result
    def state_order():
        if optimizer is None:return None
        names={id(p):n for n,p in params.items()}
        return [names[id(p)] for p in optimizer.state]
    def event(label):
        inventory=states()
        events.append(dict(label=label,images=images(),active_gradients=dict(active),state=inventory,
            optimizer_alive=optimizer is not None,state_key_order=state_order()))
    def bind(names):
        for name in names:
            p,spec=params[name],specs[name];need(p.grad is None,"real backward starts without a binding")
            data=bytearray(b"\x55\x35"*(2*spec["count"]+1));raw=bytes.fromhex(spec["gradient_raw16"])
            for at in range(spec["count"]):data[2*(1+2*at):2*(2+2*at)]=raw[2*at:2*at+2]
            seed=torch.frombuffer(data,dtype=p.dtype).as_strided(spec["shape"],[2]+[1]*(spec["rank"]-1),1)
            view=p.as_strided(spec["shape"],spec["strides"],0);view.backward(seed,retain_graph=True)
            need(p.grad is not None and core.snapshot(p.grad,spec["dtype"])["logical_hex"]==raw.hex(),
                "actual offset/stride seed installs exact original gradient bits")
            key=f"gradient:{name}:{serial[name]}";serial[name]+=1
            tensors[key]=p.grad;codes[key]=spec["dtype"];active[name]=key
    def step(label,expect_none=False):
        before_images=images();before_states=states();before_order=state_order();error=None
        try:optimizer.step()
        except Exception as caught:
            error=dict(type=type(caught).__name__,message=str(caught),
                traceback=[dict(file=frame.filename,function=frame.name,line=frame.lineno)
                           for frame in traceback.extract_tb(caught.__traceback__)])
        after_states=states();after_images=images()
        need(all(after_images[k]==v for k,v in before_images.items() if k.startswith("gradient:")),
            "all retained original gradients survive actual success or exception unchanged")
        if expect_none:need(error is None and before_images==after_images and before_states==after_states
            and before_order==state_order(),"actual None step has no value/state/Version side effect")
        row=dict(label=label,status="succeeded" if error is None else "raised",error=error,
            parameter_version_deltas={name:after_images["parameter:"+name]["version"]-before_images["parameter:"+name]["version"] for name in params},
            existing_buffer_version_deltas={k:after_images[k]["version"]-v["version"] for k,v in before_images.items() if k.startswith("momentum:")},
            newly_visible_buffers=[k for k in after_images if k.startswith("momentum:") and k not in before_images],
            states_before=before_states,states_after=after_states,
            original_gradients_unchanged=True)
        steps.append(row);event(label);return row
    def clear(label):
        before=images();inventory=states()
        optimizer.zero_grad(set_to_none=True)
        for name,p in params.items():need(p.grad is None,"actual gradient cleared");active[name]=None
        need(images()==before and states()==inventory,"clearing bindings preserves all retained tensors and state entries")
        event(label)
    event("initial");step("initial-none-step",True)
    bind(sample["bootstrap_active"]);event("bootstrap-bound")
    bootstrap=step("bootstrap-step",not sample["bootstrap_active"])
    need(bootstrap["error"] is None,"the prescribed earlier complete step really succeeds")
    clear("bootstrap-cleared")
    bind(sample["attempt_active"]);event("attempt-bound")
    attempt=step("attempt-result",not sample["attempt_active"])
    need((attempt["error"] is not None)==bool(sample["attempt_active"]),"fixed actual exception or None control")
    fault=sample["declared_fault"]
    if attempt["error"] is not None:
        need(attempt["error"]["type"]=="RuntimeError" and "overflow" in attempt["error"]["message"],
            "actual typed-alpha conversion error")
        coefficient=sample["groups"][fault["group"]]["config"]["weight_decay_f32_bits" if fault["kind"]=="wd" else "lr_f32_bits"]
        wire=dict(value=0,words=[1,1,1,1 if fault["kind"]=="wd" else 2,fault["group"],fault["occurrence"],fault["dtype"],coefficient])
    else:wire=dict(value=1,words=[1,0,0,0,0,0,0,0])
    clear("cleared");step("none-after-error",True)
    before=images();optimizer=None;gc.collect()
    need(images()==before,"retained actual tensors and real views outlive optimizer")
    event("optimizer-dropped")
    need([e["label"] for e in events]==fixtures.LABELS and len(steps)==4,"complete independent actual schedule")
    return dict(id=sample["id"],input=sample,input_sha256=fixtures.digest(sample),
        status="OBSERVED_ACTUAL_TORCH_CAPTURED_TYPED_SGD",actual_torch_executed=True,
        native_executed=False,arithmetic_model_executed=False,events=events,steps=steps,
        constructor_warnings=constructor_warnings,declared_captured_wire_outcome=wire,
        wire_projection_is_not_a_native_execution=True)
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--wheel",type=Path,required=True);p.add_argument("--output",type=Path,required=True)
    args=p.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.dont_write_bytecode,"use Python -I -B")
    args.output.mkdir(parents=True,exist_ok=False)
    fixtures=load(HERE/"cases.py","captured_fixtures")
    custody=load(HERE/"custody.py","captured_custody")
    core_path=ROOT/"tests/typed_owned_sgd_weight_decay_v1/reference.py"
    need(sha(core_path.read_bytes())==CORE_SHA,"unchanged actual raw16 snapshot and tensor helper")
    core=load(core_path,"captured_image_helpers")
    paths=[Path(__file__).resolve(),HERE/"cases.py",HERE/"custody.py",core_path]
    for name in ("OMP_NUM_THREADS","MKL_NUM_THREADS","OPENBLAS_NUM_THREADS"):os.environ[name]="1"
    torch,helper,anchor,before,inputs,derivation=custody.actual(paths,args.wheel.absolute())
    save(args.output/"installed-before.json",before)
    population=fixtures.cases();need(fixtures.FROZEN_SHA256==fixtures.digest(population),"frozen captured96")
    output=args.output/"observations.jsonl.gz";summaries=[]
    with gzip.open(output,"wt") as stream:
        for index,sample in enumerate(population):
            row=execute(torch,sample,fixtures,core)
            stream.write(json.dumps(row,sort_keys=True,separators=(",",":"),allow_nan=False)+"\n")
            attempt=next(s for s in row["steps"] if s["label"]=="attempt-result")
            summaries.append(dict(id=sample["id"],status=attempt["status"],
                parameter_updates_before_caught_exception=sum(attempt["parameter_version_deltas"].values()),
                existing_buffer_version_increments=sum(attempt["existing_buffer_version_deltas"].values()),
                newly_visible_buffers_after_attempt=len(attempt["newly_visible_buffers"]),
                empty_state_entries_after_attempt=sum(v["present"] and v["fields"]==[] for v in attempt["states_after"].values())))
            if (index+1)%16==0:print(json.dumps(dict(stage="actual-captured",cases=index+1)),flush=True)
    after=helper.installed_members(torch,anchor);save(args.output/"installed-after.json",after)
    need(before==after,"all12567 immutable official members unchanged")
    inputs.recheck()
    report=dict(schema="heptatorch.typed-owned-sgd-captured.actual-reference.v1",
        status="PASS_ACTUAL_TORCH_CAPTURED_SGD_REFERENCE96",cases=len(population),
        population_sha256=fixtures.FROZEN_SHA256,coverage=fixtures.coverage(population),
        observations=dict(bytes=output.stat().st_size,sha256=sha(output.read_bytes())),
        source_files={str(path.relative_to(ROOT)):sha(path.read_bytes()) for path in paths},
        torch_version=str(torch.__version__),torch_git=torch.version.git_version,
        cpu_capability=torch.backends.cpu.get_cpu_capability(),wheel=custody.WHEEL,
        immutable_installed_members=before["count"],immutable_members_before_after_equal=True,
        exact_official_wheel_and_installed_members_verified=True,custody_derivation=derivation,
        all_inputs_rechecked=dict(files=len(inputs.records),complete_bytes=sum(v["bytes"] for v in inputs.records.values()),
            wheel_bytes=sum(v["bytes"] for path,v in inputs.records.items() if path.endswith(".whl"))),
        actual_torch_executed=True,native_executed=False,arithmetic_model_executed=False,
        actual_cases=summaries,actual_caught_exceptions=sum(r["status"]=="raised" for r in summaries),
        complete_none_controls=sum(r["status"]=="succeeded" for r in summaries),
        full_pytorch_rewrite_complete=False,
        process=dict(argv=sys.orig_argv,executable=sys.executable,prefix=sys.prefix))
    save(args.output/"report.json",report)
    print(json.dumps({k:report[k] for k in ("status","cases","actual_caught_exceptions","complete_none_controls")}),flush=True)
if __name__=="__main__":main()
