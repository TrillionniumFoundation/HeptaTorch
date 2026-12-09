#!/usr/bin/env python3
"""Exercise immutable fixture admission and exact preparer inverse without native or Torch."""
import argparse
import copy
import hashlib
import json
import os
from pathlib import Path
import sys
import types

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
PINS = {
    "validation_inputs.py": "24ce4627ea27fbf4d299d71676a7e3253e5571ad9a77c301b55fe63c3b091c8a",
    "frozen-validation-tree.json": "95f8b75a195b26c0cdb046d7eaa1b9f440d20e3c437b9fea9b067d5e7adac3fd",
    "prepare_complete.py": "a01fd13a3f71d4d8a50804db045f0169e45ce1eb316ae524ad933450db83fec2",
    "prepare_with_fixtures.py": "51d71578e7189958b815dc85c88b2cda35df01564b6bda2df0abe20f54379bbb",
    "fixtures-derivation.json": "b5f7de03cf734539a5a1389b69d62de959124e307ca974553e06d1a4b7d29cc2",
    "profile.py": "6f29b2e1b1764748808d56d115bdda10782aff5040343f006468ae23f8d1cc55",
}
REWRITE = "0b6f850c729e807ae05462b9cbeedef384db9ee0bb09ff40f6c74e1fd9a2f4df"


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def need(value, message):
    if not value:
        raise ValueError("fixed fixture controls: " + message)


def module(path, raw, role):
    result = types.ModuleType(role)
    result.__file__ = str(path)
    sys.modules[role] = result
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), result.__dict__)
    return result


def verify_derivation(original, candidate, claim, rewrite):
    need(sha(original) == PINS["prepare_complete.py"], "complete immutable parent preparer")
    need(claim["schema"] == "heptatorch.successor.complete-fixed-fixture-preparation-derivation.v1"
         and claim["original_path"] == "tools/current_runtime/successor_admission/prepare_complete.py"
         and claim["original_sha256"] == sha(original)
         and claim["validation_helper_sha256"] == PINS["validation_inputs.py"]
         and claim["numerical_qualification_transferred"] is False,
         "precise source-only fixture derivation identity")
    derived, proof = rewrite.derive(original, claim["proof"]["replacements"], ["prepare", "main"])
    need(candidate == derived and sha(candidate) == claim["derived_sha256"]
         and claim["proof"] == proof and proof["whole_file_inverse_exact"] is True,
         "all complete bytes and unchanged definitions match the independently reconstructed inverse")
    return proof


