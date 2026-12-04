#!/usr/bin/env python3
"""Exercise the combined HIA CPU image against the locked, live Torch oracle."""

import argparse
import hashlib
import importlib.util
import itertools
import json
import math
import os
from pathlib import Path
import random
import runpy
import struct
import sys

HERE = Path(__file__).resolve().parent
WIDTH = {0: 4, 1: 1, 2: 8, 4: 8}
FORMAT = {0: "I", 1: "B", 2: "Q", 4: "Q"}
UNARY = {16: "square", 17: "reciprocal", 18: "sign", 19: "trunc",
         20: "floor", 21: "ceil", 22: "frac"}
WORDS32 = (0, 0x80000000, 1, 0x80000001, 0x007FFFFF, 0x00800000,
           0x3EFFFFFF, 0x3F000000, 0x3F000001, 0x3F7FFFFF, 0x3F800000,
           0x3F800001, 0x3FC00000, 0x40200000, 0xBFC00000, 0xC0200000,
           0x4AFFFFFF, 0x4B000000, 0x7F7FFFFF, 0x7F800000, 0xFF800000,
           0x7F800123, 0xFF800123, 0x7FC01234, 0xFFC05678, 0xFFFFFFFF)
WORDS64 = (0, 0x8000000000000000, 1, 0x8000000000000001,
           0x000FFFFFFFFFFFFF, 0x0010000000000000, 0x3FDFFFFFFFFFFFFF,
           0x3FE0000000000000, 0x3FE0000000000001, 0x3FEFFFFFFFFFFFFF,
           0x3FF0000000000000, 0x3FF0000000000001, 0x3FF8000000000000,
           0x4004000000000000, 0xBFF8000000000000, 0xC004000000000000,
           0x432FFFFFFFFFFFFF, 0x4330000000000000, 0x7FEFFFFFFFFFFFFF,
           0x7FF0000000000000, 0xFFF0000000000000, 0x7FF0000000000123,
           0xFFF0000000000123, 0x7FF8000000001234, 0xFFF8000000005678,
           0xFFFFFFFFFFFFFFFF)
SHAPES = ((), (0,), (2, 0, 3), (1,), (7,), (8,), (9,), (31,), (32,), (33,),
          (257,), (2, 3), (2, 1, 17), (2, 3, 2, 7), (1, 1, 1, 4096))


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def admit_build(repo, directory):
    """Bind every fresh native object and link input to this candidate manifest."""
    builder = load("unified_build_checks", repo / "tools/current_runtime/build.py")
    inputs = {}

    def bind(path, expected=None):
        raw = builder.read_file(path, expected)
        if path in inputs:
            assert inputs[path] == raw
        inputs[path] = raw
        return raw

    manifest = json.loads(bind(directory / "manifest.json"))
    built = json.loads(bind(directory / "build.json"))
    assert built["status"] == "PASS_NATIVE_BUILD_ONLY"
    assert built["compiler_sha256"] == builder.COMPILER and built["linker_sha256"] == builder.LINKER
    assert built["objects_reused"] is False and built["all_inputs_unchanged"] is True
    assert built["limits"] == builder.LIMITS and built["link_exit"] == 0
    runtime = bind(directory / "runtime.hepta", manifest["runtime"]["sha256"])
    parsed = builder.parse_source(runtime)
    assert all(parsed[k] == built[k] == manifest["runtime"][k] for k in ("functions", "blocks", "instructions"))
    assert sha(runtime) == built["source_sha256"]
    assert sha(inputs[directory / "manifest.json"]) == built["manifest_sha256"]
    for name, pin in (("stack-module-compiler", builder.COMPILER), ("stack-linker-session", builder.LINKER)):
        bind(directory / "toolchain" / name, pin)
    inspector_path = repo / "tools/stack_budget/inspect_stack.py"
    bind(inspector_path, builder.INSPECTOR)
    inspector = load("unified_stack_inspector", inspector_path)
    assert built["stack_inspector_sha256"] == builder.INSPECTOR
    objects, views, functions = [], [], {}
    assert len(built["units"]) == len(manifest["units"])
    assert len(built["processes"]) == len(built["units"]) + 1
    for entry, unit, process in zip(manifest["units"], built["units"], built["processes"], strict=False):
        name = entry["name"]
        assert name == unit["name"] == process["name"]
        raw = bind(directory / (name + ".hepta"), entry["sha256"])
        obj = bind(directory / (name + ".o"), unit["object_sha256"])
        assert unit["source_sha256"] == sha(raw) == process["input_sha256"]
        assert unit["object_bytes"] == len(obj) == process["stdout_bytes"]
        assert sha(obj) == process["stdout_sha256"]
        assert process["input_bytes"] == len(raw)
        assert bind(directory / (name + ".stderr")) == b""
        if "expected_object_sha256" in entry:
            assert entry["expected_object_sha256"] == sha(obj)
        check = builder.parse_source(raw, unit=True)
        if name in builder.SUPPORT:
            assert sha(raw) == builder.SUPPORT[name]
        else:
            for function, body in check["definitions"].items():
                assert function not in functions and parsed["definitions"][function] == body
                functions[function] = body
        objects.append(obj)
        views.append(inspector.inspect(raw, obj))
    assert functions == parsed["definitions"]
    budget = inspector.longest(views)
    assert budget["maximum_path_bytes"] <= builder.LIMITS["stack_path_bytes"]
    assert built["stack"] == {k: v for k, v in budget.items() if k != "per_function_path_bytes"}
    request = b"HIACGS01" + struct.pack("<3Q", len(objects), 4, 0) + b"step"
    request += b"".join(struct.pack("<Q", len(obj)) + obj for obj in objects)
    assert bind(directory / "link.request.bin") == request
    image = bind(directory / "heptatorch", built["native_sha256"])
    assert image[:6] == b"\x7fELF\x02\x01" and len(image) == built["native_bytes"]
    if "expected_native_sha256" in manifest:
        assert manifest["expected_native_sha256"] == sha(image)
    link = built["processes"][-1]
    assert link["name"] == "link" and link["input_sha256"] == sha(request)
    assert link["stdout_sha256"] == sha(image) and bind(directory / "link.stderr") == b""
    for process in built["processes"]:
        assert process["started"] and process["exit_code"] == 0
        assert process["stdout_EOF"] and process["stderr_EOF"] and process["stderr_bytes"] == 0
        assert process["stderr_sha256"] == sha(b"") and not process.get("timed_out")
    return built, inputs


