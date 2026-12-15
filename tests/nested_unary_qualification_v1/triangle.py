#!/usr/bin/env python3
"""Execute all original4944 forward, resource12 and private-custody gates on one2371 image."""
import hashlib
import importlib.util
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
PACKAGE = ROOT / "tests/nested_unary_triangle_v1"
PINS = {
    "admission.py": {
        "bytes": 7538,
        "sha256": "cc0e21282131966f74ada61f7ea16754666bc798a809528803d223069ce70897"
    },
    "edits.json": {
        "bytes": 11009,
        "sha256": "7547b0ecda60f484416d5109d4ff51cc901fe441d4df569e5f1d6eb550d62b37"
    },
    "derive.py": {
        "bytes": 7727,
        "sha256": "9bef47fafed4ba78d7279636c8f4664e0a3684723006f9049827de6f6ab75d95"
    },
    "native.py": {
        "bytes": 870,
        "sha256": "4b33fa6f6e0b2659ca673798f4bffc47c548e66316315a243ed0416752d567de"
    },
    "replay.py": {
        "bytes": 870,
        "sha256": "7c12afafe545b77baba5a88db2beb8dd723f038693de1d9df5cd8124191b87ec"
    },
    "verify.py": {
        "bytes": 870,
        "sha256": "3f42a32abc810d61523ebaa514f16cb85e0f538d05c94554ef6ed23333e43307"
    },
    "counts_control.py": {
        "bytes": 902,
        "sha256": "60f71b794136b5739760c6d678c2b900a1891747abd1fc7ad14f55b09e98c35f"
    },
    "reference_custody.py": {
        "bytes": 914,
        "sha256": "f35b5db5ecbf4ea20aead5aa3b24486a641d70dde565cbefd20f6f43b785f85f"
    },
    "check.py": {
        "bytes": 12293,
        "sha256": "2e3eb9c0273fcb5e21da4a6be418341e515db1d7cfd50ba9e7d3e515ed9c28b2"
    },
    "collect.py": {
        "bytes": 6318,
        "sha256": "2c1a6d124e5ba44bc9a90485c4a73c4244f35fe881689e46041216119c2a751d"
    },
    "launch.py": {
        "bytes": 5800,
        "sha256": "23d2d21f54e94e2abef32aa42363602648d1c068f8d1c498e8f0b805b817ca17"
    },
    "qualify.py": {
        "bytes": 16456,
        "sha256": "39e13ff09a01566350dc3657fc72bfaded6cbda1c16a17334711b03bb8b06a17"
    },
    "README.md": {
        "bytes": 8277,
        "sha256": "c569717aaac6f6b1e1dc99b02ce717dbe7623593cd1b1a55d2e327fb45010c73"
    }
}
REQUIRED = {
    "triangle-source-admission",
    "triangle-dependencies-before", "triangle-environment-before",
    "reference-triangle4944", "triangle-original-five-gates",
    "triangle-dependencies-after", "triangle-environment-after",
    "triangle-reference-custody", "triangle-final",
}
DEPENDENCIES = "tools/strict_private_reference_v1/dependencies.py"
DEPENDENCIES_SHA = "e30f36a815b25bf96c54fee4b5cde19fc9151aa129c2b2c47388433471ba1e6c"
ENVIRONMENT = "tests/rankn_float_copysign_v1/reference_environment.py"
ENVIRONMENT_SHA = "04e5f8c06065128f8900708a37ad68c7b027632e937e6ed9b3a1b83541c9d5c1"


def need(ok, reason):
    if not ok:
        raise ValueError(reason)


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


def source_check(inputs=None):
    captured = {}

    def read(path, expected=None):
        path = Path(path).resolve(strict=True)
        raw = path.read_bytes()
        fact = identity(raw)
        need(expected is None or all(fact[key] == value for key, value in expected.items()),
             "entire exact triangle receiving source: " + str(path))
        need(captured.setdefault(str(path), fact) == fact, "complete repeated source unchanged")
        if inputs is not None:
            inputs.read(path, fact)
        return raw

    need({path.name for path in PACKAGE.iterdir() if path.is_file()} == set(PINS),
         "entire fixed thirteen-file triangle package")
    for name, expected in PINS.items():
        read(PACKAGE / name, expected)
    admission = load(PACKAGE / "admission.py", "unary2371_triangle_source_admission")
    deriver = load(PACKAGE / "derive.py", "unary2371_triangle_complete_source_inverses")
    for path, pin in admission.ORIGINAL_PINS.items():
        read(ROOT / path, dict(sha256=pin))
    read(admission.BINDING_PATH, dict(sha256=admission.BINDING_SHA))
    need(admission.BINDING_PATH == ROOT / "tests/nested_options_int32_unary_v1/binding.py"
         and admission.BINDING_SHA ==
             "cf64ba2d08f7854bbfd43f69e5e171e5348e1fae62e3ccd9dc6b5105aa8e864b",
         "one full receiving2371 image reader")
    derivations = {}
    for name, row in deriver.PARENTS.items():
        read(ROOT / row["path"], {key: row[key] for key in ("bytes", "sha256")})
        body, proof = deriver.derive(name)
        need(proof["complete_original_source_inverse"]
             and proof["parent_sha256"] == row["sha256"]
             and identity(body) == dict(bytes=row["derived_bytes"], sha256=row["derived_sha256"])
             and not proof["native_executed"] and not proof["torch_executed"],
             "every whole original triangle gate inverse")
        if name != "reference_custody.py":
            need(proof["complete_original_main_unchanged"]
                 and proof["numerical_expectation_changes"] is False,
                 "entire original native/resource/replay/count main unchanged")
        derivations[name] = proof
    read(ROOT / DEPENDENCIES, dict(sha256=DEPENDENCIES_SHA))
    read(ROOT / ENVIRONMENT, dict(sha256=ENVIRONMENT_SHA))
    read(Path(__file__).resolve())
    need(all(identity(Path(path).read_bytes()) == fact for path, fact in captured.items()),
         "all complete current and original triangle sources unchanged")
    return dict(schema="heptatorch.nested-unary-qualification.triangle-sources.v1",
        functions=2371, complete_inputs=captured, complete_original_gate_derivations=derivations,
        original_forward_inputs=4944, original_resource_sessions=12,
        source_only=True, native_executed=False, actual_Torch_executed=False)


