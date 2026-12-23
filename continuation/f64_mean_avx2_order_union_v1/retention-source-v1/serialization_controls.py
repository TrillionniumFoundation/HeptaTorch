"""Actual CPython file-retention controls; no Runtime, Tensor, HIA, or Torch execution."""
import argparse
import ast
import base64
import builtins
import copy
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import stat
import sys
import traceback
import types

FIXED = {
  "contract": {
    "path": "continuation/f64_mean_avx2_order_union_v1/retention-source-v1/verify_serialized_return.py",
    "blob_sha": "96fd4ce3c9f78230df8483436b5e2f68d5dfbf5a",
    "bytes": 680,
    "sha256": "cef6f01477df0aee1e399f96d3f2bf8de2c7ac6602125d1e56b05147d8debb2f"
  },
  "physical_common": {
    "blob_sha": "e0977580621dbc7eea905ad0e0aabde87f81ce84",
    "bytes": 5097,
    "path": "tests/public_tensor_training_main3908_v1/common.py",
    "sha256": "ccb6250952a74529adfa2b7683ccbd32d40509f4b017a2d14f36a5969f800ba0"
  },
  "original_typed_driver": {
    "blob_sha": "87a7f8f3c0b66e34cc0d78f754c80d10f5a7ed6c",
    "bytes": 65762,
    "path": "continuation/typed_permute_noad_v1/native-qualification-v1/run_typed_permute.py",
    "sha256": "8590f969f29eb74a30e74fc3b29c888f6971390bbf4508179d4b823656dd1ba2"
  },
  "original_typed_runtime": {
    "path": "continuation/typed_permute_noad_v1/native-qualification-v1/candidate-tensors.py",
    "blob_sha": "66988834e91365f3619018258ea90df8f03642fb",
    "bytes": 122581,
    "sha256": "27d98b84fd1f160a614f243742cbffd5cf7e44bb1365a608051a8d5e5fafd3f0"
  },
  "original_typed_suite": {
    "blob_sha": "8684405b1b38638dc2acc1e7d7df621bafbe03fa",
    "bytes": 26283,
    "path": "continuation/typed_permute_noad_v1/native-qualification-v1/actual_suite.py",
    "sha256": "54c6c07748de831d38d6ece9209e57ceaafbefa4e6cc3f75eb2c99b48fca918f"
  },
  "original_mean_native_adapter": {
    "path": "continuation/f64_permute_gradient_layout_v1/version-native-qualification-v1/native_adapter.py",
    "blob_sha": "d83fbddd6567070bd500fa399cae40b15b319800",
    "bytes": 17542,
    "sha256": "ca054d555bf0ad50439c250f83e7b394f0ff0ee774899decd615ae5ce73c6c77"
  },
  "original_typed_native_adapter": {
    "path": "continuation/typed_permute_noad_v1/native-qualification-v1/native_adapter.py",
    "blob_sha": "d27acbc84a946254d4330e04ea0b862b0fa3e4ae",
    "bytes": 17524,
    "sha256": "4170e135343d9d6819c2c1a9baaa63296fa0de47bc463b791115c3c99e5375ec"
  },
  "original_interfaces_native_adapter": {
    "path": "continuation/tensor_public_interfaces_v1/native-qualification-v1/native_adapter.py",
    "blob_sha": "effae7b2be70f5b2e9803867ebddf576a9021ca7",
    "bytes": 17521,
    "sha256": "3487bce43f88fd0c8e925fbfb1952045020d6965ecd8fbd263ad2214bb5ecf33"
  },
  "original_request_journal": {
    "path": "tools/public_tensor_training_f64_mse_reductions_v1/package/heptatorch/_module_journal.py",
    "blob_sha": "239debce87f4813ea00963361fafb10428e016dc",
    "bytes": 10229,
    "sha256": "a440f5cb508ebf00d7cf8dae6d96f66c8753dc7ee57afa41f77cfd03f77eba2d"
  }
}
SCHEMA = "heptatorch.serialized-return.actual-cpython-source-controls.v1"
STATUS = "PASS_ACTUAL_CPYTHON_SERIALIZATION_SOURCE_ONLY"
REPORT_NAME = "serialization-report.json"
FIELDS = ("st_dev", "st_ino", "st_mode", "st_size", "st_mtime_ns", "st_ctime_ns", "st_nlink")
TYPE_MESSAGE = "complete frozen and saved serialization bytes"
PHYSICAL_MESSAGE = "whole serialized return physical fact is unchanged"
BYTES_MESSAGE = "whole saved return equals frozen original encoded bytes"
DECODE_MESSAGE = "complete decoded return re-encodes to the original bytes"
MUTATION_MESSAGE = "original returned value stayed unchanged during retention"


