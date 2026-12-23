"""Compare complete actual seed/alias observations after both original collectors.

No Tensor operation, model, mathematical prediction, or address normalizer is
executed here. Original collectors and their complete custody/process readers
are loaded from the caller-bound input. A passing verdict is restricted to the
explicit shared-observable field contract below.
"""
import argparse
import base64
import copy
import hashlib
import json
import math
import os
from pathlib import Path, PurePosixPath
import stat
import struct
import sys
import traceback
import types

PREFIX = "continuation/f64_permute_gradient_layout_v1/self-seed-storage-v1/native-qualification-v1"
SCHEMA = "heptatorch.permute-version.owned-leaf-actual16-shared-observable-comparison.v1"
FIELD_SCHEMA = "heptatorch.permute-version.actual16-explicit-field-contract.v1"
NATIVE_SCHEMA = "heptatorch.permute-version.seed-alias-native-collection.v1"
REFERENCE_SCHEMA = "heptatorch.permute-version.owned-leaf-reference.v1"
PASS = "PASS_ACTUAL16_SHARED_OBSERVABLES_ONLY"
DIFFERENT = "SEMANTIC_DIFFERENCE_OBSERVED"
FAIL = "FAIL_COMPLETE_ACTUAL16_EVIDENCE_OR_COMPARISON"

SUITE_FIELDS = frozenset((
    "schema", "status", "backend", "complete_case_plan", "cases", "errors",
    "Tensor_methods_simulated", "actual_fixed_Torch_execution",
    "actual_native_Tensor_execution", "original_54_cases_and_comparator_modified",
    "native_numeric_qualification", "full_PyTorch_qualification",
    "strict_cross_backend_comparison_performed",
    "numerical_snapshot_prediction_used_as_verdict",
    "actual_backend_identity_admission", "actual_fixed_Torch_source_commit",
    "observation_scope", "actual_backward_call_count", "actual_backward_raised_count",
    "complete_population_recorded"))
CASE_FIELDS = frozenset((
    "name", "status", "snapshots", "relations", "setup", "backward_operations",
    "gradient_queries", "cleanup", "complete_case_plan", "error",
    "native_numeric_qualification", "source_prediction_used_as_verdict",
    "empty_after_case"))
CASE_OPTIONAL = frozenset((
    "existing_leaf_gradient_before_target", "seed_gradient_binding_before_target",
    "seed_gradient_binding_after_target", "existing_seed_gradient_value_and_storage_unchanged",
    "actual_saved_seed_probe_outcome"))
SNAPSHOT_FIELDS = frozenset((
    "label", "status", "shape", "strides", "dtype", "requires_grad", "is_leaf",
    "version", "complete_original_tolist_repr", "logical_values", "logical_f64_hex",
    "storage_key", "storage_offset_bytes", "storage_bytes", "version_counter_identity"))
NATIVE_SNAPSHOT_FIELDS = frozenset((
    "complete_original_metadata", "complete_original_to_bytes_hex",
    "physical_storage_bytes_source"))
TORCH_SNAPSHOT_FIELDS = frozenset((
    "storage_data_pointer", "version_counter_identity_publicly_observable",
    "complete_original_physical_storage_hex"))
METADATA_FIELDS = frozenset((
    "shape", "strides", "numel", "dtype", "requires_grad", "is_leaf", "incarnation",
    "storage_id", "version_id", "version", "storage_offset_bytes", "storage_bytes"))
RELATION_FIELDS = frozenset((
    "label", "left", "right", "same_storage", "same_storage_offset", "same_shape",
    "same_strides", "same_logical_bits", "version_values", "same_version_counter"))
OPERATION_FIELDS = frozenset((
    "label", "operation", "retain_graph", "explicit_seed", "status", "outcome",
    "source_prediction_used_as_verdict", "owner_before", "owner_after"))
PREDICTION_FIELDS = frozenset((
    "immutable_snapshot_prediction_f64_hex",
    "observed_leaf_grad_matches_immutable_snapshot_prediction",
    "prediction_is_not_an_allowed_reference_outcome"))
ERROR_FIELDS = frozenset(("module", "type", "message", "representation", "traceback", "notes"))
CLEANUP_FIELDS = frozenset((
    "phase", "tensor_labels", "status", "explicit_native_release",
    "Torch_close_equivalence_claimed", "returned_none"))
QUERY_FIELDS = frozenset(("label", "status", "returned_none"))
SETUP_FIELDS = {
    "api.make": frozenset(("operation", "label", "shape", "values", "dtype", "requires_grad", "status")),
    "api.copy_into": frozenset(("operation", "label", "status", "returned_original_destination")),
    "Tensor.clone": frozenset(("operation", "label", "status")),
    "Tensor.permute": frozenset(("operation", "label", "axes", "status")),
    "Tensor.square": frozenset(("operation", "label", "status")),
    "Tensor.retain_grad": frozenset(("operation", "label", "status")),
}
CREATION_OPERATIONS = frozenset(("api.make", "Tensor.clone", "Tensor.permute", "Tensor.square"))


def need(condition, message):
    if not condition:
        raise ValueError("actual16 comparison: " + message)


def keys(value, required, optional=(), where="record"):
    need(type(value) is dict and all(type(key) is str for key in value),
         where + " is a string-keyed complete object")
    present, required, optional = set(value), set(required), set(optional)
    need(required <= present and present <= required | optional,
         where + " exact field contract; missing=" + repr(sorted(required-present)) +
         "; unknown=" + repr(sorted(present-required-optional)))


def identical(left, right):
    if type(left) is not type(right):
        return False
    if type(left) is dict:
        return set(left) == set(right) and all(identical(left[k], right[k]) for k in left)
    if type(left) is list:
        return len(left) == len(right) and all(identical(a, b) for a, b in zip(left, right))
    return left == right


def same(left, right, message):
    need(identical(left, right), message)


def identity(raw):
    need(type(raw) is bytes, "whole byte identity")
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest(),
                blob_sha=hashlib.sha1(b"blob " + str(len(raw)).encode("ascii") + b"\0" + raw).hexdigest())


def decode(raw):
    def pairs(items):
        result = {}
        for key, value in items:
            need(key not in result, "no duplicate JSON field " + key)
            result[key] = value
        return result
    return json.loads(raw, object_pairs_hook=pairs,
        parse_constant=lambda value: (_ for _ in ()).throw(ValueError(value)))


def encoded(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode("utf-8")


def complete_error(error):
    return dict(module=type(error).__module__, type=type(error).__qualname__,
                message=str(error), representation=repr(error),
                traceback="".join(traceback.format_exception(type(error), error, error.__traceback__)),
                notes=list(getattr(error, "__notes__", ())))


def emit_complete_json(role, raw):
    full = identity(raw)
    count = (len(raw) + 32767) // 32768
    print(json.dumps(dict(schema="heptatorch.tensor-frontends.complete-json-console-manifest.v1",
        role=role, complete_identity=full, part_count=count), sort_keys=True), flush=True)
    for ordinal, offset in enumerate(range(0, len(raw), 32768)):
        part = raw[offset:offset+32768]
        print(json.dumps(dict(schema="heptatorch.tensor-frontends.complete-json-console-part.v1",
            role=role, complete_identity=full, ordinal=ordinal, part_count=count,
            offset_bytes=offset, bytes=len(part), sha256=hashlib.sha256(part).hexdigest(),
            complete_base64=base64.b64encode(part).decode("ascii")), sort_keys=True), flush=True)
    print(json.dumps(dict(schema="heptatorch.tensor-frontends.complete-json-console-end.v1",
        role=role, complete_identity=full, part_count=count, complete=True),
        sort_keys=True), flush=True)


def fixed(root, pin):
    keys(pin, ("path", "blob_sha", "bytes", "sha256"), where="fixed source pin")
    part = PurePosixPath(pin["path"])
    need(str(part) == pin["path"] and not part.is_absolute() and ".." not in part.parts
         and "\\" not in pin["path"], "canonical relative fixed source path")
    path = root
    for name in part.parts:
        path /= name
        need(not path.is_symlink(), "no symbolic fixed source component")
    need(path.resolve(strict=True) == path and path.is_file(), "whole canonical fixed source")
    raw = path.read_bytes()
    same(identity(raw), {k:pin[k] for k in ("bytes", "sha256", "blob_sha")},
         "all three fixed source identities: " + pin["path"])
    need(path.read_bytes() == raw, "fixed source stable through whole read")
    return path, raw


def module(root, pin, name):
    path, raw = fixed(root, pin)
    need(name not in sys.modules, "new comparator module name " + name)
    result = types.ModuleType(name)
    result.__file__ = str(path)
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), result.__dict__)
    need(fixed(root, pin)[1] == raw, "entire loaded original module unchanged")
    return result