def oracle(repo, output, install_report):
    lock_path = repo / "compatibility/pytorch-oracle-lock.json"
    lock = json.loads(lock_path.read_bytes())
    relative = Path(lock["oracle"]["install_report"])
    assert not relative.is_absolute() and ".." not in relative.parts
    cwd = output / "oracle-inputs"
    (cwd / "compatibility").mkdir(parents=True, exist_ok=False)
    (cwd / "compatibility/upstream-lock.json").write_bytes(
        (repo / "compatibility/upstream-lock.json").read_bytes())
    (cwd / "compatibility/pytorch-oracle-lock.json").write_bytes(lock_path.read_bytes())
    destination = cwd / relative
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_bytes(install_report.read_bytes())
    os.environ["ATEN_CPU_CAPABILITY"] = "avx2"
    saved, saved_cwd = sys.argv, Path.cwd()
    try:
        os.chdir(cwd)
        sys.argv = [str(repo / "tests/pytorch_oracle.py"), str(output / "NO_NATIVE"),
                    str(output / "oracle-error.json"), str(lock_path)]
        ctx = runpy.run_path(sys.argv[0], run_name="unified_independent_reference")
    finally:
        sys.argv = saved
        os.chdir(saved_cwd)
    assert ctx["PROVENANCE"]["status"] == "PASS"
    torch = ctx["torch"]
    assert torch.backends.cpu.get_cpu_capability() == "AVX2" and torch.get_num_threads() == 1
    return torch, ctx["PROVENANCE"]


def raw_words(dtype, values):
    mask = (1 << (8 * WIDTH[dtype])) - 1
    return struct.pack("<" + FORMAT[dtype] * len(values), *(int(v) & mask for v in values))


def create(wire, session, dtype, shape, raw, requires=0):
    assert len(raw) == math.prod(shape) * WIDTH[dtype]
    if dtype == 0:
        request = (1, len(shape), requires, *shape, *([0] * (4 - len(shape))), wire.Payload(raw, 4))
    else:
        config = struct.pack("<8Q", len(shape), requires, *shape, *([0] * (4 - len(shape))), 160, len(raw))
        request = (97, dtype, wire.Payload(config + raw))
    return session.run([request])[0]["value"]


def physical(session, memory, token, meta):
    owner = memory(session.owner()["bytes"])
    node = owner.node(token)
    storage, version = owner.row(2, node[27]), owner.row(3, node[28])
    assert (node[27], node[28], node[29], storage[3], version[2]) == (
        meta["storage_id"], meta["version_id"], meta["storage_offset"], meta["storage_bytes"], meta["version"])
    return owner.raw[owner.start + storage[2]:owner.start + storage[2] + storage[3]], node