def need(value, message):
    if not value:
        raise ValueError("Serialized return source: " + message)


def identity(raw):
    need(type(raw) is bytes, "entire immutable source bytes")
    return dict(blob_sha=hashlib.sha1(b"blob " + str(len(raw)).encode("ascii") + b"\0" + raw).hexdigest(),
                bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def wanted(pin):
    need(type(pin) is dict and type(pin.get("path")) is str and pin["path"],
         "complete physical pin has a nonempty path")
    need(type(pin.get("bytes")) is int and pin["bytes"] >= 0
         and type(pin.get("sha256")) is str and len(pin["sha256"]) == 64
         and type(pin.get("blob_sha")) is str and len(pin["blob_sha"]) == 40,
         "complete physical pin has all three identities")
    return {key:pin[key] for key in ("blob_sha", "bytes", "sha256")}


def source_path(root, name):
    part = PurePosixPath(name)
    need(type(name) is str and name and str(part) == name and not part.is_absolute()
         and ".." not in part.parts and "\\" not in name, "normalized repository input path")
    path = root
    for item in part.parts:
        path /= item
        need(not path.is_symlink(), "no symbolic repository input path")
    return path


def bootstrap_whole(path):
    path = Path(path).absolute()
    before = path.lstat()
    need(path.resolve(strict=True) == path and stat.S_ISREG(before.st_mode),
         "canonical whole regular input")
    with path.open("rb") as stream:
        opened = os.fstat(stream.fileno())
        need(all(getattr(opened, key) == getattr(before, key) for key in FIELDS),
             "complete open identity")
        raw = stream.read()
        after = os.fstat(stream.fileno())
    final = path.lstat()
    need(len(raw) == before.st_size and all(getattr(before, key) == getattr(after, key)
         == getattr(final, key) for key in FIELDS), "whole stable source input")
    return raw, dict(path=str(path),
                    identity=dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest()),
                    physical={key:getattr(final, key) for key in FIELDS})


def top_function(tree, name):
    rows = [node for node in tree.body if isinstance(node, ast.FunctionDef) and node.name == name]
    need(len(rows) == 1, "one complete top-level source function: " + name)
    return rows[0]


def helper_source(raw, tree):
    helper = top_function(tree, "verify_serialized_return")
    child = top_function(tree, "child")
    statements = list(tree.body)
    at = statements.index(helper)
    need(at + 1 < len(statements) and statements[at + 1] is child,
         "the fixed helper is directly before the original child function")
    lines = raw.splitlines(keepends=True)
    return b"".join(lines[helper.lineno - 1:child.lineno - 1]), helper


def compile_function(node, filename, namespace):
    module = ast.Module(body=[copy.deepcopy(node)], type_ignores=[])
    ast.fix_missing_locations(module)
    exec(compile(module, filename, "exec", dont_inherit=True, optimize=0), namespace)
    result = namespace[node.name]
    need(result.__code__.co_filename == filename and result.__code__.co_firstlineno == node.lineno,
         "execute the actual complete parsed source function")
    return result


def controlled_value(tuple_metadata=False):
    if tuple_metadata:
        return dict(side="controlled-JSON-data-only", mutable=[1],
                    observations=[dict(raw=dict(shape=(), strides=(),
                        nonempty_shape=(2, 3), nonempty_strides=(3, 1)))])
    return dict(side="controlled-JSON-data-only", mutable=[1],
                shape=[2, 3], strides=[3, 1], values=[0.25, -2.0],
                nested=dict(flag=True, empty={}))


