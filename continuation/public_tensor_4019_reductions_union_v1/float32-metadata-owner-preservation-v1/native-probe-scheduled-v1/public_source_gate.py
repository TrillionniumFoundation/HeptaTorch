#!/usr/bin/env python3
"""Whole current float32 public SOURCE plus independent original probe controls.

The same-job original30 controls keep their immutable F64 source and report scope.
The current656-file public verifier replays all14 complete source routes separately.
Neither source domain creates a Runtime or grants native numerical qualification.
"""
import argparse
import ast
import copy
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import re
import stat
import struct
import sys
import traceback
import types

PREFIX = "continuation/public_tensor_4019_reductions_union_v1/float32-metadata-owner-preservation-v1/native-probe-scheduled-v1/"
GUARD_MESSAGE = "complete original Owner probe object/ELF/stack and separate new executable"
SOURCE_SCHEMA = "heptatorch.float32-metadata-owner-preservation.public-source-controls.v1"
INPUT_SCHEMA = "heptatorch.float32-owner.current-public-source-gate-input.v1"
REPORT_SCHEMA = "heptatorch.float32-owner.current-public-source-gate.v1"
REPORT_RELATIVE = "reduction-collectors-source/public-source/controls/source-controls-report.json"
OUTPUT_RELATIVE = "public-probe-source-gate"
MAX_REPORT_BYTES = 16777216
CURRENT_PARENT_ROLES = json.loads("[\"public11\",\"public_mean\",\"native_union\",\"public4019\",\"f32_mean100\",\"arg164\",\"reductions_union\",\"scalar_index\",\"export_closed_native_union\",\"composition_v2\",\"integer_axis\",\"integer_canonical\",\"scalar_owner_canonical\",\"f64_metadata_owner_canonical\"]")
NEGATIVE_NAMES = (
    "changed-complete-mean-parent-identity",
    "changed-complete-qualifier-input-identity",
    "changed-caller-fixture-identity",
    "malformed-complete-qualifier-string",
    "staging-helper-rejects-a-different-source-fixture",
    "old-profile-fallback-cannot-be-selected",
    "shifted-original-arg-insertion-offset",
    "missing-complete-original-arg-block",
    "required-exact-integer-parser-fix-cannot-be-omitted",
    "shifted-exact-integer-parser-offset",
    "previous-Owner-build-cannot-be-selected",
    "core-component-cannot-substitute-Owner-component",
    "unchanged-Owner-claim-cannot-be-restored",
    "immediate-c7-Owner-build-cannot-be-selected",
    "immediate-c7-Owner-source-cannot-be-selected",
    "immediate-F64-Owner-build-cannot-be-selected",
    "immediate-F64-Owner-source-cannot-be-selected",
)
GUARD_PLAN = (
    ("current-31896-new-guard", "new", True),
    ("current-31896-old-stale-guard", "old", False),
    ("historical-31895-new-guard", "new", False),
    ("historical-31895-old-guard", "old", True),
    ("stale-private-count-only", "new", False),
    ("stale-recomputed-count-only", "new", False),
    ("other-equal-count-31897", "new", False),
    ("changed-original-source-identity", "new", False),
    ("changed-complete-ELF-dictionary", "new", False),
    ("changed-complete-stack-dictionary", "new", False),
    ("maximum-path-bound-exceeded", "new", False),
    ("required-stack-bound-exceeded", "new", False),
    ("reserved-stack-not-4096", "new", False),
    ("wrong-ELF-magic", "new", False),
    ("wrong-ELF-executable-type", "new", False),
    ("complete-image-bound-exceeded", "new", False),
    ("all-original-inclusive-boundaries", "new", True),
    ("wrong-current-count-at-strict-limit", "new", False),
)
REPORT_PLAN = (
    "current-complete-public-SOURCE",
    "historical-public-fixture",
    "historical-runtime-component",
    "historical-input-count",
    "missing-compiled-source",
    "missing-complete-source-input",
    "native-claim-cannot-substitute-SOURCE",
    "source-primary-error-present",
    "source-cleanup-error-present",
    "missing-original-negative-control",
    "missing-terminal-provenance-control",
    "missing-scalar-behavior-control",
)


def need(condition, message):
    if not condition:
        raise ValueError("public collector SOURCE: " + message)


def identity(raw):
    return dict(blob_sha=hashlib.sha1(b"blob " + str(len(raw)).encode("ascii") + b"\0" + raw).hexdigest(),
                bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def physical(row):
    return {name: getattr(row, name) for name in
            ("st_dev", "st_ino", "st_mode", "st_size", "st_mtime_ns", "st_ctime_ns", "st_nlink")}


def whole(path, expected=None, limit=None):
    path = Path(path)
    need(path.is_absolute() and path.resolve(strict=True) == path and not path.is_symlink(),
         "canonical regular whole file " + str(path))
    with path.open("rb") as stream:
        before = os.fstat(stream.fileno())
        need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1, "one regular source/output link")
        if expected is not None:
            need(type(expected["bytes"]) is int and before.st_size == expected["bytes"],
                 "complete declared byte count " + str(path))
        if limit is not None:
            need(before.st_size <= limit, "complete report exceeds fixed local read bound " + str(path))
        raw = stream.read(before.st_size + 1)
        need(len(raw) == before.st_size and stream.read(1) == b"", "whole EOF " + str(path))
        after = os.fstat(stream.fileno())
    need(physical(before) == physical(after) == physical(path.stat()),
         "complete physical file unchanged across read " + str(path))
    current = identity(raw)
    if expected is not None:
        need(all(current[key] == expected[key] for key in current if key in expected),
             "complete file identities " + str(path))
    return raw, dict(path=str(path), identity=current, physical=physical(after))


def decode(raw):
    def pairs(items):
        out = {}
        for key, value in items:
            need(key not in out, "duplicate JSON key " + key)
            out[key] = value
        return out
    return json.loads(raw, object_pairs_hook=pairs,
                      parse_constant=lambda text: (_ for _ in ()).throw(ValueError("nonfinite JSON " + text)))


