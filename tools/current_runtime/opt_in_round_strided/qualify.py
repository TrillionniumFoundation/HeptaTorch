#!/usr/bin/env python3
"""Execute strided native round with exact Torch layout, words, and ownership checks."""
import argparse
import hashlib
import importlib.util
import itertools
import json
import math
import os
from pathlib import Path
import resource
import struct
import sys
import traceback

HERE = Path(__file__).resolve().parent
PINS = {
    "round": ("opt_in_round_rne/qualify.py", "e517317bdfbbe668e0278530837fa0e36aaad083d8b9723b781e7f9fa1a5ea24"),
    "observer": ("opt_in_round_rne/observe.py", "0dc07f8a121e082ce6bdd9fcc8d0d864e676ae0545bcbedc9952cdd304f3e7c2"),
    "common": ("unified_cpu/qualify.py", "4e39fabfcdf2975b40f024420163e1af02926e98b17f9de1b95c68353ed95b8b"),
    "prod": ("opt_in_integral_prod/qualify.py", "63cccdb9af6dcd5d848850e0ba25c1160c3440d0c004bb0283edbd86c8e396b5"),
    "count": ("opt_in_count_nonzero/qualify.py", "06429cf85a2f813657443ed785e728fa99379b9125058282c62576980663c3d2"),
    "life": ("opt_in_count_nonzero/lifecycle.py", "651a647df22f60576993488ffa4269f2b6beac23d92f5a19b7403516c3897ab8"),
}
DTYPES = (0, 4, 5, 6, 2)
WIDTH = {0: 4, 2: 8, 4: 8, 5: 2, 6: 2}


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def save(path, value):
    path.write_text(json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + "\n")


def load(path, name, expected=None):
    if expected and sha(path.read_bytes()) != expected:
        raise ValueError("round-strided helper digest mismatch: " + str(path))
    spec = importlib.util.spec_from_file_location(name, path)
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    return result


def dependencies(repo):
    root = repo / "tools/current_runtime"
    result = {name: load(root / path, "round_strided_" + name, digest)
              for name, (path, digest) in PINS.items()}
    result["project"] = load(HERE / "project.py", "round_strided_project")
    return result


def shape_strides(shape):
    stride = 1
    result = []
    for size in reversed(shape):
        result.append(stride)
        stride *= max(1, size)
    return tuple(reversed(result))


def layouts():
    # The dimensions and stride order vary independently. Gapped versions
    # exercise TensorIterator's compact output order instead of merely copying
    # a nonoverlapping dense permutation.
    for shape in ((2, 3), (2, 3, 4), (2, 1, 3), (2, 3, 2, 4)):
        for order in itertools.permutations(range(len(shape))):
            for gap in (1, 2):
                strides, step = [0] * len(shape), gap
                for axis in order:
                    strides[axis] = step
                    step *= max(1, shape[axis])
                offset = 3 if gap == 2 else 0
                span = offset + 1 + sum((size - 1) * stride for size, stride in zip(shape, strides))
                yield {"name": "axis-permutation", "backing": (span + 4,),
                       "shape": shape, "strides": tuple(strides), "offset": offset,
                       "axis_order": order, "gap": gap}
    for label, shape, strides, offset, backing in (
        ("scalar-offset", (), (), 5, 9),
        ("singleton-stride", (1, 6), (99, 1), 0, 8),
        ("singleton-middle", (2, 1, 3), (3, 17, 1), 2, 10),
        ("singleton-transpose", (2, 1, 3), (1, 17, 2), 1, 8),
        ("all-singletons", (1, 1, 1, 1), (99, 77, 55, 33), 4, 8),
        ("overlap", (3, 3), (1, 1), 2, 10),
        ("overlap-unequal", (2, 4), (2, 1), 1, 10),
        ("equal-stride-unequal-extents", (2, 3), (1, 1), 2, 8),
        ("zero-stride", (3, 2, 4), (0, 1, 0), 1, 4),
        ("all-zero-strides", (2, 3, 4), (0, 0, 0), 3, 5),
        ("zero-inner-axis", (2, 3), (1, 0), 2, 6),
        ("zero-outer-axis", (2, 3), (0, 1), 2, 7),
        ("diagonal", (5,), (6,), 0, 25),
        ("channels-last", (2, 3, 4, 5), (60, 1, 15, 3), 0, 120),
        ("channels-last-offset", (2, 3, 4, 5), (60, 1, 15, 3), 3, 126),
        ("empty-first", (0, 3), (20, 2), 3, 10),
        ("empty-last", (3, 0), (2, 20), 3, 10),
        ("empty-middle-rank3", (2, 0, 3), (99, 17, 2), 3, 10),
        ("empty-rank4", (2, 3, 0, 4), (31, 17, 7, 2), 3, 10),
        ("empty-high-offset", (0, 3), (20, 2), 1 << 30, 10),
    ):
        yield {"name": label, "backing": (backing,), "shape": shape,
               "strides": strides, "offset": offset}