def case_record(name, expected, saved, actual, fact, returned, error=None):
    def bytes_record(value):
        if type(value) is bytes:
            return dict(type="bytes", identity=identity(value),
                        complete_base64=base64.b64encode(value).decode("ascii"))
        return dict(type=type(value).__name__, representation=repr(value))
    return dict(name=name, expected=bytes_record(expected), saved_argument=bytes_record(saved),
                actual_physical_fact=actual, original_physical_fact=fact,
                returned_complete_JSON_projection=returned,
                returned_shape_types=[
                    dict(shape=type(row["raw"]["shape"]).__name__,
                         strides=type(row["raw"]["strides"]).__name__)
                    for row in returned.get("observations", [])],
                rejection=None if error is None else dict(type=type(error).__name__, message=str(error)))


def helper_cases(base, verify, output):
    cases = []
    names = ("plain-json-positive", "tuple-metadata-positive",
             "same-bytes-replaced-file", "substituted-saved-value",
             "noncanonical-saved-bytes", "altered-decoded-projection",
             "returned-mutated-after-write", "expected-not-bytes",
             "saved-not-bytes", "duplicate-JSON-field")
    for name in names:
        path = output / name / "saved.json"
        returned = controlled_value(name == "tuple-metadata-positive")
        expected = base.encode(returned)
        verification_base = base
        failure_message = None
        if name == "substituted-saved-value":
            changed = copy.deepcopy(returned)
            changed["mutable"][0] = 2
            fact = base.write(path, changed)
            saved, actual = base.whole(path)
            failure_message = BYTES_MESSAGE
        elif name == "noncanonical-saved-bytes":
            noncanonical = b" " + expected
            need(base.decode(noncanonical) == base.decode(expected),
                 "noncanonical negative control preserves the complete JSON value")
            fact = base.write_bytes(path, noncanonical)
            saved, actual = base.whole(path)
            failure_message = BYTES_MESSAGE
        elif name == "duplicate-JSON-field":
            expected = b'{"value":1,"value":1}\n'
            returned = dict(value=1)
            fact = base.write_bytes(path, expected)
            saved, actual = base.whole(path)
            failure_message = "duplicate JSON field"
        else:
            fact = base.write(path, returned)
            saved, actual = base.whole(path)
            if name == "same-bytes-replaced-file":
                path.rename(path.with_name("original-retained-inode.json"))
                base.write_bytes(path, expected)
                saved, actual = base.whole(path)
                need(actual["physical"]["st_ino"] != fact["physical"]["st_ino"],
                     "replacement retains the original inode separately")
                failure_message = PHYSICAL_MESSAGE
            elif name == "altered-decoded-projection":
                def wrong_decode(raw):
                    value = base.decode(raw)
                    value["mutable"][0] = 2
                    return value
                verification_base = types.SimpleNamespace(
                    need=base.need, encode=base.encode, decode=wrong_decode)
                failure_message = DECODE_MESSAGE
            elif name == "returned-mutated-after-write":
                returned["mutable"][0] = 2
                failure_message = MUTATION_MESSAGE
            elif name == "expected-not-bytes":
                expected = expected.decode("utf-8")
                failure_message = TYPE_MESSAGE
            elif name == "saved-not-bytes":
                saved = bytearray(saved)
                failure_message = TYPE_MESSAGE
        error = None
        try:
            decoded = verify(verification_base, expected, saved, actual, fact, returned)
        except ValueError as caught:
            error = caught
        if failure_message is None:
            need(error is None, "positive complete retention control: " + name)
            need(base.encode(decoded) == expected and actual == fact
                 and type(decoded) is dict, "positive preserves the entire original wire bytes")
            direct_equal = decoded == returned
            need(direct_equal is (name == "plain-json-positive"),
                 "tuple metadata changes Python types while preserving original wire bytes")
        else:
            need(error is not None and failure_message in str(error),
                 "exact independent refusal predicate: " + name)
        row = case_record(name, expected, saved, actual, fact, returned, error)
        row["expected_rejection_message"] = failure_message
        row["status"] = "PASS"
        row["actual_original_file_IO"] = True
        row["native_objects_constructed"] = False
        cases.append(row)
    need(len(cases) == 10 and sum(row["rejection"] is None for row in cases) == 2
         and sum(row["rejection"] is not None for row in cases) == 8,
         "two positive and eight negative actual file-retention controls")
    return cases