def encode(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode("utf-8")


def write(path, value):
    raw = encode(value)
    with Path(path).open("xb") as stream:
        stream.write(raw)
    saved, fact = whole(path, identity(raw))
    need(saved == raw and decode(saved) == value, "complete saved report readback")
    return fact


def error_record(error):
    return dict(module=type(error).__module__, type=type(error).__qualname__, message=str(error),
                traceback="".join(traceback.format_exception(error)),
                notes=list(getattr(error, "__notes__", ())))


def pin_identity(pin):
    return {key: pin[key] for key in ("bytes", "sha256", "blob_sha")}


def declared_pins(value, trail=()):
    if type(value) is dict:
        if {"path", "bytes", "sha256", "blob_sha"} <= set(value):
            yield trail, value
        for key, child in value.items():
            yield from declared_pins(child, trail + (str(key),))
    elif type(value) is list:
        for index, child in enumerate(value):
            yield from declared_pins(child, trail + (str(index),))


def method_source(raw, class_name, method_name, complete_block=False):
    text = raw.decode("utf-8")
    lines = text.splitlines(keepends=True)
    module = ast.parse(text)
    classes = [node for node in module.body if isinstance(node, ast.ClassDef) and node.name == class_name]
    need(len(classes) == 1, "one actual " + class_name + " class")
    klass = classes[0]
    selected = [(index, node) for index, node in enumerate(klass.body)
                if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and node.name == method_name]
    need(len(selected) == 1, "one actual " + class_name + "." + method_name)
    index, node = selected[0]
    start = min([node.lineno] + [item.lineno for item in node.decorator_list]) - 1
    stop = node.end_lineno
    if complete_block and index + 1 < len(klass.body):
        following = klass.body[index + 1]
        stop = min([following.lineno] + [item.lineno for item in getattr(following, "decorator_list", [])]) - 1
    return "".join(lines[start:stop]), klass


def loader_proof(parent_raw, candidate_raw, edits):
    before, unused = method_source(parent_raw, "Runtime", "_load")
    after, klass = method_source(candidate_raw, "Runtime", "_load")
    need(type(edits) is list and len(edits) > 0, "finite explicit native-union loader literal edits")
    current = before
    replay = []
    for ordinal, edit in enumerate(edits):
        need(type(edit) is dict and set(edit) == {"old", "new"}
             and type(edit["old"]) is str and type(edit["new"]) is str
             and edit["old"] and edit["new"] and edit["old"] != edit["new"],
             "nonempty literal loader edit")
        need(current.count(edit["old"]) == 1, "unique complete loader forward literal")
        current = current.replace(edit["old"], edit["new"], 1)
        replay.append(dict(ordinal=ordinal, old=edit["old"], new=edit["new"]))
    need(current == after, "whole candidate _load is the fixed native-union parent plus exact listed edits")
    for edit in reversed(edits):
        need(current.count(edit["new"]) == 1, "unique complete loader inverse literal")
        current = current.replace(edit["new"], edit["old"], 1)
    need(current == before, "whole loader inverse restores the fixed native-union parent")
    loaders = [node.name for node in klass.body if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))
               and (node.name == "_load" or node.name.startswith("_load_"))]
    need(loaders == ["_load"], "no alternate Runtime loader or old-profile fallback method")
    return dict(status="PASS_LITERAL_SOURCE_ONLY", complete_literal_edits=replay,
                parent_complete_method_utf8_identity=identity(before.encode("utf-8")),
                candidate_complete_method_utf8_identity=identity(after.encode("utf-8")),
                whole_forward_equal=True, whole_inverse_equal=True, Runtime_instantiated=False)


def top_region(raw, name):
    text = raw.decode("utf-8", "strict")
    declarations = list(re.finditer(r"^(?:def|class) ([A-Za-z_][A-Za-z0-9_]*)[(:]", text, re.M))
    selected = [index for index, item in enumerate(declarations) if item.group(1) == name]
    need(len(selected) == 1, "one complete top-level declaration " + name)
    index = selected[0]
    end = declarations[index + 1].start() if index + 1 < len(declarations) else len(text)
    return text[declarations[index].start():end].encode("utf-8")


def function_node(raw, name):
    module = ast.parse(raw.decode("utf-8", "strict"))
    selected = [node for node in module.body if isinstance(node, ast.FunctionDef) and node.name == name]
    need(len(selected) == 1, "one original function AST " + name)
    return selected[0]


def json_constant(raw, name):
    module = ast.parse(raw.decode("utf-8", "strict"))
    selected = [node.value for node in module.body if isinstance(node, ast.Assign)
                and len(node.targets) == 1 and isinstance(node.targets[0], ast.Name)
                and node.targets[0].id == name]
    need(len(selected) == 1, "one complete JSON source binding " + name)
    value = selected[0]
    need(isinstance(value, ast.Call) and isinstance(value.func, ast.Attribute)
         and isinstance(value.func.value, ast.Name) and value.func.value.id == "json"
         and value.func.attr == "loads" and len(value.args) == 1 and not value.keywords
         and isinstance(value.args[0], ast.Constant) and type(value.args[0].value) is str,
         "literal whole JSON source binding " + name)
    return decode(value.args[0].value.encode("utf-8"))


def checked_pin(pin):
    need(type(pin) is dict and set(pin) == {"path", "blob_sha", "bytes", "sha256"},
         "exact four-field complete source pin")
    path = pin["path"]
    need(type(path) is str and path and "\\" not in path
         and not PurePosixPath(path).is_absolute() and str(PurePosixPath(path)) == path
         and ".." not in PurePosixPath(path).parts and "." not in PurePosixPath(path).parts,
         "canonical repository-relative whole input")
    need(type(pin["bytes"]) is int and pin["bytes"] > 0
         and type(pin["blob_sha"]) is str and re.fullmatch(r"[0-9a-f]{40}", pin["blob_sha"])
         and type(pin["sha256"]) is str and re.fullmatch(r"[0-9a-f]{64}", pin["sha256"]),
         "positive complete input size and both lowercase digests")
    return pin


def public_source_specs(raw):
    module = ast.parse(raw.decode("utf-8", "strict"))
    bindings = {}
    for name in ("INTERFACES", "PROPERTIES"):
        values = [node.value for node in module.body if isinstance(node, ast.Assign)
                  and len(node.targets) == 1 and isinstance(node.targets[0], ast.Name)
                  and node.targets[0].id == name]
        need(len(values) == 1, "one complete public interface binding " + name)
        bindings[name] = ast.literal_eval(values[0])
    function = function_node(raw, "actual_reduction_interfaces")
    values = [node.value for node in function.body if isinstance(node, ast.Assign)
              and len(node.targets) == 1 and isinstance(node.targets[0], ast.Name)
              and node.targets[0].id == "specifications"]
    need(len(values) == 1, "one unchanged complete reduction specifications list")
    reductions = ast.literal_eval(values[0])
    need(len(bindings["INTERFACES"]) == 11 and len(reductions) == 11,
         "all original public11 and reduction11 source methods")
    return bindings["INTERFACES"], bindings["PROPERTIES"], reductions


