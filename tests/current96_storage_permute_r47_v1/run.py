#!/usr/bin/env python3
"""Qualify native opcode159 storage permutations without a numerical fallback."""
import argparse
import hashlib
import itertools
import json
import math
from pathlib import Path
import struct
import sys
import traceback
import types

OLD_SHA = "1dc617de03c2b59633a72573c28fe8745c644a13ae7816f8c1e9769d47f9930d"
HELPER_SHA = "a89370e18314123aac3898f9dd5c9c276150fcfb81ee1e3364413d2f41529b2c"
DTYPES = {
    "uint8": ("B", (0, 3, 128, 255, 17, 241)),
    "int8": ("b", (-128, -3, 0, 127, 17, -111)),
    "int16": ("h", (-32768, -257, 0, 32767, 17, -31001)),
    "int32": ("i", (-2147483648, -70000, 0, 2147483647, 17, -2000000001)),
    "complex32": ("ee", (1+2j, -3-4j, complex(0., -0.), 65504-65504j, .5+.25j, -2.5+3.5j)),
}
SHAPES = ((), (3,), (2, 3), (1, 2, 1, 3), (1, 1, 2, 1, 3),
          (1, 1, 1, 2, 1, 3), (1,) * 62 + (2, 3), (0,), (2, 0, 1, 1, 3))


def require(value, message):
    if not value:
        raise AssertionError(message)


def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def save(path, value):
    raw = value if isinstance(value, bytes) else (json.dumps(value, sort_keys=True, indent=2) + "\n").encode()
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("xb") as stream:
        stream.write(raw)
    require(path.read_bytes() == raw, "complete artifact readback")
    return pin(raw)


def encode(fmt, values):
    if fmt == "ee":
        return b"".join(struct.pack("<ee", complex(v).real, complex(v).imag) for v in values)
    return b"".join(struct.pack("<" + fmt, value) for value in values)


def contiguous(shape):
    strides, value = [], 1
    for size in reversed(shape):
        strides.append(value)
        value *= max(size, 1)
    return tuple(reversed(strides))


def gathered(storage, width, shape, strides, offset):
    return b"".join(storage[index * width:(index + 1) * width]
        for coordinate in itertools.product(*(range(size) for size in shape))
        for index in (offset + sum(i * stride for i, stride in zip(coordinate, strides)),))


def stable(meta):
    return {key: meta[key] for key in ("raw", "shape", "strides", "offset", "dtype", "requires_grad", "version")}


def view_check(helper, tensor, source, order, storage, width):
    actual = helper.snap(tensor)
    shape = [source["shape"][i] for i in order]
    strides = [source["strides"][i] for i in order]
    require(actual["shape"] == shape and actual["strides"] == strides, "permuted native geometry")
    require(actual["raw"] == gathered(storage, width, shape, strides, source["offset"]).hex(), "independent exact element bytes")
    require(all(actual[key] == source[key] for key in ("offset", "dtype", "storage", "version_id", "version", "requires_grad")),
            "same dtype, Storage, Version, offset, noAD")
    require(actual["public_dtype"] and actual["handle"] != source["handle"], "new public Tensor identity")
    return actual


def raw_permute(session, source, dims):
    from heptatorch._native import Payload
    with session._gate:
        response = session.native.command(159, 1, 2, source._handle,
            Payload(struct.pack("<" + str(len(dims)) + "q", *dims)), len(dims))
        return session._wrap(response, rankn=source._rankn)


