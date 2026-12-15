#!/usr/bin/env python3
"""Check exact source derivations and parse Python; start no runtime or compiler."""
import argparse
import ast
import hashlib
import importlib.util
import json
from pathlib import Path
import stat
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def need(ok, rule):
    if not ok:
        raise AssertionError(rule)


def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest(),
                git_blob_sha1=hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest())


def read(path, expected=None):
    path = Path(path)
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1 and not path.is_symlink(),
         "ordinary single-link source")
    raw = path.read_bytes()
    after = path.lstat()
    identity = lambda s: (s.st_dev, s.st_ino, s.st_mode, s.st_size, s.st_mtime_ns, s.st_ctime_ns, s.st_nlink)
    need(identity(before) == identity(after) and len(raw) == before.st_size, "stable full source read")
    if expected is not None:
        actual = pin(raw)
        need(all(actual[k] == v for k, v in expected.items() if k in actual),
             "complete exact source identity: " + str(path))
    return raw


def function(raw, name):
    tree = ast.parse(raw)
    nodes = [n for n in tree.body if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)) and n.name == name]
    need(len(nodes) == 1, "one complete original function")
    node = nodes[0]
    need(not node.decorator_list, "original selected function has no decorators")
    return b"".join(raw.splitlines(keepends=True)[node.lineno - 1:node.end_lineno]).rstrip(b"\n") + b"\n"


def edits(before, after, rows):
    current = before.decode("utf-8")
    for row in rows:
        count = row.get("count", 1)
        need(current.count(row["before"]) == count, "whole original edit occurrence")
        current = current.replace(row["before"], row["after"])
    need(current.encode() == after, "complete forward derivation")
    for row in reversed(rows):
        count = row.get("count", 1)
        need(current.count(row["after"]) == count, "whole derived inverse occurrence")
        current = current.replace(row["after"], row["before"])
    need(current.encode() == before, "complete original byte inverse")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--expected-contract-sha256", required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,
         "isolated no-site source validation")
    contract_raw = read(HERE / "source-contract.json", {"sha256": args.expected_contract_sha256})
    contract = json.loads(contract_raw)
    sources = {}
    for name, expected in contract["runtime_files"].items():
        sources[name] = read(HERE / name, expected)
    derived = json.loads(sources["derivation.json"])
    results = {}
    for name, row in derived["whole_module_derivations"].items():
        old = read(ROOT / row["parent_path"], row["before_pin"])
        new = sources[name]
        need(pin(new) == row["after_pin"], "final derived module pin")
        edits(old, new, row["edits"])
        results[name] = dict(whole_forward=True, whole_inverse=True, edits=len(row["edits"]))
    old = read(ROOT / "tests/current_runtime_admission.py", derived["physical_reader"]["parent_pin"])
    reader = sources["admission270.py"]
    selected = derived["physical_reader"]["source_functions"]
    expected_reader = derived["physical_reader"]["header"].encode()
    expected_reader += b"\n\n".join(function(old, row["name"]) for row in selected)
    need(expected_reader == reader, "complete selected reader construction")
    for row in selected:
        need(function(old, row["name"]) == function(reader, row["name"])
             and pin(function(reader, row["name"])) == row["pin"],
             "all original numeric, EOF, transport and Owner predicates remain full-byte exact")
    need([n.name for n in ast.parse(reader).body if isinstance(n, ast.FunctionDef)]
         == [row["name"] for row in selected], "no undeclared physical-reader functions")
    python_files = []
    for name, raw in sources.items():
        if name.endswith(".py"):
            ast.parse(raw, filename=str(HERE / name))
            compile(raw, str(HERE / name), "exec", dont_inherit=True, optimize=0)
            python_files.append(name)
    spec = importlib.util.spec_from_file_location("successor2044_static_lineage", HERE / "lineage.py")
    lineage = importlib.util.module_from_spec(spec)
    exec(compile(sources["lineage.py"], str(HERE / "lineage.py"), "exec"), lineage.__dict__)
    candidate = read(ROOT / "tools/current_runtime/transpose_copy168_bool2044_v1/aggregate.hepta")
    relation, _ = lineage.verify(candidate, lambda p, sha=None: read(p, {"sha256": sha} if sha else None))
    final_contract = read(HERE / "source-contract.json", {"sha256": args.expected_contract_sha256})
    need(final_contract == contract_raw, "entire contract unchanged")
    for name, raw in sources.items():
        need(read(HERE / name) == raw, "final complete source bytes unchanged")
    result = dict(schema="heptatorch.successor2044.inherited-base270-static.v1",
                  status="PASS_SOURCE_DERIVATIONS_ONLY", module_inverses=results,
                  full_original_reader_functions=[row["name"] for row in selected],
                  Python_AST_and_compile_only=sorted(python_files), source_relation=relation,
                  cases_not_executed=270, original35_not_executed=16365,
                  F64_view_not_executed=1124, native_executed=False, Torch_executed=False)
    output = args.output.absolute()
    need(not output.exists() and not output.is_symlink()
         and output.parent.resolve(strict=True) == output.parent, "new canonical static result")
    with output.open("xb") as stream:
        stream.write((json.dumps(result, sort_keys=True, indent=2) + "\n").encode())
    print(json.dumps(result, sort_keys=True))


if __name__ == "__main__":
    main()
