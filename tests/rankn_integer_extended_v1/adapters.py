"""Only build-admission adaptation of fixed original integer qualification programs."""
import ast
import hashlib
import importlib.util
import json
from pathlib import Path
import stat
from types import SimpleNamespace

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
PROFILE = "float_half_complete1646"
SOURCE = "ea0df12e3cbebaaa08dd2ab016f2ee8d99cac01664e6538a466547f47ef3e4bc"
IMAGE = "a0ee517eae37f1c896462472d37ddb1b4e4a7f9c9133ef3b364c48f4c72c94f9"
PINS_SHA = "67f954758ea04d53d24b7717f68dee38f819196dac2542cc9072b68cc78f4ad9"
REFERENCES_SHA = "606fd853b81ac13df70c8eda745d7074bec16d2026100e39b28ef5015e421d3c"
REGISTRY = "tools/current_runtime/rankn_current/build.py"
REGISTRY_SHA = "db1f70b5184783ce703a316b17a5951e288d0600d9b3c88521dec0bf15dc5aca"
GENERIC = "tests/rankn_float_integration_v1/build_binding.py"
GENERIC_SHA = "d951d79da69efb4667dd13017051281a9326cfb151e2ec470697da7195e42c6e"
NATIVE_MODES = ("native", "resources", "controls")
SPECS = {
    "binary": {
        "folder": "rankn_i64_binary",
        "cases": 2401,
        "calls": 7203,
        "frames": 7599,
        "modes": {
            "native": [
                "qualify.py",
                "PASS_RANKN_I64_BINARY_NATIVE_TORCH_AND_LIFECYCLE"
            ],
            "replay": [
                "replay.py",
                "PASS_INDEPENDENT_RANKN_I64_BINARY_EVIDENCE_REPLAY"
            ]
        }
    },
    "default_binary": {
        "folder": "rankn_i64_default_binary",
        "cases": 2559,
        "calls": 7677,
        "frames": 8109,
        "modes": {
            "native": [
                "qualify.py",
                "PASS_RANKN_I64_DEFAULT_BINARY_NATIVE_TORCH_AND_LIFECYCLE"
            ],
            "replay": [
                "replay.py",
                "PASS_INDEPENDENT_RANKN_I64_DEFAULT_BINARY_EVIDENCE_REPLAY"
            ]
        }
    },
    "compare": {
        "folder": "rankn_i64_compare",
        "cases": 2566,
        "calls": 15396,
        "frames": 8491,
        "modes": {
            "native": [
                "qualify.py",
                "PASS_RANKN_I64_COMPARE_NATIVE_TORCH_AND_LIFECYCLE"
            ],
            "replay": [
                "replay.py",
                "PASS_INDEPENDENT_RANKN_I64_COMPARE_EVIDENCE_REPLAY"
            ],
            "resources": [
                "resources.py",
                "PASS_NATIVE_BOOL_ALLOCATION_FAILURE_AND_RECOVERY"
            ],
            "resources-replay": [
                "replay_resources.py",
                "PASS_INDEPENDENT_COMPARISON_RESOURCE_REPLAY"
            ],
            "reader-controls": [
                "controls.py",
                "PASS_ACTUAL_FRAME_REPLAY_CONTROLS"
            ]
        }
    },
    "dim_reduce": {
        "folder": "rankn_i64_dim_reduce",
        "cases": 1334,
        "calls": 108368,
        "frames": 11052,
        "modes": {
            "native": [
                "qualify.py",
                "PASS_RANKN_I64_DIM_REDUCE_NATIVE_TORCH_AND_LIFECYCLE"
            ],
            "replay": [
                "replay.py",
                "PASS_INDEPENDENT_RANKN_I64_DIM_REDUCE_EVIDENCE_REPLAY"
            ],
            "resources": [
                "resources.py",
                "PASS_RANKN_I64_DIM_REDUCE_ACTUAL_OOM_RECOVERY"
            ],
            "resources-replay": [
                "replay_resources.py",
                "PASS_INDEPENDENT_RANKN_DIM_RESOURCE_REPLAY"
            ]
        }
    },
    "multi_reduce": {
        "folder": "rankn_i64_multi_reduce",
        "cases": 489,
        "calls": 47694,
        "frames": 16247,
        "modes": {
            "native": [
                "qualify.py",
                "PASS_RANKN_I64_MULTI_NATIVE_NUMERIC_LAYOUT_LIFETIME"
            ],
            "replay": [
                "replay.py",
                "PASS_INDEPENDENT_RANKN_I64_MULTI_EVIDENCE_REPLAY"
            ],
            "controls": [
                "controls.py",
                "PASS_RANKN_I64_MULTI_NATIVE_PROTOCOL_AND_ALLOCATION_CONTROLS"
            ],
            "controls-replay": [
                "controls_replay.py",
                "PASS_INDEPENDENT_RANKN_I64_MULTI_CONTROLS_REPLAY"
            ]
        }
    },
    "index_select": {
        "folder": "rankn_index_select",
        "cases": 3948,
        "calls": 3948,
        "frames": 11968,
        "case_set": "main",
        "modes": {
            "native": [
                "run.py",
                "PASS_RANKN_INDEX_SELECT_NATIVE_MATRIX"
            ],
            "replay": [
                "replay.py",
                "PASS_INDEPENDENT_INDEX_SELECT_FRAME_REPLAY"
            ],
            "controls": [
                "controls.py",
                "PASS_RANKN_INDEX_SELECT_CONTROLS"
            ],
            "controls-replay": [
                "controls_replay.py",
                "PASS_INDEPENDENT_INDEX_SELECT_CONTROL_REPLAY"
            ],
            "reader-controls": [
                "reader_controls.py",
                "PASS_INDEX_SELECT_READER_SEMANTIC_CONTROLS"
            ]
        }
    },
    "index_select_supplement": {
        "folder": "rankn_index_select",
        "cases": 346,
        "calls": 346,
        "frames": 1049,
        "case_set": "supplement",
        "modes": {
            "native": [
                "run.py",
                "PASS_RANKN_INDEX_SELECT_NATIVE_MATRIX"
            ],
            "replay": [
                "replay.py",
                "PASS_INDEPENDENT_INDEX_SELECT_FRAME_REPLAY"
            ]
        }
    }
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
    need(identity(before) == identity(path.lstat()) and len(raw) == before.st_size, "stable complete file")
    need(expected is None or sha(raw) == expected, "fixed entire file: " + str(path))
    return raw


def load(path, raw, name):
    spec = importlib.util.spec_from_file_location(name, path)
    value = importlib.util.module_from_spec(spec)
    exec(compile(raw, str(path), "exec"), value.__dict__)
    return value


def pin_records():
    result = json.loads(read(HERE / "pins.json", PINS_SHA))
    need(result["original_byte_identical_git_blobs"] == 75
         and result["original_git_commit"] == "fe2c639650ca0fc631c3b4d7b1a2df8c84b4d0b9",
         "all original source files belong to the fixed published tree")
    return result["sources"]


def capture():
    pins = {}
    for relative, record in pin_records().items():
        raw = read(ROOT / relative, record["sha256"])
        need(len(raw) == record["bytes"], "complete original source size")
        pins[relative] = record["sha256"]
    for path in sorted(HERE.iterdir()):
        if path.suffix in (".py", ".json") and path.is_file():
            pins[str(path.relative_to(ROOT))] = sha(read(path))
    return pins


def binding(profile):
    need(profile == PROFILE, "only the explicitly qualified complete successor profile")
    read(ROOT / REGISTRY, REGISTRY_SHA)
    generic = load(ROOT / GENERIC, read(ROOT / GENERIC, GENERIC_SHA), "integer_extended_complete_build_reader")
    def bind_build(report, binary):
        result = generic.bind_build(profile, report, binary)
        need(result["functions"] == 1646 and result["objects"] == 31
             and result["source_sha256"] == SOURCE and result["native_sha256"] == IMAGE,
             "complete actual source, all 31 objects and exact successor ELF")
        read(ROOT / REGISTRY, REGISTRY_SHA)
        return result
    return SimpleNamespace(bind_build=bind_build)


def fixed_reference(component, directory):
    manifest = json.loads(read(HERE / "references.json", REFERENCES_SHA))
    need(manifest["parent_native_acceptance_inherited"] is False, "reference custody grants no native qualification")
    expected = manifest["references"][component]
    directory = Path(directory).resolve(strict=True)
    need(str(directory) == expected["directory"], "fixed exact reference collection")
    need({p.name for p in directory.iterdir()} == set(expected["files"]), "complete original reference directory")
    for name, record in expected["files"].items():
        need(len(read(directory / name, record["sha256"])) == record["bytes"], "entire original reference file")
    record = expected["custody"]
    proof_raw = read(record["path"], record["sha256"])
    need(len(proof_raw) == record["bytes"], "whole provenance proof")
    proof = json.loads(proof_raw)
    if expected["origin"] == "published_original_archive":
        need(proof["status"] == "PASS_ENTIRE_PUBLISHED_ARCHIVE_AND_EXACT_REFERENCE_RECOVERY"
             and not proof["native_executed"] and not proof["torch_executed"]
             and not proof["inherited_parent_acceptance"], "actual entire archive recovery only")
        for key in ("manifest_sha256", "archive_sha256", "git_commit"):
            need(proof[key] == expected[key], "original archive identity: " + key)
        need(proof["source_sha256"] == expected["custodian_source_sha256"]
             == sha(read(HERE / "recover_references.py")), "exact complete archive custodian")
        for name, item in expected["files"].items():
            found = [v for v in proof["references"].values() if v["destination"] == str(directory / name)]
            need(len(found) == 1 and all(found[0][key] == item[key] for key in ("bytes", "sha256")),
                 "each restored reference belongs to the original full member census")
    else:
        need(expected["origin"] == "fresh_unchanged_original_index_select_producer"
             and proof["status"] == "PASS_BOTH_ORIGINAL_INDEX_SELECT_REFERENCES_AND_FULL_PRIVATE_INSTALLATION"
             and proof["environment_after_identical"] is True
             and proof["exclusive_private_lock_held_across_verification_and_collection"] is True
             and proof["original_producers_and_numerical_populations_unchanged"] is True,
             "actual unchanged original collection under complete environment custody")
        need(proof["reference_collector_sha256"] == expected["custodian_source_sha256"]
             == sha(read(HERE / "reference.py")) and proof["references"][component] == expected["files"],
             "fixed collector and all actual reference streams")
        environment = proof["environment_before"]
        need(environment["wheel_members"] == 12567 and environment["copied_dependency_and_python_files"] == 8399
             and environment["complete_wheel_member_bytes_and_modes_verified"] is True,
             "all original wheel and copied Python/support bytes verified")
        for key in ("environment_before", "environment_after"):
            item = expected[key]
            raw = read(item["path"], item["sha256"])
            need(len(raw) == item["bytes"] and json.loads(raw) == environment, "complete identical original installation")
        producer = directory.with_name(directory.name + "-producer")
        need({p.name for p in producer.iterdir()} == set(expected["producer_files"]), "whole unchanged producer directory")
        for name, item in expected["producer_files"].items():
            need(len(read(producer / name, item["sha256"])) == item["bytes"], "exact original producer bytes")
        receipt = proof["actual_collector_receipts"][component]
        need(receipt["exit_code"] == 0 and receipt["stdout_EOF"] and receipt["stderr_EOF"],
             "successful actual original collector completion")
    return dict(origin=expected["origin"], files=expected["files"],
                custody_sha256=record["sha256"], custodian_source_sha256=expected["custodian_source_sha256"])


def bodies(raw):
    text = raw.decode("utf-8")
    lines = raw.splitlines(keepends=True)
    result = {}
    for item in ast.parse(text).body:
        if isinstance(item, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)) and item.name != "main":
            start = min([item.lineno] + [x.lineno for x in item.decorator_list])
            result[item.name] = sha(b"".join(lines[start-1:item.end_lineno]))
    return result


