#!/usr/bin/env python3
"""Exact spatial protocol census, with replayed resource attempts instead of a fixed OOM loop count.

The original complete spatial reader still verifies every request, response,
Owner byte, rollback, resource limit, successful retry and terminal EOF.
This module independently counts the unchanged observer's protocol calls for
each of its 344 numerical and three resource sessions. It changes no values,
tolerances, case denominator, source admission or physical replay predicate.
"""
import hashlib
import json
from pathlib import Path
import types

SOURCE_PINS = {
    "tests/half_logical/native.py": "9c2cd19a5bb04eaa037f5905a52bce2dcc31042101f72d07e71205745160a14f",
    "tests/numeric_predicates/native.py": "b064a2ad9b9308e4704dbb863073a8ddce8e7e762e174ca78c84943af503cb73",
    "tests/spatial_forward/native.py": "87758f1fc0cc6be63db927ee2072fe69170cee16fab722d73765a3ba666ba66e",
    "tests/spatial_forward/cases.py": "f6dc5c14434ad05415058f51004d917df4055b317f1a032f6dfb18f2040a2316",
    "tests/spatial_forward/run.py": "ab1fe3a834e7e241f0c859fa1dcc126b4f8444e37b14619cd5076008edf98591",
}
COUNTERS = ("frames", "owner_reads", "mapping_reads", "checks")


