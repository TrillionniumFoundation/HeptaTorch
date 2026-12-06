#!/usr/bin/env python3
"""Qualify strided F64 trunc/floor/ceil/frac with unchanged numerical kernels."""
import argparse
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import struct
import sys
import traceback
import types

HERE = Path(__file__).resolve().parent
OPERATIONS = {19: "trunc", 20: "floor", 21: "ceil", 22: "frac"}
PINS = {
    "opt_in_f64_unary_strided/qualify.py": "dbf657ddc65483d230f37dbe780e87189e89c0c22c974e3ecc89ab1a9f292348",
    "opt_in_round_strided/qualify.py": "03261c8e2c44393ef7c294a237f6a6284ce6e23c3abddfd1a828ecd1b8303196",
    "opt_in_rounding_f64/qualify.py": "f3e22b31c9e931abcc1683148ff309d21ba3b056c7886297764291a86c9e02fe",
    "opt_in_frac_f64/qualify.py": "13993b6e2765d41a86741a39c68bea903087448e3a53a3aca8c3e3f995d06264",
}


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def save(path, value):
    path.write_text(json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + "\n")


def load(path, name, expected=None):
    if expected and sha(path.read_bytes()) != expected:
        raise ValueError("F64 rounding verification dependency differs: " + str(path))
    spec = importlib.util.spec_from_file_location(name, path)
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    return result


def operations(function):
    """Bind only the four tested opcodes in an isolated copy of generic code."""
    if function.__closure__:
        raise ValueError("generic traversal unexpectedly has a closure")
    namespace = dict(function.__globals__, OPERATIONS=OPERATIONS)
    return types.FunctionType(function.__code__, namespace, function.__name__, function.__defaults__)


def oracle_environment(torch):
    # No hostnames, IDs, paths or unrestricted environment dumps.
    keys = {"vendor_id", "cpu family", "model", "model name", "stepping", "flags"}
    cpu = {}
    cpuinfo = Path("/proc/cpuinfo")
    if cpuinfo.is_file():
        first = cpuinfo.read_text().strip().split("\n\n", 1)[0]
        for line in first.splitlines():
            key, _, value = line.partition(":")
            if key.strip() in keys:
                cpu[key.strip()] = value.strip()
    return {
        "schema": "heptatorch.f64-strided-oracle-environment.v1",
        "torch_version": torch.__version__,
        "torch_git_version": torch.version.git_version,
        "cpu_capability": torch.backends.cpu.get_cpu_capability(),
        "torch_parallel_info": torch.__config__.parallel_info(),
        "first_logical_cpu": cpu,
        "environment": {key: os.environ.get(key) for key in (
            "ATEN_CPU_CAPABILITY", "MKL_CBWR", "MKL_NUM_THREADS",
            "OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "VECLIB_MAXIMUM_THREADS",
        )},
    }


def capture_layout_oracle(torch, directory):
    """Snapshot oracle bytes before the native frame and strict equality gate."""
    def wrapped(name):
        original = getattr(torch.ops.aten, name).default

        def observe(tensor):
            result = original(tensor)
            fixture = json.loads((directory / "current-fixture.json").read_bytes())
            index = fixture["index"]
            (directory / "oracle-current-input.bin").write_bytes(bytes(tensor.untyped_storage()))
            save(directory / "oracle-current-operation.json", {
                **fixture, "operation": name,
                "output_shape": list(result.shape), "output_strides": list(result.stride()),
            })
            stem = directory / "oracle-words" / f"{index:03d}-{name}"
            stem.with_suffix(".physical.bin").write_bytes(bytes(result.untyped_storage()))
            stem.with_suffix(".logical.bin").write_bytes(bytes(result.contiguous().untyped_storage()))
            return result

        return types.SimpleNamespace(default=observe)

    # The pinned layout helper needs only these tensor factories and aten ops.
    return types.SimpleNamespace(
        frombuffer=torch.frombuffer, float64=torch.float64, as_strided=torch.as_strided,
        ops=types.SimpleNamespace(aten=types.SimpleNamespace(
            **{name: wrapped(name) for name in OPERATIONS.values()}
        )),
    )


