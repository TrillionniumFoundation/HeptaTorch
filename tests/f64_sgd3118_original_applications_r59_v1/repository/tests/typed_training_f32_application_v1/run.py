#!/usr/bin/env python3
"""Run a fresh three-step F32 network through actual Torch and native HIA."""
import argparse
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import struct
import sys
import traceback

HERE = Path(__file__).resolve().parent
FIXTURE_SHA = "e9719317873eb160adfc5260a1515bda9cf1da8295802418c0618234f96f553b"
STEPS = 3
LR = 1 / 32
NAMES = ("x", "target", "w1", "w2")


def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def dump(path, value):
    path.write_text(json.dumps(value, sort_keys=True, indent=2) + "\n")


def load_module(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def fixture():
    raw = (HERE / "original-prereg.json").read_bytes()
    assert pin(raw)["sha256"] == FIXTURE_SHA
    plan = json.loads(raw)
    inputs = {}
    for name in NAMES:
        item = plan["inputs"][name]
        data = bytes.fromhex(item["raw_f32le_hex"])
        inputs[name] = dict(shape=item["shape"], values=list(struct.unpack("<" + "f" * (len(data) // 4), data)),
                            requires=item["requires_grad"])
    return raw, inputs, plan["before_update"]


def observe(t):
    return dict(dtype=0, element_size=t.element_size(), shape=list(t.shape), strides=list(t.stride()),
                numel=t.numel(), storage_bytes=t.untyped_storage().nbytes(), storage_offset=t.storage_offset(),
                version=t._version, requires_grad=t.requires_grad, is_leaf=t.is_leaf, is_view=t._is_view(),
                retains_grad=t.retains_grad, logical_hex=t.detach().contiguous().numpy().tobytes().hex(),
                storage_hex=bytes(t.untyped_storage()).hex())


def reference(args):
    assert "torch" not in sys.modules and __debug__
    fixture_raw, inputs, operations = fixture()
    argv, cwd = list(sys.argv), Path.cwd()
    source = args.oracle_root.resolve() / "tests/pytorch_oracle.py"
    original_raw = source.read_bytes()
    try:
        os.chdir(args.oracle_root)
        sys.argv = [str(source), str(args.output / "unused-native"), str(args.output / "provenance-failure.json"),
                    str(args.oracle_root.resolve() / "compatibility/pytorch-oracle-lock.json")]
        oracle = load_module(source, "f32_network_original_provenance")
    finally:
        os.chdir(cwd)
        sys.argv = argv
    assert len(oracle.CHECKS) == 11 and all(oracle.CHECKS.values()) and oracle.ROWS == []
    torch = oracle.torch
    assert torch.backends.cpu.get_cpu_capability() == "AVX2" and torch.get_num_threads() == 1
    torch.use_deterministic_algorithms(True)
    roots = {name: torch.tensor(item["values"], dtype=torch.float32).reshape(item["shape"]).clone()
             .requires_grad_(item["requires"]) for name, item in inputs.items()}
    original_ids = {name: (t._cdata, t.untyped_storage()._cdata) for name, t in roots.items()}
    optimizer = torch.optim.SGD([roots["w1"], roots["w2"]], lr=LR, momentum=0,
                                weight_decay=0, foreach=False, fused=False)
    result = dict(schema="heptatorch.f32-three-step.reference.v1", status="PASS", steps=[],
                  initial={name: observe(t) for name, t in roots.items()}, held=[],
                  fixture=pin(fixture_raw), provenance=oracle.PROVENANCE,
                  original_oracle=pin(original_raw), actual_Torch_executed=True,
                  native_executed=False, full_pytorch_rewrite_complete=False)
    held = []
    for step in range(STEPS):
        optimizer.zero_grad(set_to_none=True)
        tensors = dict(roots)
        row = dict(step=step, forward={}, gradients={}, updated={})
        for op in operations:
            a = op["command"]
            if a[0] == 32:
                t = torch.matmul(tensors[a[1]], tensors[a[2]])
            elif a[:2] == [3, 5]:
                t = torch.relu(tensors[a[2]])
            elif a[:2] == [2, 2]:
                t = tensors[a[2]] - tensors[a[3]]
            elif a[:2] == [2, 3]:
                t = tensors[a[2]] * tensors[a[3]]
            elif a[:2] == [4, 7]:
                t = torch.sum(tensors[a[2]])
            else:
                raise AssertionError(a)
            tensors[op["name"]] = t
            row["forward"][op["name"]] = observe(t)
        row["loss"] = tensors["loss"].item()
        tensors["loss"].backward()
        gradients = {name: roots[name].grad for name in ("w1", "w2")}
        row["gradients"] = {name: observe(g) for name, g in gradients.items()}
        held.extend((step, name, g) for name, g in gradients.items())
        optimizer.step()
        row["updated"] = {name: observe(t) for name, t in roots.items()}
        row["parameter_authorities_unchanged"] = all(
            (t._cdata, t.untyped_storage()._cdata) == original_ids[name] for name, t in roots.items())
        row["gradient_objects_unchanged_by_sgd"] = all(roots[name].grad is g for name, g in gradients.items())
        assert row["parameter_authorities_unchanged"] and row["gradient_objects_unchanged_by_sgd"]
        assert len(optimizer.state) == 0
        assert all(roots[name]._version == step + 1 for name in ("w1", "w2"))
        result["steps"].append(row)
    result["held"] = [dict(step=step, name=name, snapshot=observe(g)) for step, name, g in held]
    assert source.read_bytes() == original_raw and fixture()[0] == fixture_raw
    dump(args.output / "report.json", result)
    print(json.dumps(dict(status=result["status"], steps=STEPS, losses=[r["loss"] for r in result["steps"]])), flush=True)


def native(args):
    assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
    fixture_raw, inputs, operations = fixture()
    source = (args.build / "runtime.hepta").read_bytes()
    image = (args.build / "heptatorch").read_bytes()
    build_raw = (args.build / "build.json").read_bytes()
    build = json.loads(build_raw)
    assert build["status"] == "PASS_NATIVE_BUILD_ONLY"
    assert pin(source)["sha256"] == build["source_sha256"] == args.source_sha256
    assert pin(image)["sha256"] == build["native_sha256"]
    ref_raw = args.reference.read_bytes()
    ref = json.loads(ref_raw)
    assert ref["status"] == "PASS" and len(ref["steps"]) == STEPS and ref["fixture"] == pin(fixture_raw)
    assert len(ref["provenance"]["checks"]) == 11 and all(ref["provenance"]["checks"].values())
    support = args.repo / "tests/f64_clone_input_matmul54_native_v1"
    support_pins = {p.name: pin(p.read_bytes()) for p in support.glob("*.py")}
    wire, memory, lifetime, probe = [load_module(support / (name + ".py"), "f32_network_" + name)
                                      for name in ("protocol", "memory", "lifetime", "probe")]
    n = probe.Observer(args.build / "heptatorch", args.output / "native", wire, memory, lifetime)
    roots, handles, held, original_ids = {}, [], [], {}
    result = dict(schema="heptatorch.f32-three-step.native.v1", status="FAIL", steps=[], held=[],
                  differences=[], error=None, source=pin(source), native=pin(image), build=pin(build_raw),
                  reference=pin(ref_raw), fixture=pin(fixture_raw), support=support_pins,
                  actual_native_executed=True, Torch_executed=False, full_pytorch_rewrite_complete=False)

    def add(h):
        if h and h not in handles:
            handles.append(h)
        return h

    def snapshot(handle):
        raw = n.tensor(handle)
        words = raw.pop("node_words")
        return raw, (handle, int(words[27], 16), int(words[28], 16))

    def compare(actual, expected, context):
        if actual == expected:
            return
        if isinstance(actual, dict) and isinstance(expected, dict):
            for key in sorted(set(actual) | set(expected)):
                if actual.get(key) != expected.get(key):
                    result["differences"].append(dict(context=context, field=key, actual=actual.get(key), expected=expected.get(key)))
        else:
            result["differences"].append(dict(context=context, actual=actual, expected=expected))

    try:
        for name, item in inputs.items():
            h, _ = n.create(dict(dtype=0, **item))
            roots[name] = add(h)
            actual, original_ids[name] = snapshot(h)
            compare(actual, ref["initial"][name], "initial/" + name)
        before = lifetime.capture(memory, n.after["bytes"])
        for step in range(STEPS):
            for name in ("w1", "w2"):
                assert n.one((92, roots[name], 0))["value"] == 1
            tensors, graph = dict(roots), []
            row = dict(step=step, forward={}, gradients={}, updated={})
            wanted = ref["steps"][step]
            for op in operations:
                command = [tensors[v] if isinstance(v, str) else v for v in op["command"]]
                h = add(n.one(command)["value"])
                graph.append(h)
                tensors[op["name"]] = h
                actual, _ = snapshot(h)
                row["forward"][op["name"]] = actual
                compare(actual, wanted["forward"][op["name"]], f"step{step}/" + op["name"])
            n.one((7, tensors["loss"]))
            gradients = {}
            for name in ("w1", "w2"):
                g = add(n.one((91, roots[name]))["value"])
                assert g
                gradients[name] = g
                actual, _ = snapshot(g)
                row["gradients"][name] = actual
                held.append((step, name, g))
                compare(actual, wanted["gradients"][name], f"step{step}/grad/" + name)
            for h in reversed(graph):
                n.one((41, h))
                handles.remove(h)
            for name in ("w1", "w2"):
                n.one((9, roots[name], wire.bits(LR)))
            for name, h in roots.items():
                actual, authority = snapshot(h)
                row["updated"][name] = actual
                compare(actual, wanted["updated"][name], f"step{step}/updated/" + name)
                compare(authority, original_ids[name], f"step{step}/authority/" + name)
            for name, g in gradients.items():
                h = n.one((91, roots[name]))["value"]
                compare(h, g, f"step{step}/grad-object-after-sgd/" + name)
                actual, _ = snapshot(g)
                compare(actual, wanted["gradients"][name], f"step{step}/grad-after-sgd/" + name)
            result["steps"].append(row)
        for index, (step, name, g) in enumerate(held):
            actual, _ = snapshot(g)
            item = dict(step=step, name=name, snapshot=actual)
            result["held"].append(item)
            compare(item, ref["held"][index], "held-gradient/" + str(index))
        while handles:
            n.one((41, handles.pop()))
        assert n.one((53,))["value"] == 1
        result["complete_owner_lifetime"] = lifetime.finish(memory, n.after["bytes"], before)
        result["status"] = "PASS" if not result["differences"] else "FAIL"
    except BaseException:
        result["error"] = traceback.format_exc()
    finally:
        for h in reversed(handles):
            try:
                n.one((41, h))
            except BaseException:
                result.setdefault("cleanup_errors", []).append(traceback.format_exc())
                break
        try:
            n.finish()
        except BaseException:
            result["finish_error"] = traceback.format_exc()
            result["status"] = "FAIL"
        result.update(frames=len(n.frames), complete_Owner_endpoints=2 * len(n.frames),
                      native_exit_code=n.s.exit_code, actual_native_pid=n.s.pid)
        assert fixture()[0] == fixture_raw and args.reference.read_bytes() == ref_raw
        assert (args.build / "runtime.hepta").read_bytes() == source and (args.build / "heptatorch").read_bytes() == image
        assert {p.name: pin(p.read_bytes()) for p in support.glob("*.py")} == support_pins
        assert "torch" not in sys.modules
        dump(args.output / "report.json", result)
    print(json.dumps({k: result[k] for k in ("status", "frames", "complete_Owner_endpoints", "error", "differences")}), flush=True)
    return int(result["status"] != "PASS")


def main():
    p = argparse.ArgumentParser(allow_abbrev=False)
    p.add_argument("--mode", choices=("reference", "native"), required=True)
    p.add_argument("--repo", type=Path, required=True)
    p.add_argument("--oracle-root", type=Path)
    p.add_argument("--build", type=Path)
    p.add_argument("--source-sha256")
    p.add_argument("--reference", type=Path)
    p.add_argument("--output", type=Path, required=True)
    a = p.parse_args()
    a.repo = a.repo.resolve()
    a.output = a.output.resolve()
    a.output.mkdir(parents=True, exist_ok=False)
    if a.mode == "reference":
        reference(a)
        return 0
    return native(a)


if __name__ == "__main__":
    raise SystemExit(main())