def fresh_output(path, inputs):
    path = path.absolute()
    need(not path.exists() and not path.is_symlink()
         and path.parent.resolve(strict=True) == path.parent,
         "new canonical independent comparison output")
    for source in inputs:
        source = source.absolute()
        need(path != source and source not in path.parents and path not in source.parents,
             "comparison cannot modify either original observation tree")
    path.mkdir(mode=0o700)
    return path


def write_whole(path, value):
    raw = encoded(value)
    need(not path.exists() and not path.is_symlink(), "new complete comparator record only")
    with path.open("xb") as stream:
        stream.write(raw)
        stream.flush()
        os.fsync(stream.fileno())
    need(path.read_bytes() == raw, "whole comparator output byte readback")
    return dict(path=str(path), **identity(raw))


def read_original(context, path, expected=None):
    path = Path(path).absolute()
    raw = context["env"]["inputs"].read(path, None if expected is None else expected["identity"])
    fact = context["env"]["inputs"].rows[str(path)]
    if expected is not None:
        same(fact, expected, "all original physical fields unchanged: " + str(path))
    return raw, fact


def read_json(context, path, expected=None):
    raw, fact = read_original(context, path, expected)
    return context["C"].decode(raw), fact


def check_original_custody(context, out, schema):
    need(out.resolve(strict=True) == out and out.is_dir() and not out.is_symlink(),
         "complete canonical original collector output")
    custody, fact = read_json(context, out/"custody.json")
    keys(custody, ("schema", "complete_files", "files", "bytes", "self_exclusions"),
         where="original output custody")
    need(custody["schema"] == schema and custody["self_exclusions"] == ["custody.json"],
         "original exact output custody scope")
    declared = custody["complete_files"]
    need(type(declared) is dict, "complete original regular-file inventory")
    observed = {}
    for path in sorted(out.rglob("*")):
        info = path.lstat()
        need(not path.is_symlink() and (stat.S_ISDIR(info.st_mode) or stat.S_ISREG(info.st_mode)),
             "original output has only regular files and directories")
        if stat.S_ISREG(info.st_mode) and path != out/"custody.json":
            relative = path.relative_to(out).as_posix()
            need(relative in declared, "no unlisted original output " + relative)
            unused, current = read_original(context, path, declared[relative])
            observed[relative] = current
    same(observed, declared, "all and only complete original output members")
    need(type(custody["files"]) is int and custody["files"] == len(observed)
         and type(custody["bytes"]) is int
         and custody["bytes"] == sum(row["identity"]["bytes"] for row in observed.values()),
         "whole original custody count and byte total")
    return dict(fact=fact, value=custody)


def check_saved_row(context, out, row, field):
    value, actual = read_json(context, out/"readbacks"/(row["side"]+".json"), row[field])
    expected = copy.deepcopy(row)
    del expected[field]
    same(value, expected, "complete original process readback before its own receipt")
    return dict(fact=actual, value=value)


def field_contract():
    return dict(
        schema=FIELD_SCHEMA,
        successful_scope="only actual shared observable fields of the fixed16 cases",
        populations=dict(cross_backend_pairs=32, native_cold_pairs=16, reference_cold_pairs=16),
        unknown_semantic_fields="reject, never silently discard",
        original_foreign_evidence="whole custody, collector, child, runner, streams and source receipts retained; original readers re-executed",
        schemas=dict(suite=sorted(SUITE_FIELDS), case_required=sorted(CASE_FIELDS),
            case_optional=sorted(CASE_OPTIONAL), snapshot_common=sorted(SNAPSHOT_FIELDS),
            native_snapshot_only=sorted(NATIVE_SNAPSHOT_FIELDS),
            Torch_snapshot_only=sorted(TORCH_SNAPSHOT_FIELDS), native_metadata=sorted(METADATA_FIELDS),
            relation=sorted(RELATION_FIELDS), backward_common=sorted(OPERATION_FIELDS),
            backward_returned=["return_type", "return_repr"],
            backward_raised=["complete_original_error"],
            native_raised_only=["actual_original_native_57_refusal", "complete_failed_request_Owner_unchanged"],
            backward_optional=["dependent_repeat_skipped"],
            backward_prediction_annotations=sorted(PREDICTION_FIELDS),
            original_error=sorted(ERROR_FIELDS), native_error_optional=["original_native_status", "original_native_opcodes"],
            setup={name:sorted(value) for name,value in SETUP_FIELDS.items()},
            gradient_query=sorted(QUERY_FIELDS), gradient_query_nonnull=["snapshot_label"],
            cleanup=sorted(CLEANUP_FIELDS)),
        snapshot_shared=["label", "status", "shape", "strides", "dtype", "requires_grad",
            "is_leaf", "version", "logical_f64_hex", "storage_offset_bytes", "storage_bytes",
            "case_local_storage_equivalence_class"],
        snapshot_mirrors="actual logical_values re-encoded bit-exactly; native whole metadata and to_bytes rejoined; original tolist repr retained",
        dtype_normalization={"float64":"float64", "torch.float64":"float64"},
        storage_identity="first observed actual storage identity class within each case only; no comparison of addresses across cases",
        native_physical_storage_hex_observed_per_snapshot=False,
        physical_storage_bytes="compare observed storage length only; Torch complete physical hex retained raw; native whole Owner CAS retained and revalidated",
        physical_bytes_reconstructed_from_logical_values=False,
        version_counter_identity="native identity and same_version_counter retained raw; Torch lacks a public counter identity and remains None",
        version_shared="actual version integers and relation version_values",
        backward_shared=["ordered label", "operation", "retain_graph", "explicit_seed",
            "actual RETURNED or RAISED", "None return type and repr", "dependent repeat skip",
            "actual saved-seed probe outcome"],
        exception_scope="native actual public57 nonzero refusal and whole Owner unchanged; reference original RuntimeError; complete original module/class/message/repr/traceback retained but not asserted equal",
        exception_text_or_address_normalization=False,
        cleanup_scope="each side complete RETURNED/None actions and exact owned-label coverage; explicit seed-close phase and survival snapshots; no cross-backend Python wrapper identity/group/count equivalence",
        predictions="all immutable_snapshot_prediction* and corresponding match annotations retained raw and explicitly excluded from verdict",
        mathematical_oracle_executed=False,
        native_numeric_qualification=False,
        full_PyTorch_qualification=False)


def integer(value, message, minimum=0):
    need(type(value) is int and value >= minimum, message)
    return value


def boolean(value, message):
    need(type(value) is bool, message)
    return value


def hex_bytes(value, message):
    need(type(value) is str and len(value) % 2 == 0 and value == value.lower()
         and all(ch in "0123456789abcdef" for ch in value), message)
    return bytes.fromhex(value)


