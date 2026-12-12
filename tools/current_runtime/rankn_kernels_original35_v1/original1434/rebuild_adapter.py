#!/usr/bin/env python3
"""Regenerate the three visible 1434 adapters from exact retained 1347 files.

Only declared one-occurrence edits are permitted. The full inverse is checked
before any output is written. This program performs no native qualification.
"""
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
PINS = {
    "prepare.py": "c357e8d240d34710e4a9f63e46abf299810cbb0cc6467c88aca85bd12632efb4",
    "run.py": "372197c95e61585c9e652162c635941243975501b34f7bd87570e24861cae036",
    "scope.py": "631a7a75574477ea3bcef45a4bf68811bf260fb5a7c684e5770a640bd91ba03d",
}
OLD_SOURCE = "085c515adebe208413a331fff5a2324ecfaed8253391acdfa0228a8f0ea6d16e"
SOURCE = "277323709c31f9ae4c863d290da9820541b7dcd7f604baae357dc8c2dcc5b8b7"
OLD_IMAGE = "5817ac86683f533180ee74daccb62ed74a3cd3e5ff51adae099ef57db4a50260"
IMAGE = "69c5f7e735139a2eaef0c27834c37f565bd31b8e555b4bc095b5ad757cdafad7"


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def need(ok, message):
    if not ok:
        raise ValueError(message)


def derive(name, edits):
    original = (HERE / "original" / name).read_bytes()
    need(sha(original) == PINS[name], "entire original script: " + name)
    current, rows = original, []
    for label, before, after in edits:
        a, b = before.encode(), after.encode()
        need(current.count(a) == 1 and b not in current, "one edit anchor: " + name + " / " + label)
        current = current.replace(a, b, 1)
        rows.append(dict(label=label, before=before, after=after, count=1))
    restored = current
    for row in reversed(rows):
        a, b = row["before"].encode(), row["after"].encode()
        need(restored.count(b) == 1, "one complete inverse anchor")
        restored = restored.replace(b, a, 1)
    need(restored == original, "whole original script recovered")
    compile(current, str(HERE / name), "exec", dont_inherit=True, optimize=0)
    return current, dict(original_sha256=sha(original), derived_sha256=sha(current),
        replacements=rows, whole_file_inverse_exact=True)


def source_pin():
    return ("fixed complete source identity", 'SOURCE = "' + OLD_SOURCE + '"', 'SOURCE = "' + SOURCE + '"')


def image_pin():
    return ("fixed actual linked image identity", 'IMAGE = "' + OLD_IMAGE + '"', 'IMAGE = "' + IMAGE + '"')


