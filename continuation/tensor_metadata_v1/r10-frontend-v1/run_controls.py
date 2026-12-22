#!/usr/bin/env python3
"""Whole-source Tensor metadata controls with an explicit binary transport boundary."""
from contextlib import contextmanager
import hashlib
import json
import os
from pathlib import Path
import struct
import sys
import threading
import types

ROOT = Path(__file__).resolve().parents[3]
HANDLE = (1 << 32) | (1 << 24) | 1
STORAGE = (1 << 32) | (2 << 24) | 1
VERSION = (1 << 32) | (3 << 24) | 1


def need(ok, message):
    if not ok:
        raise RuntimeError("metadata controls: " + message)


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest(),
                blob_sha=hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest())


def pinned(raw, pin):
    actual = identity(raw)
    need(all(actual[key] == pin[key] for key in actual), "whole source identity: " + pin["path"])
    return actual


def write_new(path, obj):
    raw = (json.dumps(obj, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()
    with Path(path).open("xb") as stream:
        stream.write(raw)
        stream.flush()
        os.fsync(stream.fileno())
    need(Path(path).read_bytes() == raw, "whole report readback")
    return identity(raw)


@contextmanager
def load_subject(candidate_raw, plan, output_root):
    values_path = ROOT / plan["values_source"]["path"]
    values_raw = values_path.read_bytes()
    pinned(values_raw, plan["values_source"])
    subject_root = output_root / "metadata-subject"
    subject_root.mkdir()
    package_name = "_heptatorch_metadata_controls_" + str(os.getpid())
    names = [package_name, package_name + ".values", package_name + ".tensors"]
    need(not any(name in sys.modules for name in names), "fresh private subject module names")
    package = types.ModuleType(package_name)
    package.__path__ = [str(subject_root)]
    sys.modules[package_name] = package
    copied = []
    try:
        for name, raw in (("values", values_raw), ("tensors", candidate_raw)):
            path = subject_root / (name + ".py")
            with path.open("xb") as stream:
                stream.write(raw)
            module_name = package_name + "." + name
            module = types.ModuleType(module_name)
            module.__file__ = str(path)
            module.__package__ = package_name
            sys.modules[module_name] = module
            setattr(package, name, module)
            exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), module.__dict__)
            copied.append((path, raw))
        yield package.tensors
    finally:
        for name in reversed(names):
            sys.modules.pop(name, None)
        for path, raw in copied:
            need(path.read_bytes() == raw, "whole loaded subject source remained unchanged")
        need(values_path.read_bytes() == values_raw, "whole original values dependency remained unchanged")


def invoke(value, accessor):
    result = getattr(value, accessor["name"])
    return result() if accessor["kind"] == "method" else result


def exception_type(call):
    try:
        call()
    except BaseException as error:
        return type(error), str(error)
    raise RuntimeError("metadata controls: expected refusal did not occur")


def reference_tensor(torch, dtype, layout):
    base = torch.empty(layout["storage_elements"], dtype=getattr(torch, dtype["name"]), device="cpu")
    if dtype["name"] not in ("bool", "int64"):
        base.requires_grad_(True)
    value = torch.as_strided(base, tuple(layout["shape"]), tuple(layout["strides"]), layout["offset"])
    need(list(value.shape) == layout["shape"] and list(value.stride()) == layout["strides"],
         "actual reference retained complete requested layout")
    need(value.storage_offset() == layout["offset"], "actual reference offset uses elements")
    need(value.element_size() == dtype["width"], "fixed reference dtype byte width")
    need(value.untyped_storage().nbytes() == layout["storage_elements"] * dtype["width"],
         "actual reference allocation byte size")
    return value


