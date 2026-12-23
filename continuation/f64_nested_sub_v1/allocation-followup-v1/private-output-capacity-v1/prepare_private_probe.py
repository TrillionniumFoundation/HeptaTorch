#!/usr/bin/env python3
"""Derive a separate private-probe serialization launcher from pinned HIA sources.

This authoring helper never edits an executable and never changes the generic
runtime linker. Native execution and allocation qualification are separate steps.
"""
import argparse
import ast
import hashlib
import importlib.util
import inspect
import json
from pathlib import Path
import re
import stat
import struct
import sys
import types

INPUT_BYTES = 1048576
WORKSPACE_BYTES = 1048576
STACK_BYTES = 8388608
MAX_OWNER_BYTES = 16777216
RESPONSE_HEADER_BYTES = 24
RESPONSE_CAPACITY = 64
OUTPUT_BYTES = MAX_OWNER_BYTES + RESPONSE_HEADER_BYTES + RESPONSE_CAPACITY
PINS = {
    "startup": {"blob_sha": "c5760b4186be79aa1af71bda1675753cdc975e5c", "bytes": 6007,
                "sha256": "89e57b1da4b00e239a456595d88d7bd9a83cfad22ff4d2584a5ea584f3cb460a"},
    "native_filter": {"blob_sha": "1761105fa4c010ca210d2095b20481278eda4f81", "bytes": 5020,
                      "sha256": "28ab8964f5ff1531cdf035abdc1eae1466b7297a563931f2925b602ca0aec480"},
    "reference_runtime": {"blob_sha": "8dd0391fe7b5c37eb505a269f811f9ba130b54ab", "bytes": 284515,
                          "sha256": "e822bff94e5ea46d1e8ca5a7bd46c1f42b1b91300d53774c308a937c75a1f900"},
    "private_runtime": {"blob_sha": "6c94191e1cc1cb69e90273c7029d5a328cacb6df", "bytes": 284515,
                        "sha256": "a19e2aa2f90127409c70ad7bdc501d7d3f67d898ea9d0f2ebcac2437791b2ba8"},
}


def need(ok, message):
    if not ok:
        raise ValueError(message)


