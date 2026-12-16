"""Explicit single-build 2434 admission for the unchanged Current35 predicates."""
import importlib.util
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
BASE = ROOT / "tests/triangle_integrated_original35_v1/admission.py"
BASE_SHA = "cd89a6cc3625baddc53eea95365870910641fedfec2a8430feb84cc7bdbd573a"
SOURCE = "62c8903386813319231f6ac742eb2e07524c7203c253312d73d870b5eb1a9da9"
IMAGE = "f2a289a250da81e2474ab87c17fd71ea1a192ae60600133fbcba94af36682aa9"
FUNCTIONS, UNITS = 2434, 44
MODE = "single_fresh2434_with_rechecked_paired2414_ancestry"
KIND = "readonly2434-current35-v1"
CONFIG_SCHEMA = "heptatorch.readonly2434.current35-admission-config.v1"

_spec = importlib.util.spec_from_file_location("current35_original_inverse_utilities", BASE)
base = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(base)
base.read(BASE, BASE_SHA)


def json_bytes(value):
    return (json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + "\n").encode()


def checked(bind, path, pin):
    raw = bind(Path(path), pin["sha256"])
    base.need(base.identity(raw) == {key: pin[key] for key in ("bytes", "sha256")},
              "complete actual2434 input: " + str(path))
    return raw


def validate(proof, build_report, bind):
    base.need(proof["schema"] == "heptatorch.readonly2434.complete-build-recheck.v1"
              and proof["status"] == "PASS_COMPLETE_READONLY2434_BUILD_RECHECK"
              and proof["source_sha256"] == SOURCE and proof["native_sha256"] == IMAGE
              and proof["functions"] == FUNCTIONS and proof["units"] == UNITS
              and proof["source_inverse_regenerated"] is True
              and proof["single_candidate_build"] is True
              and proof["candidate_paired_build_qualified"] is False
              and proof["native_executed"] is False and proof["Torch_executed"] is False,
              "fresh complete single2434 build and independently checked ancestry")
    for path, pin in proof["inputs"].items():
        checked(bind, path, pin)
    path = Path(build_report).resolve(strict=True)
    base.need(path == Path(proof["build_directory"]) / "build.json"
              and str(path) in proof["inputs"]
              and proof["native_artifacts"]["build_report"] == proof["inputs"][str(path)]
              and proof["complete_files_rechecked"] == len(proof["inputs"]),
              "actual selected native report is in the complete custody census")
    built = json.loads(checked(bind, path, proof["inputs"][str(path)]))
    base.need(built["status"] == "PASS_NATIVE_BUILD_ONLY"
              and built["source_sha256"] == SOURCE and built["native_sha256"] == IMAGE
              and built["functions"] == built["complete_core_bodies_matched"] == FUNCTIONS
              and len(built["units"]) == built["units_planned"] == UNITS
              and len(built["processes"]) == UNITS + 1
              and built["objects_reused"] is False and built["all_inputs_unchanged"] is True,
              "all 44 newly compiled native units and the original linker process")
    return built


class Profile:
    def __init__(self, config_path):
        self.config_path = Path(config_path).resolve(strict=True)
        self.config_raw = base.read(self.config_path)
        self.config = json.loads(self.config_raw)
        base.need(self.config["schema"] == CONFIG_SCHEMA
                  and self.config["image_admission"] == KIND,
                  "explicit2434 training configuration")
        self.build_directory = Path(self.config["build_directory"]).resolve(strict=True)

    def bind_producers(self, bind):
        base.need(bind(self.config_path) == self.config_raw, "entire unchanged explicit configuration")
        for path, pin in self.config["producers"].items():
            checked(bind, path, pin)

    def admit_build(self, directory, bind, expected=None):
        base.need(Path(directory).resolve(strict=True) == self.build_directory,
                  "only the expressly selected native2434 image")
        self.bind_producers(bind)
        pin = self.config["complete_build_recheck"]
        proof = json.loads(checked(bind, pin["path"], pin))
        report = self.build_directory / "build.json"
        built = validate(proof, report, bind)
        bind(report, expected)
        bind(self.build_directory / "runtime.hepta", SOURCE)
        bind(self.build_directory / "heptatorch", IMAGE)
        return built
