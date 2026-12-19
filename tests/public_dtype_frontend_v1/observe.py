#!/usr/bin/env python3
"""Execute the complete original dtype observers through the normal package."""
import argparse
import base64
import gc
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import pickle
import sys
import time
import traceback
from types import ModuleType

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def need(ok, message):
    if not ok:
        raise ValueError("public dtype observation: " + message)


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def dump(path, value):
    raw = (json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False) + "\n").encode("ascii")
    with Path(path).open("xb") as stream:
        stream.write(raw)
        stream.flush()
        os.fsync(stream.fileno())
    need(Path(path).read_bytes() == raw, "complete public observation readback")


def route():
    path = HERE / "route.py"
    spec = importlib.util.spec_from_file_location("public_dtype_complete_route", path)
    value = importlib.util.module_from_spec(spec)
    exec(compile(path.read_bytes(), str(path), "exec", dont_inherit=True, optimize=0), value.__dict__)
    return value


def pickle_roundtrips(public, runtime, output):
    need(not output.exists(), "fresh bounded serialization observations")
    output.mkdir(parents=True)
    before = Path("/proc/self/maps").read_bytes()
    (output / "maps-before.txt").write_bytes(before)
    namespace = public.load_dtype(runtime, receipts=output)
    (output / "maps-loaded.txt").write_bytes(Path("/proc/self/maps").read_bytes())
    rows, type_rows = [], []
    try:
        members = sorted((name, value) for name, value in vars(namespace).items()
            if type(value) is namespace.dtype)
        need(len(members) == 57 and len({id(value) for _, value in members}) == 47,
             "the original complete native singleton and alias population")
        need(pickle.HIGHEST_PROTOCOL == 5 and "torch" not in sys.modules,
             "the fixed CPython protocol range and initially absent module entry")
        with public.pickle_context(namespace):
            for protocol in range(6):
                for name, value in members:
                    index = len(rows)
                    namespace._native.case(index)
                    first = namespace._native._object_index
                    primary = value.__reduce__()
                    need(type(primary) is str and getattr(namespace, primary) is value,
                         "the original HIA reduction resolves to its canonical object")
                    payload = pickle.dumps(value, protocol=protocol)
                    restored = pickle.loads(payload)
                    need(restored is value, "the complete pickle roundtrip preserves singleton identity")
                    rows.append(dict(index=index, name=name, primary=primary, protocol=protocol,
                        payload_base64=base64.b64encode(payload).decode("ascii"), payload=identity(payload),
                        returned_original_singleton=True,
                        trace_extent=dict(first=first, after=namespace._native._object_index)))
            for protocol in range(6):
                index = 342 + protocol
                namespace._native.case(index)
                first = namespace._native._object_index
                payload = pickle.dumps(namespace.dtype, protocol=protocol)
                restored = pickle.loads(payload)
                need(restored is namespace.dtype, "the original heap type resolves through its original module")
                type_rows.append(dict(index=index, protocol=protocol,
                    payload_base64=base64.b64encode(payload).decode("ascii"), payload=identity(payload),
                    returned_original_type=True,
                    trace_extent=dict(first=first, after=namespace._native._object_index)))
            with public.pickle_context(namespace):
                need(sys.modules.get("torch") is namespace, "nested identical namespace")
            need(sys.modules.get("torch") is namespace, "nested exit restores the outer namespace")
        need("torch" not in sys.modules, "ordinary serialization exit restores the absent module entry")
        marker = RuntimeError("public dtype pickle context exception identity")
        try:
            with public.pickle_context(namespace):
                raise marker
        except RuntimeError as error:
            need(error is marker, "the original body exception survives scope restoration")
        need("torch" not in sys.modules, "exception exit restores the absent module entry")
        foreign = ModuleType("torch")
        sys.modules["torch"] = foreign
        try:
            try:
                with public.pickle_context(namespace):
                    raise AssertionError("a foreign Torch entry must not be replaced")
            except RuntimeError:
                need(sys.modules.get("torch") is foreign, "foreign module identity remains unchanged")
            else:
                raise AssertionError("foreign Torch was accepted")
        finally:
            del sys.modules["torch"]
        need(len(rows) == 342 and len(type_rows) == 6 and namespace._native._index == 0,
             "all complete serialization observations and no argument-kernel calls")
        close = namespace._native.close()
        report = dict(schema="heptatorch.public.dtype-pickle-observation.v1",
            status="OBSERVED_COMPLETE_NATIVE_DTYPE_SCOPED_PICKLE_ROUNDTRIPS",
            rows=rows, type_rows=type_rows, actual_names=57, actual_singletons=47,
            actual_value_protocol_pairs=342, actual_type_protocol_pairs=6,
            protocols=list(range(6)), nested_context_restored=True,
            original_body_exception_preserved=True, foreign_module_refused_without_mutation=True,
            final_torch_module_absent=True, original_reducers_unchanged=True,
            custom_reducers_registered=False, pickle_module="stdlib pickle",
            actual_Torch_executed=False, actual_native_executed=True,
            reference_pickle_byte_parity_claimed=False, global_torch_installation_qualified=False,
            complete_frontend_qualified=False, native_close=close)
        del members, value, restored
        namespace = None
        gc.collect()
        (output / "maps-after.txt").write_bytes(Path("/proc/self/maps").read_bytes())
        report["files"] = {name: identity((output / name).read_bytes()) for name in
            ("native-calls.raw", "object-calls.raw", "native-close.json",
             "maps-before.txt", "maps-loaded.txt", "maps-after.txt")}
        report["public_admission"] = dict(path=str(output.with_name(output.name + ".public-loader.json")),
            **identity(output.with_name(output.name + ".public-loader.json").read_bytes()))
        dump(output / "pickle.json", report)
        return report
    except BaseException:
        if namespace is not None and not namespace._native._closed:
            namespace._native.close()
        raise


