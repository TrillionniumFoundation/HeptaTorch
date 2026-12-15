#!/usr/bin/env python3
"""Restore and admit the complete original F64/Half inputs before entry326 work.

This is source/reference preparation only. It executes the original canonical800
source-admission predicates on that explicitly historical source subject. No
native, Torch, compiler, or numerical case is launched and no old PASS transfers.
"""
import argparse
import ast
import hashlib
import json
from pathlib import Path
import stat
import sys
import types

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
PINS = {
    "tests/current_runtime_f64_fixtures.py": "16fc0df715400049a09cd38a00122d1f0eeb40c2a0fa5b74467dc281100d61b9",
    "tests/current_runtime_half_fixtures.py": "4e8565e6aff2ce72ec3317b94317b078ced74a9f4952a1406c04e2032c852ac4",
}
COUNTS = {"f64": (110, 190, 87, 102), "half": (146, 134, 239, 140)}
CONTROLS = {
    "f64": ("controls736.py", "16daead20d5bf9934371a8283b18a94dc03a45d3390b346d7ef5d7019d8820d8"),
    "half": ("frozen737/controls.py", "5ea842f9ffcde2bab021773d61e78ea33023b64ad37bbcd7a7a52b6f112bb25b"),
}


def need(value, message):
    if not value:
        raise ValueError("complete original entry preparation: " + message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def encoded(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()


class Inputs:
    def __init__(self):
        self.rows = {}

    def bind(self, path, expected=None, size=None, mode=None):
        path = Path(path).absolute()
        before = path.lstat()
        need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1 and not path.is_symlink(),
             "one ordinary complete input: " + str(path))
        raw = path.read_bytes()
        after = path.lstat()
        fields = ("st_dev", "st_ino", "st_mode", "st_size", "st_mtime_ns", "st_ctime_ns")
        need(all(getattr(before, key) == getattr(after, key) for key in fields), "stable complete read")
        row = dict(bytes=len(raw), sha256=sha(raw), mode=stat.S_IMODE(after.st_mode))
        need(expected is None or row["sha256"] == expected, "complete fixed input: " + str(path))
        need(size is None or len(raw) == size, "complete input extent")
        need(mode is None or row["mode"] == mode, "exact original input permission mode")
        need(self.rows.setdefault(str(path), row) == row, "unchanged repeated input")
        return raw

    def recheck(self):
        before = json.loads(json.dumps(self.rows))
        for path, row in before.items():
            self.bind(path, row["sha256"], row["bytes"], row["mode"])
        need(self.rows == before, "entire input inventory and byte/mode records unchanged")

    def unchanged(self):
        self.recheck()
        return True


def load(path, inputs, expected=None, name=None):
    path = Path(path).resolve(strict=True)
    raw = inputs.bind(path, expected)
    module = types.ModuleType(name or ("entry326_source_" + sha(raw)[:16]))
    module.__file__ = str(path)
    sys.modules[module.__name__] = module
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), module.__dict__)
    return module


def definitions(raw):
    result = {}
    lines = raw.splitlines(keepends=True)

    def visit(nodes, prefix=""):
        for node in nodes:
            if isinstance(node, (ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)):
                name = prefix + node.name
                start = min([node.lineno] + [x.lineno for x in node.decorator_list])
                body = b"".join(lines[start - 1:node.end_lineno])
                # Archived owner modules deliberately rebind an earlier full
                # predicate after retaining its callable. Preserve every source
                # definition, including the earlier binding, in lexical order.
                key = name
                if name in result:
                    result[name + "#1"] = result.pop(name)
                    key = name + "#2"
                elif name + "#1" in result:
                    ordinal = 2
                    while name + "#" + str(ordinal) in result:
                        ordinal += 1
                    key = name + "#" + str(ordinal)
                result[key] = dict(bytes=len(body), sha256=sha(body), source=body.decode())
                if isinstance(node, ast.ClassDef):
                    visit(node.body, name + ".")
    visit(ast.parse(raw).body)
    return result


def source_interfaces(kind, source, inputs):
    files = (("derived719_run.py", "frozen719/native.py", "bridge.py", "current48.py", "owner736.py")
             if kind == "f64" else
             ("derived737_run.py", "frozen737/native.py", "bridge.py", "run.py", "owner736.py"))
    result = {}
    for name in files:
        path = source / name
        raw = inputs.bind(path)
        defs = definitions(raw)
        selected = {key: value for key, value in defs.items()
                    if key.split("#", 1)[0] in {"Driver.__init__", "run_child", "Native.__init__", "Native.finish",
                               "Adapter.__init__", "Adapter.bind_package", "Adapter.reference",
                               "original_modules", "adapter_type", "bind_profile", "Reference.__init__"}}
        result[name] = dict(bytes=len(raw), sha256=sha(raw),
                            all_definitions={key: {field: value[field] for field in ("bytes", "sha256")}
                                             for key, value in defs.items()},
                            selected_complete_definitions=selected)
    return result


