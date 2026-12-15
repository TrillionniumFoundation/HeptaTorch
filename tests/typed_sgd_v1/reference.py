#!/usr/bin/env python3
"""Collect exact raw16 SGD observations using the fixed official CPU Torch."""
import argparse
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
        need(math.prod(shape) == 0, "only empty tensors have no raw words")
        return torch.empty(shape, dtype=dtype)
    return torch.frombuffer(raw, dtype=dtype).reshape(shape).clone()


def snapshot(value, dtype):
    physical = bytes(value.untyped_storage())
    shape, strides = list(value.shape), list(value.stride())
    logical = bytearray()
    for coordinates in itertools.product(*(range(extent) for extent in shape)):
        at = 2 * (value.storage_offset() + sum(index * step for index, step in zip(coordinates, strides)))
        need(0 <= at <= len(physical) - 2, "each actual logical element is in physical storage")
        logical.extend(physical[at:at + 2])
    return dict(dtype=dtype, shape=shape, strides=strides, offset=value.storage_offset(),
        numel=value.numel(), storage_bytes=len(physical), physical_hex=physical.hex(),
        logical_hex=logical.hex(), version=value._version, requires_grad=value.requires_grad,
        is_leaf=value.is_leaf, is_view=value._is_view(), has_base=value._base is not None)


