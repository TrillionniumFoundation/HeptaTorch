#!/usr/bin/env python3
"""Repair eight formal entry names; retain every complete block body."""
import argparse
import gzip
import hashlib
import json
import os
from pathlib import Path
import re
import stat
import sys
import traceback
import types

HERE = Path(__file__).resolve().parent
HEADER = b"hia-asm.v1 hepta.hia.program.v8 heptatorch_runtime\n"
INPUTS_SHA = "e1fc72a05c618faf8e94ff0f82f08144ccf155f3e487bcf66077d28a23867202"
PARENT = {"bytes":11582508,"sha256":"8c029f6c60b42868399a68e35f25742d3d593ad6635427e83d4c4cb6b65bb84f"}
SOURCE = {"bytes":11582524,"sha256":"bf03720529a4afca0dc18f7294f4b60e8335ec8c4c4ba3c87697a0dab3f262e8"}
BASIS = ("basis-call-checker.py", "basis-dense-parser.py", "basis-factory-source.py",
         "basis-source-checker.py", "basis-ssa-slot-checker.py", "basis-static-gates.py",
         "compiler-generator.py", "compiler-names.py", "stack-budget-adapt.py")
CHANGED = (
    "f64ad_geometry", "halfmmad2962_previous_tensor_row_release",
    "halfmmad2962_previous_dtype_original_graph_node_release",
    "halfscalar2975_previous_tensor_row_release",
    "halfscalar2975_previous_dtype_original_graph_node_release",
    "ranknmmad3128_gc_selected",
    "f64binaryad_previous_dtype_original_graph_node_release",
    "f64binaryad_previous_tensor_row_release",
)
FIELDS = ("st_dev", "st_ino", "st_mode", "st_nlink", "st_size", "st_mtime_ns", "st_ctime_ns")
NAME = rb"[A-Za-z_][A-Za-z0-9_]*"
HEAD = re.compile(rb"fn (" + NAME + rb")\(([^\n]*)\) -> \(([^\n]*)\) effects\(([^\n]*)\) entry\((" + NAME + rb")\)\n")


def need(value, message):
    if not value:
        raise ValueError("3485 complete entry-parameter repair: " + message)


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
        need(delegate is None or callable(delegate), "one optional original full physical reader")
        self.delegate = delegate
        self.records = {}

    def bind(self, path, expected=None):
        path = Path(path).absolute()
        need(path.resolve(strict=True) == path and not path.is_symlink(), "canonical physical input")
        before = identity(path)
        need(stat.S_ISREG(before["st_mode"]) and before["st_nlink"] == 1, "one independent regular input")
        with path.open("rb") as stream:
            opened = os.fstat(stream.fileno())
            need(all(getattr(opened, k) == v for k, v in before.items()), "opened the same input")
            raw = stream.read()
            need(all(getattr(os.fstat(stream.fileno()), k) == v for k, v in before.items()), "unchanged opened input")
        need(identity(path) == before and len(raw) == before["st_size"], "whole unchanged input bytes")
        if expected is not None:
            need(pin(raw)["sha256"] == expected, "complete expected input SHA256")
        if self.delegate is not None:
            need(self.delegate(path, expected) == raw and identity(path) == before,
                 "the original caller reads the same complete physical input")
        record = dict(pin(raw), physical=before)
        need(str(path) not in self.records or self.records[str(path)] == record,
             "repeated complete input identity")
        self.records[str(path)] = record
        return raw

    def recheck(self):
        for spelling, row in list(self.records.items()):
            need(pin(self.bind(Path(spelling), row["sha256"])) == {k:row[k] for k in ("bytes","sha256")},
                 "all full input postreads")


def source_paths():
    return [Path(__file__).resolve(), HERE / "inputs.json", *[HERE / name for name in BASIS]]


def fixed(bind=None):
    watch = Inputs(bind)
    watch.bind(Path(__file__).resolve())
    raw = watch.bind(HERE / "inputs.json", INPUTS_SHA)
    lock = json.loads(raw)
    need(lock["schema"] == "heptatorch.final3485.exact-eight-entry-parameter-repair.v1"
         and lock["parent"] == PARENT and lock["source"] == SOURCE
         and lock["functions"] == 3485 and lock["units"] == 30
         and lock["unchanged_functions"] == 3477
         and tuple(row["name"] for row in lock["changed_functions"]) == CHANGED
         and set(lock["basis"]) == set(BASIS)
         and lock["source_only"] is True and lock["native_executed"] is False
         and lock["Torch_executed"] is False and lock["numerical_qualification_transferred"] is False,
         "the complete fixed parent, successor, eight edits and all basis sources")
    for name in BASIS:
        body = watch.bind(HERE / name, lock["basis"][name]["sha256"])
        need(pin(body) == {k:lock["basis"][name][k] for k in ("bytes","sha256")}
             and git(body) == lock["basis"][name]["git_blob_sha1"],
             "entire original basis file: " + name)
    return lock, watch


