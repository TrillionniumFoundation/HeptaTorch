"""Project all eight original logical build fields through the complete2371 source and cold-pair reader."""
import hashlib
import importlib.util
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
BINDING = ROOT / "tests/nested_options_int32_unary_v1/binding.py"
BINDING_SHA = "cf64ba2d08f7854bbfd43f69e5e171e5348e1fae62e3ccd9dc6b5105aa8e864b"
BUILD_KEYS = ("report_sha256", "native_build_sha256", "source_admission_sha256",
              "source_sha256", "native", "functions", "units", "cold_build")


def need(ok, reason):
    if not ok:
        raise AssertionError(reason)


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def bind_build(directory, binary):
    directory = Path(directory).resolve(strict=True)
    binary = Path(binary).resolve(strict=True)
    reader_raw = BINDING.read_bytes()
    need(identity(reader_raw)["sha256"] == BINDING_SHA,
         "exact complete2371 source, artifact, process and both cold-build reader")
    spec = importlib.util.spec_from_file_location("logical2371_original_complete_cold_reader", BINDING)
    reader = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(reader)
    need(reader.PROFILES == {"nestedint32unary_2371": {"functions": 2371, "prefix": "hianestedint32unary"}},
         "the explicit signed Int32 unary2371 receiving profile")
    inputs = reader.Inputs()
    inputs.read(Path(__file__).resolve())
    inputs.read(BINDING, dict(sha256=BINDING_SHA))
    current, inverse, admitted_binary, cold = reader.admit_application(directory, inputs)
    candidate_raw = inputs.read(directory / "candidate.json")
    build_raw = inputs.read(directory / "native/build.json", current["build_report"])
    admission_raw = inputs.read(directory / "composed/source-admission.json")
    need(binary == admitted_binary == directory / "native/heptatorch"
         and current["functions"] == 2371
         and current["artifacts"]["heptatorch"]["sha256"] == current["native_sha256"],
         "all original build field values describe the complete admitted primary executable")
    result = dict(report_sha256=identity(candidate_raw)["sha256"],
        native_build_sha256=identity(build_raw)["sha256"],
        source_admission_sha256=identity(admission_raw)["sha256"],
        source_sha256=current["source_sha256"], native=current["artifacts"]["heptatorch"],
        functions=current["functions"], units=current["units"], cold_build=True)
    need(tuple(result) == BUILD_KEYS and BINDING.read_bytes() == reader_raw,
         "all eight original logical fields and the complete original receiving reader retained")
    inputs.recheck()
    return result
