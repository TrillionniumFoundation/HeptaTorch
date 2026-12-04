#!/usr/bin/env python3
"""Execute typed sign, storage/layout, zero-gradient and allocation comparisons."""
import argparse
import hashlib
import importlib.util
import itertools
import json
import math
from pathlib import Path
import resource
import struct
import sys
import traceback

HERE = Path(__file__).resolve().parent
PINS = {
    "common": ("unified_cpu/qualify.py", "4e39fabfcdf2975b40f024420163e1af02926e98b17f9de1b95c68353ed95b8b"),
    "prod": ("opt_in_integral_prod/qualify.py", "63cccdb9af6dcd5d848850e0ba25c1160c3440d0c004bb0283edbd86c8e396b5"),
    "life": ("opt_in_count_nonzero/lifecycle.py", "651a647df22f60576993488ffa4269f2b6beac23d92f5a19b7403516c3897ab8"),
    "count": ("opt_in_count_nonzero/qualify.py", "06429cf85a2f813657443ed785e728fa99379b9125058282c62576980663c3d2"),
    "logical": ("verify_existing_logical/qualify.py", "0d8a5ccc94cc9f7a6c6897247d091e9c7e1f1566c76e4acce1484f75d0469917"),
    "round": ("opt_in_round_rne/qualify.py", "e517317bdfbbe668e0278530837fa0e36aaad083d8b9723b781e7f9fa1a5ea24"),
    "words": ("opt_in_round_rne/observe.py", "0dc07f8a121e082ce6bdd9fcc8d0d864e676ae0545bcbedc9952cdd304f3e7c2"),
}
DTYPES = (0, 1, 2, 4, 5, 6)
FORMATS = {0: "I", 1: "B", 2: "Q", 4: "Q", 5: "H", 6: "H"}


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def save(path, value):
    path.write_text(json.dumps(value, indent=2, sort_keys=True) + "\n")


def load(path, name, pin=None):
    if pin and sha(path.read_bytes()) != pin:
        raise ValueError("verification source changed: " + str(path))
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def dependencies(repository):
    prefix = repository / "tools/current_runtime"
    return {name: load(prefix / path, "sign_" + name, pin) for name, (path, pin) in PINS.items()}


