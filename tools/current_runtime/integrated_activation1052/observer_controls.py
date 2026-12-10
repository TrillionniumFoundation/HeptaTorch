#!/usr/bin/env python3
"""Exercise production whole-observer admission against altered checks and bytes."""
import argparse
import ast
import importlib.util
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent


def weakened_predicate(raw):
    text = raw.decode()
    tree = ast.parse(text)
    candidates = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Call) and node.args:
            name = node.func.attr if isinstance(node.func, ast.Attribute) else getattr(node.func, "id", None)
            if name == "need":
                condition = node.args[0]
                fragment = ast.get_source_segment(text, condition)
                if fragment and any(word in fragment for word in ("report", "profile", "frames", "source", "native")):
                    candidates.append(condition)
    if not candidates:
        raise ValueError("one actual source, numerical or physical admission predicate to corrupt")
    node = candidates[0]
    lines = text.splitlines(keepends=True)
    begin = sum(len(line) for line in lines[:node.lineno - 1]) + node.col_offset
    end = sum(len(line) for line in lines[:node.end_lineno - 1]) + node.end_col_offset
    original = text[begin:end]
    changed = text[:begin] + "(True or (" + original + "))" + text[end:]
    compile(changed, "<weakened-observer-control>", "exec", dont_inherit=True, optimize=0)
    return changed.encode(), original


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--expected-contract-sha256", required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    spec = importlib.util.spec_from_file_location("combined_complete_observer_controls", HERE / "derive_components.py")
    d = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = d
    exec(compile((HERE / "derive_components.py").read_bytes(), str(HERE / "derive_components.py"),
                 "exec", dont_inherit=True, optimize=0), d.__dict__)
    d.need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
           and not sys.flags.optimize and sys.version_info[:2] == (3, 12), "pure isolated original Python3.12 controls")
    generated, locked, components = d.generate_all(args.expected_contract_sha256)
    records = []
    for (component, role), (raw, proof) in generated.items():
        path = d.generated_path(component, role, components[component])
        d.need(d.verify_generated(path, component, role, args.expected_contract_sha256) == proof,
               "complete actual positive observer admission")
        inverse = raw.decode()
        for edit in reversed(proof["edits"]):
            d.need(inverse.count(edit["after"]) == edit["count"], "complete unambiguous source inverse")
            inverse = inverse.replace(edit["after"], edit["before"])
        original = components[component]["roles"][role]
        d.need(inverse.encode() == d.read(HERE.parent / components[component]["folder"] / original["file"],
                                        original["sha256"]), "all original worker bytes recovered")
        weakened, condition = weakened_predicate(raw)
        mutants = (("weakened-real-admission-predicate", weakened),
                   ("missing-final-source-byte", raw[:-1]),
                   ("unrecorded-observer-tail", raw + b"\nUNRECORDED_OBSERVER_CHANGE = True\n"),
                   ("original-independent-worker-in-place-of-combined", inverse.encode()))
        controls = []
        for name, changed in mutants:
            d.need(changed != raw, "actual complete observer corruption")
            try:
                d.verify_worker_bytes(changed, component, role, args.expected_contract_sha256)
            except ValueError as error:
                controls.append(dict(name=name, changed_source_sha256=d.sha(changed), refusal=str(error)))
            else:
                raise AssertionError("production complete observer admission accepted corruption: " + name)
        records.append(dict(component=component, role=role, original_sha256=original["sha256"],
            derived_sha256=d.sha(raw), whole_original_byte_inverse=True,
            protected_definition_count=len(proof["byte_identical_definitions"]),
            weakened_original_predicate=condition, production_refusals=controls))
    d.need(len(records) == 9 and sum(len(row["production_refusals"]) for row in records) == 36,
           "all nine complete original observers and thirty-six actual source refusals")
    result = dict(schema="heptatorch.integrated-activation1052.observer-controls.v1",
        status="PASS_COMPLETE_OBSERVER_SOURCE_CONTROLS_ONLY", qualification_contract_sha256=args.expected_contract_sha256,
        actual=locked["actual"], workers=records, complete_original_inverses=9, production_refusals=36,
        native_executed=False, Torch_executed=False, numerical_qualification_transferred=False,
        full_pytorch_rewrite_complete=False)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("x") as stream:
        json.dump(result, stream, sort_keys=True, indent=2)
        stream.write("\n")
    print(json.dumps(dict(status=result["status"], complete_original_inverses=9, production_refusals=36)), flush=True)


if __name__ == "__main__":
    main()
