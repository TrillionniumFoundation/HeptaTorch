"""Explicit complete1646 build binding for frozen integer numerical controllers."""
import hashlib
import importlib.util
import json
from pathlib import Path
import stat
from types import SimpleNamespace

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
PROFILE = "float_half_complete1646"
REGISTRY = "tools/current_runtime/rankn_current/build.py"
REGISTRY_SHA = "db1f70b5184783ce703a316b17a5951e288d0600d9b3c88521dec0bf15dc5aca"
GENERIC = "tests/rankn_float_integration_v1/build_binding.py"
GENERIC_SHA = "d951d79da69efb4667dd13017051281a9326cfb151e2ec470697da7195e42c6e"
CONTROLLERS = "tests/rankn_kernels_v1/controllers.json"
CONTROLLERS_SHA = "840b13e47654d94b4051783387e53f408ad64050294c5f59e1a15001063f19de"
SOURCE = "ea0df12e3cbebaaa08dd2ab016f2ee8d99cac01664e6538a466547f47ef3e4bc"
IMAGE = "a0ee517eae37f1c896462472d37ddb1b4e4a7f9c9133ef3b364c48f4c72c94f9"
SPECS = {
    "unary": ("rankn_i64_unary", "run.py", 1295, "PASS_RANKN_I64_UNARY_NATIVE",
              "PASS_INDEPENDENT_RANKN_I64_UNARY_REPLAY"),
    "bitwise": ("rankn_i64_bitwise", "qualify.py", 2559, "PASS_RANKN_I64_BITWISE_NATIVE_TORCH_AND_LIFECYCLE",
                "PASS_INDEPENDENT_RANKN_I64_BITWISE_EVIDENCE_REPLAY"),
}


def need(condition, message):
    if not condition:
        raise AssertionError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def read(path, expected=None):
    path = Path(path)
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1, "ordinary fixed input: " + str(path))
    raw = path.read_bytes()
    identity = lambda s: (s.st_dev, s.st_ino, s.st_mode, s.st_size, s.st_mtime_ns, s.st_ctime_ns)
    need(identity(before) == identity(path.lstat()) and len(raw) == before.st_size, "stable entire source")
    need(expected is None or sha(raw) == expected, "frozen entire file: " + str(path))
    return raw


def load(path, raw, name):
    spec = importlib.util.spec_from_file_location(name, path)
    value = importlib.util.module_from_spec(spec)
    exec(compile(raw, str(path), "exec"), value.__dict__)
    return value


def capture(component):
    contract = read(ROOT / CONTROLLERS, CONTROLLERS_SHA)
    pins = dict(json.loads(contract)["components"][component])
    pins.update({CONTROLLERS: CONTROLLERS_SHA, REGISTRY: REGISTRY_SHA, GENERIC: GENERIC_SHA})
    for relative, digest in pins.items():
        read(ROOT / relative, digest)
    for path in sorted(HERE.iterdir()):
        if path.suffix in (".py", ".json") and path.is_file():
            pins[str(path.relative_to(ROOT))] = sha(read(path))
    return pins


def binding():
    read(ROOT / REGISTRY, REGISTRY_SHA)
    generic = load(ROOT / GENERIC, read(ROOT / GENERIC, GENERIC_SHA), "integer_complete_original_build_reader")
    def bind_build(report, binary):
        result = generic.bind_build(PROFILE, report, binary)
        need(result["functions"] == 1646 and result["objects"] == 31
             and result["source_sha256"] == SOURCE and result["native_sha256"] == IMAGE,
             "complete actual1646 source, 31 objects and exact native ELF")
        read(ROOT / REGISTRY, REGISTRY_SHA)
        return result
    return SimpleNamespace(bind_build=bind_build)


def fixed_reference(component, directory):
    manifest = json.loads(read(HERE / "references.json"))
    need(manifest["binding_sha256"] == "93cd23dae1d955888b4c43ad9218648572e014cdc79bbb2abd48a7e7a7e9cc3a",
         "fixed entire actual reference collection and environment record")
    directory = Path(directory).resolve(strict=True)
    expected = manifest["references"][component]
    need({p.name for p in directory.iterdir()} == set(expected), "complete original reference directory")
    for name, record in expected.items():
        raw = read(directory / name, record["sha256"])
        need(len(raw) == record["bytes"], "complete reference byte count")
    binding_raw = read(directory.parent / "reference-environment-binding.json", manifest["binding_sha256"])
    evidence = json.loads(binding_raw)
    need(evidence["status"] == "PASS_BOTH_ORIGINAL_INTEGER_REFERENCES_AND_FULL_PRIVATE_INSTALLATION"
         and evidence["environment_after_identical"] is True
         and evidence["exclusive_private_lock_held_across_verification_and_collection"] is True,
         "original collection and complete installation custody")
    need(evidence["reference_collector_sha256"] == sha(read(HERE / "reference.py"))
         and evidence["references"][component] == expected, "exact collector and retained reference stream")
    environment = evidence["environment_before"]
    need(environment["wheel_members"] == 12567
         and environment["copied_dependency_and_python_files"] == 8399
         and environment["complete_wheel_member_bytes_and_modes_verified"] is True,
         "complete original wheel and copied Python dependency populations")
    need(json.loads(read(directory.parent / "environment-before.json"))
         == json.loads(read(directory.parent / "environment-after.json")) == environment,
         "original complete before and after environment records")
    return dict(binding_sha256=sha(binding_raw), files=expected, complete_environment_custody=True)


def prepare(component, replay, binder):
    folder, filename, _, _, _ = SPECS[component]
    path = ROOT / "tests" / folder / ("replay.py" if replay else filename)
    pins = json.loads(read(ROOT / CONTROLLERS, CONTROLLERS_SHA))["components"][component]
    original = read(path, pins[str(path.relative_to(ROOT))])
    prepared, substitutions = original, []
    if component == "bitwise" and not replay:
        substitutions = [
            (b'builder = module(HERE / "build_binding.py", "bitwise_cold_build_binder")',
             b'builder = SUCCESSOR_BINDER'),
            (b'need(build_binding["functions"] == 1440, "complete 1440-function bitwise candidate")',
             b'need(build_binding["functions"] == 1646, "complete 1646-function successor candidate")'),
        ]
        for before, after in substitutions:
            need(prepared.count(before) == 1 and after not in prepared, "one explicit build-admission substitution")
            prepared = prepared.replace(before, after, 1)
        inverse = prepared
        for before, after in reversed(substitutions):
            need(inverse.count(after) == 1, "one complete inverse substitution")
            inverse = inverse.replace(after, before, 1)
        need(inverse == original, "whole original numerical controller restored byte-for-byte")
    namespace = dict(__name__="integer_complete_frozen_controller", __file__=str(path), SUCCESSOR_BINDER=binder)
    exec(compile(prepared, str(path), "exec"), namespace)
    if component == "unary" and not replay:
        namespace["binding"] = binder
    return path, namespace["main"], original, prepared, substitutions
