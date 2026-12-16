#!/usr/bin/env python3
"""Observe all frozen public-call recipes through an explicit native HIA/Python bridge."""
import argparse
import gzip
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
REFERENCE = ROOT / "tests/public_dtype_reference_v1/cases.py"
BRIDGE = ROOT / "tools/public_dtype_bridge_v1/bridge.py"
REFERENCE_PIN = dict(bytes=20424,sha256="b0ef84cc68f1a32cdf3cdb70f81759591d931d8d6195718f22aa3c70dc83bf40")
DERIVED_PIN = dict(bytes=20432,sha256="81c19339b6c990d409643aa9f80bae79d065226641c38ab65085a56eb8dda083")
BRIDGE_PIN = dict(bytes=15054,sha256="c2d19a6df21cf22ce86c8346fd3ec7b6ac359bc23cce5e69d7b6fdfd821eef83")
EDITS = [
    ("    from torch.overrides import TorchFunctionMode\n",
     "    TorchFunctionMode = torch.overrides.TorchFunctionMode\n"),
    ("                actual_torch_executed=True, native_executed=False)\n",
     "                actual_torch_executed=False, native_executed=True)\n"),
]


def need(ok, reason):
    if not ok:
        raise ValueError(reason)


def identity(raw):
    return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())


def canonical(value):
    return (json.dumps(value,sort_keys=True,separators=(",",":"),allow_nan=False)+"\n").encode()


def dump(path,value):
    temporary = path.with_name(path.name+".tmp")
    temporary.write_bytes(canonical(value))
    temporary.replace(path)


def derive():
    original = REFERENCE.read_bytes()
    need(identity(original) == REFERENCE_PIN,"entire original actual-public fixture source")
    current,positions = original,[]
    for old,new in EDITS:
        before,after = old.encode(),new.encode()
        need(current.count(before) == 1,"one exact explicit host/actual-execution receiving edit")
        at = current.index(before)
        positions.append(at)
        current = current[:at]+after+current[at+len(before):]
    need(identity(current) == DERIVED_PIN,"entire native observation fixture identity")
    reverse = current
    for (old,new),at in reversed(list(zip(EDITS,positions))):
        before,after = old.encode(),new.encode()
        need(reverse[at:at+len(after)] == after,"entire positioned receiving inverse")
        reverse = reverse[:at]+before+reverse[at+len(after):]
    need(reverse == original,"every original30186 recipe and observation byte recovered")
    proof = dict(schema="heptatorch.public-dtype.arguments.observation-source.v1",
        original=REFERENCE_PIN,receiving=DERIVED_PIN,edits=[dict(before=a,after=b) for a,b in EDITS],
        whole_inverse=True,original_recipes_callbacks_and_exception_observation_unchanged=True,
        only_mode_import_and_actual_execution_flags_changed=True)
    return current,proof


def load(path,name,raw):
    spec = importlib.util.spec_from_file_location(name,path)
    value = importlib.util.module_from_spec(spec)
    exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),value.__dict__)
    return value