def wire(value, dtype, mutation=None):
    words = [0] * 16
    shape, strides = tuple(value.shape), tuple(value.stride())
    words[0:3] = [len(shape), value.numel(), int(value.requires_grad)]
    words[3:3 + len(shape)] = shape
    words[7:7 + len(shape)] = strides
    words[11:16] = [STORAGE, VERSION, 0, value.storage_offset() * dtype["width"],
                    value.untyped_storage().nbytes()]
    typed = [dtype["code"], dtype["width"], 7, int(value.is_leaf)]
    record_value, typed_value = HANDLE, dtype["code"]
    if mutation == "reply-handle":
        record_value += 1
    elif mutation == "unknown-dtype":
        typed[0] = typed_value = 3
    elif mutation == "wrong-width":
        typed[1] = 4
    elif mutation == "typed-value":
        typed_value = 0
    elif mutation == "zero-incarnation":
        typed[2] = 0
    elif mutation == "invalid-leaf":
        typed[3] = 2
    elif mutation == "rank-five":
        words[0] = 5
    elif mutation == "requires-grad-two":
        words[2] = 2
    elif mutation == "unaligned-offset":
        words[14] += 1
    elif mutation == "unaligned-storage":
        words[15] += 1
    elif mutation == "storage-tag":
        words[11] = (1 << 32) | (1 << 24) | 1
    elif mutation == "version-tag":
        words[12] = (1 << 32) | (2 << 24) | 1
    elif mutation == "storage-generation":
        words[11] = (2 << 24) | 1
    elif mutation == "version-generation":
        words[12] = (3 << 24) | 1
    elif mutation == "logical-count":
        words[1] += 1
    public13, public96 = struct.pack("<16Q", *words), struct.pack("<4Q", *typed)
    if mutation == "public13-short":
        public13 = public13[:-1]
    if mutation == "public96-short":
        public96 = public96[:-1]
    return [dict(value=record_value, payload=public13),
            dict(value=typed_value, payload=public96)]


def controlled_subject(module, value, dtype, mutation=None):
    class ControlledTransport(module.Runtime):
        def _exchange_locked(self, commands):
            need(commands == [(13, HANDLE, 0), (96, HANDLE, 0)],
                 "one original paired metadata request and no other native command")
            self.requests.append([list(command) for command in commands])
            return wire(value, dtype, mutation)

        def _save_failure(self, status, original_error):
            self.failure_checkpoints.append(dict(status=status, type=type(original_error).__name__,
                                                 message=str(original_error)))

    # The public Runtime constructor requires an actual qualified native image.
    # This SOURCE test explicitly supplies only its binary transport boundary.
    runtime = object.__new__(ControlledTransport)
    runtime._closed, runtime._broken = False, False
    runtime._pid = os.getpid()
    runtime._lock = threading.RLock()
    runtime._pending, runtime._handles = [], {HANDLE: 1}
    runtime._errors, runtime.requests, runtime.failure_checkpoints = [], [], []
    runtime._session = types.SimpleNamespace(frames=0)
    tensor = module.Tensor(runtime, HANDLE, key=module._KEY)
    return runtime, tensor


def dispose(runtime, tensor):
    tensor._finalizer.detach()
    tensor._closed = True
    runtime._closed = True


