#!/usr/bin/env python3
"""Strict default-parent CI admission derived from the frozen provided-parent gate.

The local351/9 admission remains untouched. Only its build-admission method is
derived here; the whole original file is recovered byte for byte. Native case
predicates, original expected observations and the complete source inverse stay
unchanged. Every default-parent input is read in full at each admission.
"""
import ast
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import admission as original

HERE = Path(__file__).resolve().parent
ORIGINAL = "cd89a6cc3625baddc53eea95365870910641fedfec2a8430feb84cc7bdbd573a"
PARENT_SOURCE = "9a2cee7868fa343d04dfdccde0afa72ddfad2bf6d2984d1d35f589031ea45572"
PARENT_IMAGE = "58478b2688ca0da187cd27c4539fe87021173aae0ad96ffc0066b61cd78c9521"
MODE = "reconstructed_and_cold_built_2305"
KIND = "complete-default-parent-chain-ci-v1"
COUNTS = dict(native_products=266, native_processes=86, coordinator_processes=5)


def checked(bind, path, pin):
    raw = bind(Path(path), pin["sha256"])
    original.need(original.identity(raw) == {key: pin[key] for key in ("bytes", "sha256")},
                  "complete default-chain file identity: " + str(path))
    return raw


def validate_default(proof, paired_report, bind):
    """Consume both full input censuses; never substitute a historical count."""
    original.need(proof["schema"] == "heptatorch.triangle-integrated.complete-build-recheck.v1"
        and proof["status"] == "PASS_COMPLETE_TRIANGLE_INTEGRATED_BUILD_RECORD_RECHECK"
        and proof["source_sha256"] == original.SOURCE and proof["native_sha256"] == original.IMAGE
        and proof["parent_mode"] == MODE and proof["counts"] == COUNTS
        and proof["complete_files_rechecked"] == len(proof["inputs"]) > 0
        and proof["complete_reports_rechecked"] == len(proof["reports"]) > 0
        and proof["source_inverse_regenerated"] is True
        and proof["original_reports_modified"] is False
        and proof["native_executed"] is False and proof["torch_executed"] is False,
        "complete fresh default-parent build-recheck contract")
    for path, pin in proof["inputs"].items():
        original.need(set(pin) == {"bytes", "sha256"}, "whole outer file identity")
        checked(bind, path, pin)
    original.need(set(proof["reports"]) <= set(proof["inputs"]), "all outer reports in full input census")
    for path, pin in proof["reports"].items():
        original.need(pin == proof["inputs"][path], "exact outer report identity")
    paired_report = Path(paired_report).resolve(strict=True)
    original.need(str(paired_report) in proof["reports"], "same-run paired report in rechecked census")
    top = json.loads(checked(bind, paired_report, proof["reports"][str(paired_report)]))
    stages = ["parent2305", "compose", "partition", "native-first", "native-second"]
    original.need(top["status"] == "PASS_TRIANGLE_INTEGRATED_PAIRED_COLD_BUILD_ONLY"
        and top["functions"] == 2322 and top["source"]["sha256"] == original.SOURCE
        and top["native_sha256"] == original.IMAGE and top["parent_mode"] == MODE
        and top["paired_artifacts"] == 133 and top["complete_products_identical"] is True
        and top["all_inputs_unchanged"] is True and top["complete_parent_inverse"] is True
        and [row["stage"] for row in top["processes"]] == stages
        and set(top["child_reports"]) == set(stages),
        "same complete default paired-construction route and all five coordinator stages")
    original.need(set(top["builds"]) == {"native-first", "native-second"},
                  "both freshly constructed common images")
    for name, build in top["builds"].items():
        original.need(Path(build["path"]).resolve(strict=True) == paired_report.parent / name
            and build["units"] == 42 and build["native_sha256"] == original.IMAGE
            and len(build["artifacts"]) == 133, "exact same-run cold image and complete products")
        for relative, pin in build["artifacts"].items():
            path = str((paired_report.parent / name / relative).resolve(strict=True))
            original.need(proof["inputs"].get(path) == pin, "every paired product in full input census")
    original.need(top["builds"]["native-first"]["artifacts"] == top["builds"]["native-second"]["artifacts"],
                  "all133 complete cold products remain identical")
    parent_path = paired_report.parent / "parent2305/report.json"
    parent_source = paired_report.parent / "parent2305/native-first/runtime.hepta"
    original.need(Path(top["parent"]["path"]).resolve(strict=True) == parent_source
        and top["parent"]["functions"] == 2305 and top["parent"]["sha256"] == PARENT_SOURCE,
        "exact reconstructed parent2305 source")
    inherited = proof["parent_result"]
    original.need(inherited["status"] == "PASS_COMPLETE_TRIANGLE_CAPTURED_BUILD_RECORD_RECHECK"
        and inherited["source_sha256"] == PARENT_SOURCE and inherited["native_sha256"] == PARENT_IMAGE
        and inherited["complete_files_rechecked"] == len(inherited["complete_file_inventory"]) > 0
        and inherited["complete_reports_rechecked"] > 0
        and inherited["complete_parent_and_triangle_inverses_regenerated"] is True
        and inherited["triangle_transitive_dependencies_byte_identical"] == 202
        and inherited["all_original_bound_inputs_streams_products_rechecked"] is True
        and inherited["original_reports_modified"] is False
        and inherited["native_executed"] is False and inherited["torch_executed"] is False
        and inherited["counts"]["paired_builds"] == 1,
        "complete original recursive parent construction recheck")
    parent_files = inherited["complete_file_inventory"]
    for path, pin in parent_files.items():
        original.need(set(pin) == {"bytes", "sha256"}, "whole inherited file identity")
        checked(bind, path, pin)
        if path in proof["inputs"]:
            original.need(proof["inputs"][path] == pin, "unchanged shared parent/common file")
    original.need(inherited["reports"] == {str(parent_path): parent_files[str(parent_path)]}
        and proof["reports"][str(parent_path)] == parent_files[str(parent_path)],
        "the same complete parent report in both recursive readers")
    parent_top = json.loads(checked(bind, parent_path, parent_files[str(parent_path)]))
    original.need(parent_top["status"] == "PASS_TRIANGLE_CAPTURED_PAIRED_COLD_BUILD_ONLY"
        and parent_top["functions"] == 2305 and parent_top["source"]["sha256"] == PARENT_SOURCE
        and parent_top["native_sha256"] == PARENT_IMAGE
        and parent_top["parent_mode"] == "reconstructed_and_cold_built_2299"
        and parent_top["complete_parent_inverse"] is True
        and parent_top["complete_products_identical"] is True
        and parent_top["all_inputs_unchanged"] is True,
        "default2305 recursively reconstructed its original2299 parent")
    return dict(parent_mode=MODE, counts=COUNTS,
        outer_files=len(proof["inputs"]), outer_reports=len(proof["reports"]),
        recursive_parent_files=len(parent_files),
        recursive_parent_reports=inherited["complete_reports_rechecked"],
        every_outer_and_recursive_parent_file_fully_rebound=True)