def shape_count(shape):
    need(type(shape) is list, "concrete original shape list")
    result = 1
    for extent in shape:
        result *= integer(extent, "nonnegative concrete extent")
    return result


def normalized_dtype(value):
    need(value in ("float64", "torch.float64"), "only the two actual F64 dtype spellings")
    return "float64"


def original_error(value, backend):
    keys(value, ERROR_FIELDS, ("original_native_status", "original_native_opcodes"),
         "complete original backward exception")
    for name in ("module", "type", "message", "representation", "traceback"):
        need(type(value[name]) is str, "complete original exception text " + name)
    need(type(value["notes"]) is list and all(type(x) is str for x in value["notes"]),
         "all complete original exception notes")
    if backend == "native":
        need(value.get("type") == "NativeError"
             and type(value.get("original_native_status")) is int
             and value["original_native_status"] != 0
             and value.get("original_native_opcodes") == [57],
             "actual original native57 refusal class/status/opcode")
    # The unchanged suite performs isinstance(caught, RuntimeError) in the
    # actual Torch process. Its complete successful report was revalidated by
    # the original reference collector. We retain that actual class and text;
    # comparing it to NativeError would invent an exception-compatibility claim.


class NativeEvidence:
    """Read original checkpoint/CAS/prefix records without sending a request."""
    def __init__(self, context, child, child_out):
        self.context = context
        self.child_out = child_out
        self.proof = child["complete_original_native_readback"]
        self.checks = []
        proof = self.proof
        value, unused = read_json(context, proof["receipt_file"]["path"], proof["receipt_file"])
        expected = copy.deepcopy(proof)
        del expected["receipt_file"]
        same(value, expected, "entire original native terminal readback receipt")
        self.journal, unused = read_original(context, proof["original_event_log"]["path"],
                                             proof["original_event_log"])
        history, unused = read_json(context, proof["original_event_readback"]["path"],
                                    proof["original_event_readback"])
        self.events = history["complete_request_events"]
        self.frames = proof["complete_actual_frame_checks"]
        need(len(self.events) == len(self.frames), "complete original events and frame readbacks")
        self.cas = {row["path"]:row for row in proof["complete_Owner_CAS_files"]}
        need(len(self.cas) == len(proof["complete_Owner_CAS_files"]), "unique original whole Owner CAS")
        self.prefixes = {row["sequence"]:row for row in proof["complete_checkpoint_prefix_checks"]}
        need(len(self.prefixes) == proof["checkpoint_count"] ==
             len(proof["complete_checkpoint_prefix_checks"]), "all original checkpoint prefix checks")
        self.seen = {}

    def checkpoint(self, row, label):
        keys(row, ("sequence", "label", "owner", "owner_file", "journal_prefix",
                   "original_Owner_read", "native_request_sent", "receipt_file"),
             where="complete actual Owner checkpoint")
        sequence = integer(row["sequence"], "actual checkpoint ordinal")
        need(row["label"] == label and row["original_Owner_read"] is True
             and row["native_request_sent"] is False, "read-only exact labeled actual Owner checkpoint")
        keys(row["owner"], ("pointer", "length", "live", "identity"), where="whole original Owner")
        owner = row["owner"]
        integer(owner["pointer"], "actual original Owner pointer")
        integer(owner["length"], "actual original Owner length")
        need(owner["live"] == 1 and type(owner["live"]) is int
             and (owner["pointer"] == 0) == (owner["length"] == 0)
             and owner["length"] <= 64*(1<<20), "original live whole Owner bounds")
        need(row["owner_file"]["path"] in self.cas, "checkpoint refers to an original retained Owner CAS")
        same(row["owner_file"], self.cas[row["owner_file"]["path"]], "entire original CAS receipt")
        raw, unused = read_original(self.context, row["owner_file"]["path"], row["owner_file"])
        same(owner["identity"], row["owner_file"]["identity"], "whole actual Owner identity")
        need(len(raw) == owner["length"], "whole actual Owner length")
        wanted_path = self.child_out/"native-adapter"/"checkpoints"/("%04d.json" % sequence)
        need(row["receipt_file"]["path"] == str(wanted_path), "original checkpoint physical path")
        saved, unused = read_json(self.context, wanted_path, row["receipt_file"])
        expected = copy.deepcopy(row)
        del expected["receipt_file"]
        same(saved, expected, "complete original checkpoint before its own receipt")
        prefix = row["journal_prefix"]
        keys(prefix, ("identity", "writer_snapshot", "file"), where="original committed prefix")
        writer = prefix["writer_snapshot"]
        need(writer["identity"] == prefix["identity"] == prefix["file"]["identity"]
             and prefix["file"]["path"] == self.proof["original_event_log"]["path"]
             and writer["closed"] is False and writer["failed"] is False
             and writer["open_ordinal"] is None and writer["started"] == writer["finished"]
             and writer["records"] == 2*writer["finished"], "original committed live writer prefix")
        count = integer(prefix["identity"]["bytes"], "original journal prefix byte count")
        need(count <= len(self.journal)
             and self.context["C"].identity(self.journal[:count]) == prefix["identity"],
             "complete old journal prefix remains in the final original journal")
        wanted = dict(sequence=sequence, label=label, identity=prefix["identity"],
                      complete_prefix_equal=True, committed_records=writer["records"])
        same(self.prefixes.get(sequence), wanted, "original complete checkpoint-prefix readback")
        if sequence in self.seen:
            same(self.seen[sequence], row, "repeated original checkpoint remains exactly the same")
        else:
            self.seen[sequence] = copy.deepcopy(row)
            self.checks.append(dict(sequence=sequence, label=label,
                complete_checkpoint_fact=row["receipt_file"],
                complete_Owner_fact=row["owner_file"],
                original_prefix_fact=prefix["file"], complete_prefix_rechecked=True))
        return writer["finished"]

    def operation(self, row, case_name):
        before = self.checkpoint(row["owner_before"], case_name+"/"+row["label"]+"/before")
        after = self.checkpoint(row["owner_after"], case_name+"/"+row["label"]+"/after")
        need(0 <= before < after <= len(self.events), "actual backward occupies original committed frames")
        if row["outcome"] == "RAISED":
            need(row["actual_original_native_57_refusal"] is True
                 and row["complete_failed_request_Owner_unchanged"] is True,
                 "original actual57 refusal and explicit Owner equality flags")
            same(row["owner_before"]["owner"], row["owner_after"]["owner"],
                 "original failed request preserves complete pointer/length/live/Owner bytes")
            event, frame = self.events[after-1], self.frames[after-1]
            status = row["complete_original_error"]["original_native_status"]
            need(event["ordinal"] == after-1 and event["native_frame"] == after
                 and event["opcodes"] == frame["opcodes"] == [57]
                 and event["native_status"] == frame["status"] == status != 0
                 and event["status"] == "NATIVE_REFUSAL" and frame["frame"] == after
                 and event["response"] == frame["response"],
                 "actual raised outcome joins the final original public57 frame")

    def empty(self, row, case_name):
        keys(row, ("label", "status", "checkpoint", "complete_original_observer_proof", "receipt_file"),
             where="original per-case empty Owner proof")
        label = "seed-alias-pressure/"+case_name+"/empty"
        need(row["label"] == label and row["status"] == "PASS_ORIGINAL_EMPTY_PUBLIC_AND_GRAPH"
             and row["complete_original_observer_proof"] == {"live_tensor_slots":0,"live_descriptors":[]},
             "unchanged actual original empty Owner predicate")
        self.checkpoint(row["checkpoint"], label)
        saved, unused = read_json(self.context, row["receipt_file"]["path"], row["receipt_file"])
        wanted = copy.deepcopy(row)
        del wanted["receipt_file"]
        same(saved, wanted, "complete original empty-proof receipt")


