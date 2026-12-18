"""Remove the public 60029 mutable-alias call through exact path inlining."""
import argparse
import gzip
import hashlib
import json
import os
from pathlib import Path
import stat
import sys
import traceback
import types

HERE = Path(__file__).resolve().parent
PARENT = dict(bytes=11582524, sha256="bf03720529a4afca0dc18f7294f4b60e8335ec8c4c4ba3c87697a0dab3f262e8")
SOURCE = dict(bytes=11598882, sha256="e48c4e1a0b19e42a98ac541ee863c3770221a0101f3f802d7306eddc5113a24d")
INPUTS_SHA = "8eaffae8166cbbaca18f325faf59893d3fa6fc2888987557c3e31afc04d27c87"
FIELDS = ("st_dev", "st_ino", "st_mode", "st_nlink", "st_size", "st_mtime_ns", "st_ctime_ns")
ENTRY_FILES = ("source.py", "inputs.json", "basis-call-checker.py", "basis-dense-parser.py",
               "basis-factory-source.py", "basis-source-checker.py", "basis-ssa-slot-checker.py",
               "basis-static-gates.py", "compiler-generator.py", "compiler-names.py", "stack-budget-adapt.py")
HELPERS = ("f64factory60029_typed_command", "f64factory60029_scalar_typed_command", "f64factory60029_command")
BASIS = tuple("basis-entry/" + name for name in ENTRY_FILES) + tuple("basis-source/" + name + ".hepta" for name in ("command", *HELPERS, "getr")) + ("specialize.py", "command.hepta")


def need(ok, message):
    if not ok: raise ValueError("3485 exact public factory borrow repair: " + message)


def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def encoded(value):
    return (json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + "\n").encode()


def git(raw):
    return hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest()


def identity(path):
    value = path.lstat()
    return {name: getattr(value, name) for name in FIELDS}


class Inputs:
    def __init__(self, delegate=None):
        need(delegate is None or callable(delegate), "one optional original physical reader")
        self.delegate, self.records = delegate, {}

    def bind(self, path, expected=None):
        path = Path(path).absolute()
        need(path.resolve(strict=True) == path and not path.is_symlink(), "canonical physical input")
        before = identity(path)
        need(stat.S_ISREG(before["st_mode"]) and before["st_nlink"] == 1, "one independent regular input")
        with path.open("rb") as stream:
            need(all(getattr(os.fstat(stream.fileno()), k) == v for k, v in before.items()), "same opened input")
            raw = stream.read()
            need(all(getattr(os.fstat(stream.fileno()), k) == v for k, v in before.items()), "unchanged opened input")
        need(identity(path) == before and len(raw) == before["st_size"], "whole unchanged input bytes")
        if expected is not None: need(pin(raw)["sha256"] == expected, "complete expected SHA256")
        if self.delegate is not None:
            need(self.delegate(path, expected) == raw and identity(path) == before, "original caller reads the same complete physical input")
        record = dict(pin(raw), physical=before)
        need(str(path) not in self.records or self.records[str(path)] == record, "repeated complete input identity")
        self.records[str(path)] = record
        return raw

    def recheck(self):
        for spelling, row in list(self.records.items()):
            need(pin(self.bind(Path(spelling), row["sha256"])) == {k: row[k] for k in ("bytes", "sha256")}, "all full input postreads")


def source_paths():
    return [Path(__file__).resolve(), HERE / "inputs.json", *[HERE / name for name in BASIS]]


