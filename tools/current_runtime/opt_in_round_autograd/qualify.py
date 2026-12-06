#!/usr/bin/env python3
"""Compare F32 round reverse edges and complete no-grad words with locked Torch."""
import argparse
import hashlib
import importlib.util
import json
import math
from pathlib import Path
import resource
import struct
import sys
import traceback

HERE = Path(__file__).resolve().parent
PINS = {
    "unified_cpu/qualify.py": "4e39fabfcdf2975b40f024420163e1af02926e98b17f9de1b95c68353ed95b8b",
    "opt_in_integral_prod/qualify.py": "63cccdb9af6dcd5d848850e0ba25c1160c3440d0c004bb0283edbd86c8e396b5",
    "opt_in_count_nonzero/lifecycle.py": "651a647df22f60576993488ffa4269f2b6beac23d92f5a19b7403516c3897ab8",
    "opt_in_count_nonzero/qualify.py": "06429cf85a2f813657443ed785e728fa99379b9125058282c62576980663c3d2",
    "opt_in_round_rne/qualify.py": "e517317bdfbbe668e0278530837fa0e36aaad083d8b9723b781e7f9fa1a5ea24",
    "opt_in_round_rne/observe.py": "0dc07f8a121e082ce6bdd9fcc8d0d864e676ae0545bcbedc9952cdd304f3e7c2",
}


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def save(path, value):
    path.write_text(json.dumps(value, indent=2, sort_keys=True) + "\n")


def load(path, name, pin=None):
    if pin and sha(path.read_bytes()) != pin:
        raise ValueError("verification dependency changed: " + str(path))
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def raw_words(words):
    return struct.pack("<" + "I" * len(words), *words)


def cases():
    # Values include ties, neighboring values, signs, every nonfinite class and
    # noncanonical NaN payloads. No derivative formula manufactures expected data.
    values = [0, 0x80000000, 1, 0x80000001, 0x007fffff, 0x00800000,
              0x3effffff, 0x3f000000, 0x3f000001, 0xbf000000,
              0x3fc00000, 0xbfc00000, 0x40200000, 0xc0200000,
              0x40600000, 0xc0600000, 0x4b000001, 0xcb000001,
              0x7f7fffff, 0xff7fffff, 0x7f800000, 0xff800000,
              0x7f800001, 0xff800001, 0x7fa12345, 0xffa12345,
              0x7fc54321, 0xffc54321]
    seeds = [0, 0x80000000, 0x3f800000, 0xbf800000, 1, 0x80000001,
             0x7f7fffff, 0xff7fffff, 0x7f800000, 0xff800000,
             0x7f800001, 0xff800001, 0x7fc12345, 0xffc12345]
    shapes = [(), (0,), (2, 0, 3), (0, 2, 1, 4), (1,), (2,), (7,), (8,),
              (9,), (15,), (16,), (17,), (31,), (32,), (33,), (65,), (257,),
              (8192,), (2, 3), (2, 3, 5), (2, 1, 3, 4)]
    for shape in shapes:
        n = math.prod(shape)
        for shift in (0, 7, 19):
            yield shape, raw_words([values[(i + shift) % len(values)] for i in range(n)]), [
                raw_words([seeds[(i + k) % len(seeds)] for i in range(n)]) for k in (0, 5, 11)]


