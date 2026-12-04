#!/usr/bin/env python3
"""Compare complete empty-view metadata, ownership and lifetime with locked Torch."""
import argparse
import gzip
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
import types as module_types

HERE = Path(__file__).resolve().parent
HIGH = 1 << 63
MASK = (1 << 64) - 1
WIDTH = {0: 4, 2: 8, 4: 8}
PINS = {
    "common": ("unified_cpu/qualify.py", "4e39fabfcdf2975b40f024420163e1af02926e98b17f9de1b95c68353ed95b8b"),
    "prod": ("opt_in_integral_prod/qualify.py", "63cccdb9af6dcd5d848850e0ba25c1160c3440d0c004bb0283edbd86c8e396b5"),
    "count": ("opt_in_count_nonzero/qualify.py", "06429cf85a2f813657443ed785e728fa99379b9125058282c62576980663c3d2"),
    "life": ("opt_in_count_nonzero/lifecycle.py", "651a647df22f60576993488ffa4269f2b6beac23d92f5a19b7403516c3897ab8"),
}


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def save(path, value):
    path.write_text(json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + "\n")


def load(path, name, pin=None):
    if pin is not None and sha(path.read_bytes()) != pin:
        raise ValueError("qualification input changed: " + str(path))
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def source_admission(parent, candidate):
    """Strict default; a complete-image coordinator supplies its exact composer."""
    return load(HERE / "project.py", "empty_offset_projection").verify(parent, candidate)


def packet(w, token, shape, strides, offset):
    words = [len(shape), *shape, *([0] * (4 - len(shape))),
             *strides, *([0] * (4 - len(strides))), offset]
    return (111, token, w.Payload(struct.pack("<10Q", *(v & MASK for v in words))), 80)


def row_sets(memory):
    sets = {kind: {} for kind in range(1, 9)}
    for kind in sets:
        for slot in range(memory.slots):
            at = 139264 + 128 + ((kind - 1) * memory.slots + slot) * 64
            row = struct.unpack_from("<8Q", memory.raw, at)
            assert row[1] in (0, 1)
            if row[1]:
                token = (row[0] << 32) | (kind << 24) | (slot + 1)
                sets[kind][token] = row
    return sets


def retained_node(memory, index):
    assert 0 < index < memory.q(8)
    page = memory.q(4096 + (index >> 8) * 8)
    assert page >> 63 == 1
    at = memory.start + (page & (HIGH - 1)) + (index & 255) * 672
    assert 0 <= at <= len(memory.raw) - 672
    return struct.unpack_from("<84Q", memory.raw, at)


def capture_session_class(w):
    class CapturedSession(w.Session):
        def __init__(self, executable, *, directory):
            super().__init__(executable, directory=directory)
            self.owner_events = []
            self.owner_dir = self.directory / "owners"
            self.owner_dir.mkdir()
            (self.directory / "native-before.maps").write_bytes(Path(f"/proc/{self.pid}/maps").read_bytes())

        def owner(self, read_bytes=True):
            assert read_bytes
            value = super().owner(read_bytes=True)
            digest = sha(value["bytes"])
            path = self.owner_dir / (digest + ".gz")
            if not path.exists():
                path.write_bytes(gzip.compress(value["bytes"], compresslevel=1, mtime=0))
                assert gzip.decompress(path.read_bytes()) == value["bytes"]
            self.owner_events.append({"frame": self.frames, "sha256": digest,
                                      "pointer": value["pointer"], "length": value["length"],
                                      "live": value["live"], "path": "owners/" + path.name})
            return value

        def finish(self, expected=0, release_probe=True):
            (self.directory / "native-after.maps").write_bytes(Path(f"/proc/{self.pid}/maps").read_bytes())
            save(self.directory / "owner-events.json", self.owner_events)
            return super().finish(expected=expected, release_probe=release_probe)

    return CapturedSession


def describe_reference(x):
    return {"shape": list(x.shape), "strides": list(x.stride()), "numel": x.numel(),
            "offset": x.storage_offset(), "version": x._version,
            "storage_bytes": x.untyped_storage().nbytes(), "requires_grad": x.requires_grad}