def patterns(dtype):
    if dtype == 2:
        return (0, 1, 3, (1 << 63) - 1, 1 << 63, (1 << 64) - 1, (1 << 64) - 3, 1 << 52)
    mantissa, exponent, bias = {0: (23, 8, 127), 4: (52, 11, 1023),
                                5: (10, 5, 15), 6: (7, 8, 127)}[dtype]
    sign = 1 << (mantissa + exponent)
    half = (bias - 1) << mantissa
    one = bias << mantissa
    infinity = ((1 << exponent) - 1) << mantissa
    values = (0, 1, half - 1, half, half + 1, one, one + (1 << (mantissa - 1)),
              ((bias + 1) << mantissa) + (1 << (mantissa - 2)),
              infinity - 1, infinity, infinity | 1, infinity | (1 << (mantissa - 1)) | 37)
    return values + tuple(sign | word for word in values)


def fixture(torch, observer, dtype, layout):
    shape, strides, offset = layout["shape"], layout["strides"], layout["offset"]
    size = math.prod(layout["backing"])
    ty = {0: torch.float32, 2: torch.int64, 4: torch.float64, 5: torch.float16, 6: torch.bfloat16}[dtype]
    conversion = dtype in (5, 6)
    if conversion:
        # Public111 does not yet construct half views. Preserve-format cast
        # supplies reachable dense permutations, and its actual materialization
        # of gaps/overlap is explicitly recorded and compared.
        pattern = (0, 0x80000000, 0x3effffff, 0x3f000000, 0x3f000001,
                   0xbf000000, 0x3fc00000, 0xbfc00000, 0x40200000,
                   0xc0200000, 0x7f800000, 0xff800000, 0x7fc01234,
                   0xffc01234, 0x7f800001, 0xff800001)
        factory_dtype, fmt = 0, "I"
        factory_raw = struct.pack("<" + fmt * size, *(pattern[i % len(pattern)] for i in range(size)))
        root = torch.frombuffer(bytearray(factory_raw), dtype=torch.float32).reshape(layout["backing"])
        viewed = torch.as_strided(root, shape, strides, offset)
        x = viewed.to(ty)
        source_raw = bytes(x.untyped_storage())
    else:
        fmt = observer.FORMATS[dtype][0]
        pattern = patterns(dtype)
        factory_dtype = dtype
        factory_raw = struct.pack("<" + fmt * size, *(pattern[i % len(pattern)] for i in range(size)))
        root = torch.frombuffer(bytearray(factory_raw), dtype=ty).reshape(layout["backing"])
        x = torch.as_strided(root, shape, strides, offset)
        source_raw = factory_raw
    return x, factory_dtype, factory_raw, source_raw, conversion


def create_input(m, w, session, dtype, layout, factory_dtype, factory_raw, conversion):
    base = m["prod"].create(w, session, factory_dtype, layout["backing"], factory_raw)
    view = session.run([m["round"].view_packet(w, base, layout["shape"], layout["strides"], layout["offset"])])[0]["value"]
    handles = [view, base]
    token = view
    if conversion:
        token = session.run([(108, view, dtype, 0, 0)])[0]["value"]
        handles.insert(0, token)
    return token, handles


