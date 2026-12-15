#!/usr/bin/env python3
"""Join all seven original resource cases with both complete physical2019 build admissions."""
import argparse
import hashlib
import json
from pathlib import Path
import stat
import sys
import types

SOURCE = "0fe1797f90f92ea68f64faf1b635b0972cf518cc8cb9cf1981cb370df2fb4eb6"
IMAGE = "babf7da52f792343832492dd0e0134bf879a04d29e268cc67dcc3d630268584c"
SOURCE_VERIFIER_SHA = "bcfd30c598e6e328b595c93047ffab6c989720a3fd9417c5027a0eaad9223724"

def need(ok, message):
    if not ok: raise ValueError(message)

def read(path):
    path = Path(path)
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode), "ordinary complete evidence file")
    raw = path.read_bytes()
    fields = lambda s: (s.st_dev, s.st_ino, s.st_mode, s.st_size, s.st_mtime_ns, s.st_ctime_ns)
    need(fields(before) == fields(path.lstat()) and len(raw) == before.st_size,
         "complete evidence file unchanged while read")
    return raw

def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())

def module(path, name, bind, pin=None):
    raw = bind(path, pin)
    loaded = types.ModuleType(name)
    loaded.__file__ = str(path)
    sys.modules[name] = loaded
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), loaded.__dict__)
    return loaded

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, required=True)
    parser.add_argument("--repository", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "isolated complete-result verification")
    root, repository = args.root.resolve(strict=True), args.repository.resolve(strict=True)
    seen = {}
    def raw(relative):
        value = read(root / relative)
        need(relative not in seen or value == seen[relative], "complete actual result unchanged")
        seen[relative] = value
        return value
    def value(relative):
        return json.loads(raw(relative))
    before = raw("combined-admission-before.json")
    after = raw("combined-admission-after.json")
    need(before == after, "both actual complete cold admissions are identical before and after resource7")
    pair = json.loads(before)
    need(pair["status"] == "PASS_COMPLETE_COMBINED216_COLD_PAIR_AND_ALL_CHILD_ANCESTRY"
         and pair["pair"]["compared_files"] == 117
         and pair["pair"]["actual_artifacts_compared_byte_for_byte"] is True,
         "all117 actual cold artifacts and all complete ancestors")
    for key in ("first_binding", "second_binding"):
        bound = pair[key]
        need(bound["source_sha256"] == SOURCE and bound["native_sha256"] == IMAGE
             and bound["functions"] == 2019 and bound["units"] == 37
             and len(bound["complete_native_artifacts"]["artifacts"]) == 117,
             "one exact current2019 image and the complete physical artifact population")
        for field in ("complete_build_custody_rechecked", "all_external_build_inputs_rechecked",
                      "complete_parent_and_original_source_inverses_rechecked",
                      "complete_child_source_inverses_rechecked"):
            need(bound[field] is True, "complete2019 admission field " + field)
    report = value("originalresource7/report.json")
    need(report["schema"] == "heptatorch.common2019.originalresource7.qualification.v1"
         and report["status"] == "PASS_FULL_ORIGINAL_RESOURCE7_ON_COMMON2019"
         and report["case_count"] == report["native_sessions"] == 7
         and report["worker_sessions"] == report["allocation_controls"] == 3,
         "the entire original seven-case, three-worker, three-limit-recovery population")
    need(report["native_executed"] is True and report["Torch_executed"] is False
         and report["compiler_executed"] is False and report["all_inputs_unchanged"] is True
         and report["numeric_predicate_edits"] == [] and report["owner_equation_edits"] == []
         and report["allocation_threshold_edits"] == [] and report["old_PASS_transferred"] is False
         and report["full_project_status"] == "HOLD" and report["full_pytorch_rewrite_complete"] is False,
         "actual new execution with every original numeric, Owner and allocation predicate")
    need(report["source_sha256"] == SOURCE and report["native_sha256"] == IMAGE
         and report["functions"] == 2019 and report["units"] == 37
         and report["complete_build_binding_before_and_after_equal"] is True
         and report["complete_current_native_artifacts"] == 117
         and report["complete_parent_and_child_ancestry_rechecked"] is True,
         "unchanged complete current source, image and ancestry")
    execution = value("originalresource7/process/runner.json")
    need(execution == value("originalresource7/process-receipt.json")
         and execution["started"] is True and execution["exit_code"] == 0
         and execution["stdout_EOF"] is True and execution["stderr_EOF"] is True
         and execution["stderr_bytes"] == 0 and not execution.get("timed_out")
         and not execution.get("forced_cleanup") and not execution.get("execution_error")
         and not execution.get("error") and not execution.get("cleanup_errors")
         and not execution.get("running_descendants_after_cleanup"),
         "complete actual original resource supervisor receipt")
    for name in ("stdout", "stderr"):
        data = raw("originalresource7/process/runner." + name)
        need(identity(data) == dict(bytes=execution[name + "_bytes"], sha256=execution[name + "_sha256"]),
             "entire actual resource runner " + name)
    original = value("originalresource7/original/report.json")
    need(identity(raw("originalresource7/original/report.json"))["sha256"] == report["original_report_sha256"],
         "the entire actual original seven-case report")
    package = repository / "tests/common2019_originalresource7_v1"
    source_path = package / "source.py"
    source_raw = read(source_path)
    need(hashlib.sha256(source_raw).hexdigest() == SOURCE_VERIFIER_SHA, "exact original inverse reader")
    source = types.ModuleType("resource7_ci_complete_source_proof")
    source.__file__ = str(source_path)
    exec(compile(source_raw, str(source_path), "exec", dont_inherit=True, optimize=0), source.__dict__)
    inputs = source.Inputs()
    inverse = source.verify(inputs, repository)
    preparation = value("originalresource7-source-inverse.json")
    need(preparation["status"] == "PASS_COMPLETE_ORIGINAL_RESOURCE7_SOURCE_INVERSES_ONLY"
         and preparation["complete_original_files"] == 194
         and preparation["source_proof"] == inverse == report["original_source_inverse"],
         "complete original producer and all194 frozen source files retained")
    admission = module(package / "admission.py", "resource7_ci_admission", inputs.bind)
    fixture = module(package / "fixture_gate.py", "resource7_ci_entire_original_final_qualifier", inputs.bind)
    fixture.ROOT = repository
    fixture.CURRENT_SOURCE = root / "combined-cold2/native/runtime.hepta"
    fixture.RESOURCE_SOURCE_PATHS = admission.paths_module(inputs.bind)
    population = fixture.qualify_resource7(original, report["actual_build_sha256"],
                                           root / "originalresource7/original", inputs)
    need(population == report["original_qualifier_result"] and population["cases"] == 7
         and population["native_sessions"] == 7 and population["worker_sessions"] == 3
         and population["allocation_controls"] == 3,
         "the complete unchanged original final qualifier and all native transport streams")
    need(value("originalresource7/original/complete-current-build-bindings/binding-00.json")
         == value("originalresource7/complete-build-after.json") == pair["second_binding"],
         "selected full runtime custody equals the actual cold-pair image before and after")
    domains = []
    for suite in ("r4", "backward", "r3"):
        folder = root / "originalresource7/original" / suite
        proof = json.loads(inputs.bind(folder / "adaptation/source-bindings.json"))
        observations = proof["owner_route_observations"]
        need(observations and proof["original_full_owner_called_before_each_route_check"] is True,
             "every original Owner predicate executed before the extra finite source-route check")
        need(all(row["original_full_owner_verified_first"] is True and row["original_snapshot_mutated"] is False
                 and set(row["graph_operations"]) <= {0, 3, 44} and set(row["dtypes"]) <= {0, 1, 2, 3}
                 and all(0 <= rank <= 4 for rank in row["ranks"]) for row in observations),
             "all actual Owner observations satisfy the reviewed current-source conditions")
        records = proof["complete_current_build_records"]
        need(len(records) == 2, "both original worker build-admission sites retained")
        for record in records:
            path = Path(record["path"])
            need(path.resolve(strict=True).is_relative_to(folder.resolve(strict=True)),
                 "complete worker binding belongs to this actual suite")
            data = inputs.bind(path, record["sha256"])
            need(len(data) == record["bytes"] and json.loads(data) == pair["second_binding"],
                 "every actual worker used the same fully admitted117-artifact current image")
        source_paths = proof["fusion_source_path_proof"]
        need(source_paths["original_obligation_count"] == 59
             and source_paths["unchanged_obligation_count"] == 50
             and len(source_paths["changed_obligation_names"]) == 9
             and source_paths["baseline800_is_separate_proof_input"] is True
             and source_paths["historical_body_presented_as_current"] is False
             and source_paths["runtime_qualification_transferred"] is False,
             "all59 actual current-source obligations and explicitly separate historical proof input")
        domains.append(dict(suite=suite, original_owner_observations=len(observations),
                            all_original_owner_predicates_first=True, current_source_domain_satisfied=True))
    need(domains == report["additional_source_route_observations"], "all actual source-route observations retained")
    checked = inputs.recheck()
    for relative, data in list(seen.items()):
        need(read(root / relative) == data, "all complete result files unchanged after verification")
    result = dict(schema="heptatorch.common2019.originalresource7.ci-qualification.v1",
                  status="PASS_FULL_ORIGINAL_RESOURCE7_AND_COMPLETE2019_CUSTODY",
                  cases=7, native_sessions=7, worker_sessions=3, allocation_controls=3,
                  original_qualifier_result=population, source_sha256=SOURCE, native_sha256=IMAGE,
                  functions=2019, units=37, complete_native_artifacts=117,
                  complete_source_inverse=inverse, source_obligations=59,
                  source_unchanged_obligations=50, source_explicit_changed_routes=9,
                  complete_before_after_custody=True, additional_source_route_observations=domains,
                  native_executed=True, Torch_executed=False, old_PASS_transferred=False,
                  numeric_predicate_edits=[], owner_equation_edits=[], allocation_threshold_edits=[],
                  full_project_status="HOLD", full_pytorch_rewrite_complete=False,
                  checked_inputs=checked,
                  evidence_files={name:identity(data) for name,data in sorted(seen.items())})
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("x") as stream:
        stream.write(json.dumps(result, sort_keys=True, indent=2, allow_nan=False) + "\n")
    print(json.dumps(dict(status=result["status"], **population, complete_artifacts=117), sort_keys=True))

if __name__ == "__main__":
    main()