def functions(raw):
    need(type(raw) is bytes and raw.startswith(HEADER), "complete original aggregate header")
    at, result = len(HEADER), {}
    for match in re.finditer(rb"^fn (" + NAME + rb")\([^\n]*\n.*?^end\n", raw, re.M | re.S):
        name = match[1].decode()
        need(match.start() == at and name not in result, "every top-level byte and unique function")
        result[name] = match[0]
        at = match.end()
    need(at == len(raw) and len(result) == 3485 and HEADER + b"".join(result.values()) == raw,
         "the complete ordered 3485-function source, without an omitted byte")
    return result


def parameters(raw):
    if not raw:
        return []
    values = [part.split(b":") for part in raw.split(b",")]
    need(all(len(row) == 2 and all(re.fullmatch(NAME, token) for token in row) for row in values),
         "complete typed parameter spelling")
    need(len(values) <= 16 and len({row[0] for row in values}) == len(values),
         "the unchanged sixteen-parameter limit and distinct names")
    return [(name.decode(), kind.decode()) for name, kind in values]


def entry_inventory(raw):
    result = []
    for name, body in functions(raw).items():
        line = body.splitlines(keepends=True)[0]
        head = HEAD.fullmatch(line)
        need(head is not None and head[1].decode() == name, "whole original function header: " + name)
        entries = re.findall(rb"^block " + re.escape(head[5]) + rb"\(([^\n]*)\)\n", body, re.M)
        need(len(entries) == 1, "exactly one declared entry block: " + name)
        declared, actual = parameters(head[2]), parameters(entries[0])
        result.append(dict(name=name, entry_block=head[5].decode(), header_parameters=declared,
                           entry_parameters=actual, returns=head[3].decode(), effects=head[4].decode(),
                           same_ordered_names_and_types=declared == actual))
    return result


def check_entry_parameters(raw):
    rows = entry_inventory(raw)
    rejected = [row for row in rows if not row["same_ordered_names_and_types"]]
    need(not rejected, "all signature slots must be the same ordered entry names and types: "
         + json.dumps(rejected, sort_keys=True))
    return dict(status="PASS_ALL3485_COMPLETE_ENTRY_PARAMETER_BINDINGS_ONLY",
                functions=len(rows), ordered_parameter_positions=sum(len(r["header_parameters"]) for r in rows),
                complete_functions=rows, native_compiler_executed=False)


def constraint_sources(watch):
    generator = watch.bind(HERE / "compiler-generator.py")
    names = watch.bind(HERE / "compiler-names.py")
    stack = watch.bind(HERE / "stack-budget-adapt.py")
    need(generator.count(b"if v != count or t != get(w, base + 48 + count * 8):") == 1
         and generator.count(b"if signature == 1:\n            if v != count:") == 1,
         "the original native parser requires signature and entry slot/type equality")
    need(names.count(b"index = get(w, 480)\n            if index >= 2048:") == 1
         and names.count(b"if same_identifier(s, w, base) == 1:\n            index = get(w, base + 16)") == 1,
         "the original exact-name table gives identical names identical ordered slots")
    need(stack.count(b"if node.name not in ('exports_finish', 'module_interface'):") == 1
         and b"assert before == after, node.name" in stack,
         "the stack adaptation explicitly retains other complete function ASTs")
    return dict(upstream_repository="TrillionniumFoundation/Hepta",
                upstream_commit="f33d8da316de8fdf27b504371f1a5310997ff548",
                stack_repository="TrillionniumFoundation/HeptaTorch",
                stack_commit="0eed51343a919fdf15775ef25a3b4135dfda0519",
                complete_sources={name:pin(watch.bind(HERE/name)) for name in
                                  ("compiler-generator.py","compiler-names.py","stack-budget-adapt.py")},
                contract="signature position equals entry name-table slot and entry type",
                original_native_compiler_sha256="b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f",
                compiler_rebuilt_or_executed_here=False)


