#!/usr/bin/env python3
"""Actual complete public package imports for the exact 4019 Owner successor."""
import argparse
import ast
import copy
import hashlib
import importlib.util
import inspect
import json
from pathlib import Path
import sys
import traceback

ORIGINAL_DRIVER = dict(blob_sha="4e80e6d6b46d37197bbe731c7eb98d917fbfb512", bytes=95758,
                       sha256="0d733e6c605bcd63fdb7646df0ec707567ad65e875043f89357400879a99b05c")
ORIGINAL_HELPER = dict(blob_sha="840b9d7d3821a8e78a546831aff8db481acbcd41", bytes=12901,
                       sha256="e7fb10f84f8cde986a677092aa9e0a0d80bedb5ce04edb50d2994b17c325c4ca")
PUBLIC11_RUNTIME = dict(blob_sha="21ca08179396e0a2174fdbde206d47730a1606c3", bytes=126140,
                        sha256="ba152853dc528804760abd287b4ece070a0e5ab201994f9034d5b91a52c79bc5")
INTERFACES = {
    "dim": "(self)", "ndimension": "(self)", "ndim": "(self)",
    "element_size": "(self)", "itemsize": "(self)", "nbytes": "(self)",
    "storage_offset": "(self)", "transpose": "(self, dim0, dim1)",
    "swapaxes": "(self, axis0, axis1)", "swapdims": "(self, dim0, dim1)", "t": "(self)"}
PROPERTIES = {"ndim", "itemsize", "nbytes"}


def need(value, message):
    if not value:
        raise ValueError("public union source controls: " + message)


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest(),
                blob_sha=hashlib.sha1(b"blob " + str(len(raw)).encode("ascii") + b"\0" + raw).hexdigest())


