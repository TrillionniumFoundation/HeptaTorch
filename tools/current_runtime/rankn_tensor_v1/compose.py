#!/usr/bin/env python3
"""Reconstruct the frozen rank-N draft, then repair its two mutable-alias calls."""

import argparse
import hashlib
import json
from pathlib import Path
import re
import stat


HERE = Path(__file__).resolve().parent
PARENT_SHA256 = "f7a9153ac3b0be12eae8c1b540a4ec02581ed69cbba4e7b66ccca32fd6c39a79"
DRAFT_SHA256 = "1a50832f763dab57131633bb6dac4958c07327207e9de584c5c6a52222649cb4"
DRAFT_CONTRACT_SHA256 = "4d80e0f59ba0b62b3b683d70d4ef6843bcae14cd34b817d465ae6f582b61202a"
FUNCTION = re.compile(rb"^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\n[\s\S]*?^end\n", re.M)
COPY = "rankn_copy_contiguous"
HELPER = "rankn_copy_same_buffer_bytes"
PATCHES = (
    (b'call(s_g28,s_g28,v31,v33,v35) {"function":"rankn_copy_buffer_bytes"}',
     b'call(s_g28,v31,v33,v35) {"function":"rankn_copy_same_buffer_bytes"}'),
    (b'call(s_g99,s_g99,v103,v105,width_g99) {"function":"rankn_copy_buffer_bytes"}',
     b'call(s_g99,v103,v105,width_g99) {"function":"rankn_copy_same_buffer_bytes"}'),
)


def require(condition, message):
    if not condition:
        raise ValueError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def read(path, expected=None):
    before = path.lstat()
    require(stat.S_ISREG(before.st_mode), "regular source required: " + str(path))
    raw = path.read_bytes()
    after = path.lstat()
    fields = lambda x: (x.st_dev, x.st_ino, x.st_size, x.st_mtime_ns, x.st_ctime_ns, x.st_mode)
    require(fields(before) == fields(after) and len(raw) == before.st_size,
            "source changed during read: " + str(path))
    require(expected is None or sha(raw) == expected, "source identity mismatch: " + str(path))
    return raw


def functions(raw):
    matches = list(FUNCTION.finditer(raw))
    result = {m[1].decode("ascii"): m[0] for m in matches}
    require(len(result) == len(matches), "duplicate complete HIA function")
    require(len(result) == len(re.findall(rb"^fn ", raw, re.M)), "unparsed HIA function")
    return result


def specialize_copy(original):
    """Restrict the original forward byte loop to one mutable Owner capability."""
    require(original.startswith(b"fn rankn_copy_buffer_bytes("), "original copy helper")
    result = original.replace(b"fn rankn_copy_buffer_bytes(", b"fn rankn_copy_same_buffer_bytes(", 1)
    result = re.sub(rb"\b(?:src|dst)(_\w+)?\b", lambda m: b"s" + (m[1] or b""), result)
    result = re.sub(rb"(s(?:_\w+)?):mutbuf,\1:mutbuf,", rb"\1:mutbuf,", result)
    result = re.sub(rb"\b(s(?:_\w+)?),\1,", rb"\1,", result)
    return result