def transform(parent, bind=None):
    lock, watch = fixed(bind)
    need(pin(parent) == PARENT, "the complete unchanged 8c029 parent")
    old = functions(parent)
    need(list(old) == lock["function_order"], "the complete original function order")
    previous_entries = entry_inventory(parent)
    need(tuple(row["name"] for row in previous_entries if not row["same_ordered_names_and_types"]) == CHANGED,
         "exactly the eight reviewed parent entry-binding refusals")
    current = dict(old)
    details = []
    for row in lock["changed_functions"]:
        name = row["name"]
        before, after = row["before_header"].encode(), row["after_header"].encode()
        original = old[name]
        need(pin(original) == row["before_function"] and original.startswith(before)
             and original.splitlines(keepends=True)[0] == before,
             "the complete fixed original function and exact first header")
        old_head, new_head = HEAD.fullmatch(before), HEAD.fullmatch(after)
        need(old_head is not None and new_head is not None
             and old_head[1] == new_head[1] == name.encode()
             and all(old_head[index] == new_head[index] for index in (3,4,5))
             and [kind for _,kind in parameters(old_head[2])] == [kind for _,kind in parameters(new_head[2])],
             "only formal names change; arity, position, types, returns, effects and entry stay exact")
        tail = original[len(before):]
        need(pin(tail) == row["unchanged_complete_block_body"]
             and re.findall(rb"^block " + re.escape(new_head[5]) + rb"\(([^\n]*)\)\n", tail, re.M) == [new_head[2]],
             "all original blocks remain exact and the new header uses the actual entry parameters")
        current[name] = after + tail
        need(pin(current[name]) == row["after_function"], "the complete new function identity")
        details.append(dict(row, all_block_bytes_unchanged=True, all_calls_and_instruction_bytes_unchanged=True))
    candidate = HEADER + b"".join(current.values())
    need(pin(candidate) == SOURCE and list(functions(candidate)) == list(old),
         "one complete new source identity and the unchanged order")
    unchanged = [name for name in old if name not in CHANGED]
    need(len(unchanged) == 3477 and all(old[name] == current[name] for name in unchanged),
         "all other 3477 complete functions are byte-for-byte equal")
    restored = dict(current)
    for row in lock["changed_functions"]:
        name = row["name"]
        restored[name] = row["before_header"].encode() + current[name][len(row["after_header"].encode()):]
    need(HEADER + b"".join(restored.values()) == parent, "the entire 8c029 inverse is exact")
    entries = check_entry_parameters(candidate)
    constraint = constraint_sources(watch)
    watch.recheck()
    return candidate, dict(status="PASS_EXACT_EIGHT_ENTRY_PARAMETER_SOURCE_TRANSFORM_ONLY",
        parent=PARENT, source=SOURCE, functions=3485, units=30, changed_functions=details,
        unchanged_complete_functions=3477, complete_function_order_unchanged=True,
        all_3485_block_bodies_unchanged=True, all_calls_instructions_returns_and_effects_unchanged=True,
        every_ordered_argument_type_and_arity_unchanged=True, entire_parent_inverse_exact=True,
        entry_parameter_gate=entries, original_native_parser_contract=constraint,
        original_static_gates_executed=False, compiler_executed=False, native_executed=False,
        Torch_executed=False, numerical_qualification_transferred=False,
        historical_uncompilable_parent_not_declared_native_equivalent=True)


def inverse(candidate, bind=None):
    lock, watch = fixed(bind)
    need(pin(candidate) == SOURCE, "the complete fixed repaired candidate")
    current = functions(candidate)
    need(list(current) == lock["function_order"], "the full candidate function order")
    check_entry_parameters(candidate)
    old = dict(current)
    for row in lock["changed_functions"]:
        name = row["name"]
        after = row["after_header"].encode()
        need(pin(current[name]) == row["after_function"] and current[name].startswith(after)
             and current[name].splitlines(keepends=True)[0] == after,
             "one entire repaired function and its exact header")
        tail = current[name][len(after):]
        need(pin(tail) == row["unchanged_complete_block_body"], "the complete unchanged block body")
        old[name] = row["before_header"].encode() + tail
        need(pin(old[name]) == row["before_function"], "one entire restored original function")
    parent = HEADER + b"".join(old.values())
    need(pin(parent) == PARENT, "the whole original parent bytes, without a substituted alias")
    watch.recheck()
    return parent, dict(status="PASS_COMPLETE8C029_SOURCE_INVERSE_ONLY",parent=PARENT,source=SOURCE,
        restored_functions=3485,changed_headers=8,unchanged_functions=3477,whole_byte_inverse_exact=True,
        compiler_executed=False,native_executed=False,Torch_executed=False,numerical_qualification_transferred=False)


