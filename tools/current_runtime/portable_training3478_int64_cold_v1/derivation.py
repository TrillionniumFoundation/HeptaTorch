"""Whole-source inverses for an independently named e891 fresh-cold consumer."""
import ast
import hashlib
import types

ORIGINAL_BUILDER = {"bytes": 16789, "sha256": "d445eaf1649f5f4ae49640bc11ea7d8fba5f8d02a7999bef13b9d92eb5ed1d05"}
PREVIOUS_ADAPTER = {"bytes": 6895, "sha256": "7cdb65d63fb463eb598105fe726b90095112f3a38a7c3be2638d80becbcab1b3"}
PREVIOUS_BINDING = {"bytes": 26182, "sha256": "3969ca2cc801effd29472575e7c75b63e4bc6e499f9ab4e4f52e34293cbe1b5a"}
PREVIOUS_CUSTODY = {"bytes": 6107, "sha256": "901d687e8a4a3497fad72facb038eae0d049c83ff2eaf191a9811e1dde609917"}
PARENT = {"bytes": 11522765, "sha256": "a7d96720b8d61387df347ca8c3508c64512d99fe0d51430f5ed802adddf595a1"}
SOURCE = {"bytes": 11523263, "sha256": "e8910472b0e8d32a9881ddd00184fcbb93196810ffcd6bb592bcb814c4c8a921"}
PROFILE = "SOURCE_DERIVED_FRESH_COLD_3478_INT64_ARGUMENT"


def need(value, message):
    if not value:
        raise AssertionError(message)