def check_family(m, w, decoder, session, root, raw, dtype, shape, views, version=0, root_public=True):
    """Derive every live descriptor and all eight owner tables independently."""
    assert session.run([(53,)])[0]["value"] == 1
    snapshot = session.owner()
    memory = decoder(snapshot["bytes"])
    root_node = memory.node(root) if root_public else retained_node(memory, root[0])
    root_token = root if root_public else root[1]
    root_row = memory.row(1, root_token)
    root_index = root_row[6]
    storage_token, version_token = root_node[27:29]
    storage = memory.row(2, storage_token)
    assert memory.raw[memory.start + storage[2]:memory.start + storage[2] + storage[3]] == raw
    assert storage[3] == len(raw) and storage[4] >= len(raw)
    expected_tables = {kind: {} for kind in range(1, 9)}
    for page_index in range((memory.q(8) + 255) // 256):
        page = memory.q(4096 + page_index * 8)
        buffer_token = memory.q(6144 + page_index * 8)
        assert page >> 63 == 1
        buffer = memory.row(6, buffer_token)
        page_storage = buffer[2]
        expected_tables[2][page_storage] = (page_storage >> 32, 1, page & (HIGH - 1), 172032, 172032, 1, 1, 0)
        expected_tables[6][buffer_token] = (buffer_token >> 32, 1, page_storage, 1, 0, 0, 0, 0)
    active = 1 + len(views)
    expected_tables[2][storage_token] = (storage_token >> 32, 1, storage[2], len(raw), storage[4], active, 1, 0)
    expected_tables[3][version_token] = (version_token >> 32, 1, version, active, 0, 0, 0, 0)
    expected_root = [0] * 84
    expected_root[0:3] = [len(shape), math.prod(shape), HIGH + storage[2]]
    expected_root[8] = root_index
    expected_root[12:12 + len(shape)] = shape
    stride = 1
    for axis in reversed(range(len(shape))):
        expected_root[16 + axis] = stride
        stride *= max(shape[axis], 1)
    expected_root[24:31] = [root_token, int(root_public), len(views), storage_token, version_token, 0, 1]
    expected_root[38], expected_root[40], expected_root[72], expected_root[75] = 1, root_node[40], dtype, len(views)
    assert list(root_node) == expected_root, ("root descriptor", dtype, root_node, expected_root)
    expected_tables[1][root_token] = (root_token >> 32, 1, storage_token, version_token, 0, len(raw), root_index, 0)
    for token, expected in views:
        node = memory.node(token)
        row = memory.row(1, token)
        rank, offset = len(expected["shape"]), expected["offset"]
        tagged = expected["numel"] == 0 and offset > (1 << 30) // WIDTH[dtype]
        stored_offset = (HIGH | offset) if tagged else offset * WIDTH[dtype]
        remaining = 0 if tagged else max(len(raw) - stored_offset, 0)
        wanted = [0] * 84
        wanted[0:3] = [rank, expected["numel"], HIGH + storage[2] + (0 if tagged else stored_offset)]
        wanted[8] = root_index
        wanted[12:12 + rank] = [v & MASK for v in expected["shape"]]
        wanted[16:16 + rank] = expected["strides"]
        wanted[24:31] = [token, 1, 0, storage_token, version_token, stored_offset, 1]
        wanted[38], wanted[40], wanted[51], wanted[72] = 1, expected["incarnation"], 1, dtype
        wanted[80:84] = [root_index, root_node[40], expected["created_version"], 1]
        assert list(node) == wanted, ("view descriptor", dtype, expected, node, wanted)
        expected_tables[1][token] = (token >> 32, 1, storage_token, version_token, stored_offset, remaining, row[6], 0)
        meta = m["prod"].meta(w, session, token)
        assert meta == {"rank": rank, "numel": expected["numel"], "requires_grad": 0,
                       "shape": [v & MASK for v in expected["shape"]] + [0] * (4 - rank),
                       "strides": expected["strides"] + [0] * (4 - rank),
                       "storage_id": storage_token, "version_id": version_token, "version": version,
                       "storage_offset": stored_offset, "storage_bytes": len(raw)}
        if not expected["numel"]:
            observed = session.run([(98, token, 0, 0)])[0]
            assert observed["value"] == 0 and observed["payload"] == b""
    assert row_sets(memory) == expected_tables, ("complete owner tables", dtype)
    return snapshot


def terminal(m, w, decoder, session):
    assert session.run([(53,)])[0]["value"] == 1
    counts = m["life"].counts(session.owner(), decoder)
    assert counts["valid_descriptors"] == 0
    assert all(counts["live_objects"][i] == 0 for i in (0, 2, 3, 4, 6, 7))
    session.finish()
    return counts


def input_raw(dtype):
    return struct.pack("<2I", 0x3f800000, 0x80000000) if dtype == 0 else struct.pack("<2Q", 0x3ff0000000000000 if dtype == 4 else 7, 1 << 63)


def types(torch):
    return {0: torch.float32, 2: torch.int64, 4: torch.float64}


def cases(repo):
    families = load(repo / "tests/f64_view/family_cases.py", "empty_offset_literal_families")
    for dtype in (0, 2):
        for source in families.EMPTY_CASES + families.WIDE_CASES + families.OFFSET_CASES:
            operation = source["operations"][0]
            yield {"dtype": dtype, "name": source["name"], "shape": operation["shape"],
                   "strides": operation["strides"], "offset": operation["offset"], "family": "existing-literal-family"}
    for dtype in (0, 2, 4):
        limit = (1 << 30) // WIDTH[dtype]
        for shape, strides in (((0,), (1,)), ((0, 3), (20, 2)), ((2, 0, 3), (99, 17, 2)),
                               ((2, 3, 0, 4), (31, 17, 7, 2)), ((0, HIGH - 1), (0, HIGH - 1))):
            for offset in (limit - 1, limit, limit + 1, (1 << 30), (1 << 53) + 1, HIGH - 1):
                yield {"dtype": dtype, "name": "width-and-exact-offset-boundary", "shape": list(shape),
                       "strides": list(strides), "offset": offset, "family": "dtype-width-boundaries"}
    for source in families.OFFSET_CASES:
        operation = source["operations"][0]
        yield {"dtype": 4, "name": source["name"], "shape": operation["shape"],
               "strides": operation["strides"], "offset": operation["offset"], "family": "existing-F64-regression"}


def matrix(a, m, w, decoder, Session, torch):
    rows = []
    fixture_rows = list(cases(a.repository))
    save(a.output / "recipes.json", fixture_rows)
    for start in range(0, len(fixture_rows), 80):
        session = Session(a.build / "heptatorch", directory=a.output / ("matrix-%04d" % start))
        m["count"].initialize(m["prod"], w, session, decoder, m["life"])
        for spec in fixture_rows[start:start + 80]:
            dtype = spec["dtype"]
            raw = input_raw(dtype)
            refroot = torch.frombuffer(bytearray(raw), dtype=types(torch)[dtype])
            wanted = None
            try:
                refview = torch.as_strided(refroot, spec["shape"], spec["strides"], spec["offset"])
                wanted = describe_reference(refview)
                assert wanted["numel"] == 0
                assert refview.untyped_storage()._cdata == refroot.untyped_storage()._cdata
            except (RuntimeError, OverflowError) as error:
                oracle_error = {"type": type(error).__name__, "message": str(error)}
            root = m["prod"].create(w, session, dtype, (2,), raw)
            check_family(m, w, decoder, session, root, raw, dtype, [2], [])
            before = session.owner()
            counter = decoder(before["bytes"]).q(120)
            request = w.packet([packet(w, root, spec["shape"], spec["strides"], spec["offset"])])
            status, records = w.parse(session.exchange(request))
            if wanted is None:
                assert status == 3 and records == [] and session.owner() == before, (spec, status, oracle_error)
                rows.append({"recipe": spec, "accepted": False, "error": oracle_error, "native_status": status,
                             "complete_owner_rollback": True})
            else:
                assert status == 0 and len(records) == 1, (spec, status)
                token = records[0]["value"]
                wanted.update(incarnation=counter + 1, created_version=0)
                check_family(m, w, decoder, session, root, raw, dtype, [2], [(token, wanted)])
                session.run([(41, token)])
                check_family(m, w, decoder, session, root, raw, dtype, [2], [])
                rows.append({"recipe": spec, "accepted": True, "reference": wanted,
                             "request_sha256": sha(request), "all84_descriptor_words_and8_owner_tables": True})
            session.run([(41, root)])
        terminal(m, w, decoder, session)
        save(a.output / "matrix-progress.json", {"complete": len(rows), "accepted": sum(x["accepted"] for x in rows)})
    return rows


def lifetime(a, m, w, decoder, Session, torch):
    rows = []
    for dtype in WIDTH:
        session = Session(a.build / "heptatorch", directory=a.output / ("lifetime-%d" % dtype))
        m["count"].initialize(m["prod"], w, session, decoder, m["life"])
        raw = input_raw(dtype)
        refroot = torch.frombuffer(bytearray(raw), dtype=types(torch)[dtype])
        root = m["prod"].create(w, session, dtype, (2,), raw)
        original = decoder(session.owner()["bytes"])
        root_identity = (original.row(1, root)[6], root)
        views, reference_views = [], []
        parent = root
        for offset in (HIGH - 1, (1 << 30) // WIDTH[dtype] + 1, 0, (1 << 53) + 1):
            ref = torch.as_strided(reference_views[-1] if reference_views else refroot, (0, 3), (20, 2), offset)
            before = decoder(session.owner()["bytes"]).q(120)
            token = session.run([packet(w, parent, (0, 3), (20, 2), offset)])[0]["value"]
            expected = describe_reference(ref)
            expected.update(incarnation=before + 1, created_version=refroot._version)
            views.append((token, expected)); reference_views.append(ref)
            if len(views) == 1:
                session.run([(41, root)])
            check_family(m, w, decoder, session, root_identity, raw, dtype, [2], views,
                         version=refroot._version, root_public=False)
            reference_views[-1].fill_(13)
            word = {0: 0x41500000, 2: 13, 4: 0x402a000000000000}[dtype]
            session.run([(100, token, word, 0)])
            assert bytes(refroot.untyped_storage()) == raw
            check_family(m, w, decoder, session, root_identity, raw, dtype, [2], views,
                         version=refroot._version, root_public=False)
            parent = token
        # A nonempty child uses the underlying Storage and an explicit offset;
        # the empty parent's tagged offset must never become its data address.
        refchild = torch.as_strided(reference_views[-1], (2,), (1,), 0)
        before = decoder(session.owner()["bytes"]).q(120)
        child = session.run([packet(w, parent, (2,), (1,), 0)])[0]["value"]
        expected = describe_reference(refchild)
        expected.update(incarnation=before + 1, created_version=refroot._version)
        views.append((child, expected))
        check_family(m, w, decoder, session, root_identity, raw, dtype, [2], views,
                     version=refroot._version, root_public=False)
        assert session.run([(98, child, 0, 2)])[0]["payload"] == raw
        word = {0: 0x40a00000, 2: 5, 4: 0x4014000000000000}[dtype]
        session.run([(12, child, 0, word)])
        refchild[0] = 5
        raw = bytes(refroot.untyped_storage())
        check_family(m, w, decoder, session, root_identity, raw, dtype, [2], views,
                     version=refroot._version, root_public=False)
        for token in [views[i][0] for i in (2, 0, 3, 1)]:
            session.run([(41, token)])
            views = [(t, e) for t, e in views if t != token]
            check_family(m, w, decoder, session, root_identity, raw, dtype, [2], views,
                         version=refroot._version, root_public=False)
        session.run([(41, child)])
        terminal_counts = terminal(m, w, decoder, session)
        rows.append({"dtype": dtype, "tagged_and_ordinary_chain": 4,
                     "empty_fill_version_bumps": 4, "recreated_nonempty_child": True,
                     "root_released_before_nested_views": True, "nonempty_mutation_visible_through_storage": True,
                     "terminal_counts": terminal_counts})
    return rows


def controls(a, m, w, decoder, Session, torch):
    session = Session(a.build / "heptatorch", directory=a.output / "controls")
    parent = Session(a.parent_build / "heptatorch", directory=a.output / "parent-controls")
    rows = []
    for dtype in WIDTH:
        raw = input_raw(dtype)
        root = m["prod"].create(w, session, dtype, (2,), raw)
        old = m["prod"].create(w, parent, dtype, (2,), raw)
        # Matched original requests preserve nonempty views and their errors.
        for shape, stride, offset in (((2,), (1,), 0), ((1, 2), (2, 1), 0), ((1,), (1,), 2),
                                     ((1,), (1,), HIGH - 1), ((0, 2), (-1, 1), HIGH - 1),
                                     ((0,), (1,), -1)):
            before, old_before = session.owner(), parent.owner()
            sr, rr = w.parse(session.exchange(w.packet([packet(w, root, shape, stride, offset)])))
            sp, rp = w.parse(parent.exchange(w.packet([packet(w, old, shape, stride, offset)])))
            assert sr == sp, (dtype, shape, offset, sr, sp)
            if sr:
                assert rr == rp == [] and session.owner() == before and parent.owner() == old_before
            else:
                n, p = rr[0]["value"], rp[0]["value"]
                nm, pm = m["prod"].meta(w, session, n), m["prod"].meta(w, parent, p)
                for k in ("rank", "numel", "requires_grad", "shape", "strides", "version", "storage_offset", "storage_bytes"):
                    assert nm[k] == pm[k]
                assert session.run([(98, n, 0, nm["numel"])])[0]["payload"] == parent.run([(98, p, 0, pm["numel"])])[0]["payload"]
                session.run([(41, n)]); parent.run([(41, p)])
            rows.append({"dtype": dtype, "shape": shape, "strides": stride, "offset": offset,
                         "same_parent_status": sr})
        req = w.packet([packet(w, root, (0, 3), (20, 2), HIGH - 1)])
        before = session.owner()
        status, records = w.parse(session.exchange(req))
        assert status == 0
        token = records[0]["value"]
        # Every out-of-bounds read remains rejected after wide empty admission.
        session.error([(98, token, 0, 1)], 2)
        session.run([(41, token)])
        session.error([packet(w, token, (0,), (1,), HIGH - 1)], 1)
        # A valid new view followed by a failing command must fully roll back.
        session.error([packet(w, root, (0, 3), (20, 2), HIGH - 1),
                       packet(w, w.reference(1), (1,), (1,), HIGH - 1)], 3)
        rows.append({"dtype": dtype, "stale_token": True, "empty_read_bounds": True,
                     "successful_prefix_rolled_back": True})
        session.run([(41, root)]); parent.run([(41, old)])
    # The original differentiable constructor remains its original path.
    for offset in (0, 1 << 30):
        root = m["prod"].create(w, session, 0, (2,), input_raw(0), requires=1)
        old = m["prod"].create(w, parent, 0, (2,), input_raw(0), requires=1)
        sr, rr = w.parse(session.exchange(w.packet([packet(w, root, (0,), (1,), offset)])))
        sp, rp = w.parse(parent.exchange(w.packet([packet(w, old, (0,), (1,), offset)])))
        assert sr == sp
        if sr == 0:
            session.run([(41, rr[0]["value"])]); parent.run([(41, rp[0]["value"])])
        session.run([(41, root)]); parent.run([(41, old)])
        rows.append({"original_differentiable_view": True, "offset": offset, "status": sr})
    terminal(m, w, decoder, session); terminal(m, w, decoder, parent)
    return rows


def exhaustion(a, m, w, decoder, Session, torch):
    results = []
    for dtype in (0, 2):
        directory = a.output / ("oom-%d" % dtype)
        session = Session(a.build / "heptatorch", directory=directory)
        m["count"].initialize(m["prod"], w, session, decoder, m["life"])
        raw = input_raw(dtype)
        root = m["prod"].create(w, session, dtype, (2,), raw)
        initial = session.owner()
        previous = resource.prlimit(session.pid, resource.RLIMIT_AS)
        statm = Path(f"/proc/{session.pid}/statm").read_bytes()
        virtual = int(statm.split()[0]) * os.sysconf("SC_PAGE_SIZE")
        page = lambda size: (size + 4095) & ~4095
        limit = virtual + page(initial["length"] + 16) + page(5056 + 16) + 65536
        (directory / "before.statm").write_bytes(statm)
        (directory / "before.limits").write_bytes(Path(f"/proc/{session.pid}/limits").read_bytes())
        commands = [packet(w, root, (0,), (1,), HIGH - 1) for _ in range(256)]
        request = w.packet(commands)
        (directory / "request.bin").write_bytes(request)
        resource.prlimit(session.pid, resource.RLIMIT_AS, (limit, previous[1]))
        assert resource.prlimit(session.pid, resource.RLIMIT_AS) == (limit, previous[1])
        try:
            before = session.owner()
            status, records = w.parse(session.exchange(request))
            after = session.owner()
            assert status == 3 and records == [] and before == after, (dtype, status)
        finally:
            if session.poll() is None:
                resource.prlimit(session.pid, resource.RLIMIT_AS, previous)
                assert resource.prlimit(session.pid, resource.RLIMIT_AS) == previous
        status, records = w.parse(session.exchange(request))
        assert status == 0 and len(records) == 256
        for record in records:
            token = record["value"]
            meta = m["prod"].meta(w, session, token)
            assert meta["storage_offset"] == MASK and meta["numel"] == 0
            assert session.run([(98, token, 0, 0)])[0]["payload"] == b""
            session.run([(41, token)])
        check_family(m, w, decoder, session, root, raw, dtype, [2], [])
        session.run([(41, root)])
        results.append({"dtype": dtype, "native_status": 3, "exact_owner_rollback": True,
                        "request_sha256": sha(request), "prior_limit": previous, "applied_limit": limit,
                        "identical_frame_recovered_views": 256, "original_limit_restored": True,
                        "terminal_counts": terminal(m, w, decoder, session)})
    return results


def run(a):
    a.output.mkdir(parents=True, exist_ok=False)
    try:
        m = {name: load(a.repository / "tools/current_runtime" / path, "empty_offset_" + name, pin)
             for name, (path, pin) in PINS.items()}
        built, bound = m["common"].admit_build(a.repository, a.build)
        parent_built, parent_bound = m["common"].admit_build(a.repository, a.parent_build)
        parent = a.parent_source.read_bytes()
        assert parent == (a.parent_build / "runtime.hepta").read_bytes()
        admission = source_admission(parent, (a.build / "runtime.hepta").read_bytes())
        save(a.output / "source-admission.json", admission)
        native_sources = sorted(HERE.glob("*.hepta"))
        watched = {str(path): sha(path.read_bytes()) for path in (Path(__file__), HERE / "project.py", HERE / "guards.py",
                   HERE / "source-contract.json", *native_sources,
                   a.parent_source, a.install_report, a.repository / "tests/f64_view/family_cases.py")}
        snapshot_dir = a.output / "source-inputs"
        snapshot_dir.mkdir()
        for path in (Path(__file__), HERE / "project.py", HERE / "guards.py", HERE / "source-contract.json", *native_sources):
            (snapshot_dir / path.name).write_bytes(path.read_bytes())
        torch, provenance = m["common"].oracle(a.repository, a.output / "oracle", a.install_report)
        save(a.output / "oracle-provenance.json", provenance)
        save(a.output / "python-process.json", {"pid": os.getpid(), "argv": sys.argv,
             "executable": sys.executable, "python": sys.version, "torch": torch.__version__,
             "torch_git": torch.version.git_version, "ATen": torch.backends.cpu.get_cpu_capability(),
             "threads": torch.get_num_threads(), "environment": {k: os.environ.get(k) for k in
              ("ATEN_CPU_CAPABILITY", "OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS")}})
        (a.output / "python-before.maps").write_bytes(Path("/proc/self/maps").read_bytes())
        w = m["prod"].load(a.repository / "tests/integer_tensor_review/wire/protocol.py", "empty_offset_wire", m["prod"].WIRE)
        m["prod"].bind(a.repository / "tests/half_logical/native.py", m["prod"].OWNER)
        sys.path.insert(0, str(a.repository / "tests"))
        from half_logical.native import Memory
        Session = capture_session_class(w)
        matrix_rows = matrix(a, m, w, Memory, Session, torch)
        save(a.output / "matrix.json", matrix_rows)
        life_rows = lifetime(a, m, w, Memory, Session, torch)
        save(a.output / "lifetimes.json", life_rows)
        control_rows = controls(a, m, w, Memory, Session, torch)
        save(a.output / "controls.json", control_rows)
        guard_module = load(HERE / "guards.py", "empty_offset_native_guards")
        guards = guard_module.run(a, module_types.SimpleNamespace(**globals()), m, w, Memory, Session)
        save(a.output / "owner-guards.json", guards)
        oom_rows = exhaustion(a, m, w, Memory, Session, torch)
        save(a.output / "resources.json", oom_rows)
        assert m["common"].admit_build(a.repository, a.build)[0] == built
        assert m["common"].admit_build(a.repository, a.parent_build)[0] == parent_built
        assert all(path.read_bytes() == raw for path, raw in {**bound, **parent_bound}.items())
        assert all(sha(Path(path).read_bytes()) == digest for path, digest in watched.items())
        assert source_admission(parent, (a.build / "runtime.hepta").read_bytes()) == admission
        (a.output / "python-after.maps").write_bytes(Path("/proc/self/maps").read_bytes())
        transports = []
        for receipt in sorted(a.output.glob("*/transport.json")):
            row = json.loads(receipt.read_bytes())
            expected = parent_built["native_sha256"] if receipt.parent.name == "parent-controls" else built["native_sha256"]
            assert row["exit_code"] == 0 and row["responses_before_stdin_eof"] and row["executable_sha256"] == expected
            transports.append({"directory": receipt.parent.name, "frames": row["frames"], "native_sha256": expected,
                               "receipt_sha256": sha(receipt.read_bytes())})
        report = {"schema": "heptatorch.empty-strided-offset-qualification.v1", "status": "SCOPED_PASS",
                  "source_sha256": built["source_sha256"], "native_sha256": built["native_sha256"],
                  "parent_source_sha256": parent_built["source_sha256"], "parent_native_sha256": parent_built["native_sha256"],
                  "native_executed": True, "pytorch_executed": True, "oracle_checks": provenance["checks"],
                  "cases": len(matrix_rows), "accepted": sum(x["accepted"] for x in matrix_rows),
                  "actual_error_cases": sum(not x["accepted"] for x in matrix_rows), "lifetime_families": len(life_rows),
                  "controls": len(control_rows), "owner_corruption_controls": len(guards),
                  "real_oom_controls": len(oom_rows), "input_pins": watched,
                  "transports": transports, "frames": sum(x["frames"] for x in transports),
                  "full_pytorch_rewrite_complete": False, "complete_schema_credit": False}
        save(a.output / "qualification.json", report)
        print(json.dumps({k: report[k] for k in ("status", "cases", "accepted", "actual_error_cases", "frames", "native_sha256")}))
        return report
    except BaseException as error:
        save(a.output / "failure.json", {"status": "FAIL", "error": str(error), "traceback": traceback.format_exc()})
        raise


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("repository", "build", "parent-build", "parent-source", "install-report", "output"):
        parser.add_argument("--" + name, type=lambda value: Path(value).absolute(), required=True)
    args = parser.parse_args()
    assert not sys.flags.optimize
    run(args)


if __name__ == "__main__":
    main()