def check_output(m, w, decoder, session, token, expected, dtype, inputs):
    prod = m["prod"]
    meta = prod.meta(w, session, token)
    physical, node = prod.physical(session, decoder, token, meta)
    storage = bytes(expected.untyped_storage())
    logical = bytes(expected.contiguous().untyped_storage())
    result = session.run([(98, token, 0, expected.numel())])[0]
    assert tuple(meta["shape"][:meta["rank"]]) == tuple(expected.shape)
    assert tuple(meta["strides"][:meta["rank"]]) == tuple(expected.stride()), (meta, tuple(expected.stride()))
    assert meta["numel"] == expected.numel()
    assert meta["storage_bytes"] == len(storage) == expected.numel() * WIDTH[dtype]
    assert meta["requires_grad"] == meta["storage_offset"] == meta["version"] == 0
    assert result["value"] == expected.numel() and result["payload"] == logical, (dtype, "logical words")
    assert physical == storage, (dtype, "physical words", physical.hex(), storage.hex())
    assert node[72] == dtype and [node[index // 8] for index in m["count"].NO_EDGES] == [0] * len(m["count"].NO_EDGES)
    assert all(meta["storage_id"] != item["storage_id"] and meta["version_id"] != item["version_id"] for item in inputs)
    return meta, storage, logical


def round_layouts(a, m, w, decoder, torch):
    prod, life, previous = m["prod"], m["life"], m["round"]
    candidate = w.Session(a.build / "heptatorch", directory=a.output / "strided")
    parent = w.Session(a.parent_build / "heptatorch", directory=a.output / "parent-strided")
    baseline = m["count"].initialize(prod, w, candidate, decoder, life)
    parent_baseline = m["count"].initialize(prod, w, parent, decoder, life)
    rows, constructor_boundaries = [], []
    for dtype, layout in itertools.product(DTYPES, layouts()):
        save(a.output / "current-fixture.json", {"dtype": dtype, "layout": layout})
        x, fd, factory, raw, conversion = fixture(torch, m["observer"], dtype, layout)
        expected = torch.round(x)
        if layout["name"] == "empty-high-offset" and dtype != 4:
            # This original public111 constructor rejects the high-offset
            # empty view before round is reached. Keep that observed gap as
            # an explicit same-parent boundary, rather than counting it as a
            # numerical round comparison or silently omitting the fixture.
            for label, session in (("candidate", candidate), ("parent", parent)):
                base = prod.create(w, session, fd, layout["backing"], factory)
                before_meta = prod.meta(w, session, base)
                before_owner = session.owner()
                request = previous.view_packet(w, base, layout["shape"], layout["strides"], layout["offset"])
                status, records = w.parse(session.exchange(w.packet([request])))
                assert status == 3 and records == [] and session.owner() == before_owner, (label, dtype, status)
                assert prod.meta(w, session, base) == before_meta
                assert prod.physical(session, decoder, base, before_meta)[0] == factory
                session.run([(41, base)])
                constructor_boundaries.append({"profile": label, "requested_dtype": dtype,
                                               "factory_dtype": fd, "recipe": layout,
                                               "torch_view_accepted": True, "native_status": status,
                                               "round_reached": False, "owner_rollback": True})
            continue
        token, handles = create_input(m, w, candidate, dtype, layout, fd, factory, conversion)
        old, old_handles = create_input(m, w, parent, dtype, layout, fd, factory, conversion)
        metadata = [prod.meta(w, candidate, handle) for handle in handles]
        snapshots = [prod.physical(candidate, decoder, handle, meta) for handle, meta in zip(handles, metadata)]
        own = candidate.owner()
        original = decoder(own["bytes"]).node(token)
        assert tuple(metadata[0]["shape"][:metadata[0]["rank"]]) == tuple(x.shape)
        assert tuple(metadata[0]["strides"][:metadata[0]["rank"]]) == tuple(x.stride())
        if dtype == 4 and x.numel() == 0 and x.storage_offset() > 134217728:
            # Current800's published empty F64 representation stores the
            # element offset tagged in bit63 and uses the live Storage base.
            # Compare the raw metadata and owned pointer, not an invented
            # physical address at an empty tensor's logical offset.
            memory = decoder(own["bytes"])
            storage_row = memory.row(2, original[27])
            tensor_row = memory.row(1, token)
            assert metadata[0]["storage_offset"] == (1 << 63) | x.storage_offset()
            assert original[29] == metadata[0]["storage_offset"]
            assert original[1] == original[4] == 0 and original[51] == original[83] == 1
            assert original[2] == (1 << 63) + storage_row[2]
            assert tensor_row[5] == tensor_row[7] == 0
        else:
            assert metadata[0]["storage_offset"] == x.storage_offset() * WIDTH[dtype]
        assert snapshots[0][0] == raw and snapshots[-1][0] == factory
        before = life.counts(own, decoder)
        output = candidate.run([(3, 27, token)])[0]["value"]
        after = life.counts(candidate.owner(), decoder)
        previous.delta(before, after, dtype, 1)
        output_meta, storage, logical = check_output(m, w, decoder, candidate, output, expected, dtype, metadata)
        assert decoder(candidate.owner()["bytes"]).node(token) == original
        assert bytes(x.untyped_storage()) == raw
        for handle, meta, snapshot in zip(handles, metadata, snapshots):
            assert prod.meta(w, candidate, handle) == meta
            assert prod.physical(candidate, decoder, handle, meta) == snapshot
        old_before = parent.owner()
        canonical = tuple(x.stride()) == shape_strides(tuple(x.shape))
        status, records = w.parse(parent.exchange(w.packet([(3, 27, old)])))
        if canonical:
            assert status == 0 and len(records) == 1
            check_output(m, w, decoder, parent, records[0]["value"], expected, dtype, [prod.meta(w, parent, old)])
            parent.run([(41, records[0]["value"])])
        else:
            assert status == 7 and records == [] and parent.owner() == old_before
        candidate.run([(41, handle) for handle in handles])
        assert prod.physical(candidate, decoder, output, output_meta)[0] == storage
        assert candidate.run([(98, output, 0, expected.numel())])[0]["payload"] == logical
        candidate.run([(41, output)])
        parent.run([(41, handle) for handle in old_handles])
        previous.delta(baseline, life.counts(candidate.owner(), decoder), dtype, 0)
        previous.delta(parent_baseline, life.counts(parent.owner(), decoder), dtype, 0)
        rows.append({"dtype": dtype, "recipe": layout, "conversion_to_reachable_half_layout": conversion,
                     "actual_input_shape": list(x.shape), "actual_input_strides": list(x.stride()),
                     "actual_input_offset": x.storage_offset(), "elements": expected.numel(),
                     "input_sha256": sha(raw), "factory_input_sha256": sha(factory),
                     "physical_output_sha256": sha(storage), "logical_output_sha256": sha(logical),
                     "output_strides": list(expected.stride()), "parent_status": status,
                     "newly_admitted_layout": not canonical, "input_unchanged": True,
                     "fresh_storage_and_version": True, "output_survives_input_release": True,
                     "counts_before": before, "counts_immediately_after": after})
    return rows, previous.finish(candidate, life, decoder), previous.finish(parent, life, decoder), constructor_boundaries


def controls(a, m, w, decoder, torch):
    prod, life, previous = m["prod"], m["life"], m["round"]
    session = w.Session(a.build / "heptatorch", directory=a.output / "controls")
    baseline = m["count"].initialize(prod, w, session, decoder, life)
    rows = []
    for bad in (0, 1):
        session.error([(3, 27, bad)], 1)
        rows.append({"name": "invalid-token", "status": 1})
    boolean = prod.create(w, session, 1, (3,), b"\x00\x01\x00")
    try:
        torch.round(torch.tensor([False, True]))
        raise AssertionError("Torch Bool round must refuse")
    except RuntimeError as error:
        torch_bool_refusal = str(error)
    session.error([(3, 27, boolean)], 7)
    session.run([(41, boolean)])
    rows.append({"name": "Bool-refusal", "status": 7, "torch_refusal": torch_bool_refusal})
    grad = prod.create(w, session, 0, (2, 3), struct.pack("<6f", .5, -1.5, 2.5, -2.5, 0, 4), requires=1)
    view = session.run([previous.view_packet(w, grad, (3, 2), (1, 3), 0)])[0]["value"]
    for token in (grad, view):
        session.error([(3, 27, token)], 5)
        rows.append({"name": "gradient-outside-profile", "status": 5})
    session.run([(41, view), (41, grad)])
    for dtype in DTYPES:
        layout = {"name": "chain", "backing": (12,), "shape": (3, 4), "strides": (1, 3), "offset": 0}
        x, fd, factory, raw, conversion = fixture(torch, m["observer"], dtype, layout)
        token, handles = create_input(m, w, session, dtype, layout, fd, factory, conversion)
        original = prod.meta(w, session, token)
        before = life.counts(session.owner(), decoder)
        records = session.run([(3, 27, token), (3, 27, w.reference(1))])
        previous.delta(before, life.counts(session.owner(), decoder), dtype, 2)
        first = torch.round(x)
        first_meta, _, _ = check_output(m, w, decoder, session, records[0]["value"], first, dtype, [original])
        check_output(m, w, decoder, session, records[1]["value"], torch.round(first), dtype, [original, first_meta])
        session.error([(3, 27, token), (3, 27, 0)], 1)
        session.run([(41, handle) for handle in handles] + [(41, row["value"]) for row in records])
        session.error([(3, 27, token)], 1)
        previous.delta(baseline, life.counts(session.owner(), decoder), dtype, 0)
        rows.append({"name": "strided-same-frame-chain-and-prefix-rollback", "dtype": dtype,
                     "outputs": 2, "owner_rollback": True, "stale_status": 1})
    return rows, previous.finish(session, life, decoder)


def exhaustion(a, m, w, decoder, torch):
    prod, life, previous = m["prod"], m["life"], m["round"]
    rows = []
    for dtype in DTYPES:
        directory = a.output / ("strided-resource-dtype" + str(dtype))
        session = w.Session(a.build / "heptatorch", directory=directory)
        baseline = m["count"].initialize(prod, w, session, decoder, life)
        layout = {"name": "strided-oom", "backing": (128 * 129 + 1,),
                  "shape": (128, 128), "strides": (1, 129), "offset": 1}
        x, fd, factory, raw, conversion = fixture(torch, m["observer"], dtype, layout)
        token, handles = create_input(m, w, session, dtype, layout, fd, factory, conversion)
        expected = torch.round(x)
        metadata = [prod.meta(w, session, handle) for handle in handles]
        snapshots = [prod.physical(session, decoder, handle, meta) for handle, meta in zip(handles, metadata)]
        request = w.packet([(3, 27, token)])
        initial = session.owner()
        statm = Path(f"/proc/{session.pid}/statm").read_bytes()
        (directory / "before.statm").write_bytes(statm)
        (directory / "before.limits").write_bytes(Path(f"/proc/{session.pid}/limits").read_bytes())
        prior = resource.prlimit(session.pid, resource.RLIMIT_AS)
        virtual = int(statm.split()[0]) * os.sysconf("SC_PAGE_SIZE")
        page = lambda size: (size + 4095) & ~4095
        limit = virtual + page(initial["length"] + 16) + page(5056 + 16) + 65536
        assert prior[1] == resource.RLIM_INFINITY or limit <= prior[1]
        resource.prlimit(session.pid, resource.RLIMIT_AS, (limit, prior[1]))
        assert resource.prlimit(session.pid, resource.RLIMIT_AS) == (limit, prior[1])
        live, attempts, refused = [], [], None
        try:
            for attempt in range(32):
                before = session.owner()
                before_counts = life.counts(before, decoder)
                status, records = w.parse(session.exchange(request))
                after = session.owner()
                after_counts = life.counts(after, decoder)
                attempts.append({"attempt": attempt + 1, "status": status,
                                 "before": life.save_owner(directory / "owners", before),
                                 "after": life.save_owner(directory / "owners", after),
                                 "before_counts": before_counts, "after_counts": after_counts})
                if status:
                    assert status == 3 and records == [] and before == after and before_counts == after_counts
                    refused = attempt + 1
                    break
                assert len(records) == 1
                previous.delta(before_counts, after_counts, dtype, 1)
                live.append(records[0]["value"])
            assert refused is not None
        finally:
            if session.poll() is None:
                resource.prlimit(session.pid, resource.RLIMIT_AS, prior)
                assert resource.prlimit(session.pid, resource.RLIMIT_AS) == prior
        status, records = w.parse(session.exchange(request))
        assert status == 0 and len(records) == 1
        live.append(records[0]["value"])
        for handle, meta, snapshot in zip(handles, metadata, snapshots):
            assert prod.meta(w, session, handle) == meta and prod.physical(session, decoder, handle, meta) == snapshot
        parents = metadata.copy()
        for output in live:
            result_meta, storage, logical = check_output(m, w, decoder, session, output, expected, dtype, parents)
            parents.append(result_meta)
        session.run([(41, handle) for handle in handles])
        for output in live:
            assert session.run([(98, output, 0, expected.numel())])[0]["payload"] == logical
            assert prod.physical(session, decoder, output, prod.meta(w, session, output))[0] == storage
            session.run([(41, output)])
        previous.delta(baseline, life.counts(session.owner(), decoder), dtype, 0)
        rows.append({"dtype": dtype, "actual_input_strides": list(x.stride()),
                     "requested_layout": layout, "applied_limit": limit, "prior_limit": prior,
                     "oom_attempt": refused, "attempts": attempts, "request_sha256": sha(request),
                     "full_owner_rollback": True, "identical_request_succeeds_after_limit_restore": True,
                     "restored_limit": prior, "live_outputs_checked": len(live),
                     "terminal_counts": previous.finish(session, life, decoder)})
    return rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("repository", "build", "parent-build", "parent-source", "install-report", "output"):
        parser.add_argument("--" + name, type=lambda value: Path(value).absolute(), required=True)
    a = parser.parse_args()
    assert not sys.flags.optimize
    a.output.mkdir(parents=True, exist_ok=False)
    try:
        m = dependencies(a.repository)
        build, bound = m["common"].admit_build(a.repository, a.build)
        parent_build, parent_bound = m["common"].admit_build(a.repository, a.parent_build)
        assert (a.parent_build / "runtime.hepta").read_bytes() == a.parent_source.read_bytes()
        projection = m["project"].source_pin_report(a.parent_source.read_bytes(), (a.build / "runtime.hepta").read_bytes())
        watched = {str(a.repository / "tools/current_runtime" / path): pin for path, pin in PINS.values()}
        for path in (Path(__file__), HERE / "project.py", HERE / "round.hepta", HERE / "source-contract.json",
                     a.parent_source, a.install_report):
            watched[str(path)] = sha(path.read_bytes())
        oracle = m["observer"].observe(a.repository, a.output / "oracle", a.install_report)
        import torch
        w = m["prod"].load(a.repository / "tests/integer_tensor_review/wire/protocol.py", "round_strided_wire", m["prod"].WIRE)
        m["prod"].bind(a.repository / "tests/half_logical/native.py", m["prod"].OWNER)
        sys.path.insert(0, str(a.repository / "tests"))
        from half_logical.native import Memory
        rows, terminal, parent_terminal, constructor_boundaries = round_layouts(a, m, w, Memory, torch)
        save(a.output / "strided-cases.json", {"cases": len(rows), "rows": rows,
                                               "terminal_counts": terminal, "parent_terminal_counts": parent_terminal,
                                               "constructor_boundaries": constructor_boundaries})
        guards, control_terminal = controls(a, m, w, Memory, torch)
        save(a.output / "control-cases.json", {"rows": guards, "terminal_counts": control_terminal})
        resources = exhaustion(a, m, w, Memory, torch)
        save(a.output / "resource-cases.json", {"rows": resources})
        # Invoke the original canonical corpus unchanged, including every F16
        # and BF16 encoding. Only source admission belongs to this successor.
        regression, regression_terminal = m["round"].positives(
            a, m["prod"], m["observer"], m["count"], m["life"], w, Memory, torch, oracle)
        save(a.output / "canonical-regression.json", {"cases": len(regression), "rows": regression,
                                                      "terminal_counts": regression_terminal})
        assert m["common"].admit_build(a.repository, a.build)[0] == build
        assert m["common"].admit_build(a.repository, a.parent_build)[0] == parent_build
        assert all(path.read_bytes() == raw for path, raw in {**bound, **parent_bound}.items())
        assert all(sha(Path(path).read_bytes()) == digest for path, digest in watched.items())
        assert m["project"].source_pin_report(a.parent_source.read_bytes(), (a.build / "runtime.hepta").read_bytes()) == projection
        transports = []
        for directory in sorted(a.output.iterdir()):
            path = directory / "transport.json"
            if not path.is_file():
                continue
            report = json.loads(path.read_bytes())
            expected = parent_build["native_sha256"] if directory.name == "parent-strided" else build["native_sha256"]
            assert report["exit_code"] == 0 and report["responses_before_stdin_eof"] and report["executable_sha256"] == expected
            transports.append({"name": directory.name, "frames": report["frames"], "executable_sha256": expected,
                               "transport_sha256": sha(path.read_bytes()),
                               "requests_sha256": sha((directory / "requests.frames.bin").read_bytes()),
                               "responses_sha256": sha((directory / "responses.frames.bin").read_bytes())})
        report = {"schema": "heptatorch.round-strided-qualification.v1", "status": "SCOPED_PASS",
                  "native_executed": True, "pytorch_executed": True, "source": projection,
                  "native_sha256": build["native_sha256"], "parent_native_sha256": parent_build["native_sha256"],
                  "oracle_checks": oracle["oracle_checks"], "strided_cases": len(rows),
                  "strided_elements": sum(row["elements"] for row in rows),
                  "newly_admitted_layout_cases": sum(row["newly_admitted_layout"] for row in rows),
                  "canonical_regression_cases": len(regression),
                  "canonical_regression_elements": sum(row["elements"] for row in regression),
                  "actual_resource_controls": len(resources), "controls": guards,
                  "constructor_boundaries": constructor_boundaries,
                  "physical_and_logical_words_compared_separately": True,
                  "output_layout_compared_to_torch": True, "input_unchanged": True,
                  "output_survives_all_input_release": True,
                  "half_layouts_constructed_by_existing_preserve_format_cast": True,
                  "new_half_view_constructor": False, "new_autograd_or_decimal_places": False,
                  "full_round_schema_or_derivative_complete": False, "canonical_credit": False,
                  "transports": transports, "input_pins": watched,
                  "frames": sum(row["frames"] for row in transports)}
        save(a.output / "qualification.json", report)
        print(json.dumps({key: report[key] for key in (
            "status", "strided_cases", "strided_elements", "newly_admitted_layout_cases",
            "canonical_regression_cases", "canonical_regression_elements", "actual_resource_controls", "native_sha256")}, sort_keys=True))
    except BaseException as error:
        save(a.output / "failure.json", {"status": "FAIL", "error": str(error), "traceback": traceback.format_exc()})
        raise


if __name__ == "__main__":
    main()
