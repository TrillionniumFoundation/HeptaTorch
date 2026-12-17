#!/usr/bin/env python3
"""Run every original43688 public device recipe against real HIA extension objects."""
import argparse
import fcntl
import gc
import weakref
import hashlib
import importlib.metadata
import importlib.util
import json
import os
import operator
from pathlib import Path
import platform
import sys
import time
import traceback
import warnings

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
COMMON = dict(bytes=5265, sha256="af8fa79e5b584679f42e31cbb3b420887b647f7dab4e46c1d28f4735c290168f")
CONTRACT_SHA = "65223a5e8c7e01e9adc0e47621c10c3d8dabac36401f474f5c8870ed36dce670"
_common_path = ROOT / "tests/device_value_reference_v1/common.py"
_common_raw = _common_path.read_bytes()
if len(_common_raw) != COMMON["bytes"] or hashlib.sha256(_common_raw).hexdigest() != COMMON["sha256"]:
    raise ValueError("complete fixed ordinary reference helpers")
_spec = importlib.util.spec_from_file_location("device_value_reference_common", _common_path)
common = importlib.util.module_from_spec(_spec)
exec(compile(_common_raw, str(_common_path), "exec", dont_inherit=True, optimize=0), common.__dict__)
common.need(_common_path.read_bytes() == _common_raw, "whole helper source unchanged while loading")


def python_type(value):
    kind = type(value)
    return dict(module=kind.__module__, name=kind.__name__, qualname=kind.__qualname__)


class StringSubclass(str):
    pass


class IntSubclass(int):
    pass


class FloatSubclass(float):
    pass


class IndexOnly:
    def __init__(self, value):
        self.value = value
    def __index__(self):
        return self.value
    def __repr__(self):
        return "IndexOnly(" + repr(self.value) + ")"


class IntOnly:
    def __init__(self, value):
        self.value = value
    def __int__(self):
        return self.value
    def __repr__(self):
        return "IntOnly(" + repr(self.value) + ")"


class StrOnly:
    def __init__(self, value):
        self.value = value
    def __str__(self):
        return self.value
    def __repr__(self):
        return "StrOnly(" + repr(self.value) + ")"


class OrdinaryObject:
    def __repr__(self):
        return "OrdinaryObject()"


def materialize(recipe, results):
    kind = recipe["kind"]
    value = recipe.get("value")
    if kind == "device_ref":
        common.need(type(value) is int and value in results,
                    "referenced earlier actual device construction succeeded")
        return results[value]
    factories = {
        "str": str, "str_subclass": StringSubclass,
        "int": int, "int_subclass": IntSubclass,
        "float": float, "float_subclass": FloatSubclass,
        "bool": bool, "bytes": bytes.fromhex,
        "bytearray": lambda item: bytearray.fromhex(item),
        "memoryview": lambda item: memoryview(bytes.fromhex(item)),
        "index_only": lambda item: IndexOnly(int(item)),
        "int_only": lambda item: IntOnly(int(item)), "str_only": StrOnly,
        "none": lambda item: None, "tuple": lambda item: (),
        "list": lambda item: [], "dict": lambda item: {},
        "object": lambda item: OrdinaryObject(),
    }
    common.need(kind in factories, "complete declared result-free argument materializer")
    return factories[kind](value)


def returned(value, dtypes):
    if type(value) is dtypes["device_type"]:
        address = id(value)
        if address not in dtypes["by_id"]:
            dtypes["by_id"][address] = len(dtypes["objects"])
            dtypes["objects"].append(value)
        return dict(python_type=python_type(value), value_kind="device",
                    object_ref=dtypes["by_id"][address])
    result = dict(python_type=python_type(value), repr=repr(value))
    if type(value) is bool:
        result.update(value_kind="bool", value=value)
    elif isinstance(value, int):
        result.update(value_kind="integer", decimal=str(value))
    elif isinstance(value, str):
        result.update(value_kind="text", value=str(value),
                      utf8_hex=str(value).encode("utf-8", errors="surrogatepass").hex())
    elif isinstance(value, float):
        result.update(value_kind="float", hex=value.hex())
    elif isinstance(value, (bytes, bytearray, memoryview)):
        result.update(value_kind="bytes", bytes_hex=bytes(value).hex())
    elif value is None:
        result.update(value_kind="none")
    else:
        result.update(value_kind="other")
    return result


def exception_record(error, dtypes):
    message = str(error)
    return dict(python_type=python_type(error), message=message,
        message_utf8_hex=message.encode("utf-8", errors="surrogatepass").hex(),
        repr=repr(error), args_repr=repr(error.args),
        args=[returned(value, dtypes) for value in error.args],
        attributes_repr=repr(vars(error)),
        traceback="".join(traceback.format_exception(type(error), error, error.__traceback__, chain=True)))


