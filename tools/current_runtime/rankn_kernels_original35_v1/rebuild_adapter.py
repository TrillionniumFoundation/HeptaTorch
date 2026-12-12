#!/usr/bin/env python3
"""Derive the frozen 1466 adapters with complete byte inverses to retained1434.

Every original numerical predicate and execution budget is retained. This
program only creates declared candidate-identity, dispatch and census edits;
it neither executes native code nor grants an original35 qualification.
"""
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
SNAPSHOT = "a82ddc7468afd888518d16ea8efea3164bb3f592341a284b60afabb068cc343f"
OLD_SOURCE = "277323709c31f9ae4c863d290da9820541b7dcd7f604baae357dc8c2dcc5b8b7"
SOURCE = "d764c800fd50f693ae33e65999eb9603399e2245952535eda51eaca0240ed180"
OLD_IMAGE = "69c5f7e735139a2eaef0c27834c37f565bd31b8e555b4bc095b5ad757cdafad7"
IMAGE = "aecf086a4ea89c4fc0f256f60639f2b5bd610dc9bf37122f7fb0e6ecd58096c0"


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def need(ok, message):
    if not ok:
        raise ValueError("kernels1466 adapter derivation: " + message)


def source_pin():
    return ("fixed complete combined source", 'SOURCE = "' + OLD_SOURCE + '"', 'SOURCE = "' + SOURCE + '"')


def image_pin():
    return ("fixed actual linked combined image", 'IMAGE = "' + OLD_IMAGE + '"', 'IMAGE = "' + IMAGE + '"')


def derive(name, edits, snapshot):
    original = (HERE / "original1434" / name).read_bytes()
    need(sha(original) == snapshot["files"][name]["sha256"], "entire frozen1434 file: " + name)
    current, rows = original, []
    for label, before, after in edits:
        a, b = before.encode(), after.encode()
        need(current.count(a) == 1 and b not in current, "one explicit anchor: " + name + " / " + label)
        current = current.replace(a, b, 1)
        rows.append(dict(label=label, before=before, after=after, count=1))
    restored = current
    for row in reversed(rows):
        a, b = row["before"].encode(), row["after"].encode()
        need(restored.count(b) == 1, "one complete inverse anchor")
        restored = restored.replace(b, a, 1)
    need(restored == original, "every complete retained1434 byte recovered")
    compile(current, str(HERE / name), "exec", dont_inherit=True, optimize=0)
    return current, dict(original_sha256=sha(original), derived_sha256=sha(current),
                         replacements=rows, whole_file_inverse_exact=True)


