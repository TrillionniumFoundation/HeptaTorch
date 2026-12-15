#!/usr/bin/env python3
"""Stage all148 current-domain cases, preserving every original source and full Owner predicate."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
SUPPORT_SHA = "dc49dcdd092f1a749c9f7a31ebb3bd6fd5f58295415432df792b220210d567c0"
DERIVE_SHA = "dce4fec6ec86ec4f2da4e73717e1e31945f1caa3eeccfc0e3768bf7c07b236ec"


def helper():
    path = HERE / "support.py"
    assert hashlib.sha256(path.read_bytes()).hexdigest() == SUPPORT_SHA
    spec = importlib.util.spec_from_file_location("ieee221_preparation_support", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def canonical(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False)+"\n").encode()


def expected_files(h, derived, admission, application, baseline):
    context = dict(schema="heptatorch.combined-legacy221.current-context.v1",
        repository=str(h.ROOT), application=str(application), binary=str(application/"native/heptatorch"),
        binding_path=h.BINDING_PATH, binding_sha256=h.BINDING_SHA,
        functions=h.FUNCTIONS, profile=h.PROFILE, source_sha256=baseline["source_sha256"],
        native_sha256=baseline["native_sha256"], units=baseline["units"],
        original2069_runtime_qualification_transferred=False,
        current_ieee_successor_indices=list(h.MIGRATIONS), current_admitted=136, current_refusals=12)
    files = dict(derived)
    files["current-context.json"] = canonical(context)
    files["original-source-lock.json"] = h.read(h.ROOT/"tests/combined_legacy221_v1/source-lock.json")
    files["source-admission.json"] = canonical(admission)
    h.need(len(files) == 41, "complete current19, frozen19 and three explicit custody records")
    return files


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source-only", action="store_true")
    parser.add_argument("--application", type=Path)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    h = helper()
    h.need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
           "isolated asserted Python -I -S -B")
    derive = h.load(HERE/"derive.py", "ieee221_whole_source_derivation", DERIVE_SHA)
    if args.source_only:
        h.need(args.application is None and args.output is None, "source preflight has no runtime output")
        _, admission = derive.derive_sources()
        print(json.dumps(dict(status=admission["status"], cases=148, current_admitted=136,
            current_refusals=12, complete_original19_inverse=True, whole_native_gate_unchanged=True,
            whole_reference_unchanged=True, source_only=True, native_executed=False),sort_keys=True))
        return
    h.need(args.application is not None and args.output is not None, "explicit whole application and fresh output")
    binding = h.binding()
    inputs = binding.Inputs()
    for path in (HERE/"support.py", HERE/"derive.py", HERE/"prepare.py", HERE/"source-edits.json",
                 h.ROOT/h.BINDING_PATH, h.ROOT/"tests/combined_legacy221_v1/source-lock.json"):
        inputs.read(path)
    derived, admission = derive.derive_sources(inputs)
    application = args.application.resolve(strict=True)
    before, inverse, binary, cold = binding.admit_application(application, inputs)
    h.need(before["functions"] == h.FUNCTIONS and binary == application/"native/heptatorch"
           and before["source_sha256"] == h.SOURCE_SHA and before["native_sha256"] == h.NATIVE_SHA,
           "exact full2345 source and actual identical ELF from the original domain failure")
    files = expected_files(h, derived, admission, application, before)
    out = args.output.absolute()
    h.need(out == out.resolve() and not out.exists(), "fresh canonical preparation output")
    gate = out/"gate"
    gate.mkdir(parents=True)
    for relative, raw in files.items():
        path = gate/relative
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("xb") as stream:
            stream.write(raw)
        path.chmod(0o400)
    h.need({p.relative_to(gate).as_posix() for p in gate.rglob("*") if p.is_file()} == set(files),
           "every current and historical producer retained without extra files")
    for name, raw in files.items():
        h.need(h.read(gate/name) == raw and (gate/name).stat().st_mode & 0o777 == 0o400,
               "entire staged bytes and immutable mode")
    after, inverse_after, _, cold_after = binding.admit_application(application, inputs)
    h.need(after == before and inverse_after == inverse and cold_after == cold,
           "both complete cold builds, all ancestors and source inverses unchanged")
    repeated, repeated_admission = derive.derive_sources(inputs)
    h.need(repeated == derived and repeated_admission == admission,
           "whole current policy, all original numerical predicates and inverse proofs unchanged")
    report = dict(schema="heptatorch.current-ieee221.preparation.v1",
        status="PASS_CURRENT2345_IEEE221_ALL148_PREPARATION_ONLY",
        application=str(application), gate=str(gate), functions=h.FUNCTIONS, profile=h.PROFILE,
        source_sha256=before["source_sha256"], native_sha256=before["native_sha256"],
        original_files=19, current_files=19, staged_files=41, current_cases=148,
        current_admitted=136, current_refusals=12, ieee_successor_indices=list(h.MIGRATIONS),
        complete_source_admission=admission, complete_original19_inverses=True,
        whole_original_native_gate_unchanged=True, whole_actual_reference_unchanged=True,
        staged={str(gate/name):h.identity(raw) for name,raw in sorted(files.items())},
        complete_inputs=inputs.recheck(), source_preparation_only=True,
        native_executed=False, actual_Torch_executed=False, original_failed_run_requalified=False,
        full_pytorch_rewrite_complete=False)
    h.dump(out/"report.json", report)
    print(json.dumps({key:report[key] for key in ("status","functions","current_cases",
          "current_admitted","current_refusals","staged_files")},sort_keys=True))


if __name__ == "__main__":
    main()
