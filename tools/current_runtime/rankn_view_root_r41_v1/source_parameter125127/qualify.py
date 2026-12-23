#!/usr/bin/env python3
"""Version one original source33 parameter gate; retain every other result."""
from __future__ import annotations
import argparse
import hashlib
import json
import os
from pathlib import Path
import stat
import sys
import traceback
import types

BINDING_SHA256 = "fabda8ada75733799f99800d6332d102a4948f22772cacbeb8ec722937a72ce4"


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def physical9(row):
    return [row.st_dev, row.st_ino, row.st_mode, row.st_nlink, row.st_uid,
            row.st_gid, row.st_size, row.st_mtime_ns, row.st_ctime_ns]


def require(value, message):
    if not value:
        raise ValueError(message)


def encoded(value):
    return (json.dumps(value, sort_keys=True, indent=2) + "\n").encode()


def save(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("xb") as stream:
        stream.write(encoded(value))


class Inputs:
    def __init__(self):
        self.records = {}

    def bind(self, path, expected=None):
        path = Path(path).absolute()
        before = path.lstat()
        require(path.resolve(strict=True) == path and stat.S_ISREG(before.st_mode)
                and before.st_nlink == 1, "one physical source entity: " + str(path))
        raw = path.read_bytes()
        after = path.lstat()
        require(physical9(before) == physical9(after), "input changed during read")
        value = dict(bytes=len(raw), sha256=sha(raw),
                     mode=stat.S_IMODE(after.st_mode), physical9=physical9(after))
        require(expected is None or value["sha256"] == expected, "fixed input SHA: " + str(path))
        require(str(path) not in self.records or self.records[str(path)] == value,
                "previous input changed: " + str(path))
        self.records[str(path)] = value
        return raw

    def pinned(self, path, pin):
        raw = self.bind(path, pin["sha256"])
        require(len(raw) == pin["bytes"], "complete fixed input size: " + str(path))
        return raw

    def recheck(self):
        for path, pin in list(self.records.items()):
            self.pinned(Path(path), pin)


def module(logical_path, raw, name, physical_source=None):
    result = types.ModuleType(name)
    # Preserve the unchanged package-relative imports while tracebacks identify
    # the actual derived source file. The mapping is explicit in the report.
    result.__file__ = str(logical_path)
    sys.modules[name] = result
    exec(compile(raw, str(physical_source or logical_path), "exec",
                 dont_inherit=True, optimize=0), result.__dict__)
    return result


def derive(raw, row):
    require(len(raw) == row["before"]["bytes"] and sha(raw) == row["before"]["sha256"],
            "whole original adapter source")
    changed = raw
    for edit in row["edits"]:
        before, after = edit["before"].encode(), edit["after"].encode()
        require(changed.count(before) == 1 and after not in changed,
                "one explicit full-source binding site")
        changed = changed.replace(before, after, 1)
    require(len(changed) == row["after"]["bytes"] and sha(changed) == row["after"]["sha256"],
            "fixed entire derived source")
    restored = changed
    for edit in reversed(row["edits"]):
        before, after = edit["before"].encode(), edit["after"].encode()
        require(restored.count(after) == 1, "one inverse source binding site")
        restored = restored.replace(after, before, 1)
    require(restored == raw, "every original byte and predicate restored")
    return changed


def prepare(consumer, native, output, binding, inputs):
    here = Path(__file__).absolute().parent
    helper_path = here / "entry_domains.py"
    helper = inputs.pinned(helper_path, binding["entry_domains"])
    H = module(helper_path, helper, "_root64_parameter_current_domains")
    source = inputs.pinned(native / "runtime.hepta", binding["source"])
    inputs.pinned(native / "heptatorch", binding["native"])
    inputs.pinned(native / "manifest.json", binding["manifest"])
    canonical = inputs.pinned(consumer / "tools/current_runtime/source/runtime.hepta",
                              binding["canonical"])
    physical = {}
    logical = {}
    for name, row in binding["adapters"].items():
        path = consumer / row["path"]
        original = inputs.pinned(path, row["before"])
        changed = derive(original, row)
        for suffix, raw in (("before", original), ("current", changed)):
            dest = output / (name + "-" + suffix + ".py")
            with dest.open("xb") as stream:
                stream.write(raw)
            inputs.bind(dest, sha(raw))
        physical[name] = output / (name + "-current.py")
        logical[name] = path
    basis = logical["parameter"].parent
    api_path = basis / "basis-commands/api.py"
    API = module(api_path, inputs.bind(api_path), "_root64_parameter_original_api")
    API.load(inputs.bind)
    E = module(logical["entry"], inputs.bind(physical["entry"]),
               "_root64_parameter_entry", physical["entry"])
    E.CURRENT_PARAMETER_ENTRY_GUARD = H.prove
    E.CURRENT_PARAMETER_INITIALIZER = H.prove_initializer
    F = module(logical["parameter"], inputs.bind(physical["parameter"]),
               "_root64_parameter_domain", physical["parameter"])
    F.CURRENT_PARAMETER_ENTRY = E
    F.CURRENT_UNARY57_DOMAIN = H.prove_unary57
    F.CHECKPOINTS = {}
    SP = module(logical["policy"], inputs.bind(physical["policy"]),
                "_root64_parameter_policy", physical["policy"])
    SP.CURRENT_PARAMETER_DOMAIN = F
    PF = module(logical["preflight"], inputs.bind(physical["preflight"]),
                "_root64_parameter_source33", physical["preflight"])
    PF.CURRENT_PARAMETER_POLICY = SP
    return H, API, F, PF, source, canonical, physical, logical


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--consumer", required=True, type=Path)
    parser.add_argument("--native", required=True, type=Path)
    parser.add_argument("--baseline", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    require(__debug__ and not sys.flags.optimize and sys.flags.isolated,
            "all predicates active under isolated Python")
    consumer, native, baseline, output = args.consumer, args.native, args.baseline, args.output
    require(all(p.is_absolute() for p in (consumer, native, baseline, output)),
            "absolute consumer, native, baseline and fresh output paths")
    require(consumer.resolve(strict=True) == consumer and native.resolve(strict=True) == native,
            "physical original consumer and cold product directory")
    require(not output.is_relative_to(consumer) and not output.is_relative_to(native),
            "evidence outside accepted input trees")
    output.mkdir(parents=True, exist_ok=False)
    inputs = Inputs()
    here = Path(__file__).absolute().parent
    self_raw = inputs.bind(Path(__file__).absolute())
    binding_raw = inputs.bind(here / "BINDING.json", BINDING_SHA256)
    binding = json.loads(binding_raw)
    require(binding["schema"] == "heptatorch.root64.original125127.source-binding.v1",
            "explicit parameter source adapter schema")
    baseline_raw = inputs.pinned(baseline, binding["baseline"])
    previous = json.loads(baseline_raw)
    require(previous["status"] == "FAIL_SOURCE_PREFLIGHT"
            and len(previous["stages"]) == 33 and len(previous["failures"]) == 19,
            "complete fixed original14/19 source gate")
    for path, pin in previous["inputs"].items():
        raw = inputs.pinned(Path(path), pin)
        if "mode" in pin:
            require(inputs.records[path]["mode"] == pin["mode"], "original input mode")
    initial = dict(inputs.records)
    save(output / "baseline-inputs-before.json", initial)
    report = dict(schema="heptatorch.root64.original125127.source33-qualification.v1",
                  status="RUNNING", consumer=str(consumer), native=str(native),
                  baseline=str(baseline), output=str(output), argv=list(sys.orig_argv),
                  original_consumer_files_modified=False, numerical_qualification=False,
                  default_promotion_qualified=False, full_pytorch_rewrite_complete=False)
    exit_code = 2
    try:
        H, API, F, PF, source, canonical, physical, logical = prepare(
            consumer, native, output, binding, inputs)
        runtime_path = consumer / "tools/current_runtime/successor_admission/runtime.py"
        runtime = module(runtime_path, inputs.bind(runtime_path), "_root64_parameter_runtime")
        profile = runtime.profile(inputs.bind)
        require(Path(profile["build_directory"]) == native
                and profile["source_sha256"] == binding["source"]["sha256"]
                and profile["native_sha256"] == binding["native"]["sha256"],
                "same physical cold product bound by unchanged original consumer")
        normalized, proof = F.prove(source, canonical, inputs.bind)
        require(proof["status"] == "PASS_EXPLICIT_ORIGINAL125127_SOURCE_DOMAIN_ONLY",
                "complete original parameter source predicates")
        save(output / "parameter-proof.json", proof)
        prior_argv = list(sys.argv)
        try:
            sys.argv = [str(physical["preflight"]), "--output", str(output / "source33")]
            returned = PF.main()
        finally:
            sys.argv[:] = prior_argv
        current_path = output / "source33/report.json"
        current_raw = current_path.read_bytes()
        current = json.loads(current_raw)
        stage = "actual-successor-original125-127-parameter-policy"
        require(int(returned) == 1 and current["status"] == "FAIL_SOURCE_PREFLIGHT",
                "complete source gate still reports the remaining failures")
        require(current["failures"] == [name for name in previous["failures"] if name != stage],
                "only the parameter stage changes outcome")
        require([row["name"] for row in current["stages"]]
                == [row["name"] for row in previous["stages"]],
                "all33 original stage names and ordering retained")
        require(sum(row["status"] == "PASS_SOURCE_ADMISSION_ONLY" for row in current["stages"]) == 15
                and len(current["failures"]) == 18, "exact15/18 current source result")
        for name in ("source_sha256", "native_sha256", "original_case_count",
                     "original_group_count", "mandatory_f64_cases", "mandatory_f64_sessions"):
            require(current[name] == previous[name], "unchanged original population and product")
        require(set(current["inputs"]) <= set(inputs.records), "every newly accepted input was bound before use")
        for path, pin in current["inputs"].items():
            known = inputs.records[path]
            require(known["bytes"] == pin["bytes"] and known["sha256"] == pin["sha256"]
                    and ("mode" not in pin or known["mode"] == pin["mode"]),
                    "complete current original input identity")
        inputs.recheck()
        save(output / "inputs-after.json", inputs.records)
        report.update(status="PASS_PARAMETER_SOURCE_GATE_OTHER18_HELD",
                      source33_return_code=int(returned), source_gate_complete=False,
                      before=dict(passed=14, failed=19, report=binding["baseline"]),
                      after=dict(passed=15, failed=18, report=dict(bytes=len(current_raw), sha256=sha(current_raw))),
                      changed_stage=stage, all_other_stage_outcomes_preserved=True,
                      parameter_source_proof=dict(bytes=(output / "parameter-proof.json").stat().st_size,
                                                  sha256=sha((output / "parameter-proof.json").read_bytes())),
                      binding=dict(bytes=len(binding_raw), sha256=sha(binding_raw)),
                      complete_original_byte_inverses=True,
                      derived_source_paths={name:str(path) for name,path in physical.items()},
                      unchanged_logical_package_paths={name:str(path) for name,path in logical.items()},
                      actual_source_sha256=sha(source), canonical_source_sha256=sha(canonical),
                      normalized_inner_sha256=sha(normalized), all_inputs_unchanged=True,
                      original_baseline_inputs=len(initial), total_bound_inputs=len(inputs.records),
                      inputs_after=dict(bytes=(output / "inputs-after.json").stat().st_size,
                                        sha256=sha((output / "inputs-after.json").read_bytes())),
                      original33_native_or_reference_execution_performed=False)
        # Deliberately preserve the full source gate's failing exit status.
        exit_code = int(returned)
    except Exception:
        report.update(status="FAIL_SOURCE_ADAPTER", error=traceback.format_exc())
        save(output / "inputs-on-failure.json", inputs.records)
    save(output / "report.json", report)
    print(json.dumps({key:report[key] for key in
                      ("status", "numerical_qualification", "default_promotion_qualified")}), flush=True)
    return exit_code


if __name__ == "__main__":
    raise SystemExit(main())
