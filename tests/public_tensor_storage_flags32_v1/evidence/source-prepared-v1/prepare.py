#!/usr/bin/env python3
"""Prepare a separate flag-observed reference population; preserve the complete old reference source."""
import argparse
import ast
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def encode(value):
    return (json.dumps(value, indent=2, allow_nan=False) + "\n").encode()


def derive(before, changes):
    text = before.decode()
    records = []
    for old, new in changes:
        count = text.count(old)
        assert count > 0, old
        text = text.replace(old, new)
        records.append(dict(before=old, after=new, count=count))
    after = text.encode()
    for record in reversed(records):
        assert text.count(record["after"]) == record["count"], record["after"]
        text = text.replace(record["after"], record["before"])
    assert text.encode() == before
    ast.parse(after)
    return after, dict(basis=pin(before), derived=pin(after), edits=records)


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    if (ROOT / "original").is_dir():
        original = {p.name: p.read_bytes() for p in (ROOT / "original").iterdir()}
    else:
        frozen = ROOT.parents[1] / "source-package"
        original = {p.name.removeprefix("storage8-"): p.read_bytes() for p in frozen.glob("storage8-*")}
    old_index = original["source-index.json"]
    assert pin(old_index) == dict(bytes=4118, sha256="28cf56e8557089e832ddbe080449c5a1b1f060156f56061c24bd2c1ddb1db422")
    index = json.loads(old_index)["files"]
    assert set(original) == set(index) | {"source-index.json"} and len(original) == 30
    for name, expected in index.items():
        assert pin(original[name]) == expected
    files = dict(original)
    files.update({"storage8-" + name: raw for name, raw in original.items()})
    derivations = {}
    extension = (ROOT / "driver-extension.py").read_text()
    files["driver.py"], derivations["driver"] = derive(original["driver.py"], [
        ("def execute(torch,spec):", "def execute_base(torch,spec):"),
        ("    return row\n", "    return row\n" + extension),
    ])
    old_function = next(n for n in ast.parse(original["driver.py"]).body if isinstance(n, ast.FunctionDef) and n.name == "execute")
    new_function = next(n for n in ast.parse(files["driver.py"]).body if isinstance(n, ast.FunctionDef) and n.name == "execute_base")
    assert [ast.dump(n) for n in old_function.body] == [ast.dump(n) for n in new_function.body]

    files["collect.py"], derivations["collect"] = derive(original["collect.py"], [
        ("import torch\n", "import torch\n    import torch.utils.deterministic\n"),
        ("heptatorch.public-storage-reduction8.actual-fixed-reference.v1", "heptatorch.public-storage-flags32.actual-fixed-reference.v1"),
        ('D=T.module(HERE/"driver.py","independent_tensor_leaf_reference_driver",source["files"]["driver.py"])',
         'D=T.module(HERE/"driver.py","independent_tensor_leaf_reference_driver",source["files"]["driver.py"])\n        before_flags=D._flag_state(torch)\n        report["deterministic_state_before"]=before_flags'),
        ('        need(len(report["rows"])==specs["expected_case_count"]==8',
         '        report["deterministic_state_after"]=D._flag_state(torch)\n        need(report["deterministic_state_after"]==before_flags,"all original deterministic flags restored")\n        need(all(row["deterministic_state_restored"] and row["deterministic_state_stable"] for row in report["rows"]),"all per-case flag captures and restoration")\n        need(len(report["rows"])==specs["expected_case_count"]==32'),
        ('specs["expected_snapshot_count"]==24', 'specs["expected_snapshot_count"]==96'),
        ('"threads":torch.get_num_threads()}', '"threads":torch.get_num_threads(),"deterministic_state":D._flag_state(torch)}'),
        ("OBSERVED_FIXED_TORCH_MSE_STORAGE", "OBSERVED_FIXED_TORCH_MSE_STORAGE_FLAGS32"),
        ("mse-storage-report.json", "mse-storage-flags-report.json"),
    ])
    files["run.py"], derivations["run"] = derive(original["run.py"], [
        ("heptatorch.public-storage-reduction8.fixed-custody.v1", "heptatorch.public-storage-flags32.fixed-custody.v1"),
        ("mse-storage-report.json", "mse-storage-flags-report.json"),
        ("OBSERVED_FIXED_TORCH_MSE_STORAGE", "OBSERVED_FIXED_TORCH_MSE_STORAGE_FLAGS32"),
        ('plan["expected_case_count"]==8', 'plan["expected_case_count"]==32'),
        ('plan["expected_snapshot_count"]==24', 'plan["expected_snapshot_count"]==96'),
        ('            for name,value in observed["nodes"].items():',
         '            requested=dict(wanted["determinism"],warn_only=data["deterministic_state_before"]["warn_only"])\n            need(observed["determinism_before"]==observed["determinism_after"]==data["deterministic_state_before"]\n                 and observed["determinism_requested"]==observed["determinism_entered"]==observed["determinism_observed"]==requested\n                 and observed["deterministic_state_restored"] and observed["deterministic_state_stable"]\n                 and observed["deterministic_fill_requested"]==(wanted["determinism"]["algorithms"] and wanted["determinism"]["fill_uninitialized_memory"]),\n                 "entire declared and actually observed deterministic state, including restoration")\n            for name,value in observed["nodes"].items():'),
        ('        T.unchanged(provenance["inputs"]);T.unchanged(data["inputs"]);T.unchanged(inputs);T.unchanged(fixed_sources)',
         '        need(data["deterministic_state_before"]==data["deterministic_state_after"]==data["runtime_profile"]["deterministic_state"],"complete original state restored before custody recheck")\n        T.unchanged(provenance["inputs"]);T.unchanged(data["inputs"]);T.unchanged(inputs);T.unchanged(fixed_sources)'),
        ("PASS_FIXED_TORCH_MSE_STORAGE_AND_FULL_CUSTODY", "PASS_FIXED_TORCH_MSE_STORAGE_FLAGS32_AND_FULL_CUSTODY"),
        ('cases=8,snapshots=data["snapshots"]', 'cases=32,snapshots=data["snapshots"]'),
    ])
    checker = (ROOT / "source-check.py").read_bytes()
    files["check_source.py"], derivations["check_source"] = derive(original["check_source.py"], [
        (original["check_source.py"].decode(), checker.decode()),
    ])
    for stem in ("run", "collect", "driver", "check_source"):
        previous = json.loads(original[stem + "-inverse.json"])
        combined = dict(previous)
        combined["derived"] = pin(files[stem + ".py"])
        combined["edits"] = previous["edits"] + derivations[stem]["edits"]
        value = original["leaf-" + stem + ".py"].decode()
        for e in combined["edits"]:
            assert value.count(e["before"]) == e["count"]
            value = value.replace(e["before"], e["after"])
        assert value.encode() == files[stem + ".py"]
        for e in reversed(combined["edits"]):
            assert value.count(e["after"]) == e["count"]
            value = value.replace(e["after"], e["before"])
        assert value.encode() == original["leaf-" + stem + ".py"]
        files[stem + "-inverse.json"] = encode(combined)
    plan = json.loads(original["cases.json"])
    cases = []
    for algorithms in (False, True):
        for fill in (False, True):
            for old in plan["cases"]:
                cases.append(dict(old, index=len(cases), name="alg%d-fill%d-%s" % (algorithms, fill, old["name"]),
                                  original_index=old["index"], original_name=old["name"],
                                  determinism=dict(algorithms=algorithms, fill_uninitialized_memory=fill)))
    plan.update(schema="heptatorch.public-storage-flags32.population.v1", expected_case_count=32,
                expected_snapshot_count=96, original_population=pin(original["cases.json"]), cases=cases,
                original8_reference_unchanged=True, original8_expected_values_replaced=False)
    files["cases.json"] = encode(plan)
    files["storage32-derivations.json"] = encode(derivations)
    files["upstream-contract.json"] = (ROOT / "upstream-contract.json").read_bytes()
    files["README.md"] = b"""# Independent MSE Storage observations with both deterministic flags

This new 32-case population repeats each complete original Storage8 input under all four combinations of deterministic algorithms and deterministic uninitialized-memory filling. It records both flags and the warn-only setting before, during and after each complete ordinary Torch observation, restores the original state even if a case fails, and preserves all fourteen original Tensor fields including every Storage byte.

The exact original eight-case plan, its thirty-file source package, complete observer, all source inverses, fixed generation3 environment, original private lock and eleven provenance predicates remain intact. The existing eight-case reference and its six-pass/two-fail result are not overwritten. The new observations cannot recover the uncaptured flags of the historical process, and do not replace its expected bytes.

Source checks actually execute the unchanged original source gate, replay every complete old/new source inverse, exercise all Boolean state-restoration paths on success and error without Tensor arithmetic, and retain the old five rejection controls. The real reference worker still uses its original 1200-second budget, full before/after private custody, original process identity and complete stream checks, unchanged input verification and unchanged RNG checks.

The fixed upstream source shows that MSE builds its output geometry before resizing a reduction to a scalar, and that CPU empty/empty-strided deterministic filling requires both switches. Upstream identities and exact source links are in upstream-contract.json. This package preserves all newly observed tail bytes; it does not normalize them or manufacture expected values from HIA.

Run the source-only gate with python3 -I -S -B check_source.py --output /tmp/heptatorch-storage32-source/report.json. Actual fixed-Torch collection additionally requires the unchanged generation3 environment named in environment-identity.json and the original private lock. No native HIA, Storage, Owner14, full35 or complete PyTorch qualification is assigned by reference capture alone.
"""
    files.pop("source-index.json")
    source_index = encode(dict(schema="heptatorch.independent-reference.source-index.v1",
                               files={name: pin(raw) for name, raw in sorted(files.items())}))
    files["source-index.json"] = source_index
    args.output.mkdir(parents=True, exist_ok=False)
    for name, raw in sorted(files.items()):
        p = args.output / name
        with p.open("xb") as stream:
            stream.write(raw)
        p.chmod(0o644)
        assert p.read_bytes() == raw
    print(json.dumps(dict(status="PREPARED_INDEPENDENT_STORAGE32_FLAGS_SOURCE", files=len(files),
                         source_index=pin(source_index), cases=32, snapshots=96,
                         original_thirty_files_preserved=True, Tensor_observer_body_unchanged=True,
                         original8_reference_or_expectations_modified=False), sort_keys=True))


if __name__ == "__main__":
    main()
