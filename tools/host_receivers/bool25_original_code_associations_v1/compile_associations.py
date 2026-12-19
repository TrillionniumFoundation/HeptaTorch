#!/usr/bin/env python3
"""Compile four fixed Bool25 sources without importing or executing their code.

The three already preserved report associations are checked independently.
The fourth source and ProcessTree methods are compiled in every invocation.
Its historical comparison requires the exact optional whole outer report.
No numerical/Owner replay, wheel import, archive decode, or child is started.
"""
import argparse
import ast
import hashlib
import json
from pathlib import Path
import stat
import sys
import types

CODE_FIELDS = ("co_argcount", "co_posonlyargcount", "co_kwonlyargcount", "co_nlocals",
               "co_stacksize", "co_flags", "co_code", "co_consts", "co_names", "co_varnames",
               "co_filename", "co_name", "co_qualname", "co_firstlineno", "co_lnotab",
               "co_linetable", "co_exceptiontable", "co_freevars", "co_cellvars")
FIXED = json.loads("{\"roles\":[{\"role\":\"failure.py\",\"input\":\"originals/failure.py\",\"original_relative_path\":\"tests/bool_not25_existing_images3435_v1/failure.py\",\"original_filename\":\"/home/runner/work/_temp/hia-bool3435-existing-images-not25/staged-repository/tests/bool_not25_existing_images3435_v1/failure.py\",\"identity\":{\"bytes\":12598,\"sha256\":\"10ccb4f2746890099b41ba3839b05faaa097929bfb55bec2b9ad667b5d50b84f\"},\"expected_definitions\":{\"functions\":[\"fact\",\"write\",\"row\",\"locate_session\",\"launch_facts\",\"capture\"],\"classes\":{}}},{\"role\":\"reference-helper.py\",\"input\":\"originals/reference-helper.py\",\"original_relative_path\":\"tests/pinned_reference_custody.py\",\"original_filename\":\"/home/runner/work/_temp/hia-bool3435-existing-images-not25/staged-repository/tests/pinned_reference_custody.py\",\"identity\":{\"bytes\":52536,\"sha256\":\"fa91a644b8743493ed6ed8f29da966494983cf5eed7300faa715ee4e08c7212e\"},\"expected_definitions\":{\"functions\":[\"require\",\"sha\",\"identity\",\"actual_process\",\"normalized_absolute\",\"source_files\",\"stable_bytes\",\"wheel_anchor\",\"immutable_members\",\"installed_mode\",\"_publish_snapshot\",\"prepare_installed\",\"_installation_observation\",\"capture_wheel_entities\",\"finish_wheel_entities\",\"_verify_mapped_torch_entities\",\"read_wheel_entities\",\"checks_from_original\",\"begin_torch_capture\",\"finish_torch_capture\",\"_installed_record\",\"_observed_base\",\"_version_values\",\"record_reference\",\"read_reference\",\"begin\",\"finish_capture\",\"capture\",\"finish_reference\",\"supervise\",\"read\",\"main\"],\"classes\":{}}},{\"role\":\"original-process.py\",\"input\":\"originals/original-process.py\",\"original_relative_path\":\"tests/current_runtime_process.py\",\"original_filename\":\"/home/runner/work/_temp/hia-bool3435-existing-images-not25/staged-repository/tests/current_runtime_process.py\",\"identity\":{\"bytes\":9586,\"sha256\":\"36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523\"},\"expected_definitions\":{\"functions\":[\"process_row\",\"process_table\",\"execute\"],\"classes\":{\"ProcessTree\":[\"__init__\",\"track\",\"running\",\"signal_exact\",\"stop\"]}}},{\"role\":\"original-reference.py\",\"input\":\"originals/original-reference.py\",\"original_relative_path\":\"tests/bool_not25_existing_images3435_v1/original-reference.py\",\"original_filename\":\"/home/runner/work/_temp/hia-bool3435-existing-images-not25/staged-repository/tests/bool_not25_existing_images3435_v1/original-reference.py\",\"identity\":{\"bytes\":7706,\"sha256\":\"4c637ebc27844669e9325a97647e63c651cca61270f203d8e53399d32df45528\"},\"expected_definitions\":{\"functions\":[\"sha\",\"tensor\",\"trajectory\",\"main\"],\"classes\":{}}}],\"reports\":{\"native\":{\"input\":\"reports/native-report.json\",\"identity\":{\"bytes\":919623,\"sha256\":\"e27f6478f7a815cfd2e9c41bbb64f233443f2a1fc652454504a0f869ab0a66b2\"},\"blob_sha\":\"eafd6e04d6b84787162583526673458e3be62023\"},\"reference\":{\"input\":\"reports/reference-report.json\",\"identity\":{\"bytes\":743807,\"sha256\":\"f77fa8326df7056aa56fdc4fa6ee9d0ff1ee495d98b4c764dd391fa572628bff\"},\"blob_sha\":\"7cd610da2767332df9d3d21af639dd0645123807\"},\"context\":{\"input\":\"reports/reference-context.json\",\"identity\":{\"bytes\":4210,\"sha256\":\"41e13395f9284f619a1ff80b21ec0b65b6e6a614982d2f3a09f1238faa19dd5c\"},\"blob_sha\":\"b9edfc3846b5e6fefebe8b9ec96c73da553d0059\"},\"semantic\":{\"input\":\"reports/finite-semantic-v2.json\",\"identity\":{\"bytes\":347283,\"sha256\":\"b3a4e46c0bef37b2292fa7be8a8e1ff318563a259a6653de0609a325388d5f50\"},\"blob_sha\":\"4686a2757f1e66e7710a833e8a0bd73c8242f2f2\"}},\"basis\":{\"input\":\"originals/basis-common.py\",\"identity\":{\"bytes\":9237,\"sha256\":\"ba93d9bf7b6fb2699dd38bc47403186ea6221f7a33d23a5f424e2d2069fd2188\"}},\"outer\":{\"input\":\"reports/application-report.json\",\"identity\":{\"bytes\":68518546,\"sha256\":\"b3ec02728fd704450aa56929f8f9abad29aab41e892b83b8eae3bdfdb08cc9cb\"},\"original_name\":\"application/report.json\",\"available_from_existing_window1_file_ordinal\":199,\"original_report_parts\":77,\"whole_plaintext_Git_locator\":null}}")
PHYSICAL_FIELDS = ("st_dev", "st_ino", "st_mode", "st_nlink", "st_size", "st_mtime_ns", "st_ctime_ns")


