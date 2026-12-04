#!/usr/bin/env python3
"""Execute F32 floor, ceil and trunc reverse edges against pinned eager Torch."""
import argparse
import hashlib
import importlib.util
import json
import math
import os
from pathlib import Path
import resource
import struct
import sys
import traceback

HERE = Path(__file__).resolve().parent
OPERATIONS = {19: "trunc", 20: "floor", 21: "ceil"}
PINS = {
    "unified_cpu/qualify.py": "4e39fabfcdf2975b40f024420163e1af02926e98b17f9de1b95c68353ed95b8b",
    "opt_in_integral_prod/qualify.py": "63cccdb9af6dcd5d848850e0ba25c1160c3440d0c004bb0283edbd86c8e396b5",
    "opt_in_count_nonzero/lifecycle.py": "651a647df22f60576993488ffa4269f2b6beac23d92f5a19b7403516c3897ab8",
    "opt_in_count_nonzero/qualify.py": "06429cf85a2f813657443ed785e728fa99379b9125058282c62576980663c3d2",
    "opt_in_round_rne/qualify.py": "e517317bdfbbe668e0278530837fa0e36aaad083d8b9723b781e7f9fa1a5ea24",
    "opt_in_round_autograd/qualify.py": "a26d27137f8ae16bb323c6efc72c403547157dded9a8153ece0a49d87de59f8c",
    "opt_in_rounding_f32/qualify.py": "bbb6053445f2a4293347d12f7fe840611b3fa1db6a81dd632ea7a650c30d7970",
}


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def save(path, value):
    path.write_text(json.dumps(value, indent=2, sort_keys=True) + "\n")


def load(path, name, pin=None):
    if pin and sha(path.read_bytes()) != pin:
        raise ValueError("qualification dependency changed: " + str(path))
    spec = importlib.util.spec_from_file_location(name, path)
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    return result


class ReferenceBytes:
    """Retain every exact eager input/output, with byte-addressable references."""
    def __init__(self, path):
        self.path = path
        self.raw = bytearray()
        self.records = {}
        self.stream = path.open("xb")

    def put(self, raw):
        digest = sha(raw)
        if digest in self.records:
            row = self.records[digest]
            assert self.raw[row["offset"]:row["offset"] + row["bytes"]] == raw
            return row
        row = {"offset": len(self.raw), "bytes": len(raw), "sha256": digest}
        self.records[digest] = row
        self.raw.extend(raw)
        self.stream.write(raw)
        self.stream.flush()
        return row

    def finish(self):
        self.stream.close()
        assert self.path.read_bytes() == self.raw
        return {"file": self.path.name, "bytes": len(self.raw), "sha256": sha(self.raw),
                "unique_buffers": len(self.records)}