def run(source, output):
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "isolated source-only process")
    source, output = Path(source).absolute(), Path(output).absolute()
    need(output.resolve() == output and not output.exists(), "new physical source-control output")
    output.mkdir(parents=True)
    raw = {name:(HERE / name).read_bytes() for name in PINS}
    for name, digest in PINS.items():
        need(sha(raw[name]) == digest, "entire fixed admission source: " + name)
    common = module(HERE / "profile.py", raw["profile.py"], "fixture_controls_common")
    inputs = common.Inputs()
    inputs.bind(Path(__file__).resolve())
    for name, digest in PINS.items():
        inputs.bind(HERE / name, digest)
    path = ROOT / "tools/current_runtime/canonical933_admission/rewrite.py"
    rewrite = module(path, inputs.bind(path, REWRITE), "fixture_controls_rewrite")
    lib = module(HERE / "validation_inputs.py", raw["validation_inputs.py"], "fixture_controls_production")
    manifest = json.loads(raw["frozen-validation-tree.json"])
    claim = json.loads(raw["fixtures-derivation.json"])
    proof = verify_derivation(raw["prepare_complete.py"], raw["prepare_with_fixtures.py"], claim, rewrite)
    files, matched, inventory = lib.inventory(source, inputs.bind)
    need(not inventory["missing"] and not inventory["mismatched"] and len(matched) == 2829,
         "positive complete immutable source input inventory")
    rows = []

    def reject(name, action):
        try:
            action()
        except (ValueError, OSError) as error:
            rows.append(dict(name=name, rejected=True, type=type(error).__name__, message=str(error)))
        else:
            raise ValueError("mutant was accepted: " + name)

    def manifest_mutant(name, change):
        value = copy.deepcopy(manifest)
        change(value)
        reject(name, lambda: lib.verify_manifest(value))

    manifest_mutant("wrong-commit", lambda v: v.update(commit="0" * 40))
    manifest_mutant("wrong-repository", lambda v: v.update(repository="example/other"))
    manifest_mutant("wrong-root-tree", lambda v: v.update(validation_tree_sha1="0" * 40))
    first_blob = next(i for i, row in enumerate(manifest["entries"]) if row["type"] == "blob")
    first_tree = next(i for i, row in enumerate(manifest["entries"]) if row["type"] == "tree")
    manifest_mutant("missing-blob", lambda v: v["entries"].pop(first_blob))
    manifest_mutant("missing-parent-tree", lambda v: v["entries"].pop(first_tree))
    manifest_mutant("duplicate-path", lambda v: v["entries"].append(copy.deepcopy(v["entries"][first_blob])))
    manifest_mutant("wrong-blob-object", lambda v: v["entries"][first_blob].update(sha="0" * 40))
    manifest_mutant("wrong-blob-size", lambda v: v["entries"][first_blob].update(size=v["entries"][first_blob]["size"] + 1))
    manifest_mutant("wrong-blob-mode", lambda v: v["entries"][first_blob].update(mode="100755" if v["entries"][first_blob]["mode"] == "100644" else "100644"))
    manifest_mutant("symlink-blob-mode", lambda v: v["entries"][first_blob].update(mode="120000"))
    manifest_mutant("absolute-path", lambda v: v["entries"][first_blob].update(path="/" + v["entries"][first_blob]["path"]))
    manifest_mutant("traversal-path", lambda v: v["entries"][first_blob].update(path="../" + v["entries"][first_blob]["path"]))
    reject("changed-preparer-byte", lambda: verify_derivation(raw["prepare_complete.py"], raw["prepare_with_fixtures.py"] + b"\n", claim, rewrite))
    changed = copy.deepcopy(claim)
    changed["proof"]["replacements"][0]["count"] += 1
    reject("changed-inverse-cardinality", lambda: verify_derivation(raw["prepare_complete.py"], raw["prepare_with_fixtures.py"], changed, rewrite))
    changed = copy.deepcopy(claim)
    changed["proof"]["unchanged_definition_sha256"]["need"] = "0" * 64
    reject("changed-unchanged-definition-proof", lambda: verify_derivation(raw["prepare_complete.py"], raw["prepare_with_fixtures.py"], changed, rewrite))
    changed = copy.deepcopy(claim)
    changed["numerical_qualification_transferred"] = True
    reject("numerical-pass-transfer", lambda: verify_derivation(raw["prepare_complete.py"], raw["prepare_with_fixtures.py"], changed, rewrite))

    local = output / "physical"
    local.mkdir()
    original = local / "file"
    original.write_bytes(b"immutable physical control\n")
    alias = local / "link"
    alias.symlink_to(original)
    reject("physical-symlink", lambda: lib.stable(alias))
    hard = local / "hard"
    os.link(original, hard)
    reject("physical-hardlink", lambda: lib.stable(hard))
    hard.unlink()
    lib.stable(original)
    reject("missing-physical-file", lambda: lib.stable(local / "missing"))

    empty = output / "empty-source"
    empty.mkdir()
    destination = output / "empty-candidate"
    destination.mkdir()
    reject("incomplete-full-fixture-source", lambda: lib.materialize(empty, destination, inputs.bind, {}))
    first = min(files)
    bad = output / "conflicting-candidate"
    target = bad / "validation" / first
    target.parent.mkdir(parents=True)
    target.write_bytes(b"wrong existing immutable fixture\n")
    reject("existing-candidate-byte-mismatch", lambda: lib.materialize(source, bad, inputs.bind, {}))
    symbolic = output / "symlink-candidate"
    target = symbolic / "validation" / first
    target.parent.mkdir(parents=True)
    target.symlink_to(source / first)
    reject("existing-candidate-symlink", lambda: lib.materialize(source, symbolic, inputs.bind, {}))
    inputs.recheck()
    report = dict(schema="heptatorch.successor.fixed-fixture-negative-controls.v1",
        status="PASS_SOURCE_AND_FIXTURE_CONTROLS_ONLY", controls=len(rows), rejected=len(rows), rows=rows,
        complete_positive_files=2829, complete_positive_bytes=708963896,
        actual_preparer_inverse=proof, immutable_inventory=inventory, inputs=inputs.records,
        native_executed=False, Torch_executed=False, numerical_qualification_transferred=False,
        historical_report_statuses_credited=False, full_pytorch_rewrite_complete=False)
    path = output / "report.json"
    with path.open("x") as stream:
        stream.write(json.dumps(report, sort_keys=True, indent=2, allow_nan=False) + "\n")
    return dict(status=report["status"], controls=len(rows), rejected=len(rows),
                report_sha256=sha(path.read_bytes()))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--fixture-source", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    print(json.dumps(run(args.fixture_source, args.output), sort_keys=True), flush=True)


if __name__ == "__main__":
    main()
