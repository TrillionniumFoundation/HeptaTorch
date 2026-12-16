#!/usr/bin/env python3
"""Observe the complete real HIA-backed dtype object surface without loading any oracle."""
import argparse
import gc
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import platform
import sys
import time
import traceback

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
  "tests/public_dtype_object_v1/reference.py": {
    "bytes": 16740,
    "sha256": "1431cf6cd6053b58d6fbed12a1022e2fcf4e5f14e86d60e3af50285f502bafbe"
  },
  "tests/public_dtype_object_v1/observations.py": {
    "bytes": 9080,
    "sha256": "27c2490a6a78baf91c7d897efa0aecc4cb104eb370e02ff3f90884ba3bbda8fb"
  },
  "tests/public_dtype_object_v1/ownership.py": {
    "bytes": 10104,
    "sha256": "2c67ef3bc680120b55ae7cb9288693b3b2c8b1003640dc94cf6263906ebc5b6d"
  },
  "tools/public_dtype_bridge_v1/bridge.py": {
    "bytes": 17120,
    "sha256": "03b60c8e2f6a9d63698b17dc36eef79b6c7f3a762fe57bfadfd9053117c5365b"
  },
  "tools/public_dtype_bridge_v1/call_adapter.c": {
    "bytes": 4818,
    "sha256": "11fc326e8bdfa5531109a16963a8a5aec185877e77fcab0d348c7198d506c8fe"
  },
  "tests/dtype_properties_v1/cases.py": {
    "bytes": 2366,
    "sha256": "21db4467669d7ba6ef8b3dbf84d6c3cf663722bd3a4f067f68ab9d2381b8f498"
  },
  "tests/dtype_properties_v1/common.py": {
    "bytes": 5265,
    "sha256": "af8fa79e5b584679f42e31cbb3b420887b647f7dab4e46c1d28f4735c290168f"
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


def properties(namespace, codec, cases, output):
    dtypes = [getattr(namespace, name) for _, _, name in cases.TYPES]
    need(len(dtypes) == 47 and len({id(value) for value in dtypes}) == 47
         and all(type(value) is namespace.dtype for value in dtypes),
         "all47 actually created native-backed singleton identities")
    bindings = [dict(id=scalar, enum_name=enum_name, python_name=name,
        python_type=codec.python_type(dtype), str=str(dtype), repr=repr(dtype))
        for (scalar, enum_name, name), dtype in zip(cases.TYPES, dtypes)]
    dump(output / "dtype-bindings.json", bindings)
    counts = {member: dict(returned=0, raised=0, warnings=0) for member in cases.MEMBERS}
    with (output / "rows.jsonl").open("xb") as stream:
        for request in cases.requests():
            namespace._native.case(request["index"])
            actual, warnings = codec.observe(dtypes[request["dtype"]], request, dtypes)
            row = dict(index=request["index"], request=request,
                actual_dtype=bindings[request["dtype"]], outcome=actual, warnings=warnings)
            stream.write(canonical(row))
            counts[request["member"]][actual["kind"]] += 1
            counts[request["member"]]["warnings"] += len(warnings)
        stream.flush()
        os.fsync(stream.fileno())
    need(sum(row["returned"]+row["raised"] for row in counts.values()) == 329,
         "all329 actual public property/method outcomes retained")
    return dtypes, counts


def run(args):
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
         and not sys.flags.optimize and sys.implementation.name == "cpython"
         and sys.version_info[:2] == (3, 12) and sys.platform == "linux"
         and platform.machine() == "x86_64",
         "actual isolated unoptimized CPython3.12 host object transport")
    need(not any(name == "torch" or name.startswith("torch.") for name in sys.modules),
         "the candidate process imports no Torch")
    output = args.output.absolute()
    need(output == output.resolve() and not output.exists(), "fresh complete object observation directory")
    output.mkdir(parents=True)
    sources = {path: (ROOT / path).read_bytes() for path in SOURCE_PINS}
    need(all(identity(sources[path]) == pin for path, pin in SOURCE_PINS.items()),
         "all complete candidate-only source inputs")
    bridge_path = "tools/public_dtype_object_v1/bridge.py"
    bridge = module(ROOT / bridge_path, sources[bridge_path], "hia_dtype_object_bridge")
    codec_path = "tests/public_dtype_object_v1/reference.py"
    codec = module(ROOT / codec_path, sources[codec_path], "hia_dtype_object_shared_observation_codec")
    observer_path = "tests/public_dtype_object_v1/observations.py"
    observer = module(ROOT / observer_path, sources[observer_path], "hia_dtype_object_whole_observations")
    ownership_path = "tests/public_dtype_object_v1/ownership.py"
    ownership = module(ROOT / ownership_path, sources[ownership_path], "hia_dtype_object_actual_ownership")
    cases_path = "tests/dtype_properties_v1/cases.py"
    cases = module(ROOT / cases_path, sources[cases_path], "hia_dtype_object_original_property_requests")
    library, call_adapter, object_adapter = [path.resolve(strict=True)
        for path in (args.library, args.call_adapter, args.object_adapter)]
    binaries = {str(path): path.read_bytes() for path in (library, call_adapter, object_adapter)}
    need(all(identity(binaries[str(path)])["sha256"] == digest for path, digest in (
        (library, args.sha256), (call_adapter, args.call_adapter_sha256),
        (object_adapter, args.object_adapter_sha256))),
        "complete actual native image and both independently host-compiled C-API adapters")
    options = dict(library=library, sha256=args.sha256,
        call_adapter=call_adapter, call_adapter_sha256=args.call_adapter_sha256,
        object_adapter=object_adapter, object_adapter_sha256=args.object_adapter_sha256)
    report = dict(schema="heptatorch.public-dtype-object.candidate-observation.v1",
        status="FAIL_INCOMPLETE_NATIVE_DTYPE_OBJECT_OBSERVATION",
        process=dict(pid=os.getpid(), ppid=os.getppid(), argv=list(sys.orig_argv),
            executable=str(Path(sys.executable).resolve()), version=sys.version),
        actual_Torch_executed=False, actual_native_executed=True,
        host_C_API_object_allocation_and_reference_counting=True,
        dtype_values_and_names_supplied_by_HIA=True, expected_values_loaded_by_candidate=False,
        pure_HIA_CPython_frontend_qualified=False, complete_dtype_object_API_qualified=False,
        global_torch_installation_or_pickle_qualified=False,
        public_acceptance_promoted=False, started_ns=time.time_ns())
    namespace = None
    try:
        (output / "maps-before.txt").write_bytes(Path("/proc/self/maps").read_bytes())
        namespace = bridge.load(**options, trace=output / "native-calls.raw",
            object_trace=output / "object-calls.raw", close_report=output / "native-close.json")
        report["loaded_symbol_addresses"] = {name: bridge.ctypes.cast(function, bridge.ctypes.c_void_p).value
            for name, function in zip(tuple(namespace._argument_scope._SYMBOLS)+bridge.OBJECT_SYMBOLS,
                namespace._native._functions+namespace._native._object_functions)}
        report["argument_engine_source"] = namespace._argument_engine_source
        report["call_adapter_load"] = namespace._call_adapter_identity
        report["object_adapter_load"] = namespace._object_adapter_identity
        (output / "maps-loaded.txt").write_bytes(Path("/proc/self/maps").read_bytes())
        dtypes, counts = properties(namespace, codec, cases, output)
        surface = observer.observe(namespace, dtypes, codec.returned, codec.exception_record,
            codec.python_type, before=lambda index: namespace._native.case(1000+index))
        dump(output / "object-surface.json", surface)
        partial = ownership.partial(namespace._object_adapter, namespace, codec)
        dump(output / "partial-construction.json", partial)
        need(namespace._native._index == 0 and bridge.state(namespace) == dict(modes=[], disabled=0),
             "property/object controls make no old argument calls or leave any override state")
        report["native_close"] = namespace._native.close()
        del dtypes
        namespace = None
        gc.collect()
        (output / "maps-after.txt").write_bytes(Path("/proc/self/maps").read_bytes())
        lifetime = ownership.lifetimes(output / "lifetimes", bridge, options, codec)
        dump(output / "lifetime-controls.json", lifetime)
        need(not any(name == "torch" or name.startswith("torch.") for name in sys.modules),
             "all actual object, descriptor, conversion and lifetime calls ran without Torch")
        need(all((ROOT / path).read_bytes() == raw for path, raw in sources.items())
             and all(Path(path).read_bytes() == raw for path, raw in binaries.items()),
             "all complete source and binary inputs unchanged after every observation and teardown")
        report.update(status="OBSERVED_COMPLETE329_PROPERTIES_57_NAMES_1252_OBJECT_CONTROLS_AND_LIFETIMES",
            actual_property_observations=329, actual_object_names=57, actual_canonical_objects=47,
            actual_object_controls=1252, member_counts=counts, partial_construction=partial,
            lifetime_controls=lifetime, actual_owner_modes=4,
            sources={path: identity(raw) for path, raw in sources.items()},
            binaries={path: identity(raw) for path, raw in binaries.items()},
            source=identity(Path(__file__).read_bytes()),
            Python=identity(Path(sys.executable).resolve().read_bytes()),
            output_files={name: identity((output / name).read_bytes()) for name in
                ("dtype-bindings.json", "rows.jsonl", "object-surface.json", "partial-construction.json",
                 "lifetime-controls.json", "native-calls.raw", "object-calls.raw", "native-close.json",
                 "maps-before.txt", "maps-loaded.txt", "maps-after.txt")},
            all_complete_inputs_unchanged=True, finished_ns=time.time_ns())
        dump(output / "report.json", report)
        print(json.dumps(dict(status=report["status"], actual_property_observations=329,
            actual_object_controls=1252, actual_owner_modes=4,
            actual_object_native_calls=report["native_close"]["actual_object_native_calls"]),
            sort_keys=True), flush=True)
        return report
    except BaseException:
        report["traceback"] = traceback.format_exc()
        if namespace is not None and not namespace._native._closed:
            report["failed_native_close"] = namespace._native.close()
        if not (output / "report.json").exists():
            dump(output / "report.json", report)
        raise


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("library", "call-adapter", "object-adapter", "output"):
        parser.add_argument("--"+name, type=Path, required=True)
    for name in ("sha256", "call-adapter-sha256", "object-adapter-sha256"):
        parser.add_argument("--"+name, required=True)
    return run(parser.parse_args())


if __name__ == "__main__":
    main()
