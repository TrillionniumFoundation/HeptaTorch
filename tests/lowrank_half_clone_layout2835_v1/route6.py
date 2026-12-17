#!/usr/bin/env python3
"""Small differential diagnostic for ordinary Half clone after typed layouts/views."""
import argparse
import hashlib
import importlib.util
import itertools
import json
import math
from pathlib import Path
import struct
import traceback


def save(path, value):
    path.write_text(json.dumps(value, sort_keys=True, indent=2) + "\n")


def module(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    value = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(value)
    return value


def cases():
    for dtype in (5, 6):
        for name, shape, strides, offset, storage, view in (
            ("dense-permutation", [2, 3], [1, 2], 0, 6, None),
            ("positive-holes", [2, 3], [8, 2], 1, 16, None),
            ("true-view", [2, 3], [3, 1], 0, 6,
             dict(shape=[3, 2], strides=[1, 3], offset=0)),
        ):
            yield dict(name=f"d{dtype}-{name}", dtype=dtype, shape=shape,
                       strides=strides, offset=offset, storage=storage, view=view)


def encode(dtype, value):
    if dtype == 5:
        return struct.pack("<e", value)
    return struct.pack("<I", struct.unpack("<I", struct.pack("<f", value))[0] >> 16)[:2]


def storage_bytes(case):
    raw = bytearray(b"\x55\x35" * case["storage"])
    for i, coords in enumerate(itertools.product(*(range(x) for x in case["shape"]))):
        at = case["offset"] + sum(c * s for c, s in zip(coords, case["strides"]))
        raw[2 * at:2 * at + 2] = encode(case["dtype"], i + 1)
    return bytes(raw)


def geometry(dtype, shape, strides, offset, storage):
    fields = [dtype, len(shape), offset, storage, *shape, *strides]
    return struct.pack("<" + "Q" * len(fields), *fields)


def torch_run(out):
    import torch
    torch.set_num_threads(1)
    torch.set_num_interop_threads(1)
    def observation(t):
        return dict(shape=list(t.shape), strides=list(t.stride()),
                    offset=t.storage_offset(), version=t._version,
                    hex=bytes(t.detach().contiguous().reshape(-1).view(torch.uint8).tolist()).hex(),
                    storage_hex=bytes(t.untyped_storage()).hex())
    rows = []
    for case in cases():
        dtype = torch.float16 if case["dtype"] == 5 else torch.bfloat16
        raw = storage_bytes(case)
        backing = torch.tensor(list(struct.unpack("<" + "H" * (len(raw) // 2), raw)), dtype=torch.uint16).view(dtype)
        leaf = torch.as_strided(backing, case["shape"], case["strides"], case["offset"]).detach().requires_grad_()
        view = case["view"]
        current = leaf if view is None else torch.as_strided(leaf, view["shape"], view["strides"], view["offset"])
        result = current.clone(memory_format=torch.preserve_format)
        result.retain_grad()
        seed = torch.arange(1, result.numel() + 1, dtype=torch.float32).to(dtype).reshape(result.shape)
        result.backward(seed)
        rows.append(dict(case=case, clone=observation(result), leaf_gradient=observation(leaf.grad),
                         clone_gradient=observation(result.grad), seed=observation(seed)))
    report = dict(torch_version=str(torch.__version__), torch_git=torch.version.git_version,
                  rows=rows, actual_Torch_executed=True, complete_fixed_environment_verified=False)
    save(out / "reference.json", report)
    print(json.dumps(dict(cases=len(rows), torch_version=str(torch.__version__))), flush=True)


def native_run(binary, helpers, reference, out):
    probe = module(helpers / "probe.py", "probe")
    wire = module(helpers / "protocol.py", "wire")
    memory = module(helpers / "memory.py", "memory")
    life = module(helpers / "lifetime.py", "life")
    expected = json.loads(reference.read_bytes())
    assert [x["case"] for x in expected["rows"]] == list(cases())
    rows = []
    for case, wanted in zip(cases(), expected["rows"]):
        ob = probe.Observer(binary, out / case["name"], wire, memory, life)
        row = dict(case=case, stages=[], failures=[], observations={})
        handles = []
        def request(command, label):
            status, records = ob.issue(wire.packet([command]), label)
            row["stages"].append(dict(label=label, status=status, records=[dict(opcode=r["opcode"], value=r["value"]) for r in records]))
            if status:
                raise RuntimeError(f"{label}: native status {status}")
            assert len(records) == 1
            return records[0]["value"]
        def own(value):
            if value not in handles:
                handles.append(value)
            return value
        def observation(token):
            observed = ob.tensor(token)
            return dict(shape=observed["shape"], strides=observed["strides"],
                        offset=observed["storage_offset"], version=observed["version"],
                        hex=observed["logical_hex"], storage_hex=observed["storage_hex"])
        try:
            raw = storage_bytes(case)
            geo = geometry(case["dtype"], case["shape"], case["strides"], case["offset"], case["storage"])
            leaf = own(request((147, 1, 1, wire.Payload(geo), len(geo), wire.Payload(raw), len(raw), 0), "typed-leaf"))
            request((202, 1, 1, leaf), "enable-grad")
            current = leaf
            view = case["view"]
            if view:
                geo = geometry(case["dtype"], view["shape"], view["strides"], view["offset"], case["storage"])
                current = own(request((211, 1, 1, leaf, wire.Payload(geo), len(geo), 0, 0), "typed-view"))
            result = own(request((18, current), "normal-clone"))
            request((93, result), "normal-retain")
            row["observations"]["clone"] = observation(result)
            shape = case["shape"] if not view else view["shape"]
            seed, created = ob.create(dict(dtype=case["dtype"], shape=shape, requires=0, values=list(range(1, math.prod(shape) + 1))))
            for token in created:
                own(token)
            request((57, result, seed, 0), "normal-backward")
            for label, target in (("leaf_gradient", leaf), ("clone_gradient", result)):
                gradient = own(request((91, target), "normal-get-" + label))
                assert gradient != 0
                row["observations"][label] = observation(gradient)
            for label in ("clone", "leaf_gradient", "clone_gradient"):
                if row["observations"][label] != wanted[label]:
                    row["failures"].append(dict(label=label, expected=wanted[label], observed=row["observations"][label]))
            request((53,), "full-owner-audit")
        except BaseException:
            row["error"] = traceback.format_exc()
        finally:
            for token in reversed(handles):
                try:
                    request((41, token), "release")
                except BaseException:
                    row.setdefault("cleanup_errors", []).append(traceback.format_exc())
                    break
            try:
                request((53,), "final-owner-audit")
            except BaseException:
                row.setdefault("cleanup_errors", []).append(traceback.format_exc())
            ob.finish()
            row.update(frames=len(ob.frames), owner_endpoints=2 * len(ob.frames), native_exit_code=ob.s.exit_code)
            row["status"] = "PASS" if not row.get("error") and not row["failures"] and not row.get("cleanup_errors") else "FAIL"
            save(out / case["name"] / "result.json", row)
            rows.append(row)
            print(json.dumps(dict(name=case["name"], status=row["status"], stages=row["stages"][:6], failures=row["failures"], error=row.get("error"))), flush=True)
    report = dict(rows=rows, binary_sha256=hashlib.sha256(binary.read_bytes()).hexdigest(),
                  reference_sha256=hashlib.sha256(reference.read_bytes()).hexdigest(),
                  actual_native_executed=True, full_pytorch_rewrite_complete=False)
    save(out / "report.json", report)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--mode", choices=("reference", "native"), required=True)
    p.add_argument("--output", type=Path, required=True)
    p.add_argument("--binary", type=Path)
    p.add_argument("--helpers", type=Path)
    p.add_argument("--reference", type=Path)
    a = p.parse_args()
    a.output.mkdir(parents=True, exist_ok=False)
    if a.mode == "reference":
        torch_run(a.output)
    else:
        native_run(a.binary, a.helpers, a.reference, a.output)


if __name__ == "__main__":
    main()
