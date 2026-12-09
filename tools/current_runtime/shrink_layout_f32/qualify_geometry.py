#!/usr/bin/env python3
"""Execute all 384 F32 Shrink layout/first-backward cases against fixed Torch.

This is an additional geometry gate. It does not transfer the original 1216-case
component result, any other activation result, or complete PyTorch acceptance.
"""
import argparse
import hashlib
import importlib.util
import json
import math
from pathlib import Path
import runpy
import struct
import sys
import traceback

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
HELPERS = "9f5996a4020a146b441ecdc4340f3c9b88ffca2bb3abca42f421cfed359496e7"
COMMON = "4e39fabfcdf2975b40f024420163e1af02926e98b17f9de1b95c68353ed95b8b"
CUSTODY = "fa91a644b8743493ed6ed8f29da966494983cf5eed7300faa715ee4e08c7212e"
ORACLE = "ef8fe89aa7dbff4ee03f9d5762d2736a3648d9e48e97ad5df7bec615676f04ae"


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def need(value, message):
    if not value:
        raise AssertionError(message)


def dump(path, value):
    path.write_text(json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + "\n")


def load(path, name, expected=None):
    raw = path.read_bytes()
    need(expected is None or sha(raw) == expected, "frozen support identity: " + str(path))
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), module.__dict__)
    return module


def helpers():
    module = load(ROOT / "tools/current_runtime/empty_saved_view_lifetime/qualify.py",
                  "shrink_layout_frozen_capture", HELPERS)
    return module, module.helpers()


def packed(words):
    return struct.pack("<%dI" % len(words), *words)


def reference(torch, case):
    def tensor(values):
        if not values:
            return torch.empty((0,), dtype=torch.float32)
        return torch.frombuffer(bytearray(packed(values)), dtype=torch.float32).clone()
    def logical(value):
        return value.detach().contiguous().reshape(-1).view(torch.uint8).numpy().tobytes().hex()
    root = tensor(case["storage_words"]).requires_grad_()
    value = root.as_strided(case["shape"], case["strides"], case["offset"])
    value.retain_grad()
    seed = tensor(case["seed_words"]).as_strided(case["shape"], case["seed_strides"])
    function = torch.nn.functional.hardshrink if case["kind"] == 0 else torch.nn.functional.softshrink
    alpha = struct.unpack("<d", struct.pack("<Q", case["lambda_binary64"]))[0]
    result = function(value, lambd=alpha)
    result.backward(seed, retain_graph=True)
    need(logical(root) == packed(case["storage_words"]).hex() and root._version == value._version == 0,
         "reference preserves the original root and version")
    return dict(index=case["index"], output=logical(result), physical=bytes(result.untyped_storage()).hex(),
        strides=list(result.stride()), root_gradient=logical(root.grad), retained_gradient=logical(value.grad),
        input_version=value._version, result_version=result._version, result_storage_offset=result.storage_offset(),
        storage_bytes=result.untyped_storage().nbytes(), dtype=str(result.dtype), requires_grad=result.requires_grad,
        fresh_storage=result.untyped_storage()._cdata != root.untyped_storage()._cdata)


