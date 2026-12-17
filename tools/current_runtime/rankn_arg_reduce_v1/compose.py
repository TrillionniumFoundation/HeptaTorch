#!/usr/bin/env python3
"""Compose native rank-N argmin/argmax without changing inherited kernels."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import stat

HERE = Path(__file__).resolve().parent
PARENT = "dc258cc425df77e2a85122d61dd75effc034ec8f6b7ce1867ee2e7d8ec942f4d"
ALIAS = "rankn_arg_reduce_previous_command"
FUNCTION = re.compile(rb"^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\n[\s\S]*?^end\n", re.M)
WRAPPER = b'''fn command(r:readbuf,o:mutbuf,s:mutbuf,rec:u64,at:u64,floor:u64) -> (u64) effects(read,write,trap) entry(start)
block start(r:readbuf,o:mutbuf,s:mutbuf,rec:u64,at:u64,floor:u64)
  opcode:u64 = call(r,rec) {"function":"getr"}
  selected_opcode:u64 = const() {"value":60017}
  selected:bool = compare.eq(opcode,selected_opcode)
  branch selected reduction(r,o,s,rec,at,floor) previous(r,o,s,rec,at,floor)
block reduction(rr:readbuf,ro:mutbuf,rs:mutbuf,rrec:u64,rat:u64,rfloor:u64)
  result:u64 = call(rr,ro,rs,rrec,rat,rfloor) {"function":"rankn_arg_reduce_command"}
  ret(result)
block previous(pr:readbuf,po:mutbuf,ps:mutbuf,prec:u64,pat:u64,pfloor:u64)
  inherited:u64 = call(pr,po,ps,prec,pat,pfloor) {"function":"rankn_arg_reduce_previous_command"}
  ret(inherited)
end
'''


def need(condition, message):
    if not condition:
        raise ValueError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def read(path, expected=None):
    path = Path(path)
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode), "ordinary source file required: " + str(path))
    raw = path.read_bytes()
    after = path.lstat()
    fields = ("st_dev", "st_ino", "st_mode", "st_size", "st_mtime_ns", "st_ctime_ns")
    need(len(raw) == before.st_size and all(getattr(before, name) == getattr(after, name) for name in fields),
         "complete stable source file: " + str(path))
    need(expected is None or sha(raw) == expected, "complete source SHA-256: " + str(path))
    return raw


def functions(raw):
    matches = list(FUNCTION.finditer(raw))
    result = {row[1].decode("ascii"): row[0] for row in matches}
    need(len(result) == len(matches) == len(re.findall(rb"^fn ", raw, re.M)), "complete unique HIA functions")
    return result


def compose(parent_path, expected_parent_sha256=PARENT):
    need(isinstance(expected_parent_sha256, str) and re.fullmatch(r"[0-9a-f]{64}", expected_parent_sha256),
         "explicit complete parent SHA-256")
    parent = read(parent_path, expected_parent_sha256)
    before = functions(parent)
    lock_raw = read(HERE / "source-lock.json")
    lock = json.loads(lock_raw)
    pieces, inputs = [], {}
    for relative, expected in lock["kernels"].items():
        need(Path(relative).name == relative and relative.endswith(".hepta"), "local kernel filename")
        raw = read(HERE / "added" / relative, expected)
        pieces.append(raw)
        inputs[str(HERE / "added" / relative)] = dict(bytes=len(raw), sha256=sha(raw))
    kernels = b"".join(pieces)
    additions = functions(kernels)
    need(all(name.startswith("rankn_arg_reduce_") for name in additions), "isolated new function namespace")
    need(not set(additions) & set(before) and ALIAS not in before, "new extension symbols")
    need(b'"value":60017' not in parent, "unused extension opcode")
    for name, expected in lock["dependencies"].items():
        need(name in before and sha(before[name]) == expected, "unchanged inherited dependency: " + name)
    previous = before["command"].replace(b"fn command(", ("fn " + ALIAS + "(").encode(), 1)
    tail = previous + kernels
    source = parent.replace(before["command"], WRAPPER, 1) + tail
    after = functions(source)
    need(set(after) == set(before) | set(additions) | {ALIAS}, "complete inherited and new population")
    changed = [name for name in before if before[name] != after[name]]
    need(changed == ["command"], "only the outer command dispatcher changes")
    inverse = source[:-len(tail)].replace(WRAPPER, before["command"], 1)
    need(inverse == parent, "complete byte inverse to supplied parent")
    callees = set(re.findall(rb'"function":"([A-Za-z_][A-Za-z0-9_]*)"', kernels))
    need(callees.issubset({name.encode() for name in after}), "all native callees resolve")
    need(read(parent_path) == parent and read(HERE / "source-lock.json") == lock_raw, "parent and lock unchanged")
    for filename, expected in inputs.items():
        read(filename, expected["sha256"])
    for path in (Path(parent_path).resolve(), HERE / "source-lock.json", Path(__file__).resolve()):
        raw = read(path)
        inputs[str(path)] = dict(bytes=len(raw), sha256=sha(raw))
    report = dict(schema="heptatorch.rankn-arg-reduce.source-admission.v1", status="PASS_COMPLETE_SOURCE_INVERSE",
        parent_source_sha256=sha(parent), source_sha256=sha(source), source_bytes=len(source),
        parent_functions=len(before), functions=len(after), added_functions=[ALIAS, *additions],
        changed_parent_functions=changed, unchanged_parent_functions=len(before) - 1,
        complete_parent_inverse=True, previous_dispatcher_body_inverse=True,
        opcode=60017, actions={"1": "argmin", "2": "argmax"}, modes={"0": "flattened", "1": "dimension"},
        input_dtypes=[0, 2, 4, 5, 6], output_dtype=2, maximum_rank=64,
        inherited_owner_autograd_bodies_unchanged=True, inputs=inputs,
        native_executed=False, torch_executed=False, default_runtime_changed=False,
        full_pytorch_rewrite_complete=False)
    return source, report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--parent", type=Path, required=True)
    parser.add_argument("--expected-parent-sha256", default=PARENT)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    need(__debug__, "assertions enabled")
    source, report = compose(args.parent.resolve(strict=True), args.expected_parent_sha256)
    args.output.mkdir(parents=True, exist_ok=False)
    (args.output / "aggregate.hepta").write_bytes(source)
    (args.output / "source-admission.json").write_text(json.dumps(report, sort_keys=True, indent=2) + "\n")
    print(json.dumps({key: value for key, value in report.items() if key != "inputs"}, sort_keys=True))


if __name__ == "__main__":
    main()
