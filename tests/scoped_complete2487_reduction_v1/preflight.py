#!/usr/bin/env python3
"""Source-only population, whole-inverse and active callable checks; no Torch/native."""
import argparse
import ast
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
    legacy_path = ROOT / "tests/legacy_autograd_session_reduction_v1/preflight.py"
    legacy_raw = legacy_path.read_bytes()
    source.need(source.identity(legacy_raw) == dict(bytes=14429,
        sha256="422fb2d98d47f5c1f0199b9dbcf6876386eb7bbd07a1de5ed9dad9a0875735d4"), "whole original legacy reduction source preflight")
    legacy_preflight = module(legacy_path, "scoped_complete_frozen_legacy_reduction_preflight").check(inputs)
    source.need(legacy_path.read_bytes() == legacy_raw
                and legacy_preflight["source_proof"] == proof["complete_frozen_legacy2487_source_proof"]
                and legacy_preflight["status"] == "PASS_COMPLETE_INT32_REDUCTION_SOURCE_PREFLIGHT"
                and legacy_preflight["negative_controls"] == 12
                and legacy_preflight["receiving_negative_controls"] == 24
                and len(legacy_preflight["complete_CLI_main_guards"]) == 16
                and legacy_preflight["I64_receiving_guard_controls"] == 2
                and legacy_preflight["canonical2483_guard_controls"] == 2
                and legacy_preflight["native_executed"] is legacy_preflight["actual_Torch_executed"] is False,
                "the whole original population/source/CLI/image guard preflight executes without qualification transfer")
    guard_tests = [ast.parse('if __name__ == "__main__":\n    main()\n').body[0],
                   ast.parse('if __name__ == "__main__":\n    sys.exit(main())\n').body[0]]
    allowed_guards = {ast.dump(node, include_attributes=False) for node in guard_tests}
    def guarded(raw):
        tree = ast.parse(raw)
        source.need(any(isinstance(node, ast.FunctionDef) and node.name == "main" for node in tree.body),
                    "complete command-line script defines its main")
        matches = [node for node in tree.body if isinstance(node, ast.If)
                   and ast.dump(node, include_attributes=False) in allowed_guards]
        source.need(len(matches) == 1 and matches[0] is tree.body[-1],
                    "complete command-line script ends with exactly one effective main guard")
        return matches[0].lineno
    cli_paths = [HERE / name for name in json.loads((HERE / "source-edits.json").read_text())["required_python"]
                 if any(isinstance(node, ast.FunctionDef) and node.name == "main"
                        for node in ast.parse((HERE / name).read_bytes()).body)]
    cli_paths += [ROOT / "tests" / family / name
                  for family in ("rankn_i64_reduce", "rankn_i64_dim_reduce", "rankn_i64_multi_reduce")
                  for name in ("collect_reference.py", "reference.py")]
    cli = {str(path.relative_to(ROOT)):dict(source=source.fact(path), guard_line=guarded(path.read_bytes()))
           for path in cli_paths}
    source.need(len(cli) == 16, "all ten current main-bearing scripts and six original oracle CLI scripts")
    entry_raw = (HERE / "entry.py").read_bytes()
    appended = proof["complete_entrypoint_source_inverse"]["append_literal"].encode()
    guard_counterexamples = []
    for name, candidate in (
            ("missing-guard", entry_raw[:-len(appended)]),
            ("wrong-name-guard", entry_raw[:-len(appended)] + appended.replace(b"__main__", b"__never_main__")),
            ("guard-without-invocation", entry_raw[:-len(appended)] + b'\n\nif __name__ == "__main__":\n    pass\n')):
        try:
            guarded(candidate)
        except AssertionError:
            guard_counterexamples.append(name)
        else:
            raise AssertionError("non-executing command-line entry admitted: " + name)
    source.need(len(guard_counterexamples) == 3, "all three empty successful CLI regressions rejected")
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
    receiving_negative = []
    receiver = json.loads((HERE / "receiver-edits.json").read_bytes())
    for name, item in receiver["files"].items():
        original = (ROOT / item["path"]).read_bytes()
        current = (HERE / name).read_bytes()
        try:
            source.verify_derivation(original, current + b"\n# unadmitted receiving edit\n", item)
        except AssertionError:
            receiving_negative.append(name)
        else:
            raise AssertionError("changed legacy-session2487 receiving source admitted: " + name)
    source.need(len(receiving_negative) == 24, "all complete receiving source changes rejected")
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
    current_functions = proof["receiving_binding"]["functions"]
    source.need(current_functions == 2487, "the final complete receiving image function count")
    all_raw, all_record = source.virtual("all-native")
    expected_guard = ast.parse(
        'need(build_binding["functions"] == ' + str(current_functions) +
        ', "expected complete ' + str(current_functions) + '-function candidate")').body[0]
    def all_binding_guard(raw):
        tree = ast.parse(raw)
        mains = [node for node in tree.body if isinstance(node,ast.FunctionDef) and node.name == "main"]
        source.need(len(mains) == 1,"one whole original I64 all-reduction main")
        matches = [node for node in mains[0].body
                   if ast.dump(node,include_attributes=False) ==
                      ast.dump(expected_guard,include_attributes=False)]
        source.need(len(matches) == 1,"actual full virtual I64 body admits the final receiving function count")
        return matches[0]
    actual_guard = all_binding_guard(all_raw)
    guard_program = compile(ast.Module(body=[actual_guard],type_ignores=[]),
                            "complete-original-I64-receiving-guard","exec",dont_inherit=True,optimize=0)
    exec(guard_program,dict(need=source.need,build_binding=dict(functions=current_functions)))
    image_guard_counterexamples = []
    stale_guard = all_raw.replace(
        b'need(build_binding["functions"] == 2487, "expected complete 2487-function candidate")',
        b'need(build_binding["functions"] == 2413, "expected complete 2413-function candidate")')
    for label,call in (
        ("stale-full-virtual-2413-guard",lambda:all_binding_guard(stale_guard)),
        ("old-2413-binding-against-actual-guard",
         lambda:exec(guard_program,dict(need=source.need,build_binding=dict(functions=2413))))):
        try:
            call()
        except AssertionError:
            image_guard_counterexamples.append(label)
        else:
            raise AssertionError("stale I64 receiving image admitted: "+label)
    source.need(len(image_guard_counterexamples) == 2,
                "both stale executed-source and stale receiving-binding regressions refused")
    legacy_image_guard_counterexamples = []
    stale_canonical = all_raw.replace(
        b'need(build_binding["functions"] == 2487, "expected complete 2487-function candidate")',
        b'need(build_binding["functions"] == 2483, "expected complete 2483-function candidate")')
    for label,call in (
        ("stale-full-virtual-canonical2483-guard",lambda:all_binding_guard(stale_canonical)),
        ("canonical2483-binding-against-current-guard",
         lambda:exec(guard_program,dict(need=source.need,build_binding=dict(functions=2483))))):
        try:
            call()
        except AssertionError:
            legacy_image_guard_counterexamples.append(label)
        else:
            raise AssertionError("old canonical image admitted as the repaired image: "+label)
    source.need(len(legacy_image_guard_counterexamples) == 2,
                "both complete original2413 controls and both old canonical2483 controls remain refused")
    current = {}
    for name in ("cases.py", "arithmetic.py", "native_support.py", "numerical.py", "raw_reader.py",
                 "controls.py", "reference_reader.py", "native.py", "resources.py", "i64.py", "entry.py"):
        value = module(HERE / name, "complete_reduction_preflight_" + name[:-3])
        current[name] = source.live_code(value, HERE / name)
    source.need(source.check() == proof and legacy_path.read_bytes() == legacy_raw
                and legacy_preflight["families"] == families
                and legacy_preflight["Int32"] == recipes.POPULATION,
                "complete originals and current source and all population counts unchanged after all preflight imports")
    return dict(status="PASS_COMPLETE_INT32_REDUCTION_SOURCE_PREFLIGHT",
        source_proof=proof, families=families, Int32=recipes.POPULATION,
        complete_frozen_legacy2487_source_preflight=legacy_preflight,
        guarded_parent_and_candidate_four_cold_admission_required=True,
        complete_current_physical_admissions_required=True,
        actual_regular_successes=success, selected_empty_errors=empty, invalid_axis_calls=invalid,
        alias_lifecycles=lifetime, expected_native_frames=frames + 255,
        original_complete_entries=entries, current_complete_callable_CodeTypes=current,
        complete_source_counterexamples=negative, negative_controls=len(negative),
        complete_receiving_counterexamples=receiving_negative, receiving_negative_controls=24,
        complete_CLI_main_guards=cli, CLI_guard_counterexamples=guard_counterexamples,
        complete_I64_all_virtual_source=all_record,actual_I64_receiving_guard_line=actual_guard.lineno,
        current_receiving_functions=current_functions,I64_receiving_guard_counterexamples=image_guard_counterexamples,
        I64_receiving_guard_controls=2,original_I64_main_executed_by_source_preflight=False,
        canonical2483_guard_controls=2,canonical2483_guard_counterexamples=legacy_image_guard_counterexamples,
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