def observe(wire, session, memory, token, tensor, independent=()):
    dtype = {"torch.float32": 0, "torch.bool": 1, "torch.int64": 2, "torch.float64": 4}[str(tensor.dtype)]
    meta = wire.meta(session.run([(13, token)])[0])
    expected = bytes(tensor.untyped_storage())
    count, shape, stride = tensor.numel(), tuple(tensor.shape), tuple(tensor.stride())
    assert (meta["rank"], meta["numel"], meta["storage_bytes"]) == (len(shape), count, len(expected))
    assert tuple(meta["shape"][:len(shape)]) == shape and tuple(meta["strides"][:len(shape)]) == stride
    assert meta["storage_offset"] == tensor.storage_offset() == 0
    assert meta["version"] == tensor._version == 0 and meta["requires_grad"] == int(tensor.requires_grad)
    for old in independent:
        assert meta["storage_id"] != old["storage_id"] and meta["version_id"] != old["version_id"]
    data = session.run([(39 if dtype == 0 else 98, token, 0, count)])[0]
    bits, node = physical(session, memory, token, meta)
    assert node[72] == dtype
    assert data["value"] == count and data["payload"] == bits == expected, (
        str(tensor.dtype), shape, bits[:128].hex(), expected[:128].hex())
    return meta


def reference_tensor(torch, dtype, shape, raw):
    ty = {0: torch.float32, 1: torch.bool, 2: torch.int64, 4: torch.float64}[dtype]
    return (torch.frombuffer(bytearray(raw), dtype=ty) if raw else torch.empty(0, dtype=ty)).reshape(shape).clone()


def float_cases(dtype):
    words = WORDS32 if dtype == 0 else WORDS64
    for word in words:
        yield (), raw_words(dtype, (word,))
    rng = random.Random(2026120300 + dtype)
    for shape in SHAPES:
        values = list(itertools.islice(itertools.cycle(words), math.prod(shape)))
        for i in range(len(words), len(values), 2):
            values[i] = rng.getrandbits(WIDTH[dtype] * 8)
        yield shape, raw_words(dtype, values)
    fraction, bias = (23, 127) if dtype == 0 else (52, 1023)
    for exponent in range(bias - 1, bias + fraction + 2):
        pivot = exponent << fraction
        values = tuple((pivot + delta) | sign
                       for sign in (0, 1 << (WIDTH[dtype] * 8 - 1))
                       for delta in (-1, 0, 1, 1 << (fraction - 1)))
        yield (8,), raw_words(dtype, values)


def exercise_unary(torch, wire, session, memory, rows):
    for dtype in (0, 4):
        for shape, raw in float_cases(dtype):
            reference = reference_tensor(torch, dtype, shape, raw)
            x = create(wire, session, dtype, shape, raw)
            old = observe(wire, session, memory, x, reference)
            outputs = []
            for op, name in UNARY.items():
                if dtype == 4 and op < 19:
                    continue
                expected = getattr(torch.ops.aten, name).default(reference)
                y = session.run([(3, op, x)])[0]["value"]
                assert y != x
                observe(wire, session, memory, y, expected, [old])
                outputs.append((y, expected))
                rows.append({"family": name, "dtype": dtype, "shape": shape,
                             "elements": reference.numel(), "input_sha256": sha(raw),
                             "result_sha256": sha(bytes(expected.untyped_storage()))})
            assert observe(wire, session, memory, x, reference) == old
            session.run([(41, x)])
            for token, expected in outputs:
                observe(wire, session, memory, token, expected)
                session.run([(41, token)])


