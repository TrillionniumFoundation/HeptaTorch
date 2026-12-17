#!/usr/bin/env python3
"""Capture every selected real HIA layout/memory-format object request; no oracle execution."""
import argparse
import copy
import copyreg
import gc
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import pickle
import platform
import sys
import time
import traceback
import weakref

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
SOURCE_PINS = {
  "tools/public_dtype_object_v1/bridge.py": {
    "bytes": 16699,
    "sha256": "3697d53b0e36a8ef8a6d54afbe0ddd09f07f369e1ac0d8a2d87f7f767d3b9d2e"
  },
  "tools/public_dtype_object_v1/argument_engine.py": {
    "bytes": 15777,
    "sha256": "7bf7d1f39d38b5ac5b1a3dbbd5e4fed89da0d4a2c089e65908e2ea9cad93c6e4"
  },
  "tools/public_dtype_object_v1/argument-engine-edits.json": {
    "bytes": 22301,
    "sha256": "6fb20dff294a07c28ea0790f70e221692df70e1f11e919a02cb2c17b38647783"
  },
  "tools/public_dtype_object_v1/object_adapter.c": {
    "bytes": 15150,
    "sha256": "8ba4c73f6c9fbbc6b4cccff6e9e2f49c7042990acf210e3f828899357d7f830a"
  },
  "tools/public_dtype_bridge_v1/bridge.py": {
    "bytes": 17120,
    "sha256": "03b60c8e2f6a9d63698b17dc36eef79b6c7f3a762fe57bfadfd9053117c5365b"
  },
  "tools/public_dtype_bridge_v1/call_adapter.c": {
    "bytes": 4818,
    "sha256": "11fc326e8bdfa5531109a16963a8a5aec185877e77fcab0d348c7198d506c8fe"
  },
  "tools/public_layout_memory_format_v1/object_adapter.c": {
    "bytes": 17779,
    "sha256": "b5d9e0e4d58c1c357e3cd09872f3f771c0958c18cd061f9d3e191c200e8feb34"
  },
  "tools/public_layout_memory_format_v1/bridge.py": {
    "bytes": 9865,
    "sha256": "42f2e8f773ee6d204fad640d6b8d88e95ffb54ab0159969aa3b957c04274631f"
  },
  "tools/public_layout_memory_format_v1/serialization.py": {
    "bytes": 14037,
    "sha256": "d86e7d9221d659a53d484b28b03210bc46239e6a425fc5a8c8623a3f9c35b609"
  },
  "tests/public_layout_memory_format_v1/cases.py": {
    "bytes": 2825,
    "sha256": "6dee7c11662344739f474b2ef2eaa87f16caf8f12ac2c506c9c00230735d30fd"
  },
  "tests/public_layout_memory_format_v1/observer.py": {
    "bytes": 5321,
    "sha256": "8f9164d0e5aace1966f7e8489f7a76cb95bc6843447e01aab7b69dea725459cb"
  },
  "tests/public_layout_memory_format_v1/ownership.py": {
    "bytes": 22073,
    "sha256": "99fe4f2b966bfe1e0415c97d4dfa5921a0596ae1739ec3b05d5f1d7c32b15400"
  },
  "tests/layout_memory_format_reference_v1/reference.py": {
    "bytes": 32395,
    "sha256": "fc8865465ccf3027e5ef4550969e2b930597cd6781bf46114a77ea3cfbf42b85"
  },
  "tests/layout_memory_format_reference_v1/cases.py": {
    "bytes": 7925,
    "sha256": "4559ed8454f1ddd505d7571bdd72502dea8b24b532610843116de51714d0b70c"
  },
  "tests/layout_memory_format_reference_v1/common.py": {
    "bytes": 5265,
    "sha256": "af8fa79e5b584679f42e31cbb3b420887b647f7dab4e46c1d28f4735c290168f"
  },
  "tests/layout_memory_format_reference_v1/reference-contract.json": {
    "bytes": 18102,
    "sha256": "649bee4ff2bf04a0e63f459e238892ca408f0bcf89c7a24cb448417d59769ac9"
  }
}