def controls(a, strided, rounding, helper, m, w, decoder, torch):
    prod, life, previous = m["prod"], m["life"], m["round"]
    candidate = w.Session(a.build / "heptatorch", directory=a.output / "controls")
    parent = w.Session(a.parent_build / "heptatorch", directory=a.output / "parent-controls")
    baseline = m["count"].initialize(prod, w, candidate, decoder, life)
    parent_baseline = m["count"].initialize(prod, w, parent, decoder, life)
    rows, abs_rows = [], []
    for operation in OPERATIONS:
        for invalid in (0, 1):
            candidate.error([(3, operation, invalid)], 1)
            rows.append({"name": "invalid-handle", "operation": operation, "status": 1})
    # F64 gradients are still refused by the actual public constructor before
    # unary execution. Preserve and identify this boundary on both images.
    for label, session in (("candidate", candidate), ("parent", parent)):
        request = rounding.tensor(w, (2, 2), rounding.WORDS[:4], requires=1)
        session.error([request], 5)
        rows.append({"name": "F64-gradient-constructor-refusal", "image": label,
                     "status": 5, "unary_reached": False})
    # The shared opt_in_round_f64 also serves abs26. Its original geometry and
    # output allocation path must retain their exact previous behavior.
    for index, layout in enumerate(helper.fixtures(strided)):
        x, raw = helper.input_tensor(torch, rounding, layout, index)
        admitted = x.is_contiguous() and x.storage_offset() == 0
        wanted = torch.abs(x)
        for label, session in (("candidate", candidate), ("parent", parent)):
            token, handles = strided.create_input(m, w, session, 4, layout, 4, raw, False)
            old = [prod.meta(w, session, handle) for handle in handles]
            snapshots = [prod.physical(session, decoder, handle, meta) for handle, meta in zip(handles, old)]
            if admitted:
                output = session.run([(3, 26, token)])[0]["value"]
                strided.check_output(m, w, decoder, session, output, wanted, 4, old)
                session.run([(41, output)])
            else:
                session.error([(3, 26, token)], 7)
            for handle, meta, snapshot in zip(handles, old, snapshots):
                assert prod.meta(w, session, handle) == meta
                assert prod.physical(session, decoder, handle, meta) == snapshot
            session.run([(41, handle) for handle in handles])
            abs_rows.append({"image": label, "recipe": layout, "operation": 26,
                             "status": 0 if admitted else 7, "behavior_preserved": True})
    layout = {"name": "same-frame-transposed-offset", "backing": (16,),
              "shape": (3, 4), "strides": (1, 3), "offset": 2}
    x, raw = helper.input_tensor(torch, rounding, layout, 991)
    token, handles = strided.create_input(m, w, candidate, 4, layout, 4, raw, False)
    source_meta = [prod.meta(w, candidate, handle) for handle in handles]
    records = candidate.run([(3, 22, token), (3, 20, w.reference(1)),
                             (3, 21, w.reference(2)), (3, 19, w.reference(3))])
    wanted = [x.frac(), x.frac().floor(), x.frac().floor().ceil(), x.frac().floor().ceil().trunc()]
    independent = source_meta.copy()
    for record, expected in zip(records, wanted, strict=True):
        meta, _, _ = strided.check_output(m, w, decoder, candidate, record["value"], expected, 4, independent)
        independent.append(meta)
    for operation in OPERATIONS:
        candidate.error([(3, operation, token), (3, operation, 0)], 1)
        rows.append({"name": "successful-strided-prefix-rollback", "operation": operation,
                     "whole_owner_unchanged": True, "status": 1})
    candidate.run([(41, handle) for handle in handles])
    for record, expected in zip(records, wanted, strict=True):
        strided.check_output(m, w, decoder, candidate, record["value"], expected, 4, [])
        candidate.run([(41, record["value"])])
    for operation in OPERATIONS:
        candidate.error([(3, operation, token)], 1)
        rows.append({"name": "stale-handle", "operation": operation, "status": 1})
    # Preserve current integer dispatch: three round refusals and one native
    # product, because opcode22 denotes integral prod for an I64 operand.
    integer = prod.create(w, candidate, 2, (2,), struct.pack("<2q", 1, 2))
    for operation in (19, 20, 21):
        candidate.error([(3, operation, integer)], 7)
        rows.append({"name": "integral-rounding-refusal", "operation": operation, "status": 7})
    product = candidate.run([(3, 22, integer)])[0]["value"]
    assert candidate.run([(98, product, 0, 1)])[0]["payload"] == struct.pack("<q", 2)
    candidate.run([(41, product), (41, integer)])
    rows.append({"name": "integral-product-predecessor", "operation": 22, "status": 0})
    f32raw = struct.pack("<8I", 0, 0x80000000, 0x3fc00000, 0xbfc00000,
                        0x7f800000, 0xff800000, 0x7f800123, 0xffc01234)
    f32ref = torch.frombuffer(bytearray(f32raw), dtype=torch.float32)
    f32 = prod.create(w, candidate, 0, (8,), f32raw)
    for operation, name in OPERATIONS.items():
        output = candidate.run([(3, operation, f32)])[0]["value"]
        expected = bytes(getattr(torch.ops.aten, name).default(f32ref).untyped_storage())
        assert candidate.run([(39, output, 0, 8)])[0]["payload"] == expected
        candidate.run([(41, output)])
        rows.append({"name": "F32-rounding-predecessor", "operation": operation,
                     "status": 0, "output_sha256": sha(expected)})
    candidate.run([(41, f32)])
    previous.delta(baseline, life.counts(candidate.owner(), decoder), 4, 0)
    previous.delta(parent_baseline, life.counts(parent.owner(), decoder), 4, 0)
    return {"rows": rows, "abs_boundary_rows": abs_rows,
            "terminal_counts": previous.finish(candidate, life, decoder),
            "parent_terminal_counts": previous.finish(parent, life, decoder)}


