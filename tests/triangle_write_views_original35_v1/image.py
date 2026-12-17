#!/usr/bin/env python3
"""Exact2350 admission derived from the frozen2322 profile, for a provided2330 parent.

This local mode checks both complete cold2350 builds. It does not claim that the
historical parent chain was reconstructed in this run. The default-parent CI
mode requires a separate admission and an actual independent qualification.
"""
import ast
import importlib.util
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
COMMON = HERE.parent / "triangle_integrated_original35_v1"
SUM32 = HERE.parent / "triangle_integrated_original_sum32_v1"
BASE_PATH = COMMON / "admission.py"
BASE_SHA = "cd89a6cc3625baddc53eea95365870910641fedfec2a8430feb84cc7bdbd573a"
SOURCE = "2b48bb6dfd8b71a9f0bb8eea3e2b19c95aed34873c42d9a8db4618193688cf2a"
IMAGE = "f9e3001839932a2938efe893b2e62e23e7bfc0fcaa99dc8d042f2a80fc26896e"
PARENT = "b7115fe28db4ded7c49e9af18fd78dfde6f8aed69c6598d6fa968528bcbe21dc"
MODE = "provided_exact_2330"
KIND = "provided-exact-2330-paired2350-v1"
CONFIG_SCHEMA = "heptatorch.write-views2350.original35-admission-config.v1"
COUNTS = dict(native_products=266, native_processes=86, coordinator_processes=4)

_spec = importlib.util.spec_from_file_location("frozen2322_utilities_for_exact2350", BASE_PATH)
base = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(base)
base.read(BASE_PATH, BASE_SHA)


