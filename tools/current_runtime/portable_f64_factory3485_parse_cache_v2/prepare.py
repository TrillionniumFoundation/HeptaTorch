"""Explicit v1-to-v2 parser deriver preserving logical filenames and source lines."""
import argparse
import ast
import hashlib
import json
import os
import stat
import sys
import types
from pathlib import Path

HERE = Path(__file__).resolve().parent
V1_REF = "c3f8e02edb42011cece848fe7ec13383060cf8fe"
V1_LOCK = "dbe0a4659695f0bf2ddd3788cd47fb3addd1594c25dce8f50d9bfa99d93db63a"
V1_DERIVER = dict(bytes=6498, sha256="4cfb4d3f46047067b3e637d0e470d2694ff1e91ec1d789f21e02a0acaa1c257c")
CORE_FILES = {"cache.py", "derive.py", "source.py", "controls.py", "README.md",
              "basis/join3470.py", "basis/guard_relations.py", "inputs.json"}
FILES = {"prepare.py", "trace_controls.py", "README.md"} | {
    prefix + "/" + name for prefix in ("basis-v1", "core") for name in CORE_FILES}
FIELDS = ("st_dev", "st_ino", "st_mode", "st_size", "st_nlink", "st_mtime_ns", "st_ctime_ns")
REPLACEMENTS = [
    (b"        b\"    matches = _explicit_full_bytes_parse_cache.matches(\\n\"\n        b\"        \\\"join3470.functions:40e7b532da0be47b7bf9cb9c6f675b6e7e82c3cde37a69a389e02341701539b3\\\", raw,\\n\"\n        b\"        lambda: ((match[0], match[1]) for match in FUNCTION.finditer(raw)))\\n\"),", b"        b\"    matches = _explicit_full_bytes_parse_cache.matches(\\\"join3470.functions:40e7b532da0be47b7bf9cb9c6f675b6e7e82c3cde37a69a389e02341701539b3\\\", raw, lambda: ((match[0], match[1]) for match in FUNCTION.finditer(raw)))\\n\"),"),
    (b"        b\"    rows=_explicit_full_bytes_parse_cache.matches(\\n\"\n        b\"        \\\"guard_relations.funcs:e8c6a97435f1e6734dff346c0256850081eca34c87a9957b22d4baccf5ab73bf\\\", raw,\\n\"\n        b\"        lambda: ((m[0], m[1]) for m in re.finditer(rb'^fn ([A-Za-z_][A-Za-z0-9_]*)\\\\([^\\\\n]*\\\\n.*?^end\\\\n',raw,re.M|re.S)))\\n\"),", b"        b\"    rows=_explicit_full_bytes_parse_cache.matches(\\\"guard_relations.funcs:e8c6a97435f1e6734dff346c0256850081eca34c87a9957b22d4baccf5ab73bf\\\", raw, lambda: ((m[0], m[1]) for m in re.finditer(rb'^fn ([A-Za-z_][A-Za-z0-9_]*)\\\\([^\\\\n]*\\\\n.*?^end\\\\n',raw,re.M|re.S)))\\n\"),"),
    (b"    filename = str(logical_path) + \":explicit-pure-match-cache-v1\"\n", b"    filename = str(logical_path)\n"),
]

def need(value, message):
    if not value:
        raise AssertionError("parser filename/line derivation: " + message)

def pin(raw):
    need(type(raw) is bytes, "complete immutable source or evidence")
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())

def identity(path):
    need(path.is_absolute() and path.resolve(strict=True) == path, "canonical ordinary file path")
    row = path.lstat()
    need(stat.S_ISREG(row.st_mode) and row.st_nlink == 1, "independent regular file")
    return {name: getattr(row, name) for name in FIELDS}

def read(path, expected=None):
    before = identity(path)
    need(stat.S_IMODE(before["st_mode"]) == 0o644, "exact source/evidence mode")
    with path.open("rb") as stream:
        need({name: getattr(os.fstat(stream.fileno()), name) for name in FIELDS} == before,
             "opened complete input identity")
        raw = stream.read()
        need({name: getattr(os.fstat(stream.fileno()), name) for name in FIELDS} == before,
             "opened input remained stable")
    need(identity(path) == before and len(raw) == before["st_size"], "complete stable file read")
    if expected is not None:
        need(pin(raw) == {name: expected[name] for name in ("bytes", "sha256")}, "whole fixed file")
    return raw, dict(path=str(path), **pin(raw), mode=0o644, physical_identity=before)