def execute(stage, inputs, application, prefix, wheel, binary, baseline,
            references, native, output, manifest):
    need(__debug__ and len(REQUIRED) == 9 and baseline["functions"] == 2371,
         "all complete triangle stages on the exact receiving2371 image")
    proof = source_check(inputs)
    need(binary == application / "native/heptatorch"
         and baseline["artifacts"]["heptatorch"]["sha256"] == baseline["native_sha256"],
         "one full native source and ELF shared with every inherited gate")
    manifest = Path(manifest).resolve(strict=True)
    need(manifest.name == "private-copy-manifest.json",
         "the complete original private copy manifest is explicit")
    dependency_plan = manifest.with_name("dependency-plan.json")
    evidence = output / "triangle60010"
    evidence.mkdir(parents=True, exist_ok=False)
    for source, name in ((manifest, "private-copy-manifest.json"),
                         (dependency_plan, "complete-reference-dependencies.json")):
        raw = inputs.read(source)
        target = evidence / name
        with target.open("xb") as stream:
            stream.write(raw)
        need(inputs.read(target, identity(raw)) == raw,
             "complete original manifest/plan bytes retained without rewriting their content")
    completed = set()

    def selected(label, *args, **kwargs):
        need(label in REQUIRED and label not in completed, "complete triangle stage executed exactly once")
        value = stage(label, *args, **kwargs)
        completed.add(label)
        return value

    source_report = selected("triangle-source-admission",
        "tests/nested_unary_triangle_v1/check.py",
        ["--output", evidence / "forward-source-preflight.json"],
        evidence / "forward-source-preflight.json",
        "PASS_COMPLETE_ORIGINAL_TRIANGLE_GATE_SOURCE_ADMISSION",
        {"own_python_source_count": 11, "original_cases": 4944,
         "original_resource_cases": 12, "original_ad_refusals": 24,
         "every_original_numerical_owner_resource_main_body_preserved": True,
         "complete_reference_private_custody_body_preserved": True,
         "native_executed": False, "torch_executed": False})
    need(source_report["derivations"] == proof["complete_original_gate_derivations"],
         "actual complete ABI/code preflight uses every admitted original source inverse")
    for path, fact in source_report["sources"].items():
        inputs.read(path, fact)

    def custody(when):
        deps = selected("triangle-dependencies-" + when, DEPENDENCIES,
            ["verify", "--plan", evidence / "complete-reference-dependencies.json",
             "--prefix", prefix, "--output", evidence / ("private-dependencies-" + when + ".json")],
            evidence / ("private-dependencies-" + when + ".json"),
            "PASS_COMPLETE_REFERENCE_DEPENDENCIES_AND_ACTUAL_IMPORT",
            {"reference_import_executed": True, "torch_version": "2.15.0+cpu",
             "torch_git_commit": "d0f2af8b66b20da4baa50644c0cd3f887a2eae2e",
             "torch_numpy_interoperability": True, "wheels": 11}, private=True)
        environment = selected("triangle-environment-" + when, ENVIRONMENT,
            ["--prefix", prefix, "--wheel", wheel,
             "--copied-manifest", evidence / "private-copy-manifest.json",
             "--output", evidence / ("private-environment-" + when + ".json")],
            evidence / ("private-environment-" + when + ".json"),
            "PASS_COMPLETE_PRIVATE_REFERENCE_INSTALLATION",
            {"wheel_members": 12567, "all_private_inodes_unique": True,
             "all_regular_files": True, "all_single_link": True,
             "complete_wheel_member_bytes_and_modes_verified": True,
             "public_installation_not_reused": True}, private=True)
        return deps, environment

    before = custody("before")
    reference = selected("reference-triangle4944",
        "tests/nested_unary_triangle_v1/collect.py",
        ["--python", prefix / "bin/python3.12", "--wheel", wheel,
         "--output", evidence / "triangle-reference"],
        evidence / "triangle-reference/report.json",
        "PASS_FRESH_PRIVATE_ORIGINAL4944_TRIANGLE_REFERENCE",
        {"cases": 4944, "counts": {"success": 4836, "error": 108},
         "actual_torch_executed_by_original_producer": True,
         "original_reference_source_unchanged": True,
         "complete_original_reference_reader_executed": True,
         "selected_private_python": str(prefix / "bin/python3.12"),
         "selected_private_prefix": str(prefix), "all_inputs_unchanged": True,
         "native_executed": False})
    launched = selected("triangle-original-five-gates",
        "tests/nested_unary_triangle_v1/launch.py",
        ["--runtime", binary, "--build-report", application / "candidate.json",
         "--reference", evidence / "triangle-reference/observed",
         "--output", evidence / "triangle-qualification"],
        evidence / "triangle-qualification/report.json",
        "PASS_ALL_FIVE_ORIGINAL_TRIANGLE_GATES_ON2371",
        {"stages_completed": 5, "build.functions": 2371,
         "build.source_sha256": baseline["source_sha256"],
         "original_4944_numerical_and_full_owner_reader_executed": True,
         "original_12_allocation_sessions_and_full_reader_executed": True,
         "original_changed_count_negative_reader_executed": True,
         "native_executed_by_original_gates": True, "all_inputs_unchanged": True},
        image_path="build.native_sha256")
    after = custody("after")
    need(before == after, "whole original private installation and dependency reports unchanged")
    custody_result = selected("triangle-reference-custody",
        "tests/nested_unary_triangle_v1/reference_custody.py",
        ["--evidence", evidence, "--reference", evidence / "triangle-reference/observed",
         "--output", evidence / "triangle-reference-custody.json"],
        evidence / "triangle-reference-custody.json",
        "PASS_COMPLETE_PRIVATE_ACTUAL_TRIANGLE4944_REFERENCE",
        {"cases": 4944, "counts": {"success": 4836, "error": 108},
         "all_complete_inputs_unchanged": True, "original_reports_modified": False,
         "actual_torch_executed_by_reader": False, "native_executed_by_reader": False})

    final = selected("triangle-final", "tests/nested_unary_triangle_v1/qualify.py",
        ["--application", application, "--evidence", evidence,
         "--output", evidence / "forward-qualification.json"],
        evidence / "forward-qualification.json",
        "PASS_NESTED2371_COMPLETE_ORIGINAL4944_TRIANGLE_AND_RESOURCE12",
        {"build.functions": 2371, "build.native_sha256": baseline["native_sha256"],
         "build.source_sha256": baseline["source_sha256"],
         "build.current_admission.profile": "nestedint32unary_2371",
         "original_cases": 4944, "original_successes": 4836,
         "original_argument_refusals": 108, "original_numerical_sessions": 156,
         "original_resource_sessions": 12, "actual_native_sessions": 168,
         "original_autograd_refusals": 24, "whole_physical_replays_completed": True,
         "original_count_corruption_control_completed": True,
         "original_numerical_owner_lifecycle_and_resource_predicates_changed": False,
         "actual_native_execution_in_this_reader": False,
         "actual_torch_execution_in_this_reader": False, "all_inputs_unchanged": True})
    need(final["build"] == launched["build"]
         and final["source_derivations"] == proof["complete_original_gate_derivations"]
         and final["reference_custody"] ==
             {key: inputs.records[str((evidence / "triangle-reference-custody.json").resolve())][key]
              for key in ("bytes", "sha256")}
         and [row["name"] for row in launched["stages"]] ==
             ["native", "replay", "resource-native", "resource-replay", "counts-control"]
         and len(final["actual_stage_processes"]) == 5,
         "all five original child processes and full pure final bind the actual executed reports")
    for value, key in ((reference, "complete_inputs"), (launched, "complete_inputs"),
                       (custody_result, "inputs"), (final, "complete_inputs")):
        for path, fact in value[key].items():
            inputs.read(path, fact)
    need(completed == REQUIRED and source_check(inputs) == proof,
         "all nine outer stages, entire original five-child gate and complete source custody retained")
    return dict(schema="heptatorch.nested-unary-qualification.triangle-complete.v1",
        required=sorted(completed), functions=2371,
        native=baseline["artifacts"]["heptatorch"], source_sha256=baseline["source_sha256"],
        complete_source_preflight=proof, complete_original_ABI_preflight=source_report,
        fresh_reference_cases=4944, native_input_cases=4944,
        original_numerical_sessions=156, original_resource_sessions=12,
        actual_native_sessions=168, outer_composite_native_stage_count=1,
        original_native_child_gate_stages=2, original_child_gate_stages=5,
        native_children_are_not_inferred_from_outer_stage_count=True,
        source_check_executed=True, full_actual_reference=reference,
        complete_five_original_processes=launched, complete_reference_custody=custody_result,
        complete_original_final=final, whole_original_numeric_Owner_resource_and_reader_predicates=True,
        old_image_qualification_transferred=False, full_pytorch_rewrite_complete=False)