def qualify(a, common, prod, life, count, round_helper, round_ad, forward, project):
    build, build_inputs = common.admit_build(a.repository, a.build)
    parent_build, parent_inputs = common.admit_build(a.repository, a.parent_build)
    parent_source = a.parent_source.read_bytes()
    assert parent_build["source_sha256"] == project.PARENT
    assert (a.parent_build / "runtime.hepta").read_bytes() == parent_source
    source_report = project.verify(parent_source, (a.build / "runtime.hepta").read_bytes())
    _, checks = prod.observe(a.repository, a.output, a.install_report, [])
    import torch
    w = prod.load(a.repository / "tests/integer_tensor_review/wire/protocol.py", "rounding_gradient_wire", prod.WIRE)
    prod.bind(a.repository / "tests/half_logical/native.py", prod.OWNER)
    sys.path.insert(0, str(a.repository / "tests"))
    from half_logical.native import Memory
    references = ReferenceBytes(a.output / "reference.buffers.bin")

    def eager(raw, shape, grad=False):
        return round_helper.tensor(torch, 0, shape, raw).requires_grad_(grad)

    def create(s, raw, shape, grad=False):
        return prod.create(w, s, 0, shape, raw, int(grad))

    def new_session(name, parent=False):
        selected = a.parent_build if parent else a.build
        s = w.Session(selected / "heptatorch", directory=a.output / name)
        count.initialize(prod, w, s, Memory, life)
        return s

    def read(s, token, n):
        row = s.run([(39, token, 0, n)])[0]
        assert row["value"] == n
        return row["payload"]

    def gradient(s, token, expected):
        assert expected is not None and s.run([(59, token)])[0]["value"] == 1
        actual = s.run([(11, token)])[0]
        wanted = bytes(expected.contiguous().untyped_storage())
        assert actual["value"] == expected.numel() and actual["payload"] == wanted, (
            "gradient differs", actual["payload"][:64].hex(), wanted[:64].hex())
        return references.put(wanted)

    def check_output(s, x, y, px, py, grad):
        before = prod.meta(w, s, x)
        meta = prod.meta(w, s, y)
        physical, node = prod.physical(s, Memory, y, meta)
        assert y != x and meta["storage_id"] != before["storage_id"]
        assert meta["version_id"] != before["version_id"]
        assert meta["requires_grad"] == int(grad)
        assert tuple(meta["shape"][:meta["rank"]]) == tuple(py.shape)
        assert tuple(meta["strides"][:meta["rank"]]) == tuple(py.stride())
        assert meta["storage_bytes"] == py.numel() * 4
        assert meta["storage_offset"] == meta["version"] == 0
        wanted = bytes(py.untyped_storage())
        assert physical == wanted == read(s, y, py.numel()), (
            "output differs", physical[:64].hex(), wanted[:64].hex())
        assert prod.physical(s, Memory, x, before)[0] == bytes(px.untyped_storage())
        if grad:
            ordinal = Memory(s.owner()["bytes"]).row(1, x)[6]
            assert node[5] == 52 and node[6] == ordinal
            assert node[35] == node[36] == node[37] == 0
        else:
            assert node[5] == 0 and node[51] == 0
        return references.put(wanted)

    # Re-execute the entire original F32 rounding input matrix on both images.
    # The expected bytes come from live Torch and include sign/payload NaNs.
    previous = new_session("parent-forward", True)
    current = new_session("forward")
    forward_rows = []
    for op, name in OPERATIONS.items():
        for shape, words in forward.cases():
            raw = forward.raw(words)
            px = eager(raw, shape)
            py = getattr(torch, name)(px)
            assert bytes(px.untyped_storage()) == raw
            expected = None
            for s in (previous, current):
                x = create(s, raw, shape)
                y = s.run([(3, op, x)])[0]["value"]
                expected = check_output(s, x, y, px, py, False)
                s.run([(41, x)])
                assert read(s, y, py.numel()) == bytes(py.untyped_storage())
                s.run([(41, y)])
            forward_rows.append({"operation": name, "shape": shape,
                                 "input": references.put(raw), "expected": expected,
                                 "parent_and_candidate_passed": True})
    forward_terminal = round_helper.finish(current, life, Memory)
    parent_forward_terminal = round_helper.finish(previous, life, Memory)
    save(a.output / "forward-cases.json", {"rows": forward_rows, "terminal": forward_terminal,
                                           "parent_terminal": parent_forward_terminal})

    current = new_session("autograd")
    ad_rows = []
    for op, name in OPERATIONS.items():
        for number, (shape, raw, seeds) in enumerate(round_ad.cases()):
            x = create(current, raw, shape, True)
            px = eager(raw, shape, True)
            before = prod.meta(w, current, x)
            assert current.run([(59, x)])[0]["value"] == 0
            rounds = []
            for seed in seeds:
                y = current.run([(3, op, x)])[0]["value"]
                py = getattr(torch, name)(px)
                wanted = check_output(current, x, y, px, py, True)
                g = create(current, seed, shape)
                py.backward(eager(seed, shape))
                assert current.run([(29, y, g)])[0]["value"] == 1
                got = gradient(current, x, px.grad)
                assert prod.meta(w, current, x) == before
                assert prod.physical(current, Memory, x, before)[0] == raw
                current.run([(41, g), (41, y)])
                rounds.append({"seed": references.put(seed), "forward": wanted, "gradient": got})
            current.run([(70, x)])
            px.grad = None
            assert current.run([(59, x)])[0]["value"] == 0
            y = current.run([(3, op, x)])[0]["value"]
            g = create(current, seeds[0], shape)
            getattr(torch, name)(px).backward(eager(seeds[0], shape))
            current.run([(29, y, g)])
            rematerialized = gradient(current, x, px.grad)
            current.run([(41, g), (41, y), (41, x)])
            ad_rows.append({"operation": name, "case": number, "shape": shape,
                            "input": references.put(raw), "rounds": rounds,
                            "rematerialized_gradient": rematerialized})
    ad_terminal = round_helper.finish(current, life, Memory)
    save(a.output / "autograd-cases.json", {"rows": ad_rows, "terminal": ad_terminal})

    # Graph-order and accumulation checks use live eager compositions. Public
    # intermediates are released before the native reverse traversal begins.
    current = new_session("composition")
    graph_rows = []
    finite = [-3.5, -2.5, -1.5, -.5, 0., .5, 1.5, 2.5, 3.5, 4.25, -0.]
    for op, name in OPERATIONS.items():
        fn = getattr(torch, name)
        for shape in ((), (11,), (2, 3), (2, 1, 3, 2), (0,)):
            n = math.prod(shape)
            raw = struct.pack("<" + "f" * n, *[finite[i % len(finite)] for i in range(n)])
            seed = struct.pack("<" + "f" * n, *[(-1. if i % 2 else 1.) for i in range(n)])
            for mode in ("op_square", "square_op", "op_round", "fanout_left", "fanout_right", "existing_grad"):
                x = create(current, raw, shape, True)
                px = eager(raw, shape, True)
                if mode == "op_square":
                    first = current.run([(3, op, x)])[0]["value"]
                    y = current.run([(3, 16, first)])[0]["value"]
                    py = torch.square(fn(px)); held = [first]
                elif mode == "square_op":
                    first = current.run([(3, 16, x)])[0]["value"]
                    y = current.run([(3, op, first)])[0]["value"]
                    py = fn(torch.square(px)); held = [first]
                elif mode == "op_round":
                    first = current.run([(3, op, x)])[0]["value"]
                    y = current.run([(3, 27, first)])[0]["value"]
                    py = torch.round(fn(px)); held = [first]
                elif mode == "existing_grad":
                    first = current.run([(3, 16, x)])[0]["value"]
                    initial = create(current, seed, shape)
                    current.run([(29, first, initial)])
                    torch.square(px).backward(eager(seed, shape))
                    gradient(current, x, px.grad)
                    current.run([(41, first), (41, initial)])
                    y = current.run([(3, op, x)])[0]["value"]
                    py = fn(px); held = []
                else:
                    r = current.run([(3, op, x)])[0]["value"]
                    q = current.run([(3, 16, x)])[0]["value"]
                    left, right = (r, q) if mode == "fanout_left" else (q, r)
                    y = current.run([(2, 1, left, right)])[0]["value"]
                    py = fn(px) + torch.square(px) if mode == "fanout_left" else torch.square(px) + fn(px)
                    held = [r, q]
                expected_forward = bytes(py.untyped_storage())
                assert read(current, y, n) == expected_forward
                if held:
                    current.run([(41, token) for token in held])
                g = create(current, seed, shape)
                py.backward(eager(seed, shape))
                current.run([(29, y, g)])
                got = gradient(current, x, px.grad)
                current.run([(41, g), (41, y), (41, x)])
                graph_rows.append({"operation": name, "mode": mode, "shape": shape,
                                   "input": references.put(raw), "seed": references.put(seed),
                                   "forward": references.put(expected_forward), "gradient": got,
                                   "public_intermediates_released": True})
    graph_terminal = round_helper.finish(current, life, Memory)
    save(a.output / "graph-cases.json", {"rows": graph_rows, "terminal": graph_terminal})

    current = new_session("controls")
    previous = new_session("parent-controls", True)
    controls = []
    for op, name in OPERATIONS.items():
        for target in ("input", "output", "both"):
            raw = struct.pack("<4f", .5, -1.5, 2.5, 3.5)
            seed = round_ad.raw_words([0x7fc00001, 0x7f800000, 0xff800000, 0x80000000])
            x = create(current, raw, (4,), True)
            px = eager(raw, (4,), True)
            y = current.run([(3, op, x)])[0]["value"]
            py = getattr(torch, name)(px)
            with torch.no_grad():
                if target in ("input", "both"):
                    current.run([(95, x, w.bits(1.))]); px.add_(1.)
                if target in ("output", "both"):
                    current.run([(95, y, w.bits(1.))]); py.add_(1.)
            g = create(current, seed, (4,))
            py.backward(eager(seed, (4,)))
            current.run([(29, y, g)])
            got = gradient(current, x, px.grad)
            current.run([(41, g), (41, y), (41, x)])
            controls.append({"operation": name, "mutation": target, "gradient": got})
        raw = struct.pack("<2f", .5, -1.5)
        x = create(current, raw, (2,), True)
        xp = create(previous, raw, (2,), True)
        previous.error([(3, op, xp)], 5)
        current.error([(3, op, x), (3, op, 0)], 1)
        current.run([(41, x)]); previous.run([(41, xp)])
        current.error([(3, op, x)], 1)
        boolean = prod.create(w, current, 1, (2,), b"\0\1")
        current.error([(3, op, boolean)], 7)
        current.run([(41, boolean)])
        controls.append({"operation": name, "parent_grad_refusal": 5,
                         "invalid_suffix_and_stale_handle": 1,
                         "Bool_refusal": 7, "full_owner_rollback_checked": True})
    # Frac and abs share the forward loop, but their nonzero derivatives cannot
    # be represented by graph52. Their preexisting refusal stays observable.
    x = create(current, struct.pack("<2f", -.5, 1.5), (2,), True)
    for op in (22, 26):
        current.error([(3, op, x)], 5)
    current.run([(41, x)])
    control_terminal = round_helper.finish(current, life, Memory)
    parent_control_terminal = round_helper.finish(previous, life, Memory)
    save(a.output / "controls.json", {"rows": controls, "terminal": control_terminal,
                                     "parent_terminal": parent_control_terminal,
                                     "frac_abs_gradient_refusals": [22, 26]})

    resources = []
    for op, name in OPERATIONS.items():
        s = new_session("resource-" + name)
        n = 8192
        raw = struct.pack("<f", 1.5) * n
        x = create(s, raw, (n,), True)
        request = w.packet([(3, op, x)])
        prior = resource.prlimit(s.pid, resource.RLIMIT_AS)
        vm = int(next(line.split()[1] for line in Path(f"/proc/{s.pid}/status").read_text().splitlines()
                      if line.startswith("VmSize:"))) * 1024
        limit = vm + 1024 * 1024
        assert prior[1] == resource.RLIM_INFINITY or limit <= prior[1]
        live = []
        refusal = None
        try:
            resource.prlimit(s.pid, resource.RLIMIT_AS, (limit, prior[1]))
            for attempt in range(128):
                before = s.owner()
                status, result = w.parse(s.exchange(request))
                if status:
                    assert status == 3 and before == s.owner(), (name, "allocation refusal", status)
                    refusal = attempt
                    break
                live.append(result[0]["value"])
            assert refusal is not None, "real native allocation exhaustion was not reached"
        finally:
            if s.poll() is None:
                resource.prlimit(s.pid, resource.RLIMIT_AS, prior)
                assert resource.prlimit(s.pid, resource.RLIMIT_AS) == prior
        status, result = w.parse(s.exchange(request))
        assert status == 0 and len(result) == 1
        live.append(result[0]["value"])
        seed_raw = round_ad.raw_words([0x7fc00001] * n)
        g = create(s, seed_raw, (n,))
        px = eager(raw, (n,), True)
        py = getattr(torch, name)(px)
        py.backward(eager(seed_raw, (n,)))
        s.run([(29, live[-1], g)])
        got = gradient(s, x, px.grad)
        for y in live:
            assert read(s, y, n) == bytes(py.untyped_storage())
        s.run([(41, g)] + [(41, y) for y in live] + [(41, x)])
        terminal = round_helper.finish(s, life, Memory)
        resources.append({"operation": name, "failure_attempt": refusal, "outputs": len(live),
                          "limit": limit, "original_limit": prior, "restored_limit": prior,
                          "same_request_recovered": True, "full_owner_rollback": True,
                          "input": references.put(raw), "seed": references.put(seed_raw),
                          "forward": references.put(bytes(py.untyped_storage())),
                          "gradient_after_recovery": got, "terminal": terminal})
    save(a.output / "resource-cases.json", {"rows": resources})

    assert common.admit_build(a.repository, a.build)[0] == build
    assert common.admit_build(a.repository, a.parent_build)[0] == parent_build
    assert all(path.read_bytes() == raw for path, raw in {**build_inputs, **parent_inputs}.items())
    assert source_report == project.verify(parent_source, (a.build / "runtime.hepta").read_bytes())
    transports = []
    for path in sorted(a.output.glob("*/transport.json")):
        data = json.loads(path.read_bytes())
        expected = parent_build["native_sha256"] if path.parent.name.startswith("parent-") else build["native_sha256"]
        assert data["exit_code"] == 0 and data["executable_sha256"] == expected
        assert data["responses_before_stdin_eof"]
        transports.append({"directory": path.parent.name, "frames": data["frames"],
                           "receipt_sha256": sha(path.read_bytes()), "native_sha256": expected})
    report = {
        "schema": "heptatorch.rounding-f32-gradients-qualification.v1", "status": "SCOPED_PASS",
        "native_executed": True, "pytorch_executed": True, "oracle_checks": checks,
        "source_sha256": build["source_sha256"], "native_sha256": build["native_sha256"],
        "build_receipt_sha256": sha((a.build / "build.json").read_bytes()),
        "parent_source_sha256": parent_build["source_sha256"],
        "parent_native_sha256": parent_build["native_sha256"], "source_admission": source_report,
        "forward_cases": len(forward_rows), "forward_elements": sum(math.prod(r["shape"]) for r in forward_rows),
        "forward_cases_also_run_on_parent": len(forward_rows),
        "autograd_cases": len(ad_rows), "seeded_backward_rounds": 4 * len(ad_rows),
        "graph_cases": len(graph_rows), "control_rows": len(controls),
        "actual_oom_recoveries": len(resources), "reference_buffers": references.finish(),
        "torch": torch.__version__, "torch_git": torch.version.git_version,
        "torch_cpu_capability": torch.backends.cpu.get_cpu_capability(),
        "torch_threads": torch.get_num_threads(), "torch_config": torch.__config__.show(),
        "python": sys.version, "pid": os.getpid(), "argv": sys.argv,
        "transports": transports, "frames": sum(row["frames"] for row in transports),
        "canonical_credit": False, "full_pytorch_rewrite_complete": False,
    }
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("repository", "build", "parent-build", "parent-source", "install-report", "output"):
        parser.add_argument("--" + name, type=lambda value: Path(value).absolute(), required=True)
    a = parser.parse_args()
    assert not sys.flags.optimize
    a.output.mkdir(parents=True, exist_ok=False)
    try:
        runtime = a.repository / "tools/current_runtime"
        watched = {str(runtime / name): pin for name, pin in PINS.items()}
        for path in (Path(__file__), HERE / "project.py", a.install_report):
            watched[str(path)] = sha(path.read_bytes())
        modules = [load(runtime / name, "rounding_derivative_dep" + str(i), pin)
                   for i, (name, pin) in enumerate(PINS.items())]
        project = load(HERE / "project.py", "rounding_derivative_project")
        report = qualify(a, *modules, project)
        assert all(sha(Path(path).read_bytes()) == pin for path, pin in watched.items())
        report["input_pins"] = watched
        save(a.output / "qualification.json", report)
        print(json.dumps({key: report[key] for key in (
            "status", "forward_cases", "autograd_cases", "seeded_backward_rounds",
            "graph_cases", "actual_oom_recoveries", "frames", "native_sha256")}, sort_keys=True))
    except BaseException as error:
        save(a.output / "failure.json", {"status": "FAIL", "error": str(error), "traceback": traceback.format_exc()})
        raise


if __name__ == "__main__":
    main()