def run_controls(torch, candidate_raw, component, plan, output_root):
    need(type(candidate_raw) is bytes, "complete candidate byte input")
    need(type(component) is dict and type(plan) is dict, "complete decoded inputs")
    pinned(candidate_raw, plan["candidate"])
    need(component["complete_after"].encode() == candidate_raw, "whole candidate matches component")
    before = component["complete_before"].encode()
    pinned(before, component["source_parent"])
    replay = before
    for edit in component["literal_edits"]:
        offset, old, new = edit["utf8_offset"], edit["old"].encode(), edit["new"].encode()
        need(replay[offset:offset + len(old)] == old, "exact forward literal")
        replay = replay[:offset] + new + replay[offset + len(old):]
    need(replay == candidate_raw, "whole component forward replay")
    for edit in reversed(component["literal_edits"]):
        offset, old, new = edit["utf8_offset"], edit["old"].encode(), edit["new"].encode()
        need(replay[offset:offset + len(new)] == new, "exact reverse literal")
        replay = replay[:offset] + old + replay[offset + len(new):]
    need(replay == before, "whole component inverse replay")
    need(str(torch.__version__) == plan["fixed_reference"]["version"], "fixed actual Torch version")
    need(torch.version.git_version == plan["fixed_reference"]["wheel_source_commit"], "fixed actual Torch wheel-build commit")
    output_root = Path(output_root).absolute()
    need(output_root.resolve() == output_root and output_root.is_dir(), "canonical existing output directory")
    report = dict(schema="heptatorch.tensor-metadata.actual-source-controls.v1", status="FAIL",
        source_candidate=identity(candidate_raw), source_parent=identity(before),
        actual_Torch_import=True, actual_Torch_version=str(torch.__version__),
        actual_Torch_wheel_source_commit=torch.version.git_version,
        inventory_tag_source_commit=plan["fixed_reference"]["tag_source_commit"],
        complete_candidate_module_executed=False, complete_original_values_module_executed=False,
        original_Runtime_metadata_decoder_executed=False,
        Runtime_constructor_executed=False, original_native_Owner_executed=False,
        candidate_HIA_execution=False, numerical_kernel_comparison=False,
        actual_native_qualification=False, full_PyTorch_rewrite_qualification=False,
        explicit_controlled_overrides=plan["controlled_overrides"],
        positive=[], malformed=[], lifecycle=[], readonly=[], arguments=[])
    primary = None
    try:
        with load_subject(candidate_raw, plan, output_root) as module:
            report["complete_candidate_module_executed"] = True
            report["complete_original_values_module_executed"] = True
            report["original_Runtime_metadata_decoder_executed"] = True
            for dtype in plan["dtypes"]:
                for layout in plan["layouts"]:
                    value = reference_tensor(torch, dtype, layout)
                    runtime, tensor = controlled_subject(module, value, dtype)
                    try:
                        actual, expected = {}, {}
                        for accessor in plan["accessors"]:
                            expected[accessor["name"]] = invoke(value, accessor)
                            actual[accessor["name"]] = invoke(tensor, accessor)
                            need(type(actual[accessor["name"]]) is int and
                                 actual[accessor["name"]] == expected[accessor["name"]],
                                 "actual Torch comparison: " + dtype["name"] + "/" +
                                 layout["id"] + "/" + accessor["name"])
                        need(len(runtime.requests) == 7 and not runtime._errors and
                             not runtime._broken and not runtime.failure_checkpoints,
                             "one complete metadata request per accessor without mutation")
                        raw_records = wire(value, dtype)
                        report["positive"].append(dict(dtype=dtype, layout=layout,
                            expected=expected, actual=actual, complete_requests=runtime.requests,
                            public13_hex=raw_records[0]["payload"].hex(),
                            public96_hex=raw_records[1]["payload"].hex()))
                    finally:
                        dispose(runtime, tensor)
            dtype = next(x for x in plan["dtypes"] if x["name"] == "float64")
            layout = next(x for x in plan["layouts"] if x["id"] == "matrix-holes")
            value = reference_tensor(torch, dtype, layout)
            for mutation in plan["malformed_metadata_controls"]:
                for accessor in plan["accessors"]:
                    runtime, tensor = controlled_subject(module, value, dtype, mutation)
                    try:
                        kind, message = exception_type(lambda: invoke(tensor, accessor))
                        need(kind is RuntimeError and runtime._broken and len(runtime.requests) == 1
                             and len(runtime._errors) == len(runtime.failure_checkpoints) == 1,
                             "original decoder refuses malformed metadata and closes transport")
                        first_error = runtime._errors[0]
                        need(first_error["postcondition_failed"] is True and
                             first_error["rollback_claimed"] is False,
                             "original native failure records retain their exact meaning")
                        second_kind, second_message = exception_type(lambda: invoke(tensor, accessor))
                        need(second_kind is RuntimeError and len(runtime.requests) == 1,
                             "a broken transport cannot be queried again")
                        report["malformed"].append(dict(control=mutation, accessor=accessor["name"],
                            error_type=kind.__name__, message=message,
                            original_failure=first_error, checkpoint=runtime.failure_checkpoints[0],
                            subsequent_error=second_message, complete_requests=runtime.requests))
                    finally:
                        dispose(runtime, tensor)
            for condition in plan["lifecycle_controls"]:
                for accessor in plan["accessors"]:
                    runtime, tensor = controlled_subject(module, value, dtype)
                    try:
                        if condition == "closed-tensor":
                            tensor._closed = True
                        elif condition == "closed-runtime":
                            runtime._closed = True
                        elif condition == "broken-runtime":
                            runtime._broken = True
                        elif condition == "different-process":
                            runtime._pid = -1
                        elif condition == "unowned-handle":
                            runtime._handles.clear()
                        kind, message = exception_type(lambda: invoke(tensor, accessor))
                        need(kind is RuntimeError and not runtime.requests,
                             "lifetime or Owner refusal occurs before transport")
                        report["lifecycle"].append(dict(condition=condition, accessor=accessor["name"],
                            error_type=kind.__name__, message=message, native_requests=0))
                    finally:
                        dispose(runtime, tensor)
            for dtype in plan["dtypes"]:
                value = reference_tensor(torch, dtype, layout)
                runtime, tensor = controlled_subject(module, value, dtype)
                try:
                    for name in plan["readonly_properties"]:
                        torch_kind, torch_message = exception_type(lambda: setattr(value, name, 99))
                        actual_kind, actual_message = exception_type(lambda: setattr(tensor, name, 99))
                        need(actual_kind is torch_kind is AttributeError and not runtime.requests,
                             "read-only property matches actual Torch and performs no metadata I/O")
                        report["readonly"].append(dict(dtype=dtype["name"], property=name,
                            torch_error_type=torch_kind.__name__, torch_message=torch_message,
                            actual_error_type=actual_kind.__name__, actual_message=actual_message))
                finally:
                    dispose(runtime, tensor)
            dtype = next(x for x in plan["dtypes"] if x["name"] == "float64")
            value = reference_tensor(torch, dtype, layout)
            runtime, tensor = controlled_subject(module, value, dtype)
            try:
                for name in plan["no_argument_methods"]:
                    for mode in ("positional", "keyword"):
                        args, kwargs = ((1,), {}) if mode == "positional" else ((), {"dim": 1})
                        torch_kind, torch_message = exception_type(
                            lambda: getattr(value, name)(*args, **kwargs))
                        actual_kind, actual_message = exception_type(
                            lambda: getattr(tensor, name)(*args, **kwargs))
                        need(actual_kind is torch_kind is TypeError and not runtime.requests,
                             "method argument refusal matches actual Torch before transport")
                        report["arguments"].append(dict(method=name, mode=mode,
                            torch_error_type=torch_kind.__name__, torch_message=torch_message,
                            actual_error_type=actual_kind.__name__, actual_message=actual_message))
            finally:
                dispose(runtime, tensor)
        observed = dict(positive_layout_dtype_rows=len(report["positive"]),
            positive_api_observations=7 * len(report["positive"]),
            malformed_api_refusals=len(report["malformed"]),
            postfailure_repeat_refusals=len(report["malformed"]),
            lifecycle_api_refusals=len(report["lifecycle"]),
            readonly_refusals=len(report["readonly"]), argument_refusals=len(report["arguments"]))
        observed["total_api_observations"] = sum(v for k, v in observed.items()
            if k != "positive_layout_dtype_rows")
        need(observed == plan["expected_populations"], "complete fixed population")
        report["observed_populations"] = observed
        report["status"] = "PASS_ACTUAL_TORCH_COMPLETE_SOURCE_AND_CONTROLLED_METADATA_TRANSPORT"
        return report
    except BaseException as error:
        primary = error
        report["exception"] = dict(type=type(error).__name__, message=str(error))
        raise
    finally:
        try:
            write_new(output_root / "metadata-report.json", report)
        except BaseException as error:
            if primary is None:
                raise
            primary.add_note("complete metadata report persistence also failed: " + repr(error))
