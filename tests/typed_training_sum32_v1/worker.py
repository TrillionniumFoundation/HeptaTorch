"""Execute one unchanged original SumCase in a fresh host process."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import sys
import traceback

ROOT = Path(__file__).resolve().parents[2]
ORIGINAL = ROOT / "tests/current_runtime_legacy/sum32.py"
ORIGINAL_SHA = "7cec93c961401e5013ea4e2b1b2cf227ba18a91bf5ae06d4fd75e15520ecabca"

def need(ok, message):
    if not ok:
        raise ValueError(message)

def sha(raw):
    return hashlib.sha256(raw).hexdigest()

def load(path, name, expected=None):
    raw = path.read_bytes()
    need(expected is None or sha(raw) == expected, "complete original module: " + str(path))
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), module.__dict__)
    return module

def dump(path, value):
    with Path(path).open("x") as stream:
        json.dump(value, stream, sort_keys=True, indent=2, allow_nan=False)
        stream.write("\n")

class ReadAdapter:
    def __init__(self, original):
        self.original = original
    def read(self, path, expected=None):
        raw = self.original.bind(path, None if expected is None else expected.get("sha256"))
        if expected is not None and "bytes" in expected:
            need(len(raw) == expected["bytes"], "complete expected input length")
        return raw
    def json(self, path, expected=None):
        return json.loads(self.read(path, expected))
    def recheck(self):
        need(self.original.recheck() == [], "all complete original inputs unchanged")
        return self.original.rows

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("build-directory", "profile", "original-source", "parent-source", "reference-source", "reference", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    parser.add_argument("--expected-build-sha256", required=True)
    parser.add_argument("--case-index", type=int, required=True)
    args = parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "isolated original assertions enabled")
    need(0 <= args.case_index < 32, "one exact original case index")
    out = args.output.resolve()
    out.mkdir(parents=True, exist_ok=False)
    original = load(ORIGINAL, "training_sum32_unchanged_worker", ORIGINAL_SHA)
    inputs = original.Inputs()
    state = dict(schema="heptatorch.typed-training.original-sum32-child.v1", status="FAIL",
                 index=args.case_index, original_worker_sha256=ORIGINAL_SHA,
                 original_SumCase_unchanged=True, original_reference_admitter_unchanged=True,
                 full_population_qualification=False, fresh_Torch_executed=False)
    code = 1
    try:
        inputs.bind(Path(__file__))
        inputs.bind(ORIGINAL, ORIGINAL_SHA)
        binding_path = ROOT / "tests/typed_training_v1/binding.py"
        inputs.bind(binding_path)
        binding = load(binding_path, "training_sum32_complete_build")
        before = binding.admit(args.build_directory, args.expected_build_sha256, ReadAdapter(inputs))
        dump(out / "build-before.json", before)
        binary = args.profile / "heptatorch"
        source = args.profile / "runtime.hepta"
        inputs.bind(binary, binding.IMAGE)
        inputs.bind(source, binding.SOURCE)
        need(binary.stat().st_ino != (args.build_directory / "heptatorch").stat().st_ino,
             "independent physical native execution copy")
        replay, reader, owner, observer = original.admit_sources(args, out, inputs, 2210)
        reference, contract, admission = original.admit_reference(args, out, inputs, reader)
        need(len(contract["cases"]) == len(reference["rows"]) == 32, "entire original population admitted")
        parent = original.load(args.parent_source / "vendor/replay_direct_view14.py", "training_sum32_original_case")
        observer.configure(owner, binding.SOURCE, binding.IMAGE, 2210)
        Case = replay.case_class(parent, owner)
        index = args.case_index
        spec, row = contract["cases"][index], reference["rows"][index]
        need(spec["index"] == index, "unchanged original ordered case")
        run_args = argparse.Namespace(binary=binary, source=source,
                                      protocol=args.parent_source / "vendor/protocol.py")
        case = Case(run_args, observer, reference, row, spec, out / "case")
        result = case.run()
        need(result["index"] == index and result["status"] == "PASS"
             and len(result["completed_reference_events"]) == len(row["events"]),
             "entire original case and every reference event passed")
        transport = json.loads((out / "case/raw/transport.json").read_bytes())
        need(transport["exit_code"] == 0 and transport["stdout_eof"] and transport["stderr_eof"]
             and transport["stderr_bytes"] == transport["extra_stdout_bytes"] == 0
             and not transport["forced_cleanup"] and transport["cleanup_errors"] == []
             and transport["executable_sha256"] == binding.IMAGE, "original complete native EOF")
        after = binding.admit(args.build_directory, args.expected_build_sha256, ReadAdapter(inputs))
        need(before == after, "entire original build and inputs stable through case execution")
        dump(out / "build-after.json", after)
        state.update(status="PASS_ONE_COMPLETE_ORIGINAL_SUM32_CASE", source_sha256=binding.SOURCE,
                     native_sha256=binding.IMAGE, actual_build_sha256=args.expected_build_sha256,
                     original_case_report_sha256=sha((out / "case/report.json").read_bytes()),
                     original_transport_sha256=sha((out / "case/raw/transport.json").read_bytes()),
                     original_reference_admission=admission, native_executed=True)
        code = 0
    except BaseException as error:
        state["error"] = dict(type=type(error).__name__, message=str(error), traceback=traceback.format_exc())
    finally:
        errors = inputs.recheck()
        state.update(all_inputs_unchanged=not errors, input_recheck_errors=errors, checked_inputs=inputs.rows)
        if errors:
            state["status"], code = "FAIL", 1
        dump(out / "child-report.json", state)
    print(json.dumps({key: state[key] for key in ("status", "index", "all_inputs_unchanged")}), flush=True)
    return code

if __name__ == "__main__":
    raise SystemExit(main())
