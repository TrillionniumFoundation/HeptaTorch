#!/usr/bin/env python3
"""Bound source/record checks only; this module never constructs a Tensor or native Session."""
import argparse
import ast
import difflib
import hashlib
import json
import re
import sys
import textwrap
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import admit
import cases
import leaf_observer
import observer

UNCHANGED = {
    "native.py": "42b85bd4d24b4e48dd90dc43ba18ef21884dfc1f6da3576a585336b96d49f883",
    "observer.py": "59ef9fee5d6cede4f5a42c3bba69fd017d80c208f7037fdd6b4e4933dc244547",
    "wire/protocol.py": "7a30d7bca140e3a4cc9d63a3e6930b92d2ffd60ad4503895419d8a63e67c8bd9",
    "wire/owner_client.py": "dee3e4cb25ee1e5e06513e2f33478fbe274d9510ce2aaab9525815c72312946b",
    "arena.py": "9efe7ca7aa7a99db8fd4e3799866218a1aa60ea8a81b8f8c4afcec4bd275ad45",
}

def need(ok, message):
    if not ok:
        raise AssertionError(message)

def sha(raw):
    return hashlib.sha256(raw).hexdigest()

def functions(text):
    parsed = ast.parse(text)
    lines = text.splitlines(True)
    return {item.name: "".join(lines[item.lineno-1:item.end_lineno])
            for item in parsed.body if isinstance(item, ast.FunctionDef)}

