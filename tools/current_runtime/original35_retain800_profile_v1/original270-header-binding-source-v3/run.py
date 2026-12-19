#!/usr/bin/env python3
"""Execute the complete original270 with the explicit actual header proof."""
import argparse
import json
from pathlib import Path
import sys
import traceback
import importlib.util
_header_path = Path(__file__).resolve().with_name("header_binding.py")
_header_spec = importlib.util.spec_from_file_location("heptatorch_original270_header_binding", _header_path)
binding = importlib.util.module_from_spec(_header_spec)
_header_spec.loader.exec_module(binding)

def dump(path, value):
    path.write_text(json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + "\n")

def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--repository", type=Path, required=True)
    ap.add_argument("--build-directory", type=Path, required=True)
    ap.add_argument("--expected-build-sha256", required=True)
    ap.add_argument("--output", type=Path, required=True)
    ap.add_argument("--prepare-only", action="store_true")
    args = ap.parse_args()
    output = args.output.resolve()
    binding.need(not output.exists(), "fresh complete original270 output")
    policy, derived, proof = binding.check_source(args.repository)
    binding.need(args.expected_build_sha256 == policy["actual_build_sha256"],
                 "one explicit complete actual build")
    reader = binding.load_reader(args.repository, derived)
    original_argv = ["--build-directory", str(args.build_directory.resolve()),
                     "--expected-build-sha256", args.expected_build_sha256,
                     "--output", str(output)]
    if args.prepare_only:
        original_argv.append("--prepare-only")
    error, exit_code, strict = None, 1, None
    try:
        exit_code = reader.main(original_argv)
        if exit_code == 0 and not args.prepare_only:
            path = args.repository.resolve() / "tests/current_runtime_admission.py"
            admission = reader.load(path, "original270_unchanged_complete_strict_reader")
            inputs = reader.Inputs()
            report = json.loads(inputs.bind(output / "report.json"))
            strict = admission.qualify_current270(report, args.expected_build_sha256, output, inputs)
            binding.need(not inputs.recheck(), "all unchanged strict readback inputs")
            dump(output / "explicit-header-strict.json",
                 dict(result=strict, inputs=inputs.records, original_strict_reader=inputs.bind(path).decode()))
    except BaseException as caught:
        error = dict(type=type(caught).__name__, message=str(caught), traceback=traceback.format_exc())
        traceback.print_exc(file=sys.stderr)
        exit_code = 1
    finally:
        output.mkdir(parents=True, exist_ok=True)
        after_policy, after_derived, after_proof = binding.check_source(args.repository)
        binding.need((after_policy, after_derived, after_proof) == (policy, derived, proof),
                     "all frozen source and original candidate bytes remain unchanged")
        binding.need(exit_code != 0 or args.prepare_only or
                     strict == dict(cases=270, frames=284, native_sessions=270, refusal_pairs=14,
                                    compared_values=strict["compared_values"],
                                    oracle_provenance_checks=11, actual_Torch_reference=True),
                     "complete original270 strict population")
        dump(output / "explicit-header-binding.json",
             dict(schema="heptatorch.original270.actual-header-binding.v1",
                  status="PASS_SOURCE_PREPARATION_ONLY" if exit_code == 0 and args.prepare_only else
                         "PASS_ACTUAL270_AND_ORIGINAL_STRICT_READER" if exit_code == 0 else "FAIL",
                  original_runner_exit=exit_code, error=error, source_proof=proof,
                  original_strict_result=strict, original_candidate_files_modified=False,
                  original_failure_retained=True, full_pytorch_rewrite_complete=False))
    return exit_code

if __name__ == "__main__":
    raise SystemExit(main())