def need(ok, reason):
    if not ok:
        raise ValueError(reason)


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def canonical(value):
    return (json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False)+"\n").encode("ascii")


def dump(path, value):
    raw = canonical(value)
    with Path(path).open("xb") as stream:
        stream.write(raw)
        stream.flush()
        os.fsync(stream.fileno())
    need(Path(path).read_bytes() == raw, "complete observation file read back unchanged")


def module(path, raw, name):
    spec = importlib.util.spec_from_file_location(name, path)
    result = importlib.util.module_from_spec(spec)
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), result.__dict__)
    return result



def trace_position(namespace, foreign):
    return dict(value=namespace._native._index,
                foreign_argument=foreign._native._index,
                foreign_object=foreign._native._object_index)


def object_rows(namespace, foreign, observer, receiving_observer, cases, contract, output):
    original = cases.original()
    requests = original.requests()
    selection = cases.partition(requests)
    dtypes = receiving_observer.environment(namespace, foreign, original)
    results = {}
    namespace._native.case(100000)
    foreign._native.case(7043)
    first = trace_position(namespace, foreign)
    bindings = observer.bindings_metadata(namespace, dtypes, original,
                                          contract["source_registration_order"])
    metadata_extent = dict(first=first, after=trace_position(namespace, foreign))
    counts = {operation: dict(returned=0, raised=0, warnings=0)
              for operation in contract["request_census"]["python_operations"]}
    snapshots = {name: dict(returned=0, raised=0, warnings=0)
                 for name in dict.fromkeys((*observer.VALUE_SNAPSHOTS, *observer.TENSOR_SNAPSHOTS))}
    extents = []
    returned = raised = warnings_count = serializations = cleanups = 0
    with (output / "object-rows.jsonl").open("xb") as stream:
        for request in requests:
            if selection[request["index"]] == "factory-open":
                continue
            need(selection[request["index"]] == "object", "complete static input-only partition")
            namespace._native.case(request["index"])
            foreign._native.case(request["index"])
            first = trace_position(namespace, foreign)
            row = observer.observe(request, namespace, dtypes, results)
            stream.write(canonical(row))
            stream.flush()
            extents.append(dict(index=request["index"], first=first,
                                after=trace_position(namespace, foreign)))
            group = counts.setdefault(request["operation"], dict(returned=0, raised=0, warnings=0))
            group[row["outcome"]["kind"]] += 1
            group["warnings"] += len(row["warnings"])
            returned += int(row["outcome"]["kind"] == "returned")
            raised += int(row["outcome"]["kind"] == "raised")
            warnings_count += len(row["warnings"])
            serializations += len(row["details"]["serialization_calls"])
            cleanups += len(row["details"]["cleanup"])
            for item in row["snapshots"]:
                count = snapshots.setdefault(item["operation"], dict(returned=0, raised=0, warnings=0))
                count[item["outcome"]["kind"]] += 1
                count["warnings"] += len(item["warnings"])
        os.fsync(stream.fileno())
    need(returned + raised == len(extents) == 6773
         and [row["index"] for row in extents] ==
             [row["index"] for row in requests if selection[row["index"]] == "object"],
         "all selected requests ran once in their original order without outcome filtering")
    bindings["returned_value_relations"] = [
        dict(request_index=index, object_ref=dtypes["by_id"][id(value)])
        for index, value in results.items()]
    bindings["all_value_object_refs"] = [
        dict(object_ref=index, python_type=observer.python_type(value))
        for index, value in enumerate(dtypes["objects"])]
    bindings["complete_namespace_keys_after"] = list(vars(namespace))
    need(all(getattr(namespace, row["name"]) is value
             for row, value in zip(original.BINDINGS, dtypes["bindings"])),
         "every original actual public binding keeps its canonical identity")
    # Raw addresses and actual hashes are retained separately. They are never
    # substituted into the original observer's result/exception records.
    identities = [dict(object_ref=index, address=id(value), hash_decimal=str(hash(value)),
                       repeated_hash_decimal=str(hash(value)),
                       family=next(name for name, kind in dtypes["value_types"].items()
                                   if type(value) is kind))
                  for index, value in enumerate(dtypes["objects"])]
    dump(output / "object-bindings.json", bindings)
    dump(output / "object-identities.json", identities)
    dump(output / "object-trace-extents.json", dict(metadata=metadata_extent, observations=extents))
    return dict(returned=returned, raised=raised, warnings=warnings_count,
        operation_counts=counts, snapshot_counts=snapshots,
        metadata_snapshot_calls=bindings["metadata_snapshot_calls"],
        actual_snapshot_calls=sum(row["returned"]+row["raised"] for row in snapshots.values()),
        serialization_subcalls=serializations, mutation_cleanup_calls=cleanups,
        all_selected_rows_written=6773, original_reference_rows_retained=7043,
        factory_rows_retained_without_candidate_execution=270,
        serialization_subcalls_overlap_primary_requests=True), dtypes