def validate_public_report(value, fixture, fixture_pin, runtime_raw, qualifier_raw, specifications):
    need(type(value) is dict and value["schema"] == SOURCE_SCHEMA
         and value["status"] == "PASS_SOURCE_IMPORT_CONTROLS_ONLY"
         and value["actual_CPython"] is True and value["all_programs_fully_compiled"] is True,
         "actual complete current public SOURCE success")
    need(all(value[key] is False for key in
             ("actual_native", "actual_Torch", "actual_HIA_compiler", "Runtime_instantiated",
              "Tensor_operations_executed", "original_comparator_executed",
              "numerical_qualification_claimed", "manual_package_exports_assigned", "primary_present"))
         and value["complete_cleanup_errors"] == [] and value["complete_retention_errors"] == [],
         "source-only successful stop, retention and cleanup")
    files = fixture["files"]
    registry = {pin["path"]: pin for pin in files}
    python = {path: pin for path, pin in registry.items() if path.endswith(".py")}
    need(len(files) == len(registry) == 656 and len(python) == 260,
         "complete current656 registry with260 original and new Python sources")
    need(value["complete_fixture_identity"] == pin_identity(fixture_pin)
         and value["complete_runtime_loading_component"] == fixture["runtime_loading_component"]
         and value["complete_unique_input_paths"] == 656
         and value["declared_pin_occurrences"] == 893,
         "current fixture, component, complete656 inventory and893 pin occurrences")
    need(value["complete_source_inputs"] == {path: pin_identity(pin) for path, pin in registry.items()},
         "all complete source report identities equal the new physical registry")
    compiled = value["complete_compiled_inputs"]
    need(type(compiled) is list and len(compiled) == 260
         and all(type(row) is dict and set(row) == {"source", "status"} and row["status"] == "PASS"
                 for row in compiled)
         and len({row["source"]["path"] for row in compiled}) == 260
         and {row["source"]["path"]: row["source"] for row in compiled} == python,
         "each of260 complete actual compiled Python source identities")
    imported = [("original_mean_driver", fixture["programs"]["original_mean_driver"])]
    imported += [(role, pin) for role, pin in fixture["programs"].items()
                 if role not in ("runtime_candidate", "initializer", "source_controls", "original_mean_driver")]
    need(len(imported) == 18
         and value["complete_imported_helper_modules"] ==
             [dict(role=role, source=pin, name="hepta_public_union_source_" + role) for role, pin in imported],
         "all18 actual whole helper imports from the current fixture")
    negatives = value["complete_negative_controls"]
    need(type(negatives) is list and [row["name"] for row in negatives] == list(NEGATIVE_NAMES)
         and all(row["status"] == "REJECTED" and row["actual_native"] is False
                 and row["expected_error"]["module"] == "builtins"
                 and row["expected_error"]["type"] ==
                     ("SyntaxError" if row["name"] == "malformed-complete-qualifier-string" else "ValueError")
                 and type(row["expected_error"]["traceback"]) is str and row["expected_error"]["traceback"]
                 for row in negatives)
         and value["source_rejection_control_count"] == 17,
         "all15 original andtwo current-F64 negative controls with complete intended errors")
    malformed = qualifier_raw + b'\nraise ValueError("controlled unterminated qualifier string\n'
    need(value["malformed_qualifier_control"]["original"] == fixture["programs"]["qualifier"]
         and value["malformed_qualifier_control"]["complete_controlled_source_identity"] == identity(malformed)
         and value["malformed_qualifier_control"]["original_source_modified"] is False,
         "the original malformed source control binds the complete repaired qualifier")
    five = value["complete_original_five_control_report"]
    need(five["status"] == "PASS_ACTUAL_CPYTHON_PUBLIC_IMPORT_INTERFACES"
         and len(five["controlled_cases"]) == 5
         and all(row["status"] == "PASS" for row in five["controlled_cases"])
         and value["original_full_package_import_controls"] == 5
         and len(value["controlled_source_mutations"]) == 5
         and all(row["original_file_modified"] is False
                 and row["native_object_or_operation_simulated"] is False
                 for row in value["controlled_source_mutations"]),
         "the complete original five import controls and five explicit source mutations")
    interfaces, properties, reductions, expected_loader, historical_source = specifications
    need(value["native_union_loader_literal_proof"] == expected_loader
         and value["complete_integer_axis_SOURCE45_ancestor"] == historical_source
         and value["integer_axis_ancestor_qualification_scope"] == dict(
             complete_historical_SOURCE_report_whole_read=True, historical_source_groups=45,
             historical_groups_reexecuted_by_this_program=False,
             final_mean_dimensions_whole_body_equal_to_actual_SOURCE45_candidate=True,
             final_actual_package_class_source_checked=True,
             original_current_F64_dispatch_and_locked_methods_preserved=True,
             historical_322_comparisons_transferred=False, current_native_qualification=False),
         "whole current loader route and exact unchanged historical SOURCE45 scope")
    expected_public = []
    for name, signature in interfaces.items():
        source, unused = method_source(runtime_raw, "Tensor", name)
        expected_public.append(dict(name=name, status="PASS_ACTUAL_CLASS_SOURCE_ONLY",
                                    property_descriptor=name in properties, signature=signature,
                                    complete_method_utf8_identity=identity(source.encode("utf-8")),
                                    Tensor_or_Runtime_instance_created=False))
    expected_reductions = []
    for class_name, name, signature, parent in reductions:
        source, unused = method_source(runtime_raw, class_name, name)
        expected_reductions.append(dict(name=class_name + "." + name, parent=parent, signature=signature,
                                       status="PASS_ACTUAL_CLASS_SOURCE_ONLY",
                                       complete_method_utf8_identity=identity(source.encode("utf-8")),
                                       Tensor_or_Runtime_instance_created=False))
    for role, expected in (("actual_public11_import_controls", expected_public),
                           ("actual_reduction_import_controls", expected_reductions)):
        need(value[role] == [dict(actual_import_ordinal=index, complete_controls=expected,
                                  actual_CPython=True, actual_native=False) for index in range(2)],
             "both complete actual class-source imports " + role)
    stage = value["actual_staging_source_path_read"]
    need(stage == dict(source=fixture_pin, status="PASS", Runtime_instantiated=False)
         and value["actual_class_source_checks"] == 44,
         "actual staging reads the same repaired canonical fixture and44 source class checks")
    scalar = value["complete_scalar_behavior_report"]
    need(scalar["schema"] == "heptatorch.public4019-reductions-union.scalar-behavior-source-controls.v1"
         and scalar["status"] == "PASS_SOURCE_CONTROLS" and scalar["control_count"] == 75
         and scalar["original_source_groups_retained"] == 46
         and scalar["new_scalar_index_source_groups"] == 29 and scalar["final_Runtime_source_used"] is True
         and scalar["actual_native"] is False and scalar["actual_Torch"] is False
         and scalar["numerical_qualification_claimed"] is False
         and value["scalar_behavior_source_controls"] == 75
         and value["original_scalar_behavior_groups"] == 46
         and value["additional_scalar_behavior_groups"] == 29
         and value["controlled_source_methods_executed"] is True
         and value["source_method_replies_are_explicit_fixtures"] is True,
         "all75 original finite source-method controls retain their explicit fixture scope")
    terminal = value["complete_terminal_owner_provenance_report"]
    need(terminal["program"] == fixture["programs"]["owner_terminal_provenance"]
         and terminal["control_count"] == 14 and terminal["positive_count"] == 2
         and terminal["rejection_count"] == 12 and terminal["actual_native"] is False
         and terminal["actual_Torch"] is False and value["terminal_owner_provenance_source_controls"] == 14,
         "all14 unchanged Owner terminal provenance source controls")
    api = value["complete_scalar_API_source_route"]
    need(api["status"] == "PASS_COMPLETE_SOURCE_ROUTE_ONLY" and api["full_adapter_forward_inverse"] is True
         and api["paired_cases"] == 29 and api["native_controls"] == 3 and api["native_empty_proofs"] == 4
         and api["original_164_adapter_changed"] is False and api["actual_native"] is False
         and api["actual_Torch"] is False and api["numerical_qualification_claimed"] is False,
         "unchanged scalar API route remains source-only")


