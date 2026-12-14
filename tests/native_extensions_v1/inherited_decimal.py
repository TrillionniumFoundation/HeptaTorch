#!/usr/bin/env python3
"""Replay the unchanged scalar203 parser/control subset on a fresh integrated image.

This gate does not run or inherit the original 44-case scalar fill qualification.
The corpus and every parser/control predicate are extracted without modification
from the SHA-pinned original matrix; the native transport and replay are frozen.
"""
import argparse
import ast
import hashlib
import json
from pathlib import Path
import random
import struct
import sys
import traceback
import types

ROOT = Path(__file__).resolve().parents[2]
MATRIX = "tests/scalar_i64_decimal_v1/matrix.py"
SUPPORT = "tests/rankn_index_views/support.py"
REPLAY = "tests/rankn_shape_views/native_replay.py"
WRAPPER = "tests/rankn_clone_fill_v1/native.py"
PINS = {
    MATRIX: "fccc0e1ce46e278e9c6cfa020dbc1edfb6f8861bf334fce6975b6ac6ba07ba0b",
    SUPPORT: "5532413f1e3121e76a9786c2fdbab23385b9e4d98c3e924bf1738deb48c8b98c",
    REPLAY: "40665cce304da46d58f6d2a648a5474803c5a4a27e7464a079b2eff1a8777f63",
    WRAPPER: "664dbc21fc5d08b2f563712907e08b2a5997a0dee13e8861521b6e12be4b0a9f",
}
EXPECTED = dict(valid_integer_calls=13206, invalid_integer_refusals=272,
    format_refusals=12, late_overflow_transaction_rollback=1,
    stale_handle_refusal=1, dtype_refusal=1, all_control_owners_reclaimed=True,
    all_valid_owner_bytes_unchanged=True, all_refusals_complete_rollback=True)


def need(condition, message):
    if not condition:
        raise AssertionError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def identity(path):
    raw = path.read_bytes()
    return dict(bytes=len(raw), sha256=sha(raw))


def save(path, value):
    path.write_text(json.dumps(value, sort_keys=True, indent=2) + "\n")


def pinned_source(relative):
    raw = (ROOT / relative).read_bytes()
    need(sha(raw) == PINS[relative], "whole frozen source: " + relative)
    return raw


def module(relative, name):
    path = ROOT / relative
    result = types.ModuleType(name)
    result.__file__ = str(path)
    exec(compile(pinned_source(relative), str(path), "exec", dont_inherit=True, optimize=0), result.__dict__)
    return result


def definitions(relative, names, bindings):
    """Execute complete original top-level definitions, without a textual edit."""
    raw = pinned_source(relative)
    lines = raw.splitlines(keepends=True)
    tree = ast.parse(raw, filename=str(ROOT / relative))
    spans = {}
    for name in names:
        found = [node for node in tree.body if isinstance(node, (ast.FunctionDef, ast.ClassDef))
                 and node.name == name]
        need(len(found) == 1 and not found[0].decorator_list, "one complete undecorated definition: " + name)
        node = found[0]
        body = b"".join(lines[node.lineno - 1:node.end_lineno])
        parsed = ast.parse(body)
        need(len(parsed.body) == 1 and parsed.body[0].name == name, "whole extracted definition")
        spans[name] = dict(source=body.decode("utf-8"), sha256=sha(body),
                           first_line=node.lineno, last_line=node.end_lineno)
    namespace = dict(bindings)
    for name in names:
        exec(compile(spans[name]["source"], str(ROOT / relative) + "::" + name,
                     "exec", dont_inherit=True, optimize=0), namespace)
    return namespace, dict(path=relative, whole_file_sha256=PINS[relative],
                           definitions=spans, source_changes=0)


def bind(build_path, binary):
    """Bind current ELF/source artifacts; source-construction custody is a separate gate."""
    raw = build_path.read_bytes()
    build = json.loads(raw)
    source = build_path.parent / "runtime.hepta"
    need(build["status"] == "PASS_NATIVE_BUILD_ONLY" and build["functions"] >= 1907
         and build["units_planned"] == 35 and build["objects_reused"] is False
         and build["all_inputs_unchanged"] is True, "fresh integrated native build receipt")
    actual = identity(binary)
    need(actual == dict(bytes=build["native_bytes"], sha256=build["native_sha256"]),
         "complete current executable identity")
    need(identity(source)["sha256"] == build["source_sha256"], "complete current HIA source identity")
    return dict(native_sha256=actual["sha256"], native_bytes=actual["bytes"],
        source_sha256=build["source_sha256"], functions=build["functions"],
        build_report=dict(bytes=len(raw), sha256=sha(raw)), objects_reused=False,
        complete_build_custody_rechecked=False)


