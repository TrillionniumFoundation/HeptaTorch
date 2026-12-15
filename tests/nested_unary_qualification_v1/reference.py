#!/usr/bin/env python3
"""Collect fresh actual Torch coupled88, including two real backwards per shared leaf."""
import argparse
import gzip
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import sys
import traceback
import types

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
ORIGINAL = ROOT / "tests/typed_owned_sgd_options_v1/reference.py"
ORIGINAL_SHA = "bc8baff1e7469685e4ec4ebb9a80813e38a76c5f06eb1789ef2dc9af8277e765"
CUSTODY_SHA = "9648e86f93d7bce352e560d5111bf01c520a60105cc928f82da24836c65bd575"
CORE_SHA = "e69372ae94d2c646d00a33e31522a49180e201b8c3467b210ba628fc0b1a12f4"
BEFORE = b'            view=p.as_strided(spec["shape"],spec["strides"],0);view.backward(seed,retain_graph=True)\n'
AFTER = b'''            if sample["shared_leaf"]:
                for engine in sample["gradient_engines"][name]:
                    part=bytes.fromhex(spec["gradient_parts_raw16"][index][engine])
                    part_data=bytearray(b"\\x55\\x35"*(2*spec["count"]+1))
                    for at in range(spec["count"]):part_data[2*(1+2*at):2*(2+2*at)]=part[2*at:2*at+2]
                    part_seed=torch.frombuffer(part_data,dtype=p.dtype).as_strided(
                        spec["shape"],[2]+[1]*(spec["rank"]-1),1)
                    view=p.as_strided(spec["shape"],spec["strides"],0);view.backward(part_seed,retain_graph=True)
            else:
                view=p.as_strided(spec["shape"],spec["strides"],0);view.backward(seed,retain_graph=True)
'''


def need(ok, reason):
    if not ok:
        raise ValueError(reason)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def fact(raw):
    return dict(bytes=len(raw), sha256=sha(raw))


def load(path, name, pin=None):
    raw = path.read_bytes()
    need(pin is None or sha(raw) == pin, "entire fixed producer: " + str(path))
    spec = importlib.util.spec_from_file_location(name, path)
    value = importlib.util.module_from_spec(spec)
    sys.modules[name] = value
    spec.loader.exec_module(value)
    return value


