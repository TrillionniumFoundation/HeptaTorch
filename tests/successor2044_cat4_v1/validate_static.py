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
    need(contract["schema"] == "heptatorch.successor2044.inherited-cat4-source.v1",
         "exact independent four-packet source contract")
    sources = {name: read(HERE / name, expected) for name, expected in contract["runtime_files"].items()}
    derived = json.loads(sources["derivation.json"])
    results = {}
    for name, row in derived["whole_module_derivations"].items():
        old = read(ROOT / row["parent_path"], row["before_pin"])
        new = sources[name]
        need(pin(new) == row["after_pin"], "complete final derived module pin")
        edits(old, new, row["edits"])
        unchanged = row.get("whole_unchanged_functions", [])
        for selected in unchanged:
            need(function(old, selected) == function(new, selected),
                 "entire unchanged source function: " + name + ":" + selected)
        results[name] = dict(whole_forward=True, whole_inverse=True, edits=len(row["edits"]),
                             whole_unchanged_functions=unchanged)
    for name in ("packet.py", "transport.py", "cases.json"):
        old = read(ROOT / ("tests/current_runtime_cat4/" + name),
                   contract["repository_inputs"]["tests/current_runtime_cat4/" + name])
        need(sources[name] == old, "entire fixed original packet, transport and case table unchanged")
    python_files = []
    for name, raw in sources.items():
        if name.endswith(".py"):
            ast.parse(raw, filename=str(HERE / name))
            compile(raw, str(HERE / name), "exec", dont_inherit=True, optimize=0)
            python_files.append(name)
    lineage_path = ROOT / "tests/successor2044_inherited_v1/lineage.py"
    lineage_raw = read(lineage_path, contract["repository_inputs"][lineage_path.relative_to(ROOT).as_posix()])
    spec = importlib.util.spec_from_file_location("successor2044_cat4_static_lineage", lineage_path)
    lineage = importlib.util.module_from_spec(spec)
    exec(compile(lineage_raw, str(lineage_path), "exec", dont_inherit=True, optimize=0), lineage.__dict__)
    candidate = read(ROOT / "tools/current_runtime/transpose_copy168_bool2044_v1/aggregate.hepta")
    relation, new_bodies = lineage.verify(candidate, lambda p, sha=None: read(p, {"sha256": sha} if sha else None))
    old_raw = read(ROOT / "tools/current_runtime/source/runtime.hepta")
    _, _, old_bodies = lineage.functions(old_raw)
    domain = json.loads(sources["source-domain.json"])
    names = ["cat", "stack", "concat_command", "concat_extent", "concat_dimension",
             "concat_shape", "tensor_join", "concat_target", "concat_part", "concat_copy",
             "back_concat", "concat_channels_last", "concat_layout", "incoming_describe_cat",
             "incoming_concat_part", "concat_forward_target", "concat_forward_part",
             "concat_forward_copy", "concat_forward_layout", "concat_forward"]
    need(domain["kernel_names"] == names
         and [row["name"] for row in domain["whole_unchanged_kernel_functions"]] == names
         and domain["before"] == lineage.BEFORE and domain["after"] == lineage.AFTER,
         "independent fixed full cat and stack source domain")
    for row in domain["whole_unchanged_kernel_functions"]:
        raw = row["text"].encode()
        need(raw == old_bodies[row["name"]] == new_bodies[row["name"]]
             and pin(raw) == {key: row[key] for key in ("bytes", "sha256", "git_blob_sha1")},
             "full original/current kernel equality")
    packet_spec = importlib.util.spec_from_file_location("successor2044_cat4_source_packets", HERE / "packet.py")
    packet = importlib.util.module_from_spec(packet_spec)
    exec(compile(sources["packet.py"], str(HERE / "packet.py"), "exec", dont_inherit=True, optimize=0),
         packet.__dict__)
    cases = json.loads(sources["cases.json"])
    need(cases["schema"] == "heptatorch.cat4.fixed-fixtures.v1"
         and len(cases["cases"]) == 4 and cases["packet_sha256"] == pin(sources["packet.py"])["sha256"]
         and cases["transport_sha256"] == pin(sources["transport.py"])["sha256"],
         "whole original four-case fixed inputs")
    packets = []
    for case in cases["cases"]:
        values = {}
        for suffix in ("input", "output"):
            expected = case[suffix]
            path = ROOT / "tests/fixtures" / (case["name"] + "." + suffix + ".hex")
            raw = read(path, {"bytes": expected["file_bytes"], "sha256": expected["file_sha256"]})
            need(stat.S_IMODE(path.stat().st_mode) == expected["mode"], "fixed fixture file mode")
            decoded = bytes.fromhex(raw.decode("ascii"))
            need(hashlib.sha256(decoded).hexdigest() == expected["decoded_sha256"],
                 "all original decoded fixture bytes")
            values[suffix] = decoded
        body, inverse, commands, ledger = packet.convert_request(values["input"])
        need(inverse["whole_original_packet_inverse_exact"] is True
             and not inverse["unpublished_composite_inputs"]
             and all(command[0] != 13 for command in commands)
             and packet.response(values["output"], 1)[0] == case["legacy_status"],
             "complete original packet conversion and fixed historical status")
        packets.append(dict(name=case["name"], commands=len(commands), mode=case["mode"],
                            original_request=pin(values["input"]), original_expected=pin(values["output"]),
                            converted_request=pin(body), complete_original_inverse=True))
    need(read(HERE / "source-contract.json") == contract_raw, "entire source contract unchanged")
    for name, raw in sources.items():
        need(read(HERE / name) == raw, "final complete local source bytes unchanged")
    result = dict(schema="heptatorch.successor2044.inherited-cat4-static.v1",
                  status="PASS_SOURCE_DERIVATIONS_AND_PACKET_INVERSES_ONLY", module_inverses=results,
                  unchanged_kernel_functions=names, Python_AST_and_compile_only=sorted(python_files),
                  source_relation=relation, original_packet_inverses=packets,
                  cases_not_executed=4, original35_not_executed=16365,
                  F64_view_not_executed=1124, native_executed=False, Torch_executed=False)
    output = args.output.absolute()
    need(not output.exists() and not output.is_symlink()
         and output.parent.resolve(strict=True) == output.parent, "new canonical static result")
    with output.open("xb") as stream:
        stream.write((json.dumps(result, sort_keys=True, indent=2) + "\n").encode())
    print(json.dumps(result, sort_keys=True))


if __name__ == "__main__":
    main()