def retain(output, paths, expected=None):
    current = {}
    for relative in sorted(paths):
        path = ROOT / relative
        raw = path.read_bytes()
        current[relative] = dict(bytes=len(raw), sha256=sha(raw))
        destination = output / "producer" / relative
        if expected is None:
            destination.parent.mkdir(parents=True, exist_ok=True)
            destination.open("xb").write(raw)
        else:
            need(current[relative] == expected[relative] and destination.read_bytes() == raw,
                 "complete producer and reader bytes unchanged: " + relative)
    need(expected is None or current == expected, "complete producer source population")
    return current


def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,
         "isolated native gate and replay with assertions enabled")
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("binary", "build-report", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    output = args.output.resolve()
    output.mkdir(parents=True, exist_ok=False)
    binary = args.binary.resolve(strict=True)
    build_path = args.build_report.resolve(strict=True)
    support = module(SUPPORT, "inherited_decimal_frozen_support")
    support.pin_helpers()
    wire = support.load("tests/differentiable_view_native_review/protocol.py", "inherited_decimal_wire")
    observer = support.load("tests/rankn_views/observer.py", "inherited_decimal_physical_reader")
    cas_module = support.load("tests/rankn_views/owner_cas.py", "inherited_decimal_owner_cas")
    replay = module(REPLAY, "inherited_decimal_independent_wire_replay")
    originals, admission = definitions(MATRIX, ("corpus", "parse_checks"),
        dict(random=random, struct=struct, q=support, a=types.SimpleNamespace(s=support)))
    wrappers, wrapper_admission = definitions(WRAPPER, ("ReplayRun",), dict(types=types))
    parsed_checks = originals["parse_checks"]
    bound = bind(build_path, binary)
    paths = set(PINS) | set(support.PINS) | {str(Path(__file__).resolve().relative_to(ROOT))}
    source_files = retain(output, paths)
    save(output / "admission.json", dict(matrix=admission, replay_wrapper=wrapper_admission,
        dependencies=dict(q="unchanged pinned support.need assertion", a_s="unchanged pinned support.create"),
        scope="Entire original corpus/parse_checks subset only; no original44 fill gate or prior acceptance transfer"))
    save(output / "inputs.json", dict(build=bound, sources=source_files,
        binary=str(binary), build_report=str(build_path), expected=EXPECTED))
    cas = cas_module.Writer(output / "owner-cas")
    active = None
    try:
        active = support.Run(binary, output / "parse", cas, wire, observer)
        active.call([], label="initialize")
        result = parsed_checks(active)
        need(result == EXPECTED, "full original 13206/272/12 parser and control population")
        session = dict(active.finish(), name="parse")
        active = None
        reader = cas_module.Reader(output / "owner-cas")
        replayed = wrappers["ReplayRun"](replay, output / "parse", bound, reader, observer, session)
        replayed.call([], label="initialize")
        need(parsed_checks(replayed) == result, "every unchanged parser and control predicate replays")
        replayed.finish()
        cas_root = output / "owner-cas"
        need(reader.used_owners == {p.stem for p in (cas_root / "owners").glob("*.json")}
             and reader.used_blocks == {p.stem for p in (cas_root / "blocks").glob("*.gz")},
             "all original complete Owner manifests and blocks consumed")
        need(cas.report()["actual_observations"] == session["owner_observations"],
             "all actual physical observations accounted for")
        need(bind(build_path, binary) == bound, "complete selected ELF/source/build receipt unchanged")
        retain(output, paths, source_files)
        need("torch" not in sys.modules, "native gate and replay never import Torch")
        report = dict(schema="heptatorch.native-extensions.inherited-decimal.v1",
            status="PASS_ORIGINAL_DECIMAL_PARSER_CONTROL_SUBSET_AND_COMPLETE_PHYSICAL_REPLAY",
            parsed=result, session=session, owner_cas=cas.report(), build=bound,
            original_matrix_sha256=PINS[MATRIX], original_definitions_unchanged=["corpus", "parse_checks"],
            original44_fill_gate_executed=False, inherited_native_acceptance=False,
            complete_original_wire_and_owner_records_replayed=True,
            owner_manifests=len(reader.used_owners), owner_blocks=len(reader.used_blocks),
            source_files=source_files, native_executed=True, torch_imported=False,
            full_autograd=False, full_pytorch_rewrite_complete=False)
        save(output / "report.json", report)
        print(json.dumps(report, sort_keys=True))
    except BaseException:
        if active is not None:
            active.failure()
        save(output / "failure.json", dict(status="FAIL_INHERITED_DECIMAL_SUBSET",
            traceback=traceback.format_exc(), complete=False))
        raise


if __name__ == "__main__":
    main()