def project_snapshot(row, backend, storage_classes):
    keys(row, SNAPSHOT_FIELDS | (NATIVE_SNAPSHOT_FIELDS if backend == "native" else TORCH_SNAPSHOT_FIELDS),
         where="complete "+backend+" snapshot")
    need(type(row["label"]) is str and bool(row["label"]) and row["status"] == "OBSERVED",
         "complete uniquely labeled snapshot")
    count = shape_count(row["shape"])
    need(type(row["strides"]) is list and len(row["strides"]) == len(row["shape"])
         and all(type(x) is int for x in row["strides"]), "complete actual strides")
    normalized_dtype(row["dtype"])
    boolean(row["requires_grad"], "actual requires_grad")
    boolean(row["is_leaf"], "actual is_leaf")
    integer(row["version"], "actual Version value")
    integer(row["storage_offset_bytes"], "actual storage offset")
    integer(row["storage_bytes"], "actual storage length")
    integer(row["storage_key"], "actual storage identity")
    need(type(row["complete_original_tolist_repr"]) is str, "retained complete original tolist repr")
    logical = row["logical_values"]
    need(type(logical) is list and len(logical) == count
         and all(type(value) in (int, float) and math.isfinite(value) for value in logical),
         "complete finite actual logical values")
    raw = hex_bytes(row["logical_f64_hex"], "complete exact actual logical F64 bytes")
    need(len(raw) == 8*count and raw == b"".join(struct.pack("<d", float(x)) for x in logical),
         "bit-exact join of two actual logical observations")
    if backend == "native":
        metadata = row["complete_original_metadata"]
        keys(metadata, METADATA_FIELDS, where="whole native snapshot metadata")
        for key in ("shape", "strides", "requires_grad", "is_leaf", "version",
                    "storage_offset_bytes", "storage_bytes"):
            same(metadata[key], row[key], "whole actual metadata mirror " + key)
        need(metadata["numel"] == count and type(metadata["numel"]) is int
             and metadata["dtype"] == row["dtype"]
             and metadata["storage_id"] == row["storage_key"]
             and metadata["version_id"] == row["version_counter_identity"],
             "whole actual native dtype/count/Storage/Version identities")
        integer(metadata["incarnation"], "actual native incarnation")
        integer(metadata["version_id"], "actual native Version identity")
        need(hex_bytes(row["complete_original_to_bytes_hex"], "complete original logical to_bytes") == raw
             and row["physical_storage_bytes_source"] ==
                 "whole original Owner CAS captured around the actual backward request",
             "native actual logical bytes; physical bytes remain whole Owner evidence")
    else:
        need(row["version_counter_identity"] is None
             and row["version_counter_identity_publicly_observable"] is False,
             "no fabricated public Torch Version-counter identity")
        integer(row["storage_data_pointer"], "actual Torch data pointer")
        physical = hex_bytes(row["complete_original_physical_storage_hex"],
                             "complete original Torch physical storage bytes")
        need(len(physical) == row["storage_bytes"] <= 65536,
             "all actual Torch physical bytes retained with their observed length")
    if row["storage_key"] not in storage_classes:
        storage_classes[row["storage_key"]] = len(storage_classes)
    return dict(label=row["label"], status=row["status"], shape=row["shape"], strides=row["strides"],
        dtype=normalized_dtype(row["dtype"]), requires_grad=row["requires_grad"], is_leaf=row["is_leaf"],
        version=row["version"], logical_f64_hex=row["logical_f64_hex"],
        storage_offset_bytes=row["storage_offset_bytes"], storage_bytes=row["storage_bytes"],
        case_local_storage_equivalence_class=storage_classes[row["storage_key"]])


def project_relation(row, snapshots, backend):
    keys(row, RELATION_FIELDS, where="complete actual snapshot relation")
    need(type(row["label"]) is str and row["left"] in snapshots and row["right"] in snapshots,
         "relation names exact actual snapshots")
    left, right = snapshots[row["left"]], snapshots[row["right"]]
    expected = dict(label=row["label"], left=left["label"], right=right["label"],
        same_storage=left["storage_key"] == right["storage_key"],
        same_storage_offset=left["storage_offset_bytes"] == right["storage_offset_bytes"],
        same_shape=left["shape"] == right["shape"], same_strides=left["strides"] == right["strides"],
        same_logical_bits=left["logical_f64_hex"] == right["logical_f64_hex"],
        version_values=[left["version"], right["version"]],
        same_version_counter=(left["version_counter_identity"] == right["version_counter_identity"])
            if backend == "native" else None)
    same(row, expected, "every actual relation rejoined without an oracle")
    return {key:value for key,value in row.items() if key != "same_version_counter"}


def project_operation(row, backend, case_name, native_evidence):
    needed = set(OPERATION_FIELDS)
    optional = set(PREDICTION_FIELDS) | {"dependent_repeat_skipped"}
    if row.get("outcome") == "RETURNED":
        needed |= {"return_type", "return_repr"}
    elif row.get("outcome") == "RAISED":
        needed |= {"complete_original_error"}
        if backend == "native":
            needed |= {"actual_original_native_57_refusal", "complete_failed_request_Owner_unchanged"}
    else:
        raise ValueError("actual16 comparison: no completed actual backward outcome")
    keys(row, needed, optional, "complete "+backend+" backward operation")
    need(type(row["label"]) is str and bool(row["label"])
         and row["operation"] == "actual Tensor.backward"
         and row["status"] == "OUTCOME_RECORDED"
         and row["explicit_seed"] is True and row["source_prediction_used_as_verdict"] is False,
         "actual original ordered backward operation")
    boolean(row["retain_graph"], "actual retain_graph argument")
    prediction_present = set(row) & PREDICTION_FIELDS
    need(not prediction_present or prediction_present == PREDICTION_FIELDS,
         "all or no original diagnostic prediction annotations")
    if prediction_present:
        need(row["prediction_is_not_an_allowed_reference_outcome"] is True,
             "predictions explicitly excluded from oracle")
        hex_bytes(row["immutable_snapshot_prediction_f64_hex"], "retained diagnostic hex syntax")
        boolean(row["observed_leaf_grad_matches_immutable_snapshot_prediction"],
                "retained diagnostic match annotation only")
    if row["outcome"] == "RETURNED":
        need(row["return_type"] == "builtins.NoneType" and row["return_repr"] == "None"
             and "dependent_repeat_skipped" not in row, "actual original public None return")
    else:
        original_error(row["complete_original_error"], backend)
    if "dependent_repeat_skipped" in row:
        boolean(row["dependent_repeat_skipped"], "actual dependent repeat decision")
    if backend == "native":
        native_evidence.operation(row, case_name)
    else:
        need(row["owner_before"] is None and row["owner_after"] is None,
             "no reference Owner proof or native pointer manufactured")
    result = {key:row[key] for key in ("label", "operation", "retain_graph", "explicit_seed", "status", "outcome")}
    for key in ("return_type", "return_repr", "dependent_repeat_skipped"):
        if key in row:
            result[key] = row[key]
    return result