def current_report_controls(value, fixture, fixture_pin, runtime_raw, qualifier_raw, specifications, old):
    rows = []
    def call(selected):
        validate_public_report(selected, fixture, fixture_pin, runtime_raw, qualifier_raw, specifications)
    call(value)
    rows.append(dict(name=REPORT_PLAN[0], status="PASS", expected_acceptance=True,
                     complete_source_report_identity=identity(encode(value))))
    mutations = [
        lambda v: v.__setitem__("complete_fixture_identity", pin_identity(old["fixture"])),
        lambda v: v.__setitem__("complete_runtime_loading_component", old["component"]),
        lambda v: v.__setitem__("complete_unique_input_paths", 624),
        lambda v: v["complete_compiled_inputs"].pop(),
        lambda v: v["complete_source_inputs"].pop(next(iter(v["complete_source_inputs"]))),
        lambda v: v.__setitem__("actual_native", True),
        lambda v: v.__setitem__("primary_present", True),
        lambda v: v["complete_cleanup_errors"].append(dict(type="ExplicitSourceFixture")),
        lambda v: v["complete_negative_controls"].pop(),
        lambda v: v["complete_terminal_owner_provenance_report"].__setitem__("control_count", 13),
        lambda v: v["complete_scalar_behavior_report"].__setitem__("control_count", 74),
    ]
    need(len(mutations) + 1 == len(REPORT_PLAN) == 12, "twelve current-report source binding controls")
    for name, mutate in zip(REPORT_PLAN[1:], mutations):
        selected = copy.deepcopy(value)
        mutate(selected)
        try:
            call(selected)
        except BaseException as error:
            need(type(error) is ValueError and str(error).startswith("public collector SOURCE: "),
                 "intended strict complete-report binding refusal " + name)
            rows.append(dict(name=name, status="PASS", expected_acceptance=False,
                             complete_controlled_report_identity=identity(encode(selected)),
                             expected_error=error_record(error), original_report_modified=False))
        else:
            raise AssertionError("invalid complete SOURCE report accepted: " + name)
    need([row["name"] for row in rows] == list(REPORT_PLAN), "every report binding control executed")
    return rows


def selected_guard(raw):
    function = function_node(raw, "admit")
    selected = [node for node in ast.walk(function) if isinstance(node, ast.Expr)
                and isinstance(node.value, ast.Call) and isinstance(node.value.func, ast.Name)
                and node.value.func.id == "need" and len(node.value.args) == 2
                and isinstance(node.value.args[1], ast.Constant)
                and node.value.args[1].value == GUARD_MESSAGE]
    need(len(selected) == 1, "one complete original private-probe need-call AST")
    source = ast.get_source_segment(raw.decode("utf-8", "strict"), selected[0])
    need(type(source) is str and source.startswith("need("), "complete guard source segment")
    return selected[0], (source + "\n").encode("utf-8")


