#!/usr/bin/env python3
"""Source-only population, whole-inverse and active callable checks; no Torch/native."""
import argparse
import importlib.util
import json
from pathlib import Path
import struct

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def module(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    loaded = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(loaded)
    return loaded


def check(inputs=None):
    source = module(HERE / "sources.py", "reduction_complete_preflight_source")
    proof = source.check(inputs)
    recipes = module(HERE / "cases.py", "reduction_complete_preflight_cases")
    arithmetic = module(HERE / "arithmetic.py", "reduction_independent_source_shapes")
    rows = recipes.cases()
    families = {}
    for family, directory, count in (("all", "rankn_i64_reduce", 1263),
                                      ("dim", "rankn_i64_dim_reduce", 1334),
                                      ("multi", "rankn_i64_multi_reduce", 489)):
        original = module(ROOT / "tests" / directory / "cases.py", "original_" + family + "_geometry")
        before = original.cases()
        after = [row for row in rows if row["family"] == family]
        source.need(len(before) == len(after) == count
                    and [row["id"] for row in before] == [row["original_id"] for row in after],
                    "complete original geometry count and order")
        for a, b in zip(before, after):
            for field in ("shape", "strides", "offset", "storage_elements", "layout", "pattern"):
                source.need(a[field] == b[field], "unchanged original 64-bit geometry: " + field)
            source.need(b["dtype"] == 7 and b["width"] == 4
                        and len(bytes.fromhex(b["physical_hex"])) == b["storage_elements"] * 4,
                        "complete Int32 physical Storage")
        families[family] = dict(cases=count, complete_original_geometry_and_order_preserved=True)
    source.need(recipes.base.MIN == -(1 << 31) and recipes.base.MAX == (1 << 31) - 1
                and recipes.base.MASK == (1 << 32) - 1
                and recipes.base.GEOMETRY_MIN == -(1 << 63)
                and recipes.base.GEOMETRY_MAX == (1 << 63) - 1
                and recipes.MASK == recipes.base.GEOMETRY_MASK == (1 << 64) - 1,
                "32-bit data and full64-bit geometry remain separate")
    success = empty = invalid = calls = lifetime = frames = 0
    for row in rows:
        succeeded = refused = 0
        for request in recipes.requests(row):
            calls += 1
            try:
                arithmetic.plan(row["shape"], request)
            except arithmetic.Refusal as error:
                source.need(error.status == 2 and request["action"] in (3, 4), "only selected-empty regular domain errors")
                empty += 1
                refused += 1
            else:
                success += 1
                succeeded += 1
        for request in recipes.invalid_requests(row):
            try:
                arithmetic.plan(row["shape"], request)
            except arithmetic.Refusal as error:
                source.need(error.status == 2, "invalid normalized axes remain shape errors")
                invalid += 1
                refused += 1
            else:
                raise AssertionError("invalid original axes accepted")
        selected = recipes.selected_lifetime(row)
        lifetime += selected
        frames += 3 + 2 * ((succeeded + 31) // 32) + refused + 6 * selected
    source.need((len(rows), calls, success, empty, invalid, lifetime) == (3086, 325275, 321811, 3464, 2060, 29),
                "every complete regular selection, dtype expansion and alias lifecycle")
    source.need(len(recipes.unsupported_requests()) == 39, "every actual unsupported Torch overload will execute")
    negative = []
    ledger = json.loads((HERE / "source-edits.json").read_text())
    for name, item in ledger["files"].items():
        original = (ROOT / item["path"]).read_bytes()
        current = (HERE / name).read_bytes()
        try:
            source.verify_derivation(original, current + b"\n# unadmitted edit\n", item)
        except AssertionError:
            negative.append("physical:" + name)
        else:
            raise AssertionError("unadmitted complete producer accepted")
    for key, item in ledger["original_I64_virtual_entries"].items():
        original = (ROOT / item["path"]).read_bytes()
        raw, _ = source.virtual(key)
        try:
            source.verify_derivation(original, raw + b"\n# unadmitted original edit\n", item)
        except AssertionError:
            negative.append("original:" + key)
        else:
            raise AssertionError("unadmitted original I64 body accepted")
    try:
        source.need(len(rows[:-1]) == 3086, "complete matrix is mandatory")
    except AssertionError:
        negative.append("removed-physical-case")
    source.need(len(negative) == 12, "all exact source and population counterexamples rejected")
    # Load whole original entry bodies with a non-executing binding sentinel.
    # No original main is invoked by this source-only check.
    adapter = module(HERE / "i64.py", "preflight_whole_original_I64_adapter")
    def no_execution(*args, **kwargs):
        raise AssertionError("source preflight must not execute any runtime admission or original main")
    context = dict(bind_build=no_execution)
    entries = {}
    for family, names in (("all", ("native", "replay")),
                          ("dim", ("native", "replay", "resources", "resources-replay")),
                          ("multi", ("native", "replay", "controls", "controls-replay"))):
        for name in names:
            loaded, record = adapter.program(family, name, context)
            entries[family + "-" + name] = record
    current = {}
    for name in ("cases.py", "arithmetic.py", "native_support.py", "numerical.py", "raw_reader.py",
                 "controls.py", "reference_reader.py", "native.py", "resources.py", "i64.py", "entry.py"):
        value = module(HERE / name, "complete_reduction_preflight_" + name[:-3])
        current[name] = source.live_code(value, HERE / name)
    source.need(source.check() == proof, "complete originals and current source unchanged after all preflight imports")
    return dict(status="PASS_COMPLETE_INT32_REDUCTION_SOURCE_PREFLIGHT",
        source_proof=proof, families=families, Int32=recipes.POPULATION,
        actual_regular_successes=success, selected_empty_errors=empty, invalid_axis_calls=invalid,
        alias_lifecycles=lifetime, expected_native_frames=frames + 255,
        original_complete_entries=entries, current_complete_callable_CodeTypes=current,
        complete_source_counterexamples=negative, negative_controls=len(negative),
        original_native_processes=576, new_native_processes=100, total_native_processes=676,
        native_executed=False, actual_Torch_executed=False, numerical_qualification_transferred=False)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    result = check()
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
    print(json.dumps({key: value for key, value in result.items()
                      if key not in ("source_proof", "original_complete_entries", "current_complete_callable_CodeTypes")},
                     sort_keys=True))


if __name__ == "__main__":
    main()