def project_case(row, backend, plan, native_evidence):
    keys(row, CASE_FIELDS, CASE_OPTIONAL, "complete actual case")
    need(row["name"] == plan["name"] and row["status"] == "ACTUAL_OUTCOMES_RECORDED"
         and row["error"] is None and row["native_numeric_qualification"] is False
         and row["source_prediction_used_as_verdict"] is False, "complete successful observation, not inferred qualification")
    same(row["complete_case_plan"], plan, "exact whole fixed construction plan")
    classes, snapshots, projected = {}, {}, []
    need(type(row["snapshots"]) is list and bool(row["snapshots"]), "actual complete snapshot sequence")
    for item in row["snapshots"]:
        view = project_snapshot(item, backend, classes)
        need(item["label"] not in snapshots, "unique actual snapshot label")
        snapshots[item["label"]] = item
        projected.append(view)
    relations = [project_relation(item, snapshots, backend) for item in row["relations"]]
    need(len({item["label"] for item in relations}) == len(relations), "unique ordered actual relation labels")
    setup, owned_labels = [], []
    for item in row["setup"]:
        need(type(item) is dict and item.get("operation") in SETUP_FIELDS, "known actual setup operation")
        keys(item, SETUP_FIELDS[item["operation"]], where="complete actual setup operation")
        need(item["status"] == "RETURNED" and type(item["label"]) is str, "actual setup returned")
        if item["operation"] == "api.make":
            need(shape_count(item["shape"]) == len(item["values"]) and item["dtype"] == "float64"
                 and all(type(x) in (int, float) and math.isfinite(x) for x in item["values"]),
                 "complete actual creation parameters")
            boolean(item["requires_grad"], "actual creation requires_grad")
        elif item["operation"] == "api.copy_into":
            need(item["returned_original_destination"] is True, "actual copy_ destination return")
        elif item["operation"] == "Tensor.permute":
            need(type(item["axes"]) is list and all(type(x) is int for x in item["axes"]),
                 "complete actual permutation arguments")
        if item["operation"] in CREATION_OPERATIONS:
            owned_labels.append(item["label"])
        setup.append(copy.deepcopy(item))
    queries = []
    for item in row["gradient_queries"]:
        keys(item, QUERY_FIELDS, ("snapshot_label",), "complete actual gradient query")
        need(item["status"] == "OBSERVED" and type(item["label"]) is str, "complete actual gradient query")
        boolean(item["returned_none"], "actual gradient result presence")
        if item["returned_none"]:
            need("snapshot_label" not in item, "None gradient has no invented snapshot")
        else:
            need(item.get("snapshot_label") == item["label"] and item["label"] in snapshots,
                 "actual gradient query joins its complete snapshot")
            owned_labels.append(item["label"])
        queries.append(copy.deepcopy(item))
    need(len(owned_labels) == len(set(owned_labels)), "all actual owned labels are unique")
    actions, closed_labels, explicit = row["cleanup"], [], []
    final_started = False
    for action in actions:
        keys(action, CLEANUP_FIELDS, where="complete original cleanup action")
        need(action["status"] == "RETURNED" and action["returned_none"] is True
             and action["explicit_native_release"] is (backend == "native")
             and action["Torch_close_equivalence_claimed"] is False,
             "each backend completed its own actual cleanup contract")
        need(type(action["tensor_labels"]) is list and bool(action["tensor_labels"])
             and all(type(label) is str for label in action["tensor_labels"]), "complete actual wrapper label group")
        if action["phase"] == "explicit-seed-close-before-gradient-read":
            need(not final_started, "explicit seed close precedes final cleanup")
            explicit.append(action)
        else:
            need(action["phase"] == "final-cleanup", "known actual cleanup phase")
            final_started = True
        closed_labels.extend(action["tensor_labels"])
    need(len(closed_labels) == len(set(closed_labels)) and set(closed_labels) == set(owned_labels),
         "each actual owned label is covered exactly once by successful cleanup")
    need(len(explicit) == (1 if plan.get("close_seed_after_backward") else 0),
         "actual explicit seed-close phase follows unchanged plan")
    if backend == "native":
        native_evidence.empty(row["empty_after_case"], row["name"])
    else:
        same(row["empty_after_case"], dict(native_Owner_predicate_executed=False,
             Torch_close_equivalence_claimed=False, api_close_is_noop=True,
             wrapper_release_phase="after case return and gc.collect; not a Torch Owner proof"),
             "complete actual reference cleanup statement, without fabricated Owner equivalence")
    operations = [project_operation(item, backend, row["name"], native_evidence)
                  for item in row["backward_operations"]]
    need(bool(operations) and len({item["label"] for item in operations}) == len(operations),
         "all actual backward operations in order")
    mirrors = {}
    for name in ("existing_leaf_gradient_before_target", "seed_gradient_binding_before_target",
                 "seed_gradient_binding_after_target"):
        if name in row:
            value = row[name]
            if value is None:
                need(name == "seed_gradient_binding_after_target", "only queried post-target binding may be None")
                mirrors[name] = None
            else:
                need(type(value) is dict and value.get("label") in snapshots, "actual optional snapshot mirror")
                same(value, snapshots[value["label"]], "entire optional snapshot mirrors the original observation")
                mirrors[name] = value["label"]
    if "existing_seed_gradient_value_and_storage_unchanged" in row:
        before, after = row["seed_gradient_binding_before_target"], row["seed_gradient_binding_after_target"]
        need(after is not None, "actual post-target seed binding present")
        expected = (before["logical_f64_hex"] == after["logical_f64_hex"]
                    and before["storage_key"] == after["storage_key"] and before["version"] == after["version"])
        same(row["existing_seed_gradient_value_and_storage_unchanged"], expected,
             "actual seed binding preservation recomputed from original observations")
        mirrors["existing_seed_gradient_value_and_storage_unchanged"] = expected
    if "actual_saved_seed_probe_outcome" in row:
        probes = [op for op in operations if op["label"] == "seed-own-saved-backward"]
        need(len(probes) == 1 and probes[0]["outcome"] == row["actual_saved_seed_probe_outcome"],
             "actual saved-seed probe result joins its own backward")
        mirrors["actual_saved_seed_probe_outcome"] = row["actual_saved_seed_probe_outcome"]
    return dict(name=row["name"], status=row["status"], setup=setup, snapshots=projected,
        relations=relations, backward_operations=operations, gradient_queries=queries,
        optional_actual_observations=mirrors,
        cleanup=dict(all_actual_actions_returned_None=True, all_actual_owned_labels_closed=True,
            actual_owned_labels=owned_labels, explicit_seed_close_returned=bool(explicit)),
        source_prediction_used_as_verdict=False)


def project_suite(context, suite, backend, child, child_out):
    keys(suite, SUITE_FIELDS, where="whole original successful suite report")
    context["N"].validate_suite(context["native_context"], suite, backend == "native")
    need(suite["actual_fixed_Torch_source_commit"] == context["native_context"]["plan"]["actual_fixed_Torch_source_commit"]
         and suite["actual_backend_identity_admission"] == "performed by the original external caller"
         and suite["observation_scope"] == "real operation outcomes, raw values, Storage, Version, exceptions and lifecycle",
         "complete original actual-suite scope")
    evidence = NativeEvidence(context["native_context"], child, child_out) if backend == "native" else None
    projections = [project_case(row, backend, plan, evidence)
                   for row, plan in zip(suite["cases"], context["native_context"]["plan"]["cases"])]
    need(len(projections) == 16 and len(suite["cases"]) == 16
         and suite["actual_backward_call_count"] == sum(len(row["backward_operations"]) for row in suite["cases"])
         and suite["actual_backward_raised_count"] == sum(op["outcome"] == "RAISED"
                for row in suite["cases"] for op in row["backward_operations"]),
         "whole actual sixteen-case operation census")
    return projections, ([] if evidence is None else evidence.checks)


