#!/usr/bin/env python3
"""Extend the existing checker selection point; preserve the complete engine."""
import argparse
import ast
import hashlib
import json
from pathlib import Path

BEFORE_BYTES = 11916
BEFORE_GIT = "ecb39dc0039dc19134864121715fb23fb2b72d70"

def need(ok, message):
    if not ok:
        raise ValueError(message)

def pin(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}

def git_sha(raw):
    return hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest()

def enc(value):
    return (json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + "\n").encode()

SELECTOR = '''PROFILE_NAMES = ("r53", "current110-scalartype")


def select_registry(profile="r53"):
    """Select only a fixed source-owned registry, independently of evidence."""
    contracts.need(type(profile) is str and profile in PROFILE_NAMES,
                   "unknown qualification profile")
    if profile == "r53":
        return contracts.VERIFIERS
    from types import MappingProxyType
    source = Path(__file__).with_name("acceptance_verifiers") / "puretype48_current110_v1.py"
    spec = importlib.util.spec_from_file_location(
        "_heptatorch_current110_puretype_profile", source)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    contracts.need(module.PROFILE_NAME == "current110-scalartype",
                   "exact source-owned current110 profile identity")
    registry = module.build_specs(contracts)
    required = {
        ("native", "can_cast(ScalarType from_, ScalarType to) -> bool"),
        ("native", "promote_types(ScalarType type1, ScalarType type2) -> ScalarType"),
    }
    contracts.need(set(registry) == required,
                   "exact reviewed current110 native declarations required")
    return MappingProxyType(registry)


'''

def prepare(original):
    need(len(original) == BEFORE_BYTES and git_sha(original) == BEFORE_GIT,
         "complete unchanged original production checker")
    before = original.decode()
    edits = [
        ("fixed source-owned registry selector beside the original default",
         "def check(root):\n", SELECTOR + 'def check(root, *, profile="r53"):\n'),
        ("existing sole accounting registry selection point",
         "    registry = contracts.VERIFIERS\n", "    registry = select_registry(profile)\n"),
        ("explicit CLI profile whitelist with original default",
         '    parser.add_argument("--require-complete", action="store_true")\n',
         '    parser.add_argument("--require-complete", action="store_true")\n'
         '    parser.add_argument("--profile", choices=PROFILE_NAMES, default="r53")\n'),
        ("pass the selected source profile to the same accounting entry",
         "        report = check(args.root.resolve())\n",
         "        report = check(args.root.resolve(), profile=args.profile)\n"),
    ]
    after, records = before, []
    for label, left, right in edits:
        need(after.count(left) == 1 and right not in after, "one exact selection anchor: " + label)
        offset = after.index(left)
        after = after[:offset] + right + after[offset + len(left):]
        records.append({"label": label, "offset": offset, "before": left, "after": right})
    back = after
    for row in reversed(records):
        at = row["offset"]
        need(back[at:at + len(row["after"])] == row["after"], "entire reverse selection range")
        back = back[:at] + row["before"] + back[at + len(row["after"]):]
    need(back == before, "entire original checker inverse")
    def definitions(text):
        return {node.name: ast.get_source_segment(text, node)
                for node in ast.parse(text).body if isinstance(node, ast.FunctionDef)}
    old, new = definitions(before), definitions(after)
    need(set(new) - set(old) == {"select_registry"} and not set(old) - set(new),
         "one explicit selector and every original function retained")
    need([name for name in old if old[name] != new[name]] == ["check", "main"],
         "only existing selection and CLI plumbing change")
    need(old["qualified_records"] == new["qualified_records"],
         "complete original admit and failed-closed accounting loop unchanged")
    transformed = old["check"].replace("def check(root):", 'def check(root, *, profile="r53"):')
    transformed = transformed.replace("registry = contracts.VERIFIERS", "registry = select_registry(profile)")
    need(transformed == new["check"], "all original scope, accounting and admission checks unchanged")
    result = after.encode()
    compile(result, "tools/check_acceptance.py", "exec", dont_inherit=True, optimize=0)
    proof = {
        "schema": "heptatorch.current110.scalartype.existing-checker-profile-selection-inverse.v1",
        "before": {**pin(original), "git_blob_sha": git_sha(original), "utf8": before},
        "after": {**pin(result), "git_blob_sha": git_sha(result), "utf8": after},
        "edits": records, "whole_inverse_exact": True,
        "original_engine_modified": False, "original_default_registry_object_retained": True,
        "original_r53_factory_modified": False,
        "original_qualified_records_complete_body_unchanged": True,
        "original_scope_and_accounting_checks_complete_bodies_unchanged": True,
        "source_owned_profiles": ["r53", "current110-scalartype"],
        "evidence_selects_code": False,
        "current110_native_observation_or_contract_pass_claimed": False,
        "global_counts_changed": False,
    }
    return result, proof

def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--original", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    result, proof = prepare(args.original.read_bytes())
    need(not args.output.exists(), "fresh selector preparation")
    target = args.output / "tools/check_acceptance.py"
    target.parent.mkdir(parents=True)
    target.write_bytes(result)
    record = args.output / "SELECTOR_WHOLE_INVERSE.json"
    record.write_bytes(enc(proof))
    need(target.read_bytes() == result and json.loads(record.read_bytes()) == proof,
         "complete selector and full inverse readback")
    print(json.dumps({"source": str(target), **pin(result), "git_blob_sha": git_sha(result),
                      "inverse": {"path": str(record), **pin(record.read_bytes())}}, sort_keys=True))

if __name__ == "__main__":
    main()
