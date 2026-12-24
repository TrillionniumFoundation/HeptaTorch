"""SOURCE regression for the unchanged168 dtype plans and the retained actual layout failure."""
from pathlib import Path
import types

FIXED = {
    "utilities": {
        "path": "continuation/source33_r45_geometry_postcondition_v1/apply_repair.py",
        "blob_sha": "3d0f44437b30adc5f003eb1629a8df5137d9e7fd",
        "bytes": 20321,
        "sha256": "6ce2279c9ffd2d3307d391b63a6b5785f15494e82b9d84a2882da1f4ce194b7b"
    },
    "original_cases": {
        "path": "continuation/dtype_to_public_v1/native-v1/cases.py",
        "blob_sha": "4734b5433dec958f758723f313f7c616b43a1829",
        "bytes": 12676,
        "sha256": "087a995fa464fef2e22f7cb845163756ab7cd8adb67974497692a9ec53d74b53"
    },
    "candidate_cases": {
        "path": "continuation/dtype_preserve_layout_reference_v1/cases.py",
        "blob_sha": "09d67c01a92240bb0e10ab4a80c26a7c7dcd6242",
        "bytes": 14291,
        "sha256": "fc4bc8e73fccda63074ecaae607c3c31086a05c279f4e2df93345606833b4d68"
    },
    "original_reference": {
        "path": "continuation/dtype_to_public_v1/native-v1/reference_to.py",
        "blob_sha": "a25fe665588b501a3798f1d371acf701a86fcd97",
        "bytes": 55699,
        "sha256": "ee748414e69e3211c0820b6a8b849b9b6b2a72c2d10ef827dbc337592107ebd0"
    },
    "case_delta": {
        "path": "continuation/dtype_preserve_layout_reference_v1/case-model-delta.json",
        "blob_sha": "335801bd4fc8aa43b70f957ee216b01eb4cff9c3",
        "bytes": 4079,
        "sha256": "a6cdcc7d81c886a672c899fea14b1065c6ba95b010068d7763430b71acb29873"
    },
    "hia_evidence": {
        "path": "continuation/dtype_preserve_layout_reference_v1/current-hia-layout-evidence.json",
        "blob_sha": "fcd1ccde350e11f5050c901ebf80bd36b76b89df",
        "bytes": 36483,
        "sha256": "66907a1b88579781496661f7c6f15d05c4671b66a8a3f0c012a4539a507c37e1"
    },
    "original_child": {
        "path": "continuation/actual_collector_terminal_recovery_v1/actual-results-v401/dtype-reference/reference-child-report.json",
        "blob_sha": "9c0cf4a5f3c97ecc5e12b74e5f85044b30c93f7a",
        "bytes": 122407,
        "sha256": "58c78829b6f8e05a28ebf55e7886e94bad64de9fd17f0d7b95f6ad5c53327407"
    },
    "original_before": {
        "path": "continuation/actual_collector_terminal_recovery_v1/actual-results-v401/dtype-reference/reference-before-021.json",
        "blob_sha": "2cc8f8151c8849704d6ba836a20420bb3606d937",
        "bytes": 1046,
        "sha256": "e0a6bc8a10601864666cb1584f35306b7a1772b9fdeac1d2af45474b4470c418"
    },
    "original_observed": {
        "path": "continuation/actual_collector_terminal_recovery_v1/actual-results-v401/dtype-reference/reference-observed-021.json",
        "blob_sha": "4be91cfa05a84eecba57c689bc245650df74a506",
        "bytes": 846,
        "sha256": "ff28a11d82b1a1a63f088ca49b42d8b6423fedca72f5689a4d1dc45f0bbc4e36"
    }
}
FAILURE_MESSAGE = "complete dtype width, exact preserve-layout strides, offset and storage geometry"
GEOMETRY_KEYS = {"dtype", "width", "shape", "strides", "offset", "storage_bytes", "numel"}


def load_program(A, custody, root, role, label):
    pin = FIXED[role]
    path = A.relative(root, pin["path"])
    raw = custody.read(path, pin, 1 << 20)
    return A.load_module(raw, path, label), raw


def exercise(A, old, candidate):
    before, after = old.cases(), candidate.cases()
    A.need(A.same(before, after) and A.same(old.case_identity(), candidate.case_identity())
           and len(after) == 168 and len(candidate.fixtures()) == 42,
           "all original fixtures, raw bytes, case order, targets and public routes unchanged")
    records, changed = [], []
    for original, current in zip(before, after):
        previous = old.expected_output_geometry(original)
        observed = candidate.expected_output_geometry(current)
        A.need(set(observed) == GEOMETRY_KEYS and all(type(observed[key]) is int
               for key in ("dtype", "width", "offset", "storage_bytes", "numel"))
               and type(observed["shape"]) is list and type(observed["strides"]) is list
               and all(type(value) is int for value in observed["shape"] + observed["strides"]),
               "complete typed output geometry")
        is_overlap_conversion = (current["input"]["id"].endswith("-overlap")
                                 and current["input"]["dtype"] != current["target_dtype"])
        expected = dict(previous)
        if is_overlap_conversion:
            A.need(current["input"]["shape"] == [2, 3]
                   and current["input"]["strides"] == [1, 1]
                   and previous["strides"] == [3, 1], "exact original overlap witness domain")
            expected["strides"] = [1, 2]
        A.need(A.same(observed, expected), "complete bounded geometry and twelve exact tie-order corrections")
        if not A.same(previous, observed):
            changed.append(current["id"])
        records.append(dict(case=current, original=previous, candidate=observed,
                            geometry_changed=is_overlap_conversion))
    A.need(len(changed) == 12 and sum(row["input"]["dtype"] == row["target_dtype"] for row in after) == 42
           and sum(not row["portable_numeric_domain"] for row in after) == 2,
           "twelve cross-dtype overlap changes; all42 identities and two unqualified domains unchanged")
    return dict(complete_case_controls=records, changed_case_ids=changed, unchanged=156, changed=12)