def load_contexts(args):
    root = args.repository.absolute()
    need(root.resolve(strict=True) == root and root == Path.cwd().resolve(strict=True)
         and root == Path(__file__).resolve(strict=True).parents[4],
         "same canonical repository and executing comparator")
    input_path = args.input.absolute()
    need(input_path == root/PREFIX/"complete-inputs.json", "fixed actual16 comparison input")
    raw = input_path.read_bytes()
    need(hashlib.sha256(raw).hexdigest() == args.input_sha256, "caller-bound entire actual16 input")
    I = decode(raw)
    need(I["schema"] == "heptatorch.permute-version.owned-leaf-native-input.v1"
         and I["status"] == "PENDING_ACTUAL_NATIVE_AND_REFERENCE", "independent pending actual16 input")
    need(I["roles"]["comparator"]["path"] == PREFIX+"/compare_actual_pressure.py"
         and fixed(root, I["roles"]["comparator"])[0] == Path(__file__).resolve(strict=True),
         "this exact own-pinned comparator without an input hash cycle")
    N = module(root, I["roles"]["driver"], "actual16_comparison_original_native_collector")
    N_args = argparse.Namespace(repository=root, input=input_path, input_sha256=args.input_sha256,
                                fixture_sha256=args.main_fixture_sha256)
    native = N.load_context(N_args, "pressure16_semantic_native")
    same(native["I"], I, "whole unchanged native collector input")
    R = module(root, I["roles"]["reference_driver"], "actual16_comparison_original_reference_collector")
    RI_pin = I["roles"]["reference_input"]
    RI_path, RI_raw = fixed(root, RI_pin)
    RI = decode(RI_raw)
    same(RI["program"], I["roles"]["reference_driver"], "fixed reference collector physical source")
    same(RI["roles"]["plan"], I["roles"]["plan"], "one unchanged complete16 plan")
    same(RI["roles"]["suite"], I["roles"]["suite"], "one unchanged actual Tensor suite")
    R_args = argparse.Namespace(repository=root, input=RI_path, input_sha256=RI_pin["sha256"])
    reference = R.load_context(R_args, False)
    same(reference["I"], RI, "whole owned-leaf reference collector input")
    same(RI["constructor_contract"], I["reference_constructor_contract"],
         "same explicitly versioned owned-leaf constructor contract")
    same(R.CONSTRUCTOR_CONTRACT, RI["constructor_contract"],
         "complete executing reference source binds the constructor contract")
    same(reference["plan"], native["plan"], "identical actual construction plan")
    same(RI["expected_case_names"], I["expected_case_names"], "same actual ordered sixteen cases")
    need(len(I["expected_case_names"]) == 16 and len(set(I["expected_case_names"])) == 16
         and "torch" not in sys.modules, "no Torch or Tensor execution in comparator")
    return dict(root=root, I=I, N=N, R=R, native_context=native,
                reference_context=reference, native_args=N_args, reference_args=R_args)


def validate_native_collection(context, out, evidence):
    C = context["native_context"]
    I, D = context["I"], C["D"]
    report, fact = read_json(C, out/"collection-report.json")
    evidence["complete_original_collection_report"] = dict(fact=fact, value=report)
    evidence["complete_output_custody"] = check_original_custody(
        C, out, "heptatorch.permute-version.native16-output-custody.v1")
    expected = dict(schema=NATIVE_SCHEMA,
        status="PASS_COMPLETE_NATIVE16_OBSERVATIONS_PENDING_FIXED_TORCH_COMPARISON",
        actual_CPython=True, actual_Torch_in_collector=False, actual_native_in_collector=False,
        full_PyTorch_qualification=False, native_numeric_qualification=False,
        original_54_cases_and_comparator_modified=False,
        numerical_snapshot_prediction_used_as_verdict=False,
        complete_retention_errors=[], primary_present=False,
        input=C["input_pin"], fixture=C["fixture"],
        actual_completed_native_processes=2, actual_completed_cases=32, actual_empty_Owner_proofs=32)
    for key, value in expected.items():
        same(report[key], value, "original native collection field "+key)
    rows = report["complete_processes"]
    need(type(rows) is list and [row["side"] for row in rows] == ["a", "b"],
         "both original native children in exact order")
    manifest = report["complete_candidate_manifest"]
    keys(manifest, ("fact", "value"), where="original complete candidate manifest")
    actual_manifest, unused = read_json(C, manifest["fact"]["path"], manifest["fact"])
    same(actual_manifest, manifest["value"], "entire same original candidate-copy manifest")
    need(actual_manifest["candidate"] == C["J"]["candidate"]
         and actual_manifest["component"] == C["J"]["component"]
         and actual_manifest["candidate_profile"]["fixture"] == C["fixture"],
         "actual composed HIA image and independent candidate profile")
    interpreter = report["actual_native_interpreter"]
    unused, actual_python = read_original(C, interpreter["path"], interpreter)
    same(actual_python, interpreter, "same actual native interpreter bytes and physical identity")
    evidence["complete_process_revalidations"] = []
    results = {}
    for row in rows:
        side = row["side"]
        process_dir, child_out = out/"processes"/side, out/"children"/side
        need(row["status"] == "PASS_COMPLETE_ACTUAL_NATIVE16_PROCESS"
             and row["complete_retention_errors"] == [], "whole successful original native process")
        argv = [interpreter["path"], "-I", "-S", "-B", str(context["root"]/I["roles"]["driver"]["path"]),
            "child", "--repository", str(context["root"]), "--input", str(context["native_args"].input),
            "--input-sha256", context["native_args"].input_sha256,
            "--fixture-sha256", context["native_args"].fixture_sha256,
            "--candidate-manifest", manifest["fact"]["path"],
            "--candidate-sha256", manifest["fact"]["identity"]["sha256"],
            "--side", side, "--output", str(child_out)]
        same(row["argv"], argv, "entire actual native -I -S -B child argv")
        runner, runner_fact = read_json(C, process_dir/"runner.json", row["complete_original_runner"]["fact"])
        same(runner, row["complete_original_runner"]["value"], "entire original native runner")
        streams = D.verify_process(C["C"], C["adapter"], C["env"], process_dir, runner, argv, context["root"])
        same(streams, row["complete_streams"], "original600s/EOF/cleanup stream readback")
        for channel in ("stdout", "stderr"):
            same(streams[channel], row["complete_original_"+channel], "whole native original "+channel)
        child, child_fact = read_json(C, child_out/"child-report.json", row["complete_child_report"]["fact"])
        same(child, row["complete_child_report"]["value"], "entire original native child report")
        suite = context["N"].validate_child(C, child, child_out, side, manifest["fact"])
        same(suite, row["complete_suite_report"], "entire native collection/suite join")
        progress, progress_fact = read_json(C, child_out/"native-adapter"/"suite-progress.json",
                                           row["complete_last_suite_progress"]["fact"])
        same(progress, row["complete_last_suite_progress"]["value"], "entire native process progress mirror")
        same(progress, suite, "whole final original native progress equals actual suite")
        readback = check_saved_row(C, out, row, "complete_readback_fact")
        projected, owner_checks = project_suite(context, suite, "native", child, child_out)
        evidence["complete_process_revalidations"].append(dict(side=side, original_argv=argv,
            original_runner_fact=runner_fact, complete_original_streams=streams,
            original_child_fact=child_fact, original_progress_fact=progress_fact,
            original_readback_fact=readback["fact"], original_validate_child_return_equal=True,
            complete_checkpoint_revalidations=owner_checks))
        results[side] = dict(complete_actual_case_projections=projected,
                            complete_original_case_facts=child["case_outputs"])
    left, right = [row["complete_child_report"]["value"] for row in rows]
    need(left["actual_process_pid"] != right["actual_process_pid"], "two distinct actual native child PIDs")
    same(left["actual_native_image"], right["actual_native_image"], "both actual cold sides share the admitted source image")
    C["adapter"].recorded_inputs(C["env"], report["complete_inputs_after"])
    return results