def exercise_copysign(torch, wire, session, memory, rows):
    shapes = (((), ()), ((7,), ()), ((), (7,)), ((2, 1), (1, 3)),
              ((2, 1, 3), (1, 4, 1)), ((2, 1, 1, 3), (1, 3, 2, 1)),
              ((0, 3), (1, 3)), ((33,), (33,)), ((257,), (1,)))
    for dtype_x, dtype_z in itertools.product((0, 4), repeat=2):
        for sx, sz in shapes:
            words_x = WORDS32 if dtype_x == 0 else WORDS64
            words_z = WORDS32 if dtype_z == 0 else WORDS64
            for phase in range(3):
                wx = tuple(itertools.islice(itertools.cycle(words_x[phase:] + words_x[:phase]), math.prod(sx)))
                wz = tuple(itertools.islice(itertools.cycle(words_z[::-1]), math.prod(sz)))
                raw_x, raw_z = raw_words(dtype_x, wx), raw_words(dtype_z, wz)
                tx, tz = reference_tensor(torch, dtype_x, sx, raw_x), reference_tensor(torch, dtype_z, sz, raw_z)
                expected = torch.copysign(tx, tz)
                x, z = create(wire, session, dtype_x, sx, raw_x), create(wire, session, dtype_z, sz, raw_z)
                mx, mz = observe(wire, session, memory, x, tx), observe(wire, session, memory, z, tz)
                y = session.run([(2, 16, x, z)])[0]["value"]
                observe(wire, session, memory, y, expected, [mx, mz])
                # Native copysign output feeds native rounding and frac in the same live owner.
                outputs = [(y, expected)]
                for op in (19, 20, 21, 22):
                    follow = getattr(torch.ops.aten, UNARY[op]).default(expected)
                    token = session.run([(3, op, y)])[0]["value"]
                    observe(wire, session, memory, token, follow, [mx, mz])
                    outputs.append((token, follow))
                assert observe(wire, session, memory, x, tx) == mx
                assert observe(wire, session, memory, z, tz) == mz
                session.run([(41, x), (41, z)])
                for token, expected_output in outputs:
                    observe(wire, session, memory, token, expected_output)
                    session.run([(41, token)])
                rows.append({"family": "copysign_then_rounding", "dtypes": [dtype_x, dtype_z],
                             "shapes": [sx, sz], "phase": phase, "elements": expected.numel(),
                             "result_sha256": sha(bytes(expected.untyped_storage()))})


def exercise_integral(torch, wire, session, memory, rows):
    for dtype in (1, 2):
        for shape in SHAPES + ((2, 3, 0), (2, 1), (0, 512), (3, 0, 0, 1)):
            values = tuple((i % 13 != 2) if dtype == 1 else
                           (1, -1, 3, -7, 2**63 - 1, -(2**63), 0)[i % 7]
                           for i in range(math.prod(shape)))
            raw = raw_words(dtype, values)
            reference = reference_tensor(torch, dtype, shape, raw)
            x = create(wire, session, dtype, shape, raw)
            old = observe(wire, session, memory, x, reference)
            outputs = []
            for op in (22, 23, 24, 25):
                if op in (23, 24) and reference.numel() == 0:
                    session.error([(3, op, x)], 7)
                    continue
                expected = (torch.prod(reference) if op == 22 else torch.min(reference) if op == 23 else
                            torch.max(reference) if op == 24 else torch.prod(reference, dim=-1))
                y = session.run([(3, op, x)])[0]["value"]
                observe(wire, session, memory, y, expected, [old])
                outputs.append((y, expected))
                rows.append({"family": {22: "integral_prod", 23: "integral_min", 24: "integral_max", 25: "integral_prod_last"}[op],
                             "dtype": dtype, "shape": shape, "elements": reference.numel(),
                             "result_sha256": sha(bytes(expected.untyped_storage()))})
            assert observe(wire, session, memory, x, reference) == old
            session.run([(41, x)])
            for token, expected in outputs:
                observe(wire, session, memory, token, expected)
                session.run([(41, token)])