def finite_layout_controls(A, candidate):
    large = (1 << 63) - 1
    cases = [
        ("scalar", [], [], []),
        ("overlap-smaller-first", [2, 3], [1, 1], [1, 2]),
        ("overlap-smaller-last", [3, 2], [1, 1], [2, 1]),
        ("equal-size-stable-reverse", [2, 2], [1, 1], [2, 1]),
        ("three-way-tie", [2, 3, 4], [1, 1, 1], [1, 2, 6]),
        ("zero-stride-ambiguous", [2, 3], [0, 1], [3, 1]),
        ("mixed-zero-and-tie", [2, 3, 4], [0, 1, 1], [12, 1, 3]),
        ("gapped", [2, 3], [4, 1], [3, 1]),
        ("dense-permutation", [2, 3], [1, 2], [1, 2]),
        ("dense-rank5", [1, 1, 2, 1, 3], [6, 6, 3, 3, 1], [6, 6, 3, 3, 1]),
        ("dense-rank64-large-singletons", [1] * 63 + [3], [large] * 63 + [1], [large] * 63 + [1]),
        ("empty-middle", [2, 0, 3], [3, 3, 1], [3, 3, 1]),
        ("empty-overhang-geometry", [0, 3], [3, 1], [3, 1]),
    ]
    rows = []
    for name, shape, strides, expected in cases:
        actual = candidate.copy_preserve_strides(shape, strides)
        A.need(A.same(actual, expected), "finite named tie/zero/dense/empty layout boundary: " + name)
        rows.append(dict(name=name, shape=shape, strides=strides, expected=expected, actual=actual))
    A.need(len(rows) == 13, "all13 finite source layout boundaries")
    return rows


def replay_case_delta(A, custody, root, original_raw, candidate_raw):
    pin = FIXED["case_delta"]
    delta = A.decode(custody.read(A.relative(root, pin["path"]), pin, 1 << 20))
    A.need(delta["schema"] == "heptatorch.dtype-preserve-layout.case-model-delta.v1"
           and A.same(delta["before"], FIXED["original_cases"])
           and A.same(delta["after"], FIXED["candidate_cases"])
           and type(delta["edits"]) is list and len(delta["edits"]) == 1
           and delta["hia_changes"] == [] and delta["qualification"] is False,
           "one complete case-model literal and no HIA edit")
    edit = delta["edits"][0]
    A.need(set(edit) == {"old", "new", "count"} and type(edit["count"]) is int and edit["count"] == 1
           and type(edit["old"]) is str and type(edit["new"]) is str
           and edit["old"] and edit["new"] and edit["old"] != edit["new"],
           "one typed distinct complete literal")
    old, new = edit["old"].encode(), edit["new"].encode()
    A.need(original_raw.count(old) == candidate_raw.count(new) == 1
           and original_raw.replace(old, new) == candidate_raw
           and candidate_raw.replace(new, old) == original_raw, "whole forward and inverse case-model bytes")
    return delta


