#!/usr/bin/env python3
"""Execute complete logical/tracked SOURCE relations and controlled methods; native construction stays HELD."""
import argparse
import ast
import copy
import hashlib
import importlib
import json
import os
from pathlib import Path, PurePosixPath
import re
import signal
import stat
import sys
import traceback
import types

PREFIX = "continuation/public_tensor_logical_reductions_v1/tracked-owner-composition-v1/"
SELF_PATH = PREFIX + "source_controls.py"
SCHEMA = "heptatorch.public-logical-reductions.tracked-owner-source-fixture.v1"
REPORT_SCHEMA = "heptatorch.public-logical-reductions.tracked-owner-source-report.v1"
PASS_STATUS = "PASS_ACTUAL_CPYTHON_LOGICAL_TRACKED_OWNER_SOURCE_ONLY"
HELD_REASON = "HELD: logical any/all plus tracked Owner source composition has no admitted tracked common build, complete native qualifier, or fresh numerical qualification"
LOCAL_REPORT_LIMIT = 16 * 1024 * 1024
REPORT_JSON_BOUNDARY_CONTROL_NAMES = ["original-frontend-tuple-producer-rejected-by-unchanged-writer","explicit-details-boundary-preserves-producer-and-complete-readback","actual-record-control-normalizes-only-report-details","non-string-object-keys-refused","non-JSON-values-refused","nonfinite-report-values-refused","cyclic-report-values-refused"]
FIXED = json.loads(r'''{"verifier":{"path":"continuation/public_tensor_logical_reductions_v1/tracked-owner-composition-v1/package_verifier.py","blob_sha":"13eb5ab15e9ee1e1cacc4b2d15a992836734f813","bytes":27144,"sha256":"6ae9ccd68fa7cf94a8fb2bcc0c40c5e4482ae788405180498804336f73447066"},"logical_input":{"path":"continuation/public_tensor_logical_reductions_v1/frontend-source-v1/source-input.json","blob_sha":"0aa7fd0e62f8a60e88a7c1a81d7e7423fa37366c","bytes":58013,"sha256":"1fd05a646a7db344de2814c97b0d2ebab910cd763e9ca11a50f88ac79e4d386b"},"logical_controls":{"path":"continuation/public_tensor_logical_reductions_v1/frontend-source-v1/source_controls.py","blob_sha":"d4b62a7ada18788386a1535bf20f7a491690bdab","bytes":60796,"sha256":"c02bf91b8fe3725ecad0ff2da49e0b711677de7d2e402f3050cb688cb21d02ca"},"tracked_input":{"path":"continuation/public_tensor_4019_reductions_union_v1/tracked-metadata-owner-preservation-v1/source-input.json","blob_sha":"df7cf8eca15cf682360f3ff5b2a7a6ae1a345935","bytes":66185,"sha256":"275eb341aa7a01b42a7397c2b01458a974ed67947c759e9d0e4de157bf38f8cf"},"tracked_controls":{"path":"continuation/public_tensor_4019_reductions_union_v1/tracked-metadata-owner-preservation-v1/source_controls.py","blob_sha":"7402a299aa3dd76cd7d3143f1cea1d48c886e115","bytes":94432,"sha256":"6d8c944e29080056a78b65c1310922233bcf6ff1d110e4e7734bf346e3b7e3f7"},"emitter":{"path":"continuation/f64_permute_gradient_layout_v1/owned-leaf-native-v1/emit_complete_outputs.py","blob_sha":"d45fe0ba7ca6e6c13ba38c7c9c1bd94924c44433","bytes":16093,"sha256":"337c3e7d3a3abf478b73aef1b91417fa8d243474f0e5489a9439eaa9f48c2e72"},"source_profile":{"path":"continuation/public_tensor_logical_reductions_v1/tracked-owner-composition-v1/source-profile.json","blob_sha":"78c37fca50b13530e1e03e9d2172334605de2a77","bytes":3679,"sha256":"d4d4c333db7935c423da51cee2d94156a99a5f78e6498816d7294fb35a96ae6f"},"custody_parent":{"path":"continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/collector-source/source_collectors.py","blob_sha":"c60d04c84283b7b0da9168734f24249d58cea225","bytes":102560,"sha256":"d7d7060d97d337924829b04d584dbcf05f4deba35fe70df9bb2d7a1bf98cbd0e"}}''')


def need(condition, message):
    if not condition:
        raise ValueError("public collector SOURCE: " + message)


