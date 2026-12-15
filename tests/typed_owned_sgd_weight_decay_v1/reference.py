#!/usr/bin/env python3
"""Capture actual typed owned SGD weight decay and complete intermediate stages."""
import argparse
import gc
import gzip
import hashlib
import importlib.util
import itertools
import json
import math
import os
from pathlib import Path
import sys
import time

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
CUSTODY_SHA = "1709f322b35d4a55dd06c0a7345ebfe5691a659b1bc00528d4ddedaab1009d49"

def module(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    return result

def need(ok, message):
    if not ok:
        raise AssertionError(message)

def sha(raw):
    return hashlib.sha256(raw).hexdigest()

def save(path, value):
    with path.open("x") as stream:
        json.dump(value, stream, sort_keys=True, indent=2, allow_nan=False)
        stream.write("\n")

def tensor(torch, dtype, shape, raw_hex):
    raw = bytearray.fromhex(raw_hex)
    if not raw:
        need(math.prod(shape) == 0, "zero bytes require a real empty tensor")
        return torch.empty(shape, dtype=dtype)
    return torch.frombuffer(raw, dtype=dtype).reshape(shape).clone()

def snapshot(value, code):
    data = bytes(value.untyped_storage())
    shape, strides = list(value.shape), list(value.stride())
    logical = bytearray()
    for coordinates in itertools.product(*(range(extent) for extent in shape)):
        at = 2 * (value.storage_offset() + sum(i*s for i,s in zip(coordinates,strides)))
        need(0 <= at <= len(data)-2, "actual logical element lies inside actual storage")
        logical.extend(data[at:at+2])
    return dict(dtype=code, shape=shape, strides=strides, offset=value.storage_offset(),
        numel=value.numel(), storage_bytes=len(data), physical_hex=data.hex(),
        logical_hex=logical.hex(), version=value._version, requires_grad=value.requires_grad,
        is_leaf=value.is_leaf, is_view=value._is_view(), has_base=value._base is not None)

def execute(torch, sample, fixtures):
    code = sample["dtype"]
    dtype = {5:torch.float16, 6:torch.bfloat16}[code]
    parameter = torch.nn.Parameter(tensor(torch,dtype,sample["shape"],sample["parameter_raw16"]))
    alias = parameter.as_strided(sample["shape"],sample["strides"],0)
    mu = fixtures.f32_value(sample["momentum_f32_bits"])
    wd = fixtures.f32_value(sample["weight_decay_f32_bits"])
    optimizer = torch.optim.SGD([parameter], lr=fixtures.f32_value(sample["lr_f32_bits"]),
        momentum=mu, dampening=0.0, weight_decay=wd, nesterov=False, maximize=sample["maximize"],
        foreach=False, fused=False, differentiable=False)
    gradients, events, stages = [], [], []
    kept_buffer = buffer_alias = None
    initial_parameter = parameter._cdata
    initial_storage = parameter.untyped_storage()._cdata
    buffer_identity = buffer_storage = None
    defined_steps = none_steps = 0
    coeff_witnesses = 0

    def images():
        return dict(parameter=snapshot(parameter,code), alias=snapshot(alias,code),
            gradient=None if parameter.grad is None else snapshot(parameter.grad,code),
            retained_gradients=[snapshot(g,code) for g in gradients],
            momentum_buffer=None if kept_buffer is None else snapshot(kept_buffer,code),
            momentum_alias=None if buffer_alias is None else snapshot(buffer_alias,code))

    def event(label):
        state = None if optimizer is None else optimizer.state.get(parameter)
        relations = dict(parameter_identity_stable=parameter._cdata == initial_parameter,
            parameter_storage_stable=parameter.untyped_storage()._cdata == initial_storage,
            alias_distinct=alias._cdata != parameter._cdata,
            alias_shares_storage=alias.untyped_storage()._cdata == initial_storage,
            alias_shares_version=alias._version == parameter._version,
            optimizer_alive=optimizer is not None,
            state_entries=None if optimizer is None else len(optimizer.state),
            state_entry_exists=None if optimizer is None else state is not None,
            state_fields=None if state is None else sorted(state),
            gradient_index=None if parameter.grad is None else next(i for i,g in enumerate(gradients) if g is parameter.grad),
            retained_gradients_have_distinct_storage=len({g.untyped_storage()._cdata for g in gradients}) == len(gradients),
            buffer_identity_stable=True if kept_buffer is None else kept_buffer._cdata == buffer_identity,
            buffer_storage_stable=True if kept_buffer is None else kept_buffer.untyped_storage()._cdata == buffer_storage,
            buffer_independent_of_parameter=True if kept_buffer is None else buffer_storage != initial_storage,
            buffer_independent_of_gradients=True if kept_buffer is None else all(g.untyped_storage()._cdata != buffer_storage for g in gradients),
            buffer_alias_distinct=True if kept_buffer is None else buffer_alias._cdata != kept_buffer._cdata,
            buffer_alias_shares_storage=True if kept_buffer is None else buffer_alias.untyped_storage()._cdata == buffer_storage,
            buffer_alias_shares_version=True if kept_buffer is None else buffer_alias._version == kept_buffer._version)
        need(all(relations[k] for k in (
            "parameter_identity_stable","parameter_storage_stable","alias_distinct",
            "alias_shares_storage","alias_shares_version","retained_gradients_have_distinct_storage",
            "buffer_identity_stable","buffer_storage_stable","buffer_independent_of_parameter",
            "buffer_independent_of_gradients","buffer_alias_distinct","buffer_alias_shares_storage",
            "buffer_alias_shares_version")), "actual identity and lifetime relationships")
        if optimizer is not None:
            need(optimizer.param_groups[0]["params"][0] is parameter, "actual group retains exact leaf")
            need((state is not None) == (mu != 0 and defined_steps != 0), "None does not create actual state")
        events.append(dict(label=label,images=images(),relationships=relations))

    def skip(label):
        nonlocal none_steps
        before = images()
        state_keys = list(optimizer.state)
        optimizer.step()
        need(images() == before and list(optimizer.state) == state_keys, "actual None step is a state and value no-op")
        none_steps += 1
        event(label)

    def bind(index):
        need(parameter.grad is None, "each actual backward begins with no binding")
        raw = bytes.fromhex(sample["gradient_raw16"][index])
        data = bytearray(b"\x55\x35"*(2*sample["count"]+1))
        for at in range(sample["count"]):
            data[2*(1+2*at):2*(2+2*at)] = raw[2*at:2*at+2]
        seed = torch.frombuffer(data,dtype=dtype).as_strided(sample["shape"],[2]+[1]*(sample["rank"]-1),1)
        backward_view = parameter.as_strided(sample["shape"],sample["strides"],0)
        backward_view.backward(seed,retain_graph=True)
        need(parameter.grad is not None and snapshot(parameter.grad,code)["logical_hex"] == raw.hex(),
            "real backward installs all original raw16 gradient bits")
        gradients.append(parameter.grad)
        del backward_view,seed,data
        event(f"bound-{index}")

    @torch.no_grad()
    def step(label):
        nonlocal defined_steps, kept_buffer, buffer_alias, buffer_identity, buffer_storage, coeff_witnesses
        need(parameter.grad is not None, "defined gradient including a real zero-element tensor")
        before_gradients = [snapshot(g,code) for g in gradients]
        direction = parameter.grad.neg() if sample["maximize"] else parameter.grad
        before_parameter_version = parameter._version
        witness = None
        stage = dict(label=label,first_momentum_step=mu != 0 and kept_buffer is None,
                     actual_direct_mul_add_witness=False,
                     maximize=sample["maximize"], actual_gradient_before_decay=snapshot(direction,code),
                     actual_parameter_before_decay=snapshot(parameter,code),
                     actual_out_of_place_decay_evaluated=wd != 0)
        if wd != 0:
            before_direction = snapshot(direction,code)
            direct_inplace = direction.detach().clone()
            direct_inplace.add_(parameter,alpha=wd)
            direction = direction.add(parameter,alpha=wd)
            typed_alpha = torch.tensor(wd,dtype=dtype)
            stage.update(actual_weight_decay_result=snapshot(direction,code),
                actual_inplace_decay_result=snapshot(direct_inplace,code),
                actual_out_of_place_matches_actual_inplace=(snapshot(direction,code)["physical_hex"] == snapshot(direct_inplace,code)["physical_hex"]),
                actual_typed_alpha=snapshot(typed_alpha,code),
                positive_decay_narrows_to_zero=wd > 0 and typed_alpha.item() == 0,
                zero_typed_decay_still_changes_values=wd > 0 and typed_alpha.item() == 0
                    and snapshot(direction,code)["physical_hex"] != before_direction["physical_hex"])
        need([snapshot(g,code) for g in gradients] == before_gradients,
             "actual out-of-place decay keeps all original gradients unchanged")

        if mu != 0 and kept_buffer is not None:
            before_version = kept_buffer._version
            witness = kept_buffer.detach().clone(memory_format=torch.preserve_format)
            original = witness.detach().clone()
            witness.mul_(mu)
            stage.update(actual_direct_mul_add_witness=True,
                multiply_input=snapshot(original,code), after_multiply=snapshot(witness,code))
            typed_mu = torch.tensor(mu,dtype=dtype).item()
            alternate = original.detach().clone()
            alternate.mul_(typed_mu)
            stage["mu_prerounded_to_parameter_dtype_changes_multiply"] = (
                snapshot(alternate,code)["physical_hex"] != snapshot(witness,code)["physical_hex"])
            coeff_witnesses += int(stage["mu_prerounded_to_parameter_dtype_changes_multiply"])
            witness.add_(direction,alpha=1.0)
            stage["after_add"] = snapshot(witness,code)
        actual_direction = direction if mu == 0 or kept_buffer is None else witness
        parameter_witness = parameter.detach().clone()
        parameter_witness.add_(actual_direction,alpha=-fixtures.f32_value(sample["lr_f32_bits"]))
        stage["actual_parameter_update_witness"] = snapshot(parameter_witness,code)
        optimizer.step()
        need(snapshot(parameter,code)["physical_hex"] == snapshot(parameter_witness,code)["physical_hex"],
             "actual SGD parameter equals separately executed actual decay/momentum/update stages")
        defined_steps += 1
        need(parameter._version == before_parameter_version+1, "every actual defined-gradient step increments parameter Version once")
        need([snapshot(g,code) for g in gradients] == before_gradients, "actual owned SGD does not mutate current or retained gradients")
        if mu != 0:
            buffer = optimizer.state[parameter]["momentum_buffer"]
            if kept_buffer is None:
                kept_buffer = buffer
                buffer_identity,buffer_storage = buffer._cdata,buffer.untyped_storage()._cdata
                buffer_alias = buffer.as_strided(sample["shape"],sample["strides"],0)
                need(buffer._version == 0 and snapshot(buffer,code)["physical_hex"] == snapshot(direction,code)["physical_hex"],
                    "first actual buffer clone preserves actual decayed-gradient raw16 payloads and has Version zero")
            else:
                need(buffer is kept_buffer and buffer._version == before_version+2,
                    "actual buffer identity remains fixed and mul/add increment Version twice")
                actual = snapshot(buffer,code)
                want = snapshot(witness,code)
                need(all(actual[k] == want[k] for k in actual if k != "version"),
                    "actual SGD exactly equals separately executed actual typed mul then add")
            stage["actual_buffer_after_optimizer_step"] = snapshot(buffer,code)
        else:
            need(not optimizer.state, "momentum zero creates no optimizer state")
        stages.append(stage)
        event(label)

    def clear(label):
        before_buffer = None if kept_buffer is None else snapshot(kept_buffer,code)
        optimizer.zero_grad(set_to_none=True)
        need(parameter.grad is None, "actual set_to_none removes binding")
        need((None if kept_buffer is None else snapshot(kept_buffer,code)) == before_buffer, "clearing gradient preserves momentum")
        event(label)

    event("initial")
    skip("initial-none-step")
    bind(0)
    step("update-0")
    previous = parameter.grad._version
    before_buffer = None if kept_buffer is None else snapshot(kept_buffer,code)
    optimizer.zero_grad(set_to_none=False)
    need(parameter.grad is gradients[0] and parameter.grad._version == previous+1
         and snapshot(parameter.grad,code)["logical_hex"] == "0000"*sample["count"],
         "actual set_to_none=False zeros the same gradient and increments Version")
    need((None if kept_buffer is None else snapshot(kept_buffer,code)) == before_buffer,"zeroing gradient preserves momentum")
    event("zero-false")
    step("zero-step")
    clear("middle-clear")
    skip("middle-none-step")
    for index in (1,2,3):
        if index > 1:
            clear(f"clear-{index}")
        bind(index)
        step(f"update-{index}")
    clear("final-clear")
    skip("final-none-step")
    before_drop = images()
    optimizer = None
    gc.collect()
    need(images() == before_drop,"retained actual parameter, gradients and momentum survive optimizer lifetime")
    event("optimizer-dropped")
    need([e["label"] for e in events] == fixtures.LABELS and defined_steps == 5 and none_steps == 3,
         "complete fixed actual schedule")
    return dict(id=sample["id"],input=sample,input_sha256=fixtures.digest(sample),
        status="OBSERVED_ACTUAL_TORCH_TYPED_OWNED_SGD_WEIGHT_DECAY",actual_torch_executed=True,
        optimizer="torch.optim.SGD",foreach=False,fused=False,differentiable=False,
        events=events,momentum_stages=stages,
        original_f32_momentum_distinguishing_multiply_stages=coeff_witnesses)

def execute_domain(torch,sample,fixtures):
    code=sample["dtype"]; dtype={5:torch.float16,6:torch.bfloat16}[code]
    parameter=torch.nn.Parameter(tensor(torch,dtype,sample["shape"],sample["parameter_raw16"]))
    alias=parameter.as_strided(sample["shape"],sample["strides"],0)
    mu=fixtures.f32_value(sample["momentum_f32_bits"])
    wd=fixtures.f32_value(sample["weight_decay_f32_bits"])
    gradients=[]; kept_buffer=buffer_alias=None; events=[]
    row=dict(id=sample["id"],input=sample,input_sha256=fixtures.digest(sample),
        status="OBSERVED_ACTUAL_TORCH_TYPED_OWNED_SGD_WEIGHT_DECAY_DOMAIN",
        actual_torch_executed=True, arithmetic_model_executed=False)
    try:
        optimizer=torch.optim.SGD([parameter],lr=fixtures.f32_value(sample["lr_f32_bits"]),
            momentum=mu,dampening=0.0,weight_decay=wd,nesterov=False,
            maximize=sample["maximize"],foreach=False,fused=False,differentiable=False)
        row["constructor"]=dict(status="succeeded")
    except Exception as error:
        row["constructor"]=dict(status="raised",type=type(error).__name__,message=str(error))
        row["events"]=events
        return row
    def images():
        return dict(parameter=snapshot(parameter,code),alias=snapshot(alias,code),
            gradient=None if parameter.grad is None else snapshot(parameter.grad,code),
            retained_gradients=[snapshot(g,code) for g in gradients],
            momentum_buffer=None if kept_buffer is None else snapshot(kept_buffer,code),
            momentum_alias=None if buffer_alias is None else snapshot(buffer_alias,code))
    def event(label):
        state=optimizer.state.get(parameter)
        events.append(dict(label=label,images=images(),relationships=dict(
            state_entries=len(optimizer.state),state_entry_exists=state is not None,
            state_fields=None if state is None else sorted(state),
            gradient_index=None if parameter.grad is None else 0,
            alias_shares_storage=alias.untyped_storage()._cdata == parameter.untyped_storage()._cdata,
            alias_shares_version=alias._version == parameter._version)))
    event("initial")
    before=images()
    optimizer.step()
    need(images()==before and not optimizer.state,"actual None skips even large finite decay")
    event("initial-none-step")
    raw=bytes.fromhex(sample["gradient_raw16"][0])
    data=bytearray(b"\x55\x35"*(2*sample["count"]+1))
    for at in range(sample["count"]):
        data[2*(1+2*at):2*(2+2*at)]=raw[2*at:2*at+2]
    seed=torch.frombuffer(data,dtype=dtype).as_strided(sample["shape"],[2]+[1]*(sample["rank"]-1),1)
    backward_view=parameter.as_strided(sample["shape"],sample["strides"],0)
    backward_view.backward(seed,retain_graph=True)
    need(snapshot(parameter.grad,code)["logical_hex"]==raw.hex(),"actual raw gradient installation")
    gradients.append(parameter.grad)
    del backward_view,seed,data
    event("bound-0")
    before=images()
    try:
        optimizer.step()
        row["step"]=dict(status="succeeded")
    except Exception as error:
        row["step"]=dict(status="raised",type=type(error).__name__,message=str(error))
    state=optimizer.state.get(parameter)
    if state is not None and "momentum_buffer" in state:
        kept_buffer=state["momentum_buffer"]
        buffer_alias=kept_buffer.as_strided(sample["shape"],sample["strides"],0)
    event("after-first-attempt")
    row.update(events=events,parameter_version_change=parameter._version-before["parameter"]["version"],
        original_gradient_unchanged=before["gradient"]==snapshot(parameter.grad,code),
        parameter_image_unchanged=before["parameter"]==snapshot(parameter,code),
        empty_state_entry_persisted=state is not None and not state)
    need(row["original_gradient_unchanged"],"even a rejected actual decay preserves input gradient")
    return row

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--wheel",type=Path,required=True)
    parser.add_argument("--output",type=Path,required=True)
    args=parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.dont_write_bytecode,"use Python -I -B")
    args.output.mkdir(parents=True,exist_ok=False)
    started=time.monotonic()
    fixtures=module(HERE/"cases.py","typed_owned_sgd_inputs")
    path=ROOT/"tests/unified_owned_sgd_v1/gate_support.py"
    need(sha(path.read_bytes()) == CUSTODY_SHA,"unchanged official Torch custody helper")
    custody=module(path,"typed_owned_sgd_custody")
    inputs=custody.Inputs()
    for p in (Path(__file__).resolve(),HERE/"cases.py",path):
        inputs.read(p)
    for name in ("OMP_NUM_THREADS","MKL_NUM_THREADS","OPENBLAS_NUM_THREADS"):
        os.environ[name]="1"
    torch,helper,anchor,before=custody.actual_torch(inputs,args.wheel.absolute())
    save(args.output/"installed-before.json",before)
    samples=fixtures.cases()
    need(fixtures.FROZEN_SHA256 and fixtures.digest(samples)==fixtures.FROZEN_SHA256,"complete independent frozen population")
    observations=args.output/"observations.jsonl.gz"
    distinguishing=0
    with gzip.open(observations,"wt") as stream:
        for index,sample in enumerate(samples):
            row=execute(torch,sample,fixtures)
            distinguishing+=row["original_f32_momentum_distinguishing_multiply_stages"]
            stream.write(json.dumps(row,sort_keys=True,separators=(",",":"),allow_nan=False)+"\n")
            if (index+1)%20==0:
                print(json.dumps(dict(stage="actual-typed-owned-sgd",cases=index+1)),flush=True)
    domains=fixtures.domain_cases()
    need(fixtures.DOMAIN_SHA256 and fixtures.digest(domains)==fixtures.DOMAIN_SHA256,"complete frozen domain population")
    domain_observations=args.output/"domain-observations.jsonl.gz"
    domain_rows=[]
    with gzip.open(domain_observations,"wt") as stream:
        for sample in domains:
            row=execute_domain(torch,sample,fixtures)
            domain_rows.append(row)
            stream.write(json.dumps(row,sort_keys=True,separators=(",",":"),allow_nan=False)+"\n")
    domain_summary=dict(cases=len(domains),
        constructor_success=sum(r["constructor"]["status"]=="succeeded" for r in domain_rows),
        step_success=sum(r.get("step",{}).get("status")=="succeeded" for r in domain_rows),
        step_raised=sum(r.get("step",{}).get("status")=="raised" for r in domain_rows),
        empty_state_after_exception=sum(r.get("step",{}).get("status")=="raised" and r.get("empty_state_entry_persisted",False) for r in domain_rows))
    after=helper.installed_members(torch,anchor)
    save(args.output/"installed-after.json",after)
    need(before==after,"all installed official members unchanged")
    inputs.recheck()
    need(distinguishing>0,"actual population distinguishes original F32 from prematurely typed-rounded momentum")
    report=dict(schema="heptatorch.typed-owned-sgd-weight-decay.actual-reference.v1",
        status="PASS_ACTUAL_TORCH_TYPED_OWNED_SGD_WEIGHT_DECAY_REFERENCE",revision=fixtures.REVISION,
        cases=len(samples),coverage=fixtures.coverage(samples),
        domain_summary=domain_summary,domain_population_sha256=fixtures.DOMAIN_SHA256,
        domain_observations=dict(bytes=domain_observations.stat().st_size,sha256=sha(domain_observations.read_bytes())),
        population_sha256=fixtures.digest(samples),observations=dict(bytes=observations.stat().st_size,sha256=sha(observations.read_bytes())),
        source_files={p.name:sha(p.read_bytes()) for p in (HERE/"cases.py",Path(__file__).resolve())},
        torch_version=str(torch.__version__),torch_git=torch.version.git_version,
        cpu_capability=torch.backends.cpu.get_cpu_capability(),wheel=custody.WHEEL,
        immutable_installed_members=before["count"],immutable_members_before_after_equal=True,
        exact_official_wheel_and_installed_members_verified=True,
        actual_torch_executed=True,native_executed=False,arithmetic_model_executed=False,
        foreach=False,fused=False,differentiable=False,gradient_installation="identity_as_strided_backward",
        original_f32_momentum_distinguishing_multiply_stages=distinguishing,
        actual_separate_mul_add_witnesses=True, maximize_values=[False,True],
        actual_negative_gradient_stages=True, negative_lr_substitution=False,
        actual_weight_decay_out_of_place_stages=True,
        process=dict(argv=sys.orig_argv,executable=sys.executable,prefix=sys.prefix),
        elapsed_seconds=time.monotonic()-started,full_pytorch_rewrite_complete=False)
    save(args.output/"report.json",report)
    print(json.dumps(report,sort_keys=True),flush=True)

if __name__=="__main__":
    main()