def validate_reference_collection(context, out, python, evidence):
    C = context["reference_context"]
    I, D = C["I"], context["native_context"]["D"]
    report, fact = read_json(C, out/"report.json")
    evidence["complete_original_collection_report"] = dict(fact=fact, value=report)
    evidence["complete_output_custody"] = check_original_custody(
        C, out, "heptatorch.permute-version.owned-leaf-reference-output-custody.v1")
    expected = dict(schema=REFERENCE_SCHEMA,
        status="PASS_COMPLETE_FIXED_TORCH_SEED_ALIAS_OBSERVATIONS",
        reference_only=True, population="seed-alias-pressure", population_count=16,
        actual_CPython=True, actual_native=False, full_PyTorch_qualification=False,
        native_qualification_granted=False, Version_candidate_loaded=False,
        original_54_cases_and_comparator_modified=False,
        numerical_snapshot_prediction_used_as_verdict=False,
        strict_cross_backend_comparison_performed=False,
        expected_reference_processes=2, actual_completed_reference_processes=2,
        complete_retention_errors=[], primary_present=False,
        complete_fixed_input=C["input_fact"], complete_fixed_sources=I["files"],
        complete_case_plan=C["plan"], expected_case_names=I["expected_case_names"],
        unchanged_suite=I["roles"]["suite"],
        reference_constructor_contract=I["constructor_contract"])
    for key, value in expected.items():
        same(report[key], value, "original reference collection field "+key)
    python = python.absolute()
    need(python.resolve(strict=True) == python and not python.is_symlink(),
         "actual original private interpreter, without substitution")
    unused, interpreter_fact = read_original(C, python, report["actual_private_interpreter"])
    same(interpreter_fact, report["actual_private_interpreter"], "entire original private interpreter identity")
    rows = report["complete_observations"]
    need(type(rows) is list and [row["side"] for row in rows] == ["a", "b"],
         "both original fixed-reference child processes")
    results, outcomes = {}, []
    evidence["complete_process_revalidations"] = []
    for row in rows:
        side = row["side"]
        process_dir, child_out = out/"processes"/side, out/"children"/side
        need(row["status"] == "PASS_COMPLETE_FIXED_TORCH16_REFERENCE"
             and row["supervisor_call_returned"] is True, "entire original successful reference process")
        argv = [str(python), "-I", "-B", str(context["root"]/I["program"]["path"]), "child",
            "--repository", str(context["root"]), "--input", str(context["reference_args"].input),
            "--input-sha256", context["reference_args"].input_sha256,
            "--side", side, "--output", str(child_out)]
        same(row["argv"], argv, "entire actual private -I -B reference argv")
        runner, runner_fact = read_json(C, process_dir/"runner.json", row["complete_original_supervisor_fact"])
        same(runner, row["complete_original_supervisor"], "entire original reference supervisor")
        streams = D.verify_process(C["C"], C["adapter"], C["env"], process_dir, runner, argv, context["root"])
        same(streams, row["complete_streams"], "complete original reference stdout/stderr")
        need(runner["argv"] == argv and runner["timeout_seconds"] == 600
             and runner["started"] is True and runner["exit_code"] == 0
             and runner["stdout_EOF"] is True and runner["stderr_EOF"] is True
             and runner["forced_cleanup"] is False and not runner.get("timed_out")
             and not runner.get("execution_error") and not runner.get("error")
             and runner["cleanup_errors"] == [] and runner["running_descendants_after_cleanup"] == []
             and runner["terminated_process_groups"] == []
             and runner["termination_method"] == "exact-PID-starttime-and-pidfd-signals",
             "all original reference600s/EOF/cleanup predicates preserved")
        child, child_fact = read_json(C, child_out/"report.json", row["complete_child_report"]["fact"])
        same(child, row["complete_child_report"]["value"], "whole original fixed-Torch child")
        readback = check_saved_row(C, out, row, "immutable_readback_fact")
        rechecked = copy.deepcopy(row)
        context["R"].validate_child(C, rechecked, child, process_dir, child_out, argv)
        same(rechecked, row, "complete original case readbacks and all original private11 custody fields")
        suite = child["complete_suite_report"]
        projected, no_owner_proofs = project_suite(context, suite, "torch", child, child_out)
        need(no_owner_proofs == [], "no reference native Owner proof invented")
        evidence["complete_process_revalidations"].append(dict(side=side, original_argv=argv,
            original_runner_fact=runner_fact, complete_original_streams=streams,
            original_child_fact=child_fact, original_readback_fact=readback["fact"],
            original_validate_child_and_private11_reexecuted=True,
            complete_original_private_custody_readback=rechecked["complete_private_custody_readback"]))
        results[side] = dict(complete_actual_case_projections=projected,
                            complete_original_case_facts=child["case_outputs"])
        for ordinal, case in enumerate(child["cases"]):
            outcomes.append(dict(side=side, ordinal=ordinal, name=case["name"],
                complete_original_backward_operations=case["backward_operations"],
                complete_original_relations=case["relations"],
                complete_original_case_fact=child["case_outputs"][ordinal],
                source_prediction_used_as_verdict=False))
    same(report["complete_actual_outcomes"], outcomes, "all32 original whole reference outcome mirrors")
    left, right = [row["complete_child_report"]["value"] for row in rows]
    need(left["actual_process"]["pid"] != right["actual_process"]["pid"]
         and left["actual_process"]["argv"] != right["actual_process"]["argv"],
         "two independent actual reference processes")
    same(left["actual_process"]["python"], right["actual_process"]["python"],
         "two real reference children use the same original private interpreter")
    C["adapter"].recorded_inputs(C["env"], report["complete_inputs_after"])
    same(report["complete_actual_input_reads"], report["complete_inputs_after"],
         "complete original reference collector input-read census")
    return results


def differences(left, right, path=""):
    result = []
    if type(left) is not type(right):
        return [dict(path=path or "/", kind="type", left=left, right=right,
                     left_type=type(left).__name__, right_type=type(right).__name__)]
    if type(left) is dict:
        for key in sorted(set(left) | set(right)):
            child = path+"/"+key.replace("~", "~0").replace("/", "~1")
            if key not in left or key not in right:
                row = dict(path=child, kind="presence", left_present=key in left, right_present=key in right)
                if key in left:
                    row["left"] = left[key]
                if key in right:
                    row["right"] = right[key]
                result.append(row)
            else:
                result.extend(differences(left[key], right[key], child))
    elif type(left) is list:
        if len(left) != len(right):
            result.append(dict(path=path or "/", kind="length", left=len(left), right=len(right)))
        for index in range(max(len(left), len(right))):
            child = path+"/"+str(index)
            if index >= len(left) or index >= len(right):
                row = dict(path=child, kind="presence", left_present=index < len(left), right_present=index < len(right))
                if index < len(left):
                    row["left"] = left[index]
                if index < len(right):
                    row["right"] = right[index]
                result.append(row)
            else:
                result.extend(differences(left[index], right[index], child))
    elif left != right:
        result.append(dict(path=path or "/", kind="value", left=left, right=right))
    return result


def compare_pair(kind, ordinal, left_label, right_label, left, right):
    a = left["complete_actual_case_projections"][ordinal]
    b = right["complete_actual_case_projections"][ordinal]
    need(a["name"] == b["name"], "pair the same original case ordinal and name")
    delta = differences(a, b)
    return dict(kind=kind, ordinal=ordinal, name=a["name"], left=left_label, right=right_label,
        complete_left_original_case_fact=left["complete_original_case_facts"][ordinal],
        complete_right_original_case_fact=right["complete_original_case_facts"][ordinal],
        equal=not delta, complete_differences=delta, difference_count=len(delta),
        field_contract=FIELD_SCHEMA, source_prediction_used_as_verdict=False,
        full_PyTorch_qualification=False)


class SemanticDifference(RuntimeError):
    pass