def encode(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode("utf-8")


def error_record(error):
    return dict(module=type(error).__module__, type=type(error).__qualname__, message=str(error),
                traceback="".join(traceback.format_exception(error)), notes=list(getattr(error, "__notes__", ())))


def pin_identity(pin):
    return {key: pin[key] for key in ("bytes", "sha256", "blob_sha")}


def fixture_value(raw, expected):
    need(hashlib.sha256(raw).hexdigest() == expected, "complete caller-bound fixture")
    value = json.loads(raw)
    need(type(value) is dict, "fixture object")
    return value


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


def actual_interface_controls(tensors, package, parent_raw, candidate_raw):
    need(package.Tensor is tensors.Tensor and package.Runtime is tensors.Runtime,
         "real package objects bind the actual copied runtime")
    rows = []
    for name, signature in INTERFACES.items():
        descriptor = inspect.getattr_static(tensors.Tensor, name)
        if name in PROPERTIES:
            need(type(descriptor) is property and descriptor.fset is None and descriptor.fdel is None,
                 "original property descriptor " + name)
            function = descriptor.fget
        else:
            need(inspect.isfunction(descriptor), "original method descriptor " + name)
            function = descriptor
        expected, unused = method_source(parent_raw, "Tensor", name)
        candidate, unused = method_source(candidate_raw, "Tensor", name)
        need(candidate == expected, "whole original public11 method source retained " + name)
        need(function.__module__ == "heptatorch.tensors"
             and function.__qualname__ == "Tensor." + name
             and function.__globals__ is tensors.__dict__
             and Path(function.__code__.co_filename) == Path(tensors.__file__)
             and str(inspect.signature(function)) == signature
             and inspect.getsource(function) == candidate,
             "actual class, function, signature and physical source " + name)
        rows.append(dict(name=name, status="PASS_ACTUAL_CLASS_SOURCE_ONLY",
                         property_descriptor=name in PROPERTIES, signature=signature,
                         complete_method_utf8_identity=identity(candidate.encode("utf-8")),
                         Tensor_or_Runtime_instance_created=False))
    return rows



def actual_reduction_interfaces(tensors, package, parents, candidate_raw):
    need(package.Tensor is tensors.Tensor and package.Runtime is tensors.Runtime
         and package.mean is tensors.mean, "all actual public entry objects share one Runtime module")
    specifications = [
        ("Tensor", "sum", "(self, dim=None, keepdim=False)", "f32_mean100"),
        ("Tensor", "mean", "(self, dim=None, keepdim=False)", "public4019"),
        ("Tensor", "argmin", "(self, dim=None, keepdim=False)", "arg164"),
        ("Tensor", "argmax", "(self, dim=None, keepdim=False)", "arg164"),
        ("Runtime", "_sum", "(self, value, dim=None, keepdim=False)", "f32_mean100"),
        ("Runtime", "_mean", "(self, value, dim=None, keepdim=False)", "public4019"),
        ("Runtime", "_mean_dimensions", "(self, value, dimensions, keepdim)", "integer_axis"),
        ("Runtime", "_mean_f64_global_locked", "(self, value, before)", "public4019"),
        ("Runtime", "_arg_reduce", "(self, value, action, dim=None, keepdim=False)", "scalar_index"),
        ("Tensor", "__index__", "(self)", "scalar_index"),
        ("Runtime", "_index", "(self, value, *, dimension=False)", "scalar_index"),
    ]
    rows = []
    for class_name, name, signature, family in specifications:
        klass = getattr(tensors, class_name)
        function = inspect.getattr_static(klass, name)
        expected, unused = method_source(parents[family], class_name, name)
        candidate, unused = method_source(candidate_raw, class_name, name)
        need(inspect.isfunction(function) and expected == candidate
             and function.__module__ == "heptatorch.tensors"
             and function.__qualname__ == class_name + "." + name
             and function.__globals__ is tensors.__dict__
             and Path(function.__code__.co_filename) == Path(tensors.__file__)
             and str(inspect.signature(function)) == signature
             and inspect.getsource(function) == candidate,
             "real composed function, signature and exact parent source " + class_name + "." + name)
        rows.append(dict(name=class_name + "." + name, parent=family, signature=signature,
                         status="PASS_ACTUAL_CLASS_SOURCE_ONLY",
                         complete_method_utf8_identity=identity(candidate.encode()),
                         Tensor_or_Runtime_instance_created=False))
    need(inspect.isfunction(vars(tensors.Tensor)["__index__"]),
         "the complete scalar integer protocol is present on the actual imported Tensor class")
    return rows


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--repository", type=Path, required=True)
    parser.add_argument("--fixture", type=Path, required=True)
    parser.add_argument("--fixture-sha256", required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    need(__debug__ and sys.implementation.name == "cpython" and sys.version_info[:2] == (3, 12)
         and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "isolated unoptimized actual CPython3.12")
    root, output, fixture_path = args.repository.absolute(), args.output.absolute(), args.fixture.absolute()
    need(root.resolve(strict=True) == root and fixture_path.resolve(strict=True) == fixture_path
         and output.resolve() == output and not output.exists(), "canonical complete sources and fresh output")
    fixture_path.relative_to(root)
    output.mkdir(parents=True)
    report = dict(schema="heptatorch.float32-metadata-owner-preservation.public-source-controls.v1", status="ENTERED",
                  actual_CPython=True, actual_native=False, actual_Torch=False, actual_HIA_compiler=False,
                  Runtime_instantiated=False, Tensor_operations_executed=False,
                  original_comparator_executed=False, numerical_qualification_claimed=False,
                  manual_package_exports_assigned=False, complete_source_inputs={},
                  complete_compiled_inputs=[], complete_imported_helper_modules=[],
                  complete_negative_controls=[], actual_public11_import_controls=[],
                  actual_reduction_import_controls=[], controlled_source_mutations=[],
                  complete_retention_errors=[], complete_cleanup_errors=[])
    source_raw, owned_modules = {}, {}
    driver, primary = None, None

    def read(pin):
        relative = Path(pin["path"])
        need(not relative.is_absolute() and ".." not in relative.parts, "repository-relative fixed input")
        path = root / relative
        need(path.resolve(strict=True) == path and path.is_file() and not path.is_symlink(), "canonical fixed input")
        raw = path.read_bytes()
        need(identity(raw) == pin_identity(pin) and path.read_bytes() == raw, "whole stable source " + pin["path"])
        prior = report["complete_source_inputs"].get(pin["path"])
        need(prior is None or prior == pin_identity(pin), "one complete identity for each physical input path")
        report["complete_source_inputs"][pin["path"]] = pin_identity(pin)
        source_raw[pin["path"]] = raw
        return raw

    def module(pin, role):
        body = read(pin)
        name = "hepta_public_union_source_" + role
        need(name not in sys.modules, "fresh actual helper module name")
        path = root / pin["path"]
        spec = importlib.util.spec_from_file_location(name, path)
        need(spec is not None and spec.loader is not None, "actual helper source spec")
        value = importlib.util.module_from_spec(spec)
        sys.modules[name] = value
        owned_modules[name] = value
        spec.loader.exec_module(value)
        need(path.read_bytes() == body, "whole imported helper source unchanged")
        report["complete_imported_helper_modules"].append(dict(role=role, source=pin, name=name))
        return value

    def rejected(name, operation, wanted=ValueError):
        try:
            operation()
        except BaseException as error:
            need(type(error) is wanted, "exact controlled rejection for " + name)
            report["complete_negative_controls"].append(
                dict(name=name, status="REJECTED", expected_error=error_record(error), actual_native=False))
        else:
            raise AssertionError("controlled invalid source accepted: " + name)

    try:
        fixture_raw = fixture_path.read_bytes()
        I = fixture_value(fixture_raw, args.fixture_sha256)
        report["complete_fixture_identity"] = identity(fixture_raw)
        need(pin_identity(I["programs"]["original_mean_driver"]) == ORIGINAL_DRIVER
             and pin_identity(I["programs"]["original_mean_source_controls"]) == ORIGINAL_HELPER
             and pin_identity(I["parents"]["public11"]["runtime"]) == PUBLIC11_RUNTIME,
             "unchanged complete original public import controls and public11 parent")
        need(root / I["programs"]["source_controls"]["path"] == Path(__file__).absolute()
             and read(I["programs"]["source_controls"]) == Path(__file__).read_bytes(),
             "whole executing new source control program")
        declared = list(declared_pins(I))
        for trail, pin in declared:
            body = read(pin)
            if pin["path"].endswith(".py") and not any(
                    row["source"]["path"] == pin["path"] for row in report["complete_compiled_inputs"]):
                compile(body, str(root / pin["path"]), "exec", dont_inherit=True, optimize=0)
                report["complete_compiled_inputs"].append(dict(source=pin, status="PASS"))
        report["declared_pin_occurrences"] = len(declared)
        report["complete_unique_input_paths"] = len(report["complete_source_inputs"])
        need(all(pin["path"].endswith(".py") for pin in I["programs"].values()), "every declared program is Python")
        driver = module(I["programs"]["original_mean_driver"], "original_mean_driver")
        modules = {"original_mean_driver": driver}
        for role, pin in I["programs"].items():
            if role in ("runtime_candidate", "initializer", "source_controls", "original_mean_driver"):
                continue
            modules[role] = module(pin, role)
        base = driver.module(root, I["original_roles"]["physical_common"], "public_union_original_physical_common")
        helper = modules["original_mean_source_controls"]
        verifier = modules["package_verifier"]
        binder, extension = modules["bind_public_package"], modules["public_api_extension"]
        need(callable(helper.run) and callable(verifier.verify)
             and callable(binder.execute_public_initializer) and extension.CALL_FORMS == ("tensor", "functional"),
             "complete actual source helper and public binder interfaces")
        component, original_raw, candidate_raw = verifier.verify(I, read)
        need(candidate_raw == read(I["programs"]["runtime_candidate"]),
             "whole verified union runtime returned by the new verifier")
        parent11 = read(I["parents"]["public11"]["runtime"])
        need(I["source_control_contract"]["loader_parent"] == "reductions_union",
             "the complete current one-profile loader is the sole final loading parent")
        parent_union = read(I["parents"]["reductions_union"]["runtime"])
        report["complete_runtime_loading_component"] = I["runtime_loading_component"]
        report["complete_integer_axis_SOURCE45_ancestor"] = component["integer_axis_actual_source_report"]
        report["integer_axis_ancestor_qualification_scope"] = dict(
            complete_historical_SOURCE_report_whole_read=True,
            historical_source_groups=45,
            historical_groups_reexecuted_by_this_program=False,
            final_mean_dimensions_whole_body_equal_to_actual_SOURCE45_candidate=True,
            final_actual_package_class_source_checked=True,
            original_current_F64_dispatch_and_locked_methods_preserved=True,
            historical_322_comparisons_transferred=False,
            current_native_qualification=False)
        report["native_union_loader_literal_proof"] = loader_proof(
            parent_union, candidate_raw, I["source_control_contract"]["loader_literal_edits"])
        changed_parent = copy.deepcopy(I)
        changed_parent["parents"]["mean"]["runtime"]["sha256"] = "0" * 64
        rejected("changed-complete-mean-parent-identity", lambda: verifier.verify(changed_parent, read))
        changed_pin = dict(I["programs"]["qualifier"], sha256="0" * 64)
        rejected("changed-complete-qualifier-input-identity", lambda: read(changed_pin))
        rejected("changed-caller-fixture-identity", lambda: fixture_value(fixture_raw, "0" * 64))
        qualifier = read(I["programs"]["qualifier"])
        malformed = qualifier + b'\nraise ValueError("controlled unterminated qualifier string\n'
        rejected("malformed-complete-qualifier-string",
                 lambda: compile(malformed, "controlled-malformed-qualifier.py", "exec", dont_inherit=True, optimize=0),
                 SyntaxError)
        report["malformed_qualifier_control"] = dict(original=I["programs"]["qualifier"],
                                                    complete_controlled_source_identity=identity(malformed),
                                                    original_source_modified=False)


        stage = modules["stage_package"]
        staged_pin, staged_raw, staged_I = stage.source_inputs(root, I)
        need(staged_raw == fixture_raw and staged_I == I
             and staged_pin["path"] == I["programs"]["package_verifier"]["path"].rsplit("/", 1)[0] + "/fixture-input.json"
             and identity(staged_raw) == pin_identity(staged_pin),
             "actual staging helper opens the same new canonical SOURCE fixture")
        report["actual_staging_source_path_read"] = dict(source=staged_pin, status="PASS",
                                                        Runtime_instantiated=False)
        wrong_staging = copy.deepcopy(I)
        wrong_staging["candidate"]["sha256"] = "0" * 64
        rejected("staging-helper-rejects-a-different-source-fixture", lambda: stage.source_inputs(root, wrong_staging))
        wrong_profile = copy.deepcopy(I)
        wrong_profile["profile_contract"]["filename"] = "profiles/training-runtime.json"
        rejected("old-profile-fallback-cannot-be-selected", lambda: verifier.verify(wrong_profile, read))

        def mutated_component(name, change):
            selected = copy.deepcopy(I)
            value = json.loads(read(I["runtime_loading_component"]))
            change(value)
            changed_raw = encode(value)
            selected_pin = dict(I["runtime_loading_component"], **identity(changed_raw))
            selected["component"] = selected_pin
            selected["runtime_loading_component"] = selected_pin
            saved = output / (name + ".controlled-component.json")
            with saved.open("xb") as stream:
                stream.write(changed_raw)
            need(saved.read_bytes() == changed_raw, "whole controlled source mutation retained")
            def controlled_read(pin):
                if pin["path"] == selected_pin["path"]:
                    need(pin == selected_pin, "one exact controlled component identity")
                    return changed_raw
                return read(pin)
            rejected(name, lambda: verifier.verify(selected, controlled_read))
            report["controlled_source_mutations"].append(
                dict(name=name, complete_source_identity=identity(changed_raw),
                     retained_path=str(saved), original_file_modified=False,
                     native_object_or_operation_simulated=False))

        mutated_component("shifted-original-arg-insertion-offset",
                          lambda value: value["arg_insertions"][0].__setitem__(
                              "offset_in_current_before_bytes",
                              value["arg_insertions"][0]["offset_in_current_before_bytes"] + 1))
        mutated_component("missing-complete-original-arg-block",
                          lambda value: value["arg_insertions"][1].__setitem__(
                              "after", value["arg_insertions"][1]["after"][:-1]))
        mutated_component("required-exact-integer-parser-fix-cannot-be-omitted",
                          lambda value: value.__setitem__("later_bool_parser_fix_included", False))
        mutated_component("shifted-exact-integer-parser-offset",
                          lambda value: value["integer_parser_edits"][0].__setitem__(
                              "offset_in_current_before_bytes",
                              value["integer_parser_edits"][0]["offset_in_current_before_bytes"] + 1))

        old_build = copy.deepcopy(I)
        old_build["build_fixture"] = I["parents"]["export_closed_native_union"]["build_fixture"]
        old_build["common_build_fixture"] = old_build["build_fixture"]
        rejected("previous-Owner-build-cannot-be-selected", lambda: verifier.verify(old_build, read))
        wrong_owner = copy.deepcopy(I)
        wrong_owner["owner_component"] = I["candidate_component"]
        rejected("core-component-cannot-substitute-Owner-component", lambda: verifier.verify(wrong_owner, read))
        mutated_component("unchanged-Owner-claim-cannot-be-restored",
                          lambda value: value.__setitem__("original_Owner_Session_EventJournal_unchanged", True))

        c7_build = copy.deepcopy(I)
        c7_build["build_fixture"] = I["parents"]["scalar_owner_canonical"]["build_fixture"]
        c7_build["common_build_fixture"] = c7_build["build_fixture"]
        rejected("immediate-c7-Owner-build-cannot-be-selected",
                 lambda: verifier.verify(c7_build, read))
        c7_owner = copy.deepcopy(I)
        c7_owner["owner_source"] = I["parents"]["scalar_owner_canonical"]["owner_source"]
        rejected("immediate-c7-Owner-source-cannot-be-selected",
                 lambda: verifier.verify(c7_owner, read))

        f64_build = copy.deepcopy(I)
        f64_build["build_fixture"] = I["parents"]["f64_metadata_owner_canonical"]["build_fixture"]
        f64_build["common_build_fixture"] = f64_build["build_fixture"]
        rejected("immediate-F64-Owner-build-cannot-be-selected", lambda: verifier.verify(f64_build, read))
        f64_owner = copy.deepcopy(I)
        f64_owner["owner_source"] = I["parents"]["f64_metadata_owner_canonical"]["owner_source"]
        rejected("immediate-F64-Owner-source-cannot-be-selected", lambda: verifier.verify(f64_owner, read))

        def verify_callback(selected_root, selected):
            need(selected_root == root, "unchanged actual import root")
            return verifier.verify(selected, read)

        def execute_callback(selected_base, selected_root, selected, tensors, registered, selected_binder, binding):
            package = driver.execute_public_package(
                selected_base, selected_root, selected, tensors, registered, selected_binder, binding)
            rows = actual_interface_controls(tensors, package, parent11, candidate_raw)
            reduction_rows = actual_reduction_interfaces(
                tensors, package,
                {name: read(I["parents"][name]["runtime"])
                 for name in ("public4019", "f32_mean100", "arg164", "scalar_index", "integer_axis")},
                candidate_raw)
            report["actual_reduction_import_controls"].append(
                dict(actual_import_ordinal=len(report["actual_reduction_import_controls"]),
                     complete_controls=reduction_rows, actual_CPython=True, actual_native=False))
            report["actual_public11_import_controls"].append(
                dict(actual_import_ordinal=len(report["actual_public11_import_controls"]),
                     complete_controls=rows, actual_CPython=True, actual_native=False))
            return package

        five = helper.run(base, root, I, output / "original-five",
                          driver.import_candidate_modules, driver.remove_candidate_modules,
                          binder, extension, verify_callback, execute_callback)
        report["complete_original_five_control_report"] = five
        need(five["status"] == "PASS_ACTUAL_CPYTHON_PUBLIC_IMPORT_INTERFACES"
             and len(five["controlled_cases"]) == 5
             and all(row["status"] == "PASS" for row in five["controlled_cases"])
             and len(report["actual_public11_import_controls"]) == 2
             and all(len(row["complete_controls"]) == 11 for row in report["actual_public11_import_controls"])
             and len(report["actual_reduction_import_controls"]) == 2
             and all(len(row["complete_controls"]) == 11 for row in report["actual_reduction_import_controls"])
             and len(report["complete_negative_controls"]) == 17
             and len(report["controlled_source_mutations"]) == 5,
             "all five unchanged complete import controls and both complete actual public11 class checks")
        terminal_report, terminal_fact = modules["owner_terminal_provenance"].run_controls(
            base, output / "terminal-owner-provenance")
        terminal_path = output / "terminal-owner-provenance" / "source-report.json"
        terminal_raw, terminal_again = base.whole(terminal_path)
        need(terminal_again == terminal_fact and terminal_raw == base.encode(terminal_report)
             and base.encode(base.decode(terminal_raw)) == terminal_raw
             and terminal_report["schema"] == "heptatorch.float32-metadata-owner-preservation.terminal-provenance-source-controls.v1"
             and terminal_report["status"] == "PASS_ACTUAL_TERMINAL_PROVENANCE_SOURCE_ONLY"
             and terminal_report["control_count"] == 14
             and terminal_report["positive_count"] == 2 and terminal_report["rejection_count"] == 12
             and all(row["status"] == "PASS" for row in terminal_report["controls"])
             and terminal_report["actual_CPython"] is True
             and terminal_report["explicit_source_dictionary_fixtures"] is True
             and all(terminal_report[key] is False for key in
                     ("actual_Runtime_constructed", "actual_Owner_constructed", "actual_native",
                      "actual_HIA_compiler", "actual_Torch", "numerical_qualification_claimed",
                      "original_Owner_predicates_modified")),
             "all14 actual source provenance controls with whole retained report; no Owner/native execution")
        report["complete_terminal_owner_provenance_report"] = dict(
            fact=terminal_fact, complete_utf8_identity=identity(terminal_raw),
            program=I["programs"]["owner_terminal_provenance"], control_count=14,
            positive_count=2, rejection_count=12, actual_native=False, actual_Torch=False)
        report["terminal_owner_provenance_source_controls"] = 14
        api_source = modules["scalar_index_api"].source_check(read, I["programs"]["scalar_index_api"])
        need(api_source["status"] == "PASS_COMPLETE_SOURCE_ROUTE_ONLY"
             and api_source["full_adapter_forward_inverse"] is True
             and api_source["paired_cases"] == 29
             and api_source["native_controls"] == 3
             and api_source["native_empty_proofs"] == 4
             and api_source["original_164_adapter_changed"] is False
             and api_source["actual_native"] is False and api_source["actual_Torch"] is False
             and api_source["numerical_qualification_claimed"] is False,
             "the actual supplementary API integration remains a pending finite source route")
        report["complete_scalar_API_source_route"] = api_source
        behavior_path = output / "scalar-behavior" / "source-report.json"
        try:
            behavior = modules["scalar_behavior_controls"].run(I, read, behavior_path.parent)
        except BaseException as error:
            try:
                if behavior_path.is_file():
                    failed_raw, failed_fact = base.whole(behavior_path)
                    report["complete_scalar_behavior_report"] = dict(
                        fact=failed_fact, complete_utf8_identity=identity(failed_raw),
                        status="RETAINED_COMPLETE_FAILED_SOURCE_REPORT")
            except BaseException as retention:
                error.add_note("complete scalar behavior report readback also failed: " + repr(retention))
            raise
        behavior_raw, behavior_fact = base.whole(behavior_path)
        need(behavior_raw == base.encode(behavior)
             and base.encode(base.decode(behavior_raw)) == behavior_raw
             and base.whole(behavior_path, behavior_fact["identity"])[1] == behavior_fact,
             "complete unchanged scalar behavior report bytes and original physical fact")
        checks = behavior["checks"]
        need(behavior["schema"] ==
             "heptatorch.public4019-reductions-union.scalar-behavior-source-controls.v1"
             and behavior["status"] == "PASS_SOURCE_CONTROLS"
             and len(checks) == len({row["name"] for row in checks}) == 75
             and all(row["status"] == "PASS" for row in checks)
             and behavior["original_source_groups_retained"] == 46
             and behavior["new_scalar_index_source_groups"] == 29
             and behavior["CPython_source_compiled"] is True
             and behavior["actual_selected_source_methods_executed"] is True
             and behavior["original_runtime_helpers_preserved_verbatim"] is True
             and behavior["final_Runtime_source_used"] is True
             and behavior["call_recorder_is_explicit_fixture"] is True
             and all(behavior[key] is False for key in
                     ("Runtime_instantiated", "native_executed", "Torch_executed",
                      "HIA_compiler_executed", "numerical_tensor_math_performed")),
             "all75 finite actual source-method controls, without native or numerical qualification")
        report["complete_scalar_behavior_report"] = dict(
            fact=behavior_fact, complete_utf8_identity=identity(behavior_raw),
            schema=behavior["schema"], status=behavior["status"], control_count=75,
            original_source_groups_retained=46, new_scalar_index_source_groups=29,
            final_Runtime_source_used=True, actual_native=False, actual_Torch=False,
            numerical_qualification_claimed=False)
        report["scalar_behavior_source_controls"] = 75
        report["original_scalar_behavior_groups"] = 46
        report["additional_scalar_behavior_groups"] = 29
        report["controlled_source_methods_executed"] = True
        report["source_method_replies_are_explicit_fixtures"] = True
        need(set(source_raw) == {pin["path"] for unused, pin in declared},
             "every actual source read belongs to the complete declared physical inventory")
        report["complete_unique_input_paths"] = len(source_raw)
        report["source_rejection_control_count"] = 17
        report["original_full_package_import_controls"] = 5
        report["actual_class_source_checks"] = 44
        report["all_programs_fully_compiled"] = True
        report["status"] = "PASS_SOURCE_IMPORT_CONTROLS_ONLY"
    except BaseException as error:
        primary = error
        report["status"] = "FAIL_SOURCE_IMPORT_CONTROLS_ONLY"
        report["complete_primary"] = error_record(error)
    finally:
        for name, value in reversed(list(owned_modules.items())):
            try:
                need(sys.modules.get(name) is value, "actual helper module unchanged until cleanup")
                del sys.modules[name]
            except BaseException as error:
                report["complete_cleanup_errors"].append(error_record(error))
        for path, raw in source_raw.items():
            try:
                need((root / path).read_bytes() == raw, "whole source retained after controls " + path)
            except BaseException as error:
                report["complete_retention_errors"].append(error_record(error))
        try:
            if "fixture_raw" in locals():
                need(fixture_path.read_bytes() == fixture_raw, "whole original caller-bound fixture retained")
            need(not any(name in ("heptatorch", "heptatorch_optimizer") or name.startswith("heptatorch.")
                         for name in sys.modules), "all actual candidate package namespaces removed")
        except BaseException as error:
            report["complete_cleanup_errors"].append(error_record(error))
        if report["complete_cleanup_errors"] or report["complete_retention_errors"]:
            report["status"] = "FAIL_SOURCE_IMPORT_CONTROLS_ONLY"
        report["primary_present"] = primary is not None
        body = encode(report)
        path = output / "source-controls-report.json"
        with path.open("xb") as stream:
            stream.write(body)
        need(path.read_bytes() == body, "whole final source-only report retained")
        if driver is not None:
            driver.emit_complete_json("public4019-float32-metadata-owner-source-controls", body)
        else:
            print(body.decode("utf-8"), end="", flush=True)
    if primary is not None:
        raise primary
    need(report["status"] == "PASS_SOURCE_IMPORT_CONTROLS_ONLY", "source retention and cleanup completed")


if __name__ == "__main__":
    main()