def compose(parent_path):
    inputs = {}

    def capture(path, expected=None):
        path = path.resolve()
        raw = read(path, expected)
        require(path not in inputs or inputs[path] == raw, "one identity per input")
        inputs[path] = raw
        return raw

    parent = capture(parent_path, PARENT_SHA256)
    original_root = HERE / "original"
    contract_raw = capture(original_root / "source-contract.json", DRAFT_CONTRACT_SHA256)
    contract = json.loads(contract_raw)
    require(contract["previous_source_sha256"] == PARENT_SHA256 and
            contract["source_sha256"] == DRAFT_SHA256 and
            contract["previous_functions"] == 1317 and contract["functions"] == 1346,
            "frozen draft identities and populations")
    originals = {}
    for name, expected in contract["local_inputs"].items():
        path = Path(name)
        require(not path.is_absolute() and str(path) == name and ".." not in path.parts,
                "relative original input path")
        if name == "aggregate.hepta":
            require(expected == DRAFT_SHA256, "original aggregate pin")
            continue
        originals[name] = capture(original_root / path, expected)

    old_bodies = functions(parent)
    require(len(old_bodies) == 1317, "complete 1317-function parent")
    draft = parent
    for name in contract["changed_previous_functions"]:
        before = originals["before/" + name + ".hepta"]
        after = originals["after/" + name + ".hepta"]
        require(old_bodies[name] == before and draft.count(before) == 1, "exact replaced body: " + name)
        require(list(functions(after)) == [name], "one complete replacement: " + name)
        draft = draft.replace(before, after, 1)
    added = [originals["added/" + name + ".hepta"] for name in contract["added_previous_functions"]]
    tail = b"".join(added)
    draft += tail
    require(sha(draft) == DRAFT_SHA256, "complete original draft reconstruction")
    draft_bodies = functions(draft)
    require(len(draft_bodies) == 1346, "complete original 1346-function draft")
    require(set(draft_bodies) - set(old_bodies) == set(contract["added_previous_functions"]),
            "exact original added function population")
    changed = [name for name in old_bodies if draft_bodies[name] != old_bodies[name]]
    require(set(changed) == set(contract["changed_previous_functions"]), "only declared original changes")
    recovered = draft[:-len(tail)]
    for name in contract["changed_previous_functions"]:
        recovered = recovered.replace(originals["after/" + name + ".hepta"],
                                      originals["before/" + name + ".hepta"], 1)
    require(recovered == parent, "entire original draft-to-1317 inverse")

    before = draft_bodies[COPY]
    after = capture(HERE / "after" / (COPY + ".hepta"))
    expected = before
    for old, new in PATCHES:
        require(expected.count(old) == 1, "one exact mutable-alias call per block")
        expected = expected.replace(old, new, 1)
    require(after == expected, "copy patch changes exactly the two declared calls")
    helper = capture(HERE / "added" / (HELPER + ".hepta"))
    require(helper == specialize_copy(originals["added/rankn_copy_buffer_bytes.hepta"]),
            "helper preserves the complete original forward byte loop with one mutable capability")
    require(list(functions(helper)) == [HELPER] and HELPER not in draft_bodies,
            "one distinct helper function")
    candidate = draft.replace(before, after, 1) + helper
    new_bodies = functions(candidate)
    require(len(new_bodies) == 1347 and set(new_bodies) - set(draft_bodies) == {HELPER},
            "complete 1347-function candidate")
    require([name for name in draft_bodies if draft_bodies[name] != new_bodies[name]] == [COPY],
            "all 1345 other draft function bodies unchanged")
    require(candidate[:-len(helper)].replace(after, before, 1) == draft,
            "entire candidate-to-draft inverse")
    for path, raw in inputs.items():
        require(read(path, sha(raw)) == raw, "all inputs unchanged after composition")
    report = {
        "schema": "heptatorch.rankn-tensor.source-admission.v1",
        "status": "PASS_COMPLETE_SOURCE_INVERSES",
        "parent_source_sha256": PARENT_SHA256,
        "original_draft_source_sha256": DRAFT_SHA256,
        "source_sha256": sha(candidate),
        "source_bytes": len(candidate),
        "functions": len(new_bodies),
        "changed_draft_functions": [COPY],
        "added_draft_functions": [HELPER],
        "changed_blocks": ["g28", "g99"],
        "exact_call_replacements": 2,
        "unchanged_draft_functions": 1345,
        "whole_draft_inverse": True,
        "whole_1317_inverse": True,
        "same_buffer_helper_is_original_loop_specialization": True,
        "native_executed": False,
        "historical_native_qualification_transferred": False,
        "full_upstream_contract_qualified": False,
        "inputs": {str(path): {"bytes": len(raw), "sha256": sha(raw)} for path, raw in inputs.items()},
    }
    return candidate, report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--parent", type=Path,
                        default=HERE.parent / "integrated_is_set_to1317_v1/aggregate.hepta")
    parser.add_argument("--output", type=Path, help="New output directory; omit for source checks only.")
    parser.add_argument("--candidate", type=Path, help="Also require exact whole bytes of an existing candidate.")
    args = parser.parse_args()
    candidate, report = compose(args.parent)
    if args.candidate:
        require(read(args.candidate, report["source_sha256"]) == candidate, "whole supplied candidate")
    if args.output:
        args.output.mkdir(parents=True, exist_ok=False)
        (args.output / "aggregate.hepta").write_bytes(candidate)
        (args.output / "source-admission.json").write_text(json.dumps(report, sort_keys=True, indent=2) + "\n")
    print(json.dumps({k: v for k, v in report.items() if k != "inputs"}, sort_keys=True))


if __name__ == "__main__":
    main()
