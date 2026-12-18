"""Execute both source-only CLIs under the unchanged original source runner."""
import argparse
import hashlib
import json
from pathlib import Path
import sys
import traceback
import types


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--parent", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    here = Path(__file__).resolve().parent
    original = here / "basis-process.py"
    raw = original.read_bytes()
    assert hashlib.sha256(raw).hexdigest() == "4dda72e64ea008a16e8c8929bbcf1bda71ae50c071bf29ad5c8ddb13b4eace8e"
    runner = types.ModuleType("unchanged_source_process_runner")
    runner.__file__ = str(original)
    exec(compile(raw, str(original), "exec", dont_inherit=True, optimize=0), runner.__dict__)
    runner.need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
                and __debug__ and not sys.flags.optimize and sys.version_info[:3] == (3, 12, 16), "actual isolated exact CPython 3.12.16")
    python = Path(sys.executable).resolve(strict=True)
    python_record = runner.snapshot(python)
    runner.need(python_record["bytes"] == 13363368 and python_record["sha256"] == "ffa91f4fb142089dcfe1b2b874ce8641ef1a6f55c2505b8a81ca687ed7b8e796", "the actual fixed Python executable")
    output = args.output.absolute()
    runner.need(output.parent.resolve(strict=True) == output.parent and not output.exists(), "fresh independent evidence directory")
    output.mkdir()
    paths = sorted(p for p in here.rglob("*") if p.is_file()) + [args.parent.absolute(), python]
    before = {str(p): runner.snapshot(p) for p in paths}
    runner.write(output / "executed.py", Path(__file__).read_bytes())
    failed = False
    report = dict(status="FAIL_PUBLIC60029_SOURCE_EXECUTION", compiler_executed=False, native_executed=False, Torch_executed=False)
    try:
        source = runner.process([python, "-I", "-S", "-B", here / "source.py", "--parent", args.parent.absolute(), "--output", output / "source"], here, output / "process-source")
        source_report = json.loads((output / "source/report.json").read_bytes())
        runner.need(source_report["status"] == "PASS_PUBLIC60029_NOALIAS_SOURCE_RELATION_AND_ORIGINAL_STATIC_GATES_ONLY", "actual original whole-source gates passed")
        controls = runner.process([python, "-I", "-S", "-B", here / "controls.py", "--producer", here / "source.py", "--parent", args.parent.absolute(), "--candidate", output / "source/aggregate.hepta", "--output", output / "controls"], here, output / "process-controls")
        control_report = json.loads((output / "controls/report.json").read_bytes())
        runner.need(control_report["status"] == "PASS_PUBLIC60029_SOURCE_AND_CAPABILITY_PROVENANCE_CONTROLS_ONLY"
                    and control_report["positive_cases"] == 1 and control_report["required_refusals"] == 11, "actual full capability/source controls passed")
        after = {str(p): runner.snapshot(p) for p in paths}
        runner.need(before == after, "all complete input bytes and physical identities are unchanged")
        report.update(status="PASS_PUBLIC60029_SOURCE_EXECUTION_AND_ORIGINAL_STATIC_GATES_ONLY", source_process=source,
                      controls_process=controls, source=source_report["source"], inputs_before=before, inputs_after=after,
                      all_inputs_unchanged=True, original_process_function_unchanged=True, interpreter=python_record,
                      complete_source_report=runner.snapshot(output / "source/report.json"), complete_controls_report=runner.snapshot(output / "controls/report.json"),
                      actual_two_cold_admitted=False, full_original35_qualified=False, numerical_qualification_transferred=False)
    except BaseException:
        failed = True
        report.update(error=traceback.format_exc(), inputs_before=before)
    runner.write(output / "report.json", runner.encoded(report))
    print(json.dumps(dict(status=report["status"], report=runner.snapshot(output / "report.json")), sort_keys=True), flush=True)
    return int(failed)


if __name__ == "__main__": raise SystemExit(main())