def original_guard_controls(old_raw, new_raw, common_raw, pins, contract):
    old_function, new_function = top_region(old_raw, "admit"), top_region(new_raw, "admit")
    old_literal = contract["old_literal"].encode("utf-8")
    new_literal = contract["new_literal"].encode("utf-8")
    need(old_function.count(old_literal) == 1 and new_function.count(new_literal) == 1
         and old_function.replace(old_literal, new_literal) == new_function,
         "the complete original admission function changes by exactly the stale numeric literal")
    old_regions = [item.group(1) for item in re.finditer(
        r"^(?:def|class) ([A-Za-z_][A-Za-z0-9_]*)[(:]", old_raw.decode(), re.M)]
    new_regions = [item.group(1) for item in re.finditer(
        r"^(?:def|class) ([A-Za-z_][A-Za-z0-9_]*)[(:]", new_raw.decode(), re.M)]
    need(old_regions == new_regions
         and all(top_region(old_raw, name) == top_region(new_raw, name)
                 for name in old_regions if name != "admit"),
         "all other complete original admission module declarations are byte-preserved")
    need(identity(old_function) == contract["complete_old_admit"]
         and identity(new_function) == contract["complete_new_admit"], "whole original and repaired admit bodies")
    old_fixed, new_fixed = json_constant(old_raw, "FIXED"), json_constant(new_raw, "FIXED")
    need(old_fixed == new_fixed and new_fixed["probe"]["external_calls"] == 31896,
         "the complete existing producer binding already requires31896")
    compiled = {}
    segments = {}
    guards = {}
    for role, raw in (("old", old_raw), ("new", new_raw)):
        node, segment = selected_guard(raw)
        need(identity(segment) == contract[role + "_guard"]
             and segment.decode("utf-8") == contract[role + "_guard_source"],
             "the complete caller-bound original guard source " + role)
        segments[role] = segment
        compiled[role] = compile(ast.Module(body=[copy.deepcopy(node)], type_ignores=[]),
                                 pins[role]["path"], "exec", dont_inherit=True, optimize=0)
        namespace = {}
        exec(compile(ast.Module(body=[function_node(raw, "need")], type_ignores=[]),
                     pins[role]["path"], "exec", dont_inherit=True, optimize=0), namespace)
        guards[role] = namespace["need"]
    need(segments["old"].count(b"== 31895") == 1
         and segments["old"].replace(b"== 31895", b"== 31896") == segments["new"],
         "the full compound Owner/ELF/stack/image predicate has one exact numeric correction")
    common_namespace = dict(hashlib=hashlib)
    exec(compile(ast.Module(body=[function_node(common_raw, "need"),
                                  function_node(common_raw, "identity")], type_ignores=[]),
                 pins["common"]["path"], "exec", dont_inherit=True, optimize=0), common_namespace)
    common = types.SimpleNamespace(identity=common_namespace["identity"])
    joint = b"explicit SOURCE-only original Owner guard fixture\n"
    def fresh():
        elf = dict(actual_relocation_count=1, explicit_SOURCE_fixture=True)
        budget = dict(maximum_path_bytes=8192, required_stack_bytes=12288,
                      reserved_helper_and_startup_bytes=4096)
        image = bytearray(24)
        image[:6] = b"\x7fELF\x02\x01"
        struct.pack_into("<H", image, 16, 2)
        return dict(C=common, joint=joint, probe_elf=elf, probe_budget=budget,
                    probe_image=bytes(image), relocations=31896, struct=struct,
                    private=dict(source=common.identity(joint), ELF=copy.deepcopy(elf),
                                 stack=copy.deepcopy(budget), actual_relocations=31896))
    def both_count(env, value):
        env["relocations"] = value
        env["private"]["actual_relocations"] = value
    def budget_field(env, name, value):
        env["probe_budget"][name] = value
        env["private"]["stack"][name] = value
    def image_size(env, size):
        env["probe_image"] = env["probe_image"] + b"\0" * (size - len(env["probe_image"]))
    def executable_type(env, value):
        changed = bytearray(env["probe_image"])
        struct.pack_into("<H", changed, 16, value)
        env["probe_image"] = bytes(changed)
    def inclusive_boundaries(env):
        budget_field(env, "maximum_path_bytes", 8384512)
        budget_field(env, "required_stack_bytes", 8388608)
        image_size(env, 16777216)
    mutations = [
        lambda env: None,
        lambda env: None,
        lambda env: both_count(env, 31895),
        lambda env: both_count(env, 31895),
        lambda env: env["private"].__setitem__("actual_relocations", 31895),
        lambda env: env.__setitem__("relocations", 31895),
        lambda env: both_count(env, 31897),
        lambda env: env["private"]["source"].__setitem__("sha256", "0" * 64),
        lambda env: env["private"]["ELF"].__setitem__("actual_relocation_count", 2),
        lambda env: env["private"]["stack"].__setitem__("maximum_path_bytes", 8193),
        lambda env: budget_field(env, "maximum_path_bytes", 8384513),
        lambda env: budget_field(env, "required_stack_bytes", 8388609),
        lambda env: budget_field(env, "reserved_helper_and_startup_bytes", 4095),
        lambda env: env.__setitem__("probe_image", b"BADBAD" + env["probe_image"][6:]),
        lambda env: executable_type(env, 3),
        lambda env: image_size(env, 16777217),
        inclusive_boundaries,
        lambda env: both_count(env, 32768),
    ]
    need(len(mutations) == len(GUARD_PLAN) == 18, "all18 explicit full-guard source fixture controls")
    rows = []
    for (name, role, accepted), mutate in zip(GUARD_PLAN, mutations):
        environment = fresh()
        mutate(environment)
        environment["need"] = guards[role]
        fixture = dict(joint=identity(environment["joint"]),
                       probe_image=identity(environment["probe_image"]),
                       probe_ELF=environment["probe_elf"], probe_stack=environment["probe_budget"],
                       private=environment["private"], recomputed_relocations=environment["relocations"])
        row = dict(name=name, guard=role, expected_acceptance=accepted, explicit_SOURCE_fixture=fixture,
                   actual_native=False, actual_Runtime=False, original_source_modified=False)
        try:
            exec(compiled[role], environment)
        except BaseException as error:
            need(not accepted and type(error) is ValueError
                 and str(error) == "F64 mean reduction-order union candidate admission: " + GUARD_MESSAGE,
                 "exact intended complete original private-probe predicate rejection " + name)
            row["expected_error"] = error_record(error)
        else:
            need(accepted, "invalid explicit private-probe source fixture accepted " + name)
        row["status"] = "PASS"
        rows.append(row)
    need(sum(row["expected_acceptance"] for row in rows) == 3
         and sum(not row["expected_acceptance"] for row in rows) == 15,
         "three controlled acceptances and15 intended complete-guard rejections")
    return dict(complete_old_admit=identity(old_function), complete_new_admit=identity(new_function),
                old_guard=identity(segments["old"]), new_guard=identity(segments["new"]),
                retained_other_complete_declarations=[name for name in old_regions if name != "admit"],
                identity_helper_origin=pins["common"], all_original_conjuncts_preserved=True,
                historical_31895_acceptance_is_only_old_SOURCE_fixture=True,
                preceding_native_audits_or_image_execution_performed=False,
                strict_limit_control_does_not_isolate_the_redundant_limit_conjunct=True,
                controls=rows)


def validate_supplemental_sources(source, source_path):
    rows = []
    for role, relative in (("complete_scalar_behavior_report", "scalar-behavior/source-report.json"),
                           ("complete_terminal_owner_provenance_report", "terminal-owner-provenance/source-report.json")):
        path = source_path.parent / relative
        raw, fact = whole(path, source[role]["complete_utf8_identity"], MAX_REPORT_BYTES)
        value = decode(raw)
        need(encode(value) == raw, "complete canonical original supplemental SOURCE report " + role)
        if role == "complete_scalar_behavior_report":
            need(value["schema"] == "heptatorch.public4019-reductions-union.scalar-behavior-source-controls.v1"
                 and value["status"] == "PASS_SOURCE_CONTROLS"
                 and len(value["checks"]) == len({row["name"] for row in value["checks"]}) == 75
                 and all(row["status"] == "PASS" for row in value["checks"])
                 and value["original_source_groups_retained"] == 46 and value["new_scalar_index_source_groups"] == 29
                 and value["CPython_source_compiled"] is True
                 and value["actual_selected_source_methods_executed"] is True
                 and value["original_runtime_helpers_preserved_verbatim"] is True
                 and value["final_Runtime_source_used"] is True
                 and value["call_recorder_is_explicit_fixture"] is True
                 and all(value[key] is False for key in ("Runtime_instantiated", "native_executed",
                         "Torch_executed", "HIA_compiler_executed", "numerical_tensor_math_performed")),
                 "whole original75 finite behavior source controls")
        else:
            need(value["schema"] ==
                    "heptatorch.float32-metadata-owner-preservation.terminal-provenance-source-controls.v1"
                 and value["status"] == "PASS_ACTUAL_TERMINAL_PROVENANCE_SOURCE_ONLY"
                 and value["control_count"] == len(value["controls"]) == 14
                 and value["positive_count"] == 2 and value["rejection_count"] == 12
                 and all(row["status"] == "PASS" for row in value["controls"])
                 and value["actual_CPython"] is True and value["explicit_source_dictionary_fixtures"] is True
                 and all(value[key] is False for key in ("actual_Runtime_constructed", "actual_Owner_constructed",
                         "actual_native", "actual_HIA_compiler", "actual_Torch",
                         "numerical_qualification_claimed", "original_Owner_predicates_modified")),
                 "whole original14 Owner provenance source controls")
        rows.append(dict(role=role, fact=fact, status=value["status"]))
    return rows