def prepare(component, mode, binder):
    spec = SPECS[component]
    need(mode in spec["modes"], "original program mode exists")
    path = ROOT / "tests" / spec["folder"] / spec["modes"][mode][0]
    original = read(path, pin_records()[str(path.relative_to(ROOT))]["sha256"])
    substitutions, delegated = [], None
    if mode == "native" and component in ("binary", "default_binary", "compare"):
        old, factory = {
            "binary": (1365, 'module(REPO / "tests/rankn_tensor/qualify.py", "binary_cold_build_binder")'),
            "default_binary": (1383, 'module(HERE / "build_binding.py", "default_binary_cold_build_binder")'),
            "compare": (1421, 'module(HERE / "build_binding.py", "compare_cold_build_binder")'),
        }[component]
        substitutions = [
            (("builder = " + factory).encode(), b"builder = SUCCESSOR_BINDER"),
            ((f'need(build_binding["functions"] == {old}, "complete {old}-function candidate")').encode(),
             b'need(build_binding["functions"] == 1646, "complete 1646-function successor candidate")'),
        ]
    elif component == "compare" and mode == "resources":
        substitutions = [(b'load(HERE / "build_binding.py", "comparison_resource_build").bind_build(args.build_report, args.binary)',
                          b'SUCCESSOR_BINDER.bind_build(args.build_report, args.binary)')]
    elif component == "dim_reduce" and mode == "resources":
        substitutions = [(b'qualified.binder.bind_build(args.build_report.resolve(), args.binary)',
                          b'SUCCESSOR_BINDER.bind_build(args.build_report.resolve(), args.binary)')]
    elif component == "multi_reduce" and mode == "native":
        substitutions = [(b'builder=module(HERE/"build_binding.py","multi_cold_build_binder")',
                          b'builder=SUCCESSOR_BINDER')]
    elif component == "multi_reduce" and mode == "controls":
        substitutions = [(b'builder=q.module(HERE/"build_binding.py","multi_controls_cold_build")',
                          b'builder=SUCCESSOR_BINDER')]
    prepared = original
    for before, after in substitutions:
        need(prepared.count(before) == 1 and after not in prepared, "one explicit build-admission substitution")
        prepared = prepared.replace(before, after, 1)
    inverse = prepared
    for before, after in reversed(substitutions):
        need(inverse.count(after) == 1, "one complete inverse substitution")
        inverse = inverse.replace(after, before, 1)
    need(inverse == original, "whole original controller restored byte-for-byte")
    need(bodies(original) == bodies(prepared), "every non-main function/class body remains byte-identical")
    namespace = dict(__name__="integer_extended_frozen_controller", __file__=str(path), SUCCESSOR_BINDER=binder)
    exec(compile(prepared, str(path), "exec"), namespace)
    if component == "dim_reduce" and mode == "native":
        namespace["binder"] = binder
        delegated = "binder"
    elif component.startswith("index_select") and mode == "native":
        namespace["binding"] = binder
        delegated = "binding"
    elif component == "index_select" and mode == "controls":
        namespace["driver"].binding = binder
        delegated = "driver.binding"
    return dict(path=path, execute=namespace["main"], namespace=namespace, original=original,
                prepared=prepared, substitutions=substitutions, delegated=delegated,
                unchanged_function_and_class_bodies=bodies(original))