def matrix(session, lib, helper, collector):
    rows = []
    for name, (fmt, values) in DTYPES.items():
        layouts = [("contiguous", shape) for shape in SHAPES]
        layouts += [("offset", (1,) * (rank - 2) + (2, 3)) for rank in (2, 5, 64)]
        for kind, shape in layouts:
            dtype, width, rank = getattr(lib, name), struct.calcsize("<" + fmt), len(shape)
            storage_count = 14 if kind == "offset" else math.prod(shape)
            storage = encode(fmt, [values[i % len(values)] for i in range(storage_count)])
            root = session.from_bytes(storage, (storage_count,) if kind == "offset" else shape, dtype=dtype)
            source = (root.as_strided(shape, (14,) * (rank - 2) + (6, 2), 1)
                      if kind == "offset" else root)
            before = helper.snap(source)
            expected_stride = (14,) * (rank - 2) + (6, 2) if kind == "offset" else contiguous(shape)
            require(before["strides"] == list(expected_stride) and before["offset"] == (1 if kind == "offset" else 0), "known source geometry")
            require(before["raw"] == gathered(storage, width, shape, expected_stride, before["offset"]).hex(), "known source bytes")
            identity, reverse = tuple(range(rank)), tuple(reversed(range(rank)))
            swap = list(identity)
            if rank:
                swap[0], swap[-1] = swap[-1], swap[0]
            operations = [("transpose-negative", lambda: source.transpose(0, -1), tuple(swap)),
                          ("transpose-identity", lambda: source.transpose(0, 0), identity),
                          ("permute-reverse", lambda: source.permute(reverse), reverse),
                          ("permute-identity", lambda: source.permute(identity), identity),
                          ("permute-negative-wire", lambda: raw_permute(session, source, tuple(i-rank for i in reverse)), reverse)]
            outputs = []
            for label, operation, order in operations:
                view = operation()
                outputs.append(dict(operation=label, result=stable(view_check(helper, view, before, order, storage, width))))
                require(session.audit(), "live direct permutation audit")
                view.release()
            first = source.permute(reverse)
            first_meta = view_check(helper, first, before, reverse, storage, width)
            last = first.permute(reverse)
            last_meta = view_check(helper, last, first_meta, reverse, storage, width)
            capture = kind == "offset" and rank == 64
            records = []
            if capture:
                records.append(collector.capture(name + "-offset64-before-write")["record"])
            fill_value = 3.5+.5j if name == "complex32" else 3
            helper.fill_check(last, fill_value, encode(fmt, [fill_value]) * math.prod(shape), last_meta)
            expected_storage = bytearray(storage)
            word = encode(fmt, [fill_value])
            for coordinate in itertools.product(*(range(size) for size in shape)):
                index = before["offset"] + sum(i*stride for i, stride in zip(coordinate, expected_stride))
                expected_storage[index*width:(index+1)*width] = word
            require(root.to_bytes() == bytes(expected_storage), "only selected storage elements mutated")
            require(root.metadata().version == before["version"] + 1 and source.metadata().version == before["version"] + 1,
                    "alias write bumps one shared Version")
            require(session.audit(), "live nested writable view audit")
            first.release()
            source.release()
            if source is not root:
                root.release()
            require(session.audit() and last.to_bytes() == word * math.prod(shape), "last alias survives every parent release")
            if capture:
                records.append(collector.capture(name + "-offset64-parents-released")["record"])
            last_value = -2.5+.25j if name == "complex32" else 4
            helper.fill_check(last, last_value, encode(fmt, [last_value]) * math.prod(shape))
            require(session.audit(), "orphan retained alias remains writable")
            last.release()
            require(session.audit(), "all permutation aliases released")
            if capture:
                records.append(collector.capture(name + "-offset64-all-released")["record"])
            rows.append(dict(dtype=name, layout=kind, shape=list(shape), direct=outputs,
                             nested_views=2, shared_write_exact=True, parent_release_retained=True, owner_records=records))
    return dict(cases=len(rows), permutation_views=len(rows)*7, rows=rows, independent_oracle="stdlib struct and integer geometry")


def errors(session, lib, helper, collector):
    from heptatorch._native import Payload
    x = session.from_bytes(bytes((1, 2, 3, 4, 5, 6)), (2, 3), dtype=lib.int8)
    dead = session.from_bytes(bytes((1,)), (1,), dtype=lib.int8)
    stale = dead._handle
    dead.release()
    handle = x._handle
    actions = [
        ("version", (159, 2, 1, handle, 0, 1), 7),
        ("action", (159, 1, 3, handle, 0, 1), 7),
        ("reserved48", (159, 1, 1, handle, 0, 1, 1), 7),
        ("reserved56", (159, 1, 1, handle, 0, 1, 0, 1), 7),
        ("transpose-large-axis", (159, 1, 1, handle, 2, 1), 2),
        ("transpose-negative-axis", (159, 1, 1, handle, -3, 1), 2),
        ("duplicate-axes", (159, 1, 2, handle, Payload(struct.pack("<2q", 0, 0)), 2), 7),
        ("negative-duplicate-axes", (159, 1, 2, handle, Payload(struct.pack("<2q", -1, 1)), 2), 7),
        ("permutation-count", (159, 1, 2, handle, Payload(struct.pack("<q", 0)), 1), 7),
        ("permutation-large-axis", (159, 1, 2, handle, Payload(struct.pack("<2q", 0, 2)), 2), 2),
        ("permutation-wire-bounds", (159, 1, 2, handle, 0, 2), 100),
        ("stale-handle", (159, 1, 1, stale, 0, 0), None),
    ]
    rows = []
    for name, command, expected in actions:
        initial = helper.snap(x)
        before = collector.capture(name + "-before")
        try:
            session.native.command(*command)
        except lib.NativeError as error:
            require(expected is None or error.status == expected, name + " native error status")
            status = error.status
        else:
            raise AssertionError(name + " must refuse")
        after = collector.capture(name + "-after")
        require(before["raw"] == after["raw"], name + " entire owner bytes unchanged")
        require(before["record"]["pointer"] == after["record"]["pointer"], name + " owner pointer unchanged")
        require(helper.snap(x) == initial and session.audit(), name + " live storage/version unchanged")
        rows.append(dict(case=name, status=status, entire_owner_unchanged=True, pointer_unchanged=True,
                         owner_before=before["record"], owner_after=after["record"]))
    x.release()
    return rows