def capture(call, dtypes):
    with warnings.catch_warnings(record=True) as observed_warnings:
        warnings.simplefilter("always")
        value = None
        try:
            value = call()
        except Exception as error:
            outcome = dict(kind="raised", exception=exception_record(error, dtypes))
        else:
            outcome = dict(kind="returned", result=returned(value, dtypes))
    captured = [dict(category=dict(module=item.category.__module__, name=item.category.__name__,
                                   qualname=item.category.__qualname__),
                     message=str(item.message),
                     message_utf8_hex=str(item.message).encode("utf-8", errors="surrogatepass").hex(),
                     message_repr=repr(item.message), filename=item.filename, lineno=item.lineno,
                     line=item.line, source_repr=repr(item.source)) for item in observed_warnings]
    return value, outcome, captured


def observe(request, torch, dtypes, results):
    args = [materialize(value, results) for value in request["args"]]
    pairs = [(materialize(key, results), materialize(value, results))
             for key, value in request["kwargs"]]
    arguments = dict(args=[returned(value, dtypes) for value in args],
                     kwargs=[[returned(key, dtypes), returned(value, dtypes)] for key, value in pairs])
    operation = request["operation"]
    def invoke():
        if operation == "construct":
            return torch.device(*args, **dict(pairs))
        common.need(not pairs and len(args) == 2, "complete binary comparison recipe")
        return getattr(operator, operation)(*args)
    value, outcome, actual_warnings = capture(invoke, dtypes)
    snapshots = []
    if outcome["kind"] == "returned" and type(value) is torch.device:
        results[request["index"]] = value
        for member, call in (
            ("type", lambda: value.type), ("index", lambda: value.index),
            ("hash", lambda: hash(value)), ("str", lambda: str(value)), ("repr", lambda: repr(value)),
        ):
            _, observed, captured = capture(call, dtypes)
            snapshots.append(dict(operation=member, outcome=observed, warnings=captured))
    return dict(index=request["index"], request=request, arguments=arguments, outcome=outcome,
                warnings=actual_warnings, snapshots=snapshots)