def fixed(bind=None):
    watch = Inputs(bind)
    watch.bind(Path(__file__).resolve())
    lock = json.loads(watch.bind(HERE / "inputs.json", INPUTS_SHA))
    need(lock["schema"] == "heptatorch.final3485.public60029-noalias.v1"
         and lock["parent"] == PARENT and lock["source"] == SOURCE
         and lock["functions"] == 3485 and lock["changed_functions"] == ["command"]
         and lock["unchanged_functions"] == 3484 and set(lock["basis"]) == set(BASIS)
         and lock["native_executed"] is False and lock["numerical_qualification_transferred"] is False,
         "complete fixed parent, successor, one edit and all original basis files")
    for name in BASIS:
        raw = watch.bind(HERE / name, lock["basis"][name]["sha256"])
        need(pin(raw) == {k: lock["basis"][name][k] for k in ("bytes", "sha256")}
             and git(raw) == lock["basis"][name]["git_blob_sha1"], "entire original basis bytes and Git identity: " + name)
    return lock, watch


def module(path, raw, name):
    value = types.ModuleType(name)
    value.__file__ = str(path)
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), value.__dict__)
    return value


def modules(watch):
    entry_path, specialize_path = HERE / "basis-entry/source.py", HERE / "specialize.py"
    return (module(entry_path, watch.bind(entry_path), "fixed_bf_entry_source"),
            module(specialize_path, watch.bind(specialize_path), "fixed60029_path_specializer"))


def transform(parent, bind=None):
    lock, watch = fixed(bind)
    need(pin(parent) == PARENT, "the entire original rejected BF parent")
    entry, specialize = modules(watch)
    old = entry.functions(parent)
    for name in ("command", *HELPERS, "getr"):
        need(old[name] == watch.bind(HERE / "basis-source" / (name + ".hepta")), "complete original function for the source relation: " + name)
    command, relation = specialize.derive(old["command"], {name: old[name] for name in HELPERS}, old["getr"])
    need(command == watch.bind(HERE / "command.hepta"), "the complete independently fixed inlined body")
    current = dict(old)
    current["command"] = command
    candidate = entry.HEADER + b"".join(current.values())
    need(pin(candidate) == SOURCE and list(entry.functions(candidate)) == list(old), "entire successor and unchanged function order")
    need(sum(old[name] == current[name] for name in old) == 3484
         and all(old[name] == current[name] for name in old if name != "command"), "all other 3484 complete functions are unchanged")
    current["command"] = old["command"]
    need(entry.HEADER + b"".join(current.values()) == parent, "every byte of the original BF inverse")
    watch.recheck()
    return candidate, dict(status="PASS_PUBLIC60029_NOALIAS_COMPLETE_SOURCE_TRANSFORM_ONLY", parent=PARENT, source=SOURCE,
        functions=3485, changed_functions=["command"], unchanged_complete_functions=3484,
        complete_function_order_unchanged=True, complete_BF_inverse_exact=True,
        source_relation=relation, old_three_helpers_unchanged=True, old_dispatcher_unchanged=True,
        source_only=True, compiler_executed=False, native_executed=False, Torch_executed=False,
        numerical_qualification_transferred=False, historical_rejected_parent_not_declared_native_equivalent=True)


def inverse(candidate, bind=None):
    _, watch = fixed(bind)
    need(pin(candidate) == SOURCE, "the entire fixed new candidate")
    entry, _ = modules(watch)
    current = entry.functions(candidate)
    need(current["command"] == watch.bind(HERE / "command.hepta"), "the entire fixed alias-free command")
    current["command"] = watch.bind(HERE / "basis-source/command.hepta")
    parent = entry.HEADER + b"".join(current.values())
    need(pin(parent) == PARENT, "all original BF bytes without an alias substitution")
    watch.recheck()
    return parent, dict(status="PASS_COMPLETE_BF_SOURCE_INVERSE_ONLY", parent=PARENT, source=SOURCE,
        restored_functions=3485, changed_functions=["command"], unchanged_complete_functions=3484,
        whole_byte_inverse_exact=True, compiler_executed=False, native_executed=False,
        Torch_executed=False, numerical_qualification_transferred=False)