def main():
    scope_edits = [
        ("scope subject description", "tests execute the complete 1347-function image", "tests execute the complete 1434-function image"),
        source_pin(),
        ("complete body census", 'need(len(result) == 1347, "all 1347 complete bodies")', 'need(len(result) == 1434, "all 1434 complete bodies")'),
        ("scope report census", "actual_functions=1347,", "actual_functions=1434,"),
        ("complete explicit outer dispatcher sequence",
         'sequence = ("command", "rankn_previous_command", "is_set_to_previous_command", "memory_formats_previous_command")',
         'sequence = ("command", "rankn_index_select_previous_command", "rankn_i64_compare_previous_command", "rankn_i64_multi_previous_command", "rankn_i64_dim_previous_command", "rankn_i64_default_previous_command", "rankn_i64_binary_previous_command", "rankn_i64_reduce_previous_command", "rankn_previous_command", "is_set_to_previous_command", "memory_formats_previous_command")'),
        ("every new opcode has one explicit destination", 'excluded = {147: "rankn_command",',
         'excluded = {154: "rankn_index_select_command", 153: "rankn_i64_compare_command", 152: "rankn_i64_multi_command", 151: "rankn_i64_dim_command", 150: "rankn_i64_default_command", 149: "rankn_i64_binary_command", 148: "rankn_i64_reduce_command", 147: "rankn_command",'),
        ("expanded dispatcher high-bit and unregistered controls",
         'representatives = sorted(set(range(150)) | {1 << 32, (1 << 32) + 147, MASK})',
         'representatives = sorted(set(range(157)) | {1 << 32, (1 << 32) + 147, (1 << 32) + 154, MASK})'),
        ("Owner predicate also checks every newly registered opcode",
         'for opcode in sorted(set(range(150)) | {1 << 32, (1 << 32) + 142, MASK}):',
         'for opcode in sorted(set(range(157)) | {1 << 32, (1 << 32) + 142, (1 << 32) + 154, MASK}):'),
    ]
    prepare_edits = [
        source_pin(), image_pin(),
        ("source-only predecessor reuse describes current subject", "as a result for the new 1347 image.", "as a result for the new 1434 image."),
        ("explicit actual repositories and independent cold directories",
         '    predecessor, output, build_root, old_repo = [p.resolve(strict=True) for p in (args.predecessor, args.output, args.build_root, args.source_repository)]\n',
         '    predecessor, output, candidate_repo, old_repo = [p.resolve(strict=True) for p in (args.predecessor, args.output, args.candidate_repository, args.source_repository)]\n'
         '    first, second = [p.resolve(strict=True) for p in (args.first_build, args.second_build)]\n'
         '    source_manifest = args.source_manifest.resolve(strict=True)\n'
         '    need(first != second, "two distinct actual cold build directories")\n'),
        ("the writable prepared copy is separate from current source and both cold builds",
         '    need(predecessor != output and not output.is_relative_to(predecessor) and not output.is_relative_to(old_repo), "physically isolated successor output")\n',
         '    need(predecessor != output and not output.is_relative_to(predecessor) and not output.is_relative_to(old_repo), "physically isolated successor output")\n'
         '    need(all(not output.is_relative_to(path) and not path.is_relative_to(output)\n'
         '             for path in (candidate_repo, first, second)), "successor output is separate from current source and cold build inputs")\n'),
        ("bind the full exact adapter derivation before preparation",
         '    inputs.bind(Path(__file__).resolve())\n',
         '    inputs.bind(Path(__file__).resolve())\n'
         '    adapter_path = HERE / "verify.py"\n'
         '    adapter = load(adapter_path, inputs.bind(adapter_path), "rankn1434_exact_adapter_derivation")\n'
         '    adapter_proof = adapter.verify(inputs.bind)\n'),
        ("actual compiled aggregate is the composition subject",
         '    source = inputs.bind(build_root / "source/runtime.hepta", SOURCE)\n',
         '    source = inputs.bind(first / "runtime.hepta", SOURCE)\n'),
        ("execute the full frozen 1434 composition graph and retained 1347 body proof",
         '    composer_path = build_root / "repository/tools/current_runtime/rankn_tensor_v1/compose.py"\n'
         '    composer = load(composer_path, inputs.bind(composer_path), "rankn_complete_composer")\n'
         '    parent1317 = Path(args.parent1317).resolve(strict=True)\n'
         '    composed, rank_proof = composer.compose(parent1317)\n'
         '    need(composed == source and rank_proof["whole_1317_inverse"] and rank_proof["whole_draft_inverse"], "complete 1317/draft/1347 source inverses")\n'
         '    for path, row in rank_proof["inputs"].items():\n'
         '        need(len(inputs.bind(Path(path), row["sha256"])) == row["bytes"], "all rank-N source inputs")\n'
         '    rank_contract = json.loads(inputs.bind(composer_path.parent / "original/source-contract.json"))\n',
         '    chain_path = HERE / "source_chain.py"\n'
         '    chain = load(chain_path, inputs.bind(chain_path), "rankn1434_complete_composition_graph")\n'
         '    composed, rank_proof = chain.compose(candidate_repo, inputs.bind)\n'
         '    need(composed == source, "every actual compiled aggregate byte equals frozen 1434 composition")\n'
         '    rank_contract = json.loads(inputs.bind(candidate_repo / "tools/current_runtime/rankn_tensor_v1/original/source-contract.json"))\n'),
        ("complete source proof identifies the actual 1434 population",
         'source_sha256=SOURCE, functions=1347,\n        whole_actual_to_original800_source_chain_verified=True,',
         'source_sha256=SOURCE, functions=1434,\n        whole_actual_to_original800_source_chain_verified=True,'),
        ("explicit 1434 to original800 proof chain labels",
         'complete_1247_to_800=parent_proof, complete_1347_to_1247=bridge, complete_rankn_1317_draft_1347=rank_proof,\n'
         '        rankn_nine_changed_previous_functions=rank_contract["changed_previous_functions"], rankn_opcode=147)',
         'complete_1247_to_800=parent_proof, complete_1434_to_1247=bridge, complete_rankn_1317_draft_1434=rank_proof,\n'
         '        rankn_nine_changed_previous_functions=rank_contract["changed_previous_functions"], rankn_opcodes=list(range(147, 155)),\n'
         '        exact_adapter_derivation=adapter_proof)'),
        ("bind the caller-selected independent complete cold receipts",
         '    for index in (1, 2):\n        root = build_root / ("native-" + str(index))\n',
         '    for root in (first, second):\n'),
        ("complete actual cold source and unit census",
         '("PASS_NATIVE_BUILD_ONLY", SOURCE, IMAGE, 1347, 26), "actual complete 1347 cold receipt")',
         '("PASS_NATIVE_BUILD_ONLY", SOURCE, IMAGE, 1434, 27), "actual complete 1434 cold receipt")'),
        ("prove the supplied source manifest is an actual first cold producer input",
         '    first, second = build_root / "native-1", build_root / "native-2"\n',
         '    manifest_raw = inputs.bind(source_manifest, builds[0]["manifest_sha256"])\n'
         '    need(str(source_manifest) in builds[0]["inputs"]\n'
         '         and builds[0]["inputs"][str(source_manifest)] == dict(bytes=len(manifest_raw), sha256=sha(manifest_raw)),\n'
         '         "source manifest is the exact actual first cold producer input")\n'),
        ("actual frozen portable builder source location", 'portable_path = build_root / "repository" / PORTABLE', 'portable_path = candidate_repo / PORTABLE'),
        ("independent current partition names", 'partition.partition(source, rng, owners, "rankn1347")', 'partition.partition(source, rng, owners, "rankn_index_select1434")'),
        ("independent complete current partition population", 'need(len(planned) == 26, "independently replayed complete partition population")', 'need(len(planned) == 27, "independently replayed complete partition population")'),
        ("current partition proof census", 'source_sha256=SOURCE, functions=1347, units=26, partitioner_sha256=', 'source_sha256=SOURCE, functions=1434, units=27, partitioner_sha256='),
        ("current partition proof prefix", 'module_prefix="rankn1347", source_units=', 'module_prefix="rankn_index_select1434", source_units='),
        ("actual input manifest path in profile", 'source_manifest=str(build_root / "source/manifest.json"),', 'source_manifest=str(source_manifest),'),
        ("current actual two-cold profile census", 'source_sha256=SOURCE, native_sha256=IMAGE, functions=1347, units=26,', 'source_sha256=SOURCE, native_sha256=IMAGE, functions=1434, units=27,'),
        ("original metadata admits exactly 27 actual object identities",
         '("independent 26-object census", "== len(profile[\'object_sha256\']) == 25", "== len(profile[\'object_sha256\']) == 26")',
         '("independent 27-object census", "== len(profile[\'object_sha256\']) == 25", "== len(profile[\'object_sha256\']) == 27")'),
        ("original recipe admits actual 27-object population", '("independent recipe 26-object census", "assert u == 25", "assert u == 26")', '("independent recipe 27-object census", "assert u == 25", "assert u == 27")'),
        ("numeric source admission census only", '("actual numeric source census", "assert units == 25", "assert units == 26")', '("actual numeric source census", "assert units == 25", "assert units == 27")'),
        ("structural source admission census only", '"assert type(n) is int and n == 1347 and u == 26"', '"assert type(n) is int and n == 1434 and u == 27"'),
        ("runtime partition admission metadata only", "'profile[\"units\"] == contract[\"units\"] == 26,'", "'profile[\"units\"] == contract[\"units\"] == 27,'"),
        ("runtime actual build admission metadata only", "'(profile[\"source_sha256\"], profile[\"native_sha256\"], profile[\"functions\"], 26),'", "'(profile[\"source_sha256\"], profile[\"native_sha256\"], profile[\"functions\"], 27),'"),
        ("FE actual build object admission metadata only", '"profile[\'units\'] == len(built[\'units\']) == 26"', '"profile[\'units\'] == len(built[\'units\']) == 27"'),
        ("FE receipt reports all actual objects", '"actual_object_count=26)"', '"actual_object_count=27)"'),
        ("constructor actual source census metadata only", '"proof[\'actual_functions\'] == 1347"', '"proof[\'actual_functions\'] == 1434"'),
        ("constructor actual object census metadata only", '"proof[\'actual_units\'] == 26"', '"proof[\'actual_units\'] == 27"'),
        ("fixed preparation result labels current subject", 'status="PASS_PREPARED_1347_ORIGINAL206_SOURCE_ONLY"', 'status="PASS_PREPARED_1434_ORIGINAL206_SOURCE_ONLY"'),
        ("recheck every full composition and adapter source at completion",
         '    inputs.recheck()\n    report = dict(schema="heptatorch.rankn-original35.complete-preparation.v1",',
         '    recomposed, checked_rank_proof = chain.compose(candidate_repo, inputs.bind)\n'
         '    need(recomposed == source and checked_rank_proof == rank_proof, "complete current composition unchanged after preparation")\n'
         '    need(adapter.verify(inputs.bind) == adapter_proof, "exact adapter derivation unchanged after preparation")\n'
         '    inputs.recheck()\n    report = dict(schema="heptatorch.rankn-original35.complete-preparation.v1",'),
        ("explicit portable CLI binds actual cold directories",
         '("predecessor", "output", "build-root", "source-repository", "parent1317")',
         '("predecessor", "output", "candidate-repository", "source-repository", "first-build", "second-build", "source-manifest")'),
    ]
    run_edits = [
        ("execution subject description", "specific to 1347.", "specific to 1434."), source_pin(), image_pin(),
        ("execution failure subject label", '"actual 1347 original35: "', '"actual 1434 original35: "'),
        ("bind exact adapter derivation before execution",
         '    inputs.bind(Path(__file__).resolve())\n',
         '    inputs.bind(Path(__file__).resolve())\n'
         '    adapter_path = Path(__file__).resolve().with_name("verify.py")\n'
         '    adapter = load(adapter_path, inputs.bind(adapter_path), "rankn1434_execution_adapter_derivation")\n'
         '    adapter_proof = adapter.verify(inputs.bind)\n'),
        ("require exact completed 1434 preparation", 'preparation["status"] == "PASS_PREPARED_1347_ORIGINAL206_SOURCE_ONLY"', 'preparation["status"] == "PASS_PREPARED_1434_ORIGINAL206_SOURCE_ONLY"'),
        ("actual 1434 runtime profile census", 'profile["functions"] == 1347 and profile["units"] == 26', 'profile["functions"] == 1434 and profile["units"] == 27'),
        ("publish adapter source derivation separately from original numerical coordinators",
         'original_numerical_coordinators_unchanged=True, original_stage_budgets_unchanged=True,',
         'original_numerical_coordinators_unchanged=True, original_stage_budgets_unchanged=True,\n        exact_adapter_derivation=adapter_proof,'),
        ("recheck complete adapter before final native result",
         '        inputs.recheck()\n        result.update(status="PASS_ACTUAL_1347_ORIGINAL35_AND_F64",',
         '        need(adapter.verify(inputs.bind) == adapter_proof, "all adapter source bytes unchanged after actual original35 execution")\n'
         '        inputs.recheck()\n        result.update(status="PASS_ACTUAL_1434_ORIGINAL35_AND_F64",'),
        ("failure label is current candidate", 'status="FAIL_ACTUAL_1347_ORIGINAL35_AND_F64"', 'status="FAIL_ACTUAL_1434_ORIGINAL35_AND_F64"'),
    ]
    prepared = {name: derive(name, edits) for name, edits in
                (("prepare.py", prepare_edits), ("scope.py", scope_edits), ("run.py", run_edits))}
    report = dict(schema="heptatorch.rankn1434-original35.adapter-derivations.v1",
        files={name: row[1] for name, row in prepared.items()}, original_files=206,
        original35_groups=35, original35_cases=16365, mandatory_F64_cases=1124,
        mandatory_F64_sessions=1175, original_resource_groups=7, original76_cases=76,
        original_numerical_coordinators_changed=False, original_numerical_stage_budgets_changed=False,
        native_executed=False, numerical_qualification_transferred=False)
    for name, (raw, _) in prepared.items():
        (HERE / name).write_bytes(raw)
    (HERE / "adapter-derivations.json").write_text(json.dumps(report, sort_keys=True, indent=2) + "\n")
    print(json.dumps({name: dict(sha256=sha(row[0]), declared_edits=len(row[1]["replacements"]))
                      for name, row in prepared.items()}, sort_keys=True))


if __name__ == "__main__":
    main()
