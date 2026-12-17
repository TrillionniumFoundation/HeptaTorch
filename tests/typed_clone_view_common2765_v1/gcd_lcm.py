#!/usr/bin/env python3
"""Execute unchanged gcd/lcm numeric and Owner predicates on the fully bound typedview2776 ELF."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import sys
import traceback

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
GATES = ROOT / "tests/rankn_i64_gcd_lcm_v1"
PROFILES = {
    "focused": dict(file="qualify_focused.py",
        sha256="6c3a5e30b752fef52a842435a27e673bd760dbd2ee7d1175bbf54091fa55e01f",
        before='load(HERE / "build_binding.py", "gcd_lcm_focused_complete_cold_binding")',
        expected_status="PASS_FINITE_I64_GCD_LCM_ACTUAL_TORCH_NATIVE_OWNER_LIFETIME"),
    "boundaries": dict(file="probe_boundaries.py",
        sha256="51b36d6feacc43670ab01b52016a9c23c7282a59ea7fa046248979dddb506b7b",
        before='load(HERE / "build_binding.py", "gcd_lcm_boundary_cold_binder")',
        expected_status="PASS_RETURNED_TORCH_BOUNDARY_VALUES_WITH_ISOLATED_SIGNALS"),
}
AFTER = 'load(ROOT / "tests/typed_clone_view_common2765_v1/binding.py", "typedview2776_complete_cold_binding")'


def need(value, message):
    if not value:
        raise ValueError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def module(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    value = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(value)
    return value


def derive(profile):
    selected = PROFILES[profile]
    path = GATES / selected["file"]
    raw = path.read_bytes()
    need(sha(raw) == selected["sha256"], "entire actually executed original gcd/lcm gate")
    before = selected["before"].encode()
    after = AFTER.encode()
    need(raw.count(before) == 1 and after not in raw, "single explicit native-binding load site")
    derived = raw.replace(before, after)
    need(derived.count(after) == 1 and derived.replace(after, before) == raw,
         "complete original gate recovers byte for byte")
    scope = dict(__name__="typedview2776_unchanged_" + profile + "_gcd_lcm_gate", __file__=str(path))
    exec(compile(derived, str(HERE / ("derived-" + selected["file"])), "exec",
                 dont_inherit=True, optimize=0), scope)
    need(path.read_bytes() == raw, "the original gate file remains unmodified")
    proof = dict(schema="heptatorch.typedview2776.gcd-lcm-complete-gate-inverse.v1",
        gate=profile, original_path=str(path.relative_to(ROOT)), original_bytes=len(raw),
        original_sha256=sha(raw), derived_bytes=len(derived), derived_sha256=sha(derived),
        edits=[dict(before=selected["before"], after=AFTER, occurrences=1)],
        complete_original_gate_inverse=True, original_file_modified=False,
        all_original_numeric_physical_Owner_Storage_Version_lifetime_refusal_resource_predicates_unchanged=True,
        expected_original_status=selected["expected_status"])
    return scope["main"], proof, path, raw


def main():
    parser = argparse.ArgumentParser(description=__doc__, add_help=False, allow_abbrev=False)
    parser.add_argument("--gate", choices=tuple(PROFILES), default="focused")
    options, forwarded = parser.parse_known_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "use Python -I -S -B")
    entry, proof, original_path, raw = derive(options.gate)
    if "--help" in forwarded or "-h" in forwarded:
        sys.argv = [str(original_path), *forwarded]
        entry()
        return
    output_parser = argparse.ArgumentParser(add_help=False, allow_abbrev=False)
    output_parser.add_argument("--output", type=Path, required=True)
    parsed_output, unused = output_parser.parse_known_args(forwarded)
    output = parsed_output.output.resolve()
    need(not output.exists(), "new original gate output")
    binding = module(HERE / "binding.py", "typedview2776_gcd_lcm_shared_source_binding")
    before = binding.source_inputs()
    wrapper_raw = Path(__file__).read_bytes()
    original_argv = sys.argv[:]
    try:
        sys.argv = [str(original_path), *forwarded]
        entry()
        report_path = output / "report.json"
        report_raw = report_path.read_bytes()
        report = json.loads(report_raw)
        need(report["status"] == PROFILES[options.gate]["expected_status"]
             and report["native_executed"] is True, "original complete numerical gate actually passed")
        build = report["identity"]["build"] if options.gate == "focused" else report["build"]
        need(build["functions"] == 2776 and build["exact_full_artifact_reader"] is True
             and build["independent_complete_parent_byte_inverse"] is True
             and build["all_eight_complete_parent_alias_inverses"] is True
             and build["independent_complete_view_donor_byte_inverse"] is True
             and build["independent_complete_component_ancestor_byte_inverse"] is True,
             "original gate used full typedview2776 admission")
        need(binding.source_inputs() == before and original_path.read_bytes() == raw
             and Path(__file__).read_bytes() == wrapper_raw,
             "all original and adapter producers unchanged throughout actual gate execution")
        if options.gate == "focused":
            need(report["cases"] == 135 and report["calls"] == 270,
                 "complete original focused135/270 population")
            population = dict(cases=report["cases"], calls=report["calls"], frames=report["frames"])
        else:
            need(report["pairs"] == 20 and report["calls"] == 40
                 and report["returned_Torch_mismatches"] == 0,
                 "every original boundary return and independently retained signal")
            population = dict(pairs=20, calls=40,
                actual_Torch_normal_returns=report["actual_Torch_normal_returns"],
                actual_Torch_SIGFPE=report["actual_Torch_SIGFPE"], returned_Torch_mismatches=0)
        result = dict(schema="heptatorch.typedview2776.gcd-lcm-original-gate-actual.v1",
            status="PASS_TYPEDVIEW2776_COMPLETE_ORIGINAL_" + options.gate.upper() + "_GCD_LCM",
            functions=2776, source_sha256=build["source_sha256"], native_sha256=build["native_sha256"],
            population=population, complete_original_gate_inverse=proof,
            original_report=dict(bytes=len(report_raw), sha256=sha(report_raw)),
            adapter_sha256=sha(wrapper_raw), shared_producers=before,
            native_executed=True, prior_component_numerical_qualification_transferred=False,
            full_boundary_Torch_parity_qualified=False, full_pytorch_rewrite_complete=False)
        (output / "typedview2776-adapter.json").write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
        print(json.dumps(dict(status=result["status"], population=population), sort_keys=True), flush=True)
    except BaseException:
        output.mkdir(parents=True, exist_ok=True)
        failure = dict(status="FAIL_TYPEDVIEW2776_ORIGINAL_GCD_LCM_ATTEMPT_PRESERVED",
            complete_original_gate_inverse=proof, source_inputs=before,
            traceback=traceback.format_exc(), numeric_or_Owner_predicates_removed=False)
        (output / "typedview2776-adapter-failure.json").write_text(
            json.dumps(failure, indent=2, sort_keys=True) + "\n")
        raise
    finally:
        sys.argv = original_argv


if __name__ == "__main__":
    main()