def prepare(output, *, print_interfaces=False):
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,
         "unoptimized Python -I -S -B")
    output = Path(output).absolute()
    need(not output.exists(), "fresh independent preparation directory")
    output.mkdir(parents=True)
    inputs = Inputs()
    inputs.bind(Path(__file__).resolve())
    modules = {}
    for relative, digest in PINS.items():
        modules[relative] = load(ROOT / relative, inputs, digest)
    f64 = modules["tests/current_runtime_f64_fixtures.py"]
    results = {}
    for kind in ("f64", "half"):
        fixture = modules["tests/current_runtime_" + kind + "_fixtures.py"]
        source = fixture.restore_source(ROOT, output / (kind + "-source"), inputs)
        reference = fixture.restore_reference(ROOT, output / (kind + "-reference"), source, inputs)
        source_manifest = fixture.bind_directory(ROOT, source, "source", inputs)
        reference_manifest = fixture.bind_directory(ROOT, reference["root"], "reference", inputs)
        source_count, reference_count, requests, producer_inputs = COUNTS[kind]
        need(source_manifest["file_count"] == source_count
             and reference_manifest["file_count"] == reference_count
             and len(reference_manifest["input_path_map"]) == producer_inputs,
             "complete original source/reference and producer-input denominators")
        relative, expected = CONTROLS[kind]
        controls = inputs.bind(source / relative, expected)
        original = inputs.bind(ROOT / "tools/current_runtime/rankn_original35_common_v1/original"
                               / (kind + "_controls.py"), expected)
        need(controls == original, "complete archived original control file equals the retained original")
        entry = definitions(controls)["entry_controls"]
        need((entry["bytes"], entry["sha256"]) ==
             ((6998, "ba632c235c28f95fa7464673d4ca5b4f556d727712154f5d8a349e4cf7c7078b")
              if kind == "f64" else
              (7497, "7b1db2c47be5e94c23455ea49fd4a74fde9184516f1e4c400a9d46538222fc0a")),
             "whole original entry code retains all original request positions")
        interfaces = source_interfaces(kind, source, inputs)
        if print_interfaces:
            for filename, row in interfaces.items():
                for name, observed in row["selected_complete_definitions"].items():
                    print(json.dumps(dict(kind=kind, file=filename, definition=name, **observed),
                                     sort_keys=True), flush=True)
        bridge = load(source / "bridge.py", inputs)
        if kind == "f64":
            entry_module = load(source / "current48.py", inputs)
            adapter_type = f64.current_adapter_type(entry_module.adapter_type(bridge), bridge, ROOT,
                                                    (ROOT / "tests/current_runtime_f64_fixtures.py",), kind)
        else:
            adapter_type = f64.current_adapter_type(bridge.Adapter, bridge, ROOT,
                                                    tuple(ROOT / name for name in PINS), kind)
        with bridge.original_modules() as (originals, old_run, startup):
            adapter = adapter_type(originals, old_run, startup)
            manifest_sha = adapter.bind_package(inputs)
            historical = adapter.candidate_admission(ROOT, inputs)
            need(manifest_sha == fixture.READER, "complete unmodified historical reader package")
            need(historical["source_sha256"] == fixture.CURRENT_SOURCE
                 and historical["native_sha256"] == fixture.CURRENT_IMAGE
                 and historical["functions"] == 800 and historical["units"] == 15,
                 "all original source predicates execute on their explicit historical800 subject")
        results[kind] = dict(source=str(source), reference=str(reference["root"]),
            original_reader_manifest_sha256=manifest_sha,
            complete_source_members=source_count, complete_reference_members=reference_count,
            complete_original_producer_inputs=producer_inputs, original_requests=requests,
            original_controls_sha256=sha(controls),
            original_entry={key: entry[key] for key in ("bytes", "sha256")},
            historical_source_admission=historical,
            reference_package_manifest=reference_manifest,
            archived_source_interfaces=interfaces)
    inputs.recheck()
    report = dict(schema="heptatorch.original326.complete-input-preparation.v1",
        status="PASS_COMPLETE_ORIGINAL326_SOURCE_AND_REFERENCE_PREPARATION_ONLY",
        original_requests=326, complete_original_package_members=580,
        complete_original_producer_inputs=242, kinds=results, inputs=inputs.rows,
        all_inputs_unchanged=True, historical_source_subject="canonical800",
        current2317_source_or_cold_build_admitted=False,
        native_executed=False, Torch_executed=False, compiler_executed=False,
        numerical_comparators_executed=False, historical_native_PASS_transferred=False,
        original47_48_complete=False, original35_qualified=False,
        full_pytorch_rewrite_complete=False)
    with (output / "preparation.json").open("xb") as stream:
        stream.write(encoded(report))
    print(json.dumps(dict(status=report["status"], original_requests=326,
                          complete_original_package_members=580, inputs=len(inputs.rows)), sort_keys=True),
          flush=True)
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--print-interfaces", action="store_true")
    args = parser.parse_args()
    prepare(args.output, print_interfaces=args.print_interfaces)


if __name__ == "__main__":
    main()
