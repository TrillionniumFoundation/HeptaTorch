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

PREFIX = "continuation/public_tensor_logical_reductions_v1/tracked-owner-native-composition-v1/complete-program-table-repair-v1/"
SELF_PATH = PREFIX + "source_controls.py"
SCHEMA = "heptatorch.public-logical.complete-native-canonical-fixture.v1"
REPORT_SCHEMA = "heptatorch.public-logical.canonical-admission-source.v1"
PASS_STATUS = "PASS_ACTUAL_COMPLETE_LOGICAL_CANONICAL_SOURCE_ONLY"
HELD_REASON = "HELD: current logical/tracked canonical SOURCE, whole reports, two-cold build and native admission are required"
LOCAL_REPORT_LIMIT = 16 * 1024 * 1024
REPORT_JSON_BOUNDARY_CONTROL_NAMES = ["original-frontend-tuple-producer-rejected-by-unchanged-writer","explicit-details-boundary-preserves-producer-and-complete-readback","actual-record-control-normalizes-only-report-details","non-string-object-keys-refused","non-JSON-values-refused","nonfinite-report-values-refused","cyclic-report-values-refused"]
FIXED = json.loads(r'''{"verifier":{"path":"continuation/public_tensor_logical_reductions_v1/tracked-owner-native-composition-v1/complete-program-table-repair-v1/package_verifier.py","blob_sha":"1db14a8668a289e0eaa2462881a9128ed6e0ccf3","bytes":46866,"sha256":"78ae6677a8b3e6f9cfb698ad0cc6259716f63d1efb0ee41a5542991337242020"},"logical_input":{"path":"continuation/public_tensor_logical_reductions_v1/frontend-source-v1/source-input.json","blob_sha":"0aa7fd0e62f8a60e88a7c1a81d7e7423fa37366c","bytes":58013,"sha256":"1fd05a646a7db344de2814c97b0d2ebab910cd763e9ca11a50f88ac79e4d386b"},"logical_controls":{"path":"continuation/public_tensor_logical_reductions_v1/frontend-source-v1/source_controls.py","blob_sha":"d4b62a7ada18788386a1535bf20f7a491690bdab","bytes":60796,"sha256":"c02bf91b8fe3725ecad0ff2da49e0b711677de7d2e402f3050cb688cb21d02ca"},"tracked_input":{"path":"continuation/public_tensor_4019_reductions_union_v1/tracked-metadata-owner-preservation-v1/source-input.json","blob_sha":"df7cf8eca15cf682360f3ff5b2a7a6ae1a345935","bytes":66185,"sha256":"275eb341aa7a01b42a7397c2b01458a974ed67947c759e9d0e4de157bf38f8cf"},"tracked_controls":{"path":"continuation/public_tensor_4019_reductions_union_v1/tracked-metadata-owner-preservation-v1/source_controls.py","blob_sha":"7402a299aa3dd76cd7d3143f1cea1d48c886e115","bytes":94432,"sha256":"6d8c944e29080056a78b65c1310922233bcf6ff1d110e4e7734bf346e3b7e3f7"},"emitter":{"path":"continuation/f64_permute_gradient_layout_v1/owned-leaf-native-v1/emit_complete_outputs.py","blob_sha":"d45fe0ba7ca6e6c13ba38c7c9c1bd94924c44433","bytes":16093,"sha256":"337c3e7d3a3abf478b73aef1b91417fa8d243474f0e5489a9439eaa9f48c2e72"},"source_profile":{"path":"continuation/public_tensor_logical_reductions_v1/tracked-owner-native-composition-v1/complete-program-table-repair-v1/source-profile.json","blob_sha":"19e05b096a833ab3bf53f7c055df47b22ca261e9","bytes":6741,"sha256":"45bf9b4815dd689132fc45b0bd37140c5ce99cd4fa17b43e95944241955c056e"},"custody_parent":{"path":"continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/collector-source/source_collectors.py","blob_sha":"c60d04c84283b7b0da9168734f24249d58cea225","bytes":102560,"sha256":"d7d7060d97d337924829b04d584dbcf05f4deba35fe70df9bb2d7a1bf98cbd0e"},"held_parent_fixture":{"path":"continuation/public_tensor_logical_reductions_v1/tracked-owner-native-composition-v1/canonical/fixture-input.json","blob_sha":"2c4352749a84926eced3e69da9ef90f3e264e4c1","bytes":425870,"sha256":"dbb4f679a2f0998a0c287a20522ef5e01cd8eedcd6f11bb3860740aff6829ce1"},"held_parent_component":{"path":"continuation/public_tensor_logical_reductions_v1/tracked-owner-native-composition-v1/canonical/runtime-loading-component.json","blob_sha":"61c44029641566736c8ac997c0c302b67cb6c0e5","bytes":138659,"sha256":"ed01bc4a6ff1d0b1ae606ef589c96055e708dd5872614a257325588cd9b3c810"},"held_parent_guards":{"path":"continuation/public_tensor_logical_reductions_v1/tracked-owner-native-composition-v1/canonical/source_controls.py","blob_sha":"6287783f5393a2a5039dacca2ecd9041aa1d95f3","bytes":22835,"sha256":"d4780d967b70605fad23997d9e8d47b4e16ac0df72a82d83df68531af943cd92"},"current_stage":{"path":"continuation/public_tensor_logical_reductions_v1/tracked-owner-native-composition-v1/complete-program-table-repair-v1/stage_public_package.py","blob_sha":"5f2349488eff02804bf7451743fdd8e36e4384c3","bytes":37535,"sha256":"a79867fd2d7d04155ed67d6b4b4baabbc866c5bfd8374616e687ca9673ba6ffa"},"source_contract":{"path":"continuation/public_tensor_logical_reductions_v1/tracked-owner-native-composition-v1/complete-program-table-repair-v1/source-control-contract.json","blob_sha":"ca4add4b2390af51003e3b2ad8add09c6022ec32","bytes":31904,"sha256":"e7c8e61506e988475644ae70c2e1f33bca168d84bf4ec30d8339f269d1212b9f"},"original_source_controls":{"path":"continuation/public_tensor_logical_reductions_v1/tracked-owner-composition-v1/source_controls.py","blob_sha":"06a9da4686db49517d9ce571e3a87d8b4a034703","bytes":62605,"sha256":"012d254ab23d7edfe3d77daa7fb6d0e8cd4bd8da4019ca469c3942d0dab0a2b5"},"original_logical_verifier":{"path":"continuation/public_tensor_logical_reductions_v1/tracked-owner-composition-v1/package_verifier.py","blob_sha":"13eb5ab15e9ee1e1cacc4b2d15a992836734f813","bytes":27144,"sha256":"6ae9ccd68fa7cf94a8fb2bcc0c40c5e4482ae788405180498804336f73447066"},"finite_driver":{"path":"continuation/public_tensor_logical_reductions_v1/native-qualification-v1/driver.py","blob_sha":"fbf4d4b3625c09ed2d82b8c893d86d1896832ca1","bytes":56418,"sha256":"37f7addc15b2b5c73f4c09fdb92dff2e8b7b6f1a76df1bef605a97a062a27ab1"},"finite_binding":{"path":"continuation/public_tensor_logical_reductions_v1/native-qualification-v1/binding_contract.py","blob_sha":"d95d64ea43e8a04eb3193202f43403d5cafb60e0","bytes":6107,"sha256":"885603fa5317977515d4c2d2370803b67af5c3f60e47c53061ad2f98116da49b"},"current_native_activation":{"path":"continuation/public_tensor_logical_reductions_v1/tracked-owner-native-composition-v1/native-admission-v1/activation_guard.py","blob_sha":"7c66722e130a8bdc28ec499de643fb4f1b91290b","bytes":30943,"sha256":"0a13d9d2127e06db6b9ad6214669168f6597d56135565b85e4703a2cfd2b69e8"},"current_native_build_fixture":{"path":"continuation/public_tensor_logical_reductions_v1/tracked-owner-common-v1/native-active-v1/fixture-input.json","blob_sha":"419b907a996a2b43577257c503d9f85068853094","bytes":327841,"sha256":"b64e270faa2b7a8ccef115f4b9588823ed2b16e6bc657ae276e925252925a52e"},"current_source_predecessor":{"path":"continuation/public_tensor_logical_reductions_v1/tracked-owner-native-composition-v1/canonical-admission-source-v1/fixture-input.json","blob_sha":"1e9bbf9886de5fdf1918fcf41ce4cd224a27bae3","bytes":479277,"sha256":"d574532cff05b2caa5966bac6b89abcee04c211bec89bb772eb73a65d24e4821"}}''')
EMPTY_ORIGINAL_PIN = json.loads(r'''{"path":"continuation/public_tensor_logical_reductions_v1/native-qualification-v1/ancestry/half264/inputs/e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855.bin","blob_sha":"e69de29bb2d1d6434b8b29ae775ad8c2e48c5391","bytes":0,"sha256":"e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855"}''')
SOURCE_BOUNDARY_CONFIG = json.loads(r'''{"fixed":{"logical_runtime":{"path":"continuation/public_tensor_logical_reductions_v1/tracked-owner-native-composition-v1/canonical/candidate-tensors.py","blob_sha":"cda5e878b2c743b29828ea2b4b15d4a11703b1d4","bytes":165016,"sha256":"3850ac3e4bbd17148a6121e4f1493cdd582722dba905704a70261eb3131d448e"},"parent_qualifier":{"path":"continuation/public_tensor_logical_reductions_v1/tracked-owner-native-composition-v1/canonical/candidate_admission.py","blob_sha":"580c91a23fd153cdbc3b6f2dce82f10c204b5e24","bytes":67620,"sha256":"b672c590033f73192642ab660bce8c8cd1677bee3c0d02cfcdeb21be8c13d53a"},"parent_fixture":{"path":"continuation/public_tensor_logical_reductions_v1/tracked-owner-native-composition-v1/canonical/fixture-input.json","blob_sha":"2c4352749a84926eced3e69da9ef90f3e264e4c1","bytes":425870,"sha256":"dbb4f679a2f0998a0c287a20522ef5e01cd8eedcd6f11bb3860740aff6829ce1"},"parent_units":{"path":"continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/complete-64-unit-inputs.json","blob_sha":"d8aace08b061b94515fd2560d558d4342ca2f03f","bytes":152888,"sha256":"4aa0b3451818dbc48fc43474d297a2a224e0916e6944c9603af60dc736b2c3f4"},"tracked_gate":{"path":"continuation/actual_collector_terminal_recovery_v1/tracked-metadata-owner-source/fcdbb14bfe1fca23a5b24e03410e355a899c235e/actual-source-gate.json","blob_sha":"b2e0e5615911bf91b87a9e71d7d371cdeac32b59","bytes":1846,"sha256":"28ff259f1acec260387b0a4355c82ebba872c491f01df60dd486290b68d2ba64"}},"held_reason":"HELD: current logical/tracked canonical SOURCE, whole reports, two-cold build and native admission are required"}''')
EXPECTED_PROGRAM_NAMES = ["bind_public_package","build","emitter","f32_versioned_suite","functional","gate","initializer","logical_reductions","native_adapter","original_arg_suite","original_mean_driver","original_mean_source_controls","owner_terminal_provenance","package_verifier","prepare","public_api_extension","public_suite","qualifier","runtime_candidate","scalar_behavior_controls","scalar_index_api","scalar_index_native_adapter","source_controls","source_profile","stage_package"]
NATIVE_PUBLIC_ROUTES = ["public11","public_mean","native_union","public4019","f32_mean100","arg164","reductions_union","scalar_index","export_closed_native_union","composition_v2","integer_axis","integer_canonical","isfinite","predicate_extension","logical_reductions","tracked_metadata_owner"]
SOURCE_ANCESTRY_ROUTES = ["public11","mean","native_union","public4019","f32_mean100","arg164","reductions_union","scalar_index","export_closed_native_union","composition_v2","integer_axis","integer_canonical","owner_canonical","isfinite_frontend","isfinite_canonical","predicate_extension","logical_reductions","tracked_metadata_owner"]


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
    need(type(pin["path"]) is str and type(pin["bytes"]) is int
         and (pin["bytes"] > 0 or pin == EMPTY_ORIGINAL_PIN)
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


class CurrentCanonicalSourceVerifier:
    """Strict SOURCE boundary around the unchanged complete canonical verifier."""
    CONFIG = SOURCE_BOUNDARY_CONFIG

    def verify(self, I, read):
        profile = decode(read(FIXED["source_profile"]))
        parent = decode(read(FIXED["held_parent_fixture"]))
        predecessor = decode(read(FIXED["current_source_predecessor"]))
        contract = decode(read(FIXED["source_contract"]))
        need(I["schema"] == SCHEMA and I["status"] == "PENDING_ACTUAL_SOURCE_AND_NATIVE"
             and I["native_constructor_enabled"] is False
             and I["required_common_build_fixture"] is None
             and I["required_actual_native_admission"] is None
             and I["profile_contract"]["old_profile_fallback"] is False
             and I["complete_core_unit_inputs"] == profile["complete_unit_inputs"]
             and I["admitted_composition"] is None and I["native_execution_enabled"] is False,
             "one explicitly HELD source composition")
        for name in ("actual_native", "actual_Torch", "actual_HIA_compiler",
                     "old_image_qualification_transferred", "full_PyTorch_qualification"):
            need(I[name] is False, "no execution or qualification transfer: " + name)
        need(sorted(I["programs"]) == EXPECTED_PROGRAM_NAMES,
             "complete closed set of current executable and profile roles")
        need(I["programs"]["source_profile"] == FIXED["source_profile"],
             "the complete installed source profile")
        expected = {"runtime_candidate": profile["source_bindings"]["runtime"],
                    "qualifier": profile["source_bindings"]["qualifier"],
                    "initializer": profile["source_bindings"]["initializer"],
                    "functional": profile["source_bindings"]["functional"],
                    "logical_reductions": profile["source_bindings"]["functional"],
                    "package_verifier": FIXED["verifier"],
                    "stage_package": FIXED["current_stage"],
                    "emitter": FIXED["emitter"]}
        for role, pin in expected.items():
            need(I["programs"][role] == pin, "exact composed installed role " + role)
        for role, pin in parent["programs"].items():
            if role not in ("runtime_candidate", "qualifier", "stage_package", "source_controls", "package_verifier"):
                need(I["programs"][role] == pin, "entire unchanged inherited program role " + role)
        registry = {}
        for pin in I["files"]:
            checked_pin(pin)
            need(pin["path"] not in registry, "unique complete current physical input")
            registry[pin["path"]] = pin
        required = list(FIXED.values()) + list(I["programs"].values())
        required += [I["runtime_loading_component"], I["component"]]
        for pin in required:
            need(registry.get(pin["path"]) == pin,
                 "all current profile and program pins declared before ancestry replay")
        need(I["files"][:len(parent["files"])] == parent["files"]
             and len(parent["files"]) == 854
             and I["files"][:len(predecessor["files"])] == predecessor["files"]
             and len(predecessor["files"]) == 862 and len(registry) == 975
             and sum(pin["path"].endswith(".py") for pin in I["files"]) == 367,
             "all854 original HELD and862 final SOURCE inputs retained as exact ordered prefixes")
        need(I["source_control_contract"] == contract
             and I["original_HELD_guard_source_control_contract"] == parent["source_control_contract"]
             and I["complete_source_ancestry_routes"] == SOURCE_ANCESTRY_ROUTES
             and contract["whole_parent_routes"] == NATIVE_PUBLIC_ROUTES
             and profile["canonical_source_parent"] == FIXED["held_parent_fixture"]
             and profile["source_bindings"]["held_parent_component"] == FIXED["held_parent_component"]
             and profile["reviewed_common_source_fixture"] == I["common_source_fixture"]
             and profile["current_native_build_fixture"] == I["common_build_fixture"] == FIXED["current_native_build_fixture"]
             and profile["current_native_activation"] == I["current_native_activation"] == FIXED["current_native_activation"]
             and profile["final_source_predecessor"] == FIXED["current_source_predecessor"]
             and profile["native_constructor_enabled"] is False
             and profile["native_admission"] is None and profile["common_build_fixture"] is None,
             "separate complete SOURCE contract and immutable parent without native activation")
        need(I["programs"]["source_controls"]["path"] == SELF_PATH
             and I["runtime_loading_component"] == I["component"]
             and I["component"]["path"] == PREFIX + "runtime-loading-component.json",
             "one current SOURCE executable and component path")
        component = decode(read(I["component"]))
        need(component["source_controls"] == I["programs"]["source_controls"]
             and component["original_HELD_parent_component"] == FIXED["held_parent_component"]
             and component["canonical_admission_source_contract"] == FIXED["source_contract"]
             and component["source_profile"] == FIXED["source_profile"],
             "whole current SOURCE component and final method/staging binding")
        canonical = source_module(read, FIXED["verifier"], "complete_held_canonical_source_verifier")
        proof, loading_base, candidate_runtime = canonical.verify(I, read)
        need(loading_base == read(I["runtime_base"])
             and candidate_runtime == read(I["programs"]["runtime_candidate"]),
             "entire original installed loader and exact final current Runtime")
        return proof


def current_native_context_controls(I, read):
    activation = source_module(read, FIXED["current_native_activation"], "actual_final_native_context_shape_controls")
    need(I["current_native_activation"] == FIXED["current_native_activation"],
         "one complete final actual native context program")
    rows = activation.source_shape_controls()
    need([[row["name"], row["status"]] for row in rows] ==
         I["source_control_contract"]["complete_control_groups"]["current_native_context_controls"]
         and len(rows) == 12 and all(row["actual_native"] is False and row["actual_file_IO"] is False for row in rows),
         "all twelve actual closed-context refusals without native execution")
    return rows


def canonical_held_controls(I, read):
    guards = source_module(read, FIXED["held_parent_guards"], "original_complete_held_guard_controls")
    verifier = source_module(read, FIXED["verifier"], "final_canonical_held_verifier")
    qualifier = source_module(read, I["programs"]["qualifier"], "final_canonical_held_qualifier")
    stage = source_module(read, I["programs"]["stage_package"], "final_canonical_held_stage")
    need(guards.HELD_REASON == verifier.HELD_REASON == qualifier.HELD_REASON == HELD_REASON,
         "all actual complete final entries preserve the original HELD boundary")
    rows = guards.native_guard_controls(I, read, verifier, qualifier, stage)
    rows += guards.binding_rejection_controls(I, read, verifier)
    binding = source_module(read, FIXED["finite_binding"], "unchanged_original_finite_binding")
    finite = []
    guards.expect_error("original finite default remains unadmitted", binding.require_composition,
                        ValueError, "no canonical/profile/native composition is admitted", finite)
    guards.expect_error("original finite incomplete supplied composition",
                        lambda: binding.require_composition(
                            {"schema": "heptatorch.public-logical.complete-finite-composition.v1"}),
                        ValueError, "one explicitly versioned complete public logical profile", finite)
    rows += finite
    rows += guards.empty_binary_boundary_controls()
    contract = decode(read(FIXED["source_contract"]))
    need([[row["name"], row["status"]] for row in rows] ==
         contract["complete_control_groups"]["canonical_held_guard_controls"]
         and len(rows) == 34 and binding.ADMITTED_COMPOSITION is None,
         "all34 complete final guard controls with no finite composition admitted")
    return rows


def native_route_source_controls(I, read):
    rows = []
    for role, name in (("qualifier", "qualifier-native-public-route-contract"),
                       ("runtime_candidate", "Runtime-native-public-route-contract"),
                       ("stage_package", "stager-native-public-route-contract")):
        pin = I["programs"][role]
        raw = read(pin)
        tree = ast.parse(raw, filename=pin["path"])
        values = []
        if role == "runtime_candidate":
            for node in ast.walk(tree):
                if isinstance(node, ast.Compare) and len(node.ops) == len(node.comparators) == 1 \
                   and isinstance(node.ops[0], ast.Eq) and isinstance(node.left, ast.Subscript) \
                   and isinstance(node.left.slice, ast.Constant) \
                   and node.left.slice.value == "public_parent_routes_replayed":
                    values.append(ast.literal_eval(node.comparators[0]))
        else:
            for node in ast.walk(tree):
                if isinstance(node, ast.keyword) and node.arg == "public_parent_routes_replayed":
                    values.append(ast.literal_eval(node.value))
        need(values == [NATIVE_PUBLIC_ROUTES],
             "one unchanged exact native-public route literal in the complete current " + role)
        rows.append(dict(name=name, status="PASS", complete_program=pin,
                         native_public_routes=values[0], source_ancestry_routes=SOURCE_ANCESTRY_ROUTES,
                         source_contract_only=True, native_execution=False))
    return rows


def verify_original_source_consumer(root, I, read, fixture_pin, report_path, output):
    """Execute the unchanged consumer predicate in an explicit SOURCE test context."""
    original = read(FIXED["finite_driver"])
    tree, lines = ast.parse(original), original.splitlines(keepends=True)
    nodes = [node for node in tree.body if isinstance(node, ast.FunctionDef)
             and node.name == "verify_admission_source"]
    need(len(nodes) == 1 and not nodes[0].decorator_list,
         "one complete original f58 SOURCE consumer function")
    node = nodes[0]
    complete_definition = b"".join(lines[node.lineno - 1:node.end_lineno])
    contract = decode(read(FIXED["source_contract"]))
    explicit_source_contract = dict(source_report_schema=REPORT_SCHEMA,
        source_report_status=PASS_STATUS, source_control_contract=contract)
    need("schema" not in explicit_source_contract and "status" not in explicit_source_contract
         and "native" not in explicit_source_contract,
         "consumer test supplies only an explicit SOURCE contract, never an admitted native composition")
    input_reads, report_bindings, loaded = [], [], []
    class ReadBridge:
        def read(self, path, pin):
            need(Path(path) == root / pin["path"], "consumer reads one exact canonical source path")
            raw = read(pin)
            input_reads.append(dict(path=str(path), pin=pin, identity=identity(raw)))
            return raw
        def bind(self, path, expected):
            raw, fact = whole(Path(path), expected, LOCAL_REPORT_LIMIT)
            need(Path(path) == report_path and expected == fact["identity"],
                 "consumer binds the complete actual original SOURCE report")
            report_bindings.append(fact)
            return raw
    class BaseBridge:
        @staticmethod
        def whole(path):
            return whole(Path(path), limit=LOCAL_REPORT_LIMIT)
    class CustodyBridge:
        @staticmethod
        def module(env, path, name):
            pin = I["programs"]["source_controls"]
            need(Path(path) == root / pin["path"], "consumer imports the exact final whole reader")
            raw = read(pin)
            module = types.ModuleType(name)
            module.__file__ = str(path)
            exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), module.__dict__)
            need(module.SELF_PATH == pin["path"] and module.REPORT_SCHEMA == REPORT_SCHEMA,
                 "actual complete final source.whole reader has current identity")
            loaded.append(dict(pin=pin, complete_source=identity(raw)))
            return module
    namespace = {"__builtins__": __builtins__, "admitted": lambda: copy.deepcopy(explicit_source_contract),
                 "SOURCE": fixture_pin, "need": need, "decode": decode, "Path": Path}
    unit = ast.fix_missing_locations(ast.Module(body=[copy.deepcopy(node)], type_ignores=[]))
    exec(compile(unit, FIXED["finite_driver"]["path"], "exec", dont_inherit=True, optimize=0), namespace)
    result = namespace["verify_admission_source"](BaseBridge(), CustodyBridge(),
        {"inputs": ReadBridge()}, root, I, report_path)
    need(len(input_reads) == len(I["files"]) and len(loaded) == len(report_bindings) == 1
         and {row["path"]: row["pin"] for row in input_reads} ==
             {str(root / pin["path"]): pin for pin in I["files"]}
         and result["fact"] == report_bindings[0] and result["fixture"] == fixture_pin
         and result["complete_report_recomputed"] is True and result["source_only"] is True
         and result["whole_parent_routes"] == NATIVE_PUBLIC_ROUTES,
         "actual original consumer reads every full canonical input and the unchanged whole reader")
    binding = source_module(read, FIXED["finite_binding"], "finite_binding_still_unadmitted_after_source_protocol")
    rejection = expect_failure(binding.require_composition, ValueError,
                               "no canonical/profile/native composition is admitted")
    need(binding.ADMITTED_COMPOSITION is None, "original finite admitted composition remains None")
    proof = dict(schema="heptatorch.public-logical.exact-original-source-consumer-protocol.v1",
        status="PASS_ACTUAL_COMPLETE_SOURCE_CONSUMER_PREDICATES_WITH_EXPLICIT_SOURCE_CONTRACT",
        original_driver=FIXED["finite_driver"], complete_original_function=identity(complete_definition),
        complete_original_function_source=complete_definition.decode("utf-8", "strict"),
        unchanged_whole_function_AST_executed=True, explicit_SOURCE_only_contract=explicit_source_contract,
        controlled_dependency_names=["admitted", "SOURCE", "need", "decode", "Path"],
        admission_callback_is_only_a_SOURCE_contract_fixture=True,
        original_native_admission_function_or_default_not_changed=True,
        original_binding=FIXED["finite_binding"], original_finite_boundary_rejection=rejection,
        actual_complete_reader_import=loaded[0], complete_input_read_count=len(input_reads),
        complete_original_report=report_bindings[0], original_consumer_result=result,
        actual_CPython=True, source_only=True, actual_native=False, actual_Torch=False,
        native_composition_admitted=False, full_PyTorch_qualification=False)
    return dict(complete_report=write(output / "source-consumer-protocol-report.json", proof),
                value=proof)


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
        lambda obj: obj.update(complete_core_unit_inputs=verifier.CONFIG["fixed"]["parent_units"]),
        "one explicitly HELD source composition")
    for name, change, message in checks:
        changed = copy.deepcopy(I)
        change(changed)
        record_control(rows, name,
            lambda changed=changed, message=message: expect_failure(
                lambda: verifier.verify(changed, read), ValueError, message))
    need(len(checks) == 14, "closed fourteen actual current-verifier refusal calls")


