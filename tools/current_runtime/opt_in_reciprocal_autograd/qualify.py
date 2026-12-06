#!/usr/bin/env python3
"""Execute reciprocal reverse graphs against the locked official Torch CPU oracle."""
import argparse
import hashlib
import importlib.util
from itertools import product
import json
import math
from pathlib import Path
import resource
import struct
import sys
import traceback

HERE = Path(__file__).resolve().parent
SESSIONS = []
EXPECTED_STREAMS = []


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def save(path, value):
    path.write_text(json.dumps(value, indent=2, sort_keys=True) + "\n")


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def raw_words(words):
    return struct.pack("<" + "I" * len(words), *words)


def qualify(a, source_admission=None):
    runtime = a.repository / "tools/current_runtime"
    original = load(runtime / "opt_in_round_autograd/qualify.py", "reciprocal_round_helpers")
    # Bind the unchanged original independent oracle, physical reader and transport.
    watched = {str(runtime / name): digest for name, digest in original.PINS.items()}
    for name, digest in watched.items():
        if sha(Path(name).read_bytes()) != digest:
            raise ValueError("verification dependency changed: " + name)
    modules = [load(runtime / name, "reciprocal_dep_" + str(i)) for i, name in enumerate(original.PINS)]
    common, prod, life, count, old, observer = modules
    project = load(HERE / "project.py", "reciprocal_project")
    for path in (Path(__file__), HERE / "source-contract.json", HERE / "project.py", HERE / "forward.hepta", HERE / "backward.hepta",
                 runtime / "opt_in_round_autograd/qualify.py", a.parent_source, a.install_report):
        watched[str(path)] = sha(path.read_bytes())
    native, bound = common.admit_build(a.repository, a.build)
    parent, parent_bound = common.admit_build(a.repository, a.parent_build)
    parent_source = a.parent_source.read_bytes()
    assert parent["source_sha256"] == project.PARENT
    assert (a.parent_build / "runtime.hepta").read_bytes() == parent_source
    admit_source = source_admission or project.verify
    source = admit_source(parent_source, (a.build / "runtime.hepta").read_bytes())
    oracle_directory = a.output / "oracle"
    oracle_directory.mkdir()
    _, provenance = prod.observe(a.repository, oracle_directory, a.install_report, [])
    oracle = {"oracle_checks": provenance}
    import torch
    w = prod.load(a.repository / "tests/integer_tensor_review/wire/protocol.py", "reciprocal_wire", prod.WIRE)
    prod.bind(a.repository / "tests/half_logical/native.py", prod.OWNER)
    sys.path.insert(0, str(a.repository / "tests"))
    from half_logical.native import Memory

    def eager(raw, shape, grad=False):
        return old.tensor(torch, 0, shape, raw).requires_grad_(grad)

    def create(session, raw, shape, grad=False):
        return prod.create(w, session, 0, shape, raw, int(grad))

    def begin(name, build=None):
        s = w.Session((build or a.build) / "heptatorch", directory=a.output / name)
        count.initialize(prod, w, s, Memory, life)
        SESSIONS.append(s)
        return s

    expected_stream = (a.output / "torch-expected.frames.bin").open("xb")
    EXPECTED_STREAMS.append(expected_stream)
    expected_rows = []

    def capture(kind, raw):
        at = expected_stream.tell()
        expected_stream.write(struct.pack("<Q", len(raw)) + raw)
        expected_stream.flush()
        expected_rows.append({"kind": kind, "offset": at, "bytes": len(raw), "sha256": sha(raw)})
        return sha(raw)

    def read(session, token, n):
        result = session.run([(39, token, 0, n)])[0]
        assert result["value"] == n
        return result["payload"]

    def gradient(session, token, expected):
        assert expected is not None and session.run([(59, token)])[0]["value"] == 1
        result = session.run([(11, token)])[0]
        raw = bytes(expected.untyped_storage())
        assert result["value"] == expected.numel() and result["payload"] == raw, (
            "gradient mismatch", result["payload"][:128].hex(), raw[:128].hex())
        return capture("gradient", raw)

    def forward(session, x, px):
        before = prod.meta(w, session, x)
        y = session.run([(3, 17, x)])[0]["value"]
        py = torch.reciprocal(px)
        meta = prod.meta(w, session, y)
        physical, node = prod.physical(session, Memory, y, meta)
        assert meta["requires_grad"] == int(py.requires_grad)
        assert meta["storage_id"] != before["storage_id"] and meta["version_id"] != before["version_id"]
        assert tuple(meta["shape"][:meta["rank"]]) == tuple(py.shape)
        assert tuple(meta["strides"][:meta["rank"]]) == tuple(py.stride())
        assert physical == bytes(py.untyped_storage()) == read(session, y, py.numel())
        capture("reciprocal-forward", bytes(py.untyped_storage()))
        if py.requires_grad:
            parent_ordinal = Memory(session.owner()["bytes"]).row(1, x)[6]
            assert node[5] == 57 and node[6] == parent_ordinal
            assert node[35] == node[36] == 0 and node[37] != 0, "reciprocal must retain its saved output"
        return y, py

    session = begin("autograd")
    rows = []
    cases = list(original.cases())
    special = [0, 0x80000000, 1, 0x80000001, 0x007fffff, 0x00800000,
               0x3f800000, 0xbf800000, 0x7f7fffff, 0xff7fffff,
               0x7f800000, 0xff800000, 0x7f800001, 0xff800001,
               0x7fa12345, 0xffa12345, 0x7fc54321, 0xffc54321]
    pairs = list(product(special, repeat=2))
    cases += [((), raw_words([x]), [raw_words([g])]) for x, g in pairs]
    for shape in ((18, 18), (1, 18, 18), (1, 1, 18, 18)):
        cases.append((shape, raw_words([x for x, _ in pairs]), [raw_words([g for _, g in pairs])]))
    backward_rounds = 0
    for number, (shape, raw, seeds) in enumerate(cases):
        save(a.output / "current-fixture.json", {"phase": "autograd", "case": number, "shape": shape,
             "input_words": raw.hex(), "seed_words": [seed.hex() for seed in seeds]})
        x = create(session, raw, shape, True)
        px = eager(raw, shape, True)
        before = prod.meta(w, session, x)
        assert session.run([(59, x)])[0]["value"] == 0
        rounds = []
        for seed in seeds:
            y, py = forward(session, x, px)
            g = create(session, seed, shape)
            py.backward(eager(seed, shape))
            assert session.run([(29, y, g)])[0]["value"] == 1
            got = gradient(session, x, px.grad)
            assert prod.meta(w, session, x) == before
            assert prod.physical(session, Memory, x, before)[0] == raw
            session.run([(41, g), (41, y)])
            rounds.append({"seed_sha256": sha(seed), "gradient_sha256": got})
            backward_rounds += 1
        # Actual public grad clearing followed by another graph and allocation.
        session.run([(70, x)])
        px.grad = None
        assert session.run([(59, x)])[0]["value"] == 0
        y, py = forward(session, x, px)
        g = create(session, seeds[0], shape)
        py.backward(eager(seeds[0], shape))
        session.run([(29, y, g)])
        rematerialized = gradient(session, x, px.grad)
        backward_rounds += 1
        session.run([(41, g), (41, y), (41, x)])
        rows.append({"case": number, "shape": shape, "elements": math.prod(shape),
                     "input_sha256": sha(raw), "rounds": rounds,
                     "rematerialized_gradient_sha256": rematerialized})
    terminal = old.finish(session, life, Memory)
    save(a.output / "autograd-cases.json", {"rows": rows, "terminal_counts": terminal})

    session = begin("graph-composition")
    graph_rows = []
    finite = [-3.5, -2.5, -1.5, -.5, 0., .5, 1.5, 2.5, 3.5, 4.25, -0.]
    for shape in ((), (11,), (2, 3), (2, 1, 3, 2), (0,)):
        n = math.prod(shape)
        raw = struct.pack("<" + "f" * n, *[finite[i % len(finite)] for i in range(n)])
        seed = struct.pack("<" + "f" * n, *[(-1. if i % 2 else 1.) for i in range(n)])
        for mode in ("reciprocal_square", "square_reciprocal", "reciprocal_reciprocal", "fanout_left", "fanout_right", "fanout_reciprocal"):
            x = create(session, raw, shape, True)
            px = eager(raw, shape, True)
            if mode in ("reciprocal_square", "square_reciprocal", "reciprocal_reciprocal"):
                first_op, second_op = {"reciprocal_square": (17, 16), "square_reciprocal": (16, 17), "reciprocal_reciprocal": (17, 17)}[mode]
                first = session.run([(3, first_op, x)])[0]["value"]
                y = session.run([(3, second_op, first)])[0]["value"]
                functions = {16: torch.square, 17: torch.reciprocal}
                py = functions[second_op](functions[first_op](px))
                held = [first]
            else:
                first = session.run([(3, 17, x)])[0]["value"]
                second_op = 17 if mode == "fanout_reciprocal" else 16
                second = session.run([(3, second_op, x)])[0]["value"]
                left, right = (second, first) if mode == "fanout_right" else (first, second)
                y = session.run([(2, 1, left, right)])[0]["value"]
                pfirst, psecond = torch.reciprocal(px), (torch.reciprocal(px) if mode == "fanout_reciprocal" else torch.square(px))
                py = psecond + pfirst if mode == "fanout_right" else pfirst + psecond
                held = [first, second]
            assert read(session, y, n) == bytes(py.untyped_storage())
            capture("composition-forward", bytes(py.untyped_storage()))
            session.run([(41, token) for token in held])
            g = create(session, seed, shape)
            py.backward(eager(seed, shape))
            session.run([(29, y, g)])
            got = gradient(session, x, px.grad)
            session.run([(41, g), (41, y), (41, x)])
            graph_rows.append({"mode": mode, "shape": shape, "gradient_sha256": got,
                               "public_intermediates_released_before_backward": True})
    graph_terminal = old.finish(session, life, Memory)
    save(a.output / "graph-cases.json", {"rows": graph_rows, "terminal_counts": graph_terminal})

    session = begin("retention-and-controls")
    prior = begin("parent-controls", a.parent_build)
    controls = []
    raw = raw_words([0x80000000, 0, 0xbf800000, 0x7fc54321])
    seed = raw_words([0xbf800000, 0xffc12345, 0x80000000, 0x7f800000])
    x = create(session, raw, (4,), True)
    px = eager(raw, (4,), True)
    y, py = forward(session, x, px)
    g = create(session, seed, (4,))
    retained = []
    for keep in (True, True, False):
        py.backward(eager(seed, (4,)), retain_graph=keep)
        result = session.run([(58, y, g, int(keep))])[0]
        assert result["value"] == 0
        retained.append(gradient(session, x, px.grad))
    assert session.run([(58, y, g, 0)])[0]["value"] == 10
    try:
        py.backward(eager(seed, (4,)))
        raise AssertionError("Torch reused a released reciprocal graph")
    except RuntimeError as error:
        assert "second time" in str(error)
    session.run([(41, g), (41, y), (41, x)])
    controls.append({"retained_backward_gradients": retained, "released_backward_status": 10})
    for target in ("input", "output", "both"):
        raw = struct.pack("<4f", .5, -1.5, 2.5, 3.5)
        seed = raw_words([0x7fc00001, 0x7f800000, 0xff800000, 0x80000000])
        x = create(session, raw, (4,), True)
        px = eager(raw, (4,), True)
        y, py = forward(session, x, px)
        with torch.no_grad():
            if target in ("input", "both"):
                session.run([(95, x, w.bits(1.))]); px.add_(1.)
            if target in ("output", "both"):
                session.run([(95, y, w.bits(1.))]); py.add_(1.)
        g = create(session, seed, (4,))
        if target in ("output", "both"):
            try:
                py.backward(eager(seed, (4,)))
                raise AssertionError("Torch accepted a stale saved reciprocal output")
            except RuntimeError as error:
                assert "modified by an inplace operation" in str(error)
            session.error([(29, y, g)], 6)
            assert session.run([(59, x)])[0]["value"] == 0
            controls.append({"mutation": target, "saved_version_refusal": 6, "full_owner_rollback": True})
        else:
            py.backward(eager(seed, (4,)))
            session.run([(29, y, g)])
            got = gradient(session, x, px.grad)
            controls.append({"mutation": target, "gradient_sha256": got, "saved_version_refusal": False})
        session.run([(41, g), (41, y), (41, x)])
    raw = struct.pack("<2f", .5, -1.5)
    x, xp = create(session, raw, (2,), True), create(prior, raw, (2,), True)
    prior.error([(3, 17, xp)], 5)
    session.error([(3, 17, x), (3, 17, 0)], 1)
    session.run([(41, x)]); prior.run([(41, xp)])
    session.error([(3, 17, x)], 1)
    controls.append({"parent_F32_grad_refusal": 5, "prefix_failure_full_owner_rollback": True,
                     "stale_handle_refusal": 1})
    control_terminal = old.finish(session, life, Memory)
    parent_terminal = old.finish(prior, life, Memory)
    save(a.output / "controls.json", {"rows": controls, "terminal_counts": control_terminal,
                                      "parent_terminal_counts": parent_terminal})

    session = begin("resource-autograd")
    n = 8192
    raw = struct.pack("<f", -1.5) * n
    x = create(session, raw, (n,), True)
    request = w.packet([(3, 17, x)])
    limits = resource.prlimit(session.pid, resource.RLIMIT_AS)
    vm = int(next(line.split()[1] for line in Path(f"/proc/{session.pid}/status").read_text().splitlines()
                  if line.startswith("VmSize:"))) * 1024
    limit = vm + 1024 * 1024
    assert limits[1] == resource.RLIM_INFINITY or limit <= limits[1]
    live, refusal = [], None
    try:
        resource.prlimit(session.pid, resource.RLIMIT_AS, (limit, limits[1]))
        for attempt in range(128):
            before = session.owner()
            status, result = w.parse(session.exchange(request))
            if status:
                assert status == 3 and before == session.owner()
                refusal = attempt
                break
            live.append(result[0]["value"])
        assert refusal is not None, "resource probe did not reach allocation refusal"
    finally:
        if session.poll() is None:
            resource.prlimit(session.pid, resource.RLIMIT_AS, limits)
            assert resource.prlimit(session.pid, resource.RLIMIT_AS) == limits
    status, result = w.parse(session.exchange(request))
    assert status == 0 and len(result) == 1
    live.append(result[0]["value"])
    seed = raw_words([0xffc12345] * n)
    g = create(session, seed, (n,))
    px = eager(raw, (n,), True)
    torch.reciprocal(px).backward(eager(seed, (n,)))
    session.run([(29, live[-1], g)])
    got = gradient(session, x, px.grad)
    for y in live:
        assert read(session, y, n) == bytes(torch.reciprocal(eager(raw, (n,))).untyped_storage())
    session.run([(41, g)] + [(41, y) for y in live] + [(41, x)])
    resource_terminal = old.finish(session, life, Memory)
    resources = {"attempt": refusal, "outputs": len(live), "applied_limit": limit,
                 "original_limit": limits, "restored_limit": limits,
                 "same_request_recovered": True, "full_owner_rollback": True,
                 "gradient_after_recovery_sha256": got, "terminal_counts": resource_terminal}
    save(a.output / "resource.json", resources)
    expected_stream.close()
    save(a.output / "torch-expected.json", expected_rows)

    assert common.admit_build(a.repository, a.build)[0] == native
    assert common.admit_build(a.repository, a.parent_build)[0] == parent
    assert all(path.read_bytes() == raw for path, raw in {**bound, **parent_bound}.items())
    assert all(sha(Path(path).read_bytes()) == digest for path, digest in watched.items())
    assert admit_source(parent_source, (a.build / "runtime.hepta").read_bytes()) == source
    transports = []
    for directory in sorted(a.output.iterdir()):
        path = directory / "transport.json"
        if path.is_file():
            t = json.loads(path.read_bytes())
            expected = parent["native_sha256"] if directory.name == "parent-controls" else native["native_sha256"]
            assert t["exit_code"] == 0 and t["executable_sha256"] == expected and t["responses_before_stdin_eof"]
            transports.append({"name": directory.name, "frames": t["frames"],
                               "executable_sha256": expected, "receipt_sha256": sha(path.read_bytes())})
    return {"schema": "heptatorch.reciprocal-f32-autograd-qualification.v1", "status": "SCOPED_PASS",
            "native_executed": True, "pytorch_executed": True, "oracle_checks": oracle["oracle_checks"],
            "native_sha256": native["native_sha256"], "source_sha256": native["source_sha256"],
            "parent_native_sha256": parent["native_sha256"], "source_admission": source,
            "autograd_cases": len(rows), "seeded_backward_rounds": backward_rounds,
            "autograd_elements": sum(row["elements"] for row in rows),
            "special_scalar_pairs": len(pairs), "graph_compositions": len(graph_rows),
            "saved_version_and_retention_controls": controls, "actual_resource_controls": [resources],
            "terminal_counts": {"autograd": terminal, "graphs": graph_terminal, "controls": control_terminal},
            "transports": transports, "frames": sum(row["frames"] for row in transports),
            "torch_expected_stream_sha256": sha((a.output / "torch-expected.frames.bin").read_bytes()),
            "torch_expected_records_sha256": sha((a.output / "torch-expected.json").read_bytes()),
            "input_pins": watched, "canonical_credit": False,
            "full_reciprocal_derivative_contract_complete": False, "full_pytorch_rewrite_complete": False}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("repository", "build", "parent-build", "parent-source", "install-report", "output"):
        parser.add_argument("--" + name, type=lambda value: Path(value).absolute(), required=True)
    a = parser.parse_args()
    if sys.flags.optimize:
        raise ValueError("assertions must remain enabled")
    a.output.mkdir(parents=True, exist_ok=False)
    try:
        report = qualify(a)
        save(a.output / "qualification.json", report)
        print(json.dumps({key: report[key] for key in ("status", "autograd_cases", "seeded_backward_rounds",
                         "special_scalar_pairs", "graph_compositions", "frames", "native_sha256")}, sort_keys=True))
    except BaseException as error:
        for stream in EXPECTED_STREAMS:
            if not stream.closed:
                stream.close()
        for session in SESSIONS:
            if session.poll() is None:
                session.finish()
        save(a.output / "failure.json", {"status": "FAIL", "error": str(error), "traceback": traceback.format_exc()})
        raise


if __name__ == "__main__":
    main()
