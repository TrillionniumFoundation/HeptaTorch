#!/usr/bin/env python3
"""Run native complex32 storage tests and the retained actual-Torch680 reference.

Python struct is an independent test oracle. Target half conversion in the
production client always executes HIA command204. No Torch/NumPy is imported.
"""
import argparse
import hashlib
import json
import math
from pathlib import Path
import struct
import sys
import traceback
import types
import warnings

REF_PIN = dict(bytes=79672422, sha256="d90d69d0c3a08d2fd37f022542772613eae460527e574b696e0536fdb4ccf035")
OLD_SHA = "9b606d3b812a23d5fd8aa9bb8b54600631a873d9a1d96f7d1fc1f318de29eb43"
OWNER = {
    "r0458_owner_client.py": ("owner_client.py", 9780, "dee3e4cb25ee1e5e06513e2f33478fbe274d9510ce2aaab9525815c72312946b"),
    "r0459_owner_observer.py": ("owner_observer.py", 14175, "663d83cf9c11ff50c51da6dd9e193427188d017203e56a3ee4b68b9f8bdba318"),
}

def require(value, message):
    if not value:
        raise AssertionError(message)

def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())

def save(path, value):
    raw = value if isinstance(value, bytes) else (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("xb") as stream:
        stream.write(raw)
    require(path.read_bytes() == raw, "write/readback")
    return pin(raw)

def checked(path, expected):
    require(not any(p.is_symlink() for p in (path, *path.parents)), "nonsymlink input")
    raw = path.read_bytes()
    require(pin(raw) == {k: expected[k] for k in ("bytes", "sha256")}, str(path))
    return raw

def pair(value):
    value = complex(value)
    return struct.pack("<ee", value.real, value.imag)

def snap(tensor):
    meta = tensor.metadata()
    return dict(raw=tensor.to_bytes().hex(), shape=list(meta.shape), strides=list(meta.strides),
        offset=tensor.storage_offset(), dtype="torch." + meta.dtype.name, dtype_display=str(meta.dtype),
        public_dtype=tensor.dtype is meta.dtype,
        requires_grad=meta.requires_grad, version=meta.version, storage=meta.storage_id,
        version_id=meta.version_id, handle=tensor._handle)

def fill_check(tensor, value, expected, before=None):
    before = snap(tensor) if before is None else before
    with warnings.catch_warnings(record=True) as ws:
        warnings.simplefilter("always")
        result = tensor.fill_(value)
    after = snap(tensor)
    require(result is tensor and not ws and after["raw"] == expected.hex(), "fill value/identity/warnings")
    require(after["version"] == before["version"] + 1, "single version increment")
    require(all(after[k] == v for k, v in before.items() if k not in ("raw", "version")), "stable Tensor/storage/version geometry")
    return before, after

def reference_cases(session, lib, collector, reference):
    rows, results = reference["all_dtype_original_records"], []
    require(len(rows) == 680 and len(reference["all_dtype_selection"]) == 17, "complete original dtype selection")
    require([r["id"] for r in rows] == ["all-dtype-" + str(i) for i in range(680)], "original case order")
    for gi in range(34):
        group = rows[20 * gi:20 * gi + 20]
        name = group[0]["dtype"]
        dtype = getattr(lib, name.removeprefix("torch."), None)
        if dtype is None:
            require(name.startswith("torch.float8_"), "remaining explicit float8 gap")
            results.extend(dict(id=r["id"], dtype=name, status="UNSUPPORTED_PUBLIC_DTYPE", matched=False) for r in group)
            continue
        tensor = session.from_bytes(bytes.fromhex(group[0]["initial_hex"]), group[0]["shape"], dtype=dtype)
        for r in group:
            before = snap(tensor)
            require(before["raw"] == r["initial_hex"] and before["version"] == r["version_before"], "original input state")
            ob = collector.capture(r["id"] + "-before") if dtype is lib.complex32 else None
            before, after = fill_check(tensor, int(r["value"]["decimal"]), bytes.fromhex(r["expected"]), before)
            require(after["dtype"] == r["dtype"] and tensor.dtype is dtype and after["public_dtype"], "original dtype assertion")
            require(after["raw"] == r["after"] and after["version"] == r["version_after"]
                    and after["shape"] == r["shape"] and after["strides"] == r["strides"]
                    and after["offset"] == r["storage_offset"] and after["requires_grad"] == r["requires_grad"], "original output state")
            row = dict(id=r["id"], dtype=name, status="MATCHED", matched=True, original_assertions_matched=2,
                       before=before, after=after)
            if ob:
                row.update(owner_before=ob["record"], owner_after=collector.capture(r["id"] + "-after")["record"])
            results.append(row)
        require(session.audit(), "live original dtype audit")
        tensor.release()
        require(session.audit(), "original dtype release audit")
    require(sum(r["matched"] for r in results) == 520, "520 representable original cases")
    return dict(rows=results, matched=520, complex32_matched=40, existing_dtype_regressions=480,
                unsupported_float8=160, original_assertions_matched=1040, all680_pass=False)

def independent_cases(session, lib, collector):
    values = [complex(0.0, -0.0), complex(-0.0, 0.0), complex(1, -2.5),
              complex(1 + 2 ** -11, 1 + 3 * 2 ** -11), complex(2 ** -24, -2 ** -25),
              complex(3 * 2 ** -25, 2 ** -14), complex(65504, -65504),
              complex(math.inf, -math.inf), complex(math.nan, math.nan)]
    tensor = session.tensor(values, dtype=lib.complex32)
    require(tensor.to_bytes() == b"".join(pair(v) for v in values) and tensor.is_complex(), "independent literal bytes")
    require(len(tensor.tolist()) == len(values) and session.audit(), "complex list and live audit")
    tensor.release()
    rows = []
    for shape in ((), (0,), (2,), (2, 3), (2, 1, 2), (1, 2, 1, 2),
                  (1, 1, 1, 1, 2), (1,) * 63 + (2,), (2, 0, 1, 1, 1)):
        tensor = session.full(shape, 1.25 - 2.5j, dtype=lib.complex32)
        require(tensor.to_bytes() == pair(1.25 - 2.5j) * math.prod(shape), "full bytes")
        for index, value in enumerate(values):
            if index % 2:
                with lib.no_grad():
                    before, after = fill_check(tensor, value, pair(value) * math.prod(shape))
            else:
                before, after = fill_check(tensor, value, pair(value) * math.prod(shape))
            rows.append(dict(shape=list(shape), value_index=index, before=before, after=after))
        require(session.audit(), "live rank/empty audit")
        tensor.release()
    tensor = session.tensor(2.5 - 0.5j, dtype=lib.chalf)
    require(tensor.item() == 2.5 - 0.5j and lib.chalf is lib.complex32, "item and chalf alias")
    tensor.release()
    collector.capture("independent-cases-released")
    return dict(literal_components=len(values), fill_cases=len(rows), rows=rows,
                oracle="stdlib binary16 encoding, test only", new_torch_executed=False)

def alias_cases(session, lib, collector):
    rows = []
    for rank in (1, 5, 64):
        root = session.tensor([1 + 2j, 3 + 4j, 5 + 6j, 7 + 8j], dtype=lib.complex32)
        alias = root.as_strided((1,) * (rank - 1) + (2,), (4,) * (rank - 1) + (2,), 1)
        rb, ab = snap(root), snap(alias)
        require(rb["storage"] == ab["storage"] and rb["version_id"] == ab["version_id"], "native shared Storage/Version")
        before = collector.capture("alias-rank-" + str(rank) + "-before")
        fill_check(alias, -9 + 0.5j, pair(-9 + 0.5j) * 2)
        require(root.to_bytes() == b"".join(pair(v) for v in (1 + 2j, -9 + 0.5j, 5 + 6j, -9 + 0.5j)), "only addressed bytes changed")
        require(root.metadata().version == rb["version"] + 1 and session.audit(), "shared version and live audit")
        after = collector.capture("alias-rank-" + str(rank) + "-after")
        root.release()
        require(alias.to_bytes() == pair(-9 + 0.5j) * 2 and session.audit(), "parent release retains alias")
        fill_check(alias, 3.5 - 0.25j, pair(3.5 - 0.25j) * 2)
        alias.release()
        require(session.audit(), "alias release closure")
        rows.append(dict(rank=rank, parent_release_retained=True, owner_before=before["record"], owner_after=after["record"]))
    return rows

def error_cases(session, lib, collector):
    from heptatorch._native import Payload
    tensor = session.tensor([1 + 2j], dtype=lib.complex32)
    raw = pair(1 + 2j)
    config = struct.pack("<8Q", 1, 0, 1, 0, 0, 0, 160, len(raw))
    grad = struct.pack("<8Q", 1, 1, 1, 0, 0, 0, 160, len(raw))
    actions = [
        ("fill-word-above-u32", lambda: session.native.command(163, 1, 1, tensor._handle, 1 << 32), lib.NativeError, 7),
        ("reserved-dtype3", lambda: session.native.command(97, 3, Payload(config + raw)), lib.NativeError, 7),
        ("unknown-dtype14", lambda: session.native.command(97, 14, Payload(config + raw)), lib.NativeError, 7),
        ("native-autograd", lambda: session.native.command(97, 13, Payload(grad + raw)), lib.NativeError, 5),
        ("client-autograd", lambda: session.from_bytes(raw, (1,), dtype=lib.complex32, requires_grad=True), TypeError, None),
        ("invalid-scalar", lambda: tensor.fill_("x"), TypeError, None),
        ("real-unimplemented", lambda: tensor.real, NotImplementedError, None),
        ("imag-unimplemented", lambda: tensor.imag, NotImplementedError, None),
        ("conjugate-unimplemented", lambda: tensor.conj_physical(), NotImplementedError, None),
        ("integer-above-u64", lambda: tensor.fill_(1 << 64), OverflowError, None),
        ("integer-below-i64", lambda: tensor.fill_(-(1 << 63) - 1), OverflowError, None),
    ]
    results = []
    for name, action, expected, status in actions:
        before = collector.capture(name + "-before")
        try:
            action()
        except expected as error:
            require(status is None or error.status == status, name + " status")
            result = dict(type=type(error).__name__, text=str(error), status=getattr(error, "status", None))
        else:
            raise AssertionError(name + " must reject")
        after = collector.capture(name + "-after")
        require(before["raw"] == after["raw"], name + " whole owner bytes unchanged")
        native_refusal = expected is lib.NativeError
        pointer_unchanged = before["record"]["pointer"] == after["record"]["pointer"]
        # A canonical metadata read is a successful native transaction before
        # the Python NotImplementedError; it may swap equal owner buffers.
        if native_refusal:
            require(pointer_unchanged, name + " native refusal preserves owner pointer")
        require(tensor.to_bytes() == raw and tensor.metadata().version == 0 and session.audit(), name + " unchanged tensor")
        results.append(dict(case=name, error=result, whole_owner_bytes_unchanged=True,
                            native_refusal=native_refusal, owner_pointer_unchanged=pointer_unchanged,
                            owner_before=before["record"], owner_after=after["record"]))
    tensor.release()
    return results

def normalization_case(session, lib):
    from heptatorch import _functional as functional
    if not hasattr(functional, "softmax"):
        return dict(executed=False, reason="canonical client has no softmax surface")
    x = session.tensor([[1., 2., 3.], [4., 5., 6.]], dtype=lib.float32, requires_grad=True)
    y = functional.softmax(x, dim=-1, dtype=lib.float64)
    seed = session.tensor([[1., 0., -1.], [0.5, 1., 1.5]], dtype=lib.float64)
    before = session.audit()
    y.backward(seed)
    gradient = x.grad
    result = dict(executed=True, output=y.to_bytes().hex(), gradient=gradient.to_bytes().hex(),
                  live_before=before, live_after=session.audit())
    for tensor in (gradient, seed, y, x):
        tensor.release()
    result["released_audit"] = session.audit()
    return result

def terminal(path):
    result = json.loads(path.read_bytes())
    require(result["exit_code"] == 0 and result["clean_eof"] and result["process_stopped"]
            and result["error"] is None and result["cleanup_errors"] == [], "native clean terminal")
    require(result["stderr"]["bytes"] == result["stdout_after_responses"]["bytes"] == 0, "native clean streams")
    return result

def replay(lib, owner, native, digest, output):
    source, destination = output / "native", output / "replay"
    wire = (source / "requests.frames.bin").read_bytes()
    at = count = 0
    with owner.replay_type(lib.NativeSession)(native, expected_sha256=digest,
            trace_directory=destination, timeout=30) as session:
        while at < len(wire):
            magic, size = struct.unpack_from("<8sQ", wire, at)
            require(magic == b"HTOWNR01" and at + 16 + size <= len(wire), "complete request frame")
            body = wire[at + 16:at + 16 + size]
            at += 16 + size
            try:
                session.exchange(body)
            except lib.NativeError:
                pass
            count += 1
    for name in ("requests.frames.bin", "responses.frames.bin"):
        require((source / name).read_bytes() == (destination / name).read_bytes(), "every replay wire byte")
    result = json.loads((destination / "full-owner-replay.json").read_bytes())
    require(result["status"] == "PASS", "every replay owner byte")
    return dict(frames=count, all_wire_bytes_equal=True, owner=result, terminal=terminal(destination / "transport.json"))

def inputs(assembly, native, folder):
    index = json.loads((assembly / "ASSEMBLED_FILES.json").read_bytes())
    for group in ("source82", folder):
        rows = index[group.replace("-", "_")]
        require(len(rows) == (82 if group == "source82" else 14), "whole assembly count")
        actual = {p.relative_to(assembly / group).as_posix() for p in (assembly / group).rglob("*") if p.is_file()}
        require(actual == set(rows), "whole assembly membership")
        for name, expected in rows.items():
            checked(assembly / group / name, expected)
    build = json.loads((native.parent / "build.json").read_bytes())
    require(build["status"] == "PASS_NATIVE_BUILD_ONLY" and build["all_inputs_unchanged"]
            and build["objects_reused"] is False and len(build["processes"]) == 65, "complete fresh cold build")
    require(all(p["started"] and p["exit_code"] == 0 and p["stdout_EOF"] and p["stderr_EOF"]
                and p["stderr_bytes"] == 0 for p in build["processes"]), "complete native compiler/linker processes")
    expected = dict(bytes=build["native_bytes"], sha256=build["native_sha256"])
    checked(native, expected)
    require(build["source_sha256"] == index["source82"]["tools/current_runtime/source/runtime.hepta"]["sha256"], "paired source/native")
    return expected

def main():
    entry_path = Path(__file__).resolve()
    entry_pin = pin(entry_path.read_bytes())
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    for name in ("assembly", "reference-assembly", "native", "baseline-native", "output"):
        parser.add_argument("--" + name, required=True, type=Path)
    parser.add_argument("--client-kind", choices=("matching", "canonical"), required=True)
    args = parser.parse_args()
    require(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize,
            "run with python -I -S -B")
    assembly, native = args.assembly.resolve(strict=True), args.native.resolve(strict=True)
    old, output = args.baseline_native.resolve(strict=True), args.output.resolve()
    records = args.reference_assembly.resolve(strict=True) / "records"
    folder = "client14" if args.client_kind == "matching" else "canonical-client14"
    output.mkdir(parents=True, exist_ok=False)
    native_pin = inputs(assembly, native, folder)
    require(pin(old.read_bytes())["sha256"] == OLD_SHA, "original Mish native baseline")
    reference = json.loads(checked(records / "r0000_REPORT.json", REF_PIN))
    require(reference["status"] == "PASS_ALL680_FILL_FIXED_REFERENCE" and reference["complete_method_executed"], "actual prior Torch reference")
    require(reference["all_dtype_original_fill_calls"] == 680 and reference["all_dtype_original_assertion_calls"] == 1360
            and len(reference["eleven_checks"]) == 11 and all(reference["eleven_checks"].values()), "whole original reference assertions")
    for record, (name, size, digest) in OWNER.items():
        save(output / "owner-tools" / name, checked(records / record, dict(bytes=size, sha256=digest)))
    owner_path = output / "owner-tools/owner_observer.py"
    owner = types.ModuleType("complex32_owner")
    owner.__file__ = str(owner_path)
    exec(compile(owner_path.read_bytes(), str(owner_path), "exec"), owner.__dict__)
    children = []
    def audit(event, values):
        if event == "import" and (values[0] in ("torch", "numpy") or str(values[0]).startswith(("torch.", "numpy."))):
            raise RuntimeError("no external numerical runtime")
        if event == "subprocess.Popen":
            require(values[0] in (str(native), str(old)) and list(values[1]) == [values[0]], "only exact native processes")
            children.append(values[0])
        if event in ("os.system", "os.fork", "os.forkpty") or event.startswith(("socket.connect", "os.exec", "os.spawn")):
            raise RuntimeError("no extra process or network")
    sys.addaudithook(audit)
    sys.path.insert(0, str(assembly / folder))
    import heptatorch as lib
    report = dict(schema="heptatorch.current96.complex32-storage.r47.tests.v1", status="RUNNING",
        client_kind=args.client_kind, native=native_pin, reference=REF_PIN, assembly=str(assembly),
        torch_executed=False, numpy_executed=False, python_runtime_math=False,
        full_pytorch_qualification=False, original_method_executed_in_this_run=False)
    report["entry"] = entry_pin
    report["assembly_index"] = pin((assembly / "ASSEMBLED_FILES.json").read_bytes())
    session = None
    try:
        report["old_fail"] = baseline_cases(lib, old, output)
        session = lib.TensorSession(str(native), expected_sha256=native_pin["sha256"], trace_directory=output / "native", timeout=30)
        root = session.tensor(1.0, dtype=lib.float32)
        collector = owner.Collector(session.native, output / "native/owners")
        collector.bind_root(root._handle)
        report["retained_actual_torch"] = reference_cases(session, lib, collector, reference)
        report["independent"] = independent_cases(session, lib, collector)
        report["aliases"] = alias_cases(session, lib, collector)
        report["errors"] = error_cases(session, lib, collector)
        report["normalization_regression"] = normalization_case(session, lib)
        require(report["normalization_regression"] == report["old_fail"]["normalization"],
                "unchanged mixed F32/F64 normalization graph, derivative, and live audits")
        root.release()
        report["audit_after_release"] = session.audit()
        report["ownership_closure"] = collector.finish_after_release()
        session.close()
        report["native_terminal"] = terminal(output / "native/transport.json")
        report["replay"] = replay(lib, owner, str(native), native_pin["sha256"], output)
        require(len(children) == 3, "baseline/candidate/replay processes only")
        require(inputs(assembly, native, folder) == native_pin, "unchanged source/client/native inputs")
        checked(entry_path, entry_pin)
        require(not any(name in ("torch", "numpy") or name.startswith(("torch.", "numpy."))
                        for name in sys.modules), "no numerical fallback imported")
        report["status"] = "PASS_COMPLEX32_STORAGE_FILL_WITH_FLOAT8_GAPS"
    except BaseException as error:
        report.update(status="FAIL_COMPLEX32_STORAGE_FILL", error=dict(type=type(error).__name__, text=str(error)), traceback=traceback.format_exc())
    finally:
        if session is not None and not session.closed:
            session.close()
    report["children"] = children
    report["artifacts"] = {str(p.relative_to(output)): pin(p.read_bytes()) for p in sorted(output.rglob("*")) if p.is_file()}
    save(output / "REPORT.json", report)
    print(json.dumps(dict(status=report["status"], report=str(output / "REPORT.json"), error=report.get("error")), sort_keys=True), flush=True)
    return 0 if report["status"].startswith("PASS_") else 1

def baseline_cases(lib, native, output):
    failures = []
    with lib.TensorSession(str(native), expected_sha256=OLD_SHA,
            trace_directory=output / "baseline", timeout=30) as session:
        for shape in ((1,), (1, 1, 1, 1, 1)):
            try:
                session.from_bytes(pair(1 + 2j), shape, dtype=lib.complex32)
            except lib.NativeError as error:
                require(error.status == 7, "old native refuses dtype13")
                failures.append(dict(shape=list(shape), status=error.status))
            else:
                raise AssertionError("baseline unexpectedly admits complex32")
        require(session.audit(), "old refusal leaves clean owner")
        normalization = normalization_case(session, lib)
    return dict(native_sha256=OLD_SHA, cases=failures, normalization=normalization,
                terminal=terminal(output / "baseline/transport.json"))

if __name__ == "__main__":
    raise SystemExit(main())
