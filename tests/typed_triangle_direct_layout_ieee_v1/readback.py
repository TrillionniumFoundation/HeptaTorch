#!/usr/bin/env python3
"""Read every byte of the failed104 artifact, retain its FAIL, and verify the operand-aware pure successor."""
import argparse
import gzip
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import stat
import sys
import traceback

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
CHECK_SHA = "5514986bcde49201b60c0043ce9dc4a67db98de26120e7401374967ca16b4bd5"
REJECTIONS = (20, 21, 22, 23, 52, 53, 54, 55, 68, 69, 70, 71, 84, 85, 86, 87)
CURRENT_FILES = ("model.py", "source-edits.json", "check.py", "readback.py",
                 "README.md", "workflow-edits.json")


def need(value, reason):
    if not value:
        raise ValueError("direct104 complete operand readback: " + reason)


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False)


def dump(path, value):
    path.write_text(json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n")


def identity(path):
    path = Path(path).resolve(strict=True)
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1, "ordinary current readback input")
    digest, size = hashlib.sha256(), 0
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1 << 20), b""):
            digest.update(block)
            size += len(block)
    after = path.lstat()
    fields = ("st_dev", "st_ino", "st_size", "st_mtime_ns", "st_ctime_ns", "st_mode", "st_nlink")
    need(size == before.st_size and all(getattr(before, key) == getattr(after, key) for key in fields),
         "every complete input remains stable during its read")
    return dict(bytes=size, sha256=digest.hexdigest())


def sources():
    names = [HERE / name for name in CURRENT_FILES]
    names += [ROOT / ".github/workflows/hia-direct104-ieee-model-readback.yml",
              ROOT / ".github/workflows/hia-direct104-reference-failure-diagnostic.yml"]
    return {path.relative_to(ROOT).as_posix():identity(path) for path in names}


def checked():
    path = HERE / "check.py"
    raw = path.read_bytes()
    need(hashlib.sha256(raw).hexdigest() == CHECK_SHA, "whole actual current source checker")
    spec = importlib.util.spec_from_file_location("direct104_actual_operand_source_check", path)
    module = importlib.util.module_from_spec(spec)
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), module.__dict__)
    need(path.read_bytes() == raw, "complete source checker unchanged")
    return module


def workflow_inverse(source):
    ledger = json.loads((HERE / "workflow-edits.json").read_bytes())
    original = (ROOT / ledger["original"]["path"]).read_bytes()
    current = (ROOT / ledger["current"]["path"]).read_bytes()
    need(ledger["schema"] == "heptatorch.direct104.complete-operand-readback-workflow-inverse.v1"
         and ledger["original"] == dict(path=".github/workflows/hia-direct104-reference-failure-diagnostic.yml",
             bytes=12668, sha256="da402004282d1a74e32bbcf053e0a3c9a7b77f5c2e681b19eef69d24dc3f40a2")
         and ledger["current"]["path"] == ".github/workflows/hia-direct104-ieee-model-readback.yml"
         and source.identity(original) == {key:ledger["original"][key] for key in ("bytes", "sha256")}
         and source.identity(current) == {key:ledger["current"][key] for key in ("bytes", "sha256")}
         and source.edit(original, ledger["whole_source_edits"]) == current
         and source.edit(current, ledger["whole_source_edits"], True) == original,
         "entire original immutable-artifact workflow retained through a complete byte inverse")
    return dict(original=ledger["original"], current=ledger["current"],
                edits=len(ledger["whole_source_edits"]), full_inverse=True)