def controls(wire, session, torch, square_autograd=False):
    x = session.run([wire.tensor((2, 2), [1, -2, 3, -4], requires=1)])[0]["value"]
    for op in UNARY:
        if op == 16 and square_autograd:
            leaf = torch.tensor([[1.0, -2.0], [3.0, -4.0]], requires_grad=True)
            expected = torch.square(leaf)
            expected.backward(torch.ones_like(expected))
            y = session.run([(3, op, x)])[0]["value"]
            seed = session.run([wire.tensor((2, 2), [1, 1, 1, 1])])[0]["value"]
            assert session.run([(29, y, seed)])[0]["value"] == 1
            assert session.run([(11, x)])[0]["payload"] == bytes(leaf.grad.untyped_storage())
            session.run([(41, y), (41, seed)])
        else:
            session.error([(3, op, x)], 5)
    session.run([(41, x)])
    stale = session.run([wire.tensor((2,), [1, 2])])[0]["value"]
    session.run([(41, stale)])
    for op in (16, 19, 22, 23, 24, 25):
        session.error([(3, op, stale)], 1)
    x = session.run([wire.tensor((2, 2), [1, -2, 3, -4])])[0]["value"]
    view = session.run([(6, x, 0, 1)])[0]["value"]
    for op in UNARY:
        session.error([(3, op, view)], 7)
    session.run([(41, view), (41, x)])
    typed = create(wire, session, 2, (2,), raw_words(2, (1, 2)))
    floating = session.run([wire.tensor((2,), [1, -2])])[0]["value"]
    for left, right in ((typed, typed), (typed, floating), (floating, typed)):
        session.error([(2, 16, left, right)], 4)
    session.run([(41, typed), (41, floating)])
    return {"gradient_refusals": len(UNARY) - int(square_autograd), "stale_handle_refusals": 6,
            "strided_float_refusals": len(UNARY), "wrong_copysign_dtype_refusals": 3,
            "square_autograd_checked": square_autograd, "whole_owner_rollback_checked": True}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("repository", "build", "output"):
        p.add_argument("--" + name, type=lambda value: Path(value).resolve(), required=True)
    p.add_argument("--square-autograd", action="store_true",
                   help="Require the explicitly composed spatial square adjoint to execute.")
    p.add_argument("--install-report", type=Path)
    a = p.parse_args()
    install = (a.install_report or a.repository / "build/pytorch-install.json").resolve(strict=True)
    assert not sys.flags.optimize
    a.output.mkdir(parents=True, exist_ok=False)
    built, bound = admit_build(a.repository, a.build)
    for path in (Path(__file__).resolve(), a.repository / "tests/pytorch_oracle.py",
                 a.repository / "tests/integer_tensor_review/wire/protocol.py",
                 a.repository / "tests/integer_tensor_review/wire/owner_client.py",
                 a.repository / "tests/half_logical/native.py",
                 a.repository / "compatibility/pytorch-oracle-lock.json",
                 a.repository / "compatibility/upstream-lock.json", install):
        bound[path] = path.read_bytes()
    torch, provenance = oracle(a.repository, a.output, install)
    wire = load("unified_cpu_wire", a.repository / "tests/integer_tensor_review/wire/protocol.py")
    sys.path.insert(0, str(a.repository / "tests"))
    from half_logical.native import Memory
    rows = []
    session = wire.Session(a.build / "heptatorch", directory=a.output / "native")
    report = {"schema": "heptatorch.unified-cpu-qualification.v1", "status": "RUNNING",
              "source_sha256": built["source_sha256"], "native_sha256": built["native_sha256"],
              "build_sha256": sha((a.build / "build.json").read_bytes()), "canonical_credit": False,
              "qualifier_sha256": sha(bound[Path(__file__).resolve()])}
    try:
        exercise_unary(torch, wire, session, Memory, rows)
        print(json.dumps({"phase": "unary", "cases_completed": len(rows), "frames": session.frames}), flush=True)
        exercise_copysign(torch, wire, session, Memory, rows)
        print(json.dumps({"phase": "copysign", "cases_completed": len(rows), "frames": session.frames}), flush=True)
        exercise_integral(torch, wire, session, Memory, rows)
        print(json.dumps({"phase": "integral", "cases_completed": len(rows), "frames": session.frames}), flush=True)
        refusals = controls(wire, session, torch, a.square_autograd)
        session.finish()
        transport = json.loads((a.output / "native/transport.json").read_bytes())
        assert transport["exit_code"] == 0 and transport["responses_before_stdin_eof"]
        assert transport["executable_sha256"] == built["native_sha256"]
        for path, raw in bound.items():
            assert path.read_bytes() == raw
        report.update(status="SCOPED_PASS", cases=len(rows), elements=sum(row["elements"] for row in rows),
                      native_executed=True, pytorch_executed=True, physical_storage_checked=True,
                      inputs_unchanged=True, outputs_survive_input_release=True,
                      oracle_checks=provenance["checks"], oracle_lock_sha256=provenance["lock_sha256"],
                      oracle_version=str(torch.__version__), oracle_cpu_capability=torch.backends.cpu.get_cpu_capability(),
                      controls=refusals, frames=transport["frames"],
                      requests_sha256=sha((a.output / "native/requests.frames.bin").read_bytes()),
                      responses_sha256=sha((a.output / "native/responses.frames.bin").read_bytes()))
    except BaseException as error:
        report.update(status="FAIL", completed_cases=len(rows), error_type=type(error).__name__, error=str(error))
        raise
    finally:
        if session.input is not None:
            try:
                session.finish()
            except BaseException as cleanup_error:
                report["cleanup_error"] = type(cleanup_error).__name__ + ": " + str(cleanup_error)
        report["rows"] = rows
        (a.output / "qualification.json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    print(json.dumps({k: v for k, v in report.items() if k != "rows"}, sort_keys=True))


if __name__ == "__main__":
    main()