def replay_current_public_bindings(root, read, fixture, current):
    registry = {pin["path"]: pin for pin in fixture["files"]}
    def read_current(pin):
        checked_pin(pin)
        need(registry.get(pin["path"]) == pin, "every actual public verifier input is in the complete current registry")
        return read(pin)
    raw = read_current(current["verifier"])
    module = types.ModuleType("actual_complete_current_float32_public_binding_verifier")
    module.__file__ = str(root / current["verifier"]["path"])
    exec(compile(raw, module.__file__, "exec", dont_inherit=True, optimize=0), module.__dict__)
    component, unused_original_source_value, runtime = module.verify(fixture, read_current)
    need(type(component) is dict and component == decode(read_current(current["component"]))
         and type(runtime) is bytes and runtime == read_current(current["runtime"])
         and component["full_parent_routes"] is True
         and component["whole_parent_route_roles"] == list(CURRENT_PARENT_ROLES)
         and len(CURRENT_PARENT_ROLES) == 14
         and component["current_parent_fixture"] == fixture["current_parent_fixture"]
         and component["owner_source"] == fixture["owner_source"]
         and component["owner_component"] == fixture["owner_component"]
         and component["common_build_fixture"] == fixture["common_build_fixture"]
         and component["source_construction"] == fixture["source_construction"]
         and component["all63_predecessor_non_owner_units_unchanged"] is True
         and component["exact_float32_metadata_domain_successor_verified"] is True,
         "the actual complete public verifier replays all14 parent routes and the precise repaired Owner binding")
    need(read_current(current["verifier"]) == raw, "whole current public verifier retained after actual SOURCE replay")
    return dict(status="PASS_ACTUAL_COMPLETE_CURRENT_PUBLIC_BINDING_SOURCE_ONLY",
                complete_program=current["verifier"], complete_runtime_identity=identity(runtime),
                complete_component_identity=identity(encode(component)), complete_component=component,
                complete_parent_routes=list(CURRENT_PARENT_ROLES), complete_parent_route_count=14,
                actual_CPython=True, actual_native=False, Runtime_constructed=False,
                numerical_qualification_claimed=False)

def read_complete_ancestral_probe(root, scope, read, expected):
    need(type(expected) is dict and set(expected) == {"program", "input", "location_derivation",
         "report_relative", "source_relative"} and expected["report_relative"] ==
         "public-probe-ancestry-source/source-gate/source-gate-report.json"
         and expected["source_relative"] ==
         "public-probe-ancestry-source/controls/source-controls-report.json",
         "closed independent same-job ancestral30 report paths")
    program_raw, input_raw = read(expected["program"]), read(expected["input"])
    read(expected["location_derivation"])
    config = decode(input_raw)
    need(config["program"] == expected["program"]
         and config["controls"] == dict(guard=[list(row) for row in GUARD_PLAN],
                                       report=list(REPORT_PLAN), total=30, positive=4, rejection=26),
         "the original complete18 guard and12 report control plans")
    path = scope / expected["report_relative"]
    raw, fact = whole(path, limit=MAX_REPORT_BYTES)
    value = decode(raw)
    need(encode(value) == raw and value["schema"] == "heptatorch.f64-public-probe-relocations.source-gate.v1"
         and value["status"] == "PASS_EXACT_CURRENT_SOURCE_AND_PROBE_GUARD_ONLY"
         and value["actual_CPython"] is True and value["primary_present"] is False
         and all(value[key] is False for key in ("actual_native", "actual_HIA_compiler", "actual_Torch",
             "actual_Runtime", "actual_Owner", "numerical_qualification_claimed", "full_PyTorch_qualification"))
         and value["complete_retention_errors"] == value["complete_cleanup_errors"] == []
         and all(type(value[key]) is int for key in
                 ("source_control_count", "positive_control_count", "rejection_control_count"))
         and (value["source_control_count"], value["positive_control_count"],
              value["rejection_control_count"]) == (30, 4, 26),
         "complete actual successful original30 SOURCE without any native qualification")
    unused, input_fact = whole(root / expected["input"]["path"], expected["input"])
    need(value["input"] == input_fact,
         "actual ancestral gate consumed precisely its complete current physical input")
    need(value["current_fixture"] == config["current"]["fixture"]
         and value["complete_registry_count"] == 624
         and value["complete_compiled_source_count"] == 246
         and value["original_ordered_prefix_count"] == 619
         and value["complete_declared_pin_occurrences"] == 849
         and value["unchanged_current_producer"] == config["retained"]["producer"]
         and value["unchanged_current_core_qualifier"] == config["retained"]["core_qualifier"],
         "ancestral gate remains in the original846 fixture and D400 producer domain")
    old_fixture = decode(read(config["current"]["fixture"]))
    need(value["complete_registry_identity"] == identity(encode(old_fixture["files"])),
         "complete ancestral registry identity remains the original624 files")
    source_raw, source_fact = whole(scope / expected["source_relative"], limit=MAX_REPORT_BYTES)
    need(value["current_public_SOURCE_report"] == source_fact,
         "complete actual ancestral public SOURCE retained in its independent same-job path")
    old_source = decode(source_raw)
    need(encode(old_source) == source_raw
         and old_source["complete_fixture_identity"] == pin_identity(config["current"]["fixture"])
         and old_source["status"] == "PASS_SOURCE_IMPORT_CONTROLS_ONLY"
         and old_source["actual_CPython"] is True and old_source["primary_present"] is False,
         "whole same-job original public SOURCE body is separate from the current float32 body")
    guards = value["guard_controls"]
    for key in ("complete_old_admit", "complete_new_admit", "old_guard", "new_guard"):
        need(guards[key] == config["contract"][key], "whole unchanged ancestral admission or guard " + key)
    need(guards["identity_helper_origin"] == config["retained"]["identity_common"]
         and guards["all_original_conjuncts_preserved"] is True
         and guards["historical_31895_acceptance_is_only_old_SOURCE_fixture"] is True
         and guards["preceding_native_audits_or_image_execution_performed"] is False
         and guards["strict_limit_control_does_not_isolate_the_redundant_limit_conjunct"] is True,
         "all original guard scope and strict-boundary facts remain explicit")
    need(len(guards["controls"]) == 18
         and [(row["name"], row["guard"], row["expected_acceptance"]) for row in guards["controls"]]
             == list(GUARD_PLAN), "complete ordered original18 whole-guard controls")
    for row in guards["controls"]:
        need(row["status"] == "PASS"
             and all(row[key] is False for key in ("actual_native", "actual_Runtime", "original_source_modified")),
             "each original full-guard control completed SOURCE-only")
        if not row["expected_acceptance"]:
            error = row["expected_error"]
            need(error["type"] == "ValueError" and error["module"] == "builtins"
                 and error["message"] ==
                 "F64 mean reduction-order union candidate admission: " + GUARD_MESSAGE
                 and type(error["traceback"]) is str and error["traceback"],
                 "original intended full-guard refusal with complete retained traceback")
    controls = value["report_binding_controls"]
    need(len(controls) == 12 and [row["name"] for row in controls] == list(REPORT_PLAN)
         and [row["expected_acceptance"] for row in controls] == [True] + [False] * 11
         and all(row["status"] == "PASS" for row in controls),
         "all original complete public report binding controls")
    need(controls[0]["complete_source_report_identity"] == identity(source_raw),
         "original positive control used the complete original report bytes")
    for row in controls[1:]:
        error = row["expected_error"]
        need(row["original_report_modified"] is False and error["module"] == "builtins"
             and error["type"] == "ValueError" and error["message"].startswith("public collector SOURCE: ")
             and type(error["traceback"]) is str and error["traceback"],
             "all original intended report binding refusals remain complete")
    supplemental = []
    expected_paths = {
        "complete_scalar_behavior_report":
            scope / "public-probe-ancestry-source/controls/scalar-behavior/source-report.json",
        "complete_terminal_owner_provenance_report":
            scope / "public-probe-ancestry-source/controls/terminal-owner-provenance/source-report.json"}
    for row in value["whole_original_supplemental_SOURCE_reports"]:
        need(row["role"] in expected_paths and row["fact"]["path"] == str(expected_paths[row["role"]]),
             "only the two original independent supplemental SOURCE report paths")
        saved, observed = whole(expected_paths[row["role"]], row["fact"]["identity"], MAX_REPORT_BYTES)
        need(observed == row["fact"] and encode(decode(saved)) == saved,
             "complete actual original supplemental SOURCE still physically unchanged")
        supplemental.append(dict(role=row["role"], fact=observed, value=decode(saved)))
    need(len(supplemental) == 2 and len({row["role"] for row in supplemental}) == 2,
         "both complete distinct ancestral supplemental report bodies")
    return dict(original_gate=dict(fact=fact, value=value),
                original_source=dict(fact=source_fact, value=old_source),
                original_supplemental_sources=supplemental, exact_input=expected["input"],
                exact_program=expected["program"], actual_original_source_controls=30,
                positive_controls=4, rejection_controls=26,
                current_float32_SOURCE_or_native_qualification_transferred=False)