def original_guard_controls(base, original_raw, original_path, output):
    tree = ast.parse(original_raw, filename=str(original_path))
    child = top_function(tree, "child")
    retain = [node for node in ast.walk(child)
              if isinstance(node, ast.FunctionDef) and node.name == "retain_suite"]
    need(len(retain) == 1, "one original complete nested retain_suite function")
    retain = retain[0]
    rows = []
    for label, tuple_metadata in (("original-plain-json-guard", False),
                                  ("original-tuple-json-guard", True)):
        value = controlled_value(tuple_metadata)
        out = output / label
        out.mkdir(parents=True, exist_ok=False)
        namespace = dict(__builtins__=builtins, __name__="retention_original_source_control",
                         base=base, out=out, returned=value, report={})
        compile_function(top_function(tree, "need"), str(original_path), namespace)
        actual_retain = compile_function(retain, str(original_path), namespace)
        error = None
        failed_locals = None
        try:
            actual_retain()
        except ValueError as caught:
            error = caught
            cursor = caught.__traceback__
            while cursor is not None:
                if cursor.tb_frame.f_code is actual_retain.__code__:
                    failed_locals = dict(cursor.tb_frame.f_locals)
                cursor = cursor.tb_next
        saved, actual = base.whole(out / "suite-report.json")
        if tuple_metadata:
            need(error is not None and failed_locals is not None
                 and "whole complete suite return and saved record" in str(error),
                 "the complete original guard refuses tuple/list source control")
            original_fact = failed_locals["fact"]
            need(failed_locals["actual"] == original_fact
                 and failed_locals["saved"] == saved
                 and base.decode(saved) != value,
                 "source control records original first predicate true and second false")
        else:
            need(error is None, "the complete original guard accepts ordinary JSON data")
            original_fact = namespace["report"]["complete_suite_report"]["fact"]
            need(actual == original_fact and base.decode(saved) == value,
                 "source control records both original predicates true")
        lines = original_raw.splitlines(keepends=True)
        entire_function = b"".join(lines[retain.lineno - 1:retain.end_lineno])
        rows.append(dict(name=label, status="PASS", original_complete_nested_function=identity(entire_function),
                         actual_original_function_executed=True, original_file=str(original_path),
                         original_first_predicate=actual == original_fact,
                         original_second_predicate=base.decode(saved) == value,
                         frozen_expected_bytes=identity(base.encode(value)),
                         saved=identity(saved), original_fact=original_fact, actual_fact=actual,
                         complete_saved_base64=base64.b64encode(saved).decode("ascii"),
                         controlled_JSON_value=value, controlled_tuple_metadata=tuple_metadata,
                         historical_native_run_reclassified=False,
                         historical_first_predicate_recorded=False,
                         actual_native_or_Tensor_objects=False,
                         exception=None if error is None else dict(type=type(error).__name__,
                             message=str(error), traceback="".join(traceback.format_exception(
                                 type(error), error, error.__traceback__)))))
    return rows


def class_method(tree, class_name, method_name):
    classes = [node for node in tree.body if isinstance(node, ast.ClassDef) and node.name == class_name]
    need(len(classes) == 1, "one complete actual class: " + class_name)
    rows = [node for node in classes[0].body
            if isinstance(node, ast.FunctionDef) and node.name == method_name]
    need(len(rows) == 1, "one complete actual file-writer method: " + method_name)
    return classes[0], rows[0]