def json_bytes(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()


def method_bytes(raw, name):
    cls = next(node for node in ast.parse(raw).body if isinstance(node, ast.ClassDef) and node.name == "Profile")
    node = next(node for node in cls.body if isinstance(node, ast.FunctionDef) and node.name == name)
    return b"".join(raw.splitlines(keepends=True)[node.lineno - 1:node.end_lineno])


def derive():
    raw = base.read(BASE_PATH, BASE_SHA)
    edits = [
        (base.SOURCE.encode(), SOURCE.encode(), 1, "exact complete2350 HIA identity"),
        (base.IMAGE.encode(), IMAGE.encode(), 1, "exact complete2350 ELF identity"),
        (b"FUNCTIONS, UNITS = 2322, 42", b"FUNCTIONS, UNITS = 2350, 42", 1,
         "complete2350 function census with the same42 cold units"),
        (b"heptatorch.integrated2322.original35-admission-config.v1", CONFIG_SCHEMA.encode(), 1,
         "separate explicit2350 admission configuration"),
        (method_bytes(raw, "admit_build"),
         b"    def admit_build(self, directory, bind, expected=None):\n"
         b"        return EXACT_IMAGE.admit_build(self, directory, bind, expected)\n", 1,
         "read the whole same-run2350 paired-build proof and every actual input"),
        (b"len(added) == 1522", b"len(added) == 1550", 1,
         "exact independently counted2350-to800 added-function census"),
        (b"heptatorch.integrated2322.original800-complete-source-inverse.v1",
         b"heptatorch.write-views2350.original800-complete-source-inverse.v1", 1,
         "label the new complete inverse with its actual image"),
    ]
    body, proof = base.edited(raw, edits, allowed_functions={"Profile"})

    def methods(data):
        cls = next(node for node in ast.parse(data).body if isinstance(node, ast.ClassDef) and node.name == "Profile")
        return {node.name: ast.dump(node, include_attributes=False) for node in cls.body if isinstance(node, ast.FunctionDef)}

    before, after = methods(raw), methods(body)
    changed = {name for name in before if before[name] != after[name]}
    base.need(set(before) == set(after) and changed == {"__init__", "admit_build", "restore_800"},
              "only explicit image configuration, build admission and source inverse identity changed")
    proof.update(schema="heptatorch.write-views2350.original2322-profile-inverse.v1",
        source_sha256=SOURCE, native_sha256=IMAGE, actual_functions=2350, original_functions=800,
        unchanged_original_functions=715, modified_original_functions=85, added_functions=1550,
        changed_class_methods=sorted(changed), full_original_file_recovered=True,
        original_numerical_owner_error_or_case_predicates_modified=False,
        inherited_PASS_transferred=False, accepted_parent_mode=MODE,
        historical_file_count_reused=False, default_parent_chain_qualified=False)
    return body, proof


def checked(bind, path, pin):
    raw = bind(Path(path), pin["sha256"])
    base.need(base.identity(raw) == {key: pin[key] for key in ("bytes", "sha256")},
              "complete exact2350 input identity: " + str(path))
    return raw


def validate(proof, paired_path, bind):
    base.need(proof["schema"] == "heptatorch.triangle-write-with-views.complete-build-recheck.v1"
        and proof["status"] == "PASS_COMPLETE_TRIANGLE_WRITE_WITH_VIEWS_BUILD_RECORD_RECHECK"
        and proof["source_sha256"] == SOURCE and proof["native_sha256"] == IMAGE
        and proof["parent_mode"] == MODE and proof["parent_result"] is None and proof["counts"] == COUNTS
        and proof["complete_files_rechecked"] == len(proof["inputs"]) > 0
        and proof["complete_reports_rechecked"] == len(proof["reports"]) > 0
        and proof["source_inverse_regenerated"] is True and proof["original_reports_modified"] is False
        and proof["native_executed"] is False and proof["torch_executed"] is False,
        "complete freshly executed provided-parent2350 build reader")
    for path, pin in proof["inputs"].items():
        base.need(set(pin) == {"bytes", "sha256"}, "whole declared build input identity")
        checked(bind, path, pin)
    base.need(set(proof["reports"]) <= set(proof["inputs"]), "all original reports in the whole input census")
    for path, pin in proof["reports"].items():
        base.need(pin == proof["inputs"][path], "complete report/input hash join")
    paired_path = Path(paired_path).resolve(strict=True)
    base.need(str(paired_path) in proof["reports"], "same actual paired build report in the fresh reader")
    top = json.loads(checked(bind, paired_path, proof["reports"][str(paired_path)]))
    stages = ["compose", "partition", "native-first", "native-second"]
    base.need(top["status"] == "PASS_TRIANGLE_WRITE_WITH_VIEWS_PAIRED_COLD_BUILD_ONLY"
        and top["functions"] == 2350 and top["source"]["sha256"] == SOURCE and top["native_sha256"] == IMAGE
        and top["parent_mode"] == MODE and top["complete_parent_inverse"] is True
        and top["complete_products_identical"] is True and top["paired_artifacts"] == 133
        and top["all_inputs_unchanged"] is True
        and [row["stage"] for row in top["processes"]] == stages and set(top["child_reports"]) == set(stages),
        "all same-run provided-parent cold build stages and whole products")
    base.need(top["parent"]["functions"] == 2330 and top["parent"]["sha256"] == PARENT,
              "exact complete provided2330 parent source")
    checked(bind, top["parent"]["path"], top["parent"])
    base.need(set(top["builds"]) == {"native-first", "native-second"}, "both independent cold2350 images")
    for label, build in top["builds"].items():
        directory = paired_path.parent / label
        base.need(Path(build["path"]).resolve(strict=True) == directory and build["units"] == 42
            and build["native_sha256"] == IMAGE and len(build["artifacts"]) == 133,
            "exact same-run cold output directory and complete product population")
        for name, pin in build["artifacts"].items():
            base.need(str((directory / name).resolve(strict=True)) in proof["inputs"]
                and proof["inputs"][str((directory / name).resolve(strict=True))] == pin,
                "every original paired product remains fully input-bound")
    base.need(top["builds"]["native-first"]["artifacts"] == top["builds"]["native-second"]["artifacts"],
              "all133 complete products remain byte-identical")
    return dict(parent_mode=MODE, counts=COUNTS, complete_files=len(proof["inputs"]),
        complete_reports=len(proof["reports"]), source_sha256=SOURCE, native_sha256=IMAGE,
        all_paired_source_products_processes_rebound=True, parent_source_sha256=PARENT,
        historical_parent_cold_builds_reexecuted=False, default_parent_mode_qualified=False)


def admit_build(profile, directory, bind, expected=None):
    base.need(Path(directory).resolve(strict=True) == profile.build_directory,
              "explicit exact2350 native directory")
    body, inverse = derive()
    profile.retain("exact2350-derived-profile.py", body)
    profile.retain("exact2350-profile-inverse.json", json_bytes(inverse))
    profile.bind_producers(bind)
    config = profile.config
    base.need(config.get("image_admission") == KIND, "separate strict provided-parent2350 configuration")
    pin = config["complete_build_recheck"]
    proof = json.loads(checked(bind, pin["path"], pin))
    top_pin = config["paired_build_report"]
    checked(bind, top_pin["path"], top_pin)
    contract = validate(proof, top_pin["path"], bind)
    base.need(profile.build_directory == Path(top_pin["path"]).resolve(strict=True).parent / "native-first",
              "only this actual paired build's first image is selected")
    built = json.loads(bind(profile.build_directory / "build.json", expected))
    base.need(built["status"] == "PASS_NATIVE_BUILD_ONLY" and built["functions"] == 2350
        and built["source_sha256"] == SOURCE and built["native_sha256"] == IMAGE
        and built["complete_core_bodies_matched"] == 2350 and len(built["units"]) == 42
        and len(built["processes"]) == 43 and built["objects_reused"] is False
        and built["all_inputs_unchanged"] is True and built["link_exit"] == 0,
        "actual complete selected cold source, image, units and processes")
    bind(profile.build_directory / "runtime.hepta", SOURCE)
    bind(profile.build_directory / "heptatorch", IMAGE)
    profile.retain("exact2350-paired-build-contract.json", json_bytes(contract))
    profile.bind_producers(bind)
    return built


def install(config_path):
    config = json.loads(base.read(config_path))
    base.need(config.get("schema") == CONFIG_SCHEMA and config.get("image_admission") == KIND,
              "explicit2350 admission selected before any historical driver import")
    body, unused = derive()
    return base.module(body, BASE_PATH, "admission", dict(EXACT_IMAGE=sys.modules[__name__]))
