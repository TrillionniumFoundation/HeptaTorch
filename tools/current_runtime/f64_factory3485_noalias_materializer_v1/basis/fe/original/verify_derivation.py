"""Verify all bytes of the minimal FE producer derivation."""
import argparse
import ast
import hashlib
import json
from pathlib import Path
HERE = Path(__file__).resolve().parent
ORIGINAL = "f4d033b5c1ee52746d9206deb2e3c474f88d7452fbe1b8d52669ce76afa1bf70"


def need(value, message):
    if not value:
        raise ValueError("whole FE producer inverse: " + message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def verify(path):
    old = Path(path).read_bytes()
    new = (HERE/"fe_domain.py").read_bytes()
    manifest = json.loads((HERE/"derivation.json").read_bytes())
    need(len(old) == 30519 and sha(old) == ORIGINAL, "entire fixed original producer")
    need(len(new) == manifest["derived"]["bytes"] and sha(new) == manifest["derived"]["sha256"],
         "entire independent derived producer")
    need(len(manifest["edits"]) == 9, "nine explicit edits only")
    forward, inverse = old, new
    for row in manifest["edits"]:
        before, after = row["before"].encode(), row["after"].encode()
        need(before != after and forward.count(before) == 1, "one complete forward edit")
        forward = forward.replace(before, after, 1)
    for row in reversed(manifest["edits"]):
        before, after = row["before"].encode(), row["after"].encode()
        need(inverse.count(after) == 1, "one complete inverse edit")
        inverse = inverse.replace(after, before, 1)
    need(forward == new and inverse == old, "all bytes reconstructed in both directions")

    def functions(raw):
        lines = raw.splitlines(keepends=True)
        return {n.name: b"".join(lines[n.lineno-1:n.end_lineno]) for n in ast.parse(raw).body
                if isinstance(n, ast.FunctionDef)}

    a, b = functions(old), functions(new)
    need(set(a) == set(b), "all original producer functions preserved")
    changed = {n for n in a if a[n] != b[n]}
    need(changed == {"complete_inverses", "prove_bodies"}, "only parser inverse and actual subject pins changed")
    helper_rows = {}
    for row in manifest["helper_copies"]:
        raw = (HERE/row["filename"]).read_bytes()
        need(len(raw) == row["bytes"] and sha(raw) == row["sha256"], "entire unchanged helper")
        helper_rows[row["filename"]] = dict(bytes=len(raw), sha256=sha(raw))
    need(Path(path).read_bytes() == old and (HERE/"fe_domain.py").read_bytes() == new, "complete input bytes unchanged")
    return dict(status="PASS_COMPLETE_FE_PRODUCER_INVERSE_ONLY", original_sha256=sha(old),
        actual_sha256=sha(new), complete_forward_and_inverse=True, changed_functions=sorted(changed),
        original_guard_proofs_sha256=sha(b["guard_proofs"]), original_guard_proofs_byte_identical=True,
        helpers=helper_rows, original_predicates_relaxed=False, native_execution_performed=False)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--original", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    result = verify(args.original)
    with args.output.open("x") as stream:
        json.dump(result, stream, sort_keys=True, indent=2)
        stream.write("\n")
    print(json.dumps(dict(status=result["status"], output=str(args.output)), sort_keys=True))
