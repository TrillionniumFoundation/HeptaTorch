"""Produce and invert the complete independent 3485 GC source candidate.

This standard-library program does not compile or execute tensor code.
The complete original 97bb source is required; a digest alone is insufficient.
"""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import re

HERE = Path(__file__).resolve().parent
BASIS_BYTES = 11574785
BASIS_SHA = "97bb8f85f8a969287740d79619f76ae28a9ddccd8d38ecb53111063a59b5585c"
CANDIDATE_BYTES = 11581825
CANDIDATE_SHA = "d21a92777d4be709d05872a6d7d838bc8c2016c4106ab634923ce6bcb4b15787"
MANIFEST_SHA = "bf08aee5493ebe1774e740f9f462d9fc60a0aa63be49d0f17504a7d279d57e73"


def need(value, message):
    if not value:
        raise ValueError("3485 GC source candidate: " + message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def functions(raw):
    matches = list(re.finditer(rb'^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\n.*?^end\n', raw, re.M | re.S))
    result = {m[1].decode(): m[0] for m in matches}
    need(len(result) == len(matches) == 3485, "all 3485 complete uniquely named bodies")
    return result


def configuration():
    raw = (HERE/"candidate.json").read_bytes()
    need(len(raw) == 6818 and sha(raw) == MANIFEST_SHA, "entire fixed candidate manifest")
    result = json.loads(raw)
    need(result["basis"] == dict(bytes=BASIS_BYTES, sha256=BASIS_SHA, functions=3485)
         and result["candidate"] == dict(bytes=CANDIDATE_BYTES, sha256=CANDIDATE_SHA, functions=3485),
         "independent complete input and candidate identities")
    need(len(result["patches"]) == len({p["function"] for p in result["patches"]}) == 8,
         "exact eight-function patch inventory")
    return result


def static_checker():
    path = HERE/"static_gates.py"
    spec = importlib.util.spec_from_file_location("_candidate_original_static_gates", path)
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    return result


def source_paths():
    manifest = configuration()
    return [HERE/"candidate.py", HERE/"candidate.json", *[
        HERE/p[direction]["file"] for p in manifest["patches"] for direction in ("before", "after")],
        *static_checker().source_paths()]


def derive(source):
    need(type(source) is bytes and len(source) == BASIS_BYTES and sha(source) == BASIS_SHA,
         "entire fixed unfixed3485 source")
    manifest = configuration()
    paths = source_paths()
    producer_before = {str(p): p.read_bytes() for p in paths}
    old = functions(source)
    candidate = source
    replacements, reports = [], []
    for patch in manifest["patches"]:
        parts = {}
        for direction in ("before", "after"):
            entry = patch[direction]
            raw = producer_before[str(HERE/entry["file"])]
            need(len(raw) == entry["bytes"] and sha(raw) == entry["sha256"],
                 "entire explicit " + direction + " body: " + patch["function"])
            need(raw.startswith(("fn " + patch["function"] + "(").encode()) and raw.endswith(b"end\n"),
                 "complete named replacement body")
            parts[direction] = raw
        before, after = parts["before"], parts["after"]
        need(old[patch["function"]] == before and candidate.count(before) == 1,
             "one entire original function occurrence")
        candidate = candidate.replace(before, after, 1)
        replacements.append((before, after))
        reports.append(patch)
    need(len(candidate) == CANDIDATE_BYTES and sha(candidate) == CANDIDATE_SHA,
         "entire independently identified candidate output")
    actual = functions(candidate)
    need(list(old) == list(actual), "same complete ordered 3485-function inventory")
    changed = {n for n in old if old[n] != actual[n]}
    need(changed == {p["function"] for p in manifest["patches"]}, "only the eight declared bodies changed")
    inverse = candidate
    for before, after in reversed(replacements):
        need(inverse.count(after) == 1, "one complete reverse occurrence")
        inverse = inverse.replace(after, before, 1)
    need(inverse == source, "full source inverse reconstructs every input byte")
    for patch in manifest["patches"]:
        name = patch["function"]
        for inventory, key in ((old, "direct_callers_before"), (actual, "direct_callers_after")):
            callers = [n for n, body in inventory.items() if ('{"function":"' + name + '"}').encode() in body]
            need(callers == patch[key], "entire direct caller census: " + name)
    original_static_gates = static_checker().prove(source, candidate)
    need(all(Path(p).read_bytes() == raw for p, raw in producer_before.items()),
         "all complete source producers unchanged")
    return candidate, dict(schema="heptatorch.f64-factory3485.gc-candidate.whole-source-inverse.v1",
        status="PASS_COMPLETE_SOURCE_DERIVATION_AND_ORIGINAL_STATIC_GATES_ONLY", basis=manifest["basis"], candidate=manifest["candidate"],
        changed_functions=sorted(changed), unchanged_functions=3485-len(changed),
        complete_ordered_function_census_preserved=True, complete_forward_and_inverse=True,
        patches=reports, original_static_gates=original_static_gates,
        source_admission_producers={p: dict(bytes=len(raw), sha256=sha(raw))
            for p, raw in producer_before.items()}, semantic_equivalence_claimed=False,
        native_execution_performed=False, Torch_executed=False,
        original_numeric_and_new_physical_cold_admission_still_required=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    source = args.source.read_bytes()
    candidate, report = derive(source)
    need(args.source.read_bytes() == source, "complete source input unchanged")
    args.output.mkdir(parents=True, exist_ok=False)
    with (args.output/"source.hepta").open("xb") as stream:
        stream.write(candidate)
    with (args.output/"source.json").open("x") as stream:
        json.dump(report, stream, sort_keys=True, indent=2, allow_nan=False)
        stream.write("\n")
    need((args.output/"source.hepta").read_bytes() == candidate, "entire candidate output readback")
    print(json.dumps(dict(status=report["status"], source=str(args.output/"source.hepta"),
        bytes=len(candidate), sha256=sha(candidate), functions=3485,
        native_execution_performed=False), sort_keys=True))


if __name__ == "__main__":
    main()