def identity(raw):
    return dict(blob_sha=hashlib.sha1(b"blob " + str(len(raw)).encode("ascii") + b"\0" + raw).hexdigest(),
                bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def bind(path, expected=None):
    path = Path(path).absolute()
    need(path.resolve(strict=True) == path, "canonical non-symlink source")
    before = path.stat()
    need(stat.S_ISREG(before.st_mode), "regular source")
    raw = path.read_bytes()
    after = path.stat()
    fields = ("st_dev", "st_ino", "st_mode", "st_size", "st_mtime_ns", "st_ctime_ns")
    need(all(getattr(before, key) == getattr(after, key) for key in fields), "stable complete source")
    need(expected is None or identity(raw) == expected, "complete three-field source identity: " + str(path))
    return raw


def replace_once(source, old, new):
    assert source.count(old) == 1, (old, source.count(old))
    return source.replace(old, new)


def private_filter_prefix(module, stack_bytes, workspace_bytes, input_bytes, *, output_bytes):
    source = inspect.getsource(module.template)
    old = """    emit('4c 89 e7 4c 89 ee 49 8d 94 24');word(OUTPUT_OFFSET)
    emit('b9');word(output_bytes)
    emit('4d 8d 84 24');word(workspace_offset)
    emit('41 b9');word(workspace_bytes)
    emit('e8');hole=len(code);word(0)
"""
    new = """    emit('49 89 a4 24');word(WIRE_BYTES+2048)
    emit('31 ff be');word(STACK_BYTES+8192)
    emit('31 d2 41 ba 22 00 00 00 49 c7 c0 ff ff ff ff 45 31 c9')
    emit('b8 09 00 00 00 0f 05 48 3d 01 f0 ff ff');branch('0f 83','io')
    emit('49 89 84 24');word(WIRE_BYTES+2056)
    emit('48 8d b8 00 10 00 00 be');word(STACK_BYTES)
    emit('ba 03 00 00 00 b8 0a 00 00 00 0f 05 48 85 c0');branch('0f 85','io')
    emit('49 8b 84 24');word(WIRE_BYTES+2056)
    emit('48 8d a0');word(STACK_BYTES+4096)
    emit('48 83 ec 40 4c 89 24 24 4c 89 6c 24 08')
    emit('49 8d 84 24');word(OUTPUT_OFFSET)
    emit('48 89 44 24 10 48 c7 44 24 18');word(output_bytes)
    emit('49 8d 84 24');word(workspace_offset)
    emit('48 89 44 24 20 48 c7 44 24 28');word(workspace_bytes)
    emit('48 89 e7 48 8d 74 24 30')
    emit('e8');hole=len(code);word(0)
    emit('44 8b 74 24 30')
    emit('49 8b a4 24');word(WIRE_BYTES+2048)
    emit('49 8b bc 24');word(WIRE_BYTES+2056)
    emit('be');word(STACK_BYTES+8192)
    emit('b8 0b 00 00 00 0f 05 48 85 c0');branch('0f 85','io')
    emit('44 89 f0')
"""
    source = replace_once(source, old, new)
    namespace = dict(module.template.__globals__, WIRE_BYTES=input_bytes,
                     OUTPUT_OFFSET=input_bytes+4096, STACK_BYTES=stack_bytes)
    exec(compile(source, '<separate-guarded-stack-filter-authoring>', 'exec'), namespace)
    prefix, hole = namespace['template'](output_bytes=output_bytes, workspace_bytes=workspace_bytes)
    return prefix, hole, {'stack_bytes':stack_bytes,'guard_bytes_each':4096,'mapping_bytes':stack_bytes+8192,
                         'budget_reserve':4096,'workspace_bytes':workspace_bytes,'input_bytes':input_bytes,'output_bytes':output_bytes,
                         'normal_cleanup_unmaps_stack':True}, source


def load_inputs(startup_path, filter_path):
    startup_raw = bind(startup_path, PINS["startup"])
    spec = importlib.util.spec_from_file_location("private_probe_original_startup", startup_path)
    original = importlib.util.module_from_spec(spec)
    exec(compile(startup_raw, str(startup_path), "exec"), original.__dict__)
    filter_raw = bind(filter_path, PINS["native_filter"])
    nodes = ast.parse(filter_raw, filename=str(filter_path)).body
    template = next(node for node in nodes if isinstance(node, ast.FunctionDef) and node.name == "template")
    namespace = dict(struct=struct, OUTPUT_BYTES=8 << 20, WORKSPACE_BYTES=16 << 20,
                     WIRE_BYTES=8 << 20, OUTPUT_OFFSET=(8 << 20) + 4096)
    tree = ast.Module(body=[template], type_ignores=[])
    exec(compile(tree, str(filter_path), "exec"), namespace)
    module = types.SimpleNamespace(template=namespace["template"])
    expected = inspect.getsource(original.filter_prefix)
    expected = replace_once(expected,
        "def filter_prefix(module, stack_bytes, workspace_bytes, io_bytes=1048576):",
        "def private_filter_prefix(module, stack_bytes, workspace_bytes, input_bytes, *, output_bytes):")
    expected = expected.replace("io_bytes", "input_bytes")
    expected = replace_once(expected,
        "namespace['template'](output_bytes=input_bytes, workspace_bytes=workspace_bytes)",
        "namespace['template'](output_bytes=output_bytes, workspace_bytes=workspace_bytes)")
    expected = replace_once(expected,
        "'input_bytes':input_bytes,'output_bytes':input_bytes,",
        "'input_bytes':input_bytes,'output_bytes':output_bytes,")
    need(inspect.getsource(private_filter_prefix) == expected, "whole explicit constructor source derivation")
    bind(startup_path, PINS["startup"])
    bind(filter_path, PINS["native_filter"])
    return original, module


def functions(raw):
    pairs = [(match.group(1).decode("ascii"), match.group(0))
             for match in re.finditer(rb"^fn (f[0-9]+)\([^\n]+\n[\s\S]*?^end\n", raw, re.M)]
    need(len(pairs) == 44 and len(dict(pairs)) == 44, "complete original 44-function population")
    return dict(pairs)


def prefix_constants(body):
    values, writes = {}, []
    for line in body.decode("ascii").splitlines():
        if '"function":"f13"' in line:
            break
        constant = re.fullmatch(r'  (v[0-9]+):u64 = const\(\) \{"value":([0-9]+)\}', line)
        if constant:
            values[constant.group(1)] = int(constant.group(2))
            continue
        write = re.fullmatch(r'  (v[0-9]+):u64 = call\(v0,(v[0-9]+),(v[0-9]+),(v[0-9]+)\) \{"function":"f14"\}', line)
        if write:
            offset, value, width = (values[write.group(i)] for i in (2, 3, 4))
            need(width in (1, 2, 4, 8) and 0 <= value < (1 << (8 * width)), "fixed prefix literal width")
            writes.append(dict(offset=offset, value=value, width=width, variable=write.group(3)))
    need(len(writes) == 85, "complete original prefix literal writes")
    size = max(row["offset"] + row["width"] for row in writes)
    raw, coverage = bytearray(size), bytearray(size)
    for row in writes:
        at, width = row["offset"], row["width"]
        raw[at:at + width] = row["value"].to_bytes(width, "little")
        for index in range(at, at + width):
            coverage[index] += 1
    need(size == 674 and all(value == 1 for value in coverage), "whole original launcher prefix coverage")
    return bytes(raw), writes


def export(raw):
    first, rest = raw.split(b"\n", 1)
    need(b"exports(" not in raw, "unexported complete reference source")
    return first + b"\nexports(f0)\n" + rest


def derive(runtime_raw, startup_path, filter_path):
    need(identity(runtime_raw) == PINS["reference_runtime"], "whole fixed runtime source")
    original, module = load_inputs(startup_path, filter_path)
    old_prefix, old_hole, old_layout, _ = original.filter_prefix(
        module, STACK_BYTES, WORKSPACE_BYTES, INPUT_BYTES)
    repeated, repeated_hole, repeated_layout, _ = private_filter_prefix(
        module, STACK_BYTES, WORKSPACE_BYTES, INPUT_BYTES, output_bytes=INPUT_BYTES)
    need((repeated, repeated_hole, repeated_layout) == (old_prefix, old_hole, old_layout),
         "explicit constructor reproduces complete original prefix and metadata")
    new_prefix, new_hole, layout, authoring = private_filter_prefix(
        module, STACK_BYTES, WORKSPACE_BYTES, INPUT_BYTES, output_bytes=OUTPUT_BYTES)
    need(new_hole == old_hole == 478 and len(new_prefix) == len(old_prefix) == 674,
         "unchanged launcher size and entry relocation")
    need({key: value for key, value in layout.items() if key != "output_bytes"} ==
         {key: value for key, value in old_layout.items() if key != "output_bytes"},
         "input, workspace, guarded stack, cleanup, and reserve metadata unchanged")
    need(layout["output_bytes"] == OUTPUT_BYTES and OUTPUT_BYTES == 16777304,
         "private serialization capacity equals 24 + 64 + maximum whole Owner")
    before = functions(runtime_raw)
    stored_prefix, writes = prefix_constants(before["f6"])
    need(stored_prefix == old_prefix, "whole source-emitted launcher equals the original native constructor")
    changed_body, edits = before["f6"], []
    for row in writes:
        at, width = row["offset"], row["width"]
        new_value = int.from_bytes(new_prefix[at:at + width], "little")
        if new_value == row["value"]:
            continue
        variable = row["variable"]
        need(len(re.findall(rb"\b" + variable.encode("ascii") + rb"\b", before["f6"])) == 2,
             "changed prefix word has only its declaration and unique data use")
        old = ('  %s:u64 = const() {"value":%d}' % (variable, row["value"])).encode("ascii")
        new = ('  %s:u64 = const() {"value":%d}' % (variable, new_value)).encode("ascii")
        changed_body = replace_once(changed_body, old, new)
        edits.append(dict(variable=variable, offset=at, width=width,
                          before=str(row["value"]), after=str(new_value)))
    need([row["variable"] for row in edits] == ["v59", "v62", "v155", "v158", "v191"],
         "only five scoped launcher literal constants change")
    need(prefix_constants(changed_body)[0] == new_prefix, "whole derived launcher equals explicit constructor")
    candidate = replace_once(runtime_raw, before["f6"], changed_body)
    after = functions(candidate)
    need(list(before) == list(after) and [name for name in before if before[name] != after[name]] == ["f6"],
         "all 43 other HIA functions remain byte identical")
    inverse_body = changed_body
    for row in edits:
        old = ('  %s:u64 = const() {"value":%s}' % (row["variable"], row["before"])).encode("ascii")
        new = ('  %s:u64 = const() {"value":%s}' % (row["variable"], row["after"])).encode("ascii")
        inverse_body = replace_once(inverse_body, new, old)
    need(inverse_body == before["f6"] and replace_once(candidate, changed_body, inverse_body) == runtime_raw,
         "complete source inverse")
    need(identity(candidate) == PINS["private_runtime"], "whole independent private runtime source pin")
    report = dict(schema="heptatorch.f64.nested-sub.private-output.source-admission.v1",
        status="PASS_SOURCE_ONLY_PRIVATE_SERIALIZATION_CAPACITY",
        reference_source=identity(runtime_raw), private_source=identity(candidate),
        constructor_sources=dict(startup=PINS["startup"], native_filter=PINS["native_filter"]),
        original_constructor_reproduced=True, explicit_constructor_source_verified=True,
        original_prefix=identity(old_prefix), private_prefix=identity(new_prefix),
        changed_function="f6", byte_identical_other_functions=43, complete_source_inverse=True,
        literal_edits=edits, prefix_byte_differences=[i for i, (a, b) in enumerate(zip(old_prefix, new_prefix)) if a != b],
        entry_call_hole=new_hole, launcher_bytes=len(new_prefix), private_layout=layout,
        private_io_mapping_bytes=INPUT_BYTES + 4096 + OUTPUT_BYTES + WORKSPACE_BYTES,
        maximum_owner_bytes=MAX_OWNER_BYTES, protocol_response_capacity=RESPONSE_CAPACITY,
        envelope_header_bytes=RESPONSE_HEADER_BYTES, numerical_or_owner_predicates_changed=False,
        generic_runtime_linker_changed=False, actual_allocation_failure_site="PENDING_ORIGINAL_RECEIPT_AND_NEW_PROJECT_RUN",
        native_execution_performed=False, CPython_execution="THIS_REPORT_IS_CREATED_ONLY_BY_THIS_ACTUAL_CPYTHON_PROCESS")
    return candidate, new_prefix, old_prefix, authoring, report


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False, description=__doc__)
    for name in ("startup", "native-filter", "reference-runtime", "expected-private-runtime", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "run with Python -I -S -B and assertions enabled")
    source = bind(args.reference_runtime, PINS["reference_runtime"])
    expected = bind(args.expected_private_runtime, PINS["private_runtime"])
    candidate, private_prefix, original_prefix, authoring, report = derive(
        source, args.startup.resolve(strict=True), args.native_filter.resolve(strict=True))
    need(candidate == expected, "complete candidate matches independently published source")
    output = args.output.absolute()
    need(output.resolve() == output and not output.exists(), "fresh canonical authoring output")
    output.mkdir(parents=True)
    (output / "runtime-without-exports.hepta").write_bytes(candidate)
    (output / "runtime.hepta").write_bytes(export(candidate))
    (output / "private-startup-prefix.bin").write_bytes(private_prefix)
    (output / "original-startup-prefix.bin").write_bytes(original_prefix)
    (output / "private-startup-authoring.py").write_text(authoring)
    report["program"] = identity(bind(Path(__file__).resolve()))
    report["exported_private_source"] = identity(export(candidate))
    report["source_inputs_unchanged"] = (
        bind(args.reference_runtime, PINS["reference_runtime"]) == source and
        bind(args.expected_private_runtime, PINS["private_runtime"]) == expected)
    (output / "source-admission.json").write_text(json.dumps(report, sort_keys=True, indent=2, allow_nan=False) + "\n")
    print(json.dumps(dict(status=report["status"], private_source=report["private_source"],
                         private_layout=report["private_layout"]), sort_keys=True))


if __name__ == "__main__":
    main()
