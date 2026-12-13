#!/usr/bin/env python3
"""Join complete float-core1563 physical replay to unchanged Torch readers.

All original cases, native case predicates, reference custody checks and
integer IEEE oracles are retained. The native build selection is supplied by
qualify.py's frozen four-family replay. This reader executes neither the native
image nor Torch and grants only the selected, complete finite family comparison.
"""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path


HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
SOURCE_PINS = {
    "qualify.py": "1b7c0cd0d5771f4edcbc756793564f38971b9a53afb599bcefc6189d9df9ba5e",
    "check_build.py": "40e715904acf21a18ca6b02d9998274f0ffcd884794b1a2333121b932db81b51",
}
REFERENCE_FILES = ("report.json", "process.json", "process.stdout", "process.stderr",
                   "maps-before.txt", "maps-after.txt", "observations.jsonl.gz")
OUTPUT_FIELDS = ("dtype", "shape", "strides", "offset", "numel", "width", "storage_bytes",
                 "physical_hex", "logical_hex", "version", "is_view")
WORD_COUNTS = {"f32_binary": 8742, "f64_binary": 11814, "f32_div": 7538, "f64_div": 8562,
               "unary": 16308}


def need(condition, message):
    if not condition:
        raise AssertionError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def module(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    value = importlib.util.module_from_spec(spec)
    exec(compile(path.read_bytes(), str(path), "exec"), value.__dict__)
    return value


def readers():
    for name, digest in SOURCE_PINS.items():
        need(sha((HERE / name).read_bytes()) == digest, "frozen arithmetic reader: " + name)
    binding = module(HERE / "check_build.py", "arithmetic_comparison_build_reader")
    q = module(HERE / "qualify.py", "arithmetic_comparison_physical_reader")
    return q, binding


def typed_equal(left, right):
    """JSON equality including every nested scalar type, not bool/int coercion."""
    if type(left) is not type(right):
        return False
    if isinstance(left, dict):
        return set(left) == set(right) and all(typed_equal(left[k], right[k]) for k in left)
    if isinstance(left, list):
        return len(left) == len(right) and all(typed_equal(a, b) for a, b in zip(left, right))
    return left == right


def compare_snapshots(native, reference):
    need(type(native) is dict and type(reference) is dict
         and set(native) == set(reference) == set(OUTPUT_FIELDS), "all eleven exact output fields")
    mismatches = [field for field in OUTPUT_FIELDS if not typed_equal(native[field], reference[field])]
    need(not mismatches, ("native/Torch complete snapshot mismatch", mismatches))


def verify(family, execution, build_report, reference, wheel):
    if family == "unary":
        return verify_unary(execution, build_report, reference)
    q, binding = readers()
    need(family in q.PROFILES, "one fixed complete original arithmetic family")
    execution, build_report, reference, wheel = map(Path, (execution, build_report, reference, wheel))
    retained = binding.Inputs()
    own_raw = retained.bind(Path(__file__).resolve())
    for name, digest in SOURCE_PINS.items():
        retained.bind(HERE / name, digest)
    # Some original helpers use SourceFileLoader internally. Refuse a cached
    # bytecode substitute before importing any of the frozen original readers.
    for relative in q.PINS:
        if relative.endswith(".py"):
            need(not Path(importlib.util.cache_from_source(str(REPO / relative))).exists(),
                 "frozen dependency must load source: " + relative)
    parent, samples, inventory = q.inputs(family)
    for relative, digest in inventory.items():
        retained.bind(REPO / relative, digest)
        if relative.endswith(".py"):
            need(not Path(importlib.util.cache_from_source(str(REPO / relative))).exists(),
                 "entire source inventory without cached bytecode: " + relative)
    profile = q.PROFILES[family]
    cases, operations = profile["cases"], profile["operations"]
    calls = cases * operations
    native_raw = {name: retained.bind(execution / name)
                  for name in ("cases.jsonl", "report.json", "inputs.json", "case-population.json")}
    native_report = binding.document(native_raw["report.json"])
    binding.document(native_raw["inputs.json"])
    need(binding.document(native_raw["case-population.json"]) == samples,
         "complete original input population before native replay")
    need(native_raw["cases.jsonl"].endswith(b"\n"), "native case stream has actual final newline")
    native_rows = [binding.document(line) for line in native_raw["cases.jsonl"].splitlines()]
    need(len(native_rows) == cases, "all original native case records")
    need({path.name for path in reference.iterdir()} == set(REFERENCE_FILES),
         "complete unchanged seven-file reference collection")
    reference_raw = {name: retained.bind(reference / name) for name in REFERENCE_FILES}
    reference_report = binding.document(reference_raw["report.json"])
    binding.document(reference_raw["process.json"])
    wheel_before = binding.identity(wheel.lstat())

    directory = HERE.parent / profile["directory"]
    if operations == 3:
        original_reference = module(directory / "read_reference.py", "arithmetic_original_" + family + "_reference")
        reference_result, actual = original_reference.verify(reference, wheel)
        reference_entry = profile["directory"] + "/read_reference.py:verify"
        need(reference_result["cases"] == cases and reference_result["calls"] == calls
             and reference_result["logical_words"] == WORD_COUNTS[family],
             "complete original binary reference-reader result")
    else:
        original_reference = module(directory / "compare_reference.py", "arithmetic_original_" + family + "_reference")
        reference_result, actual = original_reference.reference_records(reference, wheel)
        reference_entry = profile["directory"] + "/compare_reference.py:reference_records"
        need(reference_result == reference_report and reference_result["cases"] == cases
             and reference_result["calls"] == calls, "complete original division reference-reader result")
    math = original_reference.q
    original = q.replay(family, execution, build_report)
    need(original["status"] == q.status(family, True) and original["cases"] == cases
         and original["calls"] == calls and original["frames"] == profile["frames"]
         and original["owner_observations"] == profile["owners"]
         and original["all_original_parent_predicates_preserved"] is True
         and original["all_original_bytes_consumed"] is True,
         "every unchanged native case, frame and whole physical Owner replayed")
    # A restored receipt has a different locator. Its complete bytes, source,
    # image, tools and every other build field retain their exact identity.
    observed, recorded = original["build"], native_report["build"]
    need(type(observed.get("report_path")) is str and type(recorded.get("report_path")) is str
         and Path(observed["report_path"]).is_absolute() and Path(recorded["report_path"]).is_absolute(),
         "explicit absolute current and original receipt locators")
    need(original["execution_report_sha256"] == sha(native_raw["report.json"])
         and typed_equal({k: v for k, v in observed.items() if k != "report_path"},
                         {k: v for k, v in recorded.items() if k != "report_path"}),
         "comparison binds every original native execution identity independently of relocation")
    need(len(native_rows) == len(actual) == len(samples) == cases, "same complete ordered comparison population")
    dtype, width = ("torch.float32", 4) if family.startswith("f32") else ("torch.float64", 8)
    words, matched, native_hashes = 0, [], []
    for number, (row, other, sample) in enumerate(zip(native_rows, actual, samples)):
        need(type(row["index"]) is int and row["index"] == number and row["id"] == sample["id"]
             and row["input_sha256"] == other["input_sha256"] == math.digest(sample)
             and typed_equal(other["input"], sample), "identical literal inputs and fixed case ordering")
        need(row["status"] == "PASS" and type(row["operations"]) is int and row["operations"] == operations
             and set(row["outputs"]) == {str(n) for n in range(1, operations + 1)}
             and row["inputs_unchanged"] is True and row["outputs_survive_inputs"] is True
             and row["all_owners_reclaimed"] is True, "all original native operation and lifecycle predicates")
        need(len(other["calls"]) == operations, "every original reference call")
        for action, call in enumerate(other["calls"], 1):
            need(type(call["action"]) is int and call["action"] == action
                 and call["operation"] == parent.fixtures.ACTIONS[action], "original operation order and identity")
            prediction = (math.expected(sample, action, dtype=dtype, width=width)
                          if operations == 3 else original_reference.oracle.expected(sample))
            need(typed_equal(sample["expected"][str(action)], prediction),
                 "independent integer IEEE oracle preserves original expected bytes")
            snapshot = row["outputs"][str(action)]
            words += math.validate_snapshot(snapshot, prediction)
            compare_snapshots(snapshot, call["snapshot"])
            native_hashes.append(dict(id=sample["id"], action=action, snapshot_sha256=math.digest(snapshot)))
            matched.append(dict(id=sample["id"], action=action, snapshot_sha256=math.digest(call["snapshot"])))
    need(words == WORD_COUNTS[family] and len(matched) == calls
         and math.digest(matched) == math.digest(native_hashes), "all original result words and output commitments")
    need(q.inputs(family)[2] == inventory, "unchanged entire original reader dependency inventory")
    need(binding.identity(wheel.lstat()) == wheel_before, "official wheel stable throughout comparison")
    retained.recheck()
    reference_scope = ("complete initial and per-call after snapshots and identities independently equal"
                       if family == "f64_binary" else
                       "producer checked each call; retained reference has initial snapshots only")
    return dict(schema="heptatorch.float-core-family-native-torch-comparison.v1",
                status="PASS_ALL" + str(cases) + "_" + family.upper() + "_FLOAT_CORE1563_NATIVE_TORCH_COMPARISON",
                family=family, cases=cases, calls=calls, logical_words=words,
                frames=profile["frames"], owner_observations=profile["owners"],
                actual_torch_comparison=True, independent_integer_oracle=True,
                integer_rational_division_oracle=operations == 1,
                complete_output_fields=list(OUTPUT_FIELDS), snapshots_sha256=math.digest(matched),
                all_original_native_predicates_preserved=True, all_original_reference_predicates_preserved=True,
                original_replay=original, reference=reference_result,
                reference_reader=reference_entry, reference_input_immutability_scope=reference_scope,
                original_reference_files={name: dict(bytes=len(raw), sha256=sha(raw))
                                          for name, raw in reference_raw.items()},
                native_report_sha256=sha(native_raw["report.json"]),
                native_case_records_sha256=sha(native_raw["cases.jsonl"]),
                reference_report_sha256=sha(reference_raw["report.json"]),
                native_sha256=original["build"]["native_sha256"],
                source_sha256=original["build"]["source_sha256"],
                reader_sha256=sha(own_raw), reader_sources=inventory,
                scope="CPU " + dtype.removeprefix("torch.") + "; all frozen " + str(cases)
                      + " recipes; rank0..64; same-dtype tensor/tensor; "
                      + ("add/sub/mul; unit alpha" if operations == 3 else "true division") + "; no AD",
                native_executed=False, torch_executed=False, original35_qualified=False,
                autograd_qualified=False, whole_native_image_qualified=False,
                full_pytorch_rewrite_complete=False)


def verify_unary(execution, build_report, reference):
    """Run the unchanged unary reference reader after the new whole-Owner replay."""
    q, binding = readers()
    parent, samples, inventory = q.inputs("unary")
    retained = binding.Inputs()
    for relative, digest in inventory.items():
        retained.bind(REPO / relative, digest)
        if relative.endswith(".py"):
            need(not Path(importlib.util.cache_from_source(str(REPO / relative))).exists(),
                 "unary source must be loaded without a cached substitute: " + relative)
    native_raw = retained.bind(execution / "cases.jsonl")
    report_raw = retained.bind(execution / "report.json")
    native_rows = [binding.document(line) for line in native_raw.splitlines()]
    replayed = q.replay("unary", execution, build_report)
    need(replayed["status"] == q.status("unary", True)
         and replayed["all_original_bytes_consumed"] is True,
         "all original unary frames, Owners and lifetimes on the core image")
    reader = module(HERE.parent / "rankn_float_unary_v1/read_reference.py", "core_original_unary_reference")
    reference_report, rows = reader.read(reference)
    need(len(rows) == 570 and len(native_rows) == len(samples) == 564,
         "entire original reference and admitted unary populations")
    boundaries = [row["input"]["id"] for row in rows
                  if row["input"]["id"] in q.UNARY_CONSTRUCTION_BOUNDARIES]
    need(boundaries == list(q.UNARY_CONSTRUCTION_BOUNDARIES), "all six original constructor differences retained")
    rows = [row for row in rows if row["input"]["id"] not in q.UNARY_CONSTRUCTION_BOUNDARIES]
    words = 0
    for number, (native, actual, sample) in enumerate(zip(native_rows, rows, samples, strict=True)):
        need(native["id"] == actual["input"]["id"] == sample["id"]
             and native["index"] == parent.case_indices[number]
             and native["input_sha256"] == actual["input_sha256"] == parent.fixtures.digest(sample),
             "same original unary input, index and ordering")
        need(native["operations"] == 3 and native["inputs_unchanged"] is True
             and native["outputs_survive_inputs"] is True and native["all_owners_reclaimed"] is True,
             "original unary input and lifetime predicates")
        need(len(actual["calls"]) == 3, "all three original reference calls")
        for action, call in enumerate(actual["calls"], 1):
            need(call["action"] == action and call["operation"] == parent.fixtures.ACTIONS[action],
                 "unary operation ordering")
            snapshot = native["outputs"][str(action)]
            compare_snapshots(snapshot, call["snapshot"])
            words += snapshot["numel"]
    need(words == WORD_COUNTS["unary"] and q.inputs("unary")[2] == inventory,
         "all unary result words and fixed source inputs")
    retained.recheck()
    return dict(schema="heptatorch.float-core-family-native-torch-comparison.v1",
                status="PASS_ALL564_UNARY_FLOAT_CORE1563_NATIVE_TORCH_COMPARISON",
                family="unary", cases=564, calls=1692, logical_words=words,
                original_reference_cases=570, open_constructor_boundaries=boundaries,
                complete_output_fields=list(OUTPUT_FIELDS), actual_torch_comparison=True,
                all_original_native_predicates_preserved=True, all_original_reference_predicates_preserved=True,
                original_replay=replayed, reference=reference_report,
                reference_report_sha256=sha((reference / "report.json").read_bytes()),
                native_report_sha256=sha(report_raw), native_case_records_sha256=sha(native_raw),
                native_sha256=replayed["build"]["native_sha256"], source_sha256=replayed["build"]["source_sha256"],
                reader_sha256=sha(Path(__file__).read_bytes()),
                native_executed=False, torch_executed=False, original35_qualified=False,
                autograd_qualified=False, whole_native_image_qualified=False, full_pytorch_rewrite_complete=False)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--family", choices=tuple(WORD_COUNTS), required=True)
    for name in ("execution", "build-report", "reference", "wheel", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    need(__debug__ and not args.output.exists(), "assertions enabled and fresh comparison output")
    result = verify(args.family, args.execution.resolve(), args.build_report.resolve(),
                    args.reference.resolve(), args.wheel.resolve())
    with args.output.open("x") as stream:
        stream.write(json.dumps(result, sort_keys=True, indent=2) + "\n")
    print(json.dumps({key: result[key] for key in ("status", "family", "cases", "calls", "logical_words",
                                                "frames", "owner_observations", "native_sha256") if key in result}, sort_keys=True))


if __name__ == "__main__":
    main()