def verify(A, custody, repository, candidate):
    root = Path(repository).absolute()
    old, old_raw = load_program(A, custody, root, "original_cases", "dtype_layout_original_cases")
    candidate_path = A.relative(root, FIXED["candidate_cases"]["path"])
    candidate_raw = custody.read(candidate_path, FIXED["candidate_cases"], 1 << 20)
    A.need(Path(candidate.__file__).absolute() == candidate_path, "exact bound corrected cases module")
    delta = replay_case_delta(A, custody, root, old_raw, candidate_raw)
    complete = exercise(A, old, candidate)
    boundaries = finite_layout_controls(A, candidate)
    reference, reference_raw = load_program(A, custody, root, "original_reference", "dtype_layout_original_reference")
    originals = {}
    for role in ("original_child", "original_before", "original_observed", "hia_evidence"):
        pin = FIXED[role]
        originals[role] = A.decode(custody.read(A.relative(root, pin["path"]), pin, 1 << 20))
    child, before, result = (originals[role] for role in
                            ("original_child", "original_before", "original_observed"))
    A.need(child["schema"] == "heptatorch.dtype-to.actual-reference-child.v1"
           and child["status"] == "FAIL_ACTUAL_FIXED_TORCH_DTYPE168_CHILD"
           and child["actual_Torch_executed"] is True and child["native_HIA_executed"] is False
           and child["complete_original_private_finish"] is True
           and child["primary_failure"]["type"] == "ValueError"
           and child["primary_failure"]["message"] == FAILURE_MESSAGE
           and len(child["cases"]) == len(child["case_relations"]) == 21
           and child["retention_failures"] == [],
           "complete original actual21-success/22nd-failure report remains FAIL")
    plans, retained = candidate.cases(), []
    for number, observation in enumerate(child["cases"]):
        A.need(A.same(observation["input"], plans[number]), "original successful observation exact source plan")
        reference.check_case(A, old, observation)
        reference.check_case(A, candidate, observation)
        retained.append(dict(index=number, complete_observation=observation,
                             original_assertion_passed=True, successor_assertion_passed=True))
    A.need(before["schema"] == "heptatorch.dtype-to.before-actual-call.v1"
           and before["name"] == "to" and A.same(before["case"], plans[21])
           and before["case"]["id"] == "dtype-float32-overlap-to-bool"
           and before["source_version"] == 0,
           "entire actual failing source plan and before-call snapshot")
    witness = dict(input=before["case"], source=before["source"], result=result)
    try:
        reference.check_case(A, old, witness)
    except ValueError as error:
        A.need(str(error) == FAILURE_MESSAGE, "same exact original geometry assertion remains rejected")
        original_error = dict(type=type(error).__name__, message=str(error))
    else:
        A.need(False, "original geometry model must reject the retained actual observation")
    reference.check_case(A, candidate, witness)
    evidence = originals["hia_evidence"]
    A.need(evidence["schema"] == "heptatorch.dtype-preserve-layout.current-hia-evidence.v1"
           and evidence["hia_changes"] == [] and len(evidence["functions"]) == 12
           and evidence["fixed_upstream_infer_dense_strides_whole_source_available"] is False
           and evidence["full_source_equivalence_claimed"] is False
           and evidence["qualification"] is False,
           "complete retained HIA layout evidence; no invented production change or global proof")
    for row in evidence["functions"]:
        A.need(A.same(A.identity(row["body"].encode()), {key:row[key] for key in
                                                       ("blob_sha", "bytes", "sha256")})
               and row["body"].startswith("fn " + row["name"] + "(")
               and type(row["aggregate_utf8_offset"]) is int and row["aggregate_utf8_offset"] >= 0,
               "all twelve complete current HIA function identities")
    mutations = [
        ("drop-size-tie", 'elif strides[first] > strides[second] or shape[first] > shape[second]:',
         'elif strides[first] > strides[second]:'),
        ("reverse-size-tie", 'or shape[first] > shape[second]:', 'or shape[first] < shape[second]:'),
        ("drop-zero-ambiguity", 'if strides[first] == 0 or strides[second] == 0:', 'if False:'),
        ("contiguous-dense-copy", 'return list(strides)', 'return contiguous(shape)'),
        ("copy-same-dtype", 'if target == row["dtype"]:', 'if False:'),
        ("retain-cross-offset", 'offset=0, storage_bytes=math.prod(shape) * WIDTHS[target], numel=math.prod(shape))',
         'offset=row["offset"], storage_bytes=math.prod(shape) * WIDTHS[target], numel=math.prod(shape))'),
    ]
    rejected = []
    text = candidate_raw.decode()
    for name, original, replacement in mutations:
        A.need(text.count(original) == 1 and original != replacement, "one actual mutation literal: " + name)
        changed = text.replace(original, replacement).encode()
        mutant = A.load_module(changed, candidate_path, "dtype_layout_mutant_" + name.replace("-", "_"))
        try:
            exercise(A, old, mutant)
            finite_layout_controls(A, mutant)
        except ValueError as error:
            rejected.append(dict(name=name, expected_rejection=True,
                                 actual_exception=dict(type=type(error).__name__, message=str(error)),
                                 complete_mutant_identity=A.identity(changed)))
        else:
            A.need(False, "mutated live geometry path must be rejected: " + name)
    A.need(len(rejected) == 6, "all six actual geometry mutations rejected")
    return dict(schema="heptatorch.dtype-preserve-layout.source-controls.v1",
                status="PASS_COMPLETE_DTYPE168_PRESERVE_LAYOUT_SOURCE_ONLY",
                fixed_dependencies=FIXED, complete_delta=delta, complete_case_controls=complete,
                finite_layout_controls=boundaries, retained_original_successes=retained,
                retained_original_failure=dict(original_report_status=child["status"],
                    original_exception=original_error, complete_observation=witness,
                    successor_strict_assertion_passed=True),
                mutations=rejected, unchanged_plans=168, changed_geometries=12,
                unchanged_geometries=156, original_actual_observations_replayed=22,
                finite_layout_count=13, mutation_count=6, all_mutations_rejected=True,
                actual_CPython_source_execution=True, actual_Torch_rerun=False, actual_HIA=False,
                complete_fixed_upstream_infer_dense_strides_available=False,
                full_source_equivalence_claimed=False, native_qualification=False,
                full_PyTorch_qualification=False)
