"""Compose the isolated Saved-Version6 prefix-commit candidate from one fixed parent.

This module performs literal source composition and source identity checks only.
It does not run HIA, the compiler, the native runtime, PyTorch, or a qualifier.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
from pathlib import Path

LOCK_ID = {"bytes":101299,"sha256":"18bf34586f50962bdf418e9001dd0064a1dc104ca1ecf74b1f730619a45cdb93"}
SOURCE_STATUS = "PASS_EXACT_SAVED6_PREFIX_LITERAL_SOURCE_COMPOSITION_ONLY"


def require(condition, message):
    if not condition:
        raise ValueError("Saved6 prefix source composition: " + message)


def identity(raw):
    if isinstance(raw, str):
        raw = raw.encode("utf-8")
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def check_identity(raw, expected, label):
    actual = identity(raw)
    require(actual == {"bytes": expected["bytes"], "sha256": expected["sha256"]},
            label + " complete bytes/SHA256")
    return actual


def read_fixed(path, expected, label):
    raw = Path(path).read_bytes()
    check_identity(raw, expected, label)
    text = raw.decode("utf-8", errors="strict")
    require(text.encode("utf-8") == raw, label + " complete UTF-8 roundtrip")
    return text


def definitions(source):
    require(source.isascii() and source.endswith("\n"), "complete canonical ASCII HIA")
    headers = list(re.finditer(r"(?m)^fn ([A-Za-z_][A-Za-z_0-9]*)\([^\n]*\n", source))
    result = {}
    for ordinal, match in enumerate(headers):
        name = match.group(1)
        require(name not in result, "unique function name " + name)
        header = match.group(0)
        if " external()" in header:
            continue
        require(" entry(" in header, "complete function entry " + name)
        end = source.find("\nend\n", match.end() - 1)
        require(end >= match.end() - 1, "complete function terminator " + name)
        end += len("\nend\n")
        limit = headers[ordinal + 1].start() if ordinal + 1 < len(headers) else len(source)
        require(end <= limit, "non-overlapping complete functions " + name)
        result[name] = {"body": source[match.start():end],
                        "offset": match.start(), "header": header}
    return result


def imports(source):
    return re.findall(r"(?m)^fn [^\n]+ external\(\)\n", source)


def rebuild_owner(original, edits):
    current = original
    for ordinal, edit in enumerate(edits):
        check_identity(current, edit["whole_before"], "Owner edit before " + str(ordinal))
        before, after, offset = edit["before"], edit["after"], edit["offset"]
        require(current.count(before) == 1 and current.find(before) == offset,
                "unique exact Owner edit position " + str(ordinal))
        changed = current.replace(before, after, 1)
        check_identity(changed, edit["whole_after"], "Owner edit after " + str(ordinal))
        require(changed.count(after) == 1 and changed.replace(after, before, 1) == current,
                "complete global Owner inverse " + str(ordinal))
        require(changed[:offset] + before + changed[offset + len(after):] == current,
                "complete coordinate Owner inverse " + str(ordinal))
        current = changed
    return current


def compose(parent, original_owner, component_root):
    component_root = Path(component_root)
    raw_lock = read_fixed(component_root / "source-lock.json", LOCK_ID, "literal lock")
    lock = json.loads(raw_lock)
    require(lock["schema"] == "heptatorch.saved6_prefix_commit.literal_component_lock.v1",
            "fixed component schema")
    check_identity(parent, lock["parent"]["source"], "complete original parent")
    check_identity(original_owner, lock["original_Owner"], "complete original Owner")
    previous = definitions(parent)
    require(len(previous) == lock["parent"]["functions"] == 3439,
            "exact original function count")
    for group in ("complete_direct_and_reviewed_dependency_pins",
                  "complete_original_retained_dependency_pins"):
        for name, pin in lock[group].items():
            require(name in previous, "full original dependency " + name)
            check_identity(previous[name]["body"], pin, "full original body " + name)

    helper_sources = {}
    for name, pin in lock["helpers"].items():
        require(name not in previous and name not in parent, "new helper absent from complete parent " + name)
        text = read_fixed(component_root / pin["path"], pin, "new helper " + name)
        only = definitions(text)
        require(list(only) == [name] and only[name]["body"] == text,
                "one complete exact helper file " + name)
        helper_sources[name] = text
    require(len(helper_sources) == 6, "six new helpers")
    fragment = "".join(helper_sources.values())
    check_identity(fragment, lock["fragment"], "complete helper fragment")
    candidate = parent + fragment
    require(identity(candidate)["bytes"] == lock["expected_candidate_bytes"] == 11342766,
            "exact new source byte count")
    require(candidate.count(fragment) == 1 and candidate.replace(fragment, "", 1) == parent,
            "whole global source inverse")
    require(candidate[:len(parent)] == parent and candidate[len(parent):] == fragment,
            "whole coordinate source inverse")
    current = definitions(candidate)
    require(len(current) == lock["expected_candidate_functions"] == 3445,
            "exact new source function count")
    unchanged = []
    for name, old in previous.items():
        require(current[name]["body"] == old["body"] and current[name]["header"] == old["header"],
                "whole original function and ABI unchanged " + name)
        unchanged.append({"name": name, "offset": old["offset"],
                          "identity": identity(old["body"]), "unchanged": True})

    graph = {}
    complete_new_calls = []
    for name, text in helper_sources.items():
        callees = list(dict.fromkeys(re.findall(r'"function":"([^"]+)"', text)))
        graph[name] = [callee for callee in callees if callee in helper_sources]
        for callee in callees:
            require(callee in current, "complete direct provider " + name + " -> " + callee)
            complete_new_calls.append({"caller": name, "callee": callee,
                                       "provider_header": current[callee]["header"]})
    active, finished = set(), set()

    def visit(name):
        require(name not in active, "acyclic new helper graph " + name)
        if name in finished:
            return
        active.add(name)
        for callee in graph[name]:
            visit(callee)
        active.remove(name)
        finished.add(name)

    for name in graph:
        visit(name)

    candidate_owner = read_fixed(component_root / lock["candidate_Owner"]["path"],
                                 lock["candidate_Owner"], "complete candidate Owner")
    require(rebuild_owner(original_owner, lock["complete_Owner_source_edits"]) == candidate_owner,
            "three complete Owner edits regenerate candidate")
    old_defs, new_defs = definitions(original_owner), definitions(candidate_owner)
    require(list(old_defs) == list(new_defs) and len(old_defs) == 10,
            "all original Owner definitions retained")
    unchanged_owner = []
    for name, old in old_defs.items():
        if name != "step_impl":
            require(new_defs[name]["body"] == old["body"], "entire Owner definition unchanged " + name)
            unchanged_owner.append({"name": name, "identity": identity(old["body"])})
    new_import = 'fn saved6prefix_v1_prepare(q:readbuf,s:mutbuf,capacity:u64) -> (u64) effects(read,write,trap) external()\n'
    old_imports, new_imports = imports(original_owner), imports(candidate_owner)
    require(len(old_imports) == 20 and len(new_imports) == 21
            and new_imports.count(new_import) == 1
            and [row for row in new_imports if row != new_import] == old_imports,
            "one exact new Owner import; all original imports remain ordered and unchanged")
    report = {
        "schema": "heptatorch.saved6_prefix_commit.literal_source_composition.v1",
        "status": SOURCE_STATUS,
        "parent": identity(parent),
        "candidate": identity(candidate),
        "original_Owner": identity(original_owner),
        "candidate_Owner": identity(candidate_owner),
        "parent_functions": len(previous),
        "candidate_functions": len(current),
        "complete_original_body_checks": unchanged,
        "complete_new_helper_calls": complete_new_calls,
        "complete_new_helper_graph": graph,
        "whole_global_and_coordinate_source_inverses": True,
        "complete_Owner_edits": lock["complete_Owner_source_edits"],
        "complete_unchanged_other_Owner_definitions": unchanged_owner,
        "original_retained_error7_helpers_preserved": lock["original_error7_helper_names"],
        "source_review_provenance": lock["source_review"],
        "fixed_typed_helper_reports": lock["complete_typed_helper_reports"],
        "typed_reports_reexecuted_by_this_Python_composer": False,
        "normal_return_restoration_scope": True,
        "canonical_disjoint_stable_descriptor_map_required": True,
        "new_helper_graph_acyclic": True,
        "complete_original_parent_DAG_rechecked": False,
        "original_full_parent_and_all_bodies_preserved": True,
        "original_Owner_compiler_executed": False,
        "HIA_VM_executed": False,
        "native_executed": False,
        "Torch_executed": False,
        "qualification": "HOLD_PENDING_NEW_PUBLIC_AND_NATIVE_TRAJECTORIES",
    }
    return {"aggregate": candidate, "Owner": candidate_owner, "report": report}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--parent", required=True)
    parser.add_argument("--owner", required=True)
    parser.add_argument("--output", required=True)
    args = parser.parse_args()
    root = Path(__file__).resolve().parent
    before = {path.name: identity(path.read_bytes()) for path in root.iterdir() if path.is_file()}
    parent_raw, owner_raw = Path(args.parent).read_bytes(), Path(args.owner).read_bytes()
    parent, owner = parent_raw.decode("utf-8", errors="strict"), owner_raw.decode("utf-8", errors="strict")
    result = compose(parent, owner, root)
    output = Path(args.output)
    require(not output.exists(), "new isolated output directory required")
    output.mkdir(parents=True, exist_ok=False)
    files = {
        "aggregate.hepta": result["aggregate"],
        "owners.hepta": result["Owner"],
        "source-admission.json": json.dumps(result["report"], indent=2, ensure_ascii=False) + "\n",
    }
    for name, text in files.items():
        raw = text.encode("utf-8")
        target = output / name
        target.write_bytes(raw)
        require(target.read_bytes() == raw, "complete output readback " + name)
    require(before == {path.name: identity(path.read_bytes()) for path in root.iterdir() if path.is_file()},
            "all component input files unchanged")
    require(Path(args.parent).read_bytes() == parent_raw and Path(args.owner).read_bytes() == owner_raw,
            "both complete original parent inputs unchanged")
    print(json.dumps({"schema": result["report"]["schema"], "status": SOURCE_STATUS,
                      "parent": result["report"]["parent"], "candidate": result["report"]["candidate"],
                      "candidate_Owner": result["report"]["candidate_Owner"],
                      "functions": result["report"]["candidate_functions"],
                      "HIA_VM_executed": False, "native_executed": False, "Torch_executed": False,
                      "qualification": result["report"]["qualification"]},
                     separators=(",", ":"), sort_keys=True))


if __name__ == "__main__":
    main()
