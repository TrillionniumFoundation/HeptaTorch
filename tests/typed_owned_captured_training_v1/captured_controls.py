#!/usr/bin/env python3
"""Exercise the captured96 aggregator on retained raw records and private mutations."""
import argparse
import copy
import gzip
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import shutil
import sys
import time
import traceback
from types import ModuleType

ROOT = Path(__file__).resolve().parents[2]

def need(ok, message):
    if not ok:
        raise ValueError(message)

def identity(path):
    path = Path(path)
    need(path.is_file() and not path.is_symlink(), "ordinary input: " + str(path))
    sha, size = hashlib.sha256(), 0
    with path.open("rb") as stream:
        for raw in iter(lambda: stream.read(1 << 20), b""):
            sha.update(raw); size += len(raw)
    return dict(bytes=size, sha256=sha.hexdigest())

def module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    value = importlib.util.module_from_spec(spec); sys.modules[name] = value
    spec.loader.exec_module(value)
    return value

helper = module("captured_controls_helper", ROOT / "tests/typed_owned_captured_training_v1/captured_gates.py")
deriver = module("captured_controls_deriver", ROOT / "tests/typed_owned_captured_training_v1/derive.py")
body, proof = deriver.derive_owned()
owned = ModuleType("captured_controls_owned")
owned.__file__ = str(ROOT / "tests/typed_owned_captured_training_v1/derived_owned_gates.py")
exec(compile(body, owned.__file__, "exec", dont_inherit=True, optimize=0), owned.__dict__)

def evaluate(directory, changes=None, private=False, prefix=None):
    bound = {}
    def matches(path, pin):
        expected = {key: pin[key] for key in ("bytes", "sha256")}
        need(identity(path) == expected, "complete stable input: " + str(path))
        key = str(path)
        need(key not in bound or bound[key] == expected, "consistent input identity")
        bound[key] = expected
    def load(label, path):
        pin = identity(path)
        value = json.loads(Path(path).read_bytes())
        matches(path, pin)
        if changes and label in changes:
            value = copy.deepcopy(value)
            changes[label](value)
        return value
    started = time.monotonic()
    scope = helper.verify(directory, directory, helper.NATIVE, load, matches, identity, need, private, prefix, owned)
    for path, pin in list(bound.items()):
        matches(path, pin)
    return dict(scope=scope, files=len(bound), all_bound_inputs_rehashed=True,
                elapsed_seconds=time.monotonic() - started)

def mutate_file(path, raw):
    path.unlink()
    path.write_bytes(raw)

def census(root):
    return {str(path.relative_to(root)): identity(path) for path in sorted(root.rglob("*")) if path.is_file()}

