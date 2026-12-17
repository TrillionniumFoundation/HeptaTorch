#!/usr/bin/env python3
"""Observe three actual F64 autograd/SGD steps with retained public aliases."""
import argparse
import hashlib
import importlib.util
import json
import math
import os
from pathlib import Path
import struct
import sys
import traceback

HERE = Path(__file__).resolve().parent
STEPS = 3


def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def dump(path, value):
    path.write_text(json.dumps(value, sort_keys=True, indent=2) + "\n")


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def population():
    cases = []
    values = [0.5, -0.25, 0.125, -0.75, 1.25, 0.1, -0.1, 2.0]
    seeds = [0.25, -0.5, 0.75, 1.0, -0.125, 0.3, -0.3, 0.625]

    def case(name, shape, mode="clone", lr_word=0x3d000000, parameter=None, gradient=None):
        count = math.prod(shape)
        cases.append(dict(name=name, shape=shape, mode=mode, lr_word=lr_word,
                          parameter=[values[i % len(values)] for i in range(count)] if parameter is None else parameter,
                          gradient=[seeds[i % len(seeds)] for i in range(count)] if gradient is None else gradient))

    for shape in ([], [0], [1], [3], [4], [7], [8], [9], [16], [17], [32], [2, 2], [1, 2, 2], [1, 1, 2, 2]):
        case("clone-" + "x".join(map(str, shape or [1])) + ("-scalar" if not shape else ""), shape)
    for shape in ([1], [4], [8], [16]):
        n = math.prod(shape)
        # All words are exactly representable, including the binary32 rate.
        case("fused-n" + str(n), shape, lr_word=0x3f7fffff,
             parameter=[1.0 - 2.0 ** -24 + 2.0 ** -40] * n,
             gradient=[1.0 + 2.0 ** -40] * n)
    for n in (1, 4):
        for lr_word in (0, 0x80000000):
            case("signed-zero-n" + str(n) + "-lr" + hex(lr_word), [n], lr_word=lr_word,
                 parameter=[-0.0] * n, gradient=[1.0] * n)
    for mode in ("mm", "sigmoid_mm"):
        for shape in ([2, 2], [1, 2, 2], [1, 1, 2, 2]):
            case(mode + "-" + "x".join(map(str, shape)), shape, mode=mode)
    for n in (1, 4, 8, 16):
        case("nonfinite-n" + str(n), [n], parameter=[float("inf"), float("-inf"), float("nan"), 0.0][:n]
             if n <= 4 else [float("inf"), float("-inf"), float("nan"), 0.0] * (n // 4),
             gradient=[float("inf"), 1.0, 0.0, float("nan")][:n]
             if n <= 4 else [float("inf"), 1.0, 0.0, float("nan")] * (n // 4))
    return cases


def observe(t):
    return dict(dtype=4, element_size=t.element_size(), shape=list(t.shape), strides=list(t.stride()),
                numel=t.numel(), storage_bytes=t.untyped_storage().nbytes(), storage_offset=t.storage_offset(),
                version=t._version, requires_grad=t.requires_grad, is_leaf=t.is_leaf, is_view=t._is_view(),
                retains_grad=t.retains_grad, logical_hex=t.detach().contiguous().numpy().tobytes().hex(),
                storage_hex=bytes(t.untyped_storage()).hex())


def reference_case(torch, spec):
    parameter = torch.tensor(spec["parameter"], dtype=torch.float64).reshape(spec["shape"]).clone().requires_grad_(True)
    alias = parameter.detach()
    seed = torch.tensor(spec["gradient"], dtype=torch.float64).reshape(spec["shape"]).clone()
    lr = struct.unpack("<f", struct.pack("<I", spec["lr_word"]))[0]
    optimizer = torch.optim.SGD([parameter], lr=lr, momentum=0, weight_decay=0, foreach=False, fused=False)
    authority = (parameter._cdata, parameter.untyped_storage()._cdata)
    row = dict(name=spec["name"], initial=observe(parameter), initial_alias=observe(alias), steps=[], held=[])
    optimizer.step()
    row["without_gradient"] = observe(parameter)
    held = []
    for step in range(STEPS):
        optimizer.zero_grad(set_to_none=True)
        u = parameter.sigmoid() if spec["mode"] == "sigmoid_mm" else parameter.clone()
        u.retain_grad()
        graph = dict(unary=u)
        if spec["mode"].endswith("mm"):
            width = spec["shape"][-1]
            y = u @ torch.eye(width, dtype=torch.float64)
            y.retain_grad()
            graph["matmul"] = y
        else:
            y = u
        y.backward(seed)
        gradient = parameter.grad
        assert gradient is not None
        held.append(gradient)
        item = dict(step=step, forward={name: observe(t) for name, t in graph.items()}, gradient=observe(gradient),
                    retained={name: observe(t.grad) for name, t in graph.items()})
        optimizer.step()
        item.update(updated=observe(parameter), alias=observe(alias), gradient_after=observe(gradient),
                    authority_unchanged=authority == (parameter._cdata, parameter.untyped_storage()._cdata),
                    gradient_object_unchanged=parameter.grad is gradient)
        assert item["authority_unchanged"] and item["gradient_object_unchanged"]
        assert parameter._version == step + 1 and alias._version == step + 1
        row["steps"].append(item)
    row["held"] = [observe(t) for t in held]
    row["status"] = "PASS"
    return row


def reference(args):
    assert "torch" not in sys.modules and __debug__
    source = args.oracle_root.resolve() / "tests/pytorch_oracle.py"
    original = source.read_bytes()
    old_argv, old_cwd = list(sys.argv), Path.cwd()
    try:
        os.chdir(args.oracle_root)
        sys.argv = [str(source), str(args.output / "unused-native"), str(args.output / "provenance-failure.json"),
                    str(args.oracle_root.resolve() / "compatibility/pytorch-oracle-lock.json")]
        oracle = load(source, "f64_sgd_original_oracle")
    finally:
        os.chdir(old_cwd)
        sys.argv = old_argv
    assert len(oracle.CHECKS) == 11 and all(oracle.CHECKS.values()) and oracle.ROWS == []
    torch = oracle.torch
    assert torch.backends.cpu.get_cpu_capability() == "AVX2" and torch.get_num_threads() == 1
    cases_raw = (HERE / "cases.json").read_bytes()
    cases = json.loads(cases_raw)["cases"]
    rows = [reference_case(torch, spec) for spec in cases]
    assert source.read_bytes() == original and (HERE / "cases.json").read_bytes() == cases_raw
    report = dict(schema="heptatorch.f64-sgd-application.reference.v1", status="PASS", cases=len(rows), rows=rows,
                  original_oracle=pin(original), provenance=oracle.PROVENANCE, case_source=pin(cases_raw),
                  actual_Torch_executed=True, native_executed=False, full_pytorch_rewrite_complete=False)
    dump(args.output / "report.json", report)
    print(json.dumps(dict(status="PASS", cases=len(rows), steps=STEPS)), flush=True)


def native_case(binary, output, spec, wanted, modules):
    wire, memory, lifetime, probe = modules
    n = probe.Observer(binary, output, wire, memory, lifetime)
    handles, held = [], []
    row = dict(name=spec["name"], status="FAIL", differences=[], error=None, phase="create", steps=[])

    def add(h):
        if h and h not in handles:
            handles.append(h)
        return h

    def create(shape, values, requires=False):
        h, _ = n.create(dict(dtype=4, shape=shape, values=values, requires=int(requires)))
        return add(h)

    def snapshot(h):
        result = n.tensor(h)
        words = result.pop("node_words")
        return result, (h, int(words[27], 16), int(words[28], 16))

    def compare(actual, expected, context):
        if actual != expected:
            if isinstance(actual, dict) and isinstance(expected, dict):
                for key in sorted(set(actual) | set(expected)):
                    if actual.get(key) != expected.get(key):
                        row["differences"].append(dict(context=context, field=key, actual=actual.get(key), expected=expected.get(key)))
            else:
                row["differences"].append(dict(context=context, actual=actual, expected=expected))

    def observe_native(h, expected, context):
        actual, _ = snapshot(h)
        compare(actual, expected, context)
        return actual

    def release(h):
        n.one((41, h))
        handles.remove(h)

    try:
        parameter = create(spec["shape"], spec["parameter"], True)
        alias = add(n.one((19, parameter))["value"])
        seed = create(spec["shape"], spec["gradient"])
        initial, authority = snapshot(parameter)
        compare(initial, wanted["initial"], "initial")
        observe_native(alias, wanted["initial_alias"], "initial-alias")
        before = lifetime.capture(memory, n.after["bytes"])
        row["phase"] = "sgd-without-gradient"
        absent_before = n.after["bytes"]
        assert n.one((9, parameter, spec["lr_word"]))["value"] == 1
        compare(pin(n.after["bytes"]), pin(absent_before), "absent-gradient/whole-Owner-unchanged")
        observe_native(parameter, wanted["without_gradient"], "without-gradient")
        for step in range(STEPS):
            row["phase"] = "step" + str(step) + "/clear"
            assert n.one((92, parameter, 0))["value"] == 1
            row["phase"] = "step" + str(step) + "/forward"
            u = add(n.one((3, 14, parameter) if spec["mode"] == "sigmoid_mm" else (18, parameter))["value"])
            assert n.one((93, u))["value"] == 1
            graph = dict(unary=u)
            graph_handles = [u]
            if spec["mode"].endswith("mm"):
                width = spec["shape"][-1]
                eye = create([width, width], [float(i == j) for i in range(width) for j in range(width)])
                graph_handles.append(eye)
                y = add(n.one((32, u, eye))["value"])
                graph_handles.append(y)
                assert n.one((93, y))["value"] == 1
                graph["matmul"] = y
            else:
                y = u
            row["phase"] = "step" + str(step) + "/backward"
            assert n.one((57, y, seed, 0))["value"] == 1
            expected = wanted["steps"][step]
            item = dict(step=step, forward={}, retained={})
            for name, h in graph.items():
                item["forward"][name] = observe_native(h, expected["forward"][name], f"step{step}/forward/{name}")
                g = add(n.one((91, h))["value"])
                assert g
                item["retained"][name] = observe_native(g, expected["retained"][name], f"step{step}/retained/{name}")
                release(g)
            gradient = add(n.one((91, parameter))["value"])
            assert gradient
            held.append(gradient)
            item["gradient"] = observe_native(gradient, expected["gradient"], f"step{step}/gradient")
            for h in reversed(graph_handles):
                release(h)
            row["phase"] = "step" + str(step) + "/sgd"
            assert n.one((9, parameter, spec["lr_word"]))["value"] == 1
            item["updated"] = observe_native(parameter, expected["updated"], f"step{step}/updated")
            item["alias"] = observe_native(alias, expected["alias"], f"step{step}/alias")
            item["gradient_after"] = observe_native(gradient, expected["gradient_after"], f"step{step}/gradient-after")
            _, current_authority = snapshot(parameter)
            compare(current_authority, authority, f"step{step}/parameter-authority")
            compare(n.one((91, parameter))["value"], gradient, f"step{step}/gradient-object")
            row["steps"].append(item)
        row["held"] = [observe_native(h, wanted["held"][i], "held/" + str(i)) for i, h in enumerate(held)]
        row["phase"] = "release"
        while handles:
            release(handles[-1])
        assert n.one((53,))["value"] == 1
        row["complete_owner_lifetime"] = lifetime.finish(memory, n.after["bytes"], before)
        row["status"] = "PASS" if not row["differences"] else "FAIL"
    except BaseException:
        row["error"] = traceback.format_exc()
    finally:
        for h in reversed(handles):
            try:
                n.one((41, h))
            except BaseException:
                row.setdefault("cleanup_errors", []).append(traceback.format_exc())
                break
        try:
            n.finish()
        except BaseException:
            row["finish_error"] = traceback.format_exc()
            row["status"] = "FAIL"
        row.update(frames=len(n.frames), complete_owner_endpoints=2 * len(n.frames),
                   native_exit_code=n.s.exit_code, actual_native_pid=n.s.pid)
    return row


def native(args):
    assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
    source = (args.build / "runtime.hepta").read_bytes()
    image = (args.build / "heptatorch").read_bytes()
    build_raw = (args.build / "build.json").read_bytes()
    build = json.loads(build_raw)
    assert build["status"] == "PASS_NATIVE_BUILD_ONLY"
    assert pin(source)["sha256"] == build["source_sha256"] == args.source_sha256
    assert pin(image)["sha256"] == build["native_sha256"]
    cases_raw = (HERE / "cases.json").read_bytes()
    cases = json.loads(cases_raw)["cases"]
    reference_raw = args.reference.read_bytes()
    ref = json.loads(reference_raw)
    assert ref["status"] == "PASS" and ref["cases"] == len(cases) and ref["case_source"] == pin(cases_raw)
    assert len(ref["provenance"]["checks"]) == 11 and all(ref["provenance"]["checks"].values())
    support = args.repo / "tests/f64_clone_input_matmul54_native_v1"
    support_pins = {p.name: pin(p.read_bytes()) for p in support.glob("*.py")}
    modules = [load(support / (name + ".py"), "f64_sgd_application_" + name)
               for name in ("protocol", "memory", "lifetime", "probe")]
    _CURRENT_REPLAY_INSTALL(modules, args)
    selected = set(range(len(cases))) if not args.indices else {int(x) for x in args.indices.split(",")}
    assert selected and all(0 <= i < len(cases) for i in selected)
    rows = []
    for i in sorted(selected):
        row = native_case(args.build / "heptatorch", args.output / str(i), cases[i], ref["rows"][i], modules)
        rows.append(row)
        print(json.dumps(dict(index=i, name=row["name"], status=row["status"], phase=row["phase"],
                              differences=len(row["differences"]), error=row["error"])), flush=True)
    assert "torch" not in sys.modules and args.reference.read_bytes() == reference_raw
    assert (HERE / "cases.json").read_bytes() == cases_raw
    assert {p.name: pin(p.read_bytes()) for p in support.glob("*.py")} == support_pins
    assert (args.build / "runtime.hepta").read_bytes() == source and (args.build / "heptatorch").read_bytes() == image
    failed = [row["name"] for row in rows if row["status"] != "PASS"]
    report = dict(schema="heptatorch.f64-sgd-application.complete-raw-replay.v1", status="FAIL" if failed else "PASS",
                  cases=len(rows), full_population=len(cases), selected_indices=sorted(selected), rows=rows, failed=failed,
                  source=pin(source), native=pin(image), build=pin(build_raw), fixed_reference=pin(reference_raw),
                  case_source=pin(cases_raw), support=support_pins, native_executed=False, Torch_executed=False,
                  frames=sum(row["frames"] for row in rows),
                  complete_owner_endpoints=sum(row["complete_owner_endpoints"] for row in rows),
                  full_pytorch_rewrite_complete=False)
    dump(args.output / "report.json", report)
    print(json.dumps({k: report[k] for k in ("status", "cases", "failed", "frames", "complete_owner_endpoints")}), flush=True)
    return int(bool(failed))


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--mode", choices=("reference", "native", "generate"), required=True)
    parser.add_argument("--repo", type=Path)
    parser.add_argument("--oracle-root", type=Path)
    parser.add_argument("--build", type=Path)
    parser.add_argument("--source-sha256")
    parser.add_argument("--reference", type=Path)
    parser.add_argument("--output", type=Path)
    parser.add_argument("--indices")
    args = parser.parse_args()
    if args.mode == "generate":
        path = HERE / "cases.json"
        assert not path.exists()
        dump(path, dict(schema="heptatorch.f64-sgd-application.cases.v1", steps=STEPS, cases=population()))
        return 0
    args.output = args.output.resolve()
    args.output.mkdir(parents=True, exist_ok=False)
    if args.mode == "reference":
        reference(args)
        return 0
    args.repo, args.build = args.repo.resolve(), args.build.resolve()
    return native(args)


if __name__ == "__main__":
    raise SystemExit(main())
