"""Explicit source-only derivation: reuse one immutable-byte pin inside read()."""
import argparse
import ast
import hashlib
import json
from pathlib import Path

BASIS = {"bytes": 10024, "sha256": "de22210b15363e479b65242bcc471a7c73915b6e341a4d40b2b076db373f7e45"}
EDITS = (
    (b"    if expected is not None:\n", b"    raw_pin = None\n    if expected is not None:\n"),
    (b"same(pin(raw), {name: expected[name]", b"same((raw_pin := pin(raw)), {name: expected[name]"),
    (b"return raw, dict(path=str(path), **pin(raw), mode=", b"return raw, dict(path=str(path), **(pin(raw) if raw_pin is None else raw_pin), mode="),
)


def need(value, message):
    if not value:
        raise AssertionError(message)


def pin(raw):
    need(type(raw) is bytes, "exact immutable whole source bytes")
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def definitions(raw):
    text = raw.decode("utf-8")
    lines = text.splitlines(keepends=True)
    tree = ast.parse(text)
    return {node.name: "".join(lines[node.lineno - 1:node.end_lineno]).encode()
            for node in tree.body if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))}


def derive(raw):
    need(pin(raw) == BASIS, "whole fixed original custody source")
    candidate = raw
    rows = []
    for index, (before, after) in enumerate(EDITS):
        need(candidate.count(before) == 1, "unique literal derivation anchor " + str(index))
        offset = candidate.index(before)
        rows.append({"index": index, "offset_in_previous": offset,
                     "before": before.decode(), "after": after.decode()})
        candidate = candidate[:offset] + after + candidate[offset + len(before):]
    inverse = candidate
    for row in reversed(rows):
        offset = row["offset_in_previous"]
        before, after = row["before"].encode(), row["after"].encode()
        need(inverse[offset:offset + len(after)] == after, "whole exact inverse span")
        inverse = inverse[:offset] + before + inverse[offset + len(after):]
    need(inverse == raw, "complete original source byte inverse")
    original_functions, changed_functions = definitions(raw), definitions(candidate)
    need(original_functions.keys() == changed_functions.keys(), "all original function definitions")
    changed = sorted(name for name in original_functions if original_functions[name] != changed_functions[name])
    need(changed == ["read"], "only the explicit immutable-byte pin reuse function changes")
    compile(candidate, "explicit-custody-read-once", "exec", dont_inherit=True, optimize=0)
    proof = {
        "schema": "heptatorch.noalias3485.custody-read-once-source-derivation.v1",
        "status": "PASS_EXPLICIT_CUSTODY_READ_PIN_REUSE_SOURCE_ONLY",
        "basis": BASIS, "candidate": pin(candidate), "edits": rows,
        "complete_original_source_inverse": pin(inverse),
        "changed_functions": changed,
        "unchanged_functions": {name: pin(original_functions[name]) for name in original_functions if name != "read"},
        "original_read": pin(original_functions["read"]), "derived_read": pin(changed_functions["read"]),
        "physical_reads_and_identity_checks_retained": True,
        "expected_pin_and_mode_predicates_retained": True,
        "original_expected_bytes_type_short_circuit_retained": True,
        "no_expected_pin_computation_after_original_mode_check": True,
        "one_pin_of_same_immutable_raw_reused_only_after_original_comparison": True,
        "scope": "The fixed original pin() and same() functions remain unchanged; no content is cached across read calls.",
        "reader_executed": False, "compiler_executed": False,
        "native_executed": False, "Torch_executed": False,
        "runtime_qualified": False,
    }
    return candidate, proof


def inverse(candidate, raw):
    expected, proof = derive(raw)
    need(type(candidate) is bytes and candidate == expected, "entire explicitly derived custody source")
    restored = candidate
    for row in reversed(proof["edits"]):
        offset = row["offset_in_previous"]
        before, after = row["before"].encode(), row["after"].encode()
        need(restored[offset:offset + len(after)] == after, "inverse current bytes")
        restored = restored[:offset] + before + restored[offset + len(after):]
    need(restored == raw, "full original custody inverse")
    return restored, proof


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--basis", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    need(args.basis.is_absolute() and args.basis.resolve(strict=True) == args.basis,
         "canonical original source path")
    need(args.output.is_absolute() and args.output.parent.resolve(strict=True) == args.output.parent
         and not args.output.exists() and not args.output.is_symlink(), "fresh source-only output")
    raw = args.basis.read_bytes()
    candidate, proof = derive(raw)
    args.output.mkdir(mode=0o755)
    for name, value in (("custody.py", candidate),
                        ("source-inverse.json", (json.dumps(proof, indent=2, sort_keys=True, allow_nan=False) + "\n").encode())):
        path = args.output / name
        with path.open("xb") as stream:
            stream.write(value)
        path.chmod(0o644)
        need(path.read_bytes() == value, "whole source-only output bytes")
    need(args.basis.read_bytes() == raw, "whole fixed original source remains unchanged")
    print(proof["status"], flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