def need(value, message):
    if not value:
        raise ValueError("Bool25 compile-only source association: " + message)


def identity(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=True, allow_nan=False)


def unique_object(pairs):
    result = {}
    for key, value in pairs:
        need(key not in result, "duplicate JSON object key")
        result[key] = value
    return result


def bad_constant(value):
    raise ValueError("non-finite JSON constant: " + value)


def parse(raw):
    return json.loads(raw, object_pairs_hook=unique_object, parse_constant=bad_constant)


def read_fixed(path, expected):
    path = Path(path)
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and not path.is_symlink() and before.st_nlink == 1,
         "ordinary whole single-link fixed input " + str(path))
    need(before.st_size == expected["bytes"], "fixed whole byte size " + str(path))
    raw = path.read_bytes()
    after = path.lstat()
    physical = {name: getattr(before, name) for name in PHYSICAL_FIELDS}
    need(physical == {name: getattr(after, name) for name in PHYSICAL_FIELDS}
         and identity(raw) == expected, "unchanged exact whole input " + str(path))
    return raw, physical


def code_value(value):
    if isinstance(value, types.CodeType):
        return {"code": {key: code_value(getattr(value, key)) for key in CODE_FIELDS}}
    if type(value) is bytes:
        return {"bytes": value.hex()}
    if type(value) is tuple:
        return {"tuple": [code_value(item) for item in value]}
    if type(value) in (str, int, bool) or value is None:
        return {"type": type(value).__name__, "value": value}
    if type(value) is float:
        return {"float_hex": value.hex()}
    if type(value) is complex:
        return {"complex_hex": [value.real.hex(), value.imag.hex()]}
    if type(value) is frozenset:
        rows = [code_value(item) for item in value]
        return {"frozenset": sorted(rows, key=lambda item: json.dumps(item, sort_keys=True))}
    if value is Ellipsis:
        return {"ellipsis": True}
    raise ValueError("unsupported original code constant: " + type(value).__name__)