def run(args):
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
         and sys.implementation.name == "cpython" and sys.version_info[:2] == (3, 12),
         "the original isolated unoptimized CPython observation host")
    need(not any(name == "torch" or name.startswith("torch.") for name in sys.modules),
         "no Torch module is imported into the candidate observer")
    helper = route()
    public = helper.import_public(args.legacy_root)
    options, profile = helper.bindings(public, args.runtime)
    output = args.output.absolute()
    need(list(sys.orig_argv) == helper.command(args.kind, args.legacy_root, args.runtime, output, full=True),
         "the complete actual public-entry process command")
    calls = []
    entry = dict(schema="heptatorch.public.dtype-entry-execution.v1", status="FAIL_PUBLIC_DTYPE_ENTRY",
        kind=args.kind, started_ns=time.time_ns(),
        process=dict(pid=os.getpid(), ppid=os.getppid(), argv=list(sys.orig_argv)),
        current_entry_source=identity(Path(__file__).read_bytes()),
        route_source=identity((HERE / "route.py").read_bytes()),
        installed_sources={name: identity((args.legacy_root / name).read_bytes()) for name in
            ("heptatorch/__init__.py", "heptatorch/values.py", "heptatorch/profiles/dtype-spec.json",
             "heptatorch/profiles/public_dtype_object_v1.json")},
        public_load_calls=calls, complete_profile=profile,
        original_observation_bodies_unchanged=True, actual_Torch_executed=False,
        original_case_objects_or_expected_values_changed=False)
    try:
        if args.kind == "pickle":
            result = pickle_roundtrips(public, args.runtime.resolve(strict=True), output)
            path = output.with_name(output.name + ".public-loader.json")
            calls.append(dict(directory=str(output), public_loader=str(path),
                identity=identity(path.read_bytes()), returned_original_namespace=True))
        else:
            observer = helper.route_observer(args.legacy_root, args.kind, public, args.runtime, calls)
            result = observer.run(argparse.Namespace(output=output, **options))
            relative, pin = helper.SOURCES["capture" if args.kind == "arguments" else "object_capture"]
            entry["original_observer"] = dict(path=str(args.legacy_root / relative), **pin)
        need(len(calls) == (5 if args.kind == "objects" else 1),
             "every original load, including all four surviving-owner loads, used the public entry")
        need(not any(name == "torch" or name.startswith("torch.") for name in sys.modules),
             "all public observations restore the original absent Torch module state")
        entry.update(status="OBSERVED_COMPLETE_PUBLIC_DTYPE_ENTRY_" + args.kind.upper(),
            completed_ns=time.time_ns(), original_report_status=result["status"],
            all_public_load_calls_recorded=True, no_global_namespace_owner_cache=True,
            no_Torch_module_left_installed=True)
        dump(output / "entry.json", entry)
        return entry
    except BaseException:
        output.mkdir(parents=True, exist_ok=True)
        entry["traceback"] = traceback.format_exc()
        entry["failed_ns"] = time.time_ns()
        if not (output / "entry.json").exists():
            dump(output / "entry.json", entry)
        raise


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--kind", choices=("arguments", "objects", "pickle"), required=True)
    for name in ("legacy-root", "runtime", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    return run(parser.parse_args())


if __name__ == "__main__":
    main()
