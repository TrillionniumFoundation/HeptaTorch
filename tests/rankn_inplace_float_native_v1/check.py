"""Execute whole-source inverses and the complete literal model without native or Torch."""
import argparse
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import traceback

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("float_source_complete_adapter", HERE / "adapter.py")
a = importlib.util.module_from_spec(spec)
spec.loader.exec_module(a)
c = a.c


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--float-reference", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    c.need(sys.flags.isolated and sys.flags.dont_write_bytecode and __debug__, "isolated source-only complete reader")
    args.output.mkdir(parents=True, exist_ok=False)
    before = {str(path): c.identity(path) for path in sorted(a.source_paths())}
    try:
        native, native_proof = a.derive_native()
        replay, replay_proof = a.derive_replay()
        binder = c.load(HERE / "binding.py", "float_source_cold_derivation")
        cold_routines, cold_proof = binder.routines(binder.profiles()["noad"])
        # Execute the complete original cold-reader derivation, not native admission.
        candidate, cold_inverse = cold_routines.derive(c.ROOT / cold_routines.ORIGINAL, c.ROOT,
            [Path("/not-executed-source-only") / name for name in binder.profiles()["noad"]["ancestors"]])
        resource, resource_proof = c.load(HERE / "resource.py", "float_source_resource_inverse").derive()
        for kind in ("native", "pure", "build-admission"):
            profile = resource.limits(kind)
            c.need(profile["startup_disk_bytes"] == 900000000 and profile["disk_reserve_bytes"] == 512 << 20
                   and profile["startup_memory_bytes"] == 2 << 30 and profile["memory_reserve_bytes"] == 512 << 20
                   and profile["group_output_cap_bytes"] == 256 << 20 and profile["stop_before_group_bytes"] == 224 << 20
                   and profile["timeout_seconds"] == 3600, "every original numeric resource boundary unchanged")
        floating = c.load(HERE / "literal_reference.py", "float_source_complete_literal_model")
        rows, model = floating.read(args.float_reference, c.ROOT)
        c.need(len(rows) == 206 and model["selected_noad_calls"] == 412 and model["excluded_AD_rows"] == 32,
               "all actual noAD records and every explicitly excluded original AD row")
        c.save(args.output / "complete-literal-model.json", model)
        helpers = []
        for filename in ("capture.py", "replay.py", "resource.py", "observe_build.py"):
            command = [sys.executable, "-I", "-S", "-B", str(HERE / filename), "--help"]
            done = subprocess.run(command, stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=60, check=False)
            (args.output / (filename + ".stdout")).write_bytes(done.stdout)
            (args.output / (filename + ".stderr")).write_bytes(done.stderr)
            row = dict(argv=command, exit_code=done.returncode, stdout=c.identity(args.output / (filename + ".stdout")),
                stderr=c.identity(args.output / (filename + ".stderr")), captured_both_complete_streams=True)
            helpers.append(row)
            c.need(done.returncode == 0 and done.stdout and not done.stderr, (filename, "real full CLI help and complete streams"))
        for path in HERE.glob("*.py"):
            compile(path.read_bytes(), str(path), "exec", dont_inherit=True, optimize=0)
        c.need(before == {str(path): c.identity(path) for path in sorted(a.source_paths())}, "all source inputs unchanged")
        report = dict(schema="heptatorch.inplace-float.whole-source-check.v1",
            status="PASS_COMPLETE_SOURCE_INVERSES_AND_FULL_LITERAL_MODEL_ONLY", source_inputs=before,
            complete_native_derivation=native_proof, complete_pure_derivation=replay_proof,
            complete_cold_template_derivation=cold_proof, complete_cold_reader_inverse=cold_inverse,
            complete_outer_resource_inverse=resource_proof, actual_cli_help=helpers,
            full_literal_model=dict(path=str(args.output / "complete-literal-model.json"), **c.identity(args.output / "complete-literal-model.json")),
            planned_native_cases=836, planned_matching_calls=1672, planned_sessions=839,
            all_original630_cases_preserved=True, noAD_rows=206, excluded_AD_rows=32,
            runtime_qualified=False, physical_reference_admission="BLOCKED",
            complete_build_admission_executed=False, native_executed=False, actual_Torch_executed=False)
        c.save(args.output / "report.json", report)
        print(json.dumps({key: report[key] for key in ("status", "planned_native_cases", "planned_matching_calls", "planned_sessions")}, sort_keys=True))
    except BaseException:
        c.save(args.output / "failure.json", dict(status="FAIL_SOURCE_CHECK_RETAINED", source_inputs=before, traceback=traceback.format_exc()))
        raise


if __name__ == "__main__":
    main()
