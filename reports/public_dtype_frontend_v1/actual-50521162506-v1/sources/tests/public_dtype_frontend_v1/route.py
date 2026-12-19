"""Exact original observation routing through heptatorch.values.load_dtype."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
SOURCES = {
    "capture": ("tests/public_dtype_object_v1/capture.py", dict(bytes=16035, sha256="92a980fde7d0c5b5fe3e51062f0e04748aa2d50b387d89252961aead5e82363a")),
    "object_capture": ("tests/public_dtype_object_v1/object_capture.py", dict(bytes=12213, sha256="89f8fec50145f2368c1ed5c42097dcde566cdcfde558f06691e99591b0e4c99c")),
    "compare": ("tests/public_dtype_object_v1/compare.py", dict(bytes=19881, sha256="d20a2b0cf23c57f219886f658b5b7a10f997f4399f87a3d580b2e6c526cf9bb3")),
    "object_readback": ("tests/public_dtype_object_v1/object_readback.py", dict(bytes=11880, sha256="5d60df23f6d5970963cbb5bc9e30eaaf7a467e441541e28078e6e4ef8a442651")),
}


def need(ok, message):
    if not ok:
        raise ValueError("public dtype route: " + message)


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def module(path, raw, name):
    specification = importlib.util.spec_from_file_location(name, path)
    value = importlib.util.module_from_spec(specification)
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), value.__dict__)
    need(Path(path).read_bytes() == raw, "whole original module unchanged")
    return value


def original(legacy_root, name):
    relative, pin = SOURCES[name]
    path = Path(legacy_root).resolve(strict=True) / relative
    raw = path.read_bytes()
    need(identity(raw) == pin, "entire original " + name)
    return module(path, raw, "public_dtype_original_" + name), raw


def command(kind, legacy_root, runtime, output, *, full):
    need(kind in ("arguments", "objects", "pickle"), "one explicit public-entry observation")
    result = [str(HERE / "observe.py"), "--kind", kind,
        "--legacy-root", str(Path(legacy_root).resolve(strict=True)),
        "--runtime", str(Path(runtime).resolve(strict=True)), "--output", str(Path(output).absolute())]
    if full:
        result = [str(Path(sys.executable).resolve()), "-I", "-S", "-B", *result]
    return result


def import_public(legacy_root):
    legacy_root = Path(legacy_root).resolve(strict=True)
    need("heptatorch" not in sys.modules and "heptatorch.values" not in sys.modules,
         "a fresh normal public package import")
    source_contract = json.loads((ROOT / "tools/public_dtype_frontend_v1/source-contract.json").read_bytes())
    for relative in ("heptatorch/__init__.py", "heptatorch/values.py", "heptatorch/profiles/dtype-spec.json"):
        raw = (legacy_root / relative).read_bytes()
        need(identity(raw) == source_contract["production_files"][relative]
             and raw == (ROOT / relative).read_bytes(), "the full installed public package source")
    before_path = list(sys.path)
    try:
        sys.path.insert(0, str(legacy_root))
        import heptatorch
    finally:
        sys.path[:] = before_path
    need(Path(heptatorch.__file__).resolve() == legacy_root / "heptatorch/__init__.py"
         and Path(heptatorch.values.__file__).resolve() == legacy_root / "heptatorch/values.py",
         "ordinary imports reached the exact installed public package")
    return heptatorch.values


def bindings(public, runtime):
    spec, profile, _ = public._catalogue()
    runtime = Path(runtime).resolve(strict=True)
    paths = {role: runtime / profile["artifacts"][role]["relative_path"] for role in spec["artifact_roles"]}
    options = dict(library=paths["library"], sha256=profile["artifacts"]["library"]["sha256"],
        call_adapter=paths["call_adapter"], call_adapter_sha256=profile["artifacts"]["call_adapter"]["sha256"],
        object_adapter=paths["object_adapter"], object_adapter_sha256=profile["artifacts"]["object_adapter"]["sha256"])
    return options, profile


class ReceivingBridge:
    """A dependency adapter, not a dtype value or native-kernel implementation."""
    def __init__(self, original_bridge, public, runtime, calls):
        self._original = original_bridge
        self._public = public
        self._runtime = Path(runtime).resolve(strict=True)
        self._calls = calls

    def __getattr__(self, name):
        return getattr(self._original, name)

    def load(self, library, *, call_adapter, call_adapter_sha256,
             object_adapter, object_adapter_sha256, sha256,
             trace, object_trace, close_report):
        expected, _ = bindings(self._public, self._runtime)
        actual = dict(library=Path(library).resolve(strict=True), sha256=sha256,
            call_adapter=Path(call_adapter).resolve(strict=True), call_adapter_sha256=call_adapter_sha256,
            object_adapter=Path(object_adapter).resolve(strict=True), object_adapter_sha256=object_adapter_sha256)
        need(actual == expected, "all three original observer arguments equal the source-owned catalogue")
        trace, object_trace, close_report = map(Path, (trace, object_trace, close_report))
        directory = trace.parent
        need(trace == directory / "native-calls.raw" and object_trace == directory / "object-calls.raw"
             and close_report == directory / "native-close.json",
             "the original three complete journal paths remain unchanged")
        namespace = self._public.load_dtype(self._runtime, receipts=directory)
        admission = directory.with_name(directory.name + ".public-loader.json")
        self._calls.append(dict(directory=str(directory), public_loader=str(admission),
            identity=identity(admission.read_bytes()), returned_original_namespace=True))
        return namespace


def route_observer(legacy_root, kind, public, runtime, calls):
    need(kind in ("arguments", "objects"), "one exact original observer hook")
    name, hook = ("capture", "load") if kind == "arguments" else ("object_capture", "module")
    observer, original_raw = original(legacy_root, name)
    original_load = getattr(observer, hook)
    original_bridge_path = Path(legacy_root).resolve(strict=True) / "tools/public_dtype_object_v1/bridge.py"
    def receiving_module(path, second, third):
        raw, module_name = (third, second) if hook == "load" else (second, third)
        is_bridge = Path(path).resolve(strict=True) == original_bridge_path
        if is_bridge:
            need(type(raw) is bytes and type(module_name) is str,
                 "both original loader signatures carry bytes source and a text module name")
            need(Path(path).read_bytes() == raw
                 and identity(raw) == public._catalogue()[0]["sources"]["tools/public_dtype_object_v1/bridge.py"],
                 "only the exact original bridge dependency is routed")
        loaded = original_load(path, second, third)
        if is_bridge:
            need(Path(path).read_bytes() == raw, "the complete compiled bridge bytes remain unchanged")
            return ReceivingBridge(loaded, public, runtime, calls)
        return loaded
    setattr(observer, hook, receiving_module)
    need(observer.run.__code__.co_filename == str(Path(legacy_root).resolve(strict=True) / SOURCES[name][0])
         and Path(observer.__file__).read_bytes() == original_raw,
         "the entire original observation function and actual filename remain unchanged")
    return observer


def derived_reader(legacy_root, kind):
    """Only the exact process-argv expectation changes; every semantic test remains."""
    name = "compare" if kind == "arguments" else "object_readback"
    _, raw = original(legacy_root, name)
    records = json.loads((HERE / "reader-edits.json").read_bytes())
    record = records[kind]
    need(identity(raw) == record["original"], "entire fixed original reader")
    before, after = record["before"].encode("ascii"), record["after"].encode("ascii")
    need(raw.count(before) == 1, "one exact full original argv expression")
    at = raw.index(before)
    changed = raw[:at] + after + raw[at + len(before):]
    need(identity(changed) == record["current"] and changed.count(after) == 1
         and changed.replace(after, before) == raw
         and changed[:at] + before + changed[at + len(after):] == raw,
         "whole global and positional reader inverse")
    path = Path(legacy_root).resolve(strict=True) / SOURCES[name][0]
    specification = importlib.util.spec_from_file_location("public_dtype_receiving_" + name, path)
    result = importlib.util.module_from_spec(specification)
    result.__dict__["_public_entry_argv"] = command
    exec(compile(changed, str(path), "exec", dont_inherit=True, optimize=0), result.__dict__)
    return result, dict(original=record["original"], current=record["current"],
        before=record["before"], after=record["after"], offset=at,
        whole_global_inverse=True, whole_positional_inverse=True,
        original_values_refusals_raw_trace_and_Owner_assertions_unchanged=True)