def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--repository", type=Path, required=True)
    parser.add_argument("--input", type=Path, required=True)
    parser.add_argument("--input-sha256", required=True)
    parser.add_argument("--source-report", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    need(__debug__ and sys.implementation.name == "cpython" and sys.version_info[:2] == (3, 12)
         and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
         and sys.flags.optimize == 0 and sys.platform == "linux" and os.uname().machine == "x86_64",
         "isolated unoptimized actual CPython3.12 Linux x86_64")
    root, input_path = args.repository.absolute(), args.input.absolute()
    source_path, output = args.source_report.absolute(), args.output.absolute()
    need(root.resolve(strict=True) == root and root == Path.cwd() and not root.is_symlink()
         and root.is_dir() and input_path == root / PREFIX / "public-source-gate-input.json",
         "one canonical repository cwd and exact new gate input path")
    runner_temp = Path(os.environ["RUNNER_TEMP"]).absolute()
    run_id, attempt = os.environ["GITHUB_RUN_ID"], os.environ["GITHUB_RUN_ATTEMPT"]
    need(runner_temp.resolve(strict=True) == runner_temp and not runner_temp.is_symlink()
         and re.fullmatch(r"[1-9][0-9]*", run_id) and re.fullmatch(r"[1-9][0-9]*", attempt),
         "canonical actual current GitHub runner scope")
    scope = runner_temp / ("hia-public4019-f64-metadata-owner-native-" + run_id + "-" + attempt)
    need(scope.resolve(strict=True) == scope and scope.is_dir() and not scope.is_symlink()
         and source_path == scope / REPORT_RELATIVE and output == scope / OUTPUT_RELATIVE
         and output.resolve() == output and not output.exists()
         and root not in output.parents and root not in source_path.parents,
         "fixed same-job complete public source report and fresh outside-checkout gate output")
    output.mkdir()
    report = dict(schema=REPORT_SCHEMA, status="ENTERED", actual_CPython=True,
                  actual_native=False, actual_HIA_compiler=False, actual_Torch=False,
                  actual_Runtime=False, actual_Owner=False, numerical_qualification_claimed=False,
                  full_PyTorch_qualification=False, complete_retention_errors=[], complete_cleanup_errors=[])
    primary, source_cache, source_pins = None, {}, {}
    def read(pin):
        checked_pin(pin)
        path = root / pin["path"]
        raw, fact = whole(path, pin)
        if pin["path"] in source_cache:
            need(source_pins[pin["path"]] == pin and source_cache[pin["path"]] == raw,
                 "one complete immutable source identity per physical path")
        source_cache[pin["path"]], source_pins[pin["path"]] = raw, pin
        return raw
    try:
        input_raw, input_fact = whole(input_path, limit=1048576)
        need(re.fullmatch(r"[0-9a-f]{64}", args.input_sha256)
             and identity(input_raw)["sha256"] == args.input_sha256, "whole caller-bound gate input")
        I = decode(input_raw)
        need(type(I) is dict and set(I) == {"schema", "program", "current", "original", "retained",
             "contract", "source_report", "controls", "scope", "ancestral_probe"} and I["schema"] == INPUT_SCHEMA,
             "closed current gate input schema")
        need(I["source_report"] == dict(schema=SOURCE_SCHEMA, relative_path=REPORT_RELATIVE,
                                        output_relative_path=OUTPUT_RELATIVE)
             and I["controls"] == dict(ancestral_guard=[list(row) for row in GUARD_PLAN],
                                       ancestral_report=list(REPORT_PLAN), current_report=list(REPORT_PLAN),
                                       ancestral_total=30, current_total=12, total=42, positive=5, rejection=37)
             and I["scope"] == dict(actual_native=False, native_activation=False,
                                     numerical_qualification_claimed=False, full_PyTorch_qualification=False),
             "fixed source-only reports, original30 plus current12 controls and HELD native scope")
        self_raw = read(I["program"])
        need(root / I["program"]["path"] == Path(__file__).absolute()
             and I["program"]["path"] == PREFIX + "public_source_gate.py", "complete executing gate program")
        report["input"] = input_fact
        for family in ("current", "original", "retained"):
            for pin in I[family].values():
                read(pin)
        for name in ("need", "identity", "physical", "whole", "decode", "encode", "write", "error_record"):
            need(top_region(self_raw, name) == top_region(read(I["retained"]["custody_source"]), name),
                 "whole original canonical custody definition preserved " + name)
        for name in ("pin_identity", "declared_pins", "method_source", "loader_proof"):
            need(top_region(self_raw, name) == top_region(read(I["retained"]["source_controls"]), name),
                 "whole original public SOURCE helper preserved " + name)
        fixture_raw = read(I["current"]["fixture"])
        fixture = decode(fixture_raw)
        old_fixture = decode(read(I["original"]["fixture"]))
        need(type(fixture) is dict and len(fixture["files"]) == 656
             and len(old_fixture["files"]) == 624 and fixture["files"][:624] == old_fixture["files"]
             and fixture["current_parent_fixture"] == I["original"]["fixture"],
             "entire original624 ordered registry and32 precisely bound current source inputs")
        need(fixture["programs"]["package_verifier"] == I["current"]["verifier"]
             and fixture["programs"]["qualifier"] == I["current"]["qualifier"]
             and fixture["programs"]["runtime_candidate"] == I["current"]["runtime"]
             and fixture["programs"]["stage_package"] == I["current"]["stage"]
             and fixture["runtime_loading_component"] == fixture["component"] == I["current"]["component"],
             "all current SOURCE consumer, qualifier, loader and stage bindings")
        declared = list(declared_pins(fixture))
        registry = {pin["path"]: pin for pin in fixture["files"]}
        need(len(declared) == 893 and len(registry) == 656
             and all(registry[pin["path"]] == pin for unused, pin in declared),
             "all893 complete fixture pin occurrences close over656 exact physical files")
        python_count = 0
        for pin in fixture["files"]:
            raw = read(pin)
            if pin["path"].endswith(".py"):
                compile(raw, str(root / pin["path"]), "exec", dont_inherit=True, optimize=0)
                python_count += 1
        need(python_count == 260, "all260 complete current Python files actually compile")
        old_raw, new_raw = read(I["original"]["qualifier"]), read(I["current"]["qualifier"])
        producer_raw = read(I["retained"]["producer"])
        unused, previous_guard = selected_guard(old_raw)
        unused, new_guard = selected_guard(new_raw)
        need(previous_guard == new_guard == I["contract"]["new_guard_source"].encode("utf-8")
             and identity(new_guard) == I["contract"]["new_guard"]
             and b"C.need(relocations == 31896 < 32768" in producer_raw
             and I["retained"]["build_fixture"] == fixture["build_fixture"] == fixture["common_build_fixture"],
             "complete unchanged31896 probe guard and exact current repaired Owner build fixture")
        report["complete_current_public_binding_SOURCE"] = replay_current_public_bindings(root, read, fixture, I["current"])
        report["complete_original_probe_SOURCE"] = read_complete_ancestral_probe(root, scope, read, I["ancestral_probe"])
        source_raw, source_fact = whole(source_path, limit=MAX_REPORT_BYTES)
        source = decode(source_raw)
        need(encode(source) == source_raw, "whole canonical current public SOURCE report")
        runtime_raw = read(I["current"]["runtime"])
        specifications = public_source_specs(read(I["retained"]["source_controls"])) + (
            loader_proof(read(fixture["parents"]["reductions_union"]["runtime"]), runtime_raw,
                         fixture["source_control_contract"]["loader_literal_edits"]),
            decode(read(I["current"]["component"]))["integer_axis_actual_source_report"])
        report["current_public_SOURCE_report"] = source_fact
        report["report_binding_controls"] = current_report_controls(
            source, fixture, I["current"]["fixture"], runtime_raw, new_raw, specifications, I["original"])
        report["whole_original_supplemental_SOURCE_reports"] = validate_supplemental_sources(source, source_path)
        report["complete_current_probe_guard"] = dict(identity=identity(new_guard),
            source=new_guard.decode("utf-8"), previous_public_qualifier=I["original"]["qualifier"],
            current_public_qualifier=I["current"]["qualifier"], unchanged_guard_body=True,
            entire_current_admit_claimed_single_literal_change=False)
        report["current_report_binding_control_count"] = 12
        report["ancestral_probe_source_control_count"] = 30
        report["current_fixture"] = I["current"]["fixture"]
        report["complete_registry_identity"] = identity(encode(fixture["files"]))
        report["complete_registry_count"] = 656
        report["complete_compiled_source_count"] = python_count
        report["original_ordered_prefix_count"] = 624
        report["complete_declared_pin_occurrences"] = 893
        report["current_bound_producer"] = I["retained"]["producer"]
        report["unchanged_ancestral_public_probe_qualifier"] = I["original"]["qualifier"]
        report["source_control_count"] = 42
        report["positive_control_count"] = 5
        report["rejection_control_count"] = 37
        report["full_original_public_SOURCE_controls_retained"] = dict(
            original_rejections=15, current_F64_rejections=2, rejections=17, package_imports=5, class_source_checks=44,
            scalar_behavior=75, terminal_provenance=14)
        report["status"] = "PASS_CURRENT_FLOAT32_PUBLIC_SOURCE_WITH_COMPLETE_ANCESTRAL_PROBE_CONTROLS_ONLY"
    except BaseException as error:
        primary = error
        report["status"] = "FAIL_CURRENT_FLOAT32_PUBLIC_SOURCE_WITH_COMPLETE_ANCESTRAL_PROBE_CONTROLS_ONLY"
        report["complete_primary"] = error_record(error)
    finally:
        for path, raw in source_cache.items():
            try:
                after, unused = whole(root / path, source_pins[path])
                need(after == raw, "whole original source retained after all controls " + path)
            except BaseException as error:
                report["complete_retention_errors"].append(error_record(error))
        try:
            if "input_raw" in locals():
                need(whole(input_path, identity(input_raw))[0] == input_raw, "whole gate input unchanged")
            if "source_raw" in locals():
                need(whole(source_path, identity(source_raw), MAX_REPORT_BYTES)[0] == source_raw,
                     "whole original current public SOURCE report unchanged")
            if "complete_original_probe_SOURCE" in report:
                ancestor = report["complete_original_probe_SOURCE"]
                rows = [ancestor["original_gate"], ancestor["original_source"]] + ancestor["original_supplemental_sources"]
                for row in rows:
                    saved, fact = whole(Path(row["fact"]["path"]), row["fact"]["identity"], MAX_REPORT_BYTES)
                    need(fact == row["fact"] and saved == encode(row["value"]),
                         "complete original ancestral output unchanged after all current SOURCE controls")
            need(not any(name in ("heptatorch", "heptatorch_optimizer") or name.startswith("heptatorch.")
                         for name in sys.modules), "no Runtime or candidate package instantiated by the gate")
        except BaseException as error:
            report["complete_cleanup_errors"].append(error_record(error))
        if report["complete_retention_errors"] or report["complete_cleanup_errors"]:
            report["status"] = "FAIL_CURRENT_FLOAT32_PUBLIC_SOURCE_WITH_COMPLETE_ANCESTRAL_PROBE_CONTROLS_ONLY"
        report["primary_present"] = primary is not None
        report["complete_gate_source_inputs_read"] = len(source_cache)
        report["complete_gate_source_bytes_read"] = sum(len(raw) for raw in source_cache.values())
        need(len(encode(report)) <= MAX_REPORT_BYTES, "complete gate report within fixed16MiB local bound")
        write(output / "source-gate-report.json", report)
        print(json.dumps(dict(schema=REPORT_SCHEMA, status=report["status"],
                              report=str(output / "source-gate-report.json"),
                              actual_native=False), sort_keys=True), flush=True)
    if primary is not None:
        raise primary
    need(report["status"] == "PASS_CURRENT_FLOAT32_PUBLIC_SOURCE_WITH_COMPLETE_ANCESTRAL_PROBE_CONTROLS_ONLY",
         "all strict SOURCE bindings, controls, readback and cleanup completed")


if __name__ == "__main__":
    main()