def complete_math(model, reader, old_model, path, population, output):
    before = identity(path)
    outcomes, count, backwards, phases_count = [], 0, 0, 0
    content = hashlib.sha256()
    decoded_bytes = 0
    exact_changed = []
    controls = None
    with gzip.open(path, "rb") as stream:
        for index, raw in enumerate(stream):
            need(index < 104 and raw.endswith(b"\n") and raw.strip(),
                 "one complete original retained canonical JSON record")
            row = json.loads(raw)
            recipe = population[index]
            need(raw == (canonical(row) + "\n").encode()
                 and row["recipe"] == recipe and row["id"] == recipe["id"]
                 and row["recipe_sha256"] == model.fixtures.digest(recipe)
                 and row["actual_torch_executed"] is True and row["native_executed"] is False,
                 "all actual original recipes, IDs, call trajectories and full raw JSON remain unchanged")
            old = old_model.gradients(recipe)
            new = model.gradients(recipe)
            need(len(old) == len(new) == 8, "all eight original backward gradients")
            changed = []
            for step, (previous, current) in enumerate(zip(old, new)):
                fields = [key for key in model.CORE_FIELDS if previous[key] != current[key]]
                need(set(fields) <= {"logical_hex", "physical_hex"},
                     "operand-aware addition never changes any original layout, Version or Storage extent")
                if fields:
                    changed.append(dict(backward=step, fields=fields,
                        old_full_gradient_sha256=hashlib.sha256(canonical(previous).encode()).hexdigest(),
                        new_full_gradient_sha256=hashlib.sha256(canonical(current).encode()).hexdigest()))
            if changed:
                exact_changed.append(index)
            need(bool(changed) == (index in REJECTIONS),
                 "all88 old passing rows remain bit identical; only the16 actual model rejections change")
            proof = model.validate_row(recipe, row, reader.validate_snapshot)
            outcome = row["outcome"]
            need(outcome["status"] == "success" and len(outcome["backward"]) == 8
                 and all(item["status"] == "success" for item in outcome["backward"])
                 and len(outcome["phases"]) == 16,
                 "every actual graph, backward and complete lifetime phase retained")
            if index == 0:
                controls = reader.observed_controls(model, recipe, row)
                need(controls["status"] == "PASS_COMPLETE_OBSERVED_DIRECT_LAYOUT104_NEGATIVE_CONTROLS"
                     and controls["rejected"] == 12 and controls["original_unchanged"] is True,
                     "all original complete actual-observation corruptions rejected")
            item = dict(index=index, id=recipe["id"], dtype=recipe["dtype"], rank=recipe["rank"],
                        layout=recipe["layout"], category=recipe["category"],
                        complete_original_row=dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest()),
                        unchanged_first_layout=True, unchanged_all_Versions=True,
                        full_original_validator_proof=proof,
                        changed_original_expected_gradients=changed,
                        actual_8_backward_targets=[value["target"] for value in outcome["backward"]],
                        current_gradient_versions=[value["version"] for value in new])
            outcomes.append(item)
            count += 1
            backwards += 8
            phases_count += 16
            content.update(raw)
            decoded_bytes += len(raw)
            print(canonical(dict(status="PASS_COMPLETE_DIRECT104_OPERAND_AWARE_ROW",
                index=index, id=recipe["id"], original_expected_gradient_changed=bool(changed))), flush=True)
    need(count == len(population) == len(outcomes) == 104
         and backwards == 832 and phases_count == 1664
         and exact_changed == list(REJECTIONS),
         "complete fixed104/832/1664 population and all and only16 actual migrated model rows")
    need(identity(path) == before and controls is not None,
         "all original compressed bytes unchanged through complete gzip EOF and corruption controls")
    dump(output / "complete104-current-model.json", outcomes)
    dump(output / "original12-observation-controls.json", controls)
    return dict(status="PASS_COMPLETE_DIRECT104_ACTUAL_OPERAND_MATH_READBACK",
                graphs=count, backwards=backwards, lifetime_phases=phases_count,
                old_passing_rows_preserved=88, actual_rejected_rows_corrected=16,
                actual_rejection_indices=exact_changed,
                complete_decoded_stream=dict(bytes=decoded_bytes, sha256=content.hexdigest()),
                full_readback=identity(output / "complete104-current-model.json"),
                original_observation_controls=identity(output / "original12-observation-controls.json"),
                current_model_used_for_all_complete_original_predicates=True,
                all_actual_input_and_observation_bytes_unchanged=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "actual unoptimized isolated Python -I -S -B")
    output = args.output.absolute()
    need(output == output.resolve() and not output.exists(), "new complete readback directory")
    output.mkdir(parents=True)
    original_argv = list(sys.argv)
    report = dict(schema="heptatorch.direct104.actual-operand-math-readback.v1", status="RUNNING",
                  current_consumer=dict(pid=os.getpid(), argv=original_argv,
                                        python=str(Path(sys.executable).resolve(strict=True))),
                  original_run=49726527910, original_job=153182273594,
                  original_artifact=16967633259, original_run_conclusion="failure",
                  original_failure_reclassified=False, Torch_executed=False, native_executed=False,
                  retained_producer_imported=False, new_actual_reference_executed=False,
                  source_and_math_readback_only=True, full_reference_qualified=False,
                  native_or_reference_qualification_transferred=False,
                  skipped_original_outer_private_after_not_invented=True)
    try:
        current_before = sources()
        source = checked()
        report["workflow_inverse"] = workflow_inverse(source)
        model, reader, predicates, diagnostic, proof = source.check()
        report["complete_source_inverse"] = proof
        original_output = output / "original-diagnostic"
        try:
            sys.argv = [original_argv[0], "--output", str(original_output)]
            diagnostic.main()
        finally:
            sys.argv = original_argv
        original = json.loads((original_output / "report.json").read_bytes())
        need(original["status"] == "PASS_READ_ONLY_EXACT_FAILED_DIRECT104_MODEL_ARTIFACT"
             and original["original_run_conclusion"] == "failure"
             and original["original_failure_reclassified"] is False
             and original["actual_model_readback"]["original_model_counts"] ==
                 dict(actual_success=104, actual_backward_success=832,
                      original_model_pass=88, original_model_rejection=16),
             "complete unchanged original artifact diagnostic independently preserves all16 historical model failures")
        report["complete_original_diagnostic"] = identity(original_output / "report.json")
        report["original_artifact"] = original["artifact"]
        report["zip"] = original["zip"]
        report["archive"] = original["archive"]
        selected = original_output / "selected"
        population = json.loads((selected / "population.json").read_bytes())
        need(population == model.fixtures.cases() and len(population) == 104,
             "complete unchanged104 original source population and archived inputs")
        old_model = diagnostic.pure_module("tests/typed_triangle_direct_layout_v1/model.py",
                                           "direct104_historical_complete_failed_model")
        report["actual_mathematical_readback"] = complete_math(
            model, reader, old_model, selected / "cases.jsonl.gz", population, output)
        _, _, _, _, final_proof = source.check()
        need(final_proof == proof and sources() == current_before
             and diagnostic.fixed_sources() == proof["frozen_source_census"]
             and predicates.assert_actual_module(model) == proof["complete_actual_CodeTypes"]["model"]
             and predicates.assert_actual_module(reader) == proof["complete_actual_CodeTypes"]["reader"]
             and predicates.assert_actual_module(diagnostic) == proof["complete_actual_CodeTypes"]["diagnostic"]
             and "torch" not in sys.modules and sys.argv == original_argv,
             "all current/frozen whole sources, real CodeTypes and observation inputs remain unchanged")
        report.update(status="PASS_DIRECT104_OPERAND_AWARE_MODEL_AND_FULL_RETAINED_MATH",
                      current_complete_source_census=current_before,
                      all_complete_original_archive_bytes_consumed=True,
                      all_original_and_current_source_bytes_unchanged=True)
    except BaseException as error:
        report.update(status="FAIL_DIRECT104_OPERAND_AWARE_READBACK",
                      exception_type=type(error).__name__, message=str(error),
                      traceback=traceback.format_exc())
        raise
    finally:
        dump(output / "report.json", report)
        summary = {name:report[name] for name in (
            "status", "original_run", "original_job", "original_artifact",
            "original_run_conclusion", "original_failure_reclassified",
            "Torch_executed", "native_executed", "full_reference_qualified")}
        if "actual_mathematical_readback" in report:
            summary["actual_mathematical_readback"] = report["actual_mathematical_readback"]
        print(canonical(summary), flush=True)


if __name__ == "__main__":
    main()
