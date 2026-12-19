#!/usr/bin/env python3
"""Verify the whole original Storage8 package and the explicit four-regime extension."""
import argparse
import ast
import hashlib
import importlib.util
import itertools
import json
from pathlib import Path
import stat
import subprocess
import sys
import types

HERE = Path(__file__).resolve().parent
ORIGINAL_INDEX = dict(bytes=4118, sha256="28cf56e8557089e832ddbe080449c5a1b1f060156f56061c24bd2c1ddb1db422")


def need(value, message):
    if not value:
        raise ValueError(message)


def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def save(path, raw):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("xb") as stream:
        stream.write(raw)
    path.chmod(0o644)


def encode(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()


def inverse(raw, before, record):
    need(pin(raw) == record["derived"] and pin(before) == record["basis"], "complete inverse endpoints")
    text = before.decode()
    for edit in record["edits"]:
        need(text.count(edit["before"]) == edit["count"], "entire counted forward edit")
        text = text.replace(edit["before"], edit["after"])
    need(text.encode() == raw, "whole derived source")
    for edit in reversed(record["edits"]):
        need(text.count(edit["after"]) == edit["count"], "entire counted reverse edit")
        text = text.replace(edit["after"], edit["before"])
    need(text.encode() == before, "whole original source recovered")


def load_driver(path):
    spec = importlib.util.spec_from_file_location("storage32_actual_driver_source", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def check_state_restoration(driver, cases):
    """Execute only the new state wrapper with a Boolean API model, never Tensor arithmetic."""
    original = driver.execute_base
    checked = 0
    try:
        for initial in itertools.product((False, True), repeat=3):
            for case in cases[::8]:
                for rejected in (False, True):
                    state = dict(zip(("algorithms", "warn_only", "fill_uninitialized_memory"), initial, strict=True))
                    fill = types.SimpleNamespace(fill_uninitialized_memory=state["fill_uninitialized_memory"])
                    def set_algorithms(value, *, warn_only):
                        state["algorithms"] = value
                        state["warn_only"] = warn_only
                    fake = types.SimpleNamespace(
                        are_deterministic_algorithms_enabled=lambda: state["algorithms"],
                        is_deterministic_algorithms_warn_only_enabled=lambda: state["warn_only"],
                        use_deterministic_algorithms=set_algorithms,
                        utils=types.SimpleNamespace(deterministic=fill))
                    def body(torch, spec):
                        need(driver._flag_state(torch) == dict(spec["determinism"], warn_only=initial[1]),
                             "configured state exists before entering the preserved body")
                        if rejected:
                            raise RuntimeError("intentional reference-observation failure")
                        return dict(name=spec["name"], spec=spec, status="PASS_COMPLETE_REFERENCE_OBSERVATION",
                                    node_order=[], nodes={}, snapshot_count=0, error=None)
                    driver.execute_base = body
                    result = driver.execute(fake, case)
                    expected = dict(zip(("algorithms", "warn_only", "fill_uninitialized_memory"), initial, strict=True))
                    need(driver._flag_state(fake) == expected and result["determinism_before"] == expected
                         and result["determinism_after"] == expected and result["deterministic_state_restored"],
                         "all initial flags restored on success and error")
                    need((result["status"] == "FAIL") == rejected, "failure remains an actual failure")
                    if not rejected:
                        need(result["deterministic_state_stable"], "stable complete configured state")
                    checked += 1
    finally:
        driver.execute_base = original
    need(checked == 64, "entire three-bit initial state / four-regime / success-error population")
    return checked


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "isolated source-only execution with assertions")
    args.output.parent.mkdir(parents=True, exist_ok=True)
    need(not args.output.exists(), "fresh source report")
    index_raw = (HERE / "source-index.json").read_bytes()
    index = json.loads(index_raw)["files"]
    need({p.name for p in HERE.iterdir()} == set(index) | {"source-index.json"}, "closed whole source package")
    raws, identities = {}, {}
    for name, wanted in index.items():
        p = HERE / name
        s = p.lstat()
        need(stat.S_ISREG(s.st_mode) and not p.is_symlink() and s.st_nlink == 1
             and stat.S_IMODE(s.st_mode) == 0o644, "ordinary single-link0644 source")
        raw = p.read_bytes()
        need(pin(raw) == wanted, "every complete frozen source member")
        identities[name] = (s.st_dev, s.st_ino, s.st_size, s.st_mode, s.st_mtime_ns, s.st_ctime_ns)
        raws[name] = raw
        if name.endswith(".py"):
            ast.parse(raw)
    original_raw = raws["storage8-source-index.json"]
    need(pin(original_raw) == ORIGINAL_INDEX, "complete immutable original Storage8 index")
    old = json.loads(original_raw)["files"]
    need(len(old) == 29, "entire original thirty-file package")
    original = {name: raws["storage8-" + name] for name in old}
    for name, want in old.items():
        need(pin(original[name]) == want, "all original Storage8 source bytes preserved")
    original["source-index.json"] = original_raw
    basis = args.output.parent / "original-storage8-source"
    basis.mkdir(exist_ok=False)
    for name, raw in original.items():
        save(basis / name, raw)
    old_report = args.output.parent / "original-storage8-source-report.json"
    command = [sys.executable, "-I", "-S", "-B", str(basis / "check_source.py"), "--output", str(old_report)]
    proc = subprocess.run(command, capture_output=True, timeout=120)
    save(args.output.parent / "original-source.stdout", proc.stdout)
    save(args.output.parent / "original-source.stderr", proc.stderr)
    need(proc.returncode == 0 and not proc.stderr, "actual entire original source checker succeeds")
    prior = json.loads(old_report.read_bytes())
    need(prior["status"] == "PASS_COMPLETE_MSE_STORAGE8_SOURCE_ONLY" and prior["source_count"] == 30
         and prior["cases"] == 8 and prior["snapshots"] == 24 and len(prior["negative_controls"]) == 5
         and len(prior["inverses"]) == 4 and len(prior["inherited_original_inverses"]) == 3,
         "all original complete source checks and controls actually executed")
    derivations = json.loads(raws["storage32-derivations.json"])
    for stem in ("run", "collect", "driver", "check_source"):
        inverse(raws[stem + ".py"], original[stem + ".py"], derivations[stem])
        inverse(raws[stem + ".py"], raws["leaf-" + stem + ".py"], json.loads(raws[stem + "-inverse.json"]))
    need(raws["observer.py"] == original["observer.py"] and raws["environment-identity.json"] == original["environment-identity.json"]
         and raws["generation3-binding.json"] == original["generation3-binding.json"], "whole observer, environment and original lock binding unchanged")
    old_plan = json.loads(original["cases.json"])
    plan = json.loads(raws["cases.json"])
    cases = plan["cases"]
    need(plan["original_population"] == pin(original["cases.json"]) and plan["original_tensor_fields"] == old_plan["original_tensor_fields"]
         and len(cases) == plan["expected_case_count"] == 32 and sum(c["expected_snapshot_count"] for c in cases)
         == plan["expected_snapshot_count"] == 96, "entire independent new population and fourteen original fields")
    combinations = [(a, f) for a in (False, True) for f in (False, True)]
    for i, case in enumerate(cases):
        base = old_plan["cases"][i % 8]
        regime = dict(algorithms=combinations[i // 8][0], fill_uninitialized_memory=combinations[i // 8][1])
        expected = dict(base, index=i, name="alg%d-fill%d-%s" % (*combinations[i // 8], base["name"]),
                        original_index=base["index"], original_name=base["name"], determinism=regime)
        need(case == expected, "each exact original input occurs once under every declared regime")
    driver = load_driver(HERE / "driver.py")
    state_checks = check_state_restoration(driver, cases)
    controls = []
    mutations = [("run", "before=custody.verify", "before=custody.SKIPPED"),
                 ("run", "T.unchanged(inputs)", "T.SKIPPED(inputs)"),
                 ("collect", "AUDIT==O.AUDIT", "AUDIT==SKIPPED"),
                 ("collect", "torch.equal(before_rng", "torch.SKIPPED(before_rng"),
                 ("driver", "functional.mse_loss", "functional.l1_loss"),
                 ("driver", "_set_flag_state(torch, before)", "_set_flag_state(torch, requested)"),
                 ("driver", "torch.are_deterministic_algorithms_enabled()", "False"),
                 ("driver", "torch.utils.deterministic.fill_uninitialized_memory,", "False,"),
                 ("run", "observed[\"deterministic_state_restored\"]", "True")]
    for stem, before, after in mutations:
        raw = raws[stem + ".py"]
        need(raw.count(before.encode()) == 1, "specific negative control mutation")
        damaged = raw.replace(before.encode(), after.encode(), 1)
        try:
            inverse(damaged, original[stem + ".py"], derivations[stem])
        except ValueError:
            controls.append(dict(target=stem, mutation=before, rejected=True))
        else:
            raise ValueError("modified source accepted")
    helps = []
    for name in ("run.py", "collect.py"):
        argv = [sys.executable, "-I", "-S", "-B", str(HERE / name), "--help"]
        child = subprocess.run(argv, capture_output=True, timeout=30)
        need(child.returncode == 0 and not child.stderr, "actual complete derived CLI")
        helps.append(dict(argv=argv, exit_code=child.returncode, stdout=pin(child.stdout), stderr=pin(child.stderr)))
    for name, identity in identities.items():
        p = HERE / name
        s = p.lstat()
        need((s.st_dev, s.st_ino, s.st_size, s.st_mode, s.st_mtime_ns, s.st_ctime_ns) == identity
             and p.read_bytes() == raws[name], "all whole source inputs unchanged")
    need("torch" not in sys.modules, "source-only checker does not import Torch")
    report = dict(schema="heptatorch.storage32.flags-source.v1", status="PASS_COMPLETE_STORAGE32_FLAGS_SOURCE_ONLY",
                  source_index=pin(index_raw), source_count=len(index) + 1, original_source_files=30,
                  original_source_report=pin(old_report.read_bytes()), original_source_process=dict(argv=command, exit_code=proc.returncode,
                  stdout=pin(proc.stdout), stderr=pin(proc.stderr)), original_source_checks=prior,
                  whole_inverses=derivations, original_five_controls_preserved=True, negative_controls=controls,
                  Boolean_state_transition_checks=state_checks, state_transition_model_only=True,
                  cases=32, snapshots=96, original_tensor_fields=14, cli=helps, Torch_executed=False,
                  native_executed=False, original8_expected_values_modified=False, numeric_qualification_granted=False,
                  whole_PyTorch_rewrite_complete=False, all_inputs_unchanged=True)
    save(args.output, encode(report))
    print(json.dumps({k: report[k] for k in ("status", "source_count", "cases", "snapshots", "Boolean_state_transition_checks")}, sort_keys=True))


if __name__ == "__main__":
    main()