def parse(raw):
    def pairs(rows):
        result = {}
        for key, value in rows:
            need(key not in result, "unique JSON key")
            result[key] = value
        return result
    def constant(value):
        raise AssertionError("nonfinite JSON value: " + value)
    return json.loads(raw, object_pairs_hook=pairs, parse_constant=constant)

def save(path, value):
    raw = value if type(value) is bytes else (json.dumps(value, sort_keys=True, indent=2,
                                                        allow_nan=False) + "\n").encode()
    need(not path.exists() and not path.is_symlink(), "fresh output")
    with path.open("xb") as stream:
        stream.write(raw)
    path.chmod(0o644)
    observed, row = read(path, pin(raw))
    need(observed == raw, "complete output bytes read back")
    return row

def load(raw, path, name):
    module = types.ModuleType(name)
    module.__file__ = str(path)
    sys.modules[name] = module
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), module.__dict__)
    return module

def bootstrap(expected):
    raw, first = read(HERE / "inputs.json")
    need(pin(raw)["sha256"] == expected, "caller-fixed full package lock")
    lock = parse(raw)
    need(lock["schema"] == "heptatorch.noalias3485.pure-parser-cache-lines-inputs.v2"
         and set(lock["files"]) == FILES, "complete v2 source-only package population")
    payload, rows = {}, {"inputs.json": first}
    for name, want in lock["files"].items():
        need(want["mode"] == "100644", "original fixed Git mode")
        payload[name], rows[name] = read(HERE / name, want)
    need(pin(payload["basis-v1/inputs.json"])["sha256"] == V1_LOCK, "entire frozen v1 lock")
    old = parse(payload["basis-v1/inputs.json"])
    need(set(old["files"]) == CORE_FILES - {"inputs.json"}, "entire frozen v1 population")
    for name, want in old["files"].items():
        need(pin(payload["basis-v1/" + name]) == {k: want[k] for k in ("bytes", "sha256")},
             "complete frozen v1 original: " + name)
    for name in CORE_FILES - {"derive.py", "inputs.json"}:
        need(payload["core/" + name] == payload["basis-v1/" + name],
             "cache, controls, bootstrap and fixed original parser bytes remain unchanged: " + name)
    current = parse(payload["core/inputs.json"])
    rebuilt = parse(payload["basis-v1/inputs.json"])
    rebuilt["files"]["derive.py"].update(pin(payload["core/derive.py"]))
    need(current == rebuilt, "inner lock only propagates full derived-producer identity")
    return payload, rows

def functions(raw):
    lines = raw.splitlines(keepends=True)
    nodes = [node for node in ast.parse(raw).body if isinstance(node, ast.FunctionDef)]
    need(len(nodes) == len({node.name for node in nodes}), "unique complete top-level functions")
    return {node.name: b"".join(lines[node.lineno - 1:node.end_lineno]) for node in nodes}

def derive_v2(raw):
    need(pin(raw) == V1_DERIVER, "whole fixed v1 source producer")
    current, edits = raw, []
    for before, after in REPLACEMENTS:
        need(current.count(before) == 1, "unique complete v1 producer span")
        offset = current.index(before)
        current = current[:offset] + after + current[offset + len(before):]
        edits.append(dict(offset=offset, before=before.decode(), after=after.decode()))
    restored = current
    for row in reversed(edits):
        offset, before, after = row["offset"], row["before"].encode(), row["after"].encode()
        need(restored[offset:offset + len(after)] == after, "entire current reverse span")
        restored = restored[:offset] + before + restored[offset + len(after):]
    need(restored == raw, "whole original v1 source producer inverse")
    old, new = functions(raw), functions(current)
    need(list(old) == list(new), "same whole producer function order")
    changed = [name for name in old if old[name] != new[name]]
    need(changed == ["load_derived"], "only loader filename function body changes")
    compile(current, "explicit-parser-line-preserving-deriver-v2", "exec", dont_inherit=True, optimize=0)
    return current, dict(
        schema="heptatorch.noalias3485.pure-parser-cache-lines-producer-inverse.v2",
        status="PASS_EXPLICIT_THREE_SPAN_PRODUCER_INVERSE_ONLY",
        original_commit=V1_REF, original=pin(raw), candidate=pin(current), edits=edits,
        complete_original_inverse=pin(restored), changed_complete_functions=changed,
        unchanged_complete_functions={name: pin(body) for name, body in old.items()
                                      if name != "load_derived"},
        module_level_changes="two complete target collection-expression byte literals",
        loader_change="compile filename is the caller's original absolute logical path",
        caller_original_file_reads_implemented_here=False, caller_reads_must_remain_unchanged=True,
        derived_source_execution_must_be_reported_explicitly=True,
        full_reader_executed=False, native_executed=False, Torch_executed=False)