def identity(raw):
    return dict(blob_sha=hashlib.sha1(b"blob " + str(len(raw)).encode("ascii") + b"\0" + raw).hexdigest(),
                bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def wanted(pin):
    return {key: pin[key] for key in ("blob_sha", "bytes", "sha256")}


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


class Inputs:
    def __init__(self, root):
        self.root, self.rows, self.raw = root, {}, {}

    def read(self, pin):
        rel = Path(pin["path"])
        need(not rel.is_absolute() and rel.as_posix() == pin["path"]
             and ".." not in rel.parts and "." not in rel.parts,
             "exact source-owned relative input")
        path = self.root / rel
        raw, fact = whole(path, pin)
        key = str(path)
        if key in self.rows:
            need(self.rows[key] == dict(pin=pin, fact=fact) and self.raw[key] == raw,
                 "every repeated complete input pin and physical identity agree")
        else:
            self.rows[key] = dict(pin=pin, fact=fact)
            self.raw[key] = raw
        return raw

    def recheck(self):
        for key, row in self.rows.items():
            raw, fact = whole(Path(key), row["pin"])
            need(fact == row["fact"] and raw == self.raw[key], "all complete source inputs remain unchanged")
        return copy.deepcopy(self.rows)


class SourceInterrupted(BaseException):
    pass


def interrupt(signum, frame):
    raise SourceInterrupted("received signal " + str(signum))


def checked_pin(pin):
    need(type(pin) is dict and set(pin) == {"path", "blob_sha", "bytes", "sha256"},
         "one exact four-field physical input pin")
    need(type(pin["path"]) is str and type(pin["bytes"]) is int and pin["bytes"] >= 0
         and type(pin["blob_sha"]) is str and re.fullmatch(r"[0-9a-f]{40}", pin["blob_sha"])
         and type(pin["sha256"]) is str and re.fullmatch(r"[0-9a-f]{64}", pin["sha256"]),
         "strict complete pin value types")
    path = PurePosixPath(pin["path"])
    need(not path.is_absolute() and path.as_posix() == pin["path"] and bool(path.parts)
         and ".." not in path.parts and "." not in path.parts,
         "one canonical repository-relative source path")
    return pin


def source_module(read, pin, name):
    raw = read(pin)
    module = types.ModuleType(name)
    module.__file__ = pin["path"]
    exec(compile(raw, pin["path"], "exec", dont_inherit=True, optimize=0), module.__dict__)
    return module


def expect_failure(action, kind, contains):
    try:
        action()
    except BaseException as error:
        need(isinstance(error, kind) and contains in str(error),
             "the exact expected exception type and rejection boundary")
        return dict(type=type(error).__name__, message=str(error))
    raise ValueError("invalid controlled source call was accepted")


def report_json_details(value):
    """Copy SOURCE action details into the explicit JSON report domain."""
    active, tuples = set(), []
    def visit(node, path):
        kind = type(node)
        if node is None or kind in (bool, int, str):
            return node
        if kind is float:
            need(node == node and float("-inf") < node < float("inf"),
                 "report details require finite JSON numbers")
            return node
        need(kind in (dict, list, tuple), "unsupported report detail type")
        marker = id(node)
        need(marker not in active, "cyclic report detail container")
        active.add(marker)
        try:
            if kind is dict:
                result = {}
                for key, item in node.items():
                    need(type(key) is str, "report detail object keys must be strings")
                    result[key] = visit(item, path + [key])
                return result
            if kind is tuple:
                tuples.append(dict(path=list(path), source_type="tuple", json_type="array",
                                   length=len(node)))
            return [visit(item, path + [index]) for index, item in enumerate(node)]
        finally:
            active.remove(marker)
    result = visit(value, [])
    need(decode(encode(result)) == result, "explicit report detail JSON fixed point")
    return result, tuples


def report_json_boundary_controls(output, frontend_raw):
    directory = output / "report-json-boundary-controls"
    directory.mkdir(exist_ok=False)
    tree = ast.parse(frontend_raw, filename=FIXED["logical_controls"]["path"])
    methods = [node for node in tree.body
               if isinstance(node, ast.FunctionDef) and node.name == "run_method_controls"]
    need(len(methods) == 1, "one original complete frontend method-control producer")
    producers = [node for node in methods[0].body
                 if isinstance(node, ast.FunctionDef) and node.name == "metadata"]
    need(len(producers) == 1, "one original nested tuple-metadata producer")
    producer = producers[0]
    source = ast.get_source_segment(frontend_raw.decode("utf-8"), producer)
    need(type(source) is str and source, "the complete original nested producer source")
    namespace = {}
    unit = ast.Module(body=[copy.deepcopy(producer)], type_ignores=[])
    exec(compile(ast.fix_missing_locations(unit), FIXED["logical_controls"]["path"],
                 "exec", dont_inherit=True, optimize=0), namespace)
    metadata = namespace["metadata"]
    original = dict(explicit_input_metadata=metadata(),
                    explicit_result_metadata=metadata(1, shape=(), strides=(), count=1))
    before = copy.deepcopy(original)
    need(type(original["explicit_input_metadata"]["shape"]) is tuple
         and type(original["explicit_input_metadata"]["strides"]) is tuple
         and type(original["explicit_result_metadata"]["shape"]) is tuple
         and type(original["explicit_result_metadata"]["strides"]) is tuple,
         "actual retained frontend producer creates the four tuple-valued report fields")
    rows = []
    old_path = directory / "original-producer-rejected.json"
    old_error = expect_failure(lambda: write(old_path, original), ValueError,
                               "complete saved report readback")
    old_raw, old_fact = whole(old_path, identity(encode(original)), LOCAL_REPORT_LIMIT)
    need(old_raw == encode(original) and decode(old_raw) != original and original == before,
         "the unchanged strict writer rejects the actual producer solely at its JSON value readback")
    rows.append(dict(name=REPORT_JSON_BOUNDARY_CONTROL_NAMES[0], status="PASS",
        original_producer=FIXED["logical_controls"], complete_nested_producer_source=source,
        complete_nested_producer_identity=identity(source.encode("utf-8")),
        expected_writer_error=old_error, complete_rejected_file=old_fact,
        original_tuple_fields=4, producer_value_changed=False))
    normalized, tuple_fields = report_json_details(original)
    expected_paths = [[outer, inner] for outer in
                      ("explicit_input_metadata", "explicit_result_metadata")
                      for inner in ("shape", "strides")]
    need([row["path"] for row in tuple_fields] == expected_paths
         and [row["length"] for row in tuple_fields] == [2, 2, 0, 0]
         and normalized == decode(encode(original)) and original == before
         and report_json_details(normalized) == (normalized, []),
         "explicit tuple-to-array report mapping is value-preserving and idempotent")
    valid_path = directory / "normalized-producer.json"
    valid_fact = write(valid_path, normalized)
    valid_raw, valid_after = whole(valid_path, valid_fact["identity"], LOCAL_REPORT_LIMIT)
    need(valid_after == valid_fact and decode(valid_raw) == normalized,
         "complete physical and value readback through the unchanged writer")
    rows.append(dict(name=REPORT_JSON_BOUNDARY_CONTROL_NAMES[1], status="PASS",
        complete_saved_file=valid_fact, complete_tuple_fields=tuple_fields,
        producer_value_changed=False, exact_JSON_fixed_point=True))
    recorded = []
    record_control(recorded, "actual-original-producer-report-boundary", lambda: original)
    need(len(recorded) == 1 and recorded[0]["status"] == "PASS"
         and recorded[0]["details"] == normalized
         and recorded[0]["report_json_boundary"]["tuple_fields"] == tuple_fields
         and original == before,
         "actual SOURCE record_control applies the explicit boundary without mutating the producer")
    recorded_fact = write(directory / "actual-record-control.json", recorded)
    rows.append(dict(name=REPORT_JSON_BOUNDARY_CONTROL_NAMES[2], status="PASS",
        complete_recorded_control=recorded[0], complete_saved_file=recorded_fact,
        actual_record_control_executed=True, original_writer_unchanged=True))
    bad_keys = []
    for key in (1, True, None, (1,)):
        bad_keys.append(expect_failure(lambda key=key: report_json_details({"nested": {key: "value"}}),
                                       ValueError, "report detail object keys must be strings"))
    rows.append(dict(name=REPORT_JSON_BOUNDARY_CONTROL_NAMES[3], status="PASS",
                     complete_rejections=bad_keys, non_string_key_count=4))
    bad_values = []
    for value in (b"bytes", {"set"}, Path("relative"), object()):
        bad_values.append(expect_failure(lambda value=value: report_json_details({"nested": value}),
                                         ValueError, "unsupported report detail type"))
    rows.append(dict(name=REPORT_JSON_BOUNDARY_CONTROL_NAMES[4], status="PASS",
                     complete_rejections=bad_values, unsupported_type_count=4))
    bad_numbers = []
    for value in (float("nan"), float("inf"), float("-inf")):
        bad_numbers.append(expect_failure(lambda value=value: report_json_details({"nested": value}),
                                          ValueError, "report details require finite JSON numbers"))
    rows.append(dict(name=REPORT_JSON_BOUNDARY_CONTROL_NAMES[5], status="PASS",
                     complete_rejections=bad_numbers, nonfinite_number_count=3))
    cycle_list = []
    cycle_list.append(cycle_list)
    cycle_dict = {}
    cycle_dict["self"] = cycle_dict
    bad_cycles = [expect_failure(lambda value=value: report_json_details(value), ValueError,
                                "cyclic report detail container")
                  for value in (cycle_list, cycle_dict)]
    rows.append(dict(name=REPORT_JSON_BOUNDARY_CONTROL_NAMES[6], status="PASS",
                     complete_rejections=bad_cycles, cyclic_container_count=2))
    need([row["name"] for row in rows] == list(REPORT_JSON_BOUNDARY_CONTROL_NAMES)
         and len(rows) == 7 and original == before, "all original-producer report boundary controls")
    complete = dict(schema="heptatorch.logical-tracked.report-json-boundary-controls.v1",
        status="PASS_ORIGINAL_PRODUCER_STRICT_REPORT_BOUNDARY_SOURCE_CONTROLS",
        control_count=7, controls=rows, original_writer_unchanged=True,
        source_only=True, actual_CPython=True, actual_file_IO=True,
        actual_native=False, actual_Torch=False, native_qualification_granted=False)
    fact = write(directory / "report.json", complete)
    return dict(complete_report=fact, controls=rows)


def record_control(rows, name, action):
    need(not any(row["name"] == name for row in rows), "unique controlled SOURCE name")
    row = dict(name=name, status="RUNNING")
    rows.append(row)
    try:
        result = action()
        details, tuple_fields = report_json_details(result)
        row["details"] = details
        row["report_json_boundary"] = dict(schema="heptatorch.source-report-json-details.v1",
            tuple_fields=tuple_fields, producer_value_mutated=False,
            only_exact_builtin_tuples_converted=True)
        row["status"] = "PASS"
    except SourceInterrupted:
        raise
    except BaseException as error:
        row.update(status="FAIL", complete_error=error_record(error))


def composition_refusals(I, verifier, read, rows):
    checks = []
    def add(name, change, message):
        checks.append((name, change, message))
    add("wrong-source-fixture-schema",
        lambda obj: obj.update(schema="heptatorch.public-logical-reductions.frontend-source-input.v1"),
        "one explicitly HELD source composition")
    add("old-runtime-cannot-enter-current-profile",
        lambda obj: obj["programs"].update(runtime_candidate=verifier.CONFIG["fixed"]["logical_runtime"]),
        "exact composed installed role runtime_candidate")
    add("old-qualifier-cannot-enter-current-profile",
        lambda obj: obj["programs"].update(qualifier=verifier.CONFIG["fixed"]["parent_qualifier"]),
        "exact composed installed role qualifier")
    add("native-constructor-activation-refused",
        lambda obj: obj.update(native_constructor_enabled=True),
        "one explicitly HELD source composition")
    add("historical-common-image-substitution-refused",
        lambda obj: obj.update(required_common_build_fixture=verifier.CONFIG["fixed"]["parent_fixture"]),
        "one explicitly HELD source composition")
    add("fabricated-native-admission-refused",
        lambda obj: obj.update(required_actual_native_admission={"status": "PASS"}),
        "one explicitly HELD source composition")
    add("native-execution-claim-refused",
        lambda obj: obj.update(actual_native=True),
        "no execution or qualification transfer: actual_native")
    add("old-image-qualification-transfer-refused",
        lambda obj: obj.update(old_image_qualification_transferred=True),
        "no execution or qualification transfer: old_image_qualification_transferred")
    add("old-profile-fallback-refused",
        lambda obj: obj["profile_contract"].update(old_profile_fallback=True),
        "one explicitly HELD source composition")
    def missing(obj):
        pin = obj["programs"]["runtime_candidate"]
        obj["files"] = [row for row in obj["files"] if row["path"] != pin["path"]]
    add("missing-current-physical-source-refused", missing,
        "all current profile and program pins declared before ancestry replay")
    add("duplicate-current-source-path-refused",
        lambda obj: obj["files"].append(copy.deepcopy(obj["files"][0])),
        "unique complete current physical input")
    add("wrong-installed-profile-binding-refused",
        lambda obj: obj["programs"].update(source_profile=verifier.CONFIG["fixed"]["parent_fixture"]),
        "the complete installed source profile")
    add("extra-program-role-refused",
        lambda obj: obj["programs"].update(unexpected_runtime=obj["programs"]["runtime_candidate"]),
        "complete closed set of current executable and profile roles")
    add("old-Owner-unit-manifest-refused",
        lambda obj: obj["profile_contract"].update(complete_unit_inputs=verifier.CONFIG["fixed"]["parent_units"]),
        "one explicitly HELD source composition")
    for name, change, message in checks:
        changed = copy.deepcopy(I)
        change(changed)
        record_control(rows, name,
            lambda changed=changed, message=message: expect_failure(
                lambda: verifier.verify(changed, read), ValueError, message))
    need(len(checks) == 14, "closed fourteen actual current-verifier refusal calls")


def profile_package_controls(root, I, logical_input, frontend, read, output, prior_package, rows):
    copied = output / "SOURCE-only-package-candidate"
    need(copied.resolve(strict=True) == copied and not copied.is_symlink(),
         "the actual complete controlled candidate copy")
    destinations = dict(logical_input["package_files"])
    destinations["heptatorch/tensors.py"] = I["programs"]["runtime_candidate"]
    destinations["heptatorch/__init__.py"] = I["programs"]["initializer"]
    destinations["heptatorch/logical_reductions.py"] = I["programs"]["functional"]
    need(len(destinations) == 27 and set(destinations) == set(prior_package["complete_copy_facts"]),
         "all twenty-seven method-tested files precede source profile installation")
    for relative, fact in prior_package["complete_copy_facts"].items():
        need(frontend.whole(copied / relative)[1] == fact,
             "the exact original method-control copied file receipt")
    additions = {
        "heptatorch/" + I["profile_contract"]["qualifier_filename"]: I["programs"]["qualifier"],
        "heptatorch/" + I["profile_contract"]["verifier_filename"]: I["programs"]["package_verifier"],
        "heptatorch/" + I["profile_contract"]["filename"]: I["programs"]["source_profile"],
    }
    need(not (set(destinations) & set(additions)) and len(additions) == 3,
         "three explicit current source profile files without replacing retained package members")
    for relative, pin in sorted(additions.items()):
        path = PurePosixPath(relative)
        need(not path.is_absolute() and path.as_posix() == relative and ".." not in path.parts,
             "closed complete package-relative profile destination")
        frontend.save(copied / relative, read(pin))
    destinations.update(additions)
    before = {}
    for relative, pin in sorted(destinations.items()):
        raw, fact = whole(copied / relative, pin)
        need(raw == read(pin), "entire actual installed source file")
        before[relative] = fact
    need(len(before) == 30 and not frontend.package_namespace() and "torch" not in sys.modules,
         "thirty current source-profile files and a fresh module namespace")
    old_path, primary, imported, removed, details = list(sys.path), None, {}, [], {}
    try:
        sys.path.insert(0, str(copied))
        package = importlib.import_module("heptatorch")
        tensors = sys.modules["heptatorch.tensors"]
        qualifier_name = "heptatorch." + I["profile_contract"]["qualifier_filename"][:-3]
        verifier_name = "heptatorch." + I["profile_contract"]["verifier_filename"][:-3]
        qualifier = importlib.import_module(qualifier_name)
        installed_verifier = importlib.import_module(verifier_name)
        imported = frontend.package_namespace()
        for name, value in imported.items():
            path = Path(value.__file__).absolute()
            relative = path.relative_to(copied).as_posix()
            need(relative in destinations, "actual import belongs to the complete current source profile")
            raw, fact = whole(path, destinations[relative])
            need(raw == read(destinations[relative]), "actual import has its whole current source")
            details[name] = dict(source=destinations[relative], file=fact)
        profile_raw, profile_fact = whole(copied / ("heptatorch/" + I["profile_contract"]["filename"]),
                                          I["programs"]["source_profile"])
        profile = decode(profile_raw)
        need(profile["source_bindings"]["runtime"] == I["programs"]["runtime_candidate"]
             and profile["source_bindings"]["qualifier"] == I["programs"]["qualifier"]
             and profile["native_constructor_enabled"] is False
             and profile["native_admission"] is None and profile["common_build_fixture"] is None
             and qualifier.HELD_REASON == installed_verifier.CONFIG["held_reason"] == HELD_REASON
             and qualifier.SOURCE_PROFILE_SCHEMA == profile["schema"]
             and qualifier.SOURCE_PROFILE_STATUS == profile["status"]
             and package.Runtime is tensors.Runtime and package.Tensor is tensors.Tensor,
             "actual imported package, qualifier and complete profile share the same HELD relation")
        record_control(rows, "complete-current-source-profile-package-custody",
            lambda: dict(complete_file_count=30, complete_imports=details,
                         complete_profile_file=profile_fact, manual_exports_assigned=False,
                         native_constructor_enabled=False))
        accesses = []
        def forbidden(name):
            accesses.append(name)
            raise AssertionError("unexpected held resource or argument access: " + name)
        class Poison:
            def __getattribute__(self, name):
                return forbidden("argument attribute " + name)
            def __fspath__(self):
                return forbidden("argument fspath")
            def __str__(self):
                return forbidden("argument str")
            def __repr__(self):
                return forbidden("argument repr")
            def __bool__(self):
                return forbidden("argument bool")
        poison = Poison()
        def qualifier_held():
            old = qualifier._retained_predicate_native_admit
            qualifier._retained_predicate_native_admit = lambda *args, **kwargs: forbidden("historical native admission")
            try:
                error = expect_failure(
                    lambda: qualifier.admit(poison, poison, poison, poison, poison), RuntimeError, HELD_REASON)
                need(error["message"] == HELD_REASON and not accesses,
                     "the actual installed qualifier refuses before arguments or retained native admission")
                return dict(error=error, inspected_argument_or_resource_count=0,
                            actual_complete_qualifier_called=True, native_admission_called=False)
            finally:
                qualifier._retained_predicate_native_admit = old
        record_control(rows, "held-qualifier-before-argument-or-native-access", qualifier_held)
        def constructor_held():
            names = ("Path", "tempfile", "threading", "os", "sys")
            original = {name: tensors.__dict__[name] for name in names}
            try:
                for name in names:
                    tensors.__dict__[name] = poison
                error = expect_failure(lambda: tensors.Runtime.__init__(
                    poison, poison, dtype_runtime=poison, repository=poison, side=poison, journal=poison),
                    RuntimeError, HELD_REASON)
                need(error["message"] == HELD_REASON and not accesses,
                     "actual complete constructor body refuses before path, journal, system or Owner work")
                return dict(error=error, inspected_argument_or_resource_count=0,
                            actual_complete_constructor_body_entered=True,
                            actual_Runtime_instance_constructed=False, actual_native_Owner_constructed=False,
                            original_constructor_tail_entered=False)
            finally:
                tensors.__dict__.update(original)
        record_control(rows, "held-constructor-before-path-journal-or-Owner-access", constructor_held)
        need(not accesses and "torch" not in sys.modules, "both actual HELD entry points leave the source scope")
    except BaseException as error:
        primary = error
        raise
    finally:
        current = frontend.package_namespace()
        mismatches = [name for name, value in imported.items() if current.get(name) is not value]
        removed = sorted(current, key=lambda name: (name.count("."), name), reverse=True)
        for name in removed:
            del sys.modules[name]
        sys.path[:] = old_path
        try:
            need(not frontend.package_namespace() and not mismatches and sys.path == old_path,
                 "complete current profile namespace cleanup and sys.path restoration")
            for relative, fact in before.items():
                need(whole(copied / relative, destinations[relative])[1] == fact,
                     "all thirty complete source-profile files unchanged after actual imports and guards")
        except BaseException as cleanup:
            if primary is None:
                raise
            primary.add_note("complete current source-profile cleanup also failed: " + repr(cleanup))
    return dict(complete_file_count=30, complete_imports=details, complete_copy_facts=before,
                removed_names=removed, complete_namespace_cleanup=True, sys_path_restored=True,
                actual_complete_constructor_body_entered=True, actual_Runtime_instance_constructed=False,
                actual_native_Owner_constructed=False, original_constructor_tail_entered=False)


def validate_tracked_report(report, tracked_input):
    need(report["schema"] == "heptatorch.tracked-metadata-owner-preservation.actual-source-admission.v1"
         and report["status"] == "PASS_ACTUAL_TRACKED_METADATA_OWNER_CPYTHON_SOURCE_ONLY"
         and report["source_input"] == FIXED["tracked_input"]
         and report["primary_present"] is False and report["complete_retention_errors"] == [],
         "complete successful same-job tracked source report")
    expected = tracked_input["source_contract"]
    rows = report["complete_classifier_source_controls"]
    need(len(rows) == report["source_classifier_control_count"] == expected["source_classifier_controls"] == 277
         and len({row["name"] for row in rows}) == 277
         and all(row["status"] == "PASS" and row["helper_replies_are_explicit_fixtures"] is True
                 and row["native_Owner_observed"] is False and row["HIA_compiler_executed"] is False
                 and row["native_executed"] is False and row["Torch_executed"] is False for row in rows)
         and sum(row["selected"] == "preserve" for row in rows) == report["source_classifier_positive_count"] == 97
         and sum(row["selected"] == "commit" for row in rows) == report["source_classifier_fallback_count"] == 180,
         "all277 actual current source-interpreter fixtures and explicit non-native scope")
    prior = (("complete_predecessor_classifier_source_controls", "predecessor_source_classifier_control_count", 76),
             ("complete_f64_predecessor_classifier_source_controls", "f64_predecessor_source_classifier_control_count", 106),
             ("complete_floating_predecessor_classifier_source_controls", "floating_predecessor_source_classifier_control_count", 193))
    for field, count, size in prior:
        population = report[field]
        need(len(population) == report[count] == size
             and len({row["name"] for row in population}) == size
             and all(row["status"] == "PASS" and row["native_executed"] is False
                     and row["Torch_executed"] is False for row in population),
             "the entire original predecessor source population " + field)
    need(report["actual_parent_all375_control_rows_replayed"] is True
         and report["portable_rejection_control_count"] == len(report["complete_portable_rejections"]) == 14
         and report["original_plan_pin_boundary_control_count"] ==
             len(report["complete_original_plan_pin_boundary_controls"]) == 10
         and len(report["complete_unit_routes"]) == 64 and report["unchanged_units"] == 63
         and report["complete_defined_functions"] == 4047 and report["complete_exported_functions"] == 4030
         and report["explicit_domain_migration_count"] == len(report["complete_explicit_domain_migrations"]) == 13
         and report["floating_parent_domain_migration_count"] ==
             len(report["complete_floating_parent_domain_migrations"]) == 6,
         "complete strict original HIA-source structure and explicit versioned domains")
    context = report["complete_tracked_metadata_semantic_context"]
    selector = context["complete_tracked_recipe_selection_controls"]
    need(len(context["complete_HIA_providers"]) == 17
         and len(context["complete_unchanged_Owner_blocks"]) == 20
         and len(context["complete_current_public_methods"]) == 2
         and context["original_recipes"] == 49 and context["original_cases"] == 147
         and len(context["complete_tracked_prefix_recipes"]) == 8
         and len(context["complete_tracked_recipes"]) == 3
         and len(context["retained_any_all_refusal_names"]) == 6
         and context["tracked_recipe_selection_control_count"] == len(selector) == 3
         and [row["name"] for row in selector] == [
             "actual-eight-prefix-and-three-exact-invalid-recipes",
             "original-broad-prefix-mismatch-reproduced", "changed-valid-prefix-name-refused"]
         and all(row["status"] == "PASS" for row in selector)
         and context["actual_metadata_or_logical_call"] is False
         and context["whole_call_refusal_qualification"] is False,
         "complete corrected8-to3 selector and all original source recipe evidence")
    expected_pins = {pin["path"]: pin for pin in tracked_input["files"]}
    actual_pins = [row["pin"] for row in report["complete_source_inputs"]]
    need(len(expected_pins) == len(actual_pins) == report["complete_source_input_count"] == 144
         and len({pin["path"] for pin in actual_pins}) == 144
         and {pin["path"]: pin for pin in actual_pins} == expected_pins
         and report["compiled_python_inputs"] ==
             [pin for pin in tracked_input["files"] if pin["path"].endswith(".py")]
         and report["compiled_python_input_count"] == len(report["compiled_python_inputs"]) == 23,
         "every original tracked source input and complete Python compilation remains bound")
    for name in ("actual_CPython", "actual_HIA_source_control_flow_interpreted",
                 "original_Bool_I64_value98_domain_unchanged",
                 "original_trial_execution_and_complete_byte_equality_unchanged",
                 "legitimate_refresh_changes_may_still_change_Owner"):
        need(report[name] is True, "required actual source-only property " + name)
    for name in ("actual_HIA_compiler", "actual_native", "actual_Torch", "full_PyTorch_qualification",
                 "native_qualification_granted", "public_whole_call_refusal_qualification"):
        need(report[name] is False, "no native or full-call qualification from source fixtures " + name)
    return dict(status=report["status"], current_classifier_controls=277, current_preserve_controls=97,
                current_commit_controls=180, original_parent_classifier_controls=[76, 106, 193],
                original_parent_control_rows=375, portable_rejections=14, plan_pin_controls=10,
                complete_units=64, unchanged_non_owner_units=63, complete_definitions=4047,
                complete_exports=4030, current_domain_migrations=13, prior_domain_migrations=6,
                semantic_provider_functions=17, unchanged_Owner_blocks=20, preserved_public_methods=2,
                original_recipes=49, original_cases=147, tracked_prefix_recipes=8, selected_refusal_recipes=3,
                selector_controls=3, complete_tracked_source_inputs=144, complete_tracked_Python_inputs=23,
                actual_HIA_source_control_flow_interpreted=True, actual_HIA_compiler=False,
                actual_native=False, actual_Torch=False, public_whole_call_refusal_qualification=False,
                legitimate_refresh_changes_may_still_change_Owner=True)


def run_tracked_source(root, read, output):
    tracked = source_module(read, FIXED["tracked_controls"], "logical_tracked_complete_original_HIA_source")
    tracked_input = decode(read(FIXED["tracked_input"]))
    directory = output / "tracked-owner-source"
    directory.mkdir(exist_ok=False)
    result = tracked.verify(root, FIXED["tracked_input"], external_bind=read, controls=True, output=directory)
    summary = validate_tracked_report(result, tracked_input)
    encoded = encode(result)
    need(len(encoded) <= LOCAL_REPORT_LIMIT, "bounded complete same-job tracked source report")
    report_path = directory / "source-report.json"
    fact = write(report_path, result)
    raw, after = whole(report_path, fact["identity"], LOCAL_REPORT_LIMIT)
    need(raw == encoded and after == fact, "whole same-helper tracked report retention")
    need(validate_tracked_report(decode(raw), tracked_input) == summary,
         "all original/current tracked gates repeated on the complete saved report")
    supplemental = []
    need(set(result["complete_saved_outputs"]) == {
        "main-graph.json", "probe-graph.json", "owner-probe-inverse.json",
        "original-probe-inverse.json", "structure-SSA.json", "typed-calls.json"},
         "all six complete original tracked source supplemental outputs")
    for name, pin in sorted(result["complete_saved_outputs"].items()):
        need(pin["path"] == name and "/" not in name, "exact original supplemental filename")
        unused, physical_fact = whole(directory / name, pin)
        supplemental.append(dict(name=name, file=physical_fact))
    summary_fact = write(directory / "gate-summary.json", summary)
    return dict(complete_report=fact, complete_summary=summary, complete_summary_file=summary_fact,
                complete_supplemental_outputs=supplemental, invoked_original_verify=True,
                actual_HIA_compiler=False, actual_native=False, actual_Torch=False)


def physical_source_controls(output, frontend):
    directory = output / "physical-source-controls"
    directory.mkdir(exist_ok=False)
    path = directory / "complete.txt"
    original = b"complete original logical tracked SOURCE fixture\n"
    frontend.save(path, original)
    raw, before = whole(path, identity(original))
    need(raw == original and whole(path, identity(original))[1] == before,
         "same-helper full real-file physical identity")
    path.write_bytes(original + b"changed\n")
    need(whole(path)[1] != before, "a changed complete real file is not its original physical receipt")
    changed_error = expect_failure(lambda: whole(path, identity(original)), ValueError,
                                   "complete declared byte count")
    link = directory / "source-symlink"
    link.symlink_to(path)
    link_error = expect_failure(lambda: whole(link), ValueError, "canonical regular whole file")
    return [dict(name="complete-real-file-change-is-refused", status="PASS", complete_error=changed_error),
            dict(name="actual-source-symlink-is-refused", status="PASS", complete_error=link_error)]


def top_regions(raw):
    tree, lines = ast.parse(raw), raw.splitlines(keepends=True)
    nodes = [node for node in tree.body if isinstance(node, (ast.FunctionDef, ast.ClassDef))]
    output = {}
    for number, node in enumerate(nodes):
        start = min([node.lineno] + [item.lineno for item in getattr(node, "decorator_list", [])]) - 1
        if number + 1 < len(nodes):
            following = nodes[number + 1]
            stop = min([following.lineno] +
                       [item.lineno for item in getattr(following, "decorator_list", [])]) - 1
        else:
            stop = len(lines)
        need(node.name not in output, "unique actual top-level source definition")
        output[node.name] = b"".join(lines[start:stop])
    return output


def verify_retained_custody(read, current):
    parent = top_regions(read(FIXED["custody_parent"]))
    candidate = top_regions(current)
    names = ("need", "identity", "wanted", "decode", "encode", "physical", "whole", "write",
             "error_record", "Inputs", "SourceInterrupted", "interrupt")
    rows = []
    for name in names:
        need(parent[name] == candidate[name], "whole retained physical/JSON/source helper " + name)
        rows.append(dict(name=name, **identity(parent[name])))
    return dict(parent=FIXED["custody_parent"], complete_preserved_regions=rows,
                complete_preserved_region_count=len(rows), duplicate_JSON_keys_rejected=True,
                exact_whole_EOF_physical_stability_and_rechecks_preserved=True)


def validate_complete_report(report, I, read, output):
    need(report["schema"] == REPORT_SCHEMA and report["status"] == PASS_STATUS
         and report["primary_present"] is False and report["complete_cleanup_errors"] == [],
         "complete current SOURCE success with no primary or cleanup failure")
    need(report["method_control_count"] == len(report["method_controls"]) == 322
         and [row["name"] for row in report["method_controls"]] == I["method_source_control_names"]
         and all(row["status"] == "PASS" for row in report["method_controls"])
         and report["composition_control_count"] == len(report["composition_controls"]) == 18
         and [row["name"] for row in report["composition_controls"]] == I["composition_source_control_names"]
         and all(row["status"] == "PASS" for row in report["composition_controls"])
         and report["composition_positive_controls"] == 4
         and report["composition_rejection_controls"] == 14,
         "all actual original and current controls, whole names/order/results")
    need(report["report_json_boundary_control_count"] == len(report["report_json_boundary_controls"]) == 7
         and [row["name"] for row in report["report_json_boundary_controls"]]
             == list(REPORT_JSON_BOUNDARY_CONTROL_NAMES)
             == I["report_json_boundary_control_names"]
         and all(row["status"] == "PASS" for row in report["report_json_boundary_controls"]),
         "all seven actual original-producer report boundary controls")
    boundary_file = report["report_json_boundary_report"]
    boundary_raw, boundary_fact = whole(output / "report-json-boundary-controls/report.json",
                                        boundary_file["identity"], LOCAL_REPORT_LIMIT)
    boundary = decode(boundary_raw)
    need(boundary_fact == boundary_file
         and boundary["schema"] == "heptatorch.logical-tracked.report-json-boundary-controls.v1"
         and boundary["status"] == "PASS_ORIGINAL_PRODUCER_STRICT_REPORT_BOUNDARY_SOURCE_CONTROLS"
         and boundary["control_count"] == 7
         and boundary["controls"] == report["report_json_boundary_controls"]
         and boundary["original_writer_unchanged"] is True
         and boundary["source_only"] is boundary["actual_CPython"] is boundary["actual_file_IO"] is True
         and boundary["actual_native"] is boundary["actual_Torch"] is boundary["native_qualification_granted"] is False,
         "whole same-job original-producer boundary report and physical receipt")
    tuple_count = 0
    for index, row in enumerate(report["method_controls"] + report["composition_controls"]):
        boundary = row["report_json_boundary"]
        need(boundary["schema"] == "heptatorch.source-report-json-details.v1"
             and boundary["producer_value_mutated"] is False
             and boundary["only_exact_builtin_tuples_converted"] is True
             and decode(encode(row["details"])) == row["details"],
             "every successful action result has the explicit strict JSON report boundary")
        for converted in boundary["tuple_fields"]:
            need(set(converted) == {"path", "source_type", "json_type", "length"}
                 and type(converted["path"]) is list
                 and all(type(part) in (str, int) for part in converted["path"])
                 and converted["source_type"] == "tuple" and converted["json_type"] == "array"
                 and type(converted["length"]) is int and converted["length"] >= 0,
                 "complete typed tuple-conversion report receipt")
        if index < len(report["method_controls"]):
            tuple_count += len(boundary["tuple_fields"])
    need(report["method_report_tuple_field_count"] == tuple_count and tuple_count > 0,
         "actual inherited method controls exercised the tuple-valued report producer")
    need(report["complete_source_input_count"] == len(I["files"])
         and report["complete_Python_source_count"] == I["complete_fixed_Python_file_count"]
         and report["complete_compiled_inputs"] ==
             [pin for pin in I["files"] if pin["path"].endswith(".py")]
         and report["complete_fixed_inputs_after"] == report["complete_fixed_inputs_before"]
         and report["complete_retained_custody"]["complete_preserved_region_count"] == 12,
         "all current source custody and complete compilation")
    need(len(report["packages"]) == report["whole_package_import_controls"] == 3
         and [len(row["complete_copy_facts"]) for row in report["packages"]] == [26, 27, 30]
         and all(row["complete_namespace_cleanup"] is True and row["sys_path_restored"] is True
                 for row in report["packages"])
         and report["complete_current_source_relations"]["unchanged_complete_runtime_declarations"] == 213
         and report["complete_current_source_relations"]["complete_unit_count"] == 64
         and report["complete_current_source_relations"]["unchanged_non_owner_unit_count"] == 63,
         "full package import cleanup and exact composed source relation")
    need(report["real_file_source_controls"] == len(report["real_file_controls"]) == 2
         and all(row["status"] == "PASS" for row in report["real_file_controls"])
         and report["original_bounded_emitter_controls"] == 2
         and report["complete_emitter_control_report"]["value"]["passed_controls"] == 2,
         "actual complete-file custody and unchanged bounded emission controls")
    tracked_file = report["fresh_tracked_owner_source"]["complete_report"]
    tracked_path = output / "tracked-owner-source/source-report.json"
    raw, fact = whole(tracked_path, tracked_file["identity"], LOCAL_REPORT_LIMIT)
    need(fact == tracked_file, "same complete tracked report physical receipt at the final gate")
    summary = validate_tracked_report(decode(raw), decode(read(FIXED["tracked_input"])))
    need(summary == report["fresh_tracked_owner_source"]["complete_summary"],
         "the final gate independently rereads every tracked source result")
    for name in ("source_only", "actual_CPython", "actual_file_IO",
                 "actual_HIA_source_control_flow_interpreted", "current_constructor_and_qualifier_are_HELD",
                 "actual_complete_constructor_body_entered", "complete_source_namespace_cleanup"):
        need(report[name] is True, "required SOURCE scope " + name)
    for name in ("actual_native", "actual_Torch", "actual_HIA_compiler",
                 "actual_Runtime_instance_constructed", "actual_Tensor_constructor_called",
                 "actual_native_Owner_constructed", "native_qualification_granted",
                 "public_whole_call_refusal_Owner_equality_qualified", "full_PyTorch_qualification",
                 "old_image_qualification_transferred", "registry_or_VERIFIERS_modified",
                 "current_F64_only_pipeline_modified"):
        need(report[name] is False, "forbidden qualification transfer " + name)
    need(report["required_common_build_fixture"] is None and report["required_actual_native_admission"] is None,
         "missing tracked native build and complete admission remain explicit")


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--repository", type=Path, required=True)
    parser.add_argument("--input", type=Path, required=True)
    parser.add_argument("--input-sha256", required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    root, output, input_path = args.repository.absolute(), args.output.absolute(), args.input.absolute()
    need(root.resolve(strict=True) == root and Path.cwd().resolve() == root,
         "exact current repository and working directory")
    need(input_path == root / (PREFIX + "fixture-input.json"), "one current source fixture path")
    need(output.resolve() == output and not output.exists() and not output.is_symlink()
         and root != output and root not in output.parents,
         "new canonical SOURCE output outside the repository")
    output.mkdir(parents=True)
    signal.signal(signal.SIGTERM, interrupt)
    report = dict(schema=REPORT_SCHEMA, status="RUNNING", method_controls=[], composition_controls=[],
        packages=[], complete_compiled_inputs=[], complete_cleanup_errors=[], primary_present=False,
        source_only=True, actual_CPython=True, actual_file_IO=True,
        actual_HIA_source_control_flow_interpreted=False,
        source_transport_replies_are_explicit_fixtures=True,
        controlled_tensor_method_ast_executed=False, current_constructor_and_qualifier_are_HELD=True,
        actual_complete_constructor_body_entered=False, actual_Runtime_instance_constructed=False,
        actual_Tensor_constructor_called=False, actual_native_Owner_constructed=False,
        actual_native=False, actual_Torch=False, actual_HIA_compiler=False,
        native_qualification_granted=False, public_whole_call_refusal_Owner_equality_qualified=False,
        full_PyTorch_qualification=False, old_image_qualification_transferred=False,
        registry_or_VERIFIERS_modified=False, current_F64_only_pipeline_modified=False,
        required_common_build_fixture=None, required_actual_native_admission=None,
        complete_source_namespace_cleanup=False)
    primary, inputs, input_fact, I, read = None, None, None, None, None
    try:
        need(sys.implementation.name == "cpython" and sys.version_info[:2] == (3, 12)
             and sys.platform == "linux" and os.uname().machine == "x86_64"
             and not sys.flags.optimize and __debug__ and sys.flags.isolated == 1
             and sys.flags.no_site == 1 and sys.dont_write_bytecode and "torch" not in sys.modules,
             "actual isolated unoptimized CPython3.12 Linux x86_64 without site or bytecode writes")
        input_raw, input_fact = whole(input_path)
        need(input_fact["identity"]["sha256"] == args.input_sha256, "caller-bound complete fixture")
        I = decode(input_raw)
        need(I["schema"] == SCHEMA and I["status"] == "SOURCE_ONLY_NATIVE_CONSTRUCTION_HELD",
             "exact current source-only composition fixture")
        registry = {}
        for pin in I["files"]:
            pin = checked_pin(pin)
            need(pin["path"] not in registry, "one declared current input per physical path")
            registry[pin["path"]] = pin
        need(len(registry) == I["complete_fixed_file_count"]
             and sum(path.endswith(".py") for path in registry) == I["complete_fixed_Python_file_count"],
             "complete source input and Python populations")
        inputs = Inputs(root)
        def declared_read(pin):
            pin = checked_pin(pin)
            need(registry.get(pin["path"]) == pin, "one exact declared physical input")
            return inputs.read(pin)
        read = declared_read
        for role in ("package_verifier", "source_profile", "emitter"):
            fixed_role = {"package_verifier": "verifier", "source_profile": "source_profile", "emitter": "emitter"}[role]
            need(I["programs"][role] == FIXED[fixed_role], "exact complete current SOURCE executable/profile role")
        self_pin = I["programs"]["source_controls"]
        need(self_pin["path"] == SELF_PATH and Path(__file__).absolute() == root / SELF_PATH,
             "actual current source entry")
        for pin in I["files"]:
            raw = read(pin)
            if pin["path"].endswith(".py"):
                compile(raw, pin["path"], "exec", dont_inherit=True, optimize=0)
                report["complete_compiled_inputs"].append(pin)
        report["complete_input_identity"] = input_fact["identity"]
        report["complete_fixed_inputs_before"] = copy.deepcopy(inputs.rows)
        report["complete_retained_custody"] = verify_retained_custody(read, read(self_pin))
        verifier = source_module(read, FIXED["verifier"], "logical_tracked_current_complete_verifier")
        relation = verifier.verify(I, read)
        report["complete_current_source_relations"] = relation
        record_control(report["composition_controls"], "whole-existing-canonical-and-current-composition",
                       lambda: relation)
        historical_gate = decode(read(verifier.CONFIG["fixed"]["tracked_gate"]))
        need(historical_gate["status"] == "PASS_ACTUAL_TRACKED_METADATA_OWNER_CPYTHON_SOURCE_ONLY"
             and historical_gate["actual_ordinal"] == 115 and historical_gate["source_only"] is True
             and historical_gate["actual_native"] is historical_gate["actual_Torch"] is False
             and historical_gate["full_PyTorch_qualification"] is False
             and historical_gate["whole_call_refusal_qualification"] is False,
             "the historical tracked gate is a source prerequisite, never native evidence")
        report["historical_tracked_gate_only"] = historical_gate
        report["historical_gate_full_report_body_read_by_this_program"] = False
        logical_input = decode(read(FIXED["logical_input"]))
        frontend = source_module(read, FIXED["logical_controls"], "logical_tracked_original_full_frontend_controls")
        boundary = report_json_boundary_controls(output, read(FIXED["logical_controls"]))
        report["report_json_boundary_controls"] = boundary["controls"]
        report["report_json_boundary_report"] = boundary["complete_report"]
        need(logical_input["method_source_control_count"] == 322
             and I["method_source_control_names"] == logical_input["method_source_control_names"],
             "all original fixed322 method controls")
        method_input = copy.deepcopy(logical_input)
        method_input["programs"]["runtime_candidate"] = I["programs"]["runtime_candidate"]
        record = lambda name, action: record_control(report["method_controls"], name, action)
        report["packages"].append(frontend.run_package(root, method_input, read, output,
                                                       candidate=False, record=record))
        candidate_package = frontend.run_package(root, method_input, read, output, candidate=True, record=record)
        report["packages"].append(candidate_package)
        need(len(report["method_controls"]) == 322
             and [row["name"] for row in report["method_controls"]] == I["method_source_control_names"]
             and all(row["status"] == "PASS" for row in report["method_controls"]),
             "all150 retained predicate and172 logical exact-method controls on the final candidate")
        report["controlled_tensor_method_ast_executed"] = True
        report["packages"].append(profile_package_controls(
            root, I, logical_input, frontend, read, output, candidate_package, report["composition_controls"]))
        report["actual_complete_constructor_body_entered"] = True
        composition_refusals(I, verifier, read, report["composition_controls"])
        need(len(report["composition_controls"]) == 18
             and [row["name"] for row in report["composition_controls"]] == I["composition_source_control_names"]
             and all(row["status"] == "PASS" for row in report["composition_controls"]),
             "all current source/profile/HELD controls")
        report["fresh_tracked_owner_source"] = run_tracked_source(root, read, output)
        report["actual_HIA_source_control_flow_interpreted"] = True
        report["real_file_controls"] = physical_source_controls(output, frontend)
        emitter = source_module(read, FIXED["emitter"], "logical_tracked_original_bounded_emitter")
        emitter.controls(output)
        emitter_raw, emitter_fact = whole(output / "emitter-source-controls/report.json", limit=LOCAL_REPORT_LIMIT)
        emitter_report = decode(emitter_raw)
        need(emitter_report["status"] == "PASS_ACTUAL_TWO_BOUNDED_FULL_FILE_EMITTER_SOURCE_CONTROLS"
             and emitter_report["passed_controls"] == 2 and emitter_report["actual_native"] is False
             and emitter_report["actual_Torch"] is False,
             "two complete unchanged original real-file emission controls")
        report["complete_emitter_control_report"] = dict(fact=emitter_fact, value=emitter_report)
        report["complete_fixed_inputs_after"] = inputs.recheck()
        need(report["complete_fixed_inputs_after"] == report["complete_fixed_inputs_before"]
             and whole(input_path)[1] == input_fact and not frontend.package_namespace()
             and "torch" not in sys.modules, "complete source/input/namespace retention")
        report.update(status=PASS_STATUS, method_control_count=322, retained_predicate_method_controls=150,
            logical_method_controls=172, any_method_controls=86, all_method_controls=86,
            composition_control_count=18, composition_positive_controls=4, composition_rejection_controls=14,
            whole_package_import_controls=3, real_file_source_controls=2, original_bounded_emitter_controls=2,
            report_json_boundary_control_count=7,
            method_report_tuple_field_count=sum(len(row["report_json_boundary"]["tuple_fields"])
                                               for row in report["method_controls"]),
            complete_source_input_count=len(registry),
            complete_Python_source_count=len(report["complete_compiled_inputs"]),
            all_declared_Python_fully_compiled=True, complete_source_namespace_cleanup=True)
        validate_complete_report(report, I, read, output)
    except BaseException as error:
        primary = error
        report.update(status="FAIL_LOGICAL_TRACKED_SOURCE", primary_present=True,
                      complete_primary=error_record(error))
        if inputs is not None:
            try:
                report["complete_fixed_inputs_after"] = inputs.recheck()
            except BaseException as cleanup:
                report["complete_cleanup_errors"].append(error_record(cleanup))
        if input_fact is not None:
            try:
                need(whole(input_path)[1] == input_fact, "complete fixture unchanged on failure")
            except BaseException as cleanup:
                report["complete_cleanup_errors"].append(error_record(cleanup))
    encoded = encode(report)
    need(len(encoded) <= LOCAL_REPORT_LIMIT, "bounded complete current SOURCE report")
    final_fact = write(output / "source-report.json", report)
    saved, saved_fact = whole(output / "source-report.json", final_fact["identity"], LOCAL_REPORT_LIMIT)
    need(saved == encoded and saved_fact == final_fact, "entire final source report and physical fact")
    if primary is None:
        try:
            retained = decode(saved)
            validate_complete_report(retained, I, read, output)
            need(inputs.recheck() == report["complete_fixed_inputs_before"] and whole(input_path)[1] == input_fact,
                 "all fixed inputs remain unchanged after the complete final gate")
            gate = dict(schema="heptatorch.public-logical-reductions.tracked-owner-source-gate.v1",
                status=PASS_STATUS, complete_report=final_fact, source_only=True, actual_CPython=True,
                whole_same_job_main_and_tracked_reports_read=True, method_controls=322,
                retained_predicate_controls=150, logical_controls=172, composition_controls=18,
                composition_positive_controls=4, composition_rejection_controls=14,
                whole_package_imports=3, real_file_controls=2, original_emitter_controls=2,
                report_json_boundary_controls=7,
                report_json_boundary_report=report["report_json_boundary_report"],
                method_report_tuple_field_count=report["method_report_tuple_field_count"],
                original_parent_classifier_controls=[76, 106, 193], tracked_classifier_controls=277,
                tracked_preserve_controls=97, tracked_commit_controls=180, selector_controls=3,
                portable_rejections=14, plan_pin_controls=10, complete_unit_count=64,
                complete_fixed_inputs=len(I["files"]), compiled_Python=report["complete_Python_source_count"],
                current_constructor_and_qualifier_are_HELD=True, actual_Runtime_instance_constructed=False,
                actual_native_Owner_constructed=False, actual_native=False, actual_Torch=False,
                actual_HIA_compiler=False, native_qualification_granted=False,
                public_whole_call_refusal_Owner_equality_qualified=False, full_PyTorch_qualification=False,
                primary_present=False)
            write(output / "gate-summary.json", gate)
        except BaseException as error:
            write(output / "gate-error.json", dict(status="FAIL_FINAL_SOURCE_GATE", complete_error=error_record(error)))
            raise
    print(json.dumps(dict(schema=REPORT_SCHEMA, status=report["status"], source_only=True,
                          primary_present=report["primary_present"], actual_native=False, actual_Torch=False),
                     sort_keys=True), flush=True)
    return 0 if primary is None and report["status"] == PASS_STATUS else 1


if __name__ == "__main__":
    raise SystemExit(main())