def result_build(report):
    if "build" in report:
        return report["build"]
    if "source_and_build" in report:
        return report["source_and_build"]
    return report["identity"]["build"]


def expected_native_mode(mode):
    if mode == "resources-replay":
        return "resources"
    if mode == "controls-replay":
        return "controls"
    return "native"


def check_result(component, mode, result):
    spec = SPECS[component]
    need(result["status"] == spec["modes"][mode][1], "original whole execution or independent replay passed")
    if mode == "native":
        need(result["cases"] == spec["cases"] and result["frames"] == spec["frames"],
             "complete unchanged original native matrix and frame populations")
        if component.startswith("index_select"):
            need(result["case_set"] == spec["case_set"] and result["case_filter"] is None,
                 "original complete index-select population without diagnostic filtering")
        else:
            need(result["full_matrix"] is True, "all original cases actually executed")
            calls = result["reduction_calls"] if component in ("dim_reduce", "multi_reduce") else result["calls"]
            need(calls == spec["calls"], "all original selected operations executed")
    elif mode == "replay":
        cases = result["cases"] if component in ("multi_reduce", "index_select", "index_select_supplement") else result["native_cases"]
        need(cases == spec["cases"], "all original matrix cases independently replayed")
        if component.startswith("index_select"):
            need(result["case_set"] == spec["case_set"] and result["diagnostic_subset"] is False,
                 "independent original index-select reader covers whole chosen population")
        else:
            need(result["frames"] == spec["frames"], "all original native frames replayed")