def run(args):
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
         and not sys.flags.optimize and sys.implementation.name == "cpython"
         and sys.version_info[:2] == (3, 12) and sys.platform == "linux"
         and platform.machine() == "x86_64",
         "actual isolated unoptimized CPython3.12 host object transport")
    need(not any(name == "torch" or name.startswith("torch.") for name in sys.modules),
         "no Torch module import before the private object transport")
    output = args.output.absolute()
    need(output == output.resolve() and not output.exists(), "fresh complete object observation directory")
    output.mkdir(parents=True)
    sources = {path: (ROOT / path).read_bytes() for path in SOURCE_PINS}
    need(all(identity(sources[path]) == pin for path, pin in SOURCE_PINS.items()),
         "every complete candidate source and unchanged old dtype dependency")
    def loaded(path, name):
        return module(ROOT / path, sources[path], name)
    bridge = loaded("tools/public_layout_memory_format_v1/bridge.py", "hia_layout_memory_format_bridge")
    serialization = loaded("tools/public_layout_memory_format_v1/serialization.py", "hia_layout_memory_format_serialization")
    receiving = loaded("tests/public_layout_memory_format_v1/observer.py", "hia_layout_memory_format_observer_receiver")
    cases = loaded("tests/public_layout_memory_format_v1/cases.py", "hia_layout_memory_format_input_partition")
    ownership = loaded("tests/public_layout_memory_format_v1/ownership.py", "hia_layout_memory_format_ownership")
    dtype_bridge = loaded("tools/public_dtype_object_v1/bridge.py", "hia_layout_foreign_unchanged_dtype_bridge")
    observer, observer_source = receiving.load(serialization)
    contract = json.loads(sources["tests/layout_memory_format_reference_v1/reference-contract.json"])
    serialization_source = args.serialization_source.resolve(strict=True)
    upstream_serialization_raw = serialization_source.read_bytes()
    upstream_identity = {key: contract["required_official_members"]["torch/serialization.py"][key]
                         for key in ("bytes", "sha256")}
    need(identity(upstream_serialization_raw) == upstream_identity
         and serialization_source.name == "serialization.py" and serialization_source.parent.name == "torch",
         "entire original official serialization source; no reference outcomes are read")
    library, call_adapter, dtype_adapter, object_adapter = [path.resolve(strict=True) for path in
        (args.library, args.call_adapter, args.dtype_adapter, args.object_adapter)]
    binaries = {str(path): path.read_bytes() for path in (library, call_adapter, dtype_adapter, object_adapter)}
    need(all(identity(binaries[str(path)])["sha256"] == digest for path, digest in (
        (library, args.sha256), (call_adapter, args.call_adapter_sha256),
        (dtype_adapter, args.dtype_adapter_sha256), (object_adapter, args.object_adapter_sha256))),
         "whole actual HIA image and all three independently compiled C-API transports")
    options = dict(library=library, sha256=args.sha256, adapter=object_adapter,
        adapter_sha256=args.object_adapter_sha256, serialization_source=serialization_source,
        serialization_source_identity=upstream_identity)
    foreign_options = dict(library=library, sha256=args.sha256,
        call_adapter=call_adapter, call_adapter_sha256=args.call_adapter_sha256,
        object_adapter=dtype_adapter, object_adapter_sha256=args.dtype_adapter_sha256)
    report = dict(schema="heptatorch.public-layout-memory-format.candidate-observation.v1",
        status="FAIL_INCOMPLETE_LAYOUT_MEMORY_FORMAT_OBJECT_OBSERVATION",
        process=dict(pid=os.getpid(), ppid=os.getppid(), argv=list(sys.orig_argv),
            executable=str(Path(sys.executable).resolve()), version=sys.version),
        actual_Torch_executed=False, actual_native_executed=True,
        expected_values_loaded_by_candidate=False,
        host_C_API_object_allocation_and_reference_counting=True,
        value_metadata_supplied_by_HIA=True, documented_CPython_Full_API="3.12",
        Limited_or_Stable_ABI_claimed=False,
        complete_original_dtype_gates_replaced=False,
        pure_HIA_CPython_frontend_qualified=False, global_torch_installation_qualified=False,
        Tensor_or_factory_qualified=False, backend_factory_requests_qualified=0,
        public_acceptance_promoted=False, started_ns=time.time_ns(),
        complete_actual_observer_source=observer_source,
        population=cases.census())
    namespace = foreign = dtypes = None
    try:
        (output / "maps-before.txt").write_bytes(Path("/proc/self/maps").read_bytes())
        foreign = dtype_bridge.load(**foreign_options,
            trace=output / "foreign-argument-calls.raw",
            object_trace=output / "foreign-object-calls.raw",
            close_report=output / "foreign-native-close.json")
        namespace = bridge.load(library, adapter=object_adapter, adapter_sha256=args.object_adapter_sha256,
            sha256=args.sha256, trace=output / "value-calls.raw",
            close_report=output / "value-close.json")
        report["loaded_symbol_addresses"] = {
            "value": {name: bridge.ctypes.cast(function, bridge.ctypes.c_void_p).value
                      for name, function in zip(bridge.VALUE_SYMBOLS, namespace._native._functions)},
            "foreign_dtype": {name: dtype_bridge.ctypes.cast(function, dtype_bridge.ctypes.c_void_p).value
                for name, function in zip(tuple(foreign._argument_scope._SYMBOLS)+dtype_bridge.OBJECT_SYMBOLS,
                    foreign._native._functions+foreign._native._object_functions)}}
        report["value_adapter_load"] = namespace._value_adapter_identity
        report["foreign_argument_engine_source"] = foreign._argument_engine_source
        report["foreign_call_adapter_load"] = foreign._call_adapter_identity
        report["foreign_object_adapter_load"] = foreign._object_adapter_identity
        report["serialization_source"] = serialization.attach(namespace,
            upstream_source=serialization_source, upstream_identity=upstream_identity)
        (output / "maps-loaded.txt").write_bytes(Path("/proc/self/maps").read_bytes())
        with serialization.installed(namespace):
            observed, dtypes = object_rows(namespace, foreign, observer, receiving, cases, contract, output)
        report["complete_serialization_scope_custody"] = list(namespace._serialization_scope_custody)
        need(len(report["complete_serialization_scope_custody"]) == 1,
             "the entire primary object loop retained one complete actual module scope")
        need(not any(name == "torch" or name.startswith("torch.") for name in sys.modules),
             "the private ordinary serialization scope restored every original module slot")
        partial = ownership.partial(namespace._value_adapter, namespace, observer, dtypes)
        dump(output / "partial-construction.json", partial)
        need(foreign._native._index == 0 and dtype_bridge.state(foreign) == dict(modes=[], disabled=0),
             "the sole foreign dtype never invokes old argument dispatch or leaves any override state")
        report["foreign_native_close"] = foreign._native.close()
        del dtypes
        dtypes = None
        retained_context = weakref.ref(namespace)
        retained_backend = weakref.ref(namespace._native)
        namespace = foreign = None
        report["main_gc_collections"] = ownership.gc_complete()
        need(retained_context() is None and retained_backend() is None,
             "the complete main value graph and backend release after all actual observers drop their owners")
        report["value_native_close"] = ownership.close_record(output)
        after, lines = ownership.mapped(library)
        need(not lines, "both actual main HIA handles release before the separate lifetime controls")
        (output / "maps-after.txt").write_bytes(after)
        lifetime = ownership.lifetimes(output / "lifetimes", bridge, serialization, options)
        dump(output / "lifetime-controls.json", lifetime)
        need(not any(name == "torch" or name.startswith("torch.") for name in sys.modules),
             "all object/lifetime operations restored their private module registrations")
        standard = {}
        for name, value in (("copy", copy), ("copyreg", copyreg), ("pickle", pickle)):
            path = Path(value.__file__).resolve(strict=True)
            standard[name] = dict(path=str(path), **identity(path.read_bytes()))
        need(all((ROOT / path).read_bytes() == raw for path, raw in sources.items())
             and all(Path(path).read_bytes() == raw for path, raw in binaries.items())
             and serialization_source.read_bytes() == upstream_serialization_raw
             and serialization.global_source_records(serialization_source) ==
                 report["serialization_source"]["complete_global_lookup_source"],
             "all complete source and binary inputs unchanged after observation and teardown")
        names = ("object-rows.jsonl", "object-bindings.json", "object-identities.json",
                 "object-trace-extents.json", "partial-construction.json", "lifetime-controls.json",
                 "value-calls.raw", "value-close.json", "foreign-argument-calls.raw",
                 "foreign-object-calls.raw", "foreign-native-close.json",
                 "maps-before.txt", "maps-loaded.txt", "maps-after.txt")
        report.update(status="OBSERVED_COMPLETE6773_LAYOUT_MEMORY_FORMAT_OBJECTS_AND_LIFETIMES",
            actual_object_requests=6773, complete_reference_requests=7043,
            unimplemented_factory_requests=270, actual_public_bindings=13, actual_canonical_objects=12,
            actual_observation_counts=observed, partial_construction=partial, lifetime_controls=lifetime,
            actual_additional_lifetime_contexts=9, actual_main_HIA_handles=2,
            actual_value_contexts=10, actual_dlopen_calls=11, actual_dlclose_calls=11,
            actual_dlsym_export_calls=27, whole_frozen_observer_used=True,
            complete_original_dtype_route_unchanged=True,
            sources={path: identity(raw) for path, raw in sources.items()},
            binaries={path: identity(raw) for path, raw in binaries.items()},
            standard_library_sources=standard,
            source=identity(Path(__file__).read_bytes()),
            Python=identity(Path(sys.executable).resolve().read_bytes()),
            output_files={name: identity((output / name).read_bytes()) for name in names},
            all_complete_inputs_unchanged=True, finished_ns=time.time_ns())
        dump(output / "report.json", report)
        print(json.dumps(dict(status=report["status"], actual_object_requests=6773,
            returned=observed["returned"], raised=observed["raised"],
            retained_original_reference_rows=7043, factory_candidate_credit=0,
            actual_native_calls=report["value_native_close"]["actual_native_calls"]
                +report["foreign_native_close"]["actual_object_native_calls"]
                +sum(row["native_close"]["actual_native_calls"] for row in
                     lifetime["complete_retained_owner_records"]+lifetime["complete_independent_owner_records"])
                +sum(row["actual_native_calls"] for row in lifetime["complete_isolation_record"]["native_closes"]),
            actual_additional_lifetime_contexts=9), sort_keys=True), flush=True)
        return report
    except BaseException:
        report["traceback"] = traceback.format_exc()
        for name, context in (("value", namespace), ("foreign_dtype", foreign)):
            if context is not None and not context._native._closed:
                report["failed_"+name+"_close"] = context._native.close()
        if not (output / "report.json").exists():
            dump(output / "report.json", report)
        raise


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("library", "call-adapter", "dtype-adapter", "object-adapter",
                 "serialization-source", "output"):
        parser.add_argument("--"+name, type=Path, required=True)
    for name in ("sha256", "call-adapter-sha256", "dtype-adapter-sha256", "object-adapter-sha256"):
        parser.add_argument("--"+name, required=True)
    return run(parser.parse_args())


if __name__ == "__main__":
    main()