def regressions(session, lib, helper):
    rows = []
    formats = {"float32": "f", "float64": "d", "bool": "?", "int64": "q", "float16": "e",
               "bfloat16": "H", "complex64": "ff", "complex128": "dd"}
    for name, fmt in formats.items():
        for shape in ((), (2, 3), (1, 1, 1, 2, 3), (1,) * 62 + (2, 3)):
            count = math.prod(shape)
            if name.startswith("complex"):
                raw = b"".join(struct.pack("<" + fmt, i, -i) for i in range(count))
            elif name == "bfloat16":
                raw = b"".join(struct.pack("<H", 0x3f80 + 0x80*i) for i in range(count))
            else:
                raw = b"".join(struct.pack("<" + fmt, bool(i%2) if name == "bool" else i) for i in range(count))
            x = session.from_bytes(raw, shape, dtype=getattr(lib, name))
            for action in ("transpose", "permute"):
                try:
                    y = x.transpose(0, -1) if action == "transpose" else x.permute(tuple(reversed(range(len(shape)))))
                except lib.NativeError as error:
                    outcome = dict(status="REFUSED", native_status=error.status)
                else:
                    outcome = dict(status="SUCCEEDED", snapshot=stable(helper.snap(y)))
                    y.release()
                require(session.audit(), "existing dtype live audit")
                rows.append(dict(dtype=name, shape=list(shape), action=action, outcome=outcome))
            x.release()
    for name, fmt in (("float32", "f"), ("float64", "d")):
        for action in ("transpose", "permute"):
            x = session.from_bytes(struct.pack("<6" + fmt, *range(6)), (2, 3), dtype=getattr(lib, name), requires_grad=True)
            y = x.transpose(0, 1) if action == "transpose" else x.permute(1, 0)
            seed = session.from_bytes(struct.pack("<6" + fmt, *range(1, 7)), (3, 2), dtype=getattr(lib, name))
            require(session.audit(), "existing AD view live audit")
            y.backward(seed)
            grad = x.grad
            require(grad.to_bytes() == struct.pack("<6" + fmt, 1, 3, 5, 2, 4, 6), "independent existing AD permutation gradient")
            rows.append(dict(dtype=name, shape=[2, 3], action=action, requires_grad=True,
                             output=stable(helper.snap(y)), gradient=stable(helper.snap(grad))))
            for tensor in (grad, seed, y, x):
                tensor.release()
            require(session.audit(), "existing AD permutation releases")
    return rows


def baseline(lib, helper, native, output):
    rows = []
    with lib.TensorSession(str(native), expected_sha256=OLD_SHA, trace_directory=output / "baseline", timeout=30) as session:
        for name, (fmt, values) in DTYPES.items():
            for shape in SHAPES[:7]:
                raw = encode(fmt, [values[i % len(values)] for i in range(math.prod(shape))])
                x = session.from_bytes(raw, shape, dtype=getattr(lib, name))
                initial = helper.snap(x)
                for action in ("transpose", "permute"):
                    try:
                        result = x.transpose(0, -1) if action == "transpose" else x.permute(tuple(reversed(range(len(shape)))))
                    except lib.NativeError as error:
                        require(error.status == 7, "old opcode159 storage dtype rejection")
                        rows.append(dict(dtype=name, rank=len(shape), action=action, status=error.status))
                    else:
                        result.release()
                        raise AssertionError("baseline unexpectedly admitted new storage dtype")
                    require(helper.snap(x) == initial and session.audit(), "old refusal retains exact live Tensor")
                x.release()
        previous = regressions(session, lib, helper)
    return dict(native_sha256=OLD_SHA, rejected=len(rows), rows=rows, existing_regressions=previous,
                terminal=helper.terminal(output / "baseline/transport.json"))


