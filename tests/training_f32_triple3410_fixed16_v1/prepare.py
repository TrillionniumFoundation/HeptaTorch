#!/usr/bin/env python3
"""Prepare a literal triple16 reference while preserving the complete original30 package."""
import argparse
import ast
import hashlib
import importlib.util
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
BASIS_INDEX = {"bytes": 4212, "sha256": "4ecfd11c6b2c89e3fb3a359339e6644efefd983c963b56e6a8fce834181252ac"}
PLAN = {"bytes": 63100, "sha256": "0e5ed387b6b411c7aea2a01b127f9a2e26738e3f391e8e48d44216a98ce3c6d1"}
POPULATION = {"bytes": 6266, "sha256": "2afb5cb714bd5e4eea04aa8f417b322d4846e51b667e8d43f6ec488e876006ec"}


def need(value, message):
    if not value:
        raise ValueError(message)


def pin(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def encoded(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()


def write(path, raw):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("xb") as stream:
        stream.write(raw)


def module(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    value = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(value)
    return value


def derive(raw, edits):
    text = raw.decode()
    for edit in edits:
        need(text.count(edit["before"]) == edit["count"], "whole original metadata anchor")
        text = text.replace(edit["before"], edit["after"])
    after = text.encode()
    restored = text
    for edit in reversed(edits):
        need(restored.count(edit["after"]) == edit["count"], "entire consumer inverse anchor")
        restored = restored.replace(edit["after"], edit["before"])
    need(restored.encode() == raw, "complete original consumer inverse")
    ast.parse(after)
    return after, {"original": pin(raw), "derived": pin(after), "edits": edits}


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--basis", type=Path, required=True)
    parser.add_argument("--literal-case", type=Path, required=True)
    parser.add_argument("--population-check", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    checker_raw = (HERE / "check.py").read_bytes()
    ast.parse(checker_raw)
    checker = module(HERE / "check.py", "triple_reference_source_admission")
    basis_raw = checker.read(args.basis / "source-index.json")
    need(pin(basis_raw) == BASIS_INDEX, "entire original30 reference manifest")
    original_index = json.loads(basis_raw)
    pins = dict(original_index["files"])
    pins["source-index.json"] = BASIS_INDEX
    need(len(pins) == 30 and checker.inventory(args.basis) == set(pins), "complete original30 inventory")
    originals = {name: checker.read(args.basis / name) for name in pins}
    need(all(pin(originals[name]) == wanted for name, wanted in pins.items()), "every original reference source byte")
    original = module(args.basis / "source-proof.py", "prepare_triple_original_reference_source")
    prior = original.verify(args.basis)
    need(prior["status"] == "PASS_SOURCE_ONLY" and prior["cases"] == 16 and prior["files"] == 30,
         "complete unchanged original reference admission")
    case_raw = checker.read(args.literal_case)
    population_raw = checker.read(args.population_check)
    need(pin(case_raw) == PLAN and pin(population_raw) == POPULATION, "whole original triple16 literal inputs")
    namespace = {}
    exec(compile(population_raw, str(args.population_check), "exec"), namespace)
    counts = namespace["population"](json.loads(case_raw))
    need(len(counts) == 16 and all(row["matmul_depth"] == 3 for row in counts.values()), "exact independent triple16 graphs")
    output = args.output.absolute()
    output.mkdir(parents=True, exist_ok=False)
    for name, raw in originals.items():
        write(output / "basis-reference" / name, raw)
    write(output / "code/check.py", checker_raw)
    write(output / "code/population.py", population_raw)
    edits = {
        "run.py": [
            dict(before="rankn-double-f32", after="rankn-triple-f32", count=1),
            dict(before="rankn-nonleaf-f32-fixed16-report.json", after="rankn-triple-f32-fixed16-report.json", count=1),
        ],
        "worker.py": [
            dict(before="rankn-double-f32", after="rankn-triple-f32", count=4),
            dict(before="rankn-nonleaf-f32-fixed16-report.json", after="rankn-triple-f32-fixed16-report.json", count=1),
            dict(before="all frozen independent double-matmul16 literal probes", after="all frozen independent triple-matmul16 literal probes", count=1),
        ],
    }
    current = dict(originals)
    changes = {}
    for name, changeset in edits.items():
        current[name], changes[name] = derive(originals[name], changeset)
    current["cases.json"] = case_raw
    definition = dict(
        schema="heptatorch.rankn-triple-f32-fixed16.complete-derivation.v1",
        basis_files=pins, literal_plan=PLAN, checker=pin(checker_raw),
        population_checker=POPULATION, changes=changes,
        expected_numeric_outputs_computed=False, reference_values_embedded=False,
        original30_basis_preserved=True, native_qualification=False,
    )
    definition_raw = encoded(definition)
    write(output / "code/definition.json", definition_raw)
    wrapper = (
        '"""Admit this complete reference30 capsule before any Torch import."""\n'
        'import hashlib,importlib.util\nfrom pathlib import Path\n'
        f'CHECK={pin(checker_raw)!r}\nDEFINITION={pin(definition_raw)!r}\n'
        'def verify(root):\n'
        ' root=Path(root);code=root.parent/"code"\n'
        ' for name,wanted in (("check.py",CHECK),("definition.json",DEFINITION)):\n'
        '  p=code/name\n'
        '  if not p.is_file() or p.is_symlink() or p.stat().st_nlink!=1:raise ValueError("ordinary pinned reference gate")\n'
        '  raw=p.read_bytes()\n'
        '  if dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())!=wanted:raise ValueError("whole pinned reference gate")\n'
        ' spec=importlib.util.spec_from_file_location("whole_triple_reference_gate",code/"check.py")\n'
        ' m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)\n'
        ' return m.verify(root)\n'
    ).encode()
    ast.parse(wrapper)
    current["source-proof.py"] = wrapper
    current.pop("source-index.json")
    for name, raw in current.items():
        write(output / "reference" / name, raw)
    index = dict(
        schema="heptatorch.rankn-triple-f32-fixed16.reference-source.v1", kind="reference",
        files={name: pin(raw) for name, raw in sorted(current.items())},
    )
    write(output / "reference/source-index.json", encoded(index))
    actual = module(output / "reference/source-proof.py", "prepared_whole_triple_reference_gate").verify(output / "reference")
    need(all(checker.read(args.basis / name) == raw for name, raw in originals.items()),
         "all whole original30 inputs unchanged")
    need(checker.read(args.literal_case) == case_raw and checker.read(args.population_check) == population_raw
         and checker.read(HERE / "check.py") == checker_raw, "all current preparation inputs unchanged")
    report = dict(
        schema="heptatorch.rankn-triple-f32-fixed16.preparation.v1",
        status="PASS_COMPLETE_REFERENCE_SOURCE_ONLY", source_admission=actual,
        whole_original_reference_admission=prior, definition=pin(definition_raw),
        source_index=pin(encoded(index)), literal_plan=PLAN,
        all_inputs_unchanged=True, Torch_executed=False, native_executed=False,
        numerically_qualified=False, full_pytorch_rewrite_complete=False,
    )
    write(output / "report.json", encoded(report))
    print(json.dumps({key: report[key] for key in ("status", "source_index", "literal_plan")}), flush=True)


if __name__ == "__main__":
    main()