def dense(a, rounding, frac, m, w, decoder, torch):
    """Execute both original dense corpora and their unchanged native checks."""
    session = w.Session(a.build / "heptatorch", directory=a.output / "legacy-dense")
    m["count"].initialize(m["prod"], w, session, decoder, m["life"])
    rows = []
    for original in (rounding, frac):
        inputs = list(original.cases())
        assert len(inputs) == 595
        for operation, name in original.OPERATIONS.items():
            for shape, values in inputs:
                raw = original.raw(values)
                base = torch.frombuffer(bytearray(raw), dtype=torch.float64) if raw else torch.empty(0, dtype=torch.float64)
                x = base.reshape(shape).clone()
                expected = getattr(torch.ops.aten, name).default(x)
                rows.append(original.run_positive(w, decoder, session, shape, values,
                                                  tuple(expected.stride()), bytes(expected.untyped_storage()), operation))
    assert len(rows) == 2380
    return rows, m["round"].finish(session, m["life"], decoder)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("repository", "build", "parent-build", "parent-source", "install-report", "output"):
        parser.add_argument("--" + name, type=lambda value: Path(value).absolute(), required=True)
    parser.add_argument("--composed-parent", action="store_true")
    parser.add_argument("--numeric-profile", default="preserve", choices=("preserve", "quiet"))
    a = parser.parse_args()
    assert not sys.flags.optimize
    a.output.mkdir(parents=True, exist_ok=False)
    report = {"schema": "heptatorch.f64-rounding-strided-qualification.v1", "status": "RUNNING",
              "canonical_credit": False, "full_rounding_declarations_complete": False}
    try:
        runtime = a.repository / "tools/current_runtime"
        modules = {name: load(runtime / name, "f64_rounding_" + str(i), pin)
                   for i, (name, pin) in enumerate(PINS.items())}
        helper = modules["opt_in_f64_unary_strided/qualify.py"]
        strided = modules["opt_in_round_strided/qualify.py"]
        rounding = modules["opt_in_rounding_f64/qualify.py"]
        frac = modules["opt_in_frac_f64/qualify.py"]
        project = load(HERE / "project.py", "f64_rounding_source")
        m = strided.dependencies(a.repository)
        build, bound = m["common"].admit_build(a.repository, a.build)
        parent_build, parent_bound = m["common"].admit_build(a.repository, a.parent_build)
        assert (a.parent_build / "runtime.hepta").read_bytes() == a.parent_source.read_bytes()
        source = project.profiled_source_report(
            a.parent_source.read_bytes(), (a.build / "runtime.hepta").read_bytes(), a.composed_parent, a.numeric_profile)
        watched = {str(runtime / path): pin for path, pin in PINS.items()}
        watched.update({str(runtime / path): pin for path, pin in strided.PINS.values()})
        for path in (Path(__file__), HERE / "project.py", HERE / "rounding.hepta", HERE / "source-contract.json",
                     a.parent_source, a.install_report):
            watched[str(path)] = sha(path.read_bytes())
        _, oracle_checks = m["prod"].observe(a.repository, a.output / "oracle", a.install_report, [])
        import torch
        w = m["prod"].load(a.repository / "tests/integer_tensor_review/wire/protocol.py", "f64_rounding_wire", m["prod"].WIRE)
        m["prod"].bind(a.repository / "tests/half_logical/native.py", m["prod"].OWNER)
        sys.path.insert(0, str(a.repository / "tests"))
        from half_logical.native import Memory
        save(a.output / "oracle-environment.json", oracle_environment(torch))
        captured = capture_layout_oracle(torch, a.output)
        rows, terminal, parent_terminal = operations(helper.layouts)(a, strided, rounding, m, w, Memory, captured)
        assert len(rows) == 640
        save(a.output / "strided-cases.json", {"cases": len(rows), "rows": rows,
                                               "terminal_counts": terminal, "parent_terminal_counts": parent_terminal})
        guards = controls(a, strided, rounding, helper, m, w, Memory, torch)
        save(a.output / "controls.json", guards)
        resources = operations(helper.exhaustion)(a, strided, rounding, m, w, Memory, torch)
        assert len(resources) == 4
        save(a.output / "resource-cases.json", {"rows": resources})
        old, dense_terminal = dense(a, rounding, frac, m, w, Memory, torch)
        save(a.output / "legacy-dense.json", {"cases": len(old), "rows": old, "terminal_counts": dense_terminal})
        assert m["common"].admit_build(a.repository, a.build)[0] == build
        assert m["common"].admit_build(a.repository, a.parent_build)[0] == parent_build
        assert all(path.read_bytes() == raw for path, raw in {**bound, **parent_bound}.items())
        assert all(sha(Path(path).read_bytes()) == digest for path, digest in watched.items())
        assert project.profiled_source_report(
            a.parent_source.read_bytes(), (a.build / "runtime.hepta").read_bytes(), a.composed_parent, a.numeric_profile) == source
        transports = []
        for path in sorted(a.output.rglob("transport.json")):
            actual = json.loads(path.read_bytes())
            expected = parent_build["native_sha256"] if path.parent.name.startswith("parent-") else build["native_sha256"]
            assert actual["exit_code"] == 0 and actual["responses_before_stdin_eof"] and actual["executable_sha256"] == expected
            transports.append({"directory": str(path.parent.relative_to(a.output)), "frames": actual["frames"],
                               "native_sha256": expected, "receipt_sha256": sha(path.read_bytes()),
                               "requests_sha256": sha((path.parent / "requests.frames.bin").read_bytes()),
                               "responses_sha256": sha((path.parent / "responses.frames.bin").read_bytes())})
        report.update(status="SCOPED_PASS", native_executed=True, pytorch_executed=True, source=source,
                      native_sha256=build["native_sha256"], parent_native_sha256=parent_build["native_sha256"],
                      oracle_checks=oracle_checks, strided_cases=len(rows),
                      strided_elements=sum(row["elements"] for row in rows),
                      newly_admitted_cases=sum(row["newly_admitted_layout"] for row in rows),
                      old_dense_cases=len(old), old_dense_elements=sum(row["elements"] for row in old),
                      controls=len(guards["rows"]), preserved_abs_boundary_cases=len(guards["abs_boundary_rows"]),
                      actual_resource_controls=len(resources), unchanged_word_kernels=True,
                      physical_and_logical_words_checked=True, inputs_unchanged=True,
                      outputs_survive_input_release=True, frames=sum(row["frames"] for row in transports),
                      input_pins=watched, transports=transports)
    except BaseException as error:
        report.update(status="FAIL", error=str(error), traceback=traceback.format_exc())
        raise
    finally:
        save(a.output / "qualification.json", report)
    print(json.dumps({key: report[key] for key in ("status", "strided_cases", "old_dense_cases",
          "actual_resource_controls", "preserved_abs_boundary_cases", "native_sha256", "frames")}, sort_keys=True))


if __name__ == "__main__":
    main()