def qualify(a, modules, project):
    common, prod, life, count, logical, old, word_source = [modules[key] for key in PINS]
    build, build_inputs = common.admit_build(a.repository, a.build)
    parent_build, parent_inputs = common.admit_build(a.repository, a.parent_build)
    parent = a.parent_source.read_bytes()
    assert parent_build["source_sha256"] == project.PARENT
    assert (a.parent_build / "runtime.hepta").read_bytes() == parent
    source = project.verify(parent, (a.build / "runtime.hepta").read_bytes())
    torch, provenance = common.oracle(a.repository, a.output, a.install_report)
    w = prod.load(a.repository / "tests/integer_tensor_review/wire/protocol.py", "sign_wire", prod.WIRE)
    prod.bind(a.repository / "tests/half_logical/native.py", prod.OWNER)
    sys.path.insert(0, str(a.repository / "tests"))
    from half_logical.native import Memory
    types = {0: torch.float32, 1: torch.bool, 2: torch.int64, 4: torch.float64,
             5: torch.float16, 6: torch.bfloat16}
    blobs = a.output / "oracle-blobs"
    blobs.mkdir()

    def blob(raw):
        pin = sha(raw)
        path = blobs / (pin + ".bin")
        if path.exists():
            assert path.read_bytes() == raw
        else:
            path.write_bytes(raw)
        return {"sha256": pin, "bytes": len(raw)}

    def eager(dtype, shape, raw, requires=False):
        x = torch.frombuffer(bytearray(raw), dtype=types[dtype]).reshape(shape) if raw else torch.empty(shape, dtype=types[dtype])
        return x.requires_grad_(requires)

    def start(name):
        s = w.Session(a.build / "heptatorch", directory=a.output / name)
        count.initialize(prod, w, s, Memory, life)
        return s

    def finish(s):
        return old.finish(s, life, Memory)

    def read(s, token, number):
        row = s.run([(98, token, 0, number)])[0]
        assert row["value"] == number
        return row["payload"]

    def output(s, token, expected, dtype, parents=()):
        meta = prod.meta(w, s, token)
        physical, node = prod.physical(s, Memory, token, meta)
        raw = bytes(expected.untyped_storage())
        # A pointwise output owns dense storage even when its logical order is strided.
        logical_raw = bytes(expected.contiguous().untyped_storage())
        assert physical == raw, ("physical output", dtype, meta, physical[:64].hex(), raw[:64].hex())
        assert read(s, token, expected.numel()) == logical_raw, ("logical output", dtype)
        assert tuple(meta["shape"][:meta["rank"]]) == tuple(expected.shape)
        assert tuple(meta["strides"][:meta["rank"]]) == tuple(expected.stride()), (dtype, meta, expected.stride())
        assert (meta["numel"], meta["storage_bytes"]) == (expected.numel(), len(raw))
        assert meta["requires_grad"] == int(expected.requires_grad)
        assert meta["storage_offset"] == meta["version"] == expected.storage_offset() == expected._version == 0
        assert node[72] == dtype
        assert all(meta["storage_id"] != p["storage_id"] and meta["version_id"] != p["version_id"] for p in parents)
        if expected.requires_grad:
            assert node[5] == 52 and node[35] == node[36] == node[37] == 0
        else:
            assert node[5] == node[51] == 0
        return meta, {"physical": blob(raw), "logical": blob(logical_raw),
                      "shape": list(expected.shape), "strides": list(expected.stride())}

    rows = []

    def case(s, dtype, x, token, handles, label):
        raw = bytes(x.untyped_storage())
        before = prod.meta(w, s, token)
        physical_before = prod.physical(s, Memory, token, before)
        assert physical_before[0] == raw
        expected = torch.sign(x)
        y = s.run([(3, 18, token)])[0]["value"]
        ym, obs = output(s, y, expected, dtype, [before])
        assert prod.meta(w, s, token) == before
        assert prod.physical(s, Memory, token, before) == physical_before
        assert bytes(x.untyped_storage()) == raw
        s.run([(41, handle) for handle in dict.fromkeys(handles)])
        assert prod.physical(s, Memory, y, ym)[0] == bytes(expected.untyped_storage())
        assert read(s, y, expected.numel()) == bytes(expected.contiguous().untyped_storage())
        s.run([(41, y)])
        assert life.counts(s.owner(), Memory)["valid_descriptors"] == 0
        rows.append({"dtype": dtype, "case": label, "input": blob(raw),
                     "shape": list(x.shape), "strides": list(x.stride()),
                     "storage_offset_elements": x.storage_offset(), "elements": x.numel(),
                     "expected": obs, "input_unchanged": True, "fresh_storage_and_version": True,
                     "result_survives_input_release": True})

    terminals = {}
    for dtype in DTYPES:
        values = [0, 1] if dtype == 1 else word_source.words(dtype)
        raw = struct.pack("<" + FORMATS[dtype] * len(values), *values)
        s = start("exhaustive-" + str(dtype))
        x = eager(dtype, (len(values),), raw)
        token = prod.create(w, s, dtype, x.shape, raw)
        case(s, dtype, x, token, [token], "all-half-encodings" if dtype in (5, 6) else "exponent-boundaries-and-random-words")
        terminals["exhaustive-" + str(dtype)] = finish(s)
        s = start("layouts-" + str(dtype))
        for recipe in logical.families():
            x, raw, factory_dtype, factory_raw, conversion = count.fixture(torch, logical, dtype, recipe, False)
            token, handles = count.create_input(prod, logical, w, s, dtype, recipe, False, factory_dtype, factory_raw, conversion)
            case(s, dtype, x, token, handles, recipe[0])
        # Vector boundaries and scalar tails retain signed zeros and NaN classes.
        pattern = values[:8] + values[len(values)//2:len(values)//2+8] + values[-8:]
        for n in (1, 7, 8, 9, 15, 16, 17, 31, 32, 33, 63, 64, 65, 257):
            raw = struct.pack("<" + FORMATS[dtype] * n, *(pattern[i % len(pattern)] for i in range(n)))
            token = prod.create(w, s, dtype, (n,), raw)
            case(s, dtype, eager(dtype, (n,), raw), token, [token], "tail-" + str(n))
        terminals["layouts-" + str(dtype)] = finish(s)
    save(a.output / "forward.json", {"cases": len(rows), "rows": rows, "terminal_counts": terminals})

    def gradient(s, token, expected):
        assert s.run([(59, token)])[0]["value"] == 1
        assert expected is not None
        # Public .grad is a tensor for both leaves and retained nonleaves;
        # command11 intentionally only reads the original leaf gradient route.
        handle = s.run([(91, token)])[0]["value"]
        assert handle != 0
        meta = prod.meta(w, s, handle)
        assert tuple(meta["shape"][:meta["rank"]]) == tuple(expected.shape)
        assert tuple(meta["strides"][:meta["rank"]]) == tuple(expected.stride())
        raw = bytes(expected.contiguous().untyped_storage())
        got = read(s, handle, expected.numel())
        assert got == raw, ("gradient", got.hex(), raw.hex())
        assert prod.physical(s, Memory, handle, meta)[0] == bytes(expected.untyped_storage())
        s.run([(41, handle)])
        return blob(raw)

    s = start("autograd")
    grad_rows = []
    # Independent Torch backward supplies expectations for every input and seed.
    seeds = [0, 0x80000000, 0x3f800000, 0xbf800000, 1, 0x80000001,
             0x7f800000, 0xff800000, 0x7f800001, 0xff800001, 0x7fc12345]
    for recipe in logical.families():
        px, raw, fd, fr, convert = count.fixture(torch, logical, 0, recipe, True)
        # fixture exposes a leaf after view construction; retain_grad covers either shape.
        px.retain_grad()
        token, handles = count.create_input(prod, logical, w, s, 0, recipe, True, fd, fr, convert)
        # Match the oracle's retain_grad request for public nonleaf views.
        s.run([(93, token)])
        n = px.numel()
        before = prod.meta(w, s, token)
        rounds = []
        for shift in (0, 4, 8):
            seed = struct.pack("<" + "I" * n, *(seeds[(i + shift) % len(seeds)] for i in range(n)))
            g = prod.create(w, s, 0, px.shape, seed)
            y = s.run([(3, 18, token)])[0]["value"]
            py = torch.sign(px)
            output(s, y, py, 0, [before])
            py.backward(eager(0, px.shape, seed), retain_graph=True)
            s.run([(29, y, g)])
            rounds.append({"seed": blob(seed), "gradient": gradient(s, token, px.grad)})
            s.run([(41, y), (41, g)])
        assert prod.meta(w, s, token) == before
        assert prod.physical(s, Memory, token, before)[0] == raw
        s.run([(70, token)])
        assert s.run([(59, token)])[0]["value"] == 0
        px.grad = None
        py = torch.sign(px)
        seed = struct.pack("<f", float("nan")) * n
        y = s.run([(3, 18, token)])[0]["value"]
        g = prod.create(w, s, 0, px.shape, seed)
        py.backward(eager(0, px.shape, seed), retain_graph=True)
        s.run([(29, y, g)])
        rematerialized = gradient(s, token, px.grad)
        s.run([(41, y), (41, g)] + [(41, h) for h in dict.fromkeys(handles)])
        grad_rows.append({"case": recipe[0], "shape": list(px.shape), "strides": list(px.stride()),
                          "input": blob(raw), "rounds": rounds, "rematerialized": rematerialized})
    terminals["autograd"] = finish(s)
    save(a.output / "autograd.json", {"rows": grad_rows, "terminal": terminals["autograd"]})

    s = start("graphs-and-controls")
    graph_rows, controls = [], []
    for shape, mode in itertools.product(((), (9,), (2, 3), (2, 1, 3, 2), (0,)),
            ("sign-square", "square-sign", "sign-sign", "fanout-left", "fanout-right")):
        n = math.prod(shape)
        values = [-3.5, -2., -0., 0., .5, 1.5, 2.5, 3.5, -1.]
        raw = struct.pack("<" + "f" * n, *(values[i % len(values)] for i in range(n)))
        x = prod.create(w, s, 0, shape, raw, 1)
        px = eager(0, shape, raw, True)
        if mode == "sign-square":
            first = s.run([(3, 18, x)])[0]["value"]
            y = s.run([(3, 16, first)])[0]["value"]
            py, held = torch.square(torch.sign(px)), [first]
        elif mode == "square-sign":
            first = s.run([(3, 16, x)])[0]["value"]
            y = s.run([(3, 18, first)])[0]["value"]
            py, held = torch.sign(torch.square(px)), [first]
        elif mode == "sign-sign":
            first = s.run([(3, 18, x)])[0]["value"]
            y = s.run([(3, 18, first)])[0]["value"]
            py, held = torch.sign(torch.sign(px)), [first]
        else:
            sign = s.run([(3, 18, x)])[0]["value"]
            sq = s.run([(3, 16, x)])[0]["value"]
            lhs, rhs = (sign, sq) if mode == "fanout-left" else (sq, sign)
            y = s.run([(2, 1, lhs, rhs)])[0]["value"]
            py = torch.sign(px) + torch.square(px) if mode == "fanout-left" else torch.square(px) + torch.sign(px)
            held = [sign, sq]
        assert read(s, y, n) == bytes(py.untyped_storage())
        s.run([(41, h) for h in held])
        seed = struct.pack("<f", 1.) * n
        g = prod.create(w, s, 0, shape, seed)
        py.backward(eager(0, shape, seed))
        s.run([(29, y, g)])
        got = gradient(s, x, px.grad)
        s.run([(41, y), (41, x), (41, g)])
        graph_rows.append({"mode": mode, "shape": shape, "gradient": got, "public_intermediates_released": True})
    for target in ("input", "output", "both"):
        raw = struct.pack("<4f", -1., -0., 0., 2.)
        x = prod.create(w, s, 0, (4,), raw, 1)
        px = eager(0, (4,), raw, True)
        y = s.run([(3, 18, x)])[0]["value"]
        py = torch.sign(px)
        with torch.no_grad():
            if target in ("input", "both"):
                s.run([(95, x, w.bits(1.))]); px.add_(1.)
            if target in ("output", "both"):
                s.run([(95, y, w.bits(1.))]); py.add_(1.)
        seed = struct.pack("<4I", 0x7fc00001, 0x7f800000, 0xff800000, 0x80000000)
        g = prod.create(w, s, 0, (4,), seed)
        py.backward(eager(0, (4,), seed))
        s.run([(29, y, g)])
        controls.append({"mutated": target, "gradient": gradient(s, x, px.grad)})
        s.run([(41, g), (41, x), (41, y)])
    for dtype in DTYPES:
        raw = struct.pack("<" + FORMATS[dtype] * 2, 0, 1)
        x = prod.create(w, s, dtype, (2,), raw)
        s.error([(3, 18, x), (3, 18, 0)], 1)
        replies = s.run([(3, 18, x), (3, 18, w.reference(1))])
        expected = torch.sign(eager(dtype, (2,), raw))
        output(s, replies[0]["value"], expected, dtype)
        output(s, replies[1]["value"], torch.sign(expected), dtype)
        s.run([(41, x)] + [(41, row["value"]) for row in replies])
        s.error([(3, 18, x)], 1)
        controls.append({"dtype": dtype, "failed_suffix_exact_owner_rollback": True,
                         "same_frame_result_references": True, "stale_handle_status": 1})
    terminals["graphs-and-controls"] = finish(s)
    save(a.output / "graphs-and-controls.json", {"graphs": graph_rows, "controls": controls})

    resources = []
    for dtype, requires in [(d, False) for d in DTYPES] + [(0, True)]:
        s = start("resource-" + str(dtype) + "-" + str(int(requires)))
        n = 8192
        xref = torch.full((n,), -1 if dtype != 1 else True, dtype=types[dtype], requires_grad=requires)
        raw = bytes(xref.untyped_storage())
        x = prod.create(w, s, dtype, (n,), raw, int(requires))
        expected = torch.sign(xref)
        request = w.packet([(3, 18, x)])
        before_meta = prod.meta(w, s, x)
        prior = resource.prlimit(s.pid, resource.RLIMIT_AS)
        status_file = Path(f"/proc/{s.pid}/status").read_bytes()
        vm = int(next(line.split()[1] for line in status_file.decode().splitlines() if line.startswith("VmSize:"))) * 1024
        limit = vm + 512 * 1024
        assert prior[1] == resource.RLIM_INFINITY or limit <= prior[1]
        (s.directory / "before.status").write_bytes(status_file)
        live, attempts, refusal = [], [], None
        try:
            resource.prlimit(s.pid, resource.RLIMIT_AS, (limit, prior[1]))
            for attempt in range(128):
                before = s.owner()
                status, replies = w.parse(s.exchange(request))
                attempts.append({"attempt": attempt, "status": status})
                if status:
                    assert status == 3 and not replies and before == s.owner()
                    refusal = attempt
                    break
                live.append(replies[0]["value"])
            assert refusal is not None, "real native allocation shortage not reached"
        finally:
            if s.poll() is None:
                resource.prlimit(s.pid, resource.RLIMIT_AS, prior)
                assert resource.prlimit(s.pid, resource.RLIMIT_AS) == prior
        status, replies = w.parse(s.exchange(request))
        assert status == 0 and len(replies) == 1
        live.append(replies[0]["value"])
        for y in live:
            output(s, y, expected, dtype, [before_meta])
        result = {"dtype": dtype, "requires_grad": requires, "attempts": attempts,
                  "refusal_attempt": refusal, "original_limit": prior, "applied_limit": limit,
                  "same_request_sha256": sha(request), "same_request_recovered": True,
                  "full_owner_rollback": True, "outputs_checked": len(live)}
        if requires:
            seed = struct.pack("<f", float("nan")) * n
            g = prod.create(w, s, 0, (n,), seed)
            expected.backward(torch.full((n,), float("nan")))
            s.run([(29, live[-1], g)])
            result["gradient_after_recovery"] = gradient(s, x, xref.grad)
            s.run([(41, g)])
        s.run([(41, x)] + [(41, y) for y in live])
        result["terminal_counts"] = finish(s)
        resources.append(result)
    save(a.output / "resources.json", resources)
    assert common.admit_build(a.repository, a.build)[0] == build
    assert common.admit_build(a.repository, a.parent_build)[0] == parent_build
    assert all(path.read_bytes() == raw for path, raw in {**build_inputs, **parent_inputs}.items())
    assert source == project.verify(parent, (a.build / "runtime.hepta").read_bytes())
    transports = []
    for path in sorted(a.output.glob("*/transport.json")):
        r = json.loads(path.read_bytes())
        assert r["exit_code"] == 0 and r["executable_sha256"] == build["native_sha256"] and r["responses_before_stdin_eof"]
        transports.append({"name": path.parent.name, "frames": r["frames"], "receipt_sha256": sha(path.read_bytes()),
                           "requests_sha256": sha((path.parent / "requests.frames.bin").read_bytes()),
                           "responses_sha256": sha((path.parent / "responses.frames.bin").read_bytes())})
    return {"schema": "heptatorch.typed-sign-qualification.v1", "status": "SCOPED_PASS",
            "source_admission": source, "source_sha256": build["source_sha256"], "native_sha256": build["native_sha256"],
            "oracle_provenance": provenance, "torch": torch.__version__, "torch_git": torch.version.git_version,
            "forward_cases": len(rows), "forward_elements": sum(row["elements"] for row in rows),
            "autograd_cases": len(grad_rows), "seeded_backward_rounds": 4 * len(grad_rows),
            "graph_compositions": len(graph_rows), "controls": len(controls), "actual_resource_controls": len(resources),
            "frames": sum(r["frames"] for r in transports), "transports": transports,
            "full_pytorch_rewrite_complete": False, "canonical_credit": False}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("repository", "build", "parent-build", "parent-source", "install-report", "output"):
        parser.add_argument("--" + name, required=True, type=lambda value: Path(value).absolute())
    a = parser.parse_args()
    assert not sys.flags.optimize
    a.output.mkdir(parents=True, exist_ok=False)
    try:
        modules = dependencies(a.repository)
        project = load(HERE / "project.py", "sign_project")
        watched = {str(a.repository / "tools/current_runtime" / path): pin for path, pin in PINS.values()}
        for path in (HERE / "project.py", HERE / "sign.hepta", Path(__file__), a.install_report):
            watched[str(path)] = sha(path.read_bytes())
        report = qualify(a, modules, project)
        assert all(sha(Path(path).read_bytes()) == pin for path, pin in watched.items())
        report["input_pins"] = watched
        save(a.output / "qualification.json", report)
        print(json.dumps({k: report[k] for k in ("status", "forward_cases", "forward_elements", "autograd_cases",
              "seeded_backward_rounds", "graph_compositions", "actual_resource_controls", "frames", "native_sha256")}, sort_keys=True))
    except BaseException as error:
        save(a.output / "failure.json", {"status": "FAIL", "error": str(error), "traceback": traceback.format_exc()})
        raise


if __name__ == "__main__":
    main()