def qualify(a, common, prod, life, count, old, observer, project):
    native_build, native_inputs = common.admit_build(a.repository, a.build)
    parent_build, parent_inputs = common.admit_build(a.repository, a.parent_build)
    parent_source = a.parent_source.read_bytes()
    assert parent_build["source_sha256"] == project.PARENT
    assert (a.parent_build / "runtime.hepta").read_bytes() == parent_source
    source_report = project.verify(parent_source, (a.build / "runtime.hepta").read_bytes())
    oracle = observer.observe(a.repository, a.output / "oracle", a.install_report)
    import torch
    w = prod.load(a.repository / "tests/integer_tensor_review/wire/protocol.py", "round_ad_wire", prod.WIRE)
    prod.bind(a.repository / "tests/half_logical/native.py", prod.OWNER)
    sys.path.insert(0, str(a.repository / "tests"))
    from half_logical.native import Memory

    def eager(raw, shape, grad=False):
        return old.tensor(torch, 0, shape, raw).requires_grad_(grad)

    def create(s, raw, shape, grad=False):
        return prod.create(w, s, 0, shape, raw, int(grad))

    def read(s, token, n):
        row = s.run([(39, token, 0, n)])[0]
        assert row["value"] == n
        return row["payload"]

    def gradient(s, token, expected):
        assert s.run([(59, token)])[0]["value"] == 1
        row = s.run([(11, token)])[0]
        assert expected is not None
        raw = bytes(expected.untyped_storage())
        assert row["value"] == expected.numel() and row["payload"] == raw, (
            "gradient differs", row["payload"][:64].hex(), raw[:64].hex())
        return sha(raw)

    no_grad_rows, no_grad_terminal = old.positives(
        a, prod, observer, count, life, w, Memory, torch, oracle)
    save(a.output / "no-grad-cases.json", {"rows": no_grad_rows, "terminal_counts": no_grad_terminal})
    session = w.Session(a.build / "heptatorch", directory=a.output / "autograd")
    count.initialize(prod, w, session, Memory, life)
    rows = []
    for number, (shape, raw, seeds) in enumerate(cases()):
        x = create(session, raw, shape, True)
        px = eager(raw, shape, True)
        before = prod.meta(w, session, x)
        assert session.run([(59, x)])[0]["value"] == 0
        rounds = []
        for seed in seeds:
            y = session.run([(3, 27, x)])[0]["value"]
            py = torch.round(px)
            meta = prod.meta(w, session, y)
            physical, node = prod.physical(session, Memory, y, meta)
            parent_ordinal = Memory(session.owner()["bytes"]).row(1, x)[6]
            assert meta["requires_grad"] == 1 and node[5] == 52 and node[6] == parent_ordinal
            assert node[35] == node[36] == node[37] == 0, "round must not save input or output values"
            assert meta["storage_id"] != before["storage_id"] and meta["version_id"] != before["version_id"]
            assert tuple(meta["shape"][:meta["rank"]]) == tuple(py.shape)
            assert tuple(meta["strides"][:meta["rank"]]) == tuple(py.stride())
            assert physical == bytes(py.untyped_storage()) == read(session, y, py.numel())
            g = create(session, seed, shape)
            py.backward(eager(seed, shape))
            assert session.run([(29, y, g)])[0]["value"] == 1
            got = gradient(session, x, px.grad)
            assert prod.meta(w, session, x) == before
            assert prod.physical(session, Memory, x, before)[0] == raw
            session.run([(41, g), (41, y)])
            rounds.append({"seed_sha256": sha(seed), "gradient_sha256": got})
        session.run([(70, x)])
        px.grad = None
        assert session.run([(59, x)])[0]["value"] == 0
        y = session.run([(3, 27, x)])[0]["value"]
        g = create(session, seeds[0], shape)
        torch.round(px).backward(eager(seeds[0], shape))
        session.run([(29, y, g)])
        rematerialized = gradient(session, x, px.grad)
        session.run([(41, g), (41, y), (41, x)])
        rows.append({"case": number, "shape": shape, "elements": math.prod(shape),
                     "input_sha256": sha(raw), "rounds": rounds,
                     "rematerialized_gradient_sha256": rematerialized})
    terminal = old.finish(session, life, Memory)
    save(a.output / "autograd-cases.json", {"rows": rows, "terminal_counts": terminal})

    # Exercise graph traversal and accumulation using independent eager expressions.
    session = w.Session(a.build / "heptatorch", directory=a.output / "graph-composition")
    count.initialize(prod, w, session, Memory, life)
    graph_rows = []
    finite = [-3.5, -2.5, -1.5, -.5, 0., .5, 1.5, 2.5, 3.5, 4.25, -0.]
    for shape in ((), (11,), (2, 3), (2, 1, 3, 2), (0,)):
        n = math.prod(shape)
        raw = struct.pack("<" + "f" * n, *[finite[i % len(finite)] for i in range(n)])
        seed = struct.pack("<" + "f" * n, *[(-1. if i % 2 else 1.) for i in range(n)])
        for mode in ("round_square", "square_round", "round_round", "fanout_left", "fanout_right"):
            x = create(session, raw, shape, True)
            px = eager(raw, shape, True)
            if mode == "round_square":
                first = session.run([(3, 27, x)])[0]["value"]
                y = session.run([(3, 16, first)])[0]["value"]
                py = torch.square(torch.round(px))
                held = [first]
            elif mode == "square_round":
                first = session.run([(3, 16, x)])[0]["value"]
                y = session.run([(3, 27, first)])[0]["value"]
                py = torch.round(torch.square(px))
                held = [first]
            elif mode == "round_round":
                first = session.run([(3, 27, x)])[0]["value"]
                y = session.run([(3, 27, first)])[0]["value"]
                py = torch.round(torch.round(px))
                held = [first]
            else:
                r = session.run([(3, 27, x)])[0]["value"]
                q = session.run([(3, 16, x)])[0]["value"]
                left, right = (r, q) if mode == "fanout_left" else (q, r)
                y = session.run([(2, 1, left, right)])[0]["value"]
                py = torch.round(px) + torch.square(px) if mode == "fanout_left" else torch.square(px) + torch.round(px)
                held = [r, q]
            assert read(session, y, n) == bytes(py.untyped_storage())
            session.run([(41, token) for token in held])
            g = create(session, seed, shape)
            py.backward(eager(seed, shape))
            session.run([(29, y, g)])
            got = gradient(session, x, px.grad)
            session.run([(41, g), (41, y), (41, x)])
            graph_rows.append({"mode": mode, "shape": shape, "gradient_sha256": got,
                               "public_intermediates_released_before_backward": True})
    graph_terminal = old.finish(session, life, Memory)

    # Round does not save numerical values. Mutating the input or output under
    # no_grad must not trigger a spurious saved-version failure.
    session = w.Session(a.build / "heptatorch", directory=a.output / "mutation-and-controls")
    parent = w.Session(a.parent_build / "heptatorch", directory=a.output / "parent-controls")
    count.initialize(prod, w, session, Memory, life)
    count.initialize(prod, w, parent, Memory, life)
    controls = []
    for target in ("input", "output", "both"):
        raw = struct.pack("<4f", .5, -1.5, 2.5, 3.5)
        seed = raw_words([0x7fc00001, 0x7f800000, 0xff800000, 0x80000000])
        x = create(session, raw, (4,), True)
        px = eager(raw, (4,), True)
        y = session.run([(3, 27, x)])[0]["value"]
        py = torch.round(px)
        with torch.no_grad():
            if target in ("input", "both"):
                session.run([(95, x, w.bits(1.))]); px.add_(1.)
            if target in ("output", "both"):
                session.run([(95, y, w.bits(1.))]); py.add_(1.)
        g = create(session, seed, (4,))
        py.backward(eager(seed, (4,)))
        session.run([(29, y, g)])
        got = gradient(session, x, px.grad)
        session.run([(41, g), (41, y), (41, x)])
        controls.append({"mutation": target, "gradient_sha256": got, "saved_version_refusal": False})
    x = create(session, struct.pack("<2f", .5, -1.5), (2,), True)
    xp = create(parent, struct.pack("<2f", .5, -1.5), (2,), True)
    parent.error([(3, 27, xp)], 5)
    session.error([(3, 27, x), (3, 27, 0)], 1)
    session.run([(41, x)])
    parent.run([(41, xp)])
    session.error([(3, 27, x)], 1)
    boolean = prod.create(w, session, 1, (2,), b"\0\1")
    session.error([(3, 27, boolean)], 7)
    session.run([(41, boolean)])
    controls.append({"parent_F32_grad_refusal": 5, "prefix_failure_full_owner_rollback": True,
                     "stale_handle_refusal": 1, "Bool_refusal": 7})
    control_terminal = old.finish(session, life, Memory)
    parent_terminal = old.finish(parent, life, Memory)

    resource_rows = []
    # Exhaust actual native allocation with retained differentiable round outputs.
    # Restore the exact OS limit and repeat the identical failed frame.
    s = w.Session(a.build / "heptatorch", directory=a.output / "resource-autograd")
    count.initialize(prod, w, s, Memory, life)
    n = 8192
    raw = struct.pack("<f", 1.5) * n
    x = create(s, raw, (n,), True)
    request = w.packet([(3, 27, x)])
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
                assert status == 3 and before == s.owner(), ("allocation refusal", status)
                refusal = attempt
                break
            live.append(result[0]["value"])
        assert refusal is not None, "the resource test did not reach a real shortage"
    finally:
        if s.poll() is None:
            resource.prlimit(s.pid, resource.RLIMIT_AS, prior)
            assert resource.prlimit(s.pid, resource.RLIMIT_AS) == prior
    status, result = w.parse(s.exchange(request))
    assert status == 0 and len(result) == 1
    live.append(result[0]["value"])
    seed = create(s, struct.pack("<f", float("nan")) * n, (n,))
    pyx = eager(raw, (n,), True)
    torch.round(pyx).backward(torch.full((n,), float("nan")))
    s.run([(29, live[-1], seed)])
    got = gradient(s, x, pyx.grad)
    for y in live:
        assert read(s, y, n) == struct.pack("<f", 2.) * n
    s.run([(41, seed)] + [(41, y) for y in live] + [(41, x)])
    resource_terminal = old.finish(s, life, Memory)
    resource_rows.append({"attempt": refusal, "outputs": len(live), "applied_limit": limit,
                          "original_limit": prior, "restored_limit": prior,
                          "same_request_recovered": True, "full_owner_rollback": True,
                          "backward_after_recovery_gradient_sha256": got,
                          "terminal_counts": resource_terminal})

    assert common.admit_build(a.repository, a.build)[0] == native_build
    assert common.admit_build(a.repository, a.parent_build)[0] == parent_build
    assert all(path.read_bytes() == raw for path, raw in {**native_inputs, **parent_inputs}.items())
    assert project.verify(parent_source, (a.build / "runtime.hepta").read_bytes()) == source_report
    report = {"schema": "heptatorch.round-f32-autograd-qualification.v1", "status": "SCOPED_PASS",
              "native_executed": True, "pytorch_executed": True, "oracle_checks": oracle["oracle_checks"],
              "native_sha256": native_build["native_sha256"], "source_sha256": native_build["source_sha256"],
              "parent_native_sha256": parent_build["native_sha256"], "source_admission": source_report,
              "no_grad_cases": len(no_grad_rows), "no_grad_elements": sum(row["elements"] for row in no_grad_rows),
              "autograd_cases": len(rows), "seeded_backward_rounds": 4 * len(rows),
              "autograd_elements_per_round": sum(row["elements"] for row in rows),
              "autograd_rows": rows, "graph_compositions": graph_rows, "controls": controls,
              "actual_resource_controls": resource_rows, "autograd_terminal_counts": terminal,
              "graph_terminal_counts": graph_terminal, "control_terminal_counts": control_terminal,
              "parent_terminal_counts": parent_terminal, "canonical_credit": False,
              "full_round_derivative_contract_complete": False, "full_pytorch_rewrite_complete": False}
    transports = []
    for directory in a.output.iterdir():
        path = directory / "transport.json"
        if not path.is_file():
            continue
        data = json.loads(path.read_bytes())
        expected = parent_build["native_sha256"] if directory.name == "parent-controls" else native_build["native_sha256"]
        assert data["exit_code"] == 0 and data["executable_sha256"] == expected and data["responses_before_stdin_eof"]
        transports.append({"name": directory.name, "frames": data["frames"],
                           "executable_sha256": expected, "receipt_sha256": sha(path.read_bytes())})
    report["transports"] = transports
    report["frames"] = sum(row["frames"] for row in transports)
    return report


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("repository", "build", "parent-build", "parent-source", "install-report", "output"):
        p.add_argument("--" + name, type=lambda value: Path(value).absolute(), required=True)
    a = p.parse_args()
    assert not sys.flags.optimize
    a.output.mkdir(parents=True, exist_ok=False)
    try:
        paths = a.repository / "tools/current_runtime"
        watched = {str(paths / name): pin or sha((paths / name).read_bytes()) for name, pin in PINS.items()}
        for path in (Path(__file__), HERE / "project.py", HERE / "backward.hepta", a.install_report):
            watched[str(path)] = sha(path.read_bytes())
        modules = [load(paths / name, "round_ad_dep" + str(i), watched[str(paths / name)])
                   for i, name in enumerate(PINS)]
        project = load(HERE / "project.py", "round_ad_projection")
        report = qualify(a, *modules, project)
        assert all(sha(Path(path).read_bytes()) == pin for path, pin in watched.items())
        report["input_pins"] = watched
        save(a.output / "qualification.json", report)
        print(json.dumps({key: report[key] for key in ("status", "no_grad_cases", "no_grad_elements",
              "autograd_cases", "seeded_backward_rounds", "frames", "native_sha256")}, sort_keys=True))
    except BaseException as error:
        save(a.output / "failure.json", {"status": "FAIL", "error": str(error), "traceback": traceback.format_exc()})
        raise


if __name__ == "__main__":
    main()
