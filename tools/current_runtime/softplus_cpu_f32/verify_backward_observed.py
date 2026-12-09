#!/usr/bin/env python3
"""Verify two actual-reference capture insertions; never execute Torch or native."""
import argparse
import ast
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ORIGINAL = "19c3f3860927ae855916fc007e3c3d3abc7652eea61ba748bd526eda30551109"
CANDIDATE = "6bd7231057d0a1d5d109351b4ba74324a307c247e572e79e592ca0fc156bd3d7"
CONTRACT = "633537fd84842b8b5f8dc38c53e85e1bd25ba02ef9a2129f26cdd7f2bf752f86"

def need(condition, reason):
    if not condition:
        raise ValueError(reason)

def digest(raw):
    return hashlib.sha256(raw).hexdigest()

def native_calls(tree):
    return [ast.dump(node, include_attributes=False)
            for node in ast.walk(tree) if isinstance(node, ast.Call)
            and any(isinstance(child, ast.Name) and child.id == "native"
                    for child in ast.walk(node))]

def predicates(tree):
    return [ast.dump(node, include_attributes=False)
            for node in ast.walk(tree) if isinstance(node, ast.Call)
            and isinstance(node.func, ast.Attribute)
            and node.func.attr in ("need", "assert_results")]

def verify(original, candidate, contract_bytes):
    need(digest(original) == ORIGINAL, "complete original qualifier digest")
    need(digest(candidate) == CANDIDATE, "complete observed qualifier digest")
    need(digest(contract_bytes) == CONTRACT, "complete insertion contract digest")
    contract = json.loads(contract_bytes)
    need(contract["original_sha256"] == ORIGINAL
         and contract["candidate_sha256"] == CANDIDATE,
         "contract source roles")
    need(contract["candidate_path"] ==
         "tools/current_runtime/softplus_cpu_f32/qualify_backward_resource_observed.py",
         "explicit independent successor path")
    restored = candidate
    for edit in reversed(contract["edits"]):
        before, after = edit["before"].encode(), edit["after"].encode()
        need(edit["count"] == 1 and restored.count(after) == 1,
             "each complete reference insertion occurs exactly once")
        restored = restored.replace(after, before, 1)
    need(restored == original, "whole original byte inverse")
    old_tree, new_tree = ast.parse(original), ast.parse(candidate)
    need(native_calls(old_tree) == native_calls(new_tree),
         "every original native-related call AST is unchanged")
    need(predicates(old_tree) == predicates(new_tree),
         "every original assertion and cleanup predicate AST is unchanged")
    old_functions = {node.name: node for node in old_tree.body
                     if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))}
    new_functions = {node.name: node for node in new_tree.body
                     if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))}
    need(list(old_functions) == list(new_functions), "function set and order")
    for name in old_functions:
        if name != "backward_resource":
            need(ast.dump(old_functions[name], include_attributes=False) ==
                 ast.dump(new_functions[name], include_attributes=False),
                 "all other complete functions remain AST-identical: " + name)
    body = old_functions["backward_resource"]
    need(sum(isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute)
             and node.func.attr == "need" for node in ast.walk(body)) == 14,
         "all fourteen original backward predicates")
    need(len(native_calls(old_tree)) == 63 and len(predicates(old_tree)) == 16,
         "complete native and assertion census")
    return dict(status="PASS_COMPLETE_SOURCE_INSERTION_INVERSE_ONLY",
                original_sha256=ORIGINAL, candidate_sha256=CANDIDATE,
                contract_sha256=CONTRACT, whole_original_byte_inverse=True,
                unchanged_call_subtrees_containing_native=63, original_backward_need_predicates=14,
                all_original_need_and_cleanup_predicates=16,
                actual_reference_capture_files=contract["added_reference_files"],
                native_executed=False, Torch_executed=False,
                numerical_qualification_transferred=False)

def controls(original, candidate, contract_bytes):
    cases = []
    def reject(label, old, new, spec):
        try:
            verify(old, new, spec)
        except (ValueError, SyntaxError, KeyError, TypeError, json.JSONDecodeError):
            cases.append(dict(name=label, rejected=True))
        else:
            raise ValueError("negative control accepted: " + label)
    reject("changed-original-qualifier", original + b"\n", candidate, contract_bytes)
    reject("changed-observed-qualifier", original, candidate + b"\n", contract_bytes)
    reject("changed-source-contract", original, candidate, contract_bytes + b"\n")
    for index, edit in enumerate(json.loads(contract_bytes)["edits"]):
        altered = candidate.replace(edit["after"].encode(), edit["before"].encode(), 1)
        reject("omitted-reference-insertion-%d" % index, original, altered, contract_bytes)
    return cases

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    paths = (HERE / "qualify_backward_resource.py",
             HERE / "qualify_backward_resource_observed.py",
             HERE / "backward-observed-derivation.json")
    before = [path.read_bytes() for path in paths]
    report = verify(*before)
    report["source_refusal_controls"] = controls(*before)
    need([path.read_bytes() for path in paths] == before, "all physical inputs unchanged")
    report["all_inputs_unchanged"] = True
    report["reader_sha256"] = digest(Path(__file__).read_bytes())
    args.output.mkdir(parents=True, exist_ok=False)
    raw = (json.dumps(report, indent=2, sort_keys=True) + "\n").encode()
    (args.output / "report.json").write_bytes(raw)
    print(json.dumps(dict(status=report["status"], source_refusals=len(report["source_refusal_controls"]),
                         candidate_sha256=CANDIDATE), sort_keys=True), flush=True)

if __name__ == "__main__":
    main()
