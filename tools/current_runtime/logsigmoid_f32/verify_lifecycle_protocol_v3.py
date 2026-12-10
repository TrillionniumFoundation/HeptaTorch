#!/usr/bin/env python3
"""Verify the complete source inverse for the corrected saved-free protocol gate."""
import argparse
import ast
import hashlib
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
RECORD = "e5253308671f2b34c224606353ec6b725e6dc74a43ebe0cf26729643a8a300c3"
MAIN = "c8c7fd8d1e1dcc4085d387999a69d674ac0880f4c4cea86c87a586e4061f5c60"
CASES = "69ca27a15dcf8a23c8ac7b14638f764e9a540cbf6abf958d9deaf4fe2a53944b"


def need(value, message):
    if not value:
        raise ValueError("LogSigmoid protocol derivation: " + message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def definitions(source):
    tree = ast.parse(source)
    return {node.name: ast.get_source_segment(source, node)
            for node in tree.body if isinstance(node, (ast.FunctionDef, ast.ClassDef))}


def verify():
    need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
         and not sys.flags.optimize, "use isolated, unoptimized -I -S -B")
    raw = (HERE / "lifecycle-protocol-v3-derivation.json").read_bytes()
    need(sha(raw) == RECORD, "complete fixed derivation record")
    record = json.loads(raw)
    need(record["whole_file_inverse"] is True
         and record["native_source_changed"] is False
         and record["native_image_changed"] is False
         and record["numerical_matrix_changed"] is False
         and record["numerical_tolerances_changed"] is False
         and (record["lifecycle_cases"], record["real_forward_resource_cases"]) == (29, 1),
         "unchanged HIA, ELF, matrix, tolerance and resource denominators")
    need([(row["original"], row["derived"]) for row in record["files"]] == [
        ("qualify_lifecycle.py", "qualify_lifecycle_v3.py"),
        ("read_lifecycle.py", "read_lifecycle_v3.py"),
        ("make_spec.py", "make_spec_v3.py")], "three explicit complete derivatives")
    rows = []
    for row in record["files"]:
        original_raw = (HERE / row["original"]).read_bytes()
        derived_raw = (HERE / row["derived"]).read_bytes()
        need(sha(original_raw) == row["original_sha256"]
             and sha(derived_raw) == row["derived_sha256"], "both complete source identities")
        original, derived = original_raw.decode(), derived_raw.decode()
        forward, inverse = original, derived
        for edit in row["transforms"]:
            need(edit["count"] == 1 and forward.count(edit["before"]) == 1,
                 "one declared complete forward replacement")
            forward = forward.replace(edit["before"], edit["after"], 1)
        for edit in reversed(row["transforms"]):
            need(inverse.count(edit["after"]) == 1, "one unambiguous complete inverse")
            inverse = inverse.replace(edit["after"], edit["before"], 1)
        need(forward == derived and inverse == original, "byte-exact whole-file forward and inverse")
        old_functions, new_functions = definitions(original), definitions(derived)
        need(old_functions.keys() == new_functions.keys(), "same complete function/class inventory")
        changed = sorted(name for name in old_functions if old_functions[name] != new_functions[name])
        expected = {"qualify_lifecycle.py": ["extra_lifetime"],
                    "read_lifecycle.py": ["replay_lifecycle"], "make_spec.py": ["main"]}
        need(changed == expected[row["original"]], "only the declared protocol/admission definitions change")
        rows.append(dict(original=row["original"], derived=row["derived"],
                         original_sha256=sha(original_raw), derived_sha256=sha(derived_raw),
                         changed_definitions=changed, complete_inverse=True))
    need(sha((HERE / "qualify_main.py").read_bytes()) == MAIN
         and sha((HERE / "cases.py").read_bytes()) == CASES,
         "the complete original2376 numerical observer and input corpus remain unchanged")
    need(not any(name == "torch" or name.startswith("torch.") for name in sys.modules),
         "source inverse imports no live reference")
    return dict(status="PASS_COMPLETE_PROTOCOL_DERIVATION_ONLY", rows=rows,
                original29_lifecycle_and_one_resource_cases_preserved=True,
                native_source_changed=False, native_image_changed=False,
                full2376_main_matrix_and_all_tolerances_unchanged=True,
                actual_native_or_Torch_execution_performed=False,
                numerical_qualification_transferred=False, full_pytorch_rewrite_complete=False)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    report = verify()
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        with args.output.open("x") as stream:
            stream.write(json.dumps(report, sort_keys=True, indent=2) + "\n")
    print(json.dumps(report, sort_keys=True))


if __name__ == "__main__":
    main()
