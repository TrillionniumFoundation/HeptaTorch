#!/usr/bin/env python3
"""Compose both frozen float division families with two complete byte inverses."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import stat
import types

HERE = Path(__file__).resolve().parent
FUNCTION = re.compile(rb"^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\n[\s\S]*?^end\n", re.M)
PARENTS = {"f32": ("rankn_f32_division_v1", 1531), "f64": ("rankn_f64_division_v1", 1545)}


def need(ok, message):
    if not ok:
        raise ValueError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def read(path, digest=None):
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode), "regular complete source: " + str(path))
    raw = path.read_bytes()
    after = path.lstat()
    identity = lambda s: (s.st_dev, s.st_ino, s.st_size, s.st_mode, s.st_mtime_ns, s.st_ctime_ns)
    need(identity(before) == identity(after) and len(raw) == before.st_size, "stable complete source")
    need(digest is None or sha(raw) == digest, "fixed source: " + str(path))
    return raw


def functions(raw):
    matches = list(FUNCTION.finditer(raw))
    result = {m[1].decode("ascii"): m[0] for m in matches}
    need(len(matches) == len(result) == len(re.findall(rb"^fn ", raw, re.M)), "unique complete HIA functions")
    return result


def compose(parent_paths=None):
    contract_path = HERE / "parents.json"
    contracts_raw = read(contract_path)
    contracts = json.loads(contracts_raw)
    parents, reports = {}, {}
    inventory = {str(contract_path): {"sha256": sha(contracts_raw), "bytes": len(contracts_raw)}}
    for label, (directory, count) in PARENTS.items():
        pin = contracts[label]
        path = HERE.parent / directory / "compose.py"
        raw = read(path, pin["composer_sha256"])
        module = types.ModuleType("arithmetic_complete_parent_" + label)
        module.__file__ = str(path)
        exec(compile(raw, str(path), "exec"), module.__dict__)
        parent, report = module.compose((parent_paths or {}).get(label))
        need(sha(parent) == pin["source_sha256"] == report["source_sha256"]
             and report["functions"] == count and report["complete_parent_inverse"] is True,
             "entire fixed " + label + " parent and admission")
        parents[label], reports[label] = parent, report
        for group in (report["parent_inputs"], report["inputs"]):
            for filename, meta in group.items():
                need(filename not in inventory or inventory[filename] == meta, "same shared source identity")
                inventory[filename] = meta
        inventory[str(path)] = {"sha256": sha(raw), "bytes": len(raw)}
    old, secondary = functions(parents["f64"]), functions(parents["f32"])
    additions = reports["f32"]["added_functions"]
    need(len(additions) == 6 and not set(additions).intersection(old), "six new F32 division functions")
    common = set(old).intersection(secondary)
    need(len(common) == 1525 and all(old[n] == secondary[n] for n in common if n != "command"),
         "all 1524 shared non-dispatch bodies byte-identical")
    need(not any(b'{"value":167}' in body for name, body in old.items() if "command" in name), "unassigned opcode167")
    before_path, after_path = HERE / "before/command.hepta", HERE / "after/command.hepta"
    previous_path = HERE / "added/rankn_f32_division_previous_command.hepta"
    before, after, previous = read(before_path), read(after_path), read(previous_path)
    need(before == old["command"] and after == secondary["command"], "complete original dispatchers")
    need(previous == before.replace(b"fn command(", b"fn rankn_f32_division_previous_command(", 1),
         "F32 fallback preserves the complete F64 dispatcher")
    added = {name: previous if name == "rankn_f32_division_previous_command" else secondary[name] for name in additions}
    for path, raw in ((before_path, before), (after_path, after), (previous_path, previous)):
        inventory[str(path)] = {"sha256": sha(raw), "bytes": len(raw)}
    tail = b"".join(added[name] for name in additions)
    need(parents["f64"].count(before) == 1, "one exact replaced primary dispatcher")
    candidate = parents["f64"].replace(before, after, 1) + tail
    current = functions(candidate)
    need(len(current) == 1551 and set(current) == set(old) | set(additions), "complete1551 function union")
    need([name for name in old if old[name] != current[name]] == ["command"], "1544 original non-dispatch bodies unchanged")
    need(candidate[:-len(tail)].replace(after, before, 1) == parents["f64"], "complete inverse to F64 division1545")
    inverse = candidate
    primary_only = [name for name in old if name not in secondary]
    need(len(primary_only) == 20, "exact primary-only population")
    for name in primary_only:
        need(inverse.count(current[name]) == 1, "one projected complete function " + name)
        inverse = inverse.replace(current[name], b"", 1)
    inverse = inverse.replace(previous, secondary["rankn_f32_division_previous_command"], 1)
    need(inverse == parents["f32"], "complete inverse to F32 division1531")
    for filename, meta in inventory.items():
        need(len(read(Path(filename), meta["sha256"])) == meta["bytes"], "complete source inventory")
    return candidate, dict(schema="heptatorch.rankn-float-arithmetic.source-admission.v1",
        status="PASS_COMPLETE_TWO_PARENT_INVERSES", source_sha256=sha(candidate), source_bytes=len(candidate),
        functions=1551, parent_functions=1545, complete_parent_inverse=True, complete_secondary_parent_inverse=True,
        parent_source_sha256=sha(parents["f64"]), secondary_source_sha256=sha(parents["f32"]),
        changed_parent_functions=["command"], unchanged_parent_functions=1544, added_functions=additions,
        changed_secondary_functions=["rankn_f32_division_previous_command"], numerical_bodies_byte_identical=True,
        opcodes={"164": "f32 add/sub/mul", "165": "f64 add/sub/mul", "166": "f64 div", "167": "f32 div"},
        cpu_only=True, maximum_rank=64, gradients_supported=False, mixed_dtype_promotion=False,
        fresh_output_storage_and_version=True, native_executed=False, runtime_qualified=False,
        parent_runtime_qualification_inherited=False, default_runtime_changed=False,
        full_pytorch_rewrite_complete=False, inputs=inventory, parent_inputs={})


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--f32-parent", type=Path, help="Entire fixed binary1525 aggregate.")
    parser.add_argument("--f64-parent", type=Path, help="Entire fixed binary1539 aggregate.")
    args = parser.parse_args()
    need(__debug__, "assertions enabled")
    source, report = compose({"f32": args.f32_parent, "f64": args.f64_parent})
    args.output.mkdir(parents=True, exist_ok=False)
    (args.output / "aggregate.hepta").write_bytes(source)
    (args.output / "source-admission.json").write_text(json.dumps(report, sort_keys=True, indent=2) + "\n")
    print(json.dumps({k: v for k, v in report.items() if k not in ("inputs", "parent_inputs")}, sort_keys=True))


if __name__ == "__main__":
    main()
