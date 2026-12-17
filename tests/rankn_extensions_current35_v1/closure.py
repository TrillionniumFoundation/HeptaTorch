#!/usr/bin/env python3
"""Execute the unchanged Current35 read-only closure loop on an explicit source.

This source-only probe does not admit a build, create a new reviewed contract,
or execute any numerical test. It preserves the original operation allowlist.
"""
import argparse
import ast
import hashlib
import json
from pathlib import Path
import re
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
PREDICATE = ROOT / "tests/triangle_write_views_current35_v1/contract.py"
PREDICATE_SHA = "2476596bca4a4894d9e2582955542fd366b8415d6cf24b94deb761f2039d839a"
CONTRACT = ROOT / "tests/common2019_original35_v1/source-contract.json"
CONTRACT_SHA = "1ea5a01c8b3f4994b53d1a4db3a9c7a6aeb6915ee92d063421460a7c8b7aa063"


def need(condition, message):
    if not condition:
        raise ValueError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def check(source, expected):
    path = Path(source).resolve(strict=True)
    raw = path.read_bytes()
    need(sha(raw) == expected, "explicit complete candidate source")
    predicate = PREDICATE.read_bytes()
    contract = CONTRACT.read_bytes()
    need(sha(predicate) == PREDICATE_SHA and sha(contract) == CONTRACT_SHA,
         "complete original read-only predicate and allowlists")
    text = predicate.decode()
    verify = next(node for node in ast.parse(text).body if isinstance(node, ast.FunctionDef) and node.name == "verify")
    loops = [node for node in verify.body if isinstance(node, ast.For)
             and ast.get_source_segment(text, node.iter) == 'original["readonly_closures"].items()']
    need(len(loops) == 1, "one complete unchanged original transitive-closure loop")
    body = ast.get_source_segment(text, loops[0])
    function = re.compile(rb"^(fn ([A-Za-z_][A-Za-z_0-9]*)\([^\n]* entry\([A-Za-z_][A-Za-z_0-9]*\)\n.*?^end\n)", re.M | re.S)
    matches = function.findall(raw)
    bodies = {name.decode(): value for value, name in matches}
    need(len(matches) == len(bodies) == len(re.findall(rb"^fn ", raw, re.M)), "all unique complete HIA bodies")
    scope = dict(original=json.loads(contract), bodies=bodies, re=re, need=need, sha=sha, closures={})
    failure = None
    try:
        exec(compile(body + "\n", str(PREDICATE) + ":unchanged-readonly-loop", "exec", dont_inherit=True, optimize=0), scope)
    except ValueError as error:
        failure = dict(message=str(error), root=scope.get("root"), function=scope.get("name"),
                       opcodes=sorted(scope.get("complete", ())),
                       untyped_opcodes=sorted(scope.get("complete", set()) - scope.get("typed", set())))
    need(path.read_bytes() == raw and PREDICATE.read_bytes() == predicate and CONTRACT.read_bytes() == contract,
         "every complete source-only probe input remains unchanged")
    return dict(schema="heptatorch.current35.original-readonly-loop-probe.v1",
        status="PASS_UNCHANGED_READONLY_CLOSURE_PREDICATE_ONLY" if failure is None else
               "BLOCKED_ORIGINAL_READONLY_CLOSURE_PREDICATE",
        source_sha256=sha(raw), source_bytes=len(raw), functions=len(bodies),
        predicate_sha256=PREDICATE_SHA, original_contract_sha256=CONTRACT_SHA,
        unchanged_loop_sha256=sha(body.encode()), source_edits=0,
        original_operation_allowlists_unchanged=True,
        completed_closures=scope["closures"], failure=failure,
        full_reviewed_contract_admitted=False, native_executed=False, torch_executed=False,
        runtime_qualified=False, full_pytorch_rewrite_complete=False)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, required=True)
    parser.add_argument("--source-sha256", required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "use Python -I -S -B with original assertions enabled")
    value = check(args.source, args.source_sha256)
    with args.output.open("x") as stream:
        stream.write(json.dumps(value, sort_keys=True, indent=2) + "\n")
    print(json.dumps({key: value[key] for key in ("status", "source_sha256", "functions", "failure")}))
    return 0 if value["failure"] is None else 1


if __name__ == "__main__":
    raise SystemExit(main())