def compile_original(raw, row):
    """Original complete compilation inventory, with no loader execution."""
    filename = row["original_filename"]
    tree = ast.parse(raw, filename=filename)
    kinds = (ast.FunctionDef, ast.AsyncFunctionDef)
    definitions = [node for node in tree.body if isinstance(node, kinds + (ast.ClassDef,))]
    need(len({node.name for node in definitions}) == len(definitions)
         and all(not node.decorator_list for node in definitions),
         "complete unique undecorated source definition inventory")
    functions = [node.name for node in definitions if isinstance(node, kinds)]
    classes = {node.name: node for node in definitions if isinstance(node, ast.ClassDef)}
    need(functions == row["expected_definitions"]["functions"]
         and set(classes) == set(row["expected_definitions"]["classes"]),
         "all original top-level functions and classes")
    need(not any(isinstance(node, (ast.Assign, ast.AnnAssign)) and isinstance(node.value, ast.Lambda)
                 for node in tree.body), "no unverified top-level lambda")
    compiled = compile(raw, filename, "exec", dont_inherit=True, optimize=0)
    code_list = [part for part in compiled.co_consts if isinstance(part, types.CodeType)]
    codes = {part.co_name: part for part in code_list}
    need(len(codes) == len(code_list) and set(codes) == set(functions) | set(classes),
         "whole compiled module definition census")
    proof = {name: code_value(codes[name]) for name in functions}
    for class_name, node in classes.items():
        need(not node.bases and not node.keywords, "unchanged original plain class")
        methods = [part for part in node.body if isinstance(part, kinds)]
        need([part.name for part in methods] == row["expected_definitions"]["classes"][class_name]
             and len({part.name for part in methods}) == len(methods)
             and all(not part.decorator_list for part in methods), "all original class methods")
        method_list = [part for part in codes[class_name].co_consts if isinstance(part, types.CodeType)]
        method_codes = {part.co_name: part for part in method_list}
        need(len(method_codes) == len(method_list)
             and set(method_codes) == {part.name for part in methods}, "all compiled original class methods")
        for part in methods:
            proof[class_name + "." + part.name] = code_value(method_codes[part.name])
    return proof


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--inputs", required=True)
    parser.add_argument("--output", required=True)
    parser.add_argument("--outer-report")
    args = parser.parse_args()
    root = Path(args.inputs).resolve(strict=True)
    output = Path(args.output)
    output.mkdir(parents=True, exist_ok=False)
    result = {
        "schema": "heptatorch.bool25.independent-original-code-associations.v1",
        "status": "STARTED_COMPILE_ONLY",
        "compiled_code_maps": {},
        "complete_original_source_bindings": [],
        "complete_association_checks": [],
        "complete_current_input_reads": [],
        "original_archive_code_executed": False,
        "original_HIA_or_native_executed": False,
        "Torch_imported_or_executed": False,
        "original116_semantics_replayed": False,
        "original_private_environment_reconstructed": False,
        "original_filename_values_rewritten": False,
        "full_original_qualification": False
    }
    cache = {}
    def take(label, fixed, explicit=None):
        path = Path(explicit) if explicit is not None else root / fixed["input"]
        raw, physical = read_fixed(path, fixed["identity"])
        cache[label] = (path, fixed["identity"], raw, physical)
        result["complete_current_input_reads"].append({
            "label": label, "current_path": str(path.resolve(strict=True)),
            "identity": fixed["identity"], "current_physical": physical
        })
        return raw
    try:
        need(sys.implementation.name == "cpython" and tuple(sys.version_info[:3]) == (3, 12, 3)
             and sys.flags.optimize == 0, "independent exact CPython 3.12.3 non-optimized compiler")
        result["actual_compiler"] = {
            "implementation": sys.implementation.name, "version": list(sys.version_info[:3]),
            "full_version": sys.version, "executable": str(Path(sys.executable).resolve(strict=True)),
            "optimize": sys.flags.optimize
        }
        basis = take("basis", FIXED["basis"])
        need(basis.decode("utf-8").count("def code_value(value):") == 1,
             "whole unchanged source of original nineteen-field serializer")
        semantic = parse(take("semantic", FIXED["reports"]["semantic"]))
        need(semantic["status"] == "PASS_FINITE_ORIGINAL_BOOL25_NUMERICAL_OWNER_PROTOCOL_BYTES_ONLY"
             and semantic["complete_source_code_associations"]["independent_CPython_compilation_executed"] is False,
             "original finite semantic receipt does not already claim this compilation")
        bindings = semantic["complete_source_code_associations"]["complete_source_bindings"]
        context = parse(take("context", FIXED["reports"]["context"]))
        need(context["initial_process"]["python_runtime"]["implementation"] == "cpython"
             and context["initial_process"]["python_runtime"]["version"] == [3, 12]
             and context["initial_process"]["python_runtime"]["full_version"].startswith("3.12.3 "),
             "exact historical compiler family and patch provenance")
        native = parse(take("native", FIXED["reports"]["native"]))
        reference = parse(take("reference", FIXED["reports"]["reference"]))
        for row in FIXED["roles"]:
            original = [item for item in bindings if item["role"] == row["role"]]
            need(len(original) == 1 and original[0]["original_path"] == row["original_filename"]
                 and original[0]["identity"] == row["identity"],
                 "one source-owned historical filename and full original source identity")
            raw = take(row["role"], row)
            result["compiled_code_maps"][row["role"]] = compile_original(raw, row)
            result["complete_original_source_bindings"].append(original[0])
        comparisons = [
            ("failure.py", "application/native/report.json", ["complete_actual_code", "failure"],
             native["complete_actual_code"]["failure"]),
            ("reference-helper.py", "application/reference/report.json", ["complete_actual_code", "helper"],
             reference["complete_actual_code"]["helper"]),
            ("original-reference.py", "application/reference/report.json", ["complete_original_observer_code"],
             reference["complete_original_observer_code"])
        ]
        if args.outer_report is not None:
            outer = parse(take("outer", FIXED["outer"], args.outer_report))
            comparisons.extend([
                ("original-process.py", "application/report.json", ["complete_actual_original_code", "supervisor"],
                 outer["complete_actual_original_code"]["supervisor"]),
                ("reference-helper.py", "application/report.json", ["complete_actual_original_code", "helper"],
                 outer["complete_actual_original_code"]["helper"])
            ])
        for role, original_file, field, recorded in comparisons:
            compiled = result["compiled_code_maps"][role]
            need(compiled == recorded and canonical(compiled) == canonical(recorded),
                 "entire independent original19-field CodeType association " + role + " " + original_file)
            result["complete_association_checks"].append({
                "source": role, "original_report": original_file, "complete_field_path": field,
                "top_level_functions_and_methods": len(compiled),
                "entire_recursive_nineteen_fields_equal": True,
                "exact_original_co_filename_preserved": True
            })
        for label, (path, expected, raw, physical) in cache.items():
            need(read_fixed(path, expected) == (raw, physical), "complete final fixed input readback " + label)
        result["four_complete_sources_compiled"] = True
        result["all_four_original_source_associations_verified"] = args.outer_report is not None
        result["complete_duplicate_outer_helper_association_verified"] = args.outer_report is not None
        result["original_outer_report_received"] = args.outer_report is not None
        result["status"] = ("PASS_FOUR_ORIGINAL_CODE_ASSOCIATIONS_ONLY" if args.outer_report is not None
                            else "PASS_THREE_STORED_CODE_ASSOCIATIONS_FOUR_COMPILE_ORACLES_ONLY")
        result["remaining_qualification"] = (
            "HOLD_OUTER_OWNER_PRIVATE_WHEEL_RAW_SNAPSHOTS_AND_FULL_OUTER_JOIN" if args.outer_report is not None
            else "HOLD_SUPERVISOR_AND_DUPLICATE_OUTER_HELPER_MAP_OUTER_OWNER_PRIVATE_WHEEL_RAW_SNAPSHOTS_AND_FULL_OUTER_JOIN")
    except BaseException as error:
        result["status"] = "FAIL_INDEPENDENT_ORIGINAL_CODE_ASSOCIATION"
        result["error"] = {"type": type(error).__name__, "message": str(error)}
        raise
    finally:
        raw = (json.dumps(result, indent=2, sort_keys=True, ensure_ascii=True, allow_nan=False) + "\n").encode()
        need(len(raw) <= 8388608, "complete compile-only result bounded at 8 MiB")
        with (output / "result.json").open("xb") as stream:
            stream.write(raw)
        print(json.dumps({"status": result["status"], "complete_result": identity(raw),
                          "full_original_qualification": False}, sort_keys=True))


if __name__ == "__main__":
    main()
