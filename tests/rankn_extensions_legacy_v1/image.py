"""Bind exact2506 while preserving the complete historical profile inverse."""
import ast
import importlib.util
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
COMMON = ROOT / "tests/triangle_integrated_original35_v1"
BASE_PATH = COMMON / "admission.py"
BASE_SHA = "cd89a6cc3625baddc53eea95365870910641fedfec2a8430feb84cc7bdbd573a"
PREVIOUS = ROOT / "tests/triangle_write_views_original35_v1/image.py"
PREVIOUS_SHA = "6158beeb9bc2aec4b2c72ba6ee0e293e772bd2b59540ff6eec141f7fba34ad5d"
CHECKER = ROOT / "tests/rankn_extensions_current35_v3/build_recheck.py"
CHECKER_SHA = "3eb6aa614a69629c0e27a497907bc263dd01f8149a880cf26c7727a31327eb23"
SOURCE = "e7add973f53e3cf93e7b51efba174c60a0bed41a6d2a50c48e24c9df27e39a14"
IMAGE = "cbb95a8f4bf109bcaf8c361e8f4c206730ef0847500a2df29bc4f7e78f1a44d1"
FUNCTIONS, UNITS = 2506, 45
MODE = "single_fresh2506_with_rechecked_paired2414_ancestry"
KIND = "extensions2506-complete-legacy-v1"
CONFIG_SCHEMA = "heptatorch.extensions2506.legacy-admission-config.v1"

_spec = importlib.util.spec_from_file_location("extensions2506_legacy_inverse_utilities", BASE_PATH)
base = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(base)
base.read(BASE_PATH, BASE_SHA)
_spec = importlib.util.spec_from_file_location("extensions2506_complete_previous_legacy_image", PREVIOUS)
previous = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(previous)
base.read(PREVIOUS, PREVIOUS_SHA)


def json_bytes(value):
    return (json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + "\n").encode()


def derive():
    raw, preceding = previous.derive()
    body, proof = base.edited(raw, [
        (previous.SOURCE.encode(), SOURCE.encode(), 1, "the complete actual2506 HIA source"),
        (previous.IMAGE.encode(), IMAGE.encode(), 1, "the complete actual2506 linked ELF"),
        (b"FUNCTIONS, UNITS = 2350, 42", b"FUNCTIONS, UNITS = 2506, 45", 1,
         "all2506 functions and45 newly compiled native units"),
        (previous.CONFIG_SCHEMA.encode(), CONFIG_SCHEMA.encode(), 1, "separate explicit legacy2506 configuration"),
        (b"len(added) == 1550", b"len(added) == 1706", 1,
         "complete independently counted2506-to800 added-function census"),
        (b"heptatorch.write-views2350.original800-complete-source-inverse.v1",
         b"heptatorch.extensions2506.original800-complete-source-inverse.v1", 1,
         "actual subject of the complete source inverse"),
    ], allowed_functions={"Profile"})
    def methods(source):
        cls = next(node for node in ast.parse(source).body
                   if isinstance(node, ast.ClassDef) and node.name == "Profile")
        return {node.name: ast.dump(node, include_attributes=False)
                for node in cls.body if isinstance(node, ast.FunctionDef)}
    old, new = methods(raw), methods(body)
    changed = {name for name in old if old[name] != new[name]}
    base.need(old.keys() == new.keys() and changed == {"__init__", "restore_800"},
              "same entire previous profile except explicit configuration and inverse census")
    proof.update(schema="heptatorch.extensions2506.legacy-image-profile-inverse.v1",
                 preceding_complete_profile_inverse=preceding,
                 preceding_image_wrapper=base.identity(base.read(PREVIOUS, PREVIOUS_SHA)),
                 source_sha256=SOURCE, native_sha256=IMAGE, functions=FUNCTIONS, units=UNITS,
                 unchanged_original800_functions=715, modified_original800_functions=85,
                 added_functions=1706, removed_original_functions=0,
                 changed_class_methods=sorted(changed),
                 complete_original_numeric_owner_error_case_predicates_unchanged=True,
                 candidate_build_paired=False, inherited_PASS_transferred=False,
                 semantic_compatibility_inferred_from_textual_inverse=False)
    return body, proof


def producer_paths():
    paths = {BASE_PATH, PREVIOUS, CHECKER}
    paths.update(path for path in HERE.iterdir()
                 if path.is_file() and path.suffix in (".py", ".json", ".md"))
    paths.update(ROOT / "tests/triangle_write_views_original_historical_v2" / name
                 for name in ("entry.py", "run.py", "read.py"))
    return sorted(paths)


def checked(bind, path, pin):
    raw = bind(Path(path), pin["sha256"])
    base.need(base.identity(raw) == {key: pin[key] for key in ("bytes", "sha256")},
              "complete actual2506 input: " + str(path))
    return raw


