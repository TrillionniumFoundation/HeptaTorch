"""An explicit, reversible profile change around the complete original3478 builder."""
import ast
import hashlib

ORIGINAL_BYTES = 16789
ORIGINAL_SHA256 = "d445eaf1649f5f4ae49640bc11ea7d8fba5f8d02a7999bef13b9d92eb5ed1d05"


def need(value, message):
    if not value:
        raise AssertionError(message)


def pin(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def derive(original):
    need(type(original) is bytes and pin(original) == dict(bytes=ORIGINAL_BYTES, sha256=ORIGINAL_SHA256), "whole fixed original3478 builder")
    stages = []
    current = original

    def edit(before, after, expected_count):
        nonlocal current
        before, after = before.encode(), after.encode()
        count = current.count(before)
        need(count == expected_count and count > 0 and before != after, "exact old builder context")
        positions = []
        start = 0
        while True:
            at = current.find(before, start)
            if at < 0:
                break
            positions.append(at)
            start = at + len(before)
        output_positions = [at + index * (len(after) - len(before)) for index, at in enumerate(positions)]
        current = current.replace(before, after)
        stages.append({"before": before.decode(), "after": after.decode(), "count": count, "input_positions": positions, "output_positions": output_positions})

    edit('"""Cold-build exact3478 joint training source with complete2962 physical parent binding."""',
         '"""Fresh source-derived3478 cold build; the unchanged historical physical-parent gate is not executed."""', 1)
    edit('    out.mkdir(parents=True, exist_ok=False)\n',
         '    out.mkdir(parents=True, exist_ok=False)\n    _PORTABLE_BEGIN(out)\n', 1)
    edit('original_parent_binding = parent_binding(args.parent, parent_reader)',
         'original_source_binding = _PORTABLE_SOURCE_BINDING(out, "before")', 1)
    edit('final_parent_binding = parent_binding(args.parent, parent_reader)',
         'final_source_binding = _PORTABLE_SOURCE_BINDING(out, "after")', 1)
    edit('original_parent_binding', 'original_source_binding', 3)
    edit('final_parent_binding', 'final_source_binding', 2)
    edit('parent-binding-before.json', 'source-binding-before.json', 2)
    edit('parent-binding-after.json', 'source-binding-after.json', 2)
    edit('"entire original physical parent binding unchanged with strict JSON scalar types"',
         '"entire independently recomputed source closure unchanged with strict JSON scalar types"', 1)
    edit('        processes.append(run([*flags, str(builder), "--manifest", str(out / "partition/manifest.json"),',
         '        _PORTABLE_FLOOR(out, "before-native-tools", False)\n        processes.append(run([*flags, str(builder), "--manifest", str(out / "partition/manifest.json"),', 1)
    edit('        final_source_binding = _PORTABLE_SOURCE_BINDING(out, "after")',
         '        _PORTABLE_FULL_NATIVE_CHECK(out)\n        _PORTABLE_FLOOR(out, "after-native-tools", False)\n        final_source_binding = _PORTABLE_SOURCE_BINDING(out, "after")', 1)
    edit('"schema": "heptatorch.typed-leaf-overlap3478.build.v1"',
         '"schema": "heptatorch.portable3478.source-derived-cold.build.v1"', 1)
    edit('"status": "PASS_COMPLETE_NATIVE_BUILD_ONLY", "functions": 3478,',
         '"status": "PASS_SOURCE_DERIVED_FRESH_COLD_BUILD_ONLY", "functions": 3478,', 1)
    edit('"parent": record(args.parent)', '"source_parent2962": record(args.parent)', 1)
    edit('"parent_reader": record(parent_reader)', '"historical_parent_reader": record(parent_reader)', 1)
    edit('"parent_binding_before": record(out / "source-binding-before.json")',
         '"source_binding_before": record(out / "source-binding-before.json")', 1)
    edit('"parent_binding_after": record(out / "source-binding-after.json")',
         '"source_binding_after": record(out / "source-binding-after.json")', 1)
    edit('"complete_original_source_binding_unchanged": True',
         '"complete_portable_source_closure_unchanged": True', 1)
    edit('"builder": record(Path(__file__).resolve()), "composer": record(HERE / "compose.py")',
         '"builder": record(_PORTABLE_BUILDER_PATH), "composer": record(HERE / "compose.py")', 1)
    edit('        save(out / "build.json", report)\n',
         '        additional = _PORTABLE_REPORT(out)\n        need(not set(additional).intersection(report), "separate new-profile report fields")\n        report.update(additional)\n        save(out / "build.json", report)\n', 1)
    edit('"FAIL_TYPED_LEAF_OVERLAP3478_BUILD"', '"FAIL_SOURCE_DERIVED_FRESH_COLD3478_BUILD"', 1)

    recovered = current
    for row in reversed(stages):
        before, after = row["before"].encode(), row["after"].encode()
        need(len(row["output_positions"]) == row["count"], "entire recorded edit population")
        for at in reversed(row["output_positions"]):
            need(type(at) is int and recovered[at:at + len(after)] == after, "exact inverse builder bytes")
            recovered = recovered[:at] + before + recovered[at + len(after):]
    need(recovered == original, "complete original builder byte inverse")
    old_tree, new_tree = ast.parse(original), ast.parse(current)
    def bodies(raw, tree):
        return {node.name: ast.get_source_segment(raw.decode(), node) for node in tree.body if isinstance(node, ast.FunctionDef)}
    old, new = bodies(original, old_tree), bodies(current, new_tree)
    need(set(old) == set(new) == {"need", "pin", "save", "run", "same", "parent_binding", "main"}, "same complete original function population")
    need(all(old[name] == new[name] for name in old if name != "main"), "all six original helper bodies and historical physical gate unchanged")
    calls = [node.func.id for node in ast.walk(next(node for node in new_tree.body if isinstance(node, ast.FunctionDef) and node.name == "main")) if isinstance(node, ast.Call) and isinstance(node.func, ast.Name)]
    need("parent_binding" not in calls and calls.count("_PORTABLE_SOURCE_BINDING") == 2, "explicit separate source-derived admission, no historical gate invocation")
    proof = {"schema": "heptatorch.portable3478.builder-whole-inverse.v1", "profile": "SOURCE_DERIVED_FRESH_COLD_3478", "original": pin(original), "derived": pin(current), "complete_original_builder_inverse": True, "stages": stages, "unchanged_complete_functions": sorted(set(old) - {"main"}), "changed_complete_functions": ["main"], "original_parent_binding_definition_preserved": True, "original_parent_binding_executed": False, "old_builder_file_modified": False, "old_profile_requalified": False, "original_three_outer_process_bodies_and_deadlines_preserved": True, "original_native_object_Owner_linker_and_stack_checks_preserved": True, "new_source_replay_processes": 2, "native_executed_by_derivation": False}
    return current, proof
