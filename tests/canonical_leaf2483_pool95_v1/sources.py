#!/usr/bin/env python3
"""Independently check whole pool95 source derivations and retained workflow."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import sys
import types

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
BASELINE = ROOT / "tests/canonical_leaf2483_original95_v1"
BASELINE_GUARD_SHA = "8c4e7329c4a492c3348348babbf6382d4d965299a42614c4d5e4b660c3190db4"
ORIGINAL_WORKFLOW = ".github/workflows/hia-canonical-leaf2483-original95.yml"
CURRENT_WORKFLOW = ".github/workflows/hia-canonical-leaf2483-pool95.yml"
ORIGINAL_WORKFLOW_SHA = "d1b9c690055038e371d0bd27d9c61d2400a9bcaebb8cce3abb23b6bdb91fa2ce"
NEW_STEP = "Admit the complete current pool profile and repeat every original source control"


def need(value, message):
    if not value:
        raise ValueError("complete current pool95 sources: " + message)


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def encoded(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()


def whole(original, current, proof):
    need(identity(original) == proof["original"] and identity(current) == proof["derived"],
         "whole old/current source identities")
    need(original.isascii() and current.isascii(), "ASCII source offsets equal UTF8 byte offsets")
    value = original
    for edit in proof["edits"]:
        before, after = edit["before"].encode(), edit["after"].encode()
        positions = [match.start() for match in re.finditer(re.escape(before), value)]
        need(before and after and before != after and len(positions) == edit["count"]
             and positions == edit["positions_before"] and identity(value) == edit["input"],
             "complete ordered forward edit")
        value = value.replace(before, after)
        need(identity(value) == edit["output"]
             and [match.start() for match in re.finditer(re.escape(after), value)] == edit["positions_after"],
             "complete forward result and output positions")
    need(value == current, "all complete forward bytes")
    global_reverse, position_reverse = current, current
    for edit in reversed(proof["edits"]):
        before, after = edit["before"].encode(), edit["after"].encode()
        need(global_reverse.count(after) == edit["count"], "all global inverse anchors")
        global_reverse = global_reverse.replace(after, before)
        need(identity(position_reverse) == edit["output"], "position inverse starts at complete expected output")
        for position in reversed(edit["positions_after"]):
            need(position_reverse[position:position + len(after)] == after, "exact inverse position")
            position_reverse = position_reverse[:position] + before + position_reverse[position + len(after):]
        need(identity(position_reverse) == edit["input"], "whole position inverse result")
    need(global_reverse == position_reverse == original, "all original bytes recovered by both independent inverses")
    return dict(original=identity(original), current=identity(current), edits=len(proof["edits"]),
        positions=sum(edit["count"] for edit in proof["edits"]),
        complete_forward=True, complete_global_inverse=True, complete_position_inverse=True)


def steps(raw):
    text = raw.decode()
    found = list(re.finditer(r"^      - name: ([^\n]+)\n", text, re.MULTILINE))
    need(found and len({match.group(1) for match in found}) == len(found), "unique complete workflow steps")
    return [(match.group(1), text[match.start():found[index + 1].start() if index + 1 < len(found) else len(text)])
            for index, match in enumerate(found)]


def workflow(old, new):
    before, after = steps(old), steps(new)
    need(len(before) == 22 and len(after) == 23, "all22 original steps plus one explicit profile-control step")
    selected = {name: body for name, body in after}
    need(set(selected) == {name for name, _ in before} | {NEW_STEP}, "complete original step-name census")
    changes = {
        "Execute every remaining original numeric boundary and allocation child and replay all95":
            [("tests/canonical_leaf2483_original95_v1/launch.py", "tests/canonical_leaf2483_pool95_v1/launch.py")],
        "Recheck the complete95 worker all original populations and every actual evidence byte":
            [("tests/canonical_leaf2483_original95_v1/verify.py", "tests/canonical_leaf2483_pool95_v1/verify.py")],
        "Preserve complete original inputs actual streams all physical records and partial failures":
            [("--include workspace/" + ORIGINAL_WORKFLOW,
              "--include workspace/" + ORIGINAL_WORKFLOW + " --include workspace/" + CURRENT_WORKFLOW)],
    }
    records = []
    for name, body in before:
        expected = body
        for old_value, new_value in changes.get(name, []):
            need(expected.count(old_value) == 1, "one permitted complete original step substitution")
            expected = expected.replace(old_value, new_value, 1)
        need(selected[name] == expected, "entire original step body retained except its declared path: " + name)
        records.append(dict(name=name, original=identity(body.encode()), current=identity(expected.encode()),
                            unchanged=(body == expected)))
    order = [name for name, _ in after if name != NEW_STEP]
    need(order == [name for name, _ in before], "all original steps keep the same order")
    new_position = [name for name, _ in after].index(NEW_STEP)
    need(after[new_position + 1][0] == "Check out the pinned HIA compiler source",
         "new profile controls precede all expensive current cold builds")
    text = new.decode()
    need("    timeout-minutes: 360\n" in text and "  cancel-in-progress: false\n" in text,
         "unchanged original job deadline and cancellation policy")
    return records


def check():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,
         "unoptimized isolated complete source reader")
    files = {}
    def read(relative, expected=None):
        path = ROOT / relative
        need(path.is_file() and not path.is_symlink(), "ordinary complete source " + relative)
        raw = path.read_bytes()
        pin = identity(raw)
        need(expected is None or pin == expected, "exact complete source " + relative)
        files[relative] = pin
        if path.suffix == ".py":
            compile(raw, str(path), "exec", dont_inherit=True, optimize=0)
        return raw
    original_guard = read("tests/canonical_leaf2483_original95_v1/sources.py")
    need(identity(original_guard)["sha256"] == BASELINE_GUARD_SHA, "complete fixed original receiving guard")
    module = types.ModuleType("pool95_unchanged_baseline_sources")
    module.__file__ = str(BASELINE / "sources.py")
    exec(compile(original_guard, module.__file__, "exec", dont_inherit=True, optimize=0), module.__dict__)
    baseline = module.check()
    need(baseline["status"] == "PASS_COMPLETE_CANONICAL2483_ORIGINAL95_RECEIVING_SOURCES_ONLY",
         "all unchanged historical source/control/workflow predicates executed")
    ledger = json.loads(read("tests/canonical_leaf2483_pool95_v1/source-edits.json"))
    need(ledger["schema"] == "heptatorch.canonical2483.pool95.whole-source-edits.v1"
         and len(ledger["files"]) == 4 and ledger["native_allocator_changed"] is False,
         "four complete receiving derivatives only")
    results = []
    for proof in ledger["files"]:
        original, current = read(proof["original_path"], proof["original"]), read(proof["path"], proof["derived"])
        results.append(dict(path=proof["path"], **whole(original, current, proof)))
    need({Path(row["path"]).name for row in results} == {"qualify.py", "launch.py", "check.py", "verify.py"},
         "all four current complete receiver entry points")
    for path, pin in ledger["support"].items():
        read(path, pin)
    workflow_proof = json.loads(read("tests/canonical_leaf2483_pool95_v1/workflow-edits.json"))
    old = read(ORIGINAL_WORKFLOW)
    need(identity(old)["sha256"] == ORIGINAL_WORKFLOW_SHA, "entire original22-step workflow remains unchanged")
    new = read(CURRENT_WORKFLOW)
    workflow_inverse = whole(old, new, workflow_proof)
    retained = workflow(old, new)
    source_step = dict(steps(new))[NEW_STEP]
    for relative, pin in ledger["workflow_pins"].items():
        need(source_step.count(pin["sha256"] + " " + relative) == 1,
             "complete new dependency pinned in actual source-control step")
        read(relative, pin)
    need(source_step.count(identity(read("tests/canonical_leaf2483_pool95_v1/source-edits.json"))["sha256"]
                           + " tests/canonical_leaf2483_pool95_v1/source-edits.json") == 1,
         "complete source ledger independently pinned by actual workflow")
    need("python3.12 -I -S -B tests/canonical_leaf2483_pool95_v1/sources.py"
         in source_step and "python3.12 -I -S -B tests/canonical_leaf2483_pool95_v1/check.py"
         in source_step, "both current complete source and profile controls execute")
    for relative, pin in list(files.items()):
        need(identity((ROOT / relative).read_bytes()) == pin, "every complete input unchanged after source checks")
    return dict(schema="heptatorch.canonical2483.pool95.source-admission.v1",
        status="PASS_COMPLETE_CURRENT_POOL95_RECEIVING_SOURCES_ONLY",
        baseline_source_admission=identity(encoded(baseline)), complete_source_inverses=results,
        complete_workflow_inverse=workflow_inverse, original_steps=retained,
        exact_original_steps_unchanged=sum(row["unchanged"] for row in retained),
        original_steps_preserved=22, extra_profile_control_steps=1,
        native_allocator_changed=False, original_numeric_resource_recipes_changed=False,
        legacy_entry_Owner_changed=False, current_pool_predicate_explicitly_changed=True,
        native_executed=False, numerical_qualification_granted=False,
        historical_failure_reclassified=False, all_inputs_unchanged=True, files=files)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    result = check()
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("xb") as stream:
        stream.write(encoded(result))
    print(json.dumps({key: result[key] for key in ("status", "original_steps_preserved",
          "exact_original_steps_unchanged", "extra_profile_control_steps", "native_executed")}), flush=True)


if __name__ == "__main__":
    main()
