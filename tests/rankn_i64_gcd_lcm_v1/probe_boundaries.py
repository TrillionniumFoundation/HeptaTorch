#!/usr/bin/env python3
"""Isolate Torch MIN failures and compare every returned boundary value with native HIA."""
import argparse
import hashlib
import importlib.util
import json
import math
import os
import resource
from pathlib import Path
import subprocess
import sys
import traceback

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
MIN, MAX, MASK = -(1 << 63), (1 << 63)-1, (1 << 64)-1


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    value = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(value)
    return value


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def need(value, message):
    if not value:
        raise AssertionError(message)


def worker():
    resource.setrlimit(resource.RLIMIT_CORE, (0, 0))
    os.environ["ATEN_CPU_CAPABILITY"] = "avx2"
    for name in ("OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS"):
        os.environ[name] = "1"
    import torch
    need(torch.__version__ == "2.15.0+cpu" and
         torch.version.git_version == "d0f2af8b66b20da4baa50644c0cd3f887a2eae2e", "fixed Torch")
    torch.set_num_threads(1)
    item = json.loads(sys.stdin.buffer.read())
    left, right = torch.tensor(item["left"], dtype=torch.int64), torch.tensor(item["right"], dtype=torch.int64)
    value = getattr(torch, item["name"])(left, right)
    package = Path(torch.__file__).resolve().parent
    paths = [str(Path(torch.__file__).resolve()), str(Path(torch._C.__file__).resolve()),
             str(package / "lib/libtorch_cpu.so")]
    print(json.dumps(dict(value=value.item(), logical_hex=bytes(value.untyped_storage()).hex(),
        dtype=str(value.dtype), shape=list(value.shape), strides=list(value.stride()),
        torch_version=torch.__version__, torch_git=torch.version.git_version,
        cpu_capability=torch.backends.cpu.get_cpu_capability(), package_paths=paths),
        sort_keys=True), flush=True)


def scalar(value):
    return dict(dtype=2, width=8, shape=[], strides=[], offset=0, storage_elements=1,
                physical_hex=(value & MASK).to_bytes(8, "little").hex(), layout="dense")


def snapshot(value):
    raw = (value & MASK).to_bytes(8, "little").hex()
    return dict(shape=[], strides=[], offset=0, numel=1, dtype="torch.int64", width=8,
                logical_hex=raw, physical_hex=raw, storage_bytes=8, requires_grad=False,
                is_view=False, version=0, is_contiguous=True)


def signed_fallback(left, right, action):
    """Explicit safe signed-remainder policy only for upstream processes without a result."""
    def signed(value):
        value &= MASK
        return value - (1 << 64) if value >= (1 << 63) else value
    a, b = signed(abs(left)), signed(abs(right))
    while a != 0:
        remainder = abs(b) % abs(a)
        a, b = -remainder if b < 0 else remainder, a
    g = b
    if action == 1:
        return g & MASK
    if g == 0:
        return 0
    quotient = abs(left)//abs(g)
    if (left < 0) != (g < 0):
        quotient = -quotient
    return abs(signed(quotient * right)) & MASK