def original_progress_controls(base, verify, driver_raw, driver_path,
                               raw_sources, output):
    driver_tree = ast.parse(driver_raw, filename=str(driver_path))
    progress_class, reference_method = class_method(driver_tree, "ProgressAPI", "save_progress")
    need(not progress_class.bases and not progress_class.decorator_list
         and all(isinstance(node, ast.FunctionDef) for node in progress_class.body)
         and {node.name for node in progress_class.body} == {"__init__", "save_progress"},
         "actual reference progress class contains only its file-state initializer and writer")
    original_tree = ast.parse(raw_sources["original_typed_driver"][0])
    original_progress_class, _ = class_method(original_tree, "ProgressAPI", "save_progress")
    need(ast.dump(progress_class, include_attributes=False)
         == ast.dump(original_progress_class, include_attributes=False),
         "complete actual ProgressAPI class equals the original immutable writer class")
    reference_namespace = dict(__builtins__=builtins, need=base.need)
    reference_module = ast.Module(body=[copy.deepcopy(progress_class)], type_ignores=[])
    ast.fix_missing_locations(reference_module)
    exec(compile(reference_module, str(driver_path), "exec", dont_inherit=True, optimize=0),
         reference_namespace)
    reference_class = reference_namespace["ProgressAPI"]
    native_raw, native_path = raw_sources["original_mean_native_adapter"]
    native_tree = ast.parse(native_raw, filename=str(native_path))
    _, native_method = class_method(native_tree, "NativeAPI", "save_progress")
    native_segment = ast.get_source_segment(native_raw.decode("utf-8"), native_method).encode("utf-8")
    providers = {}
    for role in ("original_mean_native_adapter", "original_typed_native_adapter",
                 "original_interfaces_native_adapter"):
        raw, path = raw_sources[role]
        _, node = class_method(ast.parse(raw, filename=str(path)), "NativeAPI", "save_progress")
        segment = ast.get_source_segment(raw.decode("utf-8"), node).encode("utf-8")
        need(segment == native_segment,
             "all three complete original native progress methods are byte-identical")
        providers[role] = dict(source=FIXED[role], entire_method=identity(segment))
    native_writer = compile_function(native_method, str(native_path),
                                     dict(__builtins__=builtins, os=os))
    cases = []
    for writer_name in ("original-reference-ProgressAPI", "original-native-file-writer"):
        directory = output / writer_name
        directory.mkdir(parents=True, exist_ok=False)
        if writer_name == "original-reference-ProgressAPI":
            context = reference_class(base, directory)
            writer = context.save_progress
            source = dict(driver=str(driver_path), complete_method=identity(
                ast.get_source_segment(driver_raw.decode("utf-8"), reference_method).encode("utf-8")))
        else:
            # This is only the file writer's data context, not a NativeAPI/Runtime/Tensor instance.
            context = types.SimpleNamespace(base=base, output=directory,
                                            _progress_number=0, _progress_fact=None)
            writer = lambda value: native_writer(context, value)
            source = dict(all_equivalent_original_providers=providers,
                          executed_source=str(native_path), complete_method=identity(native_segment))
        for ordinal, tuple_metadata in enumerate((False, True)):
            returned = controlled_value(tuple_metadata)
            returned["progress_ordinal"] = ordinal
            expected = base.encode(returned)
            returned_fact = writer(returned)
            saved, fact = base.whole(directory / "suite-progress.json")
            if writer_name == "original-native-file-writer":
                need(returned_fact == fact, "actual original atomic writer returns its complete physical fact")
            saved_again, actual = base.whole(directory / "suite-progress.json", fact["identity"])
            need(saved_again == saved, "actual original progress remains stable through independent reads")
            decoded = verify(base, expected, saved_again, actual, fact, returned)
            need(base.encode(decoded) == expected and saved == expected,
                 "actual original progress bytes equal the frozen suite wire encoding")
            row = case_record(writer_name + ("-initial" if ordinal == 0 else "-atomic-replacement"),
                              expected, saved_again, actual, fact, returned)
            row.update(status="PASS", original_writer=source, actual_original_writer_executed=True,
                       actual_original_file_IO=True, native_adapter_instance_constructed=False,
                       native_Runtime_or_Tensor_constructed=False, first_write=ordinal == 0,
                       previous_progress_checked=writer_name == "original-native-file-writer" and ordinal == 1)
            cases.append(row)
    journal_raw, journal_path = raw_sources["original_request_journal"]
    journal_tree = ast.parse(journal_raw, filename=str(journal_path))
    journal_encode = compile_function(top_function(journal_tree, "encode"), str(journal_path),
                                      dict(__builtins__=builtins, json=json))
    returned = controlled_value(False)
    expected = base.encode(returned)
    event_format = journal_encode(returned)
    need(event_format != expected and base.decode(event_format) == returned,
         "the actual request-event encoder differs from the actual suite-progress encoder")
    path = output / "request-event-format-is-not-suite-progress.json"
    fact = base.write_bytes(path, event_format)
    saved, actual = base.whole(path)
    error = None
    try:
        verify(base, expected, saved, actual, fact, returned)
    except ValueError as caught:
        error = caught
    need(error is not None and BYTES_MESSAGE in str(error),
         "the strict helper refuses actual compact event-log formatting as suite progress")
    row = case_record("actual-request-event-encoder-is-not-progress", expected,
                      saved, actual, fact, returned, error)
    row.update(status="PASS", original_writer=FIXED["original_request_journal"],
               actual_original_encode_executed=True, actual_original_file_IO=True,
               original_request_journal_file_created=False, native_objects_constructed=False)
    cases.append(row)
    need(len(cases) == 5 and sum(row["rejection"] is None for row in cases) == 4
         and sum(row["rejection"] is not None for row in cases) == 1,
         "four actual progress writer positives and one actual event-format refusal")
    return cases


