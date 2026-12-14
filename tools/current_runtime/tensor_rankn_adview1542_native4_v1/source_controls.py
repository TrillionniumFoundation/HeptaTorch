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
import adview_observer
import observer

UNCHANGED = {
    "native.py": "42b85bd4d24b4e48dd90dc43ba18ef21884dfc1f6da3576a585336b96d49f883",
    "observer.py": "59ef9fee5d6cede4f5a42c3bba69fd017d80c208f7037fdd6b4e4933dc244547",
    "wire/protocol.py": "7a30d7bca140e3a4cc9d63a3e6930b92d2ffd60ad4503895419d8a63e67c8bd9",
    "wire/owner_client.py": "dee3e4cb25ee1e5e06513e2f33478fbe274d9510ce2aaab9525815c72312946b",
    "arena.py": "9efe7ca7aa7a99db8fd4e3799866218a1aa60ea8a81b8f8c4afcec4bd275ad45",
    "leaf_observer.py": "ed57aad108ce4f7b42e96ec54788c6244b31f24ee4cadc99cf7d0028c67d387d",
}

SOURCE_CANDIDATE = {"path": "/home/qq/heptatorch-work/20261210-96be4b2d/tensor-rankn-adview1542-draft-v1/source-v1/aggregate.hepta",
    "bytes": 5062247, "sha256": "329fe04842794bd90747d20506154481533aacf67e4947f9c5953b7591a6a6e1", "mode": 420}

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
    parent = json.loads((root / "strict-leaf67-parent-manifest.json").read_bytes())
    need(len(parent["files"]) == 67, "all 67 original strict-leaf source/provenance/reference members")
    for name, row in parent["files"].items():
        raw = (root / row["retained_path"]).read_bytes()
        need(len(raw) == row["bytes"] and sha(raw) == row["sha256"],
             ("whole retained strict-leaf parent", name))
    history = json.loads((root / "adview-module-provenance.json").read_bytes())
    need(set(history["files"]) == {"cases.py", "qualify.py", "source_controls.py", "admit.py", "gate.py"},
         "complete five-module AD-view derivation population")
    for name, item in history["files"].items():
        old = (root / item["before_file"]).read_text()
        new = (root / name).read_text()
        need(sha(old.encode()) == item["before_sha256"] and sha(new.encode()) == item["after_sha256"],
             ("complete module endpoints", name))
        value = old
        for edit in item["edits"]:
            need(value.count(edit["before"]) == edit["count"], ("whole module forward exact count", name))
            value = value.replace(edit["before"], edit["after"], edit["count"])
        need(value == new, ("whole module forward identity", name))
        for edit in reversed(item["edits"]):
            need(value.count(edit["after"]) == edit["count"], ("whole module inverse exact count", name))
            value = value.replace(edit["after"], edit["before"], edit["count"])
        need(value == old, ("whole module inverse identity", name))
        old_functions, new_functions = functions(old), functions(new)
        equal = sorted(key for key in old_functions.keys() & new_functions.keys()
                       if old_functions[key] == new_functions[key])
        need(equal == item["unchanged_functions"], "complete unchanged function census")
    reader = json.loads((root / "leaf-observer-derivation.json").read_bytes())
    old_observer = (root / "observer.py").read_text()
    need(sha(old_observer.encode()) == reader["original_observer_sha256"] == UNCHANGED["observer.py"],
         "the full original noAD decoder is unchanged")
    original_tree = ast.parse(old_observer)
    cls = next(x for x in original_tree.body if isinstance(x, ast.ClassDef) and x.name == "Memory")
    method = next(x for x in cls.body if isinstance(x, ast.FunctionDef) and x.name == "tensor")
    body = "".join(old_observer.splitlines(True)[method.lineno-1:method.end_lineno])
    need(body == reader["original_body"], "full original noAD method source endpoint")
    value = body
    for edit in reader["edits"]:
        need(value.count(edit["before"]) == edit["count"], "original strict-leaf reader forward exact count")
        value = value.replace(edit["before"], edit["after"], edit["count"])
    need(value == reader["derived_body"] and
         (reader["prefix"] + value).encode() == (root / "leaf_observer.py").read_bytes(),
         "the complete unchanged strict-leaf reader remains generated from the original noAD body")
    for edit in reversed(reader["edits"]):
        need(value.count(edit["after"]) == edit["count"], "original strict-leaf reader inverse exact count")
        value = value.replace(edit["after"], edit["before"], edit["count"])
    need(value == body, "full original noAD reader body recovered")
    state = (root / "hia/rankn_leaf_state_valid.hepta").read_text()
    offsets = [int(x) for x in re.findall(r'off_\d+:u64 = const\(\) \{"value":(\d+)\}', state)]
    need(sha(state.encode()) == reader["source_leaf_state_sha256"] and offsets == reader["byte_offsets"],
         "all unchanged strict-leaf HIA state offsets")
    need(len(offsets) == len(set(offsets)) == 61 and
         tuple(x // 8 for x in offsets) == leaf_observer.LEAF_ZERO_WORDS,
         "all 61 original strict-leaf zero words remain unchanged")
    current = json.loads((root / "adview-observer-derivation.json").read_bytes())
    leaf = (root / "leaf_observer.py").read_text()
    need(sha(leaf.encode()) == current["original_module_pin"]["sha256"] == UNCHANGED["leaf_observer.py"],
         "whole parent strict-leaf decoder")
    tree = ast.parse(leaf)
    cls = next(x for x in tree.body if isinstance(x, ast.ClassDef) and x.name == "Memory")
    method = next(x for x in cls.body if isinstance(x, ast.FunctionDef) and x.name == "strict_leaf")
    body = "".join(leaf.splitlines(True)[method.lineno-1:method.end_lineno])
    need(body == current["original_body"], "whole actual strict-leaf method endpoint")
    value = body
    for edit in current["edits"]:
        need(value.count(edit["before"]) == edit["count"], "AD-layout reader forward exact count")
        value = value.replace(edit["before"], edit["after"], edit["count"])
    need(value == current["derived_body"] and
         (current["prefix"] + value + current["suffix"]).encode() == (root / "adview_observer.py").read_bytes(),
         "whole independent AD-view reader derived with explicit prefix and suffix")
    for edit in reversed(current["edits"]):
        need(value.count(edit["after"]) == edit["count"], "AD-layout reader inverse exact count")
        value = value.replace(edit["after"], edit["before"], edit["count"])
    need(value == body, "complete original strict-leaf reader recovered")
    zero_pattern = (
        r'  (\w+):u64 = const\(\) \{"value":(\d+)\}\n'
        r'  (\w+):u64 = int.add.wrap\((\w+),\1\)\n'
        r'  (\w+):u64 = call\((\w+),\3\) \{"function":"getw"\}\n'
        r'  \w+:u64 = bit.or\(\w+,\5\)')
    for name, pin, words, count in (
        ("rankn_adview_base_valid", current["base_guard_pin"], adview_observer.BASE_ZERO_WORDS, 55),
        ("rankn_adview_view_valid", current["view_guard_pin"], adview_observer.VIEW_ZERO_WORDS, 53)):
        text = (root / ("hia/" + name + ".hepta")).read_text()
        need(len(text.encode()) == pin["bytes"] and sha(text.encode()) == pin["sha256"],
             ("whole AD state guard", name))
        offsets = tuple(int(match[1]) for match in re.findall(zero_pattern, text))
        need(len(offsets) == len(set(offsets)) == count and all(x % 8 == 0 for x in offsets)
             and tuple(x // 8 for x in offsets) == words,
             ("complete consecutive-address/read/OR zero-word mapping", name))
    need(leaf_observer.Memory.tensor is observer.Memory.tensor and
         adview_observer.Memory.tensor is observer.Memory.tensor and
         adview_observer.Memory.strict_leaf is leaf_observer.Memory.strict_leaf,
         "the complete noAD and strict-leaf methods are inherited unchanged")
    return dict(complete_parent_members=67, complete_new_module_provenance=5,
        complete_gate_module_inverse=True, separate_AD_layout_full_body_inverse=True,
        original_noAD_method_unchanged=True, original_strict_leaf_method_unchanged=True,
        strict_leaf_zero_fields=61, AD_base_zero_fields=55, AD_view_zero_fields=53,
        actual_native_lifetime_credit=False)

def candidate_bodies(root, *, local_unbound):
    roles = json.loads((root / "hia-role-manifest.json").read_bytes())
    need(roles["candidate"]["sha256"] == admit.CANDIDATE["sha256"] and roles["whole_functions"] == 1542,
         "one exact current1542 candidate")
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
    raw = admit.whole_file(SOURCE_CANDIDATE, body=True)
    need(len(raw) == admit.CANDIDATE["bytes"] and sha(raw) == admit.CANDIDATE["sha256"],
         "complete own1542 source bytes without activating native admission")
    text = raw.decode()
    starts = list(re.finditer(r"(?m)^fn ([A-Za-z0-9_]+)\(", text))
    need(len(starts) == 1542 and len({x.group(1) for x in starts}) == 1542, "whole source function census")
    bodies = {m.group(1): text[m.start():text.index("\nend\n", m.start())+5] for m in starts}
    for name, row in roles["files"].items():
        need(bodies[name].encode() == (root / row["path"]).read_bytes(), "each role body belongs to the whole source")
    return dict(physical_candidate_bound=True, whole_candidate_sha256=sha(raw), named_bodies=len(roles["files"]),
                whole_functions=len(bodies), numeric_execution=False)

def run(root=HERE, *, local_unbound=False):
    root = Path(root)
    manifest_raw = (root / "static-source-manifest.json").read_bytes()
    manifest = json.loads(manifest_raw)
    originals = {}
    for name, row in manifest["files"].items():
        raw = (root / name).read_bytes()
        need(len(raw) == row["bytes"] and sha(raw) == row["sha256"], ("complete frozen source input", name))
        originals[name] = raw
        if name.endswith(".py"):
            ast.parse(textwrap.dedent(raw.decode()) if name.endswith("/Memory.tensor.py") else raw)
    for name, digest in UNCHANGED.items():
        need(sha((root / name).read_bytes()) == digest, ("unchanged whole support module", name))
    derivation = inverses(root)
    source = candidate_bodies(root, local_unbound=local_unbound)
    plan = cases.plan(root)
    need(plan == json.loads((root / "fixed-four-plan.json").read_bytes()), "whole four-case fixed plan")
    need(plan["snapshot_positions"] == 88 and plan["snapshot_fields"] == 1496 and
         plan["AD_view_snapshots"] == 18 and plan["unchanged_noAD_snapshots"] == 70,
         "complete original selected snapshot denominator")
    need(plan["indices"] == [36, 37, 38, 39] and plan["successful_fill_calls"] == plan["AD_view_grad_refusals"] == 2
         and plan["late_create_rollbacks"] == plan["committed_views"] == plan["children"] == 4
         and plan["tensors_created"] == plan["tensors_released"] == 20
         and plan["base_first_orders"] == plan["view_first_orders"] == plan["lazy_refreshes"] == 2
         and plan["planned_exchange_frames"] == 72,
         "complete finite view/reference/ownership/protocol plan")
    need("torch" not in sys.modules, "source controls have not imported Torch")
    need((root / "static-source-manifest.json").read_bytes() == manifest_raw,
         "whole manifest final reread")
    for name, raw in originals.items():
        need((root / name).read_bytes() == raw, ("whole source final byte reread", name))
    return dict(schema="adview1542-four-case-source-check-v1",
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