def profile_package_controls(root, I, logical_input, frontend, read, output, prior_package, rows):
    stager = source_module(read, I["programs"]["stage_package"], "exact_final_source_stager")
    fixture_pin, fixture_raw, canonical_source = stager.source_inputs(root, I)
    original_fixture, fixture_fact = whole(root / fixture_pin["path"], fixture_pin)
    need(original_fixture == fixture_raw and decode(original_fixture) == canonical_source == I
         and fixture_pin["path"] == PREFIX + "fixture-input.json",
         "actual full stager source_inputs reads the exact current canonical fixture")
    public = decode(read(I["public_contract"]))
    original_roles = dict(public["installed_package"])
    need(len(original_roles) == 23, "all23 exact original Tensor package roles")
    dtype_roles = []
    for relative, pin in logical_input["package_files"].items():
        if relative in original_roles:
            need(original_roles[relative] == pin, "complete original Tensor source staging role")
        else:
            original_roles[relative] = pin
            dtype_roles.append(relative)
    need(len(original_roles) == 26 and sorted(dtype_roles) ==
         ["heptatorch/profiles/dtype-spec.json", "heptatorch/profiles/public_dtype_object_v1.json",
          "heptatorch/values.py"],
         "all26 exact original staging roles including the three original dtype files")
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
    original_rows = []
    for relative, pin in sorted(original_roles.items()):
        original = read(pin)
        raw, source_fact = whole(root / pin["path"], pin)
        installed, installed_fact = whole(copied / relative, destinations[relative])
        need(original == raw and installed == read(destinations[relative]),
             "whole original and final staged public file")
        changed = original != installed
        need(changed == (relative in ("heptatorch/tensors.py", "heptatorch/__init__.py")),
             "exactly the complete Runtime and initializer differ among26 original roles")
        original_rows.append(dict(relative=relative, source_pin=pin,
            complete_before=source_fact, complete_after=installed_fact, changed=changed,
            original_identity=identity(original), candidate_identity=identity(installed)))
    need(len(original_rows) == 26 and sum(row["changed"] for row in original_rows) == 2,
         "all26 full staged original roles and exactly two complete replacements")
    pending = decode(whole(copied / "heptatorch/profiles/training-runtime.json")[0])
    need(pending["activation"] is None and pending["native"] is None,
         "the old image profile remains its exact source-owned pending template")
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
    expected_added = ["heptatorch/" + I["profile_contract"]["qualifier_filename"],
                      "heptatorch/" + I["profile_contract"]["verifier_filename"],
                      "heptatorch/" + I["profile_contract"]["filename"],
                      "heptatorch/logical_reductions.py"]
    need(set(destinations) - set(original_roles) == set(expected_added)
         and len(expected_added) == 4,
         "four exact SOURCE additions match the retained native stager role layout")
    added_rows = [dict(relative=relative, source_pin=destinations[relative],
                       complete_after=before[relative]) for relative in expected_added]
    actual_files = {path.relative_to(copied).as_posix() for path in copied.rglob("*") if path.is_file()}
    need(actual_files == set(destinations) and all(not path.is_symlink() for path in copied.rglob("*")),
         "no undeclared staged file or symlink outside all26 original and4 additional roles")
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
             and profile["reviewed_common_source_fixture"] == I["common_source_fixture"]
             and profile["current_native_build_fixture"] == I["common_build_fixture"] == FIXED["current_native_build_fixture"]
             and profile["current_native_activation"] == I["current_native_activation"] == FIXED["current_native_activation"]
             and profile["final_source_predecessor"] == FIXED["current_source_predecessor"]
             and profile["canonical_source_parent"] == FIXED["held_parent_fixture"]
             and profile["source_bindings"]["held_parent_component"] == FIXED["held_parent_component"]
             and profile["source_bindings"]["package_verifier"] == I["programs"]["package_verifier"]
             and profile["tracked_owner"] == I["owner_source"]
             and profile["complete_unit_inputs"] == I["complete_core_unit_inputs"]
             and qualifier.HELD_REASON == installed_verifier.HELD_REASON == HELD_REASON
             and qualifier.SOURCE_PROFILE_SCHEMA == profile["schema"]
             and qualifier.SOURCE_PROFILE_STATUS == profile["status"]
             and package.Runtime is tensors.Runtime and package.Tensor is tensors.Tensor,
             "actual imported package, qualifier and complete profile share the same HELD relation")
        record_control(rows, "complete-current-source-profile-package-custody",
            lambda: dict(complete_file_count=30, complete_imports=details,
                         complete_profile_file=profile_fact, manual_exports_assigned=False,
                         native_constructor_enabled=False, original_roles=26, changed_original_roles=2,
                         additional_roles=4, complete_original_staging_rows=original_rows,
                         complete_additional_staging_rows=added_rows,
                         actual_staging_source_path_read=dict(source=fixture_pin, status="PASS"),
                         actual_staging_source_fixture=fixture_fact))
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
            old = qualifier._complete_logical_tracked_native_admit
            qualifier._complete_logical_tracked_native_admit = lambda *args, **kwargs: forbidden("historical native admission")
            try:
                error = expect_failure(
                    lambda: qualifier.admit(poison, poison, poison, poison, poison), RuntimeError, HELD_REASON)
                need(error["message"] == HELD_REASON and not accesses,
                     "the actual installed qualifier refuses before arguments or retained native admission")
                return dict(error=error, inspected_argument_or_resource_count=0,
                            actual_complete_qualifier_called=True, native_admission_called=False)
            finally:
                qualifier._complete_logical_tracked_native_admit = old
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
    need({path.relative_to(copied).as_posix() for path in copied.rglob("*") if path.is_file()} ==
         set(destinations) and all(not path.is_symlink() for path in copied.rglob("*")),
         "all30 actual staged files remain closed after imports and HELD entry calls")
    return dict(complete_file_count=30, complete_imports=details, complete_copy_facts=before,
                removed_names=removed, complete_namespace_cleanup=True, sys_path_restored=True,
                actual_complete_constructor_body_entered=True, actual_Runtime_instance_constructed=False,
                actual_native_Owner_constructed=False, original_constructor_tail_entered=False,
                manual_package_exports_assigned=False, original_roles=26, changed_original_roles=2,
                additional_roles=4, complete_original_staging_rows=original_rows,
                complete_additional_staging_rows=added_rows,
                actual_staging_source_path_read=dict(source=fixture_pin, status="PASS"),
                actual_staging_source_fixture=fixture_fact,
                native_stage_candidate_entry_called=False)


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
         and report["primary_present"] is False and report["complete_retention_errors"] == [],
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
    need(report["complete_file_count"] == len(I["files"])
         and report["complete_python_count"] == I["complete_fixed_Python_file_count"]
         and report["compiled"] ==
             [pin for pin in I["files"] if pin["path"].endswith(".py")]
         and report["complete_inputs_after"] == report["complete_inputs_before"]
         and report["complete_retained_custody"]["complete_preserved_region_count"] == 12,
         "all current source custody and complete compilation")
    need(len(report["packages"]) == report["whole_package_import_controls"] == 3
         and [len(row["complete_copy_facts"]) for row in report["packages"]] == [26, 27, 30]
         and all(row["complete_namespace_cleanup"] is True and row["sys_path_restored"] is True
                 for row in report["packages"])
         and report["complete_current_source_relations"]["unchanged_runtime_declarations"] == 214
         and report["complete_current_source_relations"]["original_complete_logical_source_verification"]["complete_unit_count"] == 64
         and report["complete_current_source_relations"]["original_complete_logical_source_verification"]["unchanged_non_owner_unit_count"] == 63,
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
    need(report["current_native_context_rejection_count"] == len(report["current_native_context_controls"]) == 12
         and all(row["status"] == "PASS" and row["actual_native"] is False
                 and row["actual_file_IO"] is False for row in report["current_native_context_controls"])
         and report["current_native_context_provenance_required"] is True,
         "all actual final native-context refusal controls without qualification transfer")
    contract = decode(read(FIXED["source_contract"]))
    need(I["source_control_contract"] == contract
         and report["fixture"] == dict(path=PREFIX + "fixture-input.json",
                                      **report["complete_input_identity"])
         and report["complete_runtime_component"] == I["runtime_loading_component"]
         and report["actual_staging_source_path_read"] == dict(source=report["fixture"], status="PASS")
         and report["whole_parent_routes"] == contract["whole_parent_routes"] == NATIVE_PUBLIC_ROUTES
         and report["complete_source_ancestry_routes"] == SOURCE_ANCESTRY_ROUTES,
         "every canonical consumer binding and two distinct complete ordered route tables")
    for key, expected in contract["fields"].items():
        need(type(report[key]) is type(expected) and report[key] == expected,
             "complete fixed canonical consumer report field " + key)
    for key, expected in contract["complete_control_groups"].items():
        rows = report[key]
        need(type(rows) is list and len(rows) == len(expected)
             and [[row["name"], row["status"]] for row in rows] == expected,
             "every exact ordered complete canonical control group " + key)
    need(report["exact_final_method_source_executed"] is True
         and report["manual_package_exports_assigned"] is False
         and report["all_complete_inputs_unchanged"] is True
         and report["Runtime_constructed"] is report["Tensor_constructed"] is
             report["Owner_constructed"] is report["numerical_qualification_claimed"] is False,
         "actual final method SOURCE without Runtime, Tensor, Owner or numerical construction")
    staged = report["packages"][-1]
    need(staged["original_roles"] == len(staged["complete_original_staging_rows"]) == 26
         and staged["changed_original_roles"] == 2
         and sum(row["changed"] for row in staged["complete_original_staging_rows"]) == 2
         and staged["additional_roles"] == len(staged["complete_additional_staging_rows"]) == 4
         and staged["actual_staging_source_path_read"] == report["actual_staging_source_path_read"]
         and staged["actual_staging_source_fixture"]["identity"] == report["complete_input_identity"]
         and staged["native_stage_candidate_entry_called"] is False
         and staged["manual_package_exports_assigned"] is False,
         "whole actual26 plus4 SOURCE staging and unchanged native stage entry")
    for row in report["packages"][:2]:
        need(row["manual_package_exports_assigned"] is False
             and row["original_Runtime_constructor_called"] is False
             and row["actual_Tensor_constructor_called"] is False,
             "both original method packages used real exports without public object construction")
    need(staged["actual_complete_constructor_body_entered"] is True
         and staged["actual_Runtime_instance_constructed"] is False
         and staged["actual_native_Owner_constructed"] is False
         and staged["original_constructor_tail_entered"] is False,
         "only the complete HELD constructor guard ran with an explicit poison self fixture")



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
        packages=[], compiled=[], complete_retention_errors=[], primary_present=False,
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
        complete_source_namespace_cleanup=False, Runtime_constructed=False,
        Tensor_constructed=False, Owner_constructed=False, numerical_qualification_claimed=False,
        exact_final_method_source_executed=False, manual_package_exports_assigned=False,
        all_complete_inputs_unchanged=False, source_whole_API="whole(Path, pin)",
        original_f58_consumer_check_mode="exact complete consumer predicate body with an explicit SOURCE-only contract; no native composition admitted")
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
        need(I["schema"] == SCHEMA and I["status"] == "PENDING_ACTUAL_SOURCE_AND_NATIVE",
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
                report["compiled"].append(pin)
        report["complete_input_identity"] = input_fact["identity"]
        report["complete_inputs_before"] = copy.deepcopy(inputs.rows)
        report["complete_retained_custody"] = verify_retained_custody(read, read(self_pin))
        verifier = CurrentCanonicalSourceVerifier()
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
        method_input["programs"]["initializer"] = I["programs"]["initializer"]
        method_input["programs"]["functional"] = I["programs"]["functional"]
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
        report["exact_final_method_source_executed"] = True
        report["packages"].append(profile_package_controls(
            root, I, logical_input, frontend, read, output, candidate_package, report["composition_controls"]))
        report["actual_complete_constructor_body_entered"] = True
        composition_refusals(I, verifier, read, report["composition_controls"])
        need(len(report["composition_controls"]) == 18
             and [row["name"] for row in report["composition_controls"]] == I["composition_source_control_names"]
             and all(row["status"] == "PASS" for row in report["composition_controls"]),
             "all current source/profile/HELD controls")
        report["canonical_held_guard_controls"] = canonical_held_controls(I, read)
        report["current_native_context_controls"] = current_native_context_controls(I, read)
        report["current_native_context_rejection_count"] = len(report["current_native_context_controls"])
        report["current_native_context_provenance_required"] = True
        report["native_route_source_controls"] = native_route_source_controls(I, read)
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
        report["complete_inputs_after"] = inputs.recheck()
        need(report["complete_inputs_after"] == report["complete_inputs_before"]
             and whole(input_path)[1] == input_fact and not frontend.package_namespace()
             and "torch" not in sys.modules, "complete source/input/namespace retention")
        report.update(status=PASS_STATUS, method_control_count=322, retained_predicate_method_controls=150,
            logical_method_controls=172, any_method_controls=86, all_method_controls=86,
            composition_control_count=18, composition_positive_controls=4, composition_rejection_controls=14,
            whole_package_import_controls=3, real_file_source_controls=2, original_bounded_emitter_controls=2,
            report_json_boundary_control_count=7,
            method_report_tuple_field_count=sum(len(row["report_json_boundary"]["tuple_fields"])
                                               for row in report["method_controls"]),
            complete_file_count=len(registry),
            complete_python_count=len(report["compiled"]),
            all_declared_Python_fully_compiled=True, complete_source_namespace_cleanup=True,
            fixture=dict(path=PREFIX + "fixture-input.json", **input_fact["identity"]),
            complete_runtime_component=I["runtime_loading_component"],
            actual_staging_source_path_read=report["packages"][-1]["actual_staging_source_path_read"],
            whole_parent_routes=NATIVE_PUBLIC_ROUTES,
            complete_source_ancestry_routes=SOURCE_ANCESTRY_ROUTES,
            all_complete_inputs_unchanged=True,
            staging_original_roles=report["packages"][-1]["original_roles"],
            staging_changed_original_roles=report["packages"][-1]["changed_original_roles"],
            staging_additional_roles=report["packages"][-1]["additional_roles"],
            staging_complete_files=report["packages"][-1]["complete_file_count"],
            canonical_held_guard_control_count=len(report["canonical_held_guard_controls"]),
            native_route_source_contract_count=len(report["native_route_source_controls"]),
            complete_runtime_declarations=relation["complete_runtime_declarations"],
            complete_runtime_qualified_names=relation["complete_runtime_qualified_names"],
            unchanged_runtime_declarations=relation["unchanged_runtime_declarations"])
        validate_complete_report(report, I, read, output)
    except BaseException as error:
        primary = error
        report.update(status="FAIL_LOGICAL_CANONICAL_ADMISSION_SOURCE", primary_present=True,
                      complete_primary=error_record(error))
        if inputs is not None:
            try:
                report["complete_inputs_after"] = inputs.recheck()
            except BaseException as cleanup:
                report["complete_retention_errors"].append(error_record(cleanup))
        if input_fact is not None:
            try:
                need(whole(input_path)[1] == input_fact, "complete fixture unchanged on failure")
            except BaseException as cleanup:
                report["complete_retention_errors"].append(error_record(cleanup))
    encoded = encode(report)
    need(len(encoded) <= LOCAL_REPORT_LIMIT, "bounded complete current SOURCE report")
    final_fact = write(output / "source-report.json", report)
    saved, saved_fact = whole(output / "source-report.json", final_fact["identity"], LOCAL_REPORT_LIMIT)
    need(saved == encoded and saved_fact == final_fact, "entire final source report and physical fact")
    if primary is None:
        try:
            retained = decode(saved)
            validate_complete_report(retained, I, read, output)
            need(inputs.recheck() == report["complete_inputs_before"] and whole(input_path)[1] == input_fact,
                 "all fixed inputs remain unchanged after the complete final gate")
            consumer_protocol = verify_original_source_consumer(
                root, I, read, report["fixture"], output / "source-report.json", output)
            need(inputs.recheck() == report["complete_inputs_before"] and whole(input_path)[1] == input_fact,
                 "all complete inputs unchanged after actual original consumer reader calls")
            gate = dict(schema="heptatorch.public-logical.canonical-admission-source-gate.v1",
                complete_original_consumer_protocol=consumer_protocol["complete_report"],
                original_finite_ADMITTED_COMPOSITION_unchanged=None,
                original_native_admission_or_constructor_released=False,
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
                complete_fixed_inputs=len(I["files"]), compiled_Python=report["complete_python_count"],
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
