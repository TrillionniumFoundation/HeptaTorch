#!/usr/bin/env python3
"""Attempt all fixed112 through the unchanged2394 numerical/Owner predicates.

Every mismatch is retained as OPEN; an earlier mismatch cannot omit a later
recipe. This driver never changes the original semantic execution function.
"""
import argparse
import gzip
import hashlib
import importlib.util
import json
from pathlib import Path
import sys
import traceback

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
NATIVE = HERE.parent / "rankn_strided_autograd_v1/native.py"
NATIVE_SHA = "d494b1907cd50f4967483ba84f0d7cb1edae8842df0cbf7d94c7420facb81157"
SOURCE = "896cacbabece358c5d29f19b4e779f5ec45877cacedd846ca1c3dcbd419f00b3"
ELF = "7e9295ced3f48f46d6d7dcb6c18749dbc0b2904c9063403fac5d919aa3329b4c"
POPULATION = "6069e43059d8ca09ad2bd65e0dfe35d45656f8c11a48164ae222431efa9cbb41"


def identity(path):
    raw = Path(path).read_bytes()
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def load(path, name, sha=None):
    before = identity(path)
    if sha is not None and before["sha256"] != sha:
        raise ValueError("whole pinned unchanged dependency " + str(path))
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    if identity(path) != before:
        raise ValueError("entire dependency stable through import")
    return module


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("runtime", "build-report", "reference", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    if not (__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode):
        raise ValueError("isolated no-site no-bytecode diagnostic interpreter")
    native = load(NATIVE, "leaf_layout_unchanged2394_native", NATIVE_SHA)
    cases = load(HERE / "cases.py", "leaf_layout_frozen112",
        "cde3b75a4b63fbd42ae1d0e615a8049ac61c5e2dd2813bd048d4de0f7dd64e79")
    reader = load(HERE / "reference_rows.py", "leaf_layout_complete_actual_reader")
    recipes = cases.cases()
    native.s.need(len(recipes) == 112 and cases.digest(recipes) == POPULATION, "all fixed112 before any native command")
    actual, reference = reader.read(args.reference, recipes)
    build = native.bind(args.runtime, args.build_report, SOURCE, ELF)
    args.output.mkdir(parents=True, exist_ok=False)
    paths = set(native.producer_paths()) | {ROOT / name for name in reader.SOURCE_NAMES}
    paths.update((Path(__file__).resolve(), ROOT / "tests/differentiable_view_native_review/owner_client.py"))
    sources = {str(path.relative_to(ROOT)): identity(path) for path in sorted(paths)}
    for name in sources:
        target = args.output / "producer" / name
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes((ROOT / name).read_bytes())
    rows, sessions = [], []
    with gzip.open(args.output / "cases.jsonl.gz", "xb", compresslevel=3) as stream:
        for index, (recipe, observed) in enumerate(zip(recipes, actual)):
            directory = args.output / ("case-%04d" % index)
            directory.mkdir()
            run = native.Runner(args.runtime, directory, owner_cas=True)
            item = dict(id=recipe["id"], recipe_sha256=cases.digest(recipe),
                actual_reference_sha256=cases.digest(observed), directory=directory.name)
            try:
                item.update(status="PASS_ORIGINAL2394_FULL_CASE", outcome=native.execute(run, recipe, observed))
            except BaseException as error:
                run.owner("unchanged-original-comparator-failure-full-owner")
                item.update(status="OPEN_ORIGINAL2394_FULL_CASE", error_type=type(error).__name__,
                    error=repr(error), traceback=traceback.format_exc())
            finally:
                run.finish()
            session = dict(directory=directory.name, frames=run.calls, owner_observations=run.owners,
                rollback_frames=run.rollbacks, exit_code=run.session.exit_code,
                stdout_EOF=True, stderr_EOF=True, owner_storage=run.cas.report())
            native.s.need(session["exit_code"] == 0, "each actual native child exits zero")
            item["session"] = session
            sessions.append(session)
            stream.write(cases.canonical(item) + b"\n")
            stream.flush()
            rows.append({key: item[key] for key in ("id", "status", "directory")})
            print(json.dumps(rows[-1]), flush=True)
    post = native.bind(args.runtime, args.build_report, SOURCE, ELF)
    native.s.need(post == build, "all complete fixed source and build bytes unchanged after diagnostic population")
    native.s.need(reader.read(args.reference, recipes)[1] == reference, "entire original actual reference unchanged")
    native.s.need(all(identity(ROOT / name) == pin for name, pin in sources.items()), "every original and new producer byte unchanged")
    opened = [row for row in rows if row["status"] != "PASS_ORIGINAL2394_FULL_CASE"]
    report = dict(schema="heptatorch.strided-leaf-layout2394.original-diagnostic.v1",
        status="OPEN_NATIVE2394_LEAF_LAYOUT_DIFFERENTIAL" if opened else "PASS_NATIVE2394_LEAF_LAYOUT_DIAGNOSTIC_ONLY",
        cases=len(recipes), complete_population_attempted=True,
        passed_cases=len(rows)-len(opened), open_cases=len(opened), open_case_records=opened,
        original_semantic_execute_and_comparators_unmodified=True, original_native=identity(NATIVE),
        population_sha256=POPULATION, build=build, post_execution_build=post, reference=reference,
        sources=sources, sessions=sessions, complete_cases=identity(args.output / "cases.jsonl.gz"),
        frames=sum(s["frames"] for s in sessions), owner_observations=sum(s["owner_observations"] for s in sessions),
        rollback_frames=sum(s["rollback_frames"] for s in sessions),
        native_executed=True, actual_torch_executed_this_run=False,
        numerical_expected_values_computed=False, failure_reclassified_as_pytorch_success=False,
        whole_population_qualified=not opened, full_pytorch_rewrite_complete=False)
    (args.output / "report.json").write_text(json.dumps(report, sort_keys=True, indent=2) + "\n")
    print(json.dumps({key:report[key] for key in ("status", "cases", "passed_cases", "open_cases")}), flush=True)


if __name__ == "__main__":
    main()