def inverse_v2(candidate, original):
    expected, proof = derive_v2(original)
    need(type(candidate) is bytes and candidate == expected, "entire exact v2 producer candidate")
    restored = candidate
    for row in reversed(proof["edits"]):
        n, before, after = row["offset"], row["before"].encode(), row["after"].encode()
        need(restored[n:n + len(after)] == after, "complete producer inverse current span")
        restored = restored[:n] + before + restored[n + len(after):]
    need(restored == original, "whole frozen v1 producer restored")
    return restored, proof

def line_contract(original, candidate):
    need(type(original) is bytes and type(candidate) is bytes, "whole parser sources")
    need(original.count(b"\n") == candidate.count(b"\n"), "complete parser physical line count")
    def locations(raw):
        return [(node.name, node.lineno, node.end_lineno) for node in ast.parse(raw).body
                if isinstance(node, ast.FunctionDef)]
    old, new = locations(original), locations(candidate)
    need(old == new, "all original function first and last physical lines")
    return dict(original_newlines=original.count(b"\n"), candidate_newlines=candidate.count(b"\n"),
                complete_function_locations=[dict(name=name, first_line=start, last_line=end)
                                             for name, start, end in old],
                all_original_function_locations_equal=True)

def module_contract(original_module, derived_module, original_source, logical_path):
    expected = str(logical_path)
    need(original_module.__file__ == derived_module.__file__ == expected, "original logical module path")
    rows = {}
    for name in functions(original_source):
        old, new = getattr(original_module, name), getattr(derived_module, name)
        need(old.__code__.co_filename == new.__code__.co_filename == expected,
             "original full filename: " + name)
        need(old.__code__.co_firstlineno == new.__code__.co_firstlineno,
             "original callable first line: " + name)
        rows[name] = dict(filename=expected, first_line=old.__code__.co_firstlineno)
    return rows

def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--expected-inputs-sha256", required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
         and sys.implementation.name == "cpython" and sys.version_info[:3] == (3, 12, 16),
         "exact isolated CPython 3.12.16 with active assertions")
    payload, before = bootstrap(args.expected_inputs_sha256)
    need(args.output.is_absolute() and args.output.parent.resolve(strict=True) == args.output.parent
         and not args.output.exists() and not args.output.is_symlink()
         and not args.output.is_relative_to(HERE), "fresh source output outside package")
    candidate, producer = derive_v2(payload["basis-v1/derive.py"])
    need(candidate == payload["core/derive.py"], "complete actual v2 producer bytes")
    need(inverse_v2(candidate, payload["basis-v1/derive.py"])[0] == payload["basis-v1/derive.py"],
         "actual complete producer inverse")
    D = load(candidate, HERE / "core/derive.py", "_explicit_lines_v2_deriver")
    args.output.mkdir(mode=0o755)
    outputs = {"derive.py": save(args.output / "derive.py", candidate)}
    parsers = {}
    for role, basis in D.BASES.items():
        raw = payload["core/basis/" + basis["filename"]]
        derived, proof = D.derive(raw, role)
        need(D.inverse(derived, raw, role)[0] == raw, "whole original parser inverse")
        need(D.EDITS[role][0].count(b"\n") == D.EDITS[role][1].count(b"\n") == 1,
             "each collection expression remains exactly one physical line")
        parsers[role] = dict(source_inverse=proof, lines=line_contract(raw, derived))
        outputs[basis["filename"]] = save(args.output / basis["filename"], derived)
    _, after = bootstrap(args.expected_inputs_sha256)
    need(before == after, "all complete package bytes and physical identities unchanged")
    save(args.output / "producer-inverse.json", producer)
    report = dict(schema="heptatorch.noalias3485.pure-parser-cache-lines-source.v2",
                  status="PASS_EXPLICIT_LINE_AND_FILENAME_SOURCE_PREPARATION_ONLY",
                  inputs_before=before, inputs_after=after, producer=producer,
                  parsers=parsers, outputs=outputs, full_reader_executed=False,
                  native_executed=False, Torch_executed=False, performance_qualified=False)
    save(args.output / "report.json", report)
    print(json.dumps(dict(status=report["status"], source_deriver=pin(candidate)), sort_keys=True))
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
