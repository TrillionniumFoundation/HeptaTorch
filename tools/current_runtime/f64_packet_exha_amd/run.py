#!/usr/bin/env python3
"""Execute the original strict55 comparisons on the explicitly selected EXHA profile."""
import argparse
import ast
import importlib.util
import json
import os
from pathlib import Path
import runpy
import struct
import sys
import textwrap
import types

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(HERE))
import builder

ORIGINAL_RUN = "92e8e0ad04dd4f37933fe5ff956f0ed6106d211416dfda00310996609dea2c07"
INTEGER = "24fca49ddf6a4a93a3c81e6e69ed969b69512ae072c58697da09140a77e5b375"
PROFILE_GUARD = "2e2c8e73eb1a75c20b5fc786cd90bcc001799b8a34603cbf1161a35d0dad9b78"
PROFILE_ADMISSION = "c8ad01e8dbec9e8db1cb63532db9b60a98b58631c4f218a9f0da4c6740db8492"


def scripts():
    old, _ = builder.original_helpers()
    result = {name: old.identity(HERE / name) for name in
              ("project.py", "source-contract.json", "builder.py", "run.py", "readback.py", "ci.py",
               "profile_guard.py", "measured-profile-contract.json", "profile_admission.py")}
    result["reference_custody_helper"] = old.identity(ROOT / "tests/pinned_reference_custody.py")
    return result


def profile_source_admission():
    helper = builder.module(HERE / "profile_admission.py", PROFILE_ADMISSION,
                            "packet_ryzen_profile_source_admission")
    return helper.admit()


def reference_function(namespace):
    path = ROOT / "tools/current_f64_consumer/run.py"
    raw = path.read_bytes()
    builder.need(builder.sha(raw) == ORIGINAL_RUN, "complete original actual reference worker")
    text = raw.decode()
    worker = next(n for n in ast.parse(text).body if isinstance(n, ast.FunctionDef) and n.name == "worker")
    node = next(n for n in worker.body if isinstance(n, ast.FunctionDef) and n.name == "reference")
    segment = "".join(text.splitlines(keepends=True)[node.lineno - 1:node.end_lineno])
    code = textwrap.dedent(segment)
    builder.need(textwrap.indent(code, "    ") == segment, "whole original reference function inverse")
    exec(compile(code, str(path) + "#unchanged-reference", "exec", dont_inherit=True, optimize=0), namespace)
    return namespace["reference"], dict(original_worker_sha256=ORIGINAL_RUN,
        original_reference_function_sha256=builder.sha(segment.encode()),
        full_function_unchanged=True, selected_reference="pytorch")


def rne_observations(out, native_rows, references):
    path = ROOT / "tests/f64_sqrt_integer.py"
    builder.need(builder.sha(path.read_bytes()) == INTEGER, "original exact integer rounding checker")
    integer = runpy.run_path(str(path), run_name="packet_exha_original_integer_annotation")
    controls = integer["self_check"]()
    native_index = {row["name"]: row for row in native_rows}
    values = positive_finite = deviations = zero_or_nonfinite = 0
    destination = out / "observed-rne-deviations.jsonl"
    with destination.open("x") as stream:
        for reference in references:
            if reference["mode"] != 4:
                continue
            name = reference["native_name"]
            request = (out / (name + ".request.bin")).read_bytes()
            response = (out / (name + ".stdout.bin")).read_bytes()
            expected = (out / (reference["name"] + ".bin")).read_bytes()
            mode, count = struct.unpack_from("<II", request)
            builder.need(mode == 4 and len(request) == 8 + count * 8
                         and len(response) == 8 + count * 8 and response[:8] == bytes(8)
                         and len(expected) == count * 8 and name in native_index,
                         "complete actual sqrt observation bytes")
            for index in range(count):
                word = struct.unpack_from("<Q", request, 8 + index * 8)[0]
                actual = struct.unpack_from("<Q", response, 8 + index * 8)[0]
                wanted = struct.unpack_from("<Q", expected, index * 8)[0]
                values += 1
                if not 0 < word < integer["INF"]:
                    zero_or_nonfinite += 1
                    continue
                positive_finite += 1
                exact = integer["sqrt_rne_bits"](word)
                builder.need(integer["in_rne_cell"](word, exact), "independent integer RNE construction")
                if not integer["in_rne_cell"](word, actual):
                    deviations += 1
                    record = dict(native_name=name, index=index, input=hex(word), native=hex(actual),
                        reference=hex(wanted), exact_rne=hex(exact),
                        strict_non_nan_equal=actual == wanted,
                        native_strict_less_than_one_ulp=integer["within_one_ulp"](word, actual))
                    stream.write(json.dumps(record, sort_keys=True) + "\n")
    raw = destination.read_bytes()
    return dict(schema="heptatorch.f64-packet-exha-rne-observations.v1",
        integer_checker_sha256=INTEGER, integer_boundary_controls=controls,
        observed_sqrt_values=values, observed_positive_finite_values=positive_finite,
        other_input_values=zero_or_nonfinite, non_rne_values=deviations,
        deviation_file=destination.name, deviation_bytes=len(raw), deviation_sha256=builder.sha(raw),
        observed_positive_sqrt_rne_status="FAIL" if deviations else "PASS_FOR_OBSERVED_VALUES",
        original_RNE_implementation_modified=False, original_failures_reclassified=False,
        mathematical_full_dtype_qualification=False)