def derive():
    raw = original.read(HERE / "admission.py", ORIGINAL)
    before = b'             and proof["complete_files_rechecked"] == 351 and proof["complete_reports_rechecked"] == 9'
    after = (b'             and proof["complete_files_rechecked"] == len(proof["inputs"])'
             b' and proof["complete_reports_rechecked"] == len(proof["reports"])\n'
             b'             and proof["parent_mode"] == "reconstructed_and_cold_built_2305"'
             b' and proof["counts"]["coordinator_processes"] == 5')
    old_loop = b'        for path, entry in proof["inputs"].items():'
    new_loop = b'        DEFAULT_CHAIN.bind_complete_default(self, proof, bind)\n' + old_loop
    body, proof = original.edited(raw, [
        (before, after, 1, "admit only the complete default chain using its exact current input/report census"),
        (old_loop, new_loop, 1, "rebind every recursive parent file and same-run construction report")
    ], allowed_functions={"Profile"})
    def methods(data):
        cls = next(node for node in ast.parse(data).body if isinstance(node, ast.ClassDef) and node.name == "Profile")
        return {node.name: ast.dump(node, include_attributes=False) for node in cls.body
                if isinstance(node, ast.FunctionDef)}
    old, new = methods(raw), methods(body)
    original.need(set(old) == set(new)
                  and {name for name in old if old[name] != new[name]} == {"admit_build"},
                  "only build-admission method changed; all original source/producer inverses unchanged")
    proof.update(changed_class_methods=["Profile.admit_build"], default_parent_mode=MODE,
        fixed_default_counts=COUNTS, historical_file_count_reused=False,
        original_native_comparators_modified=False, original_expected_values_modified=False,
        frozen_provided_parent_admission_modified=False)
    return body, proof


def bind_complete_default(profile, proof, bind):
    config = profile.config
    original.need(config.get("ci_admission") == KIND, "explicit isolated default-chain CI configuration")
    body, inverse = derive()
    profile.retain("ci-default-parent-admission.py", body)
    profile.retain("ci-default-parent-admission-inverse.json",
                   (json.dumps(inverse, sort_keys=True, indent=2) + "\n").encode())
    profile.bind_producers(bind)
    pin = config["paired_build_report"]
    checked(bind, pin["path"], pin)
    contract = validate_default(proof, pin["path"], bind)
    original.need(profile.build_directory == Path(pin["path"]).resolve(strict=True).parent / "native-first",
                  "native gate selects the first same-run complete cold image")
    profile.retain("ci-default-parent-admission-contract.json",
                   (json.dumps(contract, sort_keys=True, indent=2) + "\n").encode())
    profile.bind_producers(bind)


def install(config_path):
    original.need(json.loads(original.read(config_path))["ci_admission"] == KIND,
                  "default-chain admission is only selected explicitly")
    body, unused = derive()
    return original.module(body, HERE / "admission.py", "admission",
                           dict(DEFAULT_CHAIN=sys.modules[__name__]))
