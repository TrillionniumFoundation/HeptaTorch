#!/usr/bin/env python3
"""Recompute the archived full3043 mismatch census with its exact comparer.

This only examines immutable historical observations. It never launches a
native process and cannot establish the status of a newer source or image.
"""
import argparse
from collections import Counter
import importlib.util
import json
from pathlib import Path
import re
import sys

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("_original_cast_census_records", HERE / "records.py")
R = importlib.util.module_from_spec(spec)
spec.loader.exec_module(R)


def ranges(ids):
    result = []
    for value in sorted(ids):
        if result and value == result[-1][1] + 1:
            result[-1][1] = value
        else:
            result.append([value, value])
    return result


def empty():
    return {"cases": 0, "matched": 0, "mismatched": 0, "fields": 0, "errors": 0, "values": 0}


def tally(counts, observation, differences):
    counts["cases"] += 1
    counts["matched" if not differences else "mismatched"] += 1
    counts["fields"] += len(differences)
    counts["errors" if observation["kind"] == "error" else "values"] += 1


def make_census(package):
    plan, expected = R.load_population(package)
    observer, custody = R.load_observer(package)
    old = R.parse_json(R.archived_original(package, "MATCHING_OBSERVATIONS.json"))
    old_report = R.parse_json(R.archived_original(package, "MATCHING_REPORT.json"))
    R.require([r["case_id"] for r in old] == list(range(3043)), "whole historical matching population")
    counts, groups, sources, errors, paths, matched, failed, diffs = empty(), {}, {}, {}, Counter(), [], [], []
    for case, wanted, got in zip(plan["cases"], expected, old):
        ds = observer["diff"](wanted, got)
        diffs.append(ds)
        tally(counts, got, ds)
        tally(groups.setdefault(case["group"], empty()), got, ds)
        source_key = case["source"] + ("/rank1-4" if case["rank"] <= 4 else "/rank5-6")
        tally(sources.setdefault(source_key, empty()), got, ds)
        (failed if ds else matched).append(case["id"])
        paths.update(re.sub(r"/\d+(?=/|$)", "/*", d["path"]) for d in ds)
        if got["kind"] == "error":
            key = json.dumps({"source": case["source"], "rank_band": source_key.split("/")[1],
                              "stage": got["stage"], "error": got["error"]}, sort_keys=True)
            errors.setdefault(key, []).append(case["id"])
    expected_counts = {"cases": 3043, "matched": 179, "mismatched": 2864,
                       "fields": 5290, "errors": 2659, "values": 384}
    R.require(counts == expected_counts, "historical full3043 census changed")
    R.require({k: old_report["counts"][k] for k in counts} == counts,
              "independent census disagrees with the archived report")
    populations = {}
    for name in ("half318", "highrank196"):
        chosen = R.select_cases(plan, name)
        population = {"counts": empty(), "source_counts": dict(Counter(c["source"] for c in chosen)),
                      "group_counts": dict(Counter(c["group"] for c in chosen)),
                      "case_id_ranges_inclusive": ranges(c["id"] for c in chosen)}
        for case in chosen:
            tally(population["counts"], old[case["id"]], diffs[case["id"]])
        populations[name] = population
    return {"schema": "heptatorch.archived-original3043-census.v1",
            "status": "PASS_RECOMPUTED_HISTORICAL_CENSUS",
            "repository_commit": "77bfdeb6f0094f69c3d0c13a329648bd95a27b61",
            "records_package": "tools/current_runtime/unified_public_interfaces_original3043_records_r47_v1",
            "fixed_input_identities": R.PINS, "observer_identities": R.OBSERVER_PINS,
            "archived_native": old_report["native"], "counts": counts,
            "by_group": groups, "by_source_and_rank": sources,
            "source_or_to_errors": [{**json.loads(key), "cases": len(ids),
                                     "case_id_ranges_inclusive": ranges(ids)}
                                    for key, ids in sorted(errors.items())],
            "strict_difference_paths_with_list_indexes_grouped": dict(sorted(paths.items())),
            "matched_case_id_ranges_inclusive": ranges(matched),
            "mismatched_case_id_ranges_inclusive": ranges(failed),
            "original_half_populations": populations,
            "strict_comparer_sha256": custody["strict_comparer"]["sha256"],
            "native_executed": False, "Torch_executed": False,
            "new_source_or_image_admitted": False, "full_PyTorch_qualification": False}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--records-package", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    R.require(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
              and not sys.flags.optimize, "run with python3 -I -S -B")
    result = make_census(args.records_package.absolute())
    args.output.parent.mkdir(parents=True, exist_ok=True)
    receipt = R.write_new(args.output, result)
    print(json.dumps({"status": result["status"], "counts": result["counts"], "report": receipt}, sort_keys=True))


if __name__ == "__main__":
    main()
