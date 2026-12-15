#!/usr/bin/env python3
"""Independent actual Torch SGD dampening/Nesterov observations and stage witnesses."""
import argparse,gc,gzip,hashlib,importlib.util,json,os,sys,traceback,warnings
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
CORE_SHA="e69372ae94d2c646d00a33e31522a49180e201b8c3467b210ba628fc0b1a12f4"
CUSTODY_SHA="9648e86f93d7bce352e560d5111bf01c520a60105cc928f82da24836c65bd575"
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
def error_record(error):
    return dict(type=type(error).__name__,message=str(error),
        traceback=[dict(file=f.filename,function=f.name,line=f.lineno,source=f.line)
                   for f in traceback.extract_tb(error.__traceback__)])
def stage_witness(torch,parameter,buffer,cfg,code,core):
    """Execute independent real Tensor operations; never modify optimizer or its tensors."""
    p=parameter.detach().clone(memory_format=torch.preserve_format)
    g=parameter.grad.detach().clone(memory_format=torch.preserve_format)
    b=None if buffer is None else buffer.detach().clone(memory_format=torch.preserve_format)
    p0=p._version;b0=None if b is None else b._version
    stages=[];failure=None;stage="inputs";direction=g
    inputs=dict(parameter=core.snapshot(p,code),gradient=core.snapshot(g,code),
                buffer=None if b is None else core.snapshot(b,code))
    def record(label,value,before_version=None):
        item=dict(stage=label,result=core.snapshot(value,code))
        if before_version is not None:item["version_delta"]=value._version-before_version
        stages.append(item)
    try:
        if cfg["maximize"]:
            stage="maximize-neg";direction=direction.neg();record(stage,direction)
        if cfg["weight_decay"]!=0:
            stage="weight-decay-add";direction=direction.add(p,alpha=cfg["weight_decay"]);record(stage,direction)
        if cfg["momentum"]!=0:
            if b is None:
                stage="first-buffer-clone";b=direction.clone().detach();record(stage,b)
            else:
                stage="momentum-multiply";previous=b._version;b.mul_(cfg["momentum"]);record(stage,b,previous)
                stage="momentum-add";previous=b._version
                b.add_(direction,alpha=1-cfg["dampening"]);record(stage,b,previous)
            if cfg["nesterov"]:
                stage="nesterov-add";direction=direction.add(b,alpha=cfg["momentum"]);record(stage,direction)
            else:direction=b
        stage="parameter-add";previous=p._version;p.add_(direction,alpha=-cfg["lr"]);record(stage,p,previous)
    except Exception as caught:
        failure=dict(stage=stage,**error_record(caught))
    return dict(actual_separate_tensor_operations=True,arithmetic_model_executed=False,
        inputs=inputs,stages=stages,error=failure,configuration=cfg,
        derived_dampening_alpha_f64_hex=(1-cfg["dampening"]).hex(),
        first_buffer_ignores_dampening=cfg["momentum"]!=0 and buffer is None,
        final_parameter=core.snapshot(p,code),final_buffer=None if b is None else core.snapshot(b,code),
        parameter_version_delta=p._version-p0,
        existing_buffer_version_delta=None if b0 is None else b._version-b0)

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
    buffer_roles={};events=[];steps=[];zero_observation=None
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
    def bind(index):
        for name in sample["active_rounds"][index]:
            p,spec=params[name],specs[name];need(p.grad is None,"real backward starts without a binding")
            data=bytearray(b"\x55\x35"*(2*spec["count"]+1));raw=bytes.fromhex(spec["gradient_raw16"][index])
            for at in range(spec["count"]):data[2*(1+2*at):2*(2+2*at)]=raw[2*at:2*at+2]
            seed=torch.frombuffer(data,dtype=p.dtype).as_strided(spec["shape"],[2]+[1]*(spec["rank"]-1),1)
            view=p.as_strided(spec["shape"],spec["strides"],0);view.backward(seed,retain_graph=True)
            need(p.grad is not None and core.snapshot(p.grad,spec["dtype"])["logical_hex"]==raw.hex(),
                "actual offset/stride seed installs exact original gradient bits")
            key=f"gradient:{name}:{serial[name]}";serial[name]+=1
            tensors[key]=p.grad;codes[key]=spec["dtype"];active[name]=key
        event(f"bound-{index}")

    @torch.no_grad()
    def step(label,expect_none=False):
        before_images=images();before_states=states();before_order=state_order();error=None;witness=None
        if len(params)==1 and next(iter(params.values())).grad is not None:
            name,p=next(iter(params.items()))
            current=optimizer.state.get(p)
            old_buffer=None if current is None else current.get("momentum_buffer")
            witness=stage_witness(torch,p,old_buffer,configuration(sample["groups"][0]["config"],fixtures),
                                  specs[name]["dtype"],core)
        try:optimizer.step()
        except Exception as caught:error=error_record(caught)
        after_states=states();after_images=images()
        need(all(after_images[k]==v for k,v in before_images.items() if k.startswith("gradient:")),
            "all retained original gradients survive actual success or exception unchanged")
        if expect_none:need(error is None and before_images==after_images and before_states==after_states
            and before_order==state_order(),"actual None step has no value/state/Version side effect")
        row=dict(label=label,status="succeeded" if error is None else "raised",error=error,
            parameter_version_deltas={name:after_images["parameter:"+name]["version"]-before_images["parameter:"+name]["version"] for name in params},
            existing_buffer_version_deltas={k:after_images[k]["version"]-v["version"] for k,v in before_images.items() if k.startswith("momentum:")},
            newly_visible_buffers=[k for k in after_images if k.startswith("momentum:") and k not in before_images],
            states_before=before_states,states_after=after_states,state_key_order_before=before_order,
            state_key_order_after=state_order(),original_gradients_unchanged=True,
            single_parameter_stage_witness=witness)
        if witness is not None:
            name=next(iter(params));old_role=before_states[name]["buffer_role"];new_role=after_states[name]["buffer_role"]
            expected_error=witness["error"]
            checks=dict(outcome=(error is None)==(expected_error is None),
                exact_error=error is None or (expected_error is not None and
                    (error["type"],error["message"])==(expected_error["type"],expected_error["message"])),
                parameter_raw16=after_images["parameter:"+name]["physical_hex"]==witness["final_parameter"]["physical_hex"],
                parameter_version_delta=row["parameter_version_deltas"][name]==witness["parameter_version_delta"])
            if old_role is not None:
                checks.update(existing_buffer_identity=new_role==old_role,
                    existing_buffer_raw16=after_images[old_role]["physical_hex"]==witness["final_buffer"]["physical_hex"],
                    existing_buffer_version_delta=row["existing_buffer_version_deltas"][old_role]==witness["existing_buffer_version_delta"])
            elif error is not None:
                checks["exception_does_not_publish_new_buffer"]=new_role is None
            elif witness["final_buffer"] is not None:
                checks["first_buffer_visible"]=new_role is not None
                checks["first_buffer_raw16"]=new_role is not None and after_images[new_role]["physical_hex"]==witness["final_buffer"]["physical_hex"]
                checks["first_buffer_version_zero"]=new_role is not None and after_images[new_role]["version"]==0
            else:checks["momentum_zero_has_no_buffer"]=new_role is None
            row["witness_comparison"]=checks
        steps.append(row);event(label);return row
    def clear(label):
        before=images();inventory=states();order=state_order()
        optimizer.zero_grad(set_to_none=True)
        for name,p in params.items():need(p.grad is None,"actual gradient cleared");active[name]=None
        need(images()==before and states()==inventory and state_order()==order,
            "clearing bindings preserves all retained tensors and state entries")
        event(label)
    event("initial");step("initial-none-step",True)
    bind(0);step("step-0")
    before_images=images();before_states=states();before_order=state_order();before_active=dict(active)
    optimizer.zero_grad(set_to_none=False)
    after_images=images()
    need(active==before_active and all(params[n].grad is tensors[k] for n,k in active.items() if k is not None),
        "actual zero(False) preserves every existing gradient binding")
    need(states()==before_states and state_order()==before_order and
        all(after_images[k]==v for k,v in before_images.items() if not k.startswith("gradient:")),
        "actual zero(False) preserves parameter and momentum state")
    need(all(after_images[k]["logical_hex"]=="0000"*specs[n]["count"] for n,k in active.items() if k is not None),
        "actual zero(False) writes positive typed zero to every active gradient")
    zero_observation=dict(gradient_version_deltas={k:after_images[k]["version"]-v["version"]
        for k,v in before_images.items() if k.startswith("gradient:")},duplicate_occurrences_observed_without_model=True)
    event("zero-values");step("zero-step");clear("middle-clear");step("middle-none-step",True)
    for index in (1,2,3):
        if index>1:clear(f"clear-{index}")
        bind(index);step(f"step-{index}")
    clear("final-clear");step("final-none-step",True)
    before=images();optimizer=None;gc.collect()
    need(images()==before,"retained actual parameter, gradients, buffers and true views outlive optimizer")
    event("optimizer-dropped")
    need([e["label"] for e in events]==fixtures.LABELS and len(steps)==8,"complete independent actual schedule")
    checks=[v for row in steps for v in row.get("witness_comparison",{}).values()]
    if sample["category"] in ("normal","ieee"):need(all(row["error"] is None for row in steps),"ordinary and IEEE profiles complete all actual steps")
    return dict(id=sample["id"],input=sample,input_sha256=fixtures.digest(sample),
        status="OBSERVED_ACTUAL_TORCH_TYPED_SGD_OPTIONS",actual_torch_executed=True,
        native_executed=False,arithmetic_model_executed=False,events=events,steps=steps,
        constructor_warnings=constructor_warnings,zero_false=zero_observation,
        witness_comparisons=len(checks),witness_comparison_failures=sum(not v for v in checks),
        native_wire_projection_included=False)

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--wheel",type=Path,required=True);p.add_argument("--output",type=Path,required=True)
    args=p.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.dont_write_bytecode,"use Python -I -B")
    args.output.mkdir(parents=True,exist_ok=False)
    fixtures=load(HERE/"cases.py","options_fixtures")
    custody_path=ROOT/"tests/typed_owned_sgd_captured_v1/custody.py"
    core_path=ROOT/"tests/typed_owned_sgd_weight_decay_v1/reference.py"
    need(sha(custody_path.read_bytes())==CUSTODY_SHA,"unchanged bounded complete official Torch custody")
    need(sha(core_path.read_bytes())==CORE_SHA,"unchanged actual raw16 snapshot and tensor helper")
    custody=load(custody_path,"options_custody");core=load(core_path,"options_image_helpers")
    paths=[Path(__file__).resolve(),HERE/"cases.py",custody_path,core_path]
    population=fixtures.cases()
    need(fixtures.FROZEN_SHA256==fixtures.digest(population),"exact frozen independent options320 population")
    need(fixtures.coverage(population)["categories"]==dict(normal=192,ieee=64,alpha=48,mixed=16),
        "complete independent 320 trajectories")
    for name in ("OMP_NUM_THREADS","MKL_NUM_THREADS","OPENBLAS_NUM_THREADS"):os.environ[name]="1"
    torch,helper,anchor,before,inputs,derivation=custody.actual(paths,args.wheel.absolute())
    save(args.output/"installed-before.json",before)
    save(args.output/"population.json",population)
    output=args.output/"observations.jsonl.gz";summaries=[]
    with gzip.open(output,"wt") as stream:
        for index,sample in enumerate(population):
            try:row=execute(torch,sample,fixtures,core)
            except Exception as caught:
                save(args.output/"collector-error.json",dict(index=index,id=sample["id"],error=error_record(caught),
                    status="FAILED_ACTUAL_COLLECTION",completed_cases=len(summaries)))
                raise
            stream.write(json.dumps(row,sort_keys=True,separators=(",",":"),allow_nan=False)+"\n")
            stream.flush()
            need(row["witness_comparison_failures"]==0,"actual optimizer and actual separate-operation stage witnesses agree exactly")
            raised=[s for s in row["steps"] if s["error"] is not None]
            witnesses=[s for s in row["steps"] if s["single_parameter_stage_witness"] is not None]
            summaries.append(dict(id=sample["id"],category=sample["category"],events=len(row["events"]),
                step_calls=len(row["steps"]),actual_exceptions=len(raised),
                parameter_version_increments=sum(sum(s["parameter_version_deltas"].values()) for s in row["steps"]),
                existing_buffer_version_increments=sum(sum(s["existing_buffer_version_deltas"].values()) for s in row["steps"]),
                newly_visible_buffers=sum(len(s["newly_visible_buffers"]) for s in row["steps"]),
                actual_single_parameter_stage_witnesses=len(witnesses),
                witness_comparisons=row["witness_comparisons"],witness_comparison_failures=row["witness_comparison_failures"],
                exception_stages=[s["single_parameter_stage_witness"]["error"]["stage"]
                    if s["single_parameter_stage_witness"] is not None else
                    next((f["source"] for f in reversed(s["error"]["traceback"]) if f["function"]=="_single_tensor_sgd"),None)
                    for s in raised],
                exceptions=[dict(type=s["error"]["type"],message=s["error"]["message"]) for s in raised],
                partial_multiply_only_steps=sum(any(delta==1 for delta in s["existing_buffer_version_deltas"].values()) for s in raised)))
            if (index+1)%16==0:print(json.dumps(dict(stage="actual-options",cases=index+1)),flush=True)
    after=helper.installed_members(torch,anchor);save(args.output/"installed-after.json",after)
    need(before==after,"all12567 immutable official members unchanged")
    inputs.recheck()
    report=dict(schema="heptatorch.typed-owned-sgd-options.actual-reference.v1",
        status="PASS_ACTUAL_TORCH_TYPED_SGD_OPTIONS_REFERENCE320",cases=len(population),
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
        actual_cases=summaries,actual_exceptions=sum(r["actual_exceptions"] for r in summaries),
        actual_step_calls=sum(r["step_calls"] for r in summaries),
        actual_single_parameter_stage_witnesses=sum(r["actual_single_parameter_stage_witnesses"] for r in summaries),
        witness_comparisons=sum(r["witness_comparisons"] for r in summaries),
        witness_comparison_failures=sum(r["witness_comparison_failures"] for r in summaries),
        partial_multiply_only_steps=sum(r["partial_multiply_only_steps"] for r in summaries),
        full_pytorch_rewrite_complete=False,
        process=dict(argv=sys.orig_argv,executable=sys.executable,prefix=sys.prefix))
    save(args.output/"report.json",report)
    print(json.dumps({k:report[k] for k in ("status","cases","actual_exceptions","actual_step_calls",
        "actual_single_parameter_stage_witnesses","partial_multiply_only_steps")}),flush=True)
if __name__=="__main__":main()
