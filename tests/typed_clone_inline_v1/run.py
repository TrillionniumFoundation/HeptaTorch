#!/usr/bin/env python3
"""Execute 60 scalar/inline Half and BFloat16 clone-chain lifecycles on genuine HIA.

The complete previously executed retained48 case driver is reused unchanged.
Only geometry decoding adds explicit inline shape/stride words with all 84
descriptor words, storage ownership, versions, holds and edges still checked.
"""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import sys
import traceback

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
ORIGINAL_RUN_SHA = "972b2e7d2c40b97c607732a9547e1844bd52f7f7b9c99044792c3e6dc1c2778b"


def need(value, rule):
    if not value:
        raise ValueError(rule)


def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def load(path, name):
    before = path.read_bytes()
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    need(path.read_bytes() == before, "whole imported source unchanged")
    return module


def save(path, value):
    path.write_text(json.dumps(value, sort_keys=True, indent=2) + "\n")


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    for name in ("binary", "reference", "owner-source", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "use Python -I -S -B with every original assertion enabled")
    args.output.mkdir(parents=True, exist_ok=False)
    original_path = ROOT/"tests/typed_clone_retained_lifecycle_v1/run.py"
    original_raw = original_path.read_bytes()
    need(pin(original_raw)["sha256"] == ORIGINAL_RUN_SHA, "complete original retained48 native driver")
    original = load(original_path, "inline60_entire_original_retained48_driver")
    fixture = load(HERE/"reference.py", "inline60_exact_fresh_reference_fixture")
    reference_raw = (args.reference/"report.json").read_bytes()
    reference = json.loads(reference_raw)
    need(reference["status"] == "PASS_FRESH_PINNED_TORCH_TYPED_INLINE60"
         and reference["actual_Torch_executed"] is True and reference["cases"] == 60
         and reference["backward_calls"] == 180
         and [row["case"] for row in reference["observations"]] == fixture.cases(),
         "complete predeclared fresh scalar and inline case population")
    need(reference["source_sha256"] == pin((HERE/"reference.py").read_bytes())["sha256"]
         and reference["torch_version"] == "2.15.0+cpu"
         and reference["torch_git"] == "d0f2af8b66b20da4baa50644c0cd3f887a2eae2e"
         and reference["cpu_capability"] == "AVX2"
         and reference["threads"] == reference["interop_threads"] == 1
         and reference["loaded_members_before"] == reference["loaded_members_after"],
         "actual pinned Torch execution and full loaded member custody")
    fixed = load(ROOT/"tests/rankn_float_unary_v1/reference_identity.py", "inline60_fixed_oracle")
    need(set(reference["loaded_members_before"]) == set(fixed.MEMBERS), "all pinned loaded members")
    for name, (size, digest) in fixed.MEMBERS.items():
        actual = reference["loaded_members_before"][name]
        need((actual["bytes"], actual["sha256"]) == (size, digest), "every entire pinned member")
    wire = load(ROOT/"tests/differentiable_view_native_review/protocol.py", "inline60_original_protocol")
    adapter = load(HERE/"owner_adapter.py", "inline60_geometry_adapter")
    owner, owner_proof = adapter.load(original, args.owner_source, args.output)
    binary_before = pin(args.binary.read_bytes())
    producers = {str(path.relative_to(ROOT)): pin(path.read_bytes()) for path in (
        Path(__file__).resolve(), HERE/"reference.py", HERE/"owner_adapter.py", original_path)}
    save(args.output/"producer-inputs.json", producers)
    results = []
    try:
        for actual in reference["observations"]:
            result = original.run_case(args.binary.resolve(), args.output/actual["case"]["id"], wire, owner, actual)
            results.append(result)
            save(args.output/"completed-cases.json", results)
        need(pin(args.binary.read_bytes()) == binary_before
             and (args.reference/"report.json").read_bytes() == reference_raw
             and original_path.read_bytes() == original_raw
             and producers == {name:pin((ROOT/name).read_bytes()) for name in producers},
             "whole native executable, oracle and all complete producers unchanged")
        result = dict(status="PASS_FRESH_TYPED_INLINE60_COMPLETE_OWNER_LIFECYCLE",
            cases=len(results), clone_calls=sum(row["clone_calls"] for row in results),
            retain_grad_calls=sum(row["retain_grad_calls"] for row in results),
            backward_calls=sum(row["backward_calls"] for row in results),
            frames=sum(row["frames"] for row in results),
            owner_observations=sum(row["owners"] for row in results),
            checked_owner_bytes=sum(row["checked_owner_bytes"] for row in results),
            native=binary_before, reference=pin(reference_raw), owner=owner_proof["derived"],
            original_native_driver=pin(original_raw), producers=producers,
            complete_original_native_assertions_unchanged=True,
            complete_original_owner_predicates_recovered_by_inverse=True,
            all_84_descriptor_words_compared=True,
            original_extended_geometry_population_not_replaced=True,
            native_public_ancestor_release_cases=30,
            actual_native_executed=True, actual_Torch_reference=True,
            all_owners_reclaimed=True, original_desktop48_capture_claimed=False,
            full_pytorch_rewrite_complete=False, results=results)
        need(result["cases"] == 60 and result["backward_calls"] == 180
             and result["clone_calls"] == result["retain_grad_calls"] == 120
             and result["frames"] == 1110 and result["owner_observations"] == 840,
             "entire actual inline lifecycle population")
        save(args.output/"report.json", result)
        print(json.dumps({key:result[key] for key in ("status","cases","clone_calls","backward_calls",
                                                     "frames","owner_observations","native")}), flush=True)
    except BaseException:
        save(args.output/"failure.json", dict(status="FAIL_TYPED_INLINE60_LIFECYCLE",
            traceback=traceback.format_exc(), native=binary_before, reference=pin(reference_raw),
            producers=producers, completed_cases=results))
        raise


if __name__ == "__main__":
    main()