def main():
    snapshot_raw = (HERE / "original1434-manifest.json").read_bytes()
    need(sha(snapshot_raw) == SNAPSHOT, "fixed complete1434 adapter snapshot")
    snapshot = json.loads(snapshot_raw)
    scope = [
        source_pin(),
        ("scope subject", "tests execute the complete 1434-function image", "tests execute the complete 1466-function image"),
        ("complete source function census", 'need(len(result) == 1434, "all 1434 complete bodies")', 'need(len(result) == 1466, "all 1466 complete bodies")'),
        ("scope report census", "actual_functions=1434,", "actual_functions=1466,"),
        ("explicit combined fallback dispatcher chain",
         'sequence = ("command", "rankn_index_select_previous_command",',
         'sequence = ("command", "rankn_i64_bitwise_previous_command", "rankn_i64_unary_previous_command", "rankn_join_previous_command", "rankn_index_select_previous_command",'),
        ("each implemented combined opcode has one explicit destination",
         'excluded = {154: "rankn_index_select_command",',
         'excluded = {158: "rankn_i64_bitwise_command", 157: "rankn_i64_unary_command", 156: "rankn_join_command", 154: "rankn_index_select_command",'),
        ("route controls include reserved155 and all new opcodes and high bits",
         'representatives = sorted(set(range(157)) | {1 << 32, (1 << 32) + 147, (1 << 32) + 154, MASK})',
         'representatives = sorted(set(range(161)) | {1 << 32, (1 << 32) + 147, (1 << 32) + 154, (1 << 32) + 155, (1 << 32) + 156, (1 << 32) + 157, (1 << 32) + 158, MASK})'),
        ("Owner controls retain old domain and include all combined opcodes",
         'for opcode in sorted(set(range(157)) | {1 << 32, (1 << 32) + 142, (1 << 32) + 154, MASK}):',
         'for opcode in sorted(set(range(161)) | {1 << 32, (1 << 32) + 142, (1 << 32) + 154, (1 << 32) + 155, (1 << 32) + 156, (1 << 32) + 157, (1 << 32) + 158, MASK}):'),
    ]
    prepare = [
        source_pin(), image_pin(),
        ("source-only preceding proof description", "as a result for the new 1434 image.", "as a result for the new 1466 image."),
        ("current adapter binding name", '"rankn1434_exact_adapter_derivation"', '"rankn1466_exact_adapter_derivation"'),
        ("current composition binding name", '"rankn1434_complete_composition_graph"', '"rankn1466_complete_composition_graph"'),
        ("actual complete composition identity", '"every actual compiled aggregate byte equals frozen 1434 composition"', '"every actual compiled aggregate byte equals frozen 1466 composition"'),
        ("complete source proof census", 'source_sha256=SOURCE, functions=1434,\n        whole_actual_to_original800_source_chain_verified=True,', 'source_sha256=SOURCE, functions=1466,\n        whole_actual_to_original800_source_chain_verified=True,'),
        ("complete source proof labels and implemented opcode set",
         'complete_1247_to_800=parent_proof, complete_1434_to_1247=bridge, complete_rankn_1317_draft_1434=rank_proof,\n        rankn_nine_changed_previous_functions=rank_contract["changed_previous_functions"], rankn_opcodes=list(range(147, 155)),',
         'complete_1247_to_800=parent_proof, complete_1466_to_1247=bridge, complete_rankn_1317_draft_1466=rank_proof,\n        rankn_nine_changed_previous_functions=rank_contract["changed_previous_functions"], rankn_opcodes=list(range(147, 155)) + [156, 157, 158],\n        reserved_unimplemented_opcodes=[155],'),
        ("actual complete cold receipt census", '("PASS_NATIVE_BUILD_ONLY", SOURCE, IMAGE, 1434, 27), "actual complete 1434 cold receipt")', '("PASS_NATIVE_BUILD_ONLY", SOURCE, IMAGE, 1466, 28), "actual complete 1466 cold receipt")'),
        ("actual partition prefix", 'partition.partition(source, rng, owners, "rankn_index_select1434")', 'partition.partition(source, rng, owners, "rankn_kernels1466")'),
        ("actual complete partition census", 'need(len(planned) == 27, "independently replayed complete partition population")', 'need(len(planned) == 28, "independently replayed complete partition population")'),
        ("partition proof census", 'source_sha256=SOURCE, functions=1434, units=27, partitioner_sha256=', 'source_sha256=SOURCE, functions=1466, units=28, partitioner_sha256='),
        ("partition proof prefix", 'module_prefix="rankn_index_select1434", source_units=', 'module_prefix="rankn_kernels1466", source_units='),
        ("two-cold profile census", 'source_sha256=SOURCE, native_sha256=IMAGE, functions=1434, units=27,', 'source_sha256=SOURCE, native_sha256=IMAGE, functions=1466, units=28,'),
        ("independent object census metadata", '("independent 27-object census", "== len(profile[\'object_sha256\']) == 25", "== len(profile[\'object_sha256\']) == 27")', '("independent 28-object census", "== len(profile[\'object_sha256\']) == 25", "== len(profile[\'object_sha256\']) == 28")'),
        ("independent recipe object census metadata", '("independent recipe 27-object census", "assert u == 25", "assert u == 27")', '("independent recipe 28-object census", "assert u == 25", "assert u == 28")'),
        ("numeric source admission census only", '("actual numeric source census", "assert units == 25", "assert units == 27")', '("actual numeric source census", "assert units == 25", "assert units == 28")'),
        ("structural source admission census only", '"assert type(n) is int and n == 1434 and u == 27"', '"assert type(n) is int and n == 1466 and u == 28"'),
        ("runtime object contract metadata only", "'profile[\"units\"] == contract[\"units\"] == 27,'", "'profile[\"units\"] == contract[\"units\"] == 28,'"),
        ("runtime build census metadata only", "'(profile[\"source_sha256\"], profile[\"native_sha256\"], profile[\"functions\"], 27),'", "'(profile[\"source_sha256\"], profile[\"native_sha256\"], profile[\"functions\"], 28),'"),
        ("FE object admission metadata only", '"profile[\'units\'] == len(built[\'units\']) == 27"', '"profile[\'units\'] == len(built[\'units\']) == 28"'),
        ("FE actual receipt count metadata only", '"actual_object_count=27)"', '"actual_object_count=28)"'),
        ("constructor actual function metadata only", '"proof[\'actual_functions\'] == 1434"', '"proof[\'actual_functions\'] == 1466"'),
        ("constructor actual object metadata only", '"proof[\'actual_units\'] == 27"', '"proof[\'actual_units\'] == 28"'),
        ("source-only preparation status subject", 'status="PASS_PREPARED_1434_ORIGINAL206_SOURCE_ONLY"', 'status="PASS_PREPARED_1466_ORIGINAL206_SOURCE_ONLY"'),
    ]
    legacy_before = '            self.cache["legacy_proof"] = fixed_fixtures.verify_legacy_sources(ROOT, self.baseline(), self.inputs)\n'
    legacy_after = '''            import types
            historical_inputs = types.SimpleNamespace(bind=current_admission.historical_bind(self.inputs.bind))
            original_proof = fixed_fixtures.verify_legacy_sources(ROOT, self.baseline(), historical_inputs)
            actual_inverses = {}
            for relative, row in original_proof["files"].items():
                actual = self.inputs.bind(ROOT / relative)
                if sha(actual) == row["derived_sha256"]:
                    historical = actual
                    inverse = dict(original_sha256=sha(actual), derived_sha256=sha(actual),
                        whole_file_inverse_exact=True, stages=0,
                        explicit_subject="unchanged complete canonical800 Python source",
                        native_execution_performed=False, historical_PASS_transferred=False)
                else:
                    historical, inverse = current_admission.restore_observer(relative, actual, self.inputs.bind)
                require(sha(historical) == row["derived_sha256"] and inverse["whole_file_inverse_exact"] is True,
                        "every current legacy observer recovers the exact original identity-proof subject")
                actual_inverses[relative] = inverse
            self.cache["legacy_proof"] = dict(original_proof,
                explicit_subject="unchanged historical canonical800 legacy source identity proof",
                actual_derived_observer_inverses=actual_inverses,
                historical_native_or_numerical_results_transferred=False)
'''
    legacy_rows = [("unchanged historical legacy identity validator consumes complete recovered Python source only",
                    legacy_before, legacy_after)]
    legacy_recipe = '        "tests/qualify_current_runtime.py": [\n'
    legacy_recipe += ''.join('            (' + ', '.join(repr(value) for value in row) + '),\n'
                             for row in legacy_rows)
    legacy_recipe += '        ],\n'
    legacy_recipe += "        \"tests/current_runtime_legacy/sum32.py\": [\n            (\"bind actual legacy runner and preserve complete historical identity by whole-source inverse\", \"        inputs.bind(helper_path, LEGACY_RUNNER_SHA)\\n\", \"        actual_helper = inputs.bind(helper_path, \\\"@ACTUAL_LEGACY_RUNNER_SHA@\\\")\\n        admission_path = ROOT / \\\"tools/current_runtime/successor_admission/runtime.py\\\"\\n        inputs.bind(admission_path, \\\"8c8ae58674b3c9a3218f29b0de5fa41dcf4f3b32645953c66bdd388a6e68f435\\\")\\n        admission_reader = load(admission_path, \\\"current_sum32_complete_observer_admission\\\")\\n        historical_helper, complete_helper_inverse = admission_reader.restore_observer(\\n            \\\"tests/current_runtime_legacy/run.py\\\", actual_helper, inputs.bind)\\n        require(sha(historical_helper) == LEGACY_RUNNER_SHA\\n                and complete_helper_inverse[\\\"whole_file_inverse_exact\\\"] is True,\\n                \\\"complete actual legacy runner inverse recovers the exact historical source\\\")\\n\".replace(\"@ACTUAL_LEGACY_RUNNER_SHA@\", sha(derived[\"tests/current_runtime_legacy/run.py\"]))),\n            (\"label actual and historical complete build-admission source identities separately\", \"                      build_admission_code_sha256=LEGACY_RUNNER_SHA)\\n\", \"                      build_admission_code_sha256=sha(actual_helper),\\n                      historical_build_admission_code_sha256=LEGACY_RUNNER_SHA,\\n                      complete_build_admission_source_inverse=complete_helper_inverse)\\n\"),\n        ],\n"
    sum32_preflight = "    sum32_source = legacy_fixture.shared()\n    sum32_supervisor_path = candidate / \"tests/current_runtime_process.py\"\n    sum32_supervisor = load(sum32_supervisor_path,\n        inputs.bind(sum32_supervisor_path, \"36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523\"),\n        \"rankn_sum32_source_preflight_supervisor\")\n    sum32_output = output / \"rankn-sum32-source-preflight\"\n    sum32_execution = output / \"rankn-sum32-source-preflight-execution\"\n    sum32_execution.mkdir()\n    sum32_command = [sys.executable, \"-I\", \"-S\", \"-B\",\n        str(candidate / \"tests/current_runtime_legacy/sum32.py\"),\n        \"--build-directory\", str(first), \"--expected-build-sha256\", profile[\"build_sha256\"],\n        \"--original-source\", str(sum32_source / \"original32-source\"),\n        \"--parent-source\", str(sum32_source / \"parent-native32-source\"),\n        \"--reference-source\", str(sum32_source / \"reference32-source\"),\n        \"--reference\", str(sum32_source / \"reference32/actual.json\"),\n        \"--output\", str(sum32_output), \"--prepare-only\"]\n    sum32_receipt = sum32_supervisor.execute(sum32_command, sum32_execution, 3600,\n                                            cwd=candidate, mirror_stderr=True)\n    write(sum32_execution / \"process.json\", encoded(sum32_receipt))\n    need(sum32_receipt[\"started\"] is True and sum32_receipt[\"exit_code\"] == 0\n         and sum32_receipt[\"stdout_EOF\"] is True and sum32_receipt[\"stderr_EOF\"] is True\n         and sum32_receipt[\"stderr_bytes\"] == 0 and not sum32_receipt.get(\"timed_out\")\n         and not sum32_receipt.get(\"forced_cleanup\") and not sum32_receipt.get(\"cleanup_errors\")\n         and not sum32_receipt.get(\"running_descendants_after_cleanup\"),\n         \"the actual Sum32 source entry completes under unchanged process supervision\")\n    sum32_report = json.loads(inputs.bind(sum32_output / \"report.json\"))\n    need(sum32_report[\"status\"] == \"PREPARED_NOT_RUN\"\n         and sum32_report[\"case_count\"] == 32 and sum32_report[\"event_count\"] == 626\n         and sum32_report[\"cases\"] == []\n         and sum32_report[\"all32_execution_index\"] == [\n             dict(index=index, status=\"NOT_RUN\") for index in range(32)]\n         and sum32_report[\"native_executed\"] is False\n         and sum32_report[\"Torch_executed\"] is False and sum32_report[\"compiler_executed\"] is False\n         and sum32_report[\"all_inputs_unchanged\"] is True\n         and sum32_report[\"input_recheck_errors\"] == []\n         and sum32_report[\"old_PASS_transferred\"] is False,\n         \"all original Sum32 build/source/reference admission passes without executing numerical cases\")\n    need(sum32_report[\"complete_build_admission_source_inverse\"][\"whole_file_inverse_exact\"] is True\n         and sum32_report[\"historical_build_admission_code_sha256\"]\n             == \"e4f3c6118ce66bcec7489533a876652075674bca86ecb05cb4183b0a1780cb42\"\n         and sum32_report[\"build_admission_code_sha256\"]\n             == sha(inputs.bind(candidate / \"tests/current_runtime_legacy/run.py\")),\n         \"the real Sum32 entry binds both full actual and recovered historical runner identities\")\n    for spelling, row in sum32_report[\"checked_inputs\"].items():\n        path = Path(spelling)\n        need(len(inputs.bind(path, row[\"sha256\"])) == row[\"bytes\"]\n             and path.stat().st_mode & 0o777 == row[\"mode\"],\n             \"every actual Sum32 source-preparation input remains exact\")\n"
    live_recipe = '''        "tests/current_runtime_live32.py": [
            ("actual portable builder identity retains its complete two-edit inverse",
             "'9c93f8ff3fcfda8358e51a4c12efb3b0e0962abed9b5a750ca32d5a5568ac14d'",
             "'" + sha(portable) + "'"),
            ("actual linked Owner support identity retains its complete separately proved inverse",
             "'" + OWNERS_OLD + "'", "'" + OWNERS_NEW + "'"),
        ],
'''
    prepare.extend([
        ("bind the complete historical component configuration before physical key relocation",
         '    old_config = json.loads(inputs.bind(old_target / "run-config.json"))\n',
         '    old_config = json.loads(inputs.bind(old_target / "run-config.json", "b98fd5e9e91b5db8abe6236b51dad65b6628c4216a4d392cbe1acf53914b0549"))\n'),
        ("bind complete historical observer-extension records to that unchanged configuration",
         '    old_records = json.loads(inputs.bind(old_target / "derivations.json"))\n',
         '    old_records = json.loads(inputs.bind(old_target / "derivations.json", old_config["derivations_sha256"]))\n'),
        ("explicit optional complete predecessor-custody subject",
         "def reuse_parent_admission(predecessor, old_config, old_profile, parent, inputs):",
         "def reuse_parent_admission(predecessor, old_config, old_profile, parent, inputs, custody_path=None, custody_sha256=None):"),
        ("bind every relocated input through the unchanged original physical reader",
         '    admission_path = predecessor.parent / "original35-source-admission.json"\n',
         '    relocation = None\n'
         '    if custody_path is not None:\n'
         '        custody_helper_path = HERE / "custody.py"\n'
         '        custody_helper = load(custody_helper_path, inputs.bind(custody_helper_path), "rankn_original1786_exact_relocation")\n'
         '        relocation = custody_helper.admit(custody_path.resolve(strict=True), custody_sha256, inputs.bind)\n'
         '    else:\n'
         '        need(custody_sha256 is None, "custody identity requires its complete manifest")\n'
         '    admission_path = Path(relocation["admission_path"]) if relocation is not None else predecessor.parent / "original35-source-admission.json"\n'),
        ("unchanged complete original physical receipt at its explicit independent copy",
         '    physical_path = Path(admission["source_admission_reused_from_original76"]) / "two-cold-admission.json"\n',
         '    physical_path = (Path(relocation["physical_path"]) if relocation is not None\n'
         '                     else Path(admission["source_admission_reused_from_original76"]) / "two-cold-admission.json")\n'),
        ("every original byte and mode predicate remains applied to a declared physical copy",
         '        path = Path(spelling)\n',
         '        path = Path(relocation["paths"][spelling] if relocation is not None else spelling)\n'),
        ("publish complete custody mapping separately from historical source proof",
         '        recursive_source_callback_reexecuted=False, historical_native_or_numeric_results_transferred=False)\n',
         '        recursive_source_callback_reexecuted=False, historical_native_or_numeric_results_transferred=False,\n'
         '        exact_physical_relocation=relocation["proof"] if relocation is not None else None)\n'),
        ("forward the explicit custody manifest and identity without changing predecessor expectations",
         '        canonical, parent_proof = reuse_parent_admission(predecessor, old_config, old_profile, parent, inputs)\n',
         '        canonical, parent_proof = reuse_parent_admission(predecessor, old_config, old_profile, parent, inputs,\n'
         '                                                       args.predecessor_custody, args.expected_predecessor_custody_sha256)\n'),
        ("relocation requires complete source-proof reuse instead of silently selecting another path",
         '    if args.reexecute_parent_source:\n',
         '    need(not (args.reexecute_parent_source and args.predecessor_custody is not None),\n'
         '         "explicit relocated custody requires the complete already executed predecessor source proof")\n'
         '    if args.reexecute_parent_source:\n'),
        ("CLI binds the complete physical relocation manifest by digest",
         '    parser.add_argument("--reexecute-parent-source", action="store_true",\n',
         '    parser.add_argument("--predecessor-custody", type=Path)\n'
         '    parser.add_argument("--expected-predecessor-custody-sha256")\n'
         '    parser.add_argument("--reexecute-parent-source", action="store_true",\n'),
        ("rebind inherited component inventory keys without changing their digest obligations",
         '    configuration["component_admission_inputs"].update({str(p):row["sha256"] for p,row in inputs.records.items()})\n',
         '    component_custody = None\n'
         '    if args.predecessor_custody is not None:\n'
         '        custody_helper_path = HERE / "custody.py"\n'
         '        custody_helper = load(custody_helper_path, inputs.bind(custody_helper_path), "rankn_component_input_custody_rebinding")\n'
         '        relocation = parent_proof["completed_predecessor_source_reuse"]["exact_physical_relocation"]\n'
         '        configuration["component_admission_inputs"], component_custody = custody_helper.rebind_component_inputs(\n'
         '            configuration["component_admission_inputs"], relocation)\n'
         '        component_custody_path = output / "rankn-component-custody-relocations.json"\n'
         '        write(component_custody_path, encoded(component_custody))\n'
         '        inputs.bind(component_custody_path, sha(encoded(component_custody)))\n'
         '    configuration["component_admission_inputs"].update({str(p):row["sha256"] for p,row in inputs.records.items()})\n'),
        ("execute the unchanged runtime configuration reader before granting preparation",
         '    # Unique reference records are rebound only by their physical destination\n',
         '    actual_runtime_path = target / "runtime.py"\n'
         '    actual_runtime = load(actual_runtime_path, inputs.bind(actual_runtime_path), "rankn_actual_runtime_configuration_admission")\n'
         '    need(actual_runtime.profile(inputs.bind) == profile,\n'
         '         "unchanged runtime reader admits every actual helper and component inventory input")\n'
         '    # Unique reference records are rebound only by their physical destination\n'),
        ("retain the original legacy source validator behind explicit complete observer inverses",
         '    current_observer_edits = {\n',
         '    current_observer_edits = {\n' + legacy_recipe),
        ("execute the actual legacy fixture admission before source preparation can pass",
         '    # Unique reference records are rebound only by their physical destination\n',
         '    coordinator_path = candidate / "tests/qualify_current_runtime.py"\n'
         '    coordinator = load(coordinator_path, inputs.bind(coordinator_path), "rankn_actual_legacy_fixture_source_preflight")\n'
         '    legacy_fixture = coordinator.Fixtures(output / "rankn-legacy-source-preflight", inputs, Path(sys.executable))\n'
         '    legacy_proof = legacy_fixture.legacy()\n'
         '    need(legacy_proof["comparison_predicate_or_expected_value_edits"] == []\n'
         '         and set(legacy_proof["actual_derived_observer_inverses"]) == set(legacy_proof["files"])\n'
         '         and all(row["whole_file_inverse_exact"] is True\n'
         '                 for row in legacy_proof["actual_derived_observer_inverses"].values())\n'
         '         and legacy_proof["historical_native_or_numerical_results_transferred"] is False,\n'
         '         "the actual original76/Sum32 fixture entry retains its complete original source validator")\n'
         '    legacy_proof_path = output / "rankn-legacy-source-preflight.json"\n'
         '    write(legacy_proof_path, encoded(legacy_proof))\n'
         '    inputs.bind(legacy_proof_path, sha(encoded(legacy_proof)))\n'
         '    # Unique reference records are rebound only by their physical destination\n'),
        ("execute the actual Sum32 prepare-only entry after complete runner inverse admission",
         '    # Unique reference records are rebound only by their physical destination\n',
         sum32_preflight + '    # Unique reference records are rebound only by their physical destination\n'),
        ("admit actual live32 builder and Owner identities without changing cold-build predicates",
         '    current_observer_edits = {\n',
         '    current_observer_edits = {\n' + live_recipe),
        ("execute the original live32 prepare-only build admission before source preparation can pass",
         '    # Unique reference records are rebound only by their physical destination\n',
         '    live32_path = candidate / "tests/current_runtime_live32.py"\n'
         '    live32 = load(live32_path, inputs.bind(live32_path), "rankn_actual_live32_source_preflight")\n'
         '    live32_output = output / "rankn-live32-source-preflight"\n'
         '    live32_code = live32.main(["--repository", str(candidate), "--build-directory", str(first),\n'
         '        "--expected-build-sha256", profile["build_sha256"], "--output", str(live32_output), "--prepare-only"])\n'
         '    live32_report = json.loads(inputs.bind(live32_output / "report.json"))\n'
         '    need(live32_code == 0 and live32_report["status"] == "PREPARED_NOT_RUN"\n'
         '         and live32_report["native_executed"] is False and live32_report["Torch_executed"] is False\n'
         '         and live32_report["all_inputs_unchanged"] is True\n'
         '         and live32_report["expected_cases"] == 32,\n'
         '         "the complete actual live32 cold-build and source entry passes without numerical execution")\n'
         '    for spelling, row in live32_report["inputs"].items():\n'
         '        path = Path(spelling)\n'
         '        need(len(inputs.bind(path, row["sha256"])) == row["bytes"]\n'
         '             and path.stat().st_mode & 0o777 == row["mode"], "every actual live32 preparation input")\n'
         '    # Unique reference records are rebound only by their physical destination\n'),
    ])
    prepare.extend([
    [
        "derive and actually check complete resource marker source before observer integration",
        "    current_observer_edits = {\n",
        "    marker_relative = \"tools/current_runtime/successor_resource_allocation/marker_proof.py\"\n    marker_builder_path = HERE / \"marker_adapter.py\"\n    marker_builder = load(marker_builder_path, inputs.bind(marker_builder_path), \"rankn_complete_resource_marker_adapter\")\n    marker_original = inputs.bind(old_candidate / marker_relative, marker_builder.ORIGINAL)\n    marker_source, marker_derivation = marker_builder.derive(marker_original)\n    marker_scope_proof = marker_builder.check_source(marker_source, source, canonical)\n    write(candidate / marker_relative, marker_source)\n    for marker_name, marker_value in ((\"rankn-resource-marker-derivation.json\", marker_derivation),\n                                       (\"rankn-resource-marker-source.json\", marker_scope_proof)):\n        marker_proof_path = output / marker_name\n        write(marker_proof_path, encoded(marker_value))\n        inputs.bind(marker_proof_path, sha(encoded(marker_value)))\n    current_observer_edits = {\n        \"tests/current_runtime_resources/adapter.py\": [\n            (\"bind actual complete inverse-derived marker helper\",\n             '        self.bind(marker_path, \"3e0eb3b5c40de2e983aa749357f0b24a96de8af6d46c880e309980c55222ea87\")',\n             '        self.bind(marker_path, \"' + sha(marker_source) + '\")'),\n            (\"resource evidence describes the actual full function/object census\",\n             \"state_format='HTSINT02', backing_format='HTOSIN02', functions=1247, units=25,\",\n             \"state_format='HTSINT02', backing_format='HTOSIN02', functions=1466, units=28,\"),\n        ],\n"
    ],
    [
        "bind derived marker helper independently while retaining old fixed source input",
        "    configuration[\"helper_inputs\"][PORTABLE] = sha(portable)\n",
        "    configuration[\"helper_inputs\"][PORTABLE] = sha(portable)\n    configuration[\"helper_inputs\"][marker_relative] = sha(marker_source)\n"
    ],
    [
        "execute all original resource prepare-only source paths before readiness",
        "    # Unique reference records are rebound only by their physical destination\n",
        "    resource_supervisor_path = candidate / \"tests/current_runtime_process.py\"\n    resource_supervisor = load(resource_supervisor_path,\n        inputs.bind(resource_supervisor_path, \"36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523\"),\n        \"rankn_resource_source_preflight_supervisor\")\n    resource_output = output / \"rankn-resource-source-preflight\"\n    resource_execution = output / \"rankn-resource-source-preflight-execution\"\n    resource_execution.mkdir()\n    resource_command = [sys.executable, \"-I\", \"-S\", \"-B\", str(candidate / \"tests/current_runtime_resources/qualify.py\"),\n        \"--repository\", str(candidate), \"--build-directory\", str(first),\n        \"--expected-build-sha256\", profile[\"build_sha256\"], \"--output\", str(resource_output), \"--prepare-only\"]\n    resource_receipt = resource_supervisor.execute(resource_command, resource_execution, 1200,\n                                                   cwd=candidate, mirror_stderr=True)\n    write(resource_execution / \"process.json\", encoded(resource_receipt))\n    need(resource_receipt[\"started\"] is True and resource_receipt[\"exit_code\"] == 0\n         and resource_receipt[\"stdout_EOF\"] is True and resource_receipt[\"stderr_EOF\"] is True\n         and resource_receipt[\"stderr_bytes\"] == 0 and not resource_receipt.get(\"timed_out\")\n         and not resource_receipt.get(\"forced_cleanup\") and not resource_receipt.get(\"cleanup_errors\")\n         and not resource_receipt.get(\"running_descendants_after_cleanup\"),\n         \"all original resource source-preparation workers complete with unchanged supervision\")\n    resource_report = json.loads(inputs.bind(resource_output / \"report.json\"))\n    need(resource_report[\"status\"] == \"PREPARED_NOT_RUN\"\n         and resource_report[\"native_executed\"] is False and resource_report[\"Torch_executed\"] is False\n         and resource_report[\"all_inputs_unchanged\"] is True and resource_report[\"required_case_count\"] == 7\n         and len(resource_report[\"suites\"]) == 3\n         and all(row[\"status\"] == \"PREPARED_NOT_RUN\" for row in resource_report[\"suites\"]),\n         \"actual complete r4/backward/r3 source and build preparation without numerical execution\")\n    for spelling, row in resource_report[\"inputs\"].items():\n        path = Path(spelling)\n        need(len(inputs.bind(path, row[\"sha256\"])) == row[\"bytes\"]\n             and path.stat().st_mode & 0o777 == row[\"mode\"], \"every actual resource preparation input\")\n    # Unique reference records are rebound only by their physical destination\n"
    ]
])
    prepare.extend([
        ('complete actual getter/recipe relation and eight source negative controls before resource admission', '    current_observer_edits = {\n', '    saved_get_relative = \'tools/current_runtime/rankn_kernels_original35_v1/resource_saved_get.py\'\n    saved_get_path = HERE / "resource_saved_get.py"\n    saved_get_source = inputs.bind(saved_get_path, \'927a13ec255a8e4a7c4344eb072fba957e0ceca72f7d4b8d8069bca4bf56212c\')\n    saved_get_builder = load(saved_get_path, saved_get_source, "rankn_original_resource_saved_get")\n    saved_get_recipe = inputs.bind(old_candidate / saved_get_builder.RECIPE, saved_get_builder.RECIPE_SHA)\n    saved_get_controls_path = candidate_repo / "tests/rankn_kernels_original35/check_saved_get.py"\n    saved_get_controls = load(saved_get_controls_path, inputs.bind(saved_get_controls_path, \'2be6ec150bc99b591f4f05d15e5cf91d0ce3a46279d9230c8ffb2bc3e6427193\'),\n                              "rankn_original_resource_saved_get_controls")\n    saved_get_relation, saved_get_recipe_scope, saved_get_probes = saved_get_controls.evaluate(\n        saved_get_builder, source, canonical, saved_get_recipe)\n    need(len(saved_get_probes) == 8 and all(row["status"] == "REJECTED" for row in saved_get_probes),\n         "all eight actual source/argument/caller controls reject")\n    saved_get_proof = dict(status="PASS_SOURCE_ONLY", source_relation=saved_get_relation,\n        original_recipe=saved_get_recipe_scope, negative_controls=saved_get_probes,\n        native_executed=False, numerical_or_resource_qualification_granted=False)\n    saved_get_proof_path = output / "rankn-resource-saved-get-source.json"\n    write(saved_get_proof_path, encoded(saved_get_proof))\n    inputs.bind(saved_get_proof_path, sha(encoded(saved_get_proof)))\n    write(candidate / saved_get_relative, saved_get_source)\n    current_observer_edits = {\n'),
        ('retain complete original resource observer inverse around the additive getter-domain proof', '        "tests/current_runtime_resources/adapter.py": [\n', '        "tests/current_runtime_resources/adapter.py": [\n            (\'bind complete current getter relation and original recipe\', \'        self.resource_marker = marker_module.MarkerProof(self, current_admission)\\n\', \'        self.resource_marker = marker_module.MarkerProof(self, current_admission)\\n        saved_get_path = self.repo / \\\'tools/current_runtime/rankn_kernels_original35_v1/resource_saved_get.py\\\'\\n        self.bind(saved_get_path, \\\'927a13ec255a8e4a7c4344eb072fba957e0ceca72f7d4b8d8069bca4bf56212c\\\')\\n        saved_get_module = self.plain(saved_get_path, "original_resource_saved_get_domain")\\n        self.saved_get = saved_get_module.SavedGetProof(self, current_admission)\\n\'),\n            (\'original getter obligation admits only complete old-body inverse\', "        reviewed = self.fusion_source_path_proof[\'obligations\']\\n", \'        if name == "binary_saved_get":\\n            self.obligations.append(self.saved_get.obligation(parsed, name, old_pin))\\n            return\\n        reviewed = self.fusion_source_path_proof[\\\'obligations\\\']\\n\'),\n            (\'original slot2 refusal gets additional physical-domain proof only\', "        return self.derive(path, \'resource7_r4_driver\', edits, (\'load_inputs\',),\\n", \'        edits.append((\\\'prove actual107 slot2 domain then execute unchanged original refusal\\\',\\n                      "    c.refusal(\\\'107_bad_slot\\\',[(107,y,2)],7)\\\\n", "    resource7_saved_get_refusal(c,\\\'107_bad_slot\\\',[(107,y,2)],7)\\\\n", 1))\\n        return self.derive(path, \\\'resource7_r4_driver\\\', edits, (\\\'load_inputs\\\',\\\'entry_guards_and_relative_tokens\\\'),\\n\'),\n            (\'bind extra read-only original slot2 proof callback\', \'            dict(resource7_admit=self.admit, resource7_r4_obligation=self.r4_obligation), existing)\\n\', \'            dict(resource7_admit=self.admit, resource7_r4_obligation=self.r4_obligation,\\n                 resource7_saved_get_refusal=self.saved_get.refusal), existing)\\n\'),\n            (\'publish actual getter/Owner evidence separately\', \'            resource_marker_allocation_source_proof=self.resource_marker.finish(),\\n\', \'            resource_marker_allocation_source_proof=self.resource_marker.finish(),\\n            original_saved_get_source_and_domain=self.saved_get.finish(),\\n\'),\n'),
        ('bind actual getter helper through unchanged runtime configuration reader', '    configuration["helper_inputs"][marker_relative] = sha(marker_source)\n', '    configuration["helper_inputs"][marker_relative] = sha(marker_source)\n    configuration["helper_inputs"][saved_get_relative] = sha(saved_get_source)\n'),
    ])
    prepare.extend([
        ('derive the three typed observers and separately retain complete helper inverses', '    for relative, raw in derived.items():\n', '    typed_preparation_path = HERE / "typed_detach_preparation.py"\n    typed_preparation = load(typed_preparation_path, inputs.bind(typed_preparation_path, "99f0520a453321c9606ec47fadb7c58bbcc7ff011984ba16e72532c30342cb24"),\n        "rankn_original35_typed_detach_preparation")\n    typed_pins, typed_source_proof = typed_preparation.prepare(\n        candidate_repo, candidate, output, inputs, derived, records, helper_edit)\n    for relative, raw in derived.items():\n'),
        ('bind every exact supplemental source/reference and derived helper through the unchanged runtime reader', '    configuration["helper_inputs"][saved_get_relative] = sha(saved_get_source)\n', '    configuration["helper_inputs"][saved_get_relative] = sha(saved_get_source)\n    configuration["helper_inputs"].update(typed_pins)\n'),
        ('actually execute the strict frozen typed reference/source installation before numeric readiness', '    coordinator_path = candidate / "tests/qualify_current_runtime.py"\n', '    typed_reference_admission = typed_preparation.bind_preflight(\n        candidate, first, profile["build_sha256"], inputs, output)\n    coordinator_path = candidate / "tests/qualify_current_runtime.py"\n'),
        ('report separately bound typed supplements without altering any original denominator', '        resource_groups=7, original76_cases=76, all206_whole_file_inverses_verified=True,\n', '        resource_groups=7, original76_cases=76, all206_whole_file_inverses_verified=True,\n        typed_detach_extra_reference_files=19, typed_detach_source_proof_sha256=sha(encoded(typed_source_proof)),\n        typed_detach_reference_admission=typed_reference_admission,\n'),
    ])
    prepare.extend([('bind three complete original-domain source inverses and eight negative controls before resource admission',
  '    current_observer_edits = {\n',
  '    rank_guard_path = HERE / "resource_rank_guards_preparation.py"\n'
  '    rank_guard_preparation = load(rank_guard_path, inputs.bind(rank_guard_path, '
  '"3dd052939918a400e65809e85158e95a666dc9a018254966fe1ef27b6356f037"),\n'
  '        "rankn_original_resource_rank_public_hold_preparation")\n'
  '    rank_guard_pins, rank_guard_edits, rank_guard_source_proof = rank_guard_preparation.prepare(\n'
  '        candidate_repo, old_candidate, candidate, output, inputs, source, canonical)\n'
  '    current_observer_edits = {\n'),
 ('append extra resource proof without changing any original five-function fusion census',
  '    current_observer_proofs = {}\n',
  '    current_observer_edits["tests/current_runtime_resources/adapter.py"].extend(rank_guard_edits)\n'
  '    current_observer_proofs = {}\n'),
 ('bind the exact runtime rank/public/Hold proof through unchanged helper input reader',
  '    configuration["helper_inputs"].update(typed_pins)\n',
  '    configuration["helper_inputs"].update(typed_pins)\n'
  '    configuration["helper_inputs"].update(rank_guard_pins)\n'),
 ('report extra original-domain source proof separately',
  '        typed_detach_reference_admission=typed_reference_admission,\n',
  '        typed_detach_reference_admission=typed_reference_admission,\n'
  '        rank_public_hold_source_proof_sha256=sha(encoded(rank_guard_source_proof)),\n')])
    run = [
        source_pin(), image_pin(),
        ("execution description subject", "specific to 1434.", "specific to 1466."),
        ("execution failure subject", '"actual 1434 original35: "', '"actual 1466 original35: "'),
        ("current adapter binding name", '"rankn1434_execution_adapter_derivation"', '"rankn1466_execution_adapter_derivation"'),
        ("require actual complete current preparation", 'preparation["status"] == "PASS_PREPARED_1434_ORIGINAL206_SOURCE_ONLY"', 'preparation["status"] == "PASS_PREPARED_1466_ORIGINAL206_SOURCE_ONLY"'),
        ("actual profile complete census", 'profile["functions"] == 1434 and profile["units"] == 27', 'profile["functions"] == 1466 and profile["units"] == 28'),
        ("qualified execution status subject", 'status="PASS_ACTUAL_1434_ORIGINAL35_AND_F64"', 'status="PASS_ACTUAL_1466_ORIGINAL35_AND_F64"'),
        ("failed execution status subject", 'status="FAIL_ACTUAL_1434_ORIGINAL35_AND_F64"', 'status="FAIL_ACTUAL_1466_ORIGINAL35_AND_F64"'),
    ]
    binder = [
        ("build identity subject description", "Validate exact 1434 cold-build identity", "Validate exact 1466 cold-build identity"),
        ("actual function census", "expected_functions = 1434", "expected_functions = 1466"),
        ("actual complete source", 'expected_source = "' + OLD_SOURCE + '"', 'expected_source = "' + SOURCE + '"'),
        ("actual complete image", 'expected_image = "' + OLD_IMAGE + '"', 'expected_image = "' + IMAGE + '"'),
        ("actual compiled unit census", 'len(report["units"]) == 27', 'len(report["units"]) == 28'),
        ("actual compiled unit census description", "complete selected source and 27 compiled units", "complete selected source and 28 compiled units"),
        ("one actual process per object plus linker", 'len(report["processes"]) == 28', 'len(report["processes"]) == 29'),
    ]
    # Derive the actual binder first so the local reader binds its complete bytes.
    binder_raw, binder_proof = derive("build_binding.py", binder, snapshot)
    local = [
        source_pin(), image_pin(),
        ("local readiness description subject", "locally available 1434 original35 inputs", "locally available 1466 original35 inputs"),
        ("local readiness failure subject", '"rankn1434 local inputs: "', '"rankn1466 local inputs: "'),
        ("derived exact current cold binder identity", 'BUILD_BINDER = "e28e7c84fd68dcb32f940198a4ae8915736747a8e2cd749bb54b57ccc6ed009b"', 'BUILD_BINDER = "' + sha(binder_raw) + '"'),
        ("derived exact current cold binder path", 'binder_path = repository / "tests/rankn_index_select/build_binding.py"', 'binder_path = HERE / "build_binding.py"'),
        ("actual complete cold subject census", '(SOURCE, IMAGE, 1434, 27)', '(SOURCE, IMAGE, 1466, 28)'),
        ("local source scope binding name", '"original35_local_1434_source_scope"', '"original35_local_1466_source_scope"'),
        ("actual partition subject prefix", 'inputs.bind(first / "owners.hepta"), "rankn_index_select1434")', 'inputs.bind(first / "owners.hepta"), "rankn_kernels1466")'),
        ("complete independently reconstructed object census", 'need(len(partitioned) == 27, "independent original partitioner reconstructs all27 actual source units")', 'need(len(partitioned) == 28, "independent original partitioner reconstructs all28 actual source units")'),
        ("local readiness schema subject", 'schema="heptatorch.rankn1434-original35.local-input-readiness.v1"', 'schema="heptatorch.rankn1466-original35.local-input-readiness.v1"'),
        ("local readiness actual function and unit census", 'functions=1434, units=27, adapter=', 'functions=1466, units=28, adapter='),
        ("outstanding actual target subject", 'unchanged F64/original35 controllers on1434.', 'unchanged F64/original35 controllers on1466.'),
    ]
    staging = [
        ("unique physical copy schema subject", 'schema="heptatorch.rankn1434-original35.unique-predecessor-copy.v1"', 'schema="heptatorch.rankn1466-original35.unique-predecessor-copy.v1"'),
        ("no current preparation or qualification transferred", 'current1434_preparation_performed=False', 'current1466_preparation_performed=False'),
    ]
    prepare.extend([('bind complete successful-read helper and installer inverses to the actual two cold Owner objects', '    typed_reference_admission = typed_preparation.bind_preflight(\n', '    read_relocation_path = HERE / "typed_detach_read_relocation_admission.py"\n    read_relocation = load(read_relocation_path, inputs.bind(read_relocation_path, "e86423812eaf730de0ea66a2ed32b9ca6f5d53c4d36930bbb19015297c0e82f6"),\n        "rankn_original35_typed_detach_successful_read_admission")\n    read_relocation_proof = read_relocation.prove(candidate_repo, first, second, source_manifest, profile, inputs)\n    read_relocation_proof_path = output / "rankn-typed-detach-read-relocation-source-admission.json"\n    write(read_relocation_proof_path, encoded(read_relocation_proof))\n    inputs.bind(read_relocation_proof_path)\n    typed_reference_admission = typed_preparation.bind_preflight(\n'), ('record the supplementary complete source proof without changing numerical gates', '        typed_detach_reference_admission=typed_reference_admission,\n', '        typed_detach_reference_admission=typed_reference_admission,\n        typed_detach_successful_read_source_admission=read_relocation_proof,\n')])
    outputs = {name: derive(name, edits, snapshot) for name, edits in
               (("prepare.py", prepare), ("scope.py", scope), ("run.py", run),
                ("check_local.py", local), ("stage_predecessor.py", staging))}
    outputs["build_binding.py"] = (binder_raw, binder_proof)
    report = dict(schema="heptatorch.rankn1466-original35.adapter-derivations.v1",
        preceding1434_snapshot_sha256=SNAPSHOT, source_sha256=SOURCE, native_sha256=IMAGE,
        functions=1466, units=28, module_prefix="rankn_kernels1466",
        files={name: row[1] for name, row in outputs.items()}, original_files=206,
        original35_groups=35, original35_cases=16365, mandatory_F64_cases=1124,
        mandatory_F64_sessions=1175, original_resource_groups=7, original76_cases=76,
        original_numerical_coordinators_changed=False, original_numerical_stage_budgets_changed=False,
        native_executed=False, numerical_qualification_transferred=False)
    for name, (raw, _) in outputs.items():
        (HERE / name).write_bytes(raw)
    (HERE / "adapter-derivations.json").write_text(json.dumps(report, sort_keys=True, indent=2) + "\n")
    print(json.dumps(dict(derivations_sha256=sha((HERE / "adapter-derivations.json").read_bytes()),
        files={name: dict(sha256=sha(row[0]), edits=len(row[1]["replacements"])) for name, row in outputs.items()}), sort_keys=True))


if __name__ == "__main__":
    main()