def run(repository, driver_pins, output):
    need(sys.implementation.name == "cpython" and sys.version_info[:2] == (3, 12)
         and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
         and __debug__ and not sys.flags.optimize, "actual isolated CPython 3.12 -I -S -B")
    root = Path(repository).absolute()
    need(root.resolve(strict=True) == root and root.is_dir(), "canonical repository directory")
    out = Path(output).absolute()
    need(not out.exists() and out.parent.resolve(strict=True) == out.parent,
         "fresh output directory under a canonical existing parent")
    out.mkdir(exist_ok=False)
    need(type(driver_pins) is dict and driver_pins
         and all(type(key) is str and key and "/" not in key and "\\" not in key
                 and key not in (".", "..") for key in driver_pins),
         "named complete actual driver pins")
    source_facts = {}
    compiled = {}
    raw_sources = {}

    def read(pin):
        path = source_path(root, pin["path"])
        raw, fact = bootstrap_whole(path)
        need(identity(raw) == wanted(pin), "whole input and three identities: " + pin["path"])
        key = str(path)
        need(key not in source_facts or source_facts[key] == fact,
             "repeated physical input retains the complete fact")
        source_facts[key] = fact
        return raw, path

    def compile_raw(raw, path):
        compile(raw, str(path), "exec", dont_inherit=True, optimize=0)
        compiled[str(path)] = identity(raw)

    self_path = Path(__file__).absolute()
    self_raw, self_fact = bootstrap_whole(self_path)
    need(self_path.is_relative_to(root), "the executed module is in the pinned repository checkout")
    source_facts[str(self_path)] = self_fact
    compile_raw(self_raw, self_path)
    for role, pin in FIXED.items():
        raw, path = read(pin)
        raw_sources[role] = (raw, path)
        compile_raw(raw, path)
    base_raw, base_path = raw_sources["physical_common"]
    base = types.ModuleType("serialized_return_original_physical_common")
    base.__file__ = str(base_path)
    exec(compile(base_raw, str(base_path), "exec", dont_inherit=True, optimize=0), base.__dict__)
    need(base.whole(base_path)[1] == source_facts[str(base_path)],
         "the original physical reader confirms its complete bootstrap input")
    contract_raw, contract_path = raw_sources["contract"]
    contract_tree = ast.parse(contract_raw, filename=str(contract_path))
    need(len(contract_tree.body) == 1 and isinstance(contract_tree.body[0], ast.FunctionDef)
         and contract_tree.body[0].name == "verify_serialized_return",
         "standalone contract is exactly the one actual helper definition")
    runtime_raw, runtime_path = raw_sources["original_typed_runtime"]
    suite_raw, suite_path = raw_sources["original_typed_suite"]
    need(b"shape, strides = tuple(words[3:3 + rank]), tuple(words[7:7 + rank])" in runtime_raw
         and b'entry["raw"] = fact' in suite_raw
         and b'fact = api.runtime._metadata(tensor)' in suite_raw,
         "whole original source provenance for tuple metadata retained in raw observations")
    original_raw, original_path = raw_sources["original_typed_driver"]
    original_rows = original_guard_controls(base, original_raw, original_path, out)
    helper_reports = {}
    for role, pin in sorted(driver_pins.items()):
        raw, path = read(pin)
        compile_raw(raw, path)
        tree = ast.parse(raw, filename=str(path))
        actual_source, helper = helper_source(raw, tree)
        need(actual_source == contract_raw,
             "complete actual driver helper equals the immutable standalone contract: " + role)
        namespace = dict(__builtins__=builtins, __name__="retention_" + role)
        verify = compile_function(helper, str(path), namespace)
        cases = helper_cases(base, verify, out / role)
        progress_cases = original_progress_controls(base, verify, raw, path,
                                                   raw_sources, out / role / "original-progress")
        helper_reports[role] = dict(driver=pin, entire_helper=identity(actual_source),
            actual_helper_executed=True, positive_control_count=2, rejection_control_count=8,
            cases=cases, actual_progress_positive_control_count=4,
            actual_progress_rejection_control_count=1, original_progress_cases=progress_cases,
            status="PASS", native_objects_constructed=False)
    for name, before in source_facts.items():
        need(base.whole(Path(name), before["identity"])[1] == before,
             "entire compiled/imported source remains physically unchanged")
    count = len(driver_pins)
    report = dict(schema=SCHEMA, status=STATUS, actual_CPython=True,
        actual_original_file_IO=True, actual_HIA_compiler=False, actual_native=False,
        actual_Torch=False, Tensor_methods_simulated=False, native_objects_constructed=False,
        full_PyTorch_qualification=False, old_image_qualification_transferred=False,
        historical_native_run_reclassified=False,
        historical_first_predicate_recorded=False,
        controlled_original_first_predicate=True, controlled_original_tuple_second_predicate=False,
        original_guard_control_count=2, original_guard_controls=original_rows,
        actual_driver_count=count, helper_positive_control_count=2 * count,
        helper_rejection_control_count=8 * count,
        actual_progress_positive_control_count=4 * count,
        actual_progress_rejection_control_count=count, total_control_count=2 + 15 * count,
        helpers=helper_reports, immutable_dependencies=FIXED,
        complete_python_compile_count=len(compiled), complete_compiled_python=compiled,
        whole_physical_inputs=source_facts, executing_module=identity(self_raw),
        scope="actual CPython source functions and original file IO; no HIA, native, Torch, or Tensor execution")
    base.write(out / REPORT_NAME, report)
    saved, _ = base.whole(out / REPORT_NAME)
    need(saved == base.encode(report), "whole complete source-only report is retained")
    return report


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--repository", type=Path, required=True)
    parser.add_argument("--drivers-json", type=Path, required=True)
    parser.add_argument("--drivers-sha256", required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    raw, _ = bootstrap_whole(args.drivers_json)
    need(hashlib.sha256(raw).hexdigest() == args.drivers_sha256, "fixed complete driver-input digest")
    inputs = json.loads(raw)
    need(inputs["schema"] == "heptatorch.serialized-return.source-input.v1",
         "fixed source-only input schema")
    self_raw, _ = bootstrap_whole(Path(__file__))
    need(identity(self_raw) == wanted(inputs["program"]), "whole actual controls program")
    need(inputs["fixed_dependencies"] == FIXED, "all complete original and contract dependencies")
    report = run(args.repository, inputs["drivers"], args.output)
    print(json.dumps(dict(status=report["status"], total_control_count=report["total_control_count"],
                          actual_native=False, actual_Torch=False), sort_keys=True))


if __name__ == "__main__":
    main()