def inverses(root):
    history = json.loads((root / "module-provenance.json").read_bytes())
    need(set(history["files"]) == {"cases.py", "qualify.py", "source_controls.py", "admit.py"},
         "complete four-module provenance population")
    for name, item in history["files"].items():
        before = (root / item["before_file"]).read_text()
        after = (root / name).read_text()
        need(sha(before.encode()) == item["before_sha256"] and
             sha(after.encode()) == item["after_sha256"], "complete predecessor and new module endpoints")
        delta = item["whole_ndiff"].splitlines(True)
        need("".join(difflib.restore(delta, 1)) == before and
             "".join(difflib.restore(delta, 2)) == after,
             "whole new-module provenance is reversible without inheriting old numerical credit")
    old = (root / "history/gate.py").read_text()
    new = (root / "gate.py").read_text()
    record = json.loads((root / "gate-derivation.json").read_bytes())
    need(sha(old.encode()) == record["old_sha256"] and sha(new.encode()) == record["new_sha256"],
         "full gate before and after endpoints")
    need("".join(difflib.restore(record["whole_ndiff"].splitlines(True), 1)) == old and
         "".join(difflib.restore(record["whole_ndiff"].splitlines(True), 2)) == new,
         "both complete gate module inverses")
    old_functions, new_functions = functions(old), functions(new)
    for row in record["helper_functions"]:
        before, after = row["original_full_function"], row["derived_full_function"]
        need(before == old_functions[row["name"]] and after == new_functions[row["name"]],
             "whole helper endpoints belong to their complete modules")
        value = before
        for edit in row["edits"]:
            need(value.count(edit["before"]) == edit["count"], "forward helper exact count")
            value = value.replace(edit["before"], edit["after"], edit["count"])
        need(value == after, "whole helper forward derivation")
        for edit in reversed(row["edits"]):
            need(value.count(edit["after"]) == edit["count"], "inverse helper exact count")
            value = value.replace(edit["after"], edit["before"], edit["count"])
        need(value == before, "whole helper inverse derivation")
    reader = json.loads((root / "leaf-observer-derivation.json").read_bytes())
    old_observer = (root / "observer.py").read_text()
    need(sha(old_observer.encode()) == reader["original_observer_sha256"] == UNCHANGED["observer.py"],
         "the full original noAD decoder is unchanged")
    original_tree = ast.parse(old_observer)
    cls = next(x for x in original_tree.body if isinstance(x, ast.ClassDef) and x.name == "Memory")
    method = next(x for x in cls.body if isinstance(x, ast.FunctionDef) and x.name == "tensor")
    body = "".join(old_observer.splitlines(True)[method.lineno-1:method.end_lineno])
    need(body == reader["original_body"], "full original method source endpoint")
    value = body
    for edit in reader["edits"]:
        need(value.count(edit["before"]) == edit["count"], "reader forward exact count")
        value = value.replace(edit["before"], edit["after"], edit["count"])
    need(value == reader["derived_body"] and
         (reader["prefix"] + value).encode() == (root / "leaf_observer.py").read_bytes(),
         "the complete separate reader is generated from the full old body")
    for edit in reversed(reader["edits"]):
        need(value.count(edit["after"]) == edit["count"], "reader inverse exact count")
        value = value.replace(edit["after"], edit["before"], edit["count"])
    need(value == body, "full original reader body recovered")
    state = (root / "hia/rankn_leaf_state_valid.hepta").read_text()
    offsets = [int(x) for x in re.findall(r'off_\d+:u64 = const\(\) \{"value":(\d+)\}', state)]
    need(sha(state.encode()) == reader["source_leaf_state_sha256"] and offsets == reader["byte_offsets"],
         "all frozen strict-leaf HIA state offsets")
    need(len(offsets) == len(set(offsets)) == 61 and
         tuple(x // 8 for x in offsets) == leaf_observer.LEAF_ZERO_WORDS,
         "all 61 byte offsets map to exact independent reader words")
    need(leaf_observer.Memory.tensor is observer.Memory.tensor,
         "the old strict noAD reader is inherited without any change")
    return dict(complete_gate_module_inverse=True, separate_reader_full_body_inverse=True,
        complete_new_module_provenance=4,
        unchanged_pure_helpers=4, capture_dispatch_edits=2, separate_reader_edits=3,
        strict_leaf_zero_fields=61, original_noAD_method_unchanged=True)

def candidate_bodies(root, *, local_unbound):
    roles = json.loads((root / "hia-role-manifest.json").read_bytes())
    need(roles["candidate"]["sha256"] == admit.CANDIDATE["sha256"] and roles["whole_functions"] == 1524,
         "one exact current1524 candidate")
    for name, row in roles["files"].items():
        raw = (root / row["path"]).read_bytes()
        need(len(raw) == row["bytes"] and sha(raw) == row["sha256"], ("full named HIA role body", name))
        calls = sorted(set(re.findall(r'"function"\s*:\s*"([^"]+)"', raw.decode())))
        need(calls == row["calls"] and raw.startswith(("fn " + name + "(").encode()),
             "all direct calls and exact named body")
    if local_unbound:
        need(admit.ACTUAL["candidate_source"] is None and not admit.ADMISSION_BOUND,
             "the inactive local check does not acquire source or execution credit")
        return dict(physical_candidate_bound=False, named_bodies=len(roles["files"]), numeric_execution=False)
    need(admit.ACTUAL["candidate_source"] is not None, "SOURCE needs the actual candidate identity first")
    raw = admit.whole_file(admit.ACTUAL["candidate_source"], body=True)
    need(len(raw) == admit.CANDIDATE["bytes"] and sha(raw) == admit.CANDIDATE["sha256"],
         "complete own1524 source bytes")
    text = raw.decode()
    starts = list(re.finditer(r"(?m)^fn ([A-Za-z0-9_]+)\(", text))
    need(len(starts) == 1524 and len({x.group(1) for x in starts}) == 1524, "whole source function census")
    bodies = {m.group(1): text[m.start():text.index("\nend\n", m.start())+5] for m in starts}
    for name, row in roles["files"].items():
        need(bodies[name].encode() == (root / row["path"]).read_bytes(), "each role body belongs to the whole source")
    return dict(physical_candidate_bound=True, whole_candidate_sha256=sha(raw), named_bodies=len(roles["files"]),
                whole_functions=len(bodies), numeric_execution=False)

def run(root=HERE, *, local_unbound=False):
    root = Path(root)
    manifest = json.loads((root / "static-source-manifest.json").read_bytes())
    for name, row in manifest["files"].items():
        raw = (root / name).read_bytes()
        need(len(raw) == row["bytes"] and sha(raw) == row["sha256"], ("complete frozen source input", name))
        if name.endswith(".py"):
            ast.parse(textwrap.dedent(raw.decode()) if name.endswith("/Memory.tensor.py") else raw)
    for name, digest in UNCHANGED.items():
        need(sha((root / name).read_bytes()) == digest, ("unchanged whole support module", name))
    derivation = inverses(root)
    source = candidate_bodies(root, local_unbound=local_unbound)
    plan = cases.plan(root)
    need(plan == json.loads((root / "fixed-four-plan.json").read_bytes()), "whole four-case fixed plan")
    need(plan["snapshot_positions"] == 88 and plan["snapshot_fields"] == 1496 and
         plan["strict_leaf_snapshots"] == 18 and plan["unchanged_noAD_snapshots"] == 70,
         "complete original selected snapshot denominator")
    need("torch" not in sys.modules, "source controls have not imported Torch")
    return dict(schema="strict-leaf1524-four-case-source-check-v1",
        status="LOCAL_STATIC_PASS_UNBOUND" if local_unbound else "SOURCE_ONLY_PASS",
        complete_files=len(manifest["files"]), unchanged_support_modules=len(UNCHANGED),
        derivation=derivation, candidate=source, planned=plan,
        HIA_executed=False, native_executed=False, Torch_executed=False,
        actual_numerical_cases=0, actual_native_snapshots=0,
        runtime_admission_bound=admit.ADMISSION_BOUND)

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--local-unbound", action="store_true")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    report = run(local_unbound=args.local_unbound)
    raw = (json.dumps(report, indent=2, sort_keys=True, allow_nan=False) + "\n").encode()
    with args.output.open("xb") as stream:
        stream.write(raw)
    print(raw.decode(), end="")

if __name__ == "__main__":
    main()