def main():
    if sys.argv[1:] == ["--worker"]:
        worker()
        return
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--python", type=Path, required=True)
    parser.add_argument("--binary", type=Path, required=True)
    parser.add_argument("--build-report", type=Path, required=True)
    parser.add_argument("--reference", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "use Python -I -S -B")
    args.output.mkdir(parents=True, exist_ok=False)
    reference = json.loads((args.reference / "report.json").read_bytes())
    reference_process = json.loads((args.reference / "process.json").read_bytes())
    identity = load(HERE / "reference_identity.py", "gcd_lcm_boundary_reference_identity")
    identity.check(args.reference, reference, reference_process)
    need(str(args.python.absolute()) == reference_process["command"][0], "same pinned reference interpreter")
    before = reference["package_files_before"]
    for name, item in before.items():
        raw = Path(name).read_bytes()
        need(len(raw) == item["bytes"] and sha(raw) == item["sha256"], "whole pinned core before boundary probes")
    binder = load(HERE / "build_binding.py", "gcd_lcm_boundary_cold_binder")
    build = binder.bind_build(args.build_report, args.binary)
    original = load(HERE / "qualify.py", "gcd_lcm_boundary_original_predicates")
    for name, digest in original.PINS.items():
        need(sha((ROOT / name).read_bytes()) == digest, "entire unchanged original helper")
    support = original.module(ROOT / "tests/rankn_i64_reduce/qualify.py", "gcd_lcm_boundary_native_run")
    wire = original.module(ROOT / "tests/differentiable_view_native_review/protocol.py", "gcd_lcm_boundary_wire")
    observe = original.module(ROOT / "tests/rankn_tensor/observer.py", "gcd_lcm_boundary_owner")
    pairs = [(MIN, b) for b in (MIN, MIN+1, -MAX, -3, -2, -1, 0, 1, 2, 3, MAX)]
    pairs += [(a, MIN) for a in (MIN+1, -3, -2, -1, 0, 1, 2, 3, MAX)]
    run = support.Run(wire, observe, args.binary.resolve(), args.output / "native-returned-and-signal-policy")
    rows = []
    try:
        for index, (left, right) in enumerate(pairs):
            results = []
            observed = []
            for action, name in ((1, "gcd"), (2, "lcm")):
                label = "%03d-%s" % (index, name)
                request = dict(left=left, right=right, name=name)
                argv = [str(args.python.absolute()), "-I", "-B", str(Path(__file__).resolve()), "--worker"]
                encoded = (json.dumps(request, sort_keys=True)+"\n").encode()
                timed_out = False
                try:
                    process = subprocess.run(argv, input=encoded, capture_output=True, timeout=30)
                    stdout, stderr, code = process.stdout, process.stderr, process.returncode
                except subprocess.TimeoutExpired as error:
                    stdout, stderr, code = error.stdout or b"", error.stderr or b"", None
                    timed_out = True
                (args.output / (label+".request.json")).write_bytes(encoded)
                (args.output / (label+".stdout")).write_bytes(stdout)
                (args.output / (label+".stderr")).write_bytes(stderr)
                process_record = dict(argv=argv, request=request, exit_code=code, timed_out=timed_out,
                    stdout_EOF=not timed_out, stderr_EOF=not timed_out,
                    stdout_sha256=sha(stdout), stderr_sha256=sha(stderr),
                    stdout_bytes=len(stdout), stderr_bytes=len(stderr))
                need(not timed_out and code in (0, -8), "only actual normal return or retained SIGFPE is classified")
                if code == 0:
                    actual = json.loads(stdout)
                    need(stderr == b"" and set(actual["package_paths"]) == set(before) and
                         actual["torch_version"] == reference["torch_version"] and
                         actual["torch_git"] == reference["torch_git"] and
                         actual["cpu_capability"] == "AVX2", "same actual pinned core and CPU dispatch")
                    process_record["actual_Torch"] = actual
                else:
                    process_record["upstream_signal"] = "SIGFPE"
                    process_record["numerical_parity_qualified"] = False
                expected = snapshot(actual["value"] if code == 0 else signed_fallback(left, right, action))
                results.append(dict(action=action, name=name, status="success", default=expected,
                    explicit_contiguous=expected, default_strides_differ_from_contract=False))
                observed.append(process_record)
                (args.output / (label+".process.json")).write_text(json.dumps(process_record, indent=2, sort_keys=True)+"\n")
            recipe = dict(id="extra-boundary-%03d" % index, rank=0, mode="extra-layout",
                          pattern="extrema", relation="independent", left=scalar(left), right=scalar(right))
            boundary_reference = dict(input=recipe, left=snapshot(left), right=snapshot(right),
                results=results, shared_storage=False, same_tensor=False, readonly_operands=True)
            native = original.numerical_case(run, boundary_reference, support)
            for item, result in zip(observed, native["outputs"]):
                item["native_logical_hex"] = result["logical_hex"]
                item["native_matches_declared_boundary_expected_value"] = True
                if item["exit_code"] == 0:
                    item["native_matches_returned_Torch"] = item["actual_Torch"]["logical_hex"] == result["logical_hex"]
                else:
                    item["native_matches_returned_Torch"] = None
            rows.append(dict(pair=[left, right], observations=observed, native=native))
            with (args.output / "observations.jsonl").open("a") as stream:
                stream.write(json.dumps(rows[-1], sort_keys=True)+"\n")
        run.finish()
        need(binder.bind_build(args.build_report, args.binary) == build, "complete native image unchanged")
        for name, item in before.items():
            raw = Path(name).read_bytes()
            need(len(raw) == item["bytes"] and sha(raw) == item["sha256"], "whole pinned core after boundary probes")
        flat = [item for row in rows for item in row["observations"]]
        report = dict(schema="heptatorch.i64-gcd-lcm.boundary-survey.v1",
            status="PASS_RETURNED_TORCH_BOUNDARY_VALUES_WITH_ISOLATED_SIGNALS",
            pairs=len(pairs), calls=len(flat), native_executed=True,
            native_boundary_cases_passed=len(pairs),
            actual_Torch_normal_returns=sum(item["exit_code"] == 0 for item in flat),
            actual_Torch_SIGFPE=sum(item["exit_code"] == -8 for item in flat),
            returned_Torch_mismatches=sum(item.get("native_matches_returned_Torch") is False for item in flat),
            full_boundary_Torch_parity_qualified=False, full_pytorch_rewrite_complete=False,
            original_numerical_Owner_Storage_Version_assertions_retained=True,
            reference_report_sha256=sha((args.reference / "report.json").read_bytes()),
            build=build, source_sha256=sha(Path(__file__).read_bytes()))
        (args.output / "report.json").write_text(json.dumps(report, indent=2, sort_keys=True)+"\n")
        print(json.dumps(report, sort_keys=True), flush=True)
    except BaseException:
        child_exit = run.failure()
        (args.output / "failure.json").write_text(json.dumps(dict(completed=len(rows), child_exit=child_exit,
            traceback=traceback.format_exc()), indent=2, sort_keys=True)+"\n")
        raise


if __name__ == "__main__":
    main()