def main():
    entry = Path(__file__).resolve()
    entry_pin = pin(entry.read_bytes())
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    for name in ("assembly", "reference-assembly", "native", "baseline-native", "output"):
        parser.add_argument("--" + name, required=True, type=Path)
    parser.add_argument("--client-kind", choices=("matching", "canonical"), required=True)
    args = parser.parse_args()
    require(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize,
            "run python -I -S -B")
    helper_path = entry.parents[2] / "tests/current96_complex32_storage_r47_v1/run.py"
    require(pin(helper_path.read_bytes())["sha256"] == HELPER_SHA, "frozen owner/replay helper")
    helper = types.ModuleType("complex32_frozen_test_support")
    helper.__file__ = str(helper_path)
    exec(compile(helper_path.read_bytes(), str(helper_path), "exec"), helper.__dict__)
    assembly, native = args.assembly.resolve(strict=True), args.native.resolve(strict=True)
    old, output = args.baseline_native.resolve(strict=True), args.output.resolve()
    records = args.reference_assembly.resolve(strict=True) / "records"
    folder = "client14" if args.client_kind == "matching" else "canonical-client14"
    output.mkdir(parents=True, exist_ok=False)
    native_pin = helper.inputs(assembly, native, folder)
    require(pin(old.read_bytes())["sha256"] == OLD_SHA, "exact complex32 previous native")
    for record, (name, size, digest) in helper.OWNER.items():
        save(output / "owner-tools" / name, helper.checked(records / record, dict(bytes=size, sha256=digest)))
    owner_path = output / "owner-tools/owner_observer.py"
    owner = types.ModuleType("storage_permute_owner")
    owner.__file__ = str(owner_path)
    exec(compile(owner_path.read_bytes(), str(owner_path), "exec"), owner.__dict__)
    children = []
    def audit(event, values):
        if event == "import" and (values[0] in ("torch", "numpy") or str(values[0]).startswith(("torch.", "numpy."))):
            raise RuntimeError("no numerical fallback")
        if event == "subprocess.Popen":
            require(values[0] in (str(native), str(old)) and list(values[1]) == [values[0]], "exact native process only")
            children.append(values[0])
        if event in ("os.system", "os.fork", "os.forkpty") or event.startswith(("socket.connect", "os.exec", "os.spawn")):
            raise RuntimeError("no other process or network")
    sys.addaudithook(audit)
    sys.path.insert(0, str(assembly / folder))
    import heptatorch as lib
    report = dict(schema="heptatorch.current96.storage-permute.tests.r47.v1", status="RUNNING",
        client_kind=args.client_kind, native=native_pin, assembly=str(assembly), entry=entry_pin,
        helper_sha256=HELPER_SHA, assembly_index=pin((assembly / "ASSEMBLED_FILES.json").read_bytes()),
        public_dtype_codes=[9, 10, 11, 12, 13], torch_executed=False, numpy_executed=False,
        python_runtime_math=False, full_pytorch_qualification=False)
    session = None
    try:
        report["old_fail"] = baseline(lib, helper, old, output)
        session = lib.TensorSession(str(native), expected_sha256=native_pin["sha256"], trace_directory=output / "native", timeout=30)
        root = session.tensor(1.0, dtype=lib.float32)
        collector = owner.Collector(session.native, output / "native/owners")
        collector.bind_root(root._handle)
        report["matrix"] = matrix(session, lib, helper, collector)
        report["errors"] = errors(session, lib, helper, collector)
        report["existing_regressions"] = regressions(session, lib, helper)
        require(report["existing_regressions"] == report["old_fail"]["existing_regressions"], "all previous dtype/AD outcomes unchanged")
        root.release()
        report["audit_after_release"] = session.audit()
        report["ownership_closure"] = collector.finish_after_release()
        session.close()
        report["native_terminal"] = helper.terminal(output / "native/transport.json")
        report["replay"] = helper.replay(lib, owner, str(native), native_pin["sha256"], output)
        require(len(children) == 3, "baseline/candidate/replay process count")
        require(helper.inputs(assembly, native, folder) == native_pin, "complete inputs unchanged")
        require(pin(entry.read_bytes()) == entry_pin and pin(helper_path.read_bytes())["sha256"] == HELPER_SHA, "runners unchanged")
        require(not any(name in ("torch", "numpy") or name.startswith(("torch.", "numpy.")) for name in sys.modules), "no numerical fallback imported")
        report["status"] = "PASS_STORAGE_PERMUTE_9_THROUGH_13"
    except BaseException as error:
        report.update(status="FAIL_STORAGE_PERMUTE", error=dict(type=type(error).__name__, text=str(error)), traceback=traceback.format_exc())
    finally:
        if session is not None and not session.closed:
            session.close()
    report["children"] = children
    report["artifacts"] = {str(p.relative_to(output)): pin(p.read_bytes()) for p in sorted(output.rglob("*")) if p.is_file()}
    save(output / "REPORT.json", report)
    print(json.dumps(dict(status=report["status"], report=str(output / "REPORT.json"), error=report.get("error")), sort_keys=True), flush=True)
    return 0 if report["status"].startswith("PASS_") else 1

if __name__ == "__main__":
    raise SystemExit(main())