def module(path, raw, name):
    value = types.ModuleType(name)
    value.__file__ = str(path)
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), value.__dict__)
    return value


def prove(parent, candidate, bind=None):
    need(__debug__ and not sys.flags.optimize and sys.implementation.name == "cpython"
         and sys.version_info[:2] == (3,12), "the original Python minor and all original assertions")
    lock, watch = fixed(bind)
    produced, proof = transform(parent, watch.bind)
    need(produced == candidate, "the actual full candidate equals the complete transform")
    restored, reverse = inverse(candidate, watch.bind)
    need(restored == parent, "independent whole inverse matches the same actual parent")
    path = HERE / "basis-static-gates.py"
    gates = module(path, watch.bind(path, lock["basis"][path.name]["sha256"]),
                   "unchanged_original3485_static_gate_wrapper")
    original = gates.prove(parent, candidate)
    need(original["functions"] == 3485 and original["all_function_SSA_checked"] is True
         and original["original_call_arity_and_DAG"] is True and original["original_highest_SSA_limit"] == 2047
         and original["native_block_parameter_limit"] == 16 and original["whole_source"] == SOURCE,
         "all complete original SSA, dense parser, call arity/DAG and SSA slot gates")
    watch.recheck()
    proof.update(status="PASS_ALL3485_ENTRY_PARAMETERS_AND_ORIGINAL_STATIC_GATES_ONLY",
                 complete_inverse=reverse, original_static_gates_executed=True, original_static_gates=original)
    return proof


def write(path, raw):
    need(not path.exists() and not path.is_symlink(), "new evidence file")
    with path.open("xb") as stream:
        stream.write(raw)
    path.chmod(0o644)
    need(path.read_bytes() == raw, "complete evidence readback")


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--parent", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
         and not sys.flags.optimize and __debug__, "isolated source-only CLI with active assertions")
    output = args.output.absolute()
    need(output.parent.resolve(strict=True) == output.parent and not output.exists() and not output.is_symlink(),
         "fresh physical output directory")
    output.mkdir()
    watch = Inputs()
    result = dict(status="FAIL_ENTRY_PARAMETER_SOURCE_REPAIR",compiler_executed=False,
                  native_executed=False,Torch_executed=False,numerical_qualification_transferred=False)
    failed = False
    try:
        for path in source_paths():
            watch.bind(path)
        parent = watch.bind(args.parent)
        need(pin(parent) == PARENT, "complete physical parent input")
        candidate, _ = transform(parent, watch.bind)
        result = prove(parent, candidate, watch.bind)
        write(output / "parent8c029.hepta", parent)
        write(output / "aggregate.hepta", candidate)
        for name, raw in (("parent8c029.hepta.gz",parent),("aggregate.hepta.gz",candidate)):
            packed = gzip.compress(raw, compresslevel=9, mtime=0)
            need(gzip.decompress(packed) == raw, "whole source compression inverse")
            write(output / name, packed)
        write(output / "entry-parameters.json", encoded(result["entry_parameter_gate"]))
        old, current = functions(parent), functions(candidate)
        provenance = {name:dict(parent=pin(old[name]),candidate=pin(current[name]),
                                header_changed=name in CHANGED,complete_block_body_unchanged=True)
                      for name in old}
        write(output / "function-provenance.json", encoded(provenance))
        watch.recheck()
        result.update(all_complete_inputs_unchanged=True,inputs=watch.records)
    except BaseException:
        failed = True
        result.update(status="FAIL_ENTRY_PARAMETER_SOURCE_REPAIR",error=traceback.format_exc(),inputs=watch.records)
    write(output / "report.json", encoded(result))
    print(json.dumps({k:result[k] for k in ("status","parent","source","functions","compiler_executed",
                     "native_executed","Torch_executed") if k in result}, sort_keys=True),flush=True)
    return int(failed)


if __name__ == "__main__":
    raise SystemExit(main())