def execute(torch, sample, fixtures):
    code = sample["dtype"]
    dtype = {5: torch.float16, 6: torch.bfloat16}[code]
    parameter = torch.nn.Parameter(tensor(torch, dtype, sample["shape"], sample["parameter_raw16"]))
    alias = parameter.as_strided(sample["shape"], sample["strides"], sample["offset"])
    optimizer = torch.optim.SGD([parameter], lr=fixtures.f32_value(sample["lr_f32_bits"]),
        momentum=0.0, dampening=0.0, weight_decay=0.0, nesterov=False, maximize=False,
        foreach=False, fused=False)
    kept_gradients = []
    events = []
    initial_parameter_identity = parameter._cdata
    initial_storage_identity = parameter.untyped_storage()._cdata

    def event(label):
        gradient = parameter.grad
        images = dict(parameter=snapshot(parameter, code), alias=snapshot(alias, code),
                      gradient=None if gradient is None else snapshot(gradient, code),
                      retained_gradients=[snapshot(value, code) for value in kept_gradients])
        relations = dict(parameter_identity_stable=parameter._cdata == initial_parameter_identity,
            parameter_storage_stable=parameter.untyped_storage()._cdata == initial_storage_identity,
            alias_is_distinct_tensor=alias._cdata != parameter._cdata,
            alias_shares_parameter_storage=alias.untyped_storage()._cdata == parameter.untyped_storage()._cdata,
            alias_shares_parameter_version=alias._version == parameter._version,
            current_gradient_index=None if gradient is None else next(i for i,g in enumerate(kept_gradients) if g is gradient),
            gradient_storage_independent=True if gradient is None else gradient.untyped_storage()._cdata != parameter.untyped_storage()._cdata,
            retained_gradients_have_distinct_storage=len({g.untyped_storage()._cdata for g in kept_gradients}) == len(kept_gradients),
            optimizer_retains_exact_parameter=optimizer.param_groups[0]["params"][0] is parameter,
            optimizer_state_entries=len(optimizer.state))
        need(all(relations[key] for key in ("parameter_identity_stable", "parameter_storage_stable",
            "alias_is_distinct_tensor", "alias_shares_parameter_storage", "alias_shares_parameter_version",
            "gradient_storage_independent", "retained_gradients_have_distinct_storage", "optimizer_retains_exact_parameter")),
            "actual independent SGD identity relationships")
        events.append(dict(label=label, images=images, relationships=relations))

    event("initial")
    before = snapshot(parameter, code)
    optimizer.step()
    need(snapshot(parameter, code) == before, "actual None-gradient step leaves parameter untouched")
    event("initial-none-step")
    for index, raw_hex in enumerate(sample["gradient_raw16"]):
        # Match the native 220/221-bound gradient origin, including its Version.
        # Direct .grad assignment has different metadata and is a separate API.
        optimizer.zero_grad(set_to_none=True)
        physical = bytearray(b"\x55\x35" * (2 * sample["count"] + 1))
        data = bytes.fromhex(raw_hex)
        for at in range(sample["count"]):
            physical[2 * (1 + 2 * at):2 * (2 + 2 * at)] = data[2 * at:2 * at + 2]
        seed = torch.frombuffer(physical, dtype=dtype).as_strided(
            sample["shape"], [2] + [1] * (sample["rank"] - 1), 1)
        backward_view = parameter.as_strided(sample["shape"], sample["strides"], 0)
        backward_view.backward(seed, retain_graph=True)
        gradient = parameter.grad
        need(gradient is not None and snapshot(gradient, code)["logical_hex"] == raw_hex,
             "actual identity-view backward installs the complete original gradient raw16")
        kept_gradients.append(gradient)
        del backward_view, seed, physical
        event(f"before-update-{index}")
        before_gradients = [snapshot(value, code) for value in kept_gradients]
        optimizer.step()
        need([snapshot(value, code) for value in kept_gradients] == before_gradients,
            "actual plain SGD leaves every current and retained gradient unchanged")
        event(f"after-update-{index}")
    optimizer.zero_grad(set_to_none=True)
    need(parameter.grad is None, "actual optimizer clears the binding with set_to_none=True")
    event("cleared-gradient")
    before = snapshot(parameter, code)
    optimizer.step()
    need(snapshot(parameter, code) == before, "actual final None-gradient step leaves parameter untouched")
    event("final-none-step")
    return dict(id=sample["id"], input=sample, input_sha256=fixtures.digest(sample),
        status="OBSERVED_ACTUAL_TORCH_SGD", events=events, actual_torch_executed=True,
        optimizer="torch.optim.SGD", foreach=False, fused=False)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--wheel", type=Path, required=True)
    args = parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.dont_write_bytecode, "use isolated Python -I -B")
    args.output.mkdir(parents=True, exist_ok=False)
    started = time.monotonic()
    fixtures = module(HERE / "cases.py", "typed_sgd_fixed_inputs")
    custody = module(ROOT / "tests/unified_owned_sgd_v1/gate_support.py", "typed_sgd_official_custody")
    inputs = custody.Inputs()
    for path in (Path(__file__).resolve(), HERE / "cases.py", ROOT / "tests/unified_owned_sgd_v1/gate_support.py"):
        inputs.read(path)
    for name in ("OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS"):
        os.environ[name] = "1"
    torch, helper, anchor, before = custody.actual_torch(inputs, args.wheel.absolute())
    save(args.output / "installed-before.json", before)
    sources = {p.name: sha(p.read_bytes()) for p in (HERE / "cases.py", Path(__file__).resolve())}
    rows = fixtures.cases()
    need(fixtures.FROZEN_SHA256 and fixtures.digest(rows) == fixtures.FROZEN_SHA256, "entire frozen raw16 input population")
    observations = args.output / "observations.jsonl.gz"
    with gzip.open(observations, "wt") as stream:
        for index, sample in enumerate(rows):
            result = execute(torch, sample, fixtures)
            stream.write(json.dumps(result, sort_keys=True, separators=(",", ":"), allow_nan=False) + "\n")
            if (index + 1) % 20 == 0:
                print(json.dumps(dict(stage="actual-typed-sgd", cases=index + 1)), flush=True)
    after = helper.installed_members(torch, anchor)
    save(args.output / "installed-after.json", after)
    need(before == after, "every immutable installed official Torch member unchanged")
    inputs.recheck()
    report = dict(schema="heptatorch.typed-sgd.actual-reference.v2", status="PASS_ACTUAL_TORCH_PLAIN_SGD_REFERENCE",
        revision=fixtures.REVISION, reference_revision="typed-sgd-backward-grad-r2",
        gradient_installation="identity_as_strided_backward", direct_gradient_assignment_qualified=False,
        cases=len(rows), coverage=fixtures.coverage(rows),
        population_sha256=fixtures.digest(rows), observations=dict(bytes=observations.stat().st_size, sha256=sha(observations.read_bytes())),
        source_files=sources, torch_version=str(torch.__version__), torch_git=torch.version.git_version,
        cpu_capability=torch.backends.cpu.get_cpu_capability(), wheel=custody.WHEEL,
        immutable_installed_members=before["count"], immutable_members_before_after_equal=True,
        exact_official_wheel_and_installed_members_verified=True,
        actual_torch_executed=True, native_executed=False, arithmetic_model_executed=False,
        foreach=False, fused=False, momentum=False, weight_decay=False, nesterov=False,
        process=dict(argv=sys.orig_argv, executable=sys.executable, prefix=sys.prefix),
        elapsed_seconds=time.monotonic()-started, full_pytorch_rewrite_complete=False)
    save(args.output / "report.json", report)
    print(json.dumps(report, sort_keys=True), flush=True)


if __name__ == "__main__":
    main()
