#!/usr/bin/env python3
"""Execute the actual HIA image against the explicit finite no-MIN Torch successor."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import sys
import time
import traceback
from types import SimpleNamespace

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    return result


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def need(condition, message):
    if not condition:
        raise AssertionError(message)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--binary", type=Path, required=True)
    parser.add_argument("--build-report", type=Path, required=True)
    parser.add_argument("--reference", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "use Python -I -S -B")
    original = load(HERE / "qualify.py", "gcd_lcm_full_original_numeric_owner_predicates")
    inputs = load(HERE / "focused_cases.py", "gcd_lcm_explicit_no_min_inputs")
    for name, digest in original.PINS.items():
        need(sha((ROOT / name).read_bytes()) == digest, "unchanged original helper: " + name)
    wire = original.module(ROOT / "tests/differentiable_view_native_review/protocol.py", "gcd_lcm_focused_wire")
    observe = original.module(ROOT / "tests/rankn_tensor/observer.py", "gcd_lcm_focused_owner")
    support = original.module(ROOT / "tests/rankn_i64_reduce/qualify.py", "gcd_lcm_focused_original_run")
    binding = load(HERE / "build_binding.py", "gcd_lcm_focused_complete_cold_binding")
    args.binary, args.build_report = args.binary.resolve(), args.build_report.resolve()
    build = binding.bind_build(args.build_report, args.binary)
    reference_raw = (args.reference / "observations.jsonl").read_bytes()
    report = json.loads((args.reference / "report.json").read_bytes())
    process = json.loads((args.reference / "process.json").read_bytes())
    identity = load(HERE / "reference_identity.py", "gcd_lcm_focused_actual_reference_identity")
    identity.check(args.reference, report, process)
    need(report["status"] == "PASS_FOCUSED_I64_GCD_LCM_ACTUAL_TORCH" and
         report["observations_sha256"] == sha(reference_raw), "actual focused reference")
    need(process["collector_sha256"] == sha((HERE / "collect_focused.py").read_bytes()),
         "exact focused reference collector")
    for name, expected in report["sources"].items():
        need(sha((HERE / name).read_bytes()) == expected, "every reference producer unchanged")
    rows = [json.loads(line) for line in reference_raw.splitlines()]
    need([row["input"] for row in rows] == inputs.cases() and
         report["cases"] == len(rows) and report["cases_sha256"] == inputs.digest(inputs.cases()),
         "complete explicit focused population")
    need(json.loads((args.reference / "process.stdout").read_bytes().splitlines()[-1]) == report,
         "actual reference stdout agrees with report")
    args.output.mkdir(parents=True, exist_ok=False)
    runs, active, completed = [], None, 0
    began = time.monotonic()
    sources = {str(p.relative_to(ROOT)): sha(p.read_bytes())
               for p in sorted(HERE.glob("*.py"))}
    sources.update(original.PINS)
    base_identity = dict(build=build, reference_report_sha256=sha((args.reference / "report.json").read_bytes()),
                         reference_observations_sha256=sha(reference_raw), sources=sources)
    (args.output / "inputs.json").write_text(json.dumps(base_identity, indent=2, sort_keys=True)+"\n")

    def finish():
        active.finish()
        runs.append(dict(name=active.path.name, frames=active.session.frames,
                         exit_code=active.session.exit_code, rollback_bytes=active.rollback_bytes,
                         readonly_bytes=active.readonly_bytes, owners=len(active.owners)))

    try:
        with (args.output / "results.jsonl").open("x") as stream:
            for start in range(0, len(rows), 16):
                active = support.Run(wire, observe, args.binary, args.output / ("batch-%03d" % (start//16)))
                for row in rows[start:start+16]:
                    result = original.numerical_case(active, row, support)
                    stream.write(json.dumps(result, sort_keys=True)+"\n")
                    completed += 1
                finish()
                active = None
                stream.flush()
                print(json.dumps(dict(completed=completed, total=len(rows))), flush=True)
        samples = {row["input"]["original_case_id"]: row for row in rows}
        active = support.Run(wire, observe, args.binary, args.output / "lifecycle")
        for rank in (0, 5, 64):
            original.lifetime_case(active, samples["r%02d-shared-alias-mixed" % rank], support)
        original.chain_cases(active, samples["r64-permuted-wrap"])
        original.refusal_cases(active, samples)
        final = observe.Memory(active.owner("focused-final", True)["bytes"])
        need(final.live_tensor_count() == 0 and not final.geometry_holds(), "no remaining public or geometry owner")
        finish()
        active = None
        limited = SimpleNamespace(packet=wire.packet, parse=wire.parse, Payload=wire.Payload,
            reference=wire.reference, Session=lambda binary, directory: wire.Session(
                binary, directory=directory, address_limit=56 << 20))
        active = support.Run(limited, observe, args.binary, args.output / "resource")
        original.resource_case(active, rows[0])
        finish()
        active = None
        need(binding.bind_build(args.build_report, args.binary) == build, "all native source/products unchanged")
        for name, expected in sources.items():
            need(sha((ROOT / name).read_bytes()) == expected, "all test producers unchanged")
        result = dict(schema="heptatorch.i64-gcd-lcm.focused-actual.v1",
            status="PASS_FINITE_I64_GCD_LCM_ACTUAL_TORCH_NATIVE_OWNER_LIFETIME",
            cases=completed, calls=sum(len(row["results"]) for row in rows),
            native_executed=True, real_Torch_executed_separately=True,
            all_original_numeric_physical_owner_and_rollback_predicates_retained=True,
            minimum_int64_excluded_from_Torch_parity=True, original_full_reference_SIGFPE_preserved=True,
            general_dtype_device_contract_qualified=False, full_pytorch_rewrite_complete=False,
            frames=sum(run["frames"] for run in runs), runs=runs, identity=base_identity,
            elapsed_seconds=time.monotonic()-began)
        (args.output / "report.json").write_text(json.dumps(result, indent=2, sort_keys=True)+"\n")
        print(json.dumps(result, sort_keys=True), flush=True)
    except BaseException:
        child_exit = active.failure() if active is not None else None
        failure = dict(status="FAIL_FOCUSED_I64_GCD_LCM", completed=completed, child_exit=child_exit,
                       traceback=traceback.format_exc(), identity=base_identity)
        (args.output / "failure.json").write_text(json.dumps(failure, indent=2, sort_keys=True)+"\n")
        raise


if __name__ == "__main__":
    main()