def worker(consumer, out):
    old, support = builder.original_helpers()
    out.mkdir(parents=True, exist_ok=False)
    before = scripts()
    built = builder.read_build(consumer)
    profile_transition = profile_source_admission()
    context, _, _ = support.original(ROOT)
    custody_path = ROOT / "tests/pinned_reference_custody.py"
    custody = types.ModuleType("packet_exha_actual_reference_custody")
    custody.__file__ = str(custody_path)
    exec(compile(custody_path.read_bytes(), str(custody_path), "exec",
                 dont_inherit=True, optimize=0), custody.__dict__)
    capsule = out / "reference-custody"
    capsule.mkdir()
    capture = custody.begin_torch_capture(capsule)
    original_reference = ROOT / "tests/pytorch_oracle.py"
    old.require(old.sha(original_reference.read_bytes()) == context["REFERENCE_SHA"],
                "original eleven-check locked Torch support")
    previous = sys.argv
    try:
        sys.argv = [str(original_reference), str(consumer / "f64-native"),
                    str(out / "reference-provenance.json"),
                    str(ROOT / "compatibility/pytorch-oracle-lock.json")]
        loaded = runpy.run_path(str(original_reference), run_name="packet_exha_original_strict_reference")
    finally:
        sys.argv = previous
        custody.finish_torch_capture(capture)
    torch, provenance = loaded["torch"], loaded["PROVENANCE"]
    old.require(provenance["status"] == "PASS" and len(provenance["checks"]) == 11
                and all(v is True for v in provenance["checks"].values()), "all original eleven checks")
    reference_receipt = custody.record_reference(ROOT, capsule, torch, provenance, False)
    old.require(all(row["bytes"] == 0 for row in reference_receipt["import_streams"].values()),
                "silent actual Torch import")
    wheel_state = custody.capture_wheel_entities(ROOT, capsule, reference_receipt["actual_process"])
    reference_inputs = dict(python=old.identity(Path(sys.executable).resolve()), python_version=sys.version,
        python_implementation=sys.implementation.name, original_oracle=old.identity(ROOT / "tests/f64_oracle.py"),
        reference_support=old.identity(original_reference), custody_helper=old.identity(custody_path),
        reference_mode="pytorch", reference_pid=os.getpid())
    old.dump(out / "reference-inputs.json", reference_inputs)
    guard = builder.module(HERE / "profile_guard.py",
                           PROFILE_GUARD, "packet_exha_actual_profile_guard")
    profile = guard.observe(out / "measured-profile")
    native_rows, references = [], []

    def invoke(raw):
        name = "native-" + str(len(native_rows)).zfill(4)
        response, receipt = old.execute(consumer / "f64-native", raw, out, name, timeout=30)
        native_rows.append(receipt)
        return response

    namespace = dict(args=types.SimpleNamespace(reference="pytorch"), context=context, torch=torch,
        struct=struct, require=old.require, sha=old.sha, os=os, out=out,
        native_rows=native_rows, references=references, stage="strict55")
    reference, reference_proof = reference_function(namespace)
    rows, comparison_proof = support.comparisons(ROOT, invoke, reference)
    old.require(len(rows) == 55 and comparison_proof["original_expected_cases"] == 55
                and comparison_proof["original_bad_packet_cases"] == 16
                and comparison_proof["original_comparison_unmodified"] is True,
                "entire original comparison body and all sixteen bad packets")
    math_observations = rne_observations(out, native_rows, references)
    custody.finish_wheel_entities(wheel_state, custody.actual_process(Path(__file__).resolve()))
    old.require(len(native_rows) == len({r["pid"] for r in native_rows}), "distinct actual native invocations")
    old.require(scripts() == before
                and old.identity(Path(sys.executable).resolve()) == reference_inputs["python"],
                "complete worker implementation and interpreter unchanged")
    old.require(builder.read_build(consumer) == built and profile_source_admission() == profile_transition,
                "all actual source/object/tool and explicitly derived host-profile inputs unchanged")
    result = dict(schema="heptatorch.f64-packet-exha-strict55.v1",
        status="PASS" if all(row["status"] == "PASS" for row in rows) else "FAIL",
        reference="pytorch", cases=55, failed_cases=sum(row["status"] != "PASS" for row in rows),
        exact_non_nan=sum(row.get("exact_non_nan", 0) for row in rows),
        nan_classification=sum(row.get("nan_classification", 0) for row in rows),
        consumer_build_directory=str(consumer), consumer_build_sha256=old.sha((consumer / "build.json").read_bytes()),
        native_sha256=built["native_sha256"], base_source_sha256=built["current_source_sha256"],
        base_native_sha256=built["current_native_sha256"],
        backend_profile_source_sha256=built["backend_profile_source_sha256"],
        adapter_source_sha256=built["adapter_source_sha256"],
        linked_objects=built["linked_objects"], original_comparison=comparison_proof,
        original_reference_function=reference_proof, oracle_provenance=provenance,
        reference_inputs=reference_inputs, implementation_inputs=before,
        reference_custody=old.sha((capsule / "reference-inputs.json").read_bytes()),
        measured_profile_source_admission=profile_transition,
        profile=dict(path="measured-profile/profile.json",
                     sha256=old.sha((out / "measured-profile/profile.json").read_bytes()), report=profile),
        rows=rows, native_processes=native_rows, references=references,
        rne_observations=math_observations, all_inputs_rechecked=True,
        original_failed_reports_modified=False, original_RNE_implementation_modified=False,
        actual_new_profile_executed=True, standalone46_image_executed=False,
        full_current933_image_executed=False, canonical_credit=False,
        full_pytorch_rewrite_complete=False)
    old.dump(out / "report.json", result)
    print(json.dumps({k: result[k] for k in
          ("status", "cases", "failed_cases", "exact_non_nan", "nan_classification")}, sort_keys=True))
    return 0 if result["status"] == "PASS" else 1


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--consumer-build", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    builder.need(__debug__, "original assertions remain enabled")
    return worker(args.consumer_build.resolve(), args.output.resolve())


if __name__ == "__main__":
    raise SystemExit(main())
