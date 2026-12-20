"""Derive two strict rank-N public dispatch replacements from the pinned basis."""
from pathlib import Path
import argparse
import hashlib
import json
import os
import re
import sys


BASELINE = "c5f1ce5c1cc325f8e6731d042d0ee6644759f0655be3d7f04730aa6476b3ab72"


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def write(path, raw):
    if not isinstance(raw, bytes):
        raw = (json.dumps(raw, indent=2, sort_keys=True) + "\n").encode()
    with path.open("xb") as stream:
        stream.write(raw)


def main():
    if not (__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode):
        raise RuntimeError("use checked Python -I -S -B")
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--runtime", type=Path, required=True)
    parser.add_argument("--predecessor", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    raw = args.runtime.read_bytes()
    assert sha(raw) == BASELINE
    output = args.output.resolve()
    output.mkdir(parents=True, exist_ok=True)
    definitions = {}
    for name in ("backward_command", "scanad3845_previous_gradient_get_public"):
        matches = re.findall(rb"^fn " + name.encode() + rb"\(.*?\nend\n", raw, re.M | re.S)
        assert len(matches) == 1
        definitions[name] = matches[0]

    backward_before = definitions["backward_command"]
    target = b"  branch a6 seed(select_s,select_node,select_seedhandle,select_retain) previous(select_s,select_handle,select_seedhandle,select_retain)\n"
    replacement = b'''  branch a6 seed(select_s,select_node,select_seedhandle,select_retain) leaf_rank(select_s,select_handle,select_seedhandle,select_retain,select_node)
block leaf_rank(rank_s:mutbuf,rank_handle:u64,rank_seedhandle:u64,rank_retain:u64,rank_node:u64)
  leaf_pointer:u64 = call(rank_s,rank_node) {"function":"dptr"}
  leaf_dimensions:u64 = call(rank_s,leaf_pointer) {"function":"getw"}
  leaf_four:u64 = const() {"value":4}
  leaf_high:bool = compare.gt(leaf_dimensions,leaf_four)
  branch leaf_high leaf_select(rank_s,rank_handle,rank_seedhandle,rank_retain,rank_node) previous(rank_s,rank_handle,rank_seedhandle,rank_retain)
block leaf_select(leaf_s:mutbuf,leaf_handle:u64,leaf_seedhandle:u64,leaf_retain:u64,leaf_node:u64)
  leaf_valid:u64 = call(leaf_s,leaf_node) {"function":"scanad3845_leaf"}
  leaf_one:u64 = const() {"value":1}
  leaf_accepted:bool = compare.eq(leaf_valid,leaf_one)
  branch leaf_accepted seed(leaf_s,leaf_node,leaf_seedhandle,leaf_retain) previous(leaf_s,leaf_handle,leaf_seedhandle,leaf_retain)
'''
    assert backward_before.count(target) == 1
    backward_after = backward_before.replace(target, replacement, 1)

    gradient_before = definitions["scanad3845_previous_gradient_get_public"]
    target = b"  branch v10 get(leaf_s,leaf_node) previous(leaf_s,leaf_handle)\n"
    replacement = b'''  branch v10 get(leaf_s,leaf_node) plain(leaf_s,leaf_handle,leaf_node)
block plain(plain_s:mutbuf,plain_handle:u64,plain_node:u64)
  plain_valid:u64 = call(plain_s,plain_node) {"function":"scanad3845_input"}
  plain_one:u64 = const() {"value":1}
  plain_accepted:bool = compare.eq(plain_valid,plain_one)
  branch plain_accepted untracked(plain_s,plain_handle,plain_node) previous(plain_s,plain_handle)
block untracked(untracked_s:mutbuf,untracked_handle:u64,untracked_node:u64)
  plain_pointer:u64 = call(untracked_s,untracked_node) {"function":"dptr"}
  plain_offset:u64 = const() {"value":32}
  plain_address:u64 = int.add.wrap(plain_pointer,plain_offset)
  plain_requires:u64 = call(untracked_s,plain_address) {"function":"getw"}
  plain_zero:u64 = const() {"value":0}
  plain_untracked:bool = compare.eq(plain_requires,plain_zero)
  branch plain_untracked zero() previous(untracked_s,untracked_handle)
'''
    assert gradient_before.count(target) == 1
    gradient_after = gradient_before.replace(target, replacement, 1)

    edits = []
    for name, unit, prefix, old, new in (
        ("backward_command", "scan3920v1_21", "backward", backward_before, backward_after),
        ("scanad3845_previous_gradient_get_public", "scan3920v1_24", "gradient", gradient_before, gradient_after),
    ):
        assert old.splitlines()[0] == new.splitlines()[0]
        assert raw.count(old) == 1
        write(output / (prefix + "-original.hepta"), old)
        write(output / (prefix + "-replacement.hepta"), new)
        edits.append(dict(function=name, unit=unit, original_file=prefix + "-original.hepta",
                          replacement_file=prefix + "-replacement.hepta", original_sha256=sha(old),
                          replacement_sha256=sha(new)))

    def apply(rows):
        current = raw
        pairs = []
        for row in rows:
            before = (output / row["original_file"]).read_bytes()
            after = (output / row["replacement_file"]).read_bytes()
            assert sha(before) == row["original_sha256"]
            assert sha(after) == row["replacement_sha256"]
            assert current.count(before) == 1
            current = current.replace(before, after, 1)
            pairs.append((before, after))
        inverse = current
        for before, after in reversed(pairs):
            assert inverse.count(after) == 1
            inverse = inverse.replace(after, before, 1)
        assert inverse == raw
        return current

    rank5_only = apply(edits)
    write(output / "source-change.json", dict(edits=edits, original_projected_runtime_sha256=BASELINE,
                                               replacement_projected_runtime_sha256=sha(rank5_only)))
    predecessor_path = args.predecessor.resolve(strict=True)
    predecessor = json.loads(predecessor_path.read_bytes())
    assert predecessor["original_projected_runtime_sha256"] == BASELINE
    combined = []
    for entry in predecessor["edits"]:
        entry = dict(entry)
        for field in ("original_file", "replacement_file"):
            entry[field] = os.path.relpath(predecessor_path.parent / entry[field], output)
        combined.append(entry)
    assert sha(apply(combined)) == predecessor["replacement_projected_runtime_sha256"]
    combined.extend(edits)
    changed = apply(combined)
    write(output / "source-change-v3.json", dict(edits=combined, original_projected_runtime_sha256=BASELINE,
                                                  replacement_projected_runtime_sha256=sha(changed)))
    print(json.dumps(dict(status="PASS_DERIVATION_ONLY", changed_functions=[e["function"] for e in edits],
                          rank5_only_projected_sha256=sha(rank5_only), combined_projected_sha256=sha(changed),
                          whole_projected_inverse=True)))


if __name__ == "__main__":
    main()