def need(value, message):
    if not value:
        raise ValueError("spatial physical census: " + message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def fixed_cases(repository, bind):
    values = {relative:bind(Path(repository) / relative, digest) for relative,digest in SOURCE_PINS.items()}
    path = Path(repository) / "tests/spatial_forward/cases.py"
    module = types.ModuleType("successor_spatial_literal_cases")
    module.__file__ = str(path)
    exec(compile(values["tests/spatial_forward/cases.py"], str(path), "exec", dont_inherit=True, optimize=0),
         module.__dict__)
    need(len(module.CASES) == 344 and sum(row["allocation"] for row in module.CASES) == 3
         and sum(row["controls"] for row in module.CASES) == 3,
         "entire unchanged literal numerical and resource inventory")
    return module.CASES, module.CASE_SHA256


def elements(value, field):
    count = value[field]["bytes"]
    need(type(count) is int and count >= 0 and count % 4 == 0
         and value["element_size"] == 4 and value["dtype"] == "torch.float32",
         "complete independently observed F32 comparison extent")
    return count // 4


def session_counts(row, attempts=None):
    spec = row["spec"]
    present = [value for value in spec["inputs"] if value is not None]
    k, v = len(present), len(spec["inputs"])
    h = k + sum(value["strides"] is not None for value in present)
    n, s = elements(row["result"], "logical"), elements(row["result"], "storage")
    need(row["result"]["numel"] == n and row["result"]["storage_bytes"] == 4 * s,
         "observed public extent and complete Storage comparison agree")
    if attempts is not None:
        need(type(attempts) is int and 1 <= attempts <= 256
             and spec["allocation"] is True
             and not any(value["requires_grad"] or value["strides"] is not None for value in present),
             "original dense no-grad resource anchor and unchanged 256-attempt bound")
        # Original allocation(): setup/begin, k input reads, one real refusal,
        # one identical retry, k input rechecks and releases, result survival,
        # final audit. Each attempted request contributes one frame/two Owners;
        # every successful result is released once, adding one frame/two checks.
        # The failed attempt contributes no Tensor and the successful retry adds
        # one, so exactly A result releases accompany A bounded attempts.
        return dict(frames=13 + 8 * k + 2 * attempts,
                    owner_reads=6 + 2 * k + 2 * attempts, mapping_reads=0,
                    checks=54 + 31 * k + n + s + 2 * attempts)
    grad = "seed" in row
    gradient_values = [value for value in row.get("gradients", []) if value is not None]
    g = len(gradient_values)
    gradient_elements = sum(elements(value, "logical") for value in gradient_values)
    need(grad is any(value["requires_grad"] for value in present)
         and g == sum(value["requires_grad"] for value in present),
         "fixed original backward participation and complete gradient census")
    # In the frozen primitives: one()=one frame/two checks; create()=one
    # frame/two checks; tensor()=three frames/one Owner/thirteen checks;
    # successful issue()=one frame/two Owners; failed issue() adds two checks.
    # begin()=two frames/five checks; end()=three frames/one Owner/ten checks.
    # numerical_tensor() adds five checks plus all logical and Storage elements.
    frames = 13 + 6 * k + 2 * h + (6 + g if grad else 0)
    owners = 2 * k + 5 + int(grad)
    checks = 51 + 4 * h + 28 * k + v + n + s
    checks += 20 + 5 * g + gradient_elements if grad else k + 1
    mappings = 0
    if spec["controls"]:
        # Three invalid inputs, a stale input, optional wrong-kind second
        # input, failed prefix, successful factory transaction, and all three
        # failed FE modes. Four before/after mapping comparisons remain exact.
        multiple = int(v > 1)
        frames += 15 + k + multiple
        owners += 19 + 2 * multiple
        checks += 53 + 2 * k + n + s + 3 * multiple
        mappings += 8
    return dict(frames=frames, owner_reads=owners, mapping_reads=mappings, checks=checks)


def model(report, reference, cases, case_sha256):
    need(report["schema"] == "heptatorch.spatial-forward.native.v1" and report["status"] == "PASS"
         and report["cases"] == report["expected_cases"] == 344 and report["failures"] == []
         and report["case_sha256"] == reference["case_sha256"] == case_sha256
         and reference["schema"] == "heptatorch.spatial-forward.reference.v1"
         and reference["status"] == "OBSERVED_SPATIAL_FORWARD"
         and reference["cases"] == reference["expected_cases"] == len(reference["rows"]) == len(cases) == 344
         and reference["production_oracle_qualified"] is True and reference["failures"] == [],
         "all actual numerical cases and strict reference identities")
    source_rows = reference["rows"]
    for index, (row, spec) in enumerate(zip(source_rows, cases)):
        need(row["index"] == index and row["spec"] == spec, "entire original immutable case order")
    anchors = [i for i, spec in enumerate(cases) if spec["allocation"]]
    ordered = [("case-%04d" % i, i, False) for i in range(344)]
    ordered += [("allocation-%04d" % i, i, True) for i in anchors]
    need(len(anchors) == 3 and len(report["results"]) == len(ordered) == 347,
         "complete numerical and real resource session census")
    ordinary = {key:0 for key in COUNTERS}
    resources = {key:0 for key in COUNTERS}
    resource_rows = []
    for saved, (name, index, allocation) in zip(report["results"], ordered):
        need(saved["name"] == name and saved["status"] == "PASS" and saved["result"]["index"] == index,
             "complete original session identity and successful original predicates")
        row = source_rows[index]
        result = saved["result"]
        need(result["operation"] == row["spec"]["operation"], "original operation identity")
        if allocation:
            need(result["actual_allocation_failures"] == 1 and result["identical_request_recovered"] is True,
                 "actual status3 refusal with complete rollback and identical retry remains mandatory")
            attempts = result["attempts"]
        else:
            attempts = None
            grad = "seed" in row
            expected_controls = 9 + int(len(row["spec"]["inputs"]) > 1) if row["spec"]["controls"] else 0
            need(result["accepted"] is True and result["status"] == 0
                 and result["elements"] == row["result"]["numel"]
                 and result["controls"] == expected_controls
                 and result["gradient_checked"] is grad
                 and result["gradient_tensors_checked"] == sum(value is not None for value in row.get("gradients", [])),
                 "all original acceptance, controls, backward and output elements")
        expected = session_counts(row, attempts)
        actual = dict(saved["finish"], checks=saved["checks"])
        need(set(actual) == set(expected) and all(type(actual[key]) is int and actual[key] == value
             for key,value in expected.items()), "exact independent per-session protocol census: " + name)
        target = resources if allocation else ordinary
        for key in COUNTERS:
            target[key] += expected[key]
        if allocation:
            resource_rows.append(dict(name=name, index=index, bounded_attempts=attempts,
                successful_bounded_requests=attempts-1, successful_recovery_requests=1,
                result_releases=attempts, actual_allocation_failures=1,
                original_complete_raw_replay_required=True, counters=expected))
    totals = {key:ordinary[key] + resources[key] for key in COUNTERS}
    need(report["totals"] == totals and all(type(report[key]) is int and report[key] == value
         for key,value in totals.items()) and totals["mapping_reads"] == 24,
         "every raw frame, Owner, mapping and assertion exactly accounted for")
    return dict(schema="heptatorch.successor.spatial-protocol-census.v1",
        ordinary_sessions=344, resource_sessions=3, ordinary_counters=ordinary,
        resource_counters=resources, resource_rows=resource_rows, total_counters=totals,
        bounded_attempt_count_fixed=False, numerical_cases_or_tolerances_modified=False,
        native_or_Torch_execution_performed=False, numerical_qualification_transferred=False,
        original_complete_raw_replay_required=True)


def admit(report, reference, counts, repository, output, bind):
    cases, case_sha256 = fixed_cases(repository, bind)
    output = Path(output)
    need(report == json.loads(bind(output / "report.json"))
         and reference == json.loads(bind(output / "reference/report.json"))
         and counts == json.loads(bind(output / "physical-qualification.json")),
         "complete actual report, strict reference and original full physical replay agree")
    proof = model(report, reference, cases, case_sha256)
    totals = proof["total_counters"]
    expected = dict(frames=totals["frames"], owner_snapshots=totals["owner_reads"], assertions=totals["checks"])
    need(all(type(counts[key]) is int and counts[key] == value for key,value in expected.items())
         and counts["cases"] == 344 and counts["native_sessions"] == 347
         and counts["physical_replay"] is True and counts["complete_ci_admission"] is True,
         "same complete original reader and exact independently derived physical counters")
    return expected, proof