def derive():
    original = ORIGINAL.read_bytes()
    need(sha(original) == ORIGINAL_SHA and original.count(BEFORE) == 1 and AFTER not in original,
         "entire original options reference and its one actual backward invocation")
    derived = original.replace(BEFORE, AFTER, 1)
    need(derived.count(AFTER) == 1 and derived.replace(AFTER, BEFORE, 1) == original,
         "complete reference inverse preserves all old event/state/value predicates")
    module = types.ModuleType("dual_options_shared_actual_reference")
    module.__file__ = str(ORIGINAL)
    sys.modules[module.__name__] = module
    exec(compile(derived, str(ORIGINAL) + ":explicit-shared-backwards", "exec",
                 dont_inherit=True, optimize=0), module.__dict__)
    proof = dict(original=fact(original), derived=fact(derived),
        complete_original_source_inverse=True,
        shared_leaf_uses_two_real_as_strided_backwards=True,
        all_original_event_state_value_and_lifetime_predicates_preserved=True,
        ordinary_cases_keep_the_original_single_backward=True,
        arithmetic_model_executed=False, original_source_modified=False)
    return module, original, derived, proof


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--wheel", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.dont_write_bytecode, "Python -I -B with assertions")
    args.output.mkdir(parents=True, exist_ok=False)
    fixtures = load(HERE / "cases.py", "dual_options_coupled_fixtures")
    reference, original, derived, proof = derive()
    (args.output / "original-options-reference.py").write_bytes(original)
    (args.output / "derived-options-reference.py").write_bytes(derived)
    custody_path = ROOT / "tests/typed_owned_sgd_captured_v1/custody.py"
    core_path = ROOT / "tests/typed_owned_sgd_weight_decay_v1/reference.py"
    custody = load(custody_path, "dual_options_actual_custody", CUSTODY_SHA)
    core = load(core_path, "dual_options_actual_snapshot", CORE_SHA)
    paths = [Path(__file__).resolve(), HERE / "cases.py", fixtures.ORIGINAL, ORIGINAL, custody_path, core_path]
    for name in ("OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS"):
        os.environ[name] = "1"
    os.environ["ATEN_CPU_CAPABILITY"] = "avx2"
    torch, helper, anchor, before, inputs, custody_proof = custody.actual(paths, args.wheel.absolute())
    reference.save(args.output / "installed-before.json", before)
    population = fixtures.cases()
    reference.save(args.output / "population.json", population)
    observations = args.output / "observations.jsonl.gz"
    summaries = []
    with gzip.open(observations, "wt") as stream:
        for index, sample in enumerate(population):
            try:
                row = reference.execute(torch, sample, fixtures, core)
            except BaseException:
                reference.save(args.output / "collector-error.json", dict(index=index, id=sample["id"],
                    completed_cases=len(summaries), traceback=traceback.format_exc()))
                raise
            need(row["witness_comparison_failures"] == 0, "all inherited actual operation witnesses agree")
            stream.write(json.dumps(row, sort_keys=True, separators=(",", ":"), allow_nan=False) + "\n")
            stream.flush()
            summaries.append(dict(id=sample["id"], engine_order=sample["engine_order"],
                shared_leaf=sample["shared_leaf"], events=len(row["events"]), step_calls=len(row["steps"]),
                exceptions=sum(step["error"] is not None for step in row["steps"]),
                original_gradients_unchanged=all(step["original_gradients_unchanged"] for step in row["steps"])))
            if (index + 1) % 8 == 0:
                print(json.dumps(dict(stage="actual-coupled-options", cases=index + 1)), flush=True)
    after = helper.installed_members(torch, anchor)
    reference.save(args.output / "installed-after.json", after)
    need(before == after and before["count"] == 12567, "all original official members unchanged")
    inputs.recheck()
    need(ORIGINAL.read_bytes() == original and (args.output / "derived-options-reference.py").read_bytes() == derived,
         "entire original and explicitly derived reference remain unchanged")
    need(len(summaries) == 88 and sum(row["events"] for row in summaries) == 1672
         and sum(row["step_calls"] for row in summaries) == 704
         and sum(row["exceptions"] for row in summaries) == 56,
         "entire actual coupled schedule and captured exception population")
    report = dict(schema="heptatorch.dual-options.coupled-actual-reference.v1",
        status="PASS_ACTUAL_TORCH_DUAL_OPTIONS_REFERENCE88", cases=88,
        population_sha256=fixtures.FROZEN_SHA256, coverage=fixtures.coverage(population),
        observations=fact(observations.read_bytes()), source_files={str(path.relative_to(ROOT)):sha(path.read_bytes()) for path in paths},
        reference_derivation=proof, custody_derivation=custody_proof,
        torch_version=str(torch.__version__), torch_git=torch.version.git_version,
        cpu_capability=torch.backends.cpu.get_cpu_capability(), wheel=custody.WHEEL,
        immutable_installed_members=before["count"], immutable_members_before_after_equal=True,
        exact_official_wheel_and_installed_members_verified=True,
        all_inputs_rechecked=dict(files=len(inputs.records), complete_bytes=sum(v["bytes"] for v in inputs.records.values()),
            wheel_bytes=sum(v["bytes"] for path,v in inputs.records.items() if path.endswith(".whl"))),
        actual_torch_executed=True, native_executed=False, arithmetic_model_executed=False,
        actual_cases=summaries, actual_exceptions=56, actual_step_calls=704,
        actual_two_backward_shared_leaf_trajectories=8, independent_reference_process=True,
        original_options320_population_replaced=False, full_pytorch_rewrite_complete=False,
        process=dict(argv=sys.orig_argv, executable=sys.executable, prefix=sys.prefix))
    reference.save(args.output / "report.json", report)
    print(json.dumps({key:report[key] for key in ("status", "cases", "actual_exceptions", "actual_step_calls")}), flush=True)


if __name__ == "__main__":
    main()
