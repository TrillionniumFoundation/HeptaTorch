"""Exact source-only main3727 plus selected error7/Saved6 composition.
No HIA, image, Torch or runtime qualification is executed by this module.
"""
from __future__ import annotations
import argparse
import hashlib
import json
import re
from pathlib import Path
ROOT = Path(__file__).resolve().parent
LOCK_PIN = {"bytes": 302059, "sha256": "e76f23c158e1e1c1e3915b55117aabdd25c2f08b34bb93534ff6250fb7941822"}
NAME = r"[A-Za-z_][A-Za-z_0-9]*"
def require(value, message):
    if not value:
        raise ValueError("fixed main3727 Saved6 composition: " + message)
def identity(value):
    raw = value.encode("utf-8") if isinstance(value, str) else value
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}
def pinned(raw, expected, label):
    require(identity(raw) == {"bytes": expected["bytes"], "sha256": expected["sha256"]}, label)
    return raw
def read_fixed(name, expected):
    raw = (ROOT / name).read_bytes()
    pinned(raw, expected, "fixed complete file " + name)
    return raw.decode("utf-8", "strict")
def signature(header):
    match = re.fullmatch(r"fn (" + NAME + r")\(([^)]*)\) -> \(([^)]*)\) effects\(([^)]*)\) entry\(" + NAME + r"\)", header)
    require(match is not None, "complete actual function header")
    args = [word.split(":")[1] for word in match[2].split(",")] if match[2] else []
    results = match[3].split(",") if match[3] else []
    effects = sorted(match[4].split(",")) if match[4] else []
    return [args, results, effects]
def functions(source, expected):
    require(source.isascii(), "whole source is exact ASCII")
    header = re.match(r"hia-asm.v1 hepta.hia.program.v8 " + NAME + r"\n", source)
    require(header is not None, "complete aggregate header")
    cursor, found = header.end(), {}
    while cursor < len(source):
        first_end = source.find("\n", cursor)
        require(first_end >= 0, "complete function header line")
        first = source[cursor:first_end]
        match = re.match(r"fn (" + NAME + r")\(", first)
        require(match is not None and match[1] not in found, "unique complete function")
        end = source.find("\nend\n", first_end)
        require(end >= 0, "complete function terminator")
        body = source[cursor:end + 5]
        calls = re.findall(r'\{"function":"(' + NAME + r')"\}', body)
        require(len(calls) == body.count(" = call("), "all original calls parsed")
        found[match[1]] = {"body": body, "offset": cursor, "abi": signature(first), "calls": calls}
        cursor = end + 5
    require(len(found) == expected, "complete function population")
    return found
def relocate(body, name, call_mapping):
    calls = set(re.findall(r'"function":"(' + NAME + r')"', body))
    require(set(call_mapping).issubset(calls), "renamed callees really occur")
    renamed = re.sub(r"^fn " + NAME + r"\(", "fn " + name + "(", body, count=1)
    return re.sub(r'"function":"(' + NAME + r')"', lambda m: '"function":"' + call_mapping.get(m[1], m[1]) + '"', renamed)
