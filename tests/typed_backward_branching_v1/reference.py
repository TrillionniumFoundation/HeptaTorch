#!/usr/bin/env python3
"""Observe actual PyTorch branching as_strided backward in an isolated process."""
import argparse
import hashlib
import itertools
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import scenarios as S


def make(torch, desc):
    raw = bytearray(S.quarter_bytes(desc["data"], desc["dtype"]))
    dtype = {5: torch.float16, 6: torch.bfloat16}[desc["dtype"]]
    return torch.as_strided(torch.frombuffer(raw, dtype=dtype), desc["shape"],
                           desc["strides"], desc["offset"]).detach()


def snapshot(value, dtype):
    raw = bytes(value.untyped_storage())
    shape, step = list(value.shape), list(value.stride())
    offset = value.storage_offset()
    data = b"".join(raw[2 * (offset + sum(i * s for i, s in zip(ix, step))):
                        2 * (offset + sum(i * s for i, s in zip(ix, step))) + 2]
                    for ix in itertools.product(*(range(n) for n in shape)))
    return dict(dtype=dtype, shape=shape, strides=step, numel=value.numel(),
                storage_offset_elements=offset, storage_elements=len(raw) // 2,
                version=value._version, requires_grad=int(value.requires_grad),
                is_view=int(value._is_view()), has_base=int(value._base is not None), logical_hex=data.hex())


def observe(torch, spec):
    values = {"base": make(torch, spec["base"]).requires_grad_(True)}
    for name, desc in spec["views"].items():
        values[name] = torch.as_strided(values[desc["parent"]], desc["shape"], desc["strides"], desc["offset"])
    values.update({name: make(torch, desc) for name, desc in spec["seeds"].items()})
    active = None
    gradient_count = 0
    events = []

    def leaf():
        if "base" in values:
            return values["base"]
        for name in spec["views"]:
            if name in values:
                return values[name]._base
        return None

    def record(label):
        base = leaf()
        binding = None
        if base is not None and base.grad is not None:
            matches = [name for name, value in values.items() if value is base.grad]
            S.need(matches == [active], "actual leaf gradient retains its published identity")
            binding = active
        events.append(dict(label=label, images={name: snapshot(value, spec["dtype"]) for name, value in values.items()},
                           leaf_grad_role=binding))

    record("initial")
    for index, action in enumerate(S.steps(spec)):
        kind, name, *rest = action
        if kind == "backward":
            values[name].backward(values[rest[0]], retain_graph=True)
            if active is None:
                active = "grad" + str(gradient_count)
                gradient_count += 1
                values[active] = leaf().grad
            S.need(leaf().grad is values[active], "same actual gradient across sibling backward")
        elif kind == "reject_shape":
            before = {n: snapshot(v, spec["dtype"]) for n, v in values.items()}
            try:
                values[name].backward(values[rest[0]], retain_graph=True)
            except RuntimeError:
                pass
            else:
                raise AssertionError("actual Torch must reject a different seed shape")
            S.need(before == {n: snapshot(v, spec["dtype"]) for n, v in values.items()}, "Torch shape error has no tensor side effects")
        elif kind == "clear":
            values["base"].grad = None
            active = None
        elif kind == "release":
            del values[name]
        record(f"{index:02d}-{kind}-{name}")
    S.need(not values and leaf() is None, "all actual public tensor objects released")
    return dict(name=spec["name"], events=events)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    S.need(__debug__, "assertions enabled")
    import torch
    torch.set_num_threads(1)
    torch.set_num_interop_threads(1)
    rows = [observe(torch, spec) for spec in S.specs()]
    report = dict(schema="heptatorch.typed-backward-branching.reference.v1", status="PASS_ACTUAL_TORCH_REFERENCE",
                  torch_version=torch.__version__, torch_git=torch.version.git_version,
                  torch_cuda=torch.version.cuda, python=sys.executable, torch_path=torch.__file__,
                  torch_module_sha256=hashlib.sha256(Path(torch.__file__).read_bytes()).hexdigest(),
                  cases=len(rows), observations=rows, actual_torch_executed=True,
                  original148_installation_custody_claimed=False)
    with args.output.open("x") as stream:
        json.dump(report, stream, indent=2, sort_keys=True, allow_nan=False)
        stream.write("\n")
    print(json.dumps(dict(status=report["status"], torch_version=report["torch_version"], cases=len(rows))))


if __name__ == "__main__":
    main()