def run(args):
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
         and sys.implementation.name == "cpython" and sys.version_info[:2] == (3,12)
         and sys.platform == "linux" and platform.machine() == "x86_64",
         "actual isolated unoptimized host CPython3.12 bridge process")
    need("torch" not in sys.modules and not any(name.startswith("torch.") for name in sys.modules),
         "candidate process contains no public/private Torch module")
    output = args.output.absolute()
    need(output == output.resolve() and not output.exists(),"fresh whole actual bridge observation")
    output.mkdir(parents=True)
    library = args.library.resolve(strict=True)
    library_raw = library.read_bytes()
    need(identity(library_raw)["sha256"] == args.sha256,"exact actual HIA five-export shared library")
    bridge_raw = BRIDGE.read_bytes()
    need(identity(bridge_raw) == BRIDGE_PIN,"complete explicit thin bridge source")
    source,proof = derive()
    cases = load(REFERENCE,"public_dtype_observation_cases",source)
    bridge = load(BRIDGE,"public_dtype_transitional_bridge",bridge_raw)
    rows = cases.recipes()
    need(len(rows) == 30186,"entire unchanged original public observation population")
    report = dict(schema="heptatorch.public-dtype.arguments.bridge-observation.v1",
        status="FAIL_INCOMPLETE_ACTUAL_PUBLIC_DTYPE_BRIDGE_OBSERVATION",completed=0,
        actual_Torch_executed=False,actual_native_executed=True,
        explicit_Python_thin_bridge_used=True,pure_HIA_CPython_frontend=False,
        native_full_library=identity(library_raw),library=str(library),source_inverse=proof,
        bridge_source=BRIDGE_PIN,complete_actual_rows=str(output / "rows.jsonl.gz"),
        native_trace=str(output / "native-calls.raw"),pid=os.getpid(),argv=list(sys.argv),
        Python_executable=str(Path(sys.executable).resolve()),Python_version=sys.version,
        started_ns=time.time_ns(),inputs={})
    namespace = None
    def save():
        dump(output / "report.json",report)
    save()
    try:
        (output / "maps-before.txt").write_bytes(Path("/proc/self/maps").read_bytes())
        namespace = bridge.load(library,sha256=args.sha256,trace=output / "native-calls.raw")
        (output / "maps-loaded.txt").write_bytes(Path("/proc/self/maps").read_bytes())
        actual_names = {name:value for name,value in vars(namespace).items() if type(value) is namespace.dtype}
        names = cases.names()
        need(set(actual_names) == {name for name,number in names}
             and len({id(value) for value in actual_names.values()}) == 47,
             "all exact47 dtype singleton identities and ten aliases")
        for number,primary,alias in cases.DTYPES:
            value = getattr(namespace,primary)
            need(type(value).__module__ == "torch" and type(value).__qualname__ == "dtype"
                 and repr(value) == str(value) == "torch."+primary
                 and (not alias or getattr(namespace,alias) is value),
                 "entire public dtype identity/name surface used by both APIs")
        report["dtype_singletons"] = dict(objects=47,names=sorted(actual_names),aliases=10,
            complete_dtype_property_method_API_qualified=False)
        report["loaded_symbol_addresses"] = {name:bridge._ct.cast(function,bridge._ct.c_void_p).value
            for name,function in zip(bridge._SYMBOLS,namespace._native._functions)}
        save()
        with (output / "rows.jsonl.gz").open("xb") as stream:
            with gzip.GzipFile(filename="",mode="wb",fileobj=stream,mtime=0) as compressed:
                for recipe in rows:
                    namespace._native.case(recipe["index"])
                    start = namespace._native._index
                    actual = cases.actual(namespace,recipe)
                    need(actual["actual_torch_executed"] is False and actual["native_executed"] is True,
                         "candidate observation never relabels its Python/native execution as Torch")
                    need(bridge._stack() == [] and bridge._TLS.disabled == 0,
                         "all callback and disabled-mode state restored after every actual case")
                    actual["native_trace_extent"] = dict(first=start,after=namespace._native._index)
                    compressed.write(canonical(actual))
                    report["completed"] += 1
                    if report["completed"] % 512 == 0:
                        compressed.flush()
                        stream.flush()
                        os.fsync(stream.fileno())
                        save()
                        print(json.dumps(dict(completed=report["completed"],native_calls=namespace._native._index),
                                         sort_keys=True),flush=True)
            stream.flush()
            os.fsync(stream.fileno())
        report["native_close"] = namespace._native.close()
        namespace = None
        (output / "maps-after.txt").write_bytes(Path("/proc/self/maps").read_bytes())
        need(not any(name == "torch" or name.startswith("torch.") for name in sys.modules),
             "actual candidate never imported Torch")
        need(library.read_bytes() == library_raw and BRIDGE.read_bytes() == bridge_raw
             and derive() == (source,proof),"all complete actual native and bridge source inputs unchanged")
        for path in (Path(__file__),REFERENCE,BRIDGE,library,Path(sys.executable).resolve()):
            report["inputs"][str(path.resolve())] = identity(path.read_bytes())
        report.update(status="OBSERVED_COMPLETE30186_PUBLIC_DTYPE_BRIDGE_CALLS_WITH_NATIVE_TRACE",
            completed=30186,ordinary_before_after_calls=60372,finished_ns=time.time_ns(),
            rows=identity((output / "rows.jsonl.gz").read_bytes()),
            trace=identity((output / "native-calls.raw").read_bytes()),
            all_complete_source_inputs_unchanged=True,expected_values_loaded_by_candidate=False,
            public_API_qualified=False,production_registry_changed=False)
        save()
        print(json.dumps(dict(status=report["status"],completed=30186,
            actual_native_calls=report["native_close"]["actual_native_calls"]),sort_keys=True),flush=True)
        return report
    except BaseException:
        report["traceback"] = traceback.format_exc()
        if namespace is not None and not namespace._native._closed:
            report["failed_native_close"] = namespace._native.close()
        save()
        raise


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--library",type=Path,required=True)
    parser.add_argument("--sha256",required=True)
    parser.add_argument("--output",type=Path,required=True)
    run(parser.parse_args())


if __name__ == "__main__":
    main()