def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode, "Python -I -S -B")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--evidence", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    evidence, output = args.evidence.resolve(strict=True), args.output.absolute()
    need(evidence != output and evidence not in output.parents and output not in evidence.parents,
         "control outputs are separate from every original evidence input")
    output.mkdir(parents=True, exist_ok=False)
    before = census(evidence)
    source_before = {str(ROOT / relative): identity(ROOT / relative) for relative in helper.PINS}
    original = json.loads((evidence / "captured-native96/report.json").read_text())
    first_id = original["cases"][0]["id"]
    positives = []
    positive = evaluate(evidence)
    positives.append(dict(status="PASS_CAPTURED96_AGGREGATE_HELPER", **positive))
    (output / "positive.json").write_text(json.dumps(positives[0], sort_keys=True, indent=2) + "\n")
    controls = []
    def reject(name, changes=None, directory=evidence, private=False, prefix=None):
        started = time.monotonic()
        try:
            evaluate(directory, changes, private, prefix)
        except (AssertionError, ValueError, KeyError, FileNotFoundError, OSError) as error:
            controls.append(dict(name=name, rejected=True, error_type=type(error).__name__, message=str(error),
                                 elapsed_seconds=time.monotonic() - started))
        else:
            raise AssertionError("negative control accepted: " + name)
    reject("incomplete_native_population", {"captured96-native": lambda value: value.update(complete96=False)})
    reject("wrong_native_image", {"captured96-native": lambda value: value["binary"].update(sha256="0" * 64)})
    reject("missing_native_case", {"captured96-native": lambda value: value["cases"].pop()})
    reject("wrong_actual_population", {"captured96-reference": lambda value: value.update(population_sha256="0" * 64)})
    reject("missing_reported_dependency", {"captured96-native": lambda value: value["dependencies"].pop("arena.py")})
    reject("changed_caught_exception_total", {"captured96-native": lambda value: value.update(caught_exceptions=71)})
    reject("wrong_private_environment", private=True, prefix="/unqualified/private-environment")
    reject("changed_official_member", {"captured96-installed-after": lambda value:
           value["members"][next(iter(value["members"]))].update(sha256="0" * 64)})
    reject("wrong_owner_replay_count", {"captured96-owner-replay": lambda value: value.update(owner_observations=23595)})
    mutations = output / "private-mutations"
    mutations.mkdir(exist_ok=False)
    for name in ("missing_case_owners", "missing_cas_block", "corrupt_cas_block",
                 "truncated_raw_transport", "changed_actual_step_effect", "extra_cas_block"):
        target = mutations / name
        shutil.copytree(evidence, target, copy_function=os.link)
        folder = target / "captured-native96" / first_id
        if name == "missing_case_owners":
            (folder / "owners.json").unlink()
        elif name in ("missing_cas_block", "corrupt_cas_block", "extra_cas_block"):
            owner = json.loads((folder / "owners.json").read_text())[0]
            cas = target / "captured-native96/owner-cas"
            manifest = json.loads((cas / "owners" / (owner["sha256"] + ".json")).read_text())
            block = cas / "blocks" / (manifest["blocks"][0] + ".gz")
            if name == "missing_cas_block":
                block.unlink()
            elif name == "corrupt_cas_block":
                data = bytearray(gzip.decompress(block.read_bytes())); data[0] ^= 1
                mutate_file(block, gzip.compress(bytes(data), mtime=0))
            else:
                (cas / "blocks" / ("0" * 64 + ".gz")).write_bytes(gzip.compress(b"extra", mtime=0))
        elif name == "truncated_raw_transport":
            path = folder / "transport/responses.frames.bin"
            mutate_file(path, path.read_bytes()[:-1])
        else:
            path = folder / "steps.json"
            value = json.loads(path.read_bytes())
            value[0]["parameter_version_deltas"]["bad"] = 1
            mutate_file(path, (json.dumps(value, sort_keys=True, indent=2) + "\n").encode())
        reject(name, directory=target)
    need(census(evidence) == before, "all original retained raw bytes unchanged after private mutations")
    need(all(identity(path) == pin for path, pin in source_before.items()), "all original producers unchanged")
    report = dict(schema="heptatorch.captured96.aggregate-controls.v1",
                  status="PASS_CAPTURED96_AGGREGATE_AND_REJECTION_CONTROLS",
                  helper=identity(Path(helper.__file__)), controls_script=identity(Path(__file__)),
                  owned_gate_derivation=proof, positive=positives[0], controls=controls,
                  rejection_controls=len(controls), all_controls_rejected=True,
                  original_raw_files=len(before), original_raw_bytes=sum(v["bytes"] for v in before.values()),
                  all_original_raw_and_producer_files_unchanged=True,
                  actual_torch_executed_this_check=False, actual_native_executed_this_check=False,
                  original_numerical_owner_or_reference_predicates_modified=False,
                  private_reference_qualified_by_this_check=False)
    (output / "controls.json").write_text(json.dumps(report, sort_keys=True, indent=2) + "\n")
    print(json.dumps({key: report[key] for key in ("status", "helper", "rejection_controls", "original_raw_files",
                                                "original_raw_bytes")}, sort_keys=True))

if __name__ == "__main__":
    main()