ORIGINAL_OBSERVER_PIN = {"bytes":20023,"sha256":"78ee49006828e6c12ebe9026459bd7d649957a9e1ab94e51382e30d0f8318a17"}
CASES_PIN = {"bytes":6877,"sha256":"19e52903598582226a569d53e9c66f2e9872a6b3e9bdcf5542ac353a48c2ce59"}
BRIDGE_PIN = {"bytes":16118,"sha256":"7885456b75b34e55ce2b3016855b2112ba89bd987eaa039a57b67c4ad2db3869"}
DISPATCH_PIN = {"bytes":11746,"sha256":"2fca3a9b30fe463febb95d532c972e89df44b686aacaa6e026fa1a83a2a08269"}
ADAPTER_SOURCE_PIN = {"bytes":21857,"sha256":"441ffede4cb4a6293d34b75921d849e4399623ac6ec5357c18ed320d5d313f82"}

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("library", "object-adapter", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    for name in ("library-sha256", "object-adapter-sha256"):
        parser.add_argument("--" + name, required=True)
    args = parser.parse_args()
    common.need(__debug__ and sys.flags.isolated and sys.flags.no_site
                and sys.dont_write_bytecode and not sys.flags.optimize
                and sys.implementation.name == "cpython" and sys.version_info[:2] == (3, 12)
                and sys.platform == "linux" and platform.machine() == "x86_64",
                "actual isolated Linux x86_64 CPython3.12 object caller without site or bytecode")
    common.need("torch" not in sys.modules and not any(name.startswith("torch.") for name in sys.modules),
                "no Torch implementation imported by the native object caller")
    output = args.output.absolute()
    library = args.library.resolve(strict=True)
    adapter = args.object_adapter.resolve(strict=True)
    common.need(output == output.resolve() and not output.exists(),
                "fresh entire object observation and native trace output")
    initial_environment = dict(os.environ)
    common.need(initial_environment == dict(PATH="/usr/bin:/bin", LANG="C.UTF-8",
                                           LC_ALL="C.UTF-8", TZ="UTC"),
                "the complete declared ordinary native-caller environment")
    inputs = common.Inputs()
    self_identity = common.identity(inputs.read(Path(__file__)))
    inputs.read(_common_path, COMMON)
    inputs.read(ROOT / "tests/device_value_reference_v1/reference.py", ORIGINAL_OBSERVER_PIN)
    cases_path = ROOT / "tests/device_value_reference_v1/cases.py"
    cases = common.module(cases_path, CASES_PIN, inputs, "device_object_original_result_free_recipes")
    bridge_path = ROOT / "tools/public_device_object_v1/bridge.py"
    bridge = common.module(bridge_path, BRIDGE_PIN, inputs, "device_object_actual_native_transport")
    inputs.read(ROOT / "tools/public_device_object_v1/dispatch.py", DISPATCH_PIN)
    inputs.read(ROOT / "tools/public_device_object_v1/object_adapter.c", ADAPTER_SOURCE_PIN)
    library_identity = common.identity(inputs.read(library, dict(sha256=args.library_sha256)))
    adapter_identity = common.identity(inputs.read(adapter, dict(sha256=args.object_adapter_sha256)))
    requests = cases.requests()
    common.need(len(requests) == 43688 and [row["index"] for row in requests] == list(range(43688)),
                "all original requests, including every former frontend-only input, remain ordered")
    output.mkdir(parents=True)
    started = time.monotonic()
    report = dict(schema="heptatorch.public-device-object.actual-observation.v1",
        status="FAIL_INCOMPLETE_ACTUAL_DEVICE_OBJECT_OBSERVATION",
        observations_written=0, actual_primary_attempted=0,
        actual_HIA_called=False, actual_Torch_imported=False, actual_Torch_executed=False,
        HIA_source_or_reference_results_read=False,
        old_image_qualification_transferred=False, public_qualification="HOLD",
        full_torch_device_API_qualified=False)
    namespace = native = None
    try:
        namespace = bridge.load(library, sha256=args.library_sha256,
            object_adapter=adapter, object_adapter_sha256=args.object_adapter_sha256,
            dispatch_pin=DISPATCH_PIN, directory=output / "native")
        native = namespace._native
        report["actual_HIA_called"] = native._index > 0
        initialization_calls = native._index
        initialization_events = native._event_index
        dtypes = dict(device_type=namespace.device, by_id={}, objects=[])
        results = {}
        device_type_record = dict(python_type=python_type(namespace.device), repr=repr(namespace.device))
        counts = {operation: dict(returned=0, raised=0, warnings=0)
                  for operation in ("construct",) + cases.COMPARISONS}
        snapshot_counts = {member: dict(returned=0, raised=0, warnings=0)
                           for member in ("type", "index", "hash", "str", "repr")}
        report["operation_counts"], report["snapshot_counts"] = counts, snapshot_counts
        with bridge.installed(namespace):
            common.need(sys.modules["torch"] is namespace
                        and namespace._object_adapter.current() is namespace,
                        "public construction uses the actual explicitly installed HIA context")
            with (output / "device-object-rows.jsonl").open("xb") as stream, \
                 (output / "device-object-extents.jsonl").open("xb") as extents:
                for request in requests:
                    native.case(request["index"])
                    first, event_first = native._index, native._event_index
                    report["actual_primary_attempted"] += 1
                    row = observe(request, namespace, dtypes, results)
                    stream.write((common.canonical(row)+"\n").encode("ascii"))
                    extents.write((common.canonical(dict(index=request["index"],
                        first_native=first, after_native=native._index,
                        first_event=event_first, after_event=native._event_index))+"\n").encode("ascii"))
                    stream.flush()
                    extents.flush()
                    counts[request["operation"]][row["outcome"]["kind"]] += 1
                    counts[request["operation"]]["warnings"] += len(row["warnings"])
                    for item in row["snapshots"]:
                        snapshot_counts[item["operation"]][item["outcome"]["kind"]] += 1
                        snapshot_counts[item["operation"]]["warnings"] += len(item["warnings"])
                    report["observations_written"] += 1
        common.need(report["observations_written"] == report["actual_primary_attempted"] == 43688
                    and namespace._object_adapter.current() is None
                    and bridge.current_context_device() is None,
                    "all requests complete and the explicit installation/context stacks restore")
        bindings = [dict(request_index=index, object_ref=dtypes["by_id"][id(value)])
                    for index,value in results.items()]
        common.dump(output / "device-object-bindings.json", bindings)
        actual_device_objects, successful_device_results = len(dtypes["objects"]), len(results)
        completed_calls, completed_events = native._index, native._event_index
        native_reference, namespace_reference = weakref.ref(native), weakref.ref(namespace)
        bare_type = namespace.device
        results.clear()
        dtypes["objects"].clear()
        dtypes["by_id"].clear()
        namespace = native = None
        collections = []
        for unused in range(3):
            collected = gc.collect()
            collections.append(dict(collected=collected, native_released=native_reference() is None,
                                    context_released=namespace_reference() is None))
        common.need(native_reference() is None and namespace_reference() is None,
                    "all real instances release their exact context and native handle after ordinary GC")
        close = inputs.json(output / "native/native-close.json")
        common.need(close["status"] == "CLOSED_COMPLETE_REAL_NATIVE_DEVICE_HANDLE"
                    and close["actual_native_calls"] == completed_calls
                    and close["actual_state_events"] == completed_events
                    and close["actual_dlopen_calls"] == close["actual_dlclose_calls"] == 1
                    and close["actual_dlsym_export_calls"] == 16,
                    "complete actual finalizer close agrees with every producer callback and event")
        try:
            bare_type("cpu")
        except RuntimeError as error:
            common.need(str(error) == "no active HIA device context",
                        "a retained bare static type does not silently retain or recreate a backend")
            absent = exception_record(error, dtypes)
        else:
            raise ValueError("bare static type constructed a value without an active backend")
        common.dump(output / "device-object-lifetime.json", dict(
            collections=collections, actual_context_released=True, actual_backend_released=True,
            actual_bare_type_survived=True, no_active_backend_exception=absent,
            explicit_close_used_on_success=False, native_close=close))
        common.need("torch" not in sys.modules
                    and not any(name.startswith("torch.") for name in sys.modules),
                    "only the temporary receiving namespace was installed; no original Torch implementation loaded")
        retained = {}
        for path in sorted(output.rglob("*")):
            if path.is_file():
                retained[path.relative_to(output).as_posix()] = common.identity(inputs.read(path))
        process = dict(pid=os.getpid(), ppid=os.getppid(), argv=list(sys.orig_argv),
            executable=str(Path(sys.executable).resolve(strict=True)),
            python=common.identity(inputs.read(Path(sys.executable))),
            cwd=str(Path.cwd().resolve(strict=True)),
            flags={name:getattr(sys.flags,name) for name in
                   ("isolated","no_site","no_user_site","ignore_environment","dont_write_bytecode","optimize")},
            implementation=sys.implementation.name, version=list(sys.version_info[:3]),
            platform=dict(sys_platform=sys.platform,machine=platform.machine()),
            initial_environment=initial_environment,final_environment=dict(os.environ))
        report.update(status="OBSERVED_COMPLETE43688_ACTUAL_HIA_DEVICE_OBJECT_CALLS",
            process=process, producer_source=self_identity, library=dict(path=str(library),**library_identity),
            object_adapter=dict(path=str(adapter),**adapter_identity),
            bridge_source=BRIDGE_PIN,dispatch_source=DISPATCH_PIN,adapter_source=ADAPTER_SOURCE_PIN,
            original_complete_observer_source=ORIGINAL_OBSERVER_PIN,
            device_python_type=device_type_record,actual_device_objects=actual_device_objects,
            successful_device_results=successful_device_results,primary_requests=len(requests),
            actual_snapshot_calls=sum(row["returned"]+row["raised"] for row in snapshot_counts.values()),
            actual_total_python_device_calls=len(requests)+
                sum(row["returned"]+row["raised"] for row in snapshot_counts.values()),
            requests_sha256=hashlib.sha256(common.canonical(requests).encode("ascii")).hexdigest(),
            request_census=cases.census(),
            actual_initialization_native_calls=initialization_calls,
            actual_initialization_state_events=initialization_events,
            actual_native_calls=completed_calls,actual_state_events=completed_events,
            complete_native_close=close,complete_retained_outputs=retained,
            original43688_request_population_not_filtered=True,
            original1670_frontend_only_population_executed_here=True,
            expectation_or_reference_results_available_to_producer=False,
            ordinary_host_CPython_object_transport=True,
            pure_HIA_CPython_frontend_qualified=False,
            tensor_factory_context_dispatch_qualified=False,
            accelerator_execution_qualified=False,private_backend_rename_qualified=False,
            warning_origin_cpp_path_fabricated=False,
            all_inputs=inputs.recheck(),elapsed_seconds=time.monotonic()-started)
        common.dump(output / "device-object-report.json",report)
        print(common.canonical({key:report[key] for key in
            ("status","primary_requests","actual_snapshot_calls","actual_native_calls",
             "actual_state_events","actual_device_objects","successful_device_results")}),flush=True)
        return report
    except BaseException as error:
        report["failure"] = dict(type=python_type(error),message=str(error),repr=repr(error),
                                traceback=traceback.format_exc())
        if native is not None and not native._closed:
            try:
                native.close()
                report["failure_cleanup_explicit_native_close"] = True
            except BaseException:
                report["failure_cleanup_traceback"] = traceback.format_exc()
        if not (output / "device-object-report.json").exists():
            common.dump(output / "device-object-report.json",report)
        raise


if __name__ == "__main__":
    main()