def validate(proof, outer_path, bind):
    outer_path = Path(outer_path).resolve(strict=True)
    directory = outer_path.parent / "native"
    base.need(proof["schema"] == "heptatorch.extensions2506.complete-build-recheck.v1"
              and proof["status"] == "PASS_COMPLETE_EXTENSIONS2506_BUILD_RECHECK"
              and proof["source_sha256"] == SOURCE and proof["native_sha256"] == IMAGE
              and proof["functions"] == FUNCTIONS and proof["units"] == UNITS
              and proof["source_inverse_regenerated"] is True
              and proof["single_candidate_build"] is True
              and proof["candidate_paired_build_qualified"] is False
              and proof["all_inputs_unchanged"] is True
              and proof["native_executed"] is False and proof["Torch_executed"] is False
              and Path(proof["build_directory"]).resolve(strict=True) == directory,
              "fresh complete exact2506 admission with original paired2414 ancestry")
    for path, pin in proof["inputs"].items():
        checked(bind, path, pin)
    base.need(proof["complete_files_rechecked"] == len(proof["inputs"])
              and str(outer_path) in proof["inputs"], "complete input census includes actual outer build")
    top = json.loads(checked(bind, outer_path, proof["inputs"][str(outer_path)]))
    original = proof["original2506_build"]
    native = proof["native_artifacts"]
    base.need(top["schema"] == "heptatorch.rankn-extensions.build.v4"
              and top["status"] == "PASS_NATIVE_BUILD_ONLY" and top["functions"] == FUNCTIONS
              and top["units"] == UNITS and top["all_bound_inputs_unchanged"] is True
              and top["source"]["sha256"] == SOURCE and top["native"]["sha256"] == IMAGE
              and top["parent_route"] in ("provided_exact_chain2414", "reconstructed_chain2414")
              and original["source_sha256"] == SOURCE and original["native_sha256"] == IMAGE
              and original["functions"] == FUNCTIONS and original["complete_parent_inverse"] is True
              and len(original["added_functions"]) == 92
              and len(original["changed_original_functions"]) == 16
              and len(original["source_inverse_stages"]) == 9
              and original["outer_build_report"] == proof["inputs"][str(outer_path)]
              and original["complete_native_artifacts"] == native
              and proof["source_inverse"] == original["source_inverse_stages"],
              "same complete nine-stage source, fresh native build and original source inverse")
    for name, pin in native["artifacts"].items():
        path = (directory / name).resolve(strict=True)
        base.need(path.is_relative_to(directory) and proof["inputs"][str(path)] == pin,
                  "every actual native product is in the whole input census")
    native_report = directory / "build.json"
    built = json.loads(checked(bind, native_report, proof["inputs"][str(native_report)]))
    base.need(native["build_report"] == proof["inputs"][str(native_report)]
              and native["functions"] == FUNCTIONS and native["units"] == UNITS
              and built["status"] == "PASS_NATIVE_BUILD_ONLY"
              and built["functions"] == built["complete_core_bodies_matched"] == FUNCTIONS
              and built["source_sha256"] == SOURCE and built["native_sha256"] == IMAGE
              and len(built["units"]) == built["units_planned"] == UNITS
              and len(built["processes"]) == UNITS + 1
              and built["objects_reused"] is False and built["all_inputs_unchanged"] is True
              and built["link_exit"] == 0,
              "all45 fresh units and original final linker process")
    base.need(checked(bind, outer_path.parent / "aggregate.hepta", top["source"])
              == bind(directory / "runtime.hepta", SOURCE), "actual complete source equals linked native source")
    checked(bind, directory / "heptatorch", top["native"])
    return dict(source_sha256=SOURCE, native_sha256=IMAGE, functions=FUNCTIONS, units=UNITS,
                accepted_parent_mode=MODE, actual_parent_route=top["parent_route"],
                complete_files_rechecked=len(proof["inputs"]),
                complete_admission_sha256=base.sha(json_bytes(original)),
                all_nine_source_inverses_and_original_native_predicates_rechecked=True,
                candidate_build_paired=False, native_executed=False,
                full_original35_group_corpus_qualified=False)


def admit_build(profile, directory, bind, expected=None):
    directory = Path(directory).resolve(strict=True)
    base.need(directory == profile.build_directory, "only the actual selected2506 native build")
    body, inverse = derive()
    profile.retain("exact2506-derived-profile.py", body)
    profile.retain("exact2506-profile-inverse.json", json_bytes(inverse))
    profile.bind_producers(bind)
    config = profile.config
    base.need(config["image_admission"] == KIND, "explicit2506 historical qualification selected")
    pin = config["complete_build_recheck"]
    proof = json.loads(checked(bind, pin["path"], pin))
    top_pin = config["outer_build_report"]
    checked(bind, top_pin["path"], top_pin)
    contract = validate(proof, top_pin["path"], bind)
    base.need(directory == Path(top_pin["path"]).resolve(strict=True).parent / "native",
              "actual native directory belongs to the complete selected build")
    built = json.loads(bind(directory / "build.json", expected))
    profile.retain("exact2506-complete-build-contract.json", json_bytes(contract))
    profile.bind_producers(bind)
    return built


def install(config_path):
    config = json.loads(base.read(config_path))
    base.need(config["schema"] == CONFIG_SCHEMA and config["image_admission"] == KIND,
              "explicit2506 image before importing any historical driver")
    body, unused = derive()
    return base.module(body, BASE_PATH, "admission", dict(EXACT_IMAGE=sys.modules[__name__]))