def compose(main_source, donor_source):
    lock = json.loads(read_fixed("source-lock.json", LOCK_PIN))
    require(lock["schema"] == "heptatorch.main3727-saved6.exact-literal-core-lock.v1", "lock schema")
    small = json.loads(read_fixed("source-inputs.json", lock["source_inputs"]))
    fragment = read_fixed("added-functions.hepta", lock["fragment"])
    pinned(main_source, lock["main"]["source"], "whole main3727 parent")
    pinned(donor_source, lock["donor"]["source"], "whole donor3439 parent")
    owners = pinned(small["complete_Owner"], lock["Owner"], "exact root-reviewed Owner")
    pinned(small["complete_rng"], lock["rng"], "original RNG support")
    main, donor = functions(main_source, 3727), functions(donor_source, 3439)
    parents = {"main3727": main, "donor3439": donor}
    actual_main_added = [name for name in main if name not in donor]
    require(actual_main_added == lock["main_added_names"] and len(actual_main_added) == 348, "all current main-added names")
    for name in main.keys() & donor.keys():
        require(main[name]["abi"] == donor[name]["abi"], "both-parent ABI " + name)
    additions = []
    for item in lock["added"]:
        if item["source_kind"] == "Saved6-six":
            origin = small["complete_helpers"][item["origin"]]
        else:
            origin = parents[item["source_kind"]][item["origin"]]["body"]
        pinned(origin, item["original"], "complete added-function origin " + item["name"])
        result = relocate(origin, item["name"], item["call_mapping"])
        pinned(result, item["derived"], "complete added-function result " + item["name"])
        require(item["name"] not in main, "fresh added name")
        additions.append(result)
    require(len(additions) == 50 and "".join(additions) == fragment, "exact fifty complete appended functions")
    records = lock["complete_replacement_ledger"]
    require(len(records) == 8 and records == sorted(records, key=lambda item: item["offset"]), "eight source-ordered replacement records")
    replacements, output, cursor, shift = {}, [], 0, 0
    for item in records:
        name, before, after, offset = item["name"], item["old_body"], item["new_body"], item["offset"]
        require(name not in replacements and main[name]["body"] == before and main[name]["offset"] == offset, "actual complete current replacement " + name)
        require(signature(before.split("\n")[0]) == signature(after.split("\n")[0]), "replacement ABI " + name)
        if item["source_kind"] == "donor3439":
            origin = donor[item["origin"]]["body"]
            pinned(origin, item["original_donor"], "whole donor wrapper")
            require(relocate(origin, name, item["call_mapping"]) == after, "whole wrapper derivation")
        else:
            derived = before
            for edit in item["edits"]:
                left, right, at = edit["before"], edit["after"], edit["offset"]
                require(derived.count(left) == 1 and derived[at:at + len(left)] == left, "one original call-site expression")
                changed = derived.replace(left, right)
                require(changed.count(right) == 1 and changed.replace(right, left) == derived, "whole call-expression inverse")
                derived = changed
            require(derived == after, "entire replacement derived from original edits")
        require(offset >= cursor and main_source[offset:offset + len(before)] == before, "exact original source interval")
        require(item["new_offset"] == offset + shift, "exact shifted source interval")
        output.extend((main_source[cursor:offset], after))
        cursor, shift = offset + len(before), shift + len(after) - len(before)
        replacements[name] = after
    candidate = "".join(output) + main_source[cursor:] + fragment
    pinned(candidate, lock["candidate"], "complete combined candidate source")
    global_forward = main_source
    for item in records:
        require(global_forward.count(item["old_body"]) == 1, "one whole original body")
        global_forward = global_forward.replace(item["old_body"], item["new_body"])
    require(global_forward + fragment == candidate, "independent full global forward")
    positional = candidate[:-len(fragment)]
    global_inverse = positional
    for item in reversed(records):
        before, after, at = item["old_body"], item["new_body"], item["new_offset"]
        require(global_inverse.count(after) == 1, "one whole inverse body")
        global_inverse = global_inverse.replace(after, before)
        require(positional[at:at + len(after)] == after, "coordinate inverse body")
        positional = positional[:at] + before + positional[at + len(after):]
    require(global_inverse == main_source and positional == main_source, "two complete byte inverses to main")
    current = functions(candidate, 3777)
    body_checks = []
    for name, original in main.items():
        derived = current[name]
        require(derived["abi"] == original["abi"], "every original main ABI " + name)
        expected = replacements.get(name, original["body"])
        require(derived["body"] == expected, "every whole main body decision " + name)
        body_checks.append({"name": name, "original": identity(original["body"]), "candidate": identity(derived["body"]), "unchanged": name not in replacements})
    for name in actual_main_added:
        require(current[name]["body"] == main[name]["body"], "all 348 whole added main features")
    scope = {item["name"]: item["target"] for item in lock["complete_original63_mapping"]}
    require(len(scope) == 63 and sum(item["cloned"] for item in lock["complete_original63_mapping"]) == 19, "exact strict original scope population")
    for item in lock["complete_original63_mapping"]:
        before, after = donor[item["name"]]["body"], current[item["target"]]["body"]
        pinned(before, item["old"], "scope origin")
        pinned(after, item["candidate"], "scope current provider")
        mapping = {name: target for name, target in scope.items() if name in donor[item["name"]]["calls"] and name != target}
        require(relocate(before, item["target"], mapping) == after, "complete original exclusion call semantics")
    for item in lock["complete_missing60_resolution"]:
        require(donor[item["name"]]["abi"] == current[item["target"]]["abi"], "every resolved missing ABI")
        pinned(donor[item["name"]]["body"], item["original"], "old missing body")
        pinned(current[item["target"]]["body"], item["candidate"], "resolved body")
    for item in lock["complete24_original_body_aliases"]:
        before = re.sub(r"^fn " + NAME + r"\(", "fn SAME(", donor[item["name"]]["body"], count=1)
        after = re.sub(r"^fn " + NAME + r"\(", "fn SAME(", current[item["alias"]]["body"], count=1)
        require(before == after, "complete existing original-body alias")
    report = {
        "schema": "heptatorch.main3727-saved6.python-source-composition.v1",
        "status": "PASS_EXACT_LITERAL_HIA_SOURCE_COMPOSITION_ONLY",
        "main_source": identity(main_source), "donor_source": identity(donor_source),
        "source": identity(candidate), "Owner_source": identity(owners), "rng_source": lock["rng"],
        "functions": 3777, "original_functions": 3727,
        "added": [item["name"] for item in lock["added"]], "changed": list(replacements),
        "whole_global_forward": True, "whole_global_inverse": True, "whole_coordinate_inverse": True,
        "all348_main_added_bodies_unchanged": True, "all3727_main_ABIs_unchanged": True,
        "complete_body_checks": body_checks, "complete63_scope_mapping": lock["complete_original63_mapping"],
        "complete60_missing_resolution": lock["complete_missing60_resolution"],
        "complete24_existing_original_aliases": lock["complete24_original_body_aliases"],
        "hosted_complete_composition_report": lock["complete_composition_report"],
        "hosted_full_ABI_CFG_call_review": lock["complete_source_review"],
        "runtime_qualified": False, "native_executed": False, "HIA_VM_executed": False,
        "Torch_executed": False, "qualification": "HOLD"
    }
    return candidate, owners, report
