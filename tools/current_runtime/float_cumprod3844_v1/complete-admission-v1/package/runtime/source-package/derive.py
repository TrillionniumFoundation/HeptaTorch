#!/usr/bin/env python3
"""Add a floating cumulative product without changing the integer kernel."""
import argparse
import hashlib
import json
import re
from pathlib import Path

PARENT = {"bytes": 12592828, "sha256": "215c7185138cf782728dc0a919b3ff32193a6bf105134c28cb40fe72998daca1"}
NAME = "u1524_rankn_i64_cumprod_tensor"
PREFIX = "publiccumprod3844_"

def need(value, message):
    if not value:
        raise ValueError(message)

def pin(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}

def functions(raw):
    matches = list(re.finditer(rb"^fn (\w+)\([^\n]*\n.*?^end\n", raw, re.M | re.S))
    found = {m[1].decode(): m[0] for m in matches}
    need(len(found) == len(matches) == raw.count(b"\nfn "), "complete unique functions")
    return found

def substitute(raw, before, after, edits):
    need(raw.count(before) == 1, "unique complete substitution: " + before[:100])
    result = raw.replace(before, after, 1)
    need(result.count(after) == 1 and result.replace(after, before, 1) == raw, "exact substitution inverse")
    edits.append({"before": before, "after": after})
    return result

def derived(parent):
    need(pin(parent) == PARENT, "fixed complete Saved3840 source")
    old = functions(parent)
    need(len(old) == 3840, "complete parent population")
    edits = {}
    dispatch_edits = []
    dispatch = old["u1524_rankn_i64_cumsum_tensor"].decode()
    for before, after in [
        ("fn u1524_rankn_i64_cumsum_tensor(", "fn " + NAME + "("),
        ('"function":"publiccumsum3595_float_tensor"', '"function":"' + PREFIX + 'float_tensor"'),
        ('"function":"publiccumsum3595_previous_tensor"', '"function":"' + PREFIX + 'previous_tensor"'),
    ]:
        dispatch = substitute(dispatch, before, after, dispatch_edits)
    edits[NAME] = {"basis": "u1524_rankn_i64_cumsum_tensor", "edits": dispatch_edits}
    added = {}
    for suffix, basis in [
        ("previous_tensor", NAME),
        ("float_tensor", "publiccumsum3595_float_tensor"),
        ("float_fill", "publiccumsum3595_float_fill"),
        ("float_lane", "publiccumsum3595_float_lane"),
    ]:
        name = PREFIX + suffix
        changes = []
        raw = substitute(old[basis].decode(), "fn " + basis + "(", "fn " + name + "(", changes)
        if suffix in ("float_tensor", "float_fill"):
            target = "float_fill" if suffix == "float_tensor" else "float_lane"
            raw = substitute(raw, '"function":"publiccumsum3595_' + target + '"',
                             '"function":"' + PREFIX + target + '"', changes)
        if suffix == "float_lane":
            raw = substitute(raw,
                '  zero:u64 = const() {"value":0}\n  jump loop(s,rank,shape,strides,source_data,available,target_data,count,first,extent,inner,zero,dtype)\n',
                '  identity:u64 = const() {"value":4607182418800017408}\n  jump loop(s,rank,shape,strides,source_data,available,target_data,count,first,extent,inner,identity,dtype)\n', changes)
            raw = substitute(raw,
                '  inclusive_sum:u64 = call(ac_acc,wide_word) {"function":"publiccumsum3595_add"}\n',
                '  left_priority:u64 = const() {"value":0}\n  inclusive_sum:u64 = call(ac_acc,wide_word,left_priority) {"function":"half_mul_f64"}\n', changes)
        added[name] = raw.encode()
        edits[name] = {"basis": basis, "edits": changes}
    need(not set(added) & set(old), "fresh four definitions")
    replacement = dispatch.encode()
    need(parent.count(old[NAME]) == 1, "one original integer entry")
    prefix = parent.replace(old[NAME], replacement, 1)
    suffix = b"".join(added.values())
    candidate = prefix + suffix
    current = functions(candidate)
    need(len(current) == 3844 and set(current) == set(old) | set(added), "exact candidate population")
    need(all(current[n] == b for n, b in old.items() if n != NAME), "all 3839 other original bodies unchanged")
    restored = candidate[:-len(suffix)].replace(replacement, old[NAME], 1)
    need(restored == parent, "entire original source inverse")
    for name, record in edits.items():
        reverse = current[name].decode()
        for change in reversed(record["edits"]):
            need(reverse.count(change["after"]) == 1, "unique complete derivation inverse")
            reverse = reverse.replace(change["after"], change["before"], 1)
        need(reverse.encode() == old[record["basis"]], "every whole basis body restored")
    return candidate, old, current, edits

def save(path, raw):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("xb") as stream:
        stream.write(raw)
    path.chmod(0o644)
    need(path.read_bytes() == raw, "complete output readback")

def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--parent", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    need(not args.output.exists(), "fresh output directory")
    original = args.parent.read_bytes()
    candidate, old, current, edits = derived(original)
    args.output.mkdir(parents=True)
    for name in edits:
        save(args.output / "functions" / (name + ".hepta"), current[name])
    for basis in sorted({row["basis"] for row in edits.values()}):
        save(args.output / "originals" / (basis + ".hepta"), old[basis])
    save(args.output / "aggregate.hepta", candidate)
    report = {"schema": "heptatorch.float-cumprod3844.source-derivation.v1",
              "status": "SOURCE_DERIVED_NOT_QUALIFIED", "parent": PARENT,
              "source": pin(candidate), "functions": 3844, "unchanged_functions": 3839,
              "old_integer_entry_preserved_as": PREFIX + "previous_tensor",
              "whole_parent_inverse": True, "whole_basis_inverses": True,
              "edits": edits, "native_executed": False, "Torch_executed": False,
              "autograd_supported": False, "numeric_qualification_granted": False}
    save(args.output / "preparation.json", (json.dumps(report, indent=2, sort_keys=True) + "\n").encode())
    need(args.parent.read_bytes() == original, "parent source unchanged")
    print(json.dumps({k: v for k, v in report.items() if k != "edits"}, sort_keys=True))

if __name__ == "__main__":
    main()