def run(args):
    native_out, reference_out = args.native_output.absolute(), args.reference_output.absolute()
    need(native_out != reference_out and native_out not in reference_out.parents
         and reference_out not in native_out.parents, "separate two original collector output trees")
    out = fresh_output(args.output, (native_out, reference_out))
    report = dict(schema=SCHEMA, status="ENTERED", field_contract=field_contract(),
        actual_CPython=True, actual_Torch_execution_in_comparator=False,
        actual_native_execution_in_comparator=False,
        strict_cross_backend_comparison_performed=False,
        native_numeric_qualification=False, full_PyTorch_qualification=False,
        original_54_cases_and_comparator_modified=False,
        numerical_snapshot_prediction_used_as_verdict=False,
        complete_evidence_readback={"native":{}, "reference":{}},
        complete_actual_projections={}, complete_comparisons=[],
        complete_validation_errors=[], complete_retention_errors=[])
    context = None
    primary = None
    original_modules = set(sys.modules)
    native = reference = None

    def retain_error(stage, error, retention=False):
        nonlocal primary
        target = report["complete_retention_errors" if retention else "complete_validation_errors"]
        target.append(dict(stage=stage, complete_error=complete_error(error)))
        if primary is None:
            primary = error
        elif error is not primary:
            primary.add_note(stage + " also failed: " + repr(error))
        report["status"] = FAIL

    try:
        context = load_contexts(args)
        report["complete_input_pin"] = context["native_context"]["input_pin"]
        report["complete_fixed_input"] = context["I"]
        report["main_fixture"] = context["native_context"]["fixture"]
        report["owned_leaf_reference_input"] = context["I"]["roles"]["reference_input"]
        report["reference_constructor_contract"] = context["I"]["reference_constructor_contract"]
        report["unchanged_suite"] = context["I"]["roles"]["suite"]
        report["unchanged_plan"] = context["I"]["roles"]["plan"]
        try:
            native = validate_native_collection(context, native_out, report["complete_evidence_readback"]["native"])
            report["complete_actual_projections"]["native"] = native
        except BaseException as error:
            retain_error("complete-original-native-readback", error)
        try:
            reference = validate_reference_collection(context, reference_out, args.python,
                                                       report["complete_evidence_readback"]["reference"])
            report["complete_actual_projections"]["reference"] = reference
        except BaseException as error:
            retain_error("complete-original-reference-and-private11-readback", error)
        if primary is None:
            for side in ("a", "b"):
                for ordinal in range(16):
                    report["complete_comparisons"].append(compare_pair(
                        "cross-backend", ordinal, "native/"+side, "reference/"+side,
                        native[side], reference[side]))
            for name, values in (("native", native), ("reference", reference)):
                for ordinal in range(16):
                    report["complete_comparisons"].append(compare_pair(
                        name+"-cold-stability", ordinal, name+"/a", name+"/b",
                        values["a"], values["b"]))
            pairs = report["complete_comparisons"]
            need(len(pairs) == 64
                 and sum(row["kind"] == "cross-backend" for row in pairs) == 32
                 and sum(row["kind"] == "native-cold-stability" for row in pairs) == 16
                 and sum(row["kind"] == "reference-cold-stability" for row in pairs) == 16,
                 "all32 cross-backend and both16 cold comparisons")
            report["strict_cross_backend_comparison_performed"] = True
            report["complete_comparison_census"] = dict(
                pairs=64, cross_backend_pairs=32, native_cold_pairs=16, reference_cold_pairs=16,
                equal_pairs=sum(row["equal"] for row in pairs),
                unequal_pairs=sum(not row["equal"] for row in pairs),
                difference_leaves=sum(row["difference_count"] for row in pairs))
            if not all(row["equal"] for row in pairs):
                report["status"] = DIFFERENT
                report["original_semantic_verdict"] = DIFFERENT
                raise SemanticDifference("actual shared-observable differences; every original case, projection and difference retained")
            report["status"] = PASS
            report["original_semantic_verdict"] = PASS
    except BaseException as error:
        if isinstance(error, SemanticDifference):
            primary = error
        else:
            retain_error("comparison-context-or-semantic-processing", error)
    finally:
        if context is not None:
            for label in ("native_context", "reference_context"):
                try:
                    original = context[label]
                    report["complete_"+label+"_input_recheck"] = original["env"]["inputs"].recheck()
                except BaseException as error:
                    retain_error("whole-final-"+label+"-input-recheck", error, True)
        try:
            need("torch" not in sys.modules, "no Torch imported or executed by comparison")
            report["Torch_absent_from_comparator"] = True
            added = sorted(set(sys.modules)-original_modules)
            # Registered adapters are source-bound originals. Only their two
            # independent namespace roots may be removed; originals themselves
            # keep their normal temporary common-module restoration.
            removable = ("frontend_pressure16_semantic_native_", "seed_alias_reference_")
            removed = []
            for name in added:
                if name.startswith(removable):
                    del sys.modules[name]
                    removed.append(name)
            report["complete_registered_module_cleanup"] = dict(
                newly_present_modules=added, removed_original_adapter_names=removed,
                original_module_names_preserved=sorted(original_modules-set(sys.modules)) == [])
            need(report["complete_registered_module_cleanup"]["original_module_names_preserved"],
                 "no pre-existing Python module registration removed")
        except BaseException as error:
            retain_error("original-module-namespace-finalization", error, True)
        report["primary_present"] = primary is not None
        if primary is not None:
            report["complete_primary"] = complete_error(primary)
        written = {}
        for name, value in (("field-contract.json", report["field_contract"]), ("comparison-report.json", report)):
            try:
                written[name] = write_whole(out/name, value)
            except BaseException as error:
                retain_error("whole-"+name+"-write", error, True)
        if "comparison-report.json" in written:
            try:
                raw = (out/"comparison-report.json").read_bytes()
                same(identity(raw), {k:written["comparison-report.json"][k]
                     for k in ("bytes","sha256","blob_sha")}, "saved whole comparison report console identity")
                emit_complete_json("actual16-complete-shared-observable-comparison", raw)
            except BaseException as error:
                retain_error("whole-comparison-report-console", error, True)
        terminal = dict(schema=SCHEMA+".terminal", status=report["status"],
            original_semantic_verdict=report.get("original_semantic_verdict"),
            primary_present=primary is not None, complete_written_records=written,
            complete_validation_errors=report["complete_validation_errors"],
            complete_retention_errors=report["complete_retention_errors"],
            full_PyTorch_qualification=False, native_numeric_qualification=False,
            numerical_snapshot_prediction_used_as_verdict=False)
        if primary is not None:
            terminal["complete_primary"] = complete_error(primary)
        try:
            terminal_fact = write_whole(out/"comparison-terminal.json", terminal)
            emit_complete_json("actual16-complete-comparison-terminal",
                               (out/"comparison-terminal.json").read_bytes())
        except BaseException as error:
            if primary is None:
                primary = error
            elif error is not primary:
                primary.add_note("complete final comparison terminal retention also failed: " + repr(error))
        # A semantic difference or any custody/retention failure still exits
        # nonzero after preserving all available complete original evidence.
    if primary is not None:
        raise primary
    need(report["status"] == PASS, "only the explicit shared-observable pass exits zero")
    print(PASS, flush=True)


def main():
    need(sys.implementation.name == "cpython" and sys.version_info[:2] == (3, 12)
         and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
         and __debug__ and not sys.flags.optimize and "torch" not in sys.modules,
         "actual isolated unoptimized no-site CPython3.12, without Torch")
    parser = argparse.ArgumentParser(allow_abbrev=False)
    for option in ("repository", "input", "native-output", "reference-output", "python", "output"):
        parser.add_argument("--"+option, type=Path, required=True)
    parser.add_argument("--input-sha256", required=True)
    parser.add_argument("--main-fixture-sha256", required=True)
    run(parser.parse_args())


if __name__ == "__main__":
    main()