def pin(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def definitions(raw):
    lines = raw.splitlines(keepends=True)
    return {node.name: b"".join(lines[node.lineno - 1:node.end_lineno]) for node in ast.parse(raw).body if isinstance(node, ast.FunctionDef)}


def transform(original, changes):
    current, rows = original, []
    for before, after, count in changes:
        before, after = before.encode(), after.encode()
        need(current.count(before) == count and type(count) is int and count > 0 and before != after, "exact predecessor edit population")
        positions, start = [], 0
        for _ in range(count):
            at = current.index(before, start)
            positions.append(at)
            start = at + len(before)
        output = [at + i * (len(after) - len(before)) for i, at in enumerate(positions)]
        current = current.replace(before, after)
        rows.append({"before": before.decode(), "after": after.decode(), "count": count, "input_positions": positions, "output_positions": output})
    recovered = current
    for row in reversed(rows):
        left, right = row["before"].encode(), row["after"].encode()
        for at in reversed(row["output_positions"]):
            need(type(at) is int and recovered[at:at + len(right)] == right, "exact inverse output position")
            recovered = recovered[:at] + left + recovered[at + len(right):]
    need(recovered == original, "whole predecessor bytes restored")
    forward = original
    for row in rows:
        left, right = row["before"].encode(), row["after"].encode()
        for at in reversed(row["input_positions"]):
            need(type(at) is int and forward[at:at + len(left)] == left, "exact forward input position")
            forward = forward[:at] + right + forward[at + len(left):]
    need(forward == current, "whole successor bytes reconstructed")
    return current, {"original": pin(original), "derived": pin(current), "stages": rows, "whole_inverse_exact": True, "whole_forward_exact": True}


def derive_custody(original):
    need(pin(original) == PREVIOUS_CUSTODY, "entire unchanged a7 custody source")
    parent_line = 'SOURCE = {"bytes": 11522765, "sha256": "a7d96720b8d61387df347ca8c3508c64512d99fe0d51430f5ed802adddf595a1"}'
    after_line = 'PARENT_SOURCE = {"bytes": 11522765, "sha256": "a7d96720b8d61387df347ca8c3508c64512d99fe0d51430f5ed802adddf595a1"}\nSOURCE = {"bytes": 11523263, "sha256": "e8910472b0e8d32a9881ddd00184fcbb93196810ffcd6bb592bcb814c4c8a921"}\nPARENT_CONSUMER_LOCK = "939f56c31888721ef3f8a2de93c5976e01adfca88b3199b78cc13e6d0a366a7f"\nSUCCESSOR_SOURCE_LOCK = "bd9ee65324e2e175c111776d123984c9a84c6cd4d9b34ff55a80ffc827fda6fe"'
    derived, proof = transform(original, [
        (parent_line, after_line, 1),
        ('PROFILE = "SOURCE_DERIVED_FRESH_COLD_3478"', 'PROFILE = "SOURCE_DERIVED_FRESH_COLD_3478_INT64_ARGUMENT"', 1),
        ('CODE_FILES = {"build.py", "custody.py", "source_binding.py", "builder_adapter.py", "binding.py"}', 'CODE_FILES = {"build.py", "custody.py", "derivation.py", "binding.py", "custody-inverse.json"}', 1),
        ('"heptatorch.portable3478.cold-consumer-inputs.v1"', '"heptatorch.portable3478-int64.cold-consumer-inputs.v1"', 1),
        ('    files = {}\n    for name, expected in lock["files"].items():', '    need(lock["parent_consumer_lock_sha256"] == PARENT_CONSUMER_LOCK and lock["successor_source_lock_sha256"] == SUCCESSOR_SOURCE_LOCK, "both fixed source consumer closures")\n    files = {}\n    for name, expected in lock["files"].items():', 1),
    ])
    old, new = definitions(original), definitions(derived)
    need(set(old) == set(new) and [n for n in old if old[n] != new[n]] == ["bootstrap"], "all complete original custody functions except explicit lock-schema discriminator unchanged")
    return derived, dict(proof, schema="heptatorch.e891.custody-whole-source-inverse.v1", unchanged_complete_functions=sorted(set(old) - {"bootstrap"}), changed_complete_functions=["bootstrap"], no_physical_identity_or_mode_predicate_removed=True)


def derive_backend(original, previous_adapter):
    need(pin(original) == ORIGINAL_BUILDER and pin(previous_adapter) == PREVIOUS_ADAPTER, "whole original3478 builder and approved a7 source-derived adapter")
    module = types.ModuleType("e891_unchanged_original_source_derived_adapter")
    exec(compile(previous_adapter, "fixed-a7-builder-adapter.py", "exec", dont_inherit=True, optimize=0), module.__dict__)
    previous, parent_proof = module.derive(original)
    changes = [
        ('"""Fresh source-derived3478 cold build; the unchanged historical physical-parent gate is not executed."""', '"""Fresh e891 successor cold: complete a7 reconstruction plus independent Int64 source admission."""', 1),
        ('        save(out / "native-support-before.json", original_support_binding)\n', '        save(out / "native-support-before.json", original_support_binding)\n        successor_source = _E891_APPLY_SOURCE(out)\n', 1),
        ('and native["source_sha256"] == composition["source"]["sha256"]', 'and native["source_sha256"] == successor_source["sha256"]', 1),
        ('final_support_binding = support_reader.bind(support, native_support, out / "aggregate.hepta")', 'final_support_binding = support_reader.bind(support, native_support, out / "parent-aggregate.hepta")', 1),
        ('        save(out / "native-support-after.json", final_support_binding)\n', '        save(out / "native-support-after.json", final_support_binding)\n        _E891_SUPPORT(out, "after")\n', 1),
        ('"heptatorch.portable3478.source-derived-cold.build.v1"', '"heptatorch.portable3478-int64.source-derived-cold.build.v1"', 1),
        ('"PASS_SOURCE_DERIVED_FRESH_COLD_BUILD_ONLY"', '"PASS_SOURCE_DERIVED_E891_FRESH_COLD_BUILD_ONLY"', 1),
        ('"complete_joint_source_inverses":', '"complete_a7_parent_joint_source_inverses":', 1),
        ('"source_admission": record(out / "source-admission.json")', '"parent_source_admission": record(out / "source-admission.json")', 1),
        ('"composer": record(HERE / "compose.py")', '"parent_composer": record(HERE / "compose.py")', 1),
        ('"native_support_before": record(out / "native-support-before.json")', '"parent_native_support_before": record(out / "native-support-before.json")', 1),
        ('"native_support_after": record(out / "native-support-after.json")', '"parent_native_support_after": record(out / "native-support-after.json")', 1),
        ('"FAIL_SOURCE_DERIVED_FRESH_COLD3478_BUILD"', '"FAIL_SOURCE_DERIVED_E891_FRESH_COLD3478_BUILD"', 1),
    ]
    derived, proof = transform(previous, changes)
    old, new = definitions(original), definitions(derived)
    need(set(old) == set(new) == {"need", "pin", "save", "run", "same", "parent_binding", "main"}, "same complete original function population")
    need(all(old[name] == new[name] for name in old if name != "main"), "all six complete original helpers, process body and unused historical physical gate preserved")
    calls = [n.func.id for n in ast.walk(next(n for n in ast.parse(derived).body if isinstance(n, ast.FunctionDef) and n.name == "main")) if isinstance(n, ast.Call) and isinstance(n.func, ast.Name)]
    need("parent_binding" not in calls and calls.count("_PORTABLE_SOURCE_BINDING") == 2 and calls.count("_E891_APPLY_SOURCE") == 1 and calls.count("_E891_SUPPORT") == 1, "complete source-only predecessor boundaries and one explicit successor handoff")
    return derived, {"schema": "heptatorch.e891.complete-builder-chain-inverse.v1", "profile": PROFILE, "original": pin(original), "derived": pin(derived), "complete_original_a7_profile_derivation": parent_proof, "complete_e891_additional_derivation": proof, "unchanged_complete_original_functions": sorted(set(old) - {"main"}), "original_parent_binding_executed": False, "original_three_processes_and_deadlines_retained": True, "original_full_native_predicates_retained": True, "parent_source_before_successor_is_actual_a7": True, "historical_qualification_transferred": False}


def derive_artifact_reader(original):
    need(pin(original) == PREVIOUS_BINDING, "whole complete original a7 source-derived artifact reader")
    derived, proof = transform(original, [
        ('def artifact_bind(native_root, prepared):\n    K = custody()\n', 'def artifact_bind(native_root, prepared, successor_prepared, K):\n', 1),
        ('    profile = "portable3478_source_derived_cold"\n', '    profile = "portable3478_int64_source_derived_cold"\n', 1),
        ('    expected_partition = prepared / "generated/partition"\n', '    expected_partition = Path(successor_prepared) / "generated/partition"\n', 1),
        ('"heptatorch.portable3478.actual-native-artifact-binding.v1"', '"heptatorch.portable3478-int64.actual-native-artifact-binding.v1"', 1),
        ('"PASS_COMPLETE_FRESH3478_NATIVE_ARTIFACTS_ONLY"', '"PASS_COMPLETE_FRESH3478_INT64_NATIVE_ARTIFACTS_ONLY"', 1),
    ])
    old, new = definitions(original), definitions(derived)
    need(set(old) == set(new) and [name for name in old if old[name] != new[name]] == ["artifact_bind"], "only the selected artifact entry gains the explicit successor partition and fixed custody")
    return derived, dict(proof, schema="heptatorch.e891.artifact-reader-whole-inverse.v1", unchanged_complete_functions=sorted(set(old) - {"artifact_bind"}), changed_complete_functions=["artifact_bind"], unchanged_original_f91c_artifact_reader=True, all96_original_artifacts_and38_actual_native_inputs_retained=True, old_bind_or_pair_entry_not_called=True, artifact_entry_arguments=["native_root", "parent_prepared", "successor_prepared", "fixed_successor_custody"])