def prove(parent, candidate, bind=None):
    need(__debug__ and not sys.flags.optimize and sys.implementation.name == "cpython"
         and sys.version_info[:3] == (3, 12, 16), "asserted exact CPython 3.12.16")
    _, watch = fixed(bind)
    produced, report = transform(parent, watch.bind)
    need(produced == candidate, "the actual candidate is the full declared transform")
    restored, reverse = inverse(candidate, watch.bind)
    need(restored == parent, "independent complete inverse")
    entry, _ = modules(watch)
    older, header_reverse = entry.inverse(parent, watch.bind)
    need(pin(older) == entry.PARENT, "the unchanged original eight-header inverse reaches the full 8c029 source")
    entries = entry.check_entry_parameters(candidate)
    gate_path = HERE / "basis-entry/basis-static-gates.py"
    gates = module(gate_path, watch.bind(gate_path), "unchanged_original3485_static_gates")
    original = gates.prove(parent, candidate)
    need(original["functions"] == 3485 and original["all_function_SSA_checked"] is True
         and original["original_call_arity_and_DAG"] is True and original["original_highest_SSA_limit"] == 2047
         and original["native_block_parameter_limit"] == 16 and original["whole_source"] == SOURCE,
         "all original complete SSA, dense-parser, call-arity/DAG and slot limits")
    watch.recheck()
    report.update(status="PASS_PUBLIC60029_NOALIAS_SOURCE_RELATION_AND_ORIGINAL_STATIC_GATES_ONLY",
        original_static_gates_executed=True, original_static_gates=original,
        entry_parameter_gate=entries, complete_inverse=reverse, previous_header_inverse=header_reverse)
    return report


def write(path, raw):
    need(not path.exists() and not path.is_symlink(), "new evidence file")
    with path.open("xb") as stream: stream.write(raw)
    path.chmod(0o644)
    need(path.read_bytes() == raw, "complete output readback")


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--parent", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
         and not sys.flags.optimize and __debug__, "isolated source-only CLI with active assertions")
    output = args.output.absolute()
    need(output.parent.resolve(strict=True) == output.parent and not output.exists() and not output.is_symlink(), "fresh physical output directory")
    output.mkdir()
    watch, failed = Inputs(), False
    result = dict(status="FAIL_PUBLIC60029_NOALIAS_SOURCE", compiler_executed=False, native_executed=False,
                  Torch_executed=False, numerical_qualification_transferred=False)
    try:
        for path in source_paths(): watch.bind(path)
        parent = watch.bind(args.parent, PARENT["sha256"])
        need(pin(parent) == PARENT, "complete physical parent input")
        candidate, _ = transform(parent, watch.bind)
        result = prove(parent, candidate, watch.bind)
        write(output / "parent-bf.hepta", parent)
        write(output / "aggregate.hepta", candidate)
        for name, raw in (("parent-bf.hepta.gz", parent), ("aggregate.hepta.gz", candidate)):
            packed = gzip.compress(raw, compresslevel=9, mtime=0)
            need(gzip.decompress(packed) == raw, "whole source compression inverse")
            write(output / name, packed)
        write(output / "source-relation.json", encoded(result["source_relation"]))
        write(output / "entry-parameters.json", encoded(result["entry_parameter_gate"]))
        entry, _ = modules(watch)
        old, current = entry.functions(parent), entry.functions(candidate)
        provenance = {name: dict(parent=pin(old[name]), candidate=pin(current[name]),
                                complete_body_unchanged=old[name] == current[name]) for name in old}
        write(output / "function-provenance.json", encoded(provenance))
        watch.recheck()
        result.update(all_complete_inputs_unchanged=True, inputs=watch.records)
    except BaseException:
        failed = True
        result.update(status="FAIL_PUBLIC60029_NOALIAS_SOURCE", error=traceback.format_exc(), inputs=watch.records)
    write(output / "report.json", encoded(result))
    print(json.dumps({key: result[key] for key in ("status", "parent", "source", "functions", "compiler_executed", "native_executed", "Torch_executed") if key in result}, sort_keys=True), flush=True)
    return int(failed)


if __name__ == "__main__":
    raise SystemExit(main())
