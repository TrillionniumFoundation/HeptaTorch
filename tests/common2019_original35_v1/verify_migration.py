"""Verify complete forward/inverse source equality for the inherited35 gate."""
import ast
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def require(ok, rule):
    if not ok:
        raise AssertionError(rule)


def blob(raw):
    return hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest()


def verify():
    contract = json.loads((HERE / "migration.json").read_bytes())
    records = {}
    for dest, rule in contract["files"].items():
        original = (ROOT / rule["basis"]).read_bytes()
        require(blob(original) == rule["git_blob"], "complete original Git blob: " + rule["basis"])
        executed = (ROOT / dest).read_bytes()
        forward = original.decode()
        for edit in rule["edits"]:
            require(forward.count(edit["before"]) == edit["count"] == 1,
                    "unique complete forward source edit: " + dest)
            forward = forward.replace(edit["before"], edit["after"], 1)
        require(forward.encode() == executed, "entire executed source equals exact forward edits: " + dest)
        inverse = executed.decode()
        for edit in reversed(rule["edits"]):
            require(inverse.count(edit["after"]) == edit["count"] == 1,
                    "unique complete inverse source edit: " + dest)
            inverse = inverse.replace(edit["after"], edit["before"], 1)
        require(inverse.encode() == original, "entire inverse source equals original: " + dest)
        require(ast.dump(ast.parse(inverse), include_attributes=False)
                == ast.dump(ast.parse(original), include_attributes=False), "entire inverse AST")
        records[dest] = dict(original_git_blob=blob(original),
                             executed_sha256=hashlib.sha256(executed).hexdigest(),
                             exact_forward_and_inverse=True)
    original_binding = (ROOT / "tests/current_runtime_original35/binding.py").read_bytes()
    prefix = original_binding.split(b"def bind_build(", 1)[0]
    require((HERE / "binding.py").read_bytes().startswith(prefix),
            "entire original Inputs, require, SHA, dump and function parser prefix unchanged")
    require((HERE / "constructor_transition.py").read_bytes()
            == (ROOT / "tests/current_runtime_original35/constructor_transition.py").read_bytes(),
            "entire original three constructor inverses and workload observer unchanged")
    return dict(status="PASS_COMPLETE_GATE_SOURCE_INVERSES",files=records,
                unchanged_original_binding_prefix=True, unchanged_constructor_transition=True,
                runtime_qualified=False)


if __name__ == "__main__":
    print(json.dumps(verify(), sort_keys=True))