def run_case(case, expected, native, ctx):
    wire, prod, count, life, memory, old = (ctx[k] for k in ("wire", "prod", "count", "life", "Memory", "old"))
    n, shape = math.prod(case["shape"]), tuple(case["shape"])
    native.phase = "case-%04d" % case["index"]
    initial = life.counts(native.owner(), memory)
    root_raw = packed(case["storage_words"])
    root = prod.create(wire, native, 0, (len(case["storage_words"]),), root_raw, 1)
    root_meta = prod.meta(wire, native, root)
    value = native.run([old.view_packet(wire, root, shape, case["strides"], case["offset"])])[0]["value"]
    value_meta = prod.meta(wire, native, value)
    need(native.run([(93, value)])[0]["value"] == 1, "retain the public input view")
    result = native.run([(3, 65546 + case["kind"], value, case["lambda_binary64"])])[0]["value"]
    meta = prod.meta(wire, native, result)
    physical, node = prod.physical(native, memory, result, meta)
    logical = native.run([(98, result, 0, n)])[0]
    seed_root = prod.create(wire, native, 0, (len(case["seed_words"]),), packed(case["seed_words"]), 0)
    seed = native.run([old.view_packet(wire, seed_root, shape, case["seed_strides"], 0)])[0]["value"]
    need(native.run([(29, result, seed)])[0]["value"] == 1, "actual first backward")
    root_gradient = native.run([(11, root)])[0]
    retained = native.run([(91, value)])[0]["value"]
    retained_meta = prod.meta(wire, native, retained)
    retained_physical, retained_node = prod.physical(native, memory, retained, retained_meta)
    retained_logical = native.run([(98, retained, 0, n)])[0]
    checks = dict(
        logical_words=logical["value"] == n and logical["payload"].hex() == expected["output"],
        physical_words=physical.hex() == expected["physical"],
        output_strides=meta["strides"][:meta["rank"]] == expected["strides"],
        shape=meta["rank"] == len(shape) and meta["shape"][:meta["rank"]] == list(shape) and meta["numel"] == n,
        metadata=meta["storage_bytes"] == expected["storage_bytes"] and meta["storage_offset"] == 0
            and meta["version"] == expected["result_version"] == 0 and meta["requires_grad"] == 1
            and expected["requires_grad"] and node[72] == 0 and node[5] == 67 + case["kind"],
        fresh_storage=expected["fresh_storage"] and meta["storage_id"] not in (root_meta["storage_id"], value_meta["storage_id"])
            and meta["version_id"] not in (root_meta["version_id"], value_meta["version_id"]),
        root_gradient=root_gradient["value"] == len(case["storage_words"])
            and root_gradient["payload"].hex() == expected["root_gradient"],
        retained_gradient=retained_logical["value"] == n and retained_logical["payload"].hex() == expected["retained_gradient"]
            and retained_physical == retained_logical["payload"] and retained_meta["requires_grad"] == 0
            and retained_node[72] == 0,
        source_unchanged=prod.meta(wire, native, root) == root_meta
            and prod.meta(wire, native, value) == value_meta and prod.physical(native, memory, root, root_meta)[0] == root_raw,
    )
    released = native.run([(41, h) for h in (retained, result, seed, seed_root, value, root)])
    checks["all_releases"] = all(row["value"] == 1 for row in released)
    terminal = life.counts(native.owner(), memory)
    life.assert_results(initial, terminal, 0)
    return dict(index=case["index"], checks=checks, passed=all(checks.values()), native_strides=meta["strides"][:meta["rank"]],
        output_hex=logical["payload"].hex(), physical_hex=physical.hex(), root_gradient_hex=root_gradient["payload"].hex(),
        retained_gradient_hex=retained_logical["payload"].hex(), terminal_counts=terminal)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--build", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    need(sys.flags.isolated and not sys.flags.optimize and Path.cwd().resolve() == ROOT, "isolated real repository process")
    args.build = args.build.resolve(strict=True)
    args.output = args.output.absolute()
    args.output.mkdir(parents=True, exist_ok=False)
    rows, processes = [], []
    native = None
    try:
        fixture = load(HERE / "fixtures.py", "shrink_geometry_fixtures")
        common = load(ROOT / "tools/current_runtime/unified_cpu/qualify.py", "shrink_geometry_build", COMMON)
        built, build_inputs = common.admit_build(ROOT, args.build)
        q, ctx = helpers()
        cases = fixture.cases()
        dump(args.output / "cases.json", cases)
        watched = {p: p.read_bytes() for p in (HERE / "fixtures.py", Path(__file__).resolve(),
            ROOT / "tests/pinned_reference_custody.py", ROOT / "tests/pytorch_oracle.py",
            ROOT / "compatibility/pytorch-oracle-lock.json", ROOT / "compatibility/upstream-lock.json",
            ROOT / "build/pytorch-install.json", ROOT / "build/pytorch-reference-support-install.json")}
        watched.update(build_inputs)
        for module in (q, common, *ctx["modules"]):
            p = Path(module.__file__).resolve(); watched[p] = p.read_bytes()
        snapshots = args.output / "source-inputs"; snapshots.mkdir()
        source_rows = {}
        for path, raw in watched.items():
            target = snapshots / sha(raw)
            if not target.exists(): target.write_bytes(raw)
            source_rows[str(path)] = dict(bytes=len(raw), sha256=sha(raw), snapshot=str(target.relative_to(args.output)))
        dump(args.output / "source-inputs.json", source_rows)
        custody = load(ROOT / "tests/pinned_reference_custody.py", "shrink_geometry_custody", CUSTODY)
        support = ROOT / "tests/pytorch_oracle.py"
        need(sha(support.read_bytes()) == ORACLE, "original oracle code")
        capsule = args.output / "reference-capsule"; capsule.mkdir()
        capture = custody.begin_torch_capture(capsule)
        saved_argv = sys.argv
        try:
            sys.argv = [str(support), str(args.output / "NO_NATIVE_REFERENCE"), str(args.output / "oracle-error.json"),
                        str(ROOT / "compatibility/pytorch-oracle-lock.json")]
            oracle = runpy.run_path(str(support), run_name="shrink_geometry_fixed_reference")
        finally:
            sys.argv = saved_argv
            custody.finish_torch_capture(capture)
        torch, provenance = oracle["torch"], oracle["PROVENANCE"]
        need(provenance["status"] == "PASS" and len(provenance["checks"]) == 11
             and all(provenance["checks"].values()) and torch.get_num_threads() == 1
             and torch.backends.cpu.get_cpu_capability() == "AVX2", "all original strict reference predicates")
        dump(args.output / "oracle-provenance.json", provenance)
        receipt = custody.record_reference(ROOT, capsule, torch, provenance, False)
        wheel = custody.capture_wheel_entities(ROOT, capsule, receipt["actual_process"])
        refs = [reference(torch, case) for case in cases]
        dump(args.output / "reference.json", refs)
        owners = q.Owners(args.output); Capture = q.capture_session_class(ctx["wire"])
        for start in range(0, len(cases), 32):
            directory = args.output / ("native-%03d" % (start // 32))
            native = Capture(args.build / "heptatorch", directory, owners)
            ctx["count"].initialize(ctx["prod"], ctx["wire"], native, ctx["Memory"], ctx["life"])
            for case, expected in zip(cases[start:start + 32], refs[start:start + 32]):
                dump(args.output / "current-case.json", case)
                rows.append(run_case(case, expected, native, ctx))
            native.phase = "terminal-public-audit"
            need(native.run([(53,)])[0]["value"] == 1, "final public owner audit")
            native.finish()
            processes.append(dict(directory=directory.name, pid=native.pid, frames=native.frames,
                start=start, count=min(32, len(cases) - start), files={p.name: sha(p.read_bytes()) for p in directory.iterdir()}))
            native = None
            dump(args.output / "partial-results.json", rows)
            print(json.dumps(dict(completed=len(rows), total=len(cases), mismatches=sum(not r["passed"] for r in rows))), flush=True)
        custody.finish_wheel_entities(wheel, custody.actual_process(Path(__file__).resolve()))
        need(all(p.read_bytes() == raw for p, raw in watched.items()), "all source/build inputs unchanged")
        dump(args.output / "results.json", rows)
        dump(args.output / "processes.json", processes)
        dump(args.output / "owner-manifest.json", owners.records)
        mismatches = [r["index"] for r in rows if not r["passed"]]
        report = dict(schema="heptatorch.shrink-geometry384.v1", status="FAIL" if mismatches else "PASS_SHRINK_GEOMETRY384",
            cases=len(rows), mismatches=mismatches, source_sha256=built["source_sha256"], native_sha256=built["native_sha256"],
            functions=built["functions"], actual_processes=len(processes), frames=sum(p["frames"] for p in processes),
            original_eleven_reference_checks=True, installed_wheel_custody_verified=True,
            derivative_order=1, full_pytorch_rewrite_complete=False, original1216_result_transferred=False,
            files={name: sha((args.output / name).read_bytes()) for name in
                ("cases.json", "reference.json", "results.json", "processes.json", "owner-manifest.json", "source-inputs.json", "oracle-provenance.json")})
        dump(args.output / "report.json", report)
        print(json.dumps(report, sort_keys=True), flush=True)
        return 1 if mismatches else 0
    except BaseException:
        if native is not None:
            try: native.finish()
            except BaseException: pass
        dump(args.output / "failure.json", dict(status="FAIL", completed=len(rows), traceback=traceback.format_exc()))
        raise


if __name__ == "__main__":
    raise SystemExit(main())