def write_report(path, report):
    raw = (json.dumps(report, ensure_ascii=True, indent=2) + "\n").encode("utf-8")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(raw)
    require(path.read_bytes() == raw, "complete report disk readback")
    parts, joined, offset = [], [], 0
    while offset < len(raw):
        end = min(offset + 900000, len(raw))
        while end < len(raw) and (raw[end] & 0xC0) == 0x80:
            end -= 1
        piece = raw[offset:end]
        piece.decode("utf-8", "strict")
        name = path.name + ".part-" + str(len(parts)).zfill(3) + ".json"
        target = path.with_name(name)
        target.write_bytes(piece)
        require(target.read_bytes() == piece and 0 < len(piece) <= 900000, "complete bounded UTF-8 piece readback")
        parts.append({"ordinal": len(parts), "offset": offset, "path": name, **identity(piece)})
        joined.append(piece)
        offset = end
    require(b"".join(joined) == raw, "all report bytes reconstituted")
    index = {"schema": "heptatorch.main3727-saved6.complete-report-parts.v1",
             "whole": identity(raw), "whole_path": path.name, "maximum_part_bytes": 900000,
             "parts": parts, "full_report_preserved": True}
    index_raw = (json.dumps(index, indent=2) + "\n").encode("utf-8")
    index_path = path.with_name(path.name + ".parts.json")
    index_path.write_bytes(index_raw)
    require(index_path.read_bytes() == index_raw, "complete ordered index readback")
    return index
def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--main-source", type=Path, required=True)
    parser.add_argument("--donor-source", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--owners", type=Path, required=True)
    parser.add_argument("--report", type=Path, required=True)
    args = parser.parse_args()
    current = args.main_source.read_bytes().decode("utf-8", "strict")
    donor = args.donor_source.read_bytes().decode("utf-8", "strict")
    source, owners, report = compose(current, donor)
    for path, value in ((args.output, source), (args.owners, owners)):
        path.parent.mkdir(parents=True, exist_ok=True)
        raw = value.encode("utf-8")
        path.write_bytes(raw)
        require(path.read_bytes() == raw, "whole emitted source/Owner disk readback")
    index = write_report(args.report, report)
    print(json.dumps({"schema": "heptatorch.main3727-saved6.source-cli-summary.v1",
                      "status": report["status"], "source": report["source"],
                      "Owner_source": report["Owner_source"], "functions": report["functions"],
                      "report": index["whole"], "report_parts": len(index["parts"]),
                      "runtime_qualified": False}, sort_keys=True))
if __name__ == "__main__":
    main()
