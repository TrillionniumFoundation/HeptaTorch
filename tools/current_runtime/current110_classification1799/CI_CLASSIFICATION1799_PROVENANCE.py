"""Whole live reference provenance for the original731/additional1068 three-operation classification gate."""
import hashlib
import json
from pathlib import Path
import types

DRIVER_PIN = {'bytes': 33649, 'sha256': '1c1438b5fb7bdb3d8d5fea910af42180f4322f2ea14de87cf127847ab922a3f7'}
FACTORY_PIN = {'bytes': 48003, 'sha256': 'aeda95f8abc5aa67d85e87a4f999e4f5b810a14f2b4851536fdff0fe500d600c'}
SCHEMA = "heptatorch.classification1799.ci-classification1799.reference-producers.v1"


def need(value, message):
    if not value:
        raise ValueError(message)


def pin(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def enc(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()


def row3(row):
    need(type(row) is dict and {"path", "bytes", "sha256"} <= set(row),
         "whole physical reference row")
    return {k: row[k] for k in ("path", "bytes", "sha256")}


def parse(raw):
    def pairs(items):
        out = {}
        for key, value in items:
            need(key not in out, "duplicate reference evidence key")
            out[key] = value
        return out
    def invalid(value):
        raise ValueError("nonfinite reference evidence constant: " + value)
    return json.loads(raw, object_pairs_hook=pairs, parse_constant=invalid)


def load(raw, path, name):
    value = types.ModuleType(name)
    value.__file__ = str(path)
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), value.__dict__)
    return value


def observer(strict):
    rows, versions = {}, {}
    def take(row):
        row = row3(row)
        p = Path(row["path"])
        need(p.is_absolute() and p.resolve(strict=True) == p, "physical current reference input")
        before = strict.identity(p.lstat())
        raw = strict.read(p, row)
        after = strict.identity(p.lstat())
        need(before == after and pin(raw) == {k: row[k] for k in ("bytes", "sha256")},
             "whole stable original reference evidence")
        need(row["path"] not in rows or rows[row["path"]] == row, "one original reference pin per path")
        need(row["path"] not in versions or versions[row["path"]] == after,
             "whole reference provenance versions remain unchanged")
        rows[row["path"]] = dict(row)
        versions[row["path"]] = after
        return raw
    def bind(path, expected=None):
        p = Path(path)
        identity = None if expected is None else {"bytes": expected[0], "sha256": expected[1]}
        raw = strict.read(p, identity)
        return take(dict(path=str(p), **pin(raw)))
    def final():
        for row in list(rows.values()):
            take(row)
    return take, bind, final, rows


def stage_documents(strict, D, stage_row, reference_entry, role, count, head, launch,
                    preparation, take, bind):
    stage = parse(take(stage_row))
    root = Path(stage_row["path"]).parent
    need(stage_row["path"] == str(root / "REPORT.json") and root.name == "stage-" + role,
         "original independent reference stage result location")
    start = parse(bind(root / "START.json"))
    limits = parse(bind(root / "OBSERVED_LIMITS.json"))
    child = parse(bind(root / "CHILD.json"))
    need(stage["schema"] == start["schema"] == "heptatorch.classification1799.independent-reference-stage.v1"
         and stage["role"] == start["role"] == role and stage["head"] == start["head"] == head,
         "same new reference stage, complete role and checkout")
    need(start["status"] == "FAIL" and start["input_files"] == []
         and stage["status"] == "PASS_COMPLETE_" + role.upper() + "_INDEPENDENT_TORCH_REFERENCE"
         and stage["cases"] == count and stage["calls"] == 3 * count and stage["error_calls"] == 0
         and stage.get("error") is None, "actual whole original reference completion")
    for doc in (stage, start):
        need(doc["H_original_job_completed"] is False and doc["native_executed"] is False
             and doc["native_qualification"] is None, "no historical or native qualification transfer")
    need(stage["preparation"] == preparation
         and bind(root / "COMPLETE_PREPARATION_REPLAY.json") == enc(preparation),
         "entire current 102-product preparation freshly reconstructed")
    need(stage["limits"] == limits and stage["process"] == child
         and stage["actual_execution_args"] == launch
         and bind(root / "EXECUTION_ARGS.json") == enc(launch),
         "all original actual reference stage records are identical")
    need(limits["aggregate_memory_max_bytes"] == 4294967296
         and limits["runtime_max_seconds"] == 610 and limits["nice"] == 19
         and limits["service_CPU_quota"] is None, "original reference610s/4GiB/nice19")
    props = limits["properties"]
    need(props["MemoryMax"] == "4294967296" and props["Nice"] == "19"
         and props["KillMode"] == "control-group" and props["CPUQuotaPerSecUSec"] == "infinity"
         and D.duration_seconds(props["RuntimeMaxUSec"]) == 610
         and props["ControlGroup"] == limits["cgroup"],
         "actual original reference service resource properties")
    need(limits["systemctl_stderr"] == ""
         and dict(line.split("=", 1) for line in limits["systemctl_stdout"].splitlines()) == props
         and limits["cgroup_membership"] == "0::" + limits["cgroup"] + "\n"
         and limits["ancestor_CPU_limits"][0]["quota"] == "max",
         "complete actual systemctl/cgroup observations")
    need(type(child["exit_code"]) is int and child["exit_code"] == 0
         and child["child_reaped"] is True and child["stdout_EOF"] is True
         and child["stderr_EOF"] is True and child["all_child_processes_terminated"] is True
         and child["child_cgroups"] == []
         and child["cgroup_members_after_child_exit"].split() == [props["ExecMainPID"]],
         "actual child, both EOFs and complete cgroup cleanup")
    need(child["argv"] == [launch["command"], *launch["args"]]
         and child["cwd"] == launch["cwd"]
         and child["environment"] == {"PATH": "/usr/bin:/bin", "LC_ALL": "C", "PYTHONDONTWRITEBYTECODE": "1"}
         and child["stdin_consumed_complete"] is True and child["stdin_complete_bytes_unchanged"] is True,
         "entire original actual supervisor command and stdin")
    empty = bind(root / "EMPTY_STDIN", (0, hashlib.sha256(b"").hexdigest()))
    need(empty == b"" and child["stdin"] == child["stdin_after"]
         and row3(child["stdin"]) == dict(path=str(root / "EMPTY_STDIN"), **pin(b"")),
         "original complete empty stdin consumed without mutation")
    stdout, stderr = bind(root / "child.stdout"), bind(root / "child.stderr")
    need(row3(child["stdout"]) == dict(path=str(root / "child.stdout"), **pin(stdout))
         and row3(child["stderr"]) == dict(path=str(root / "child.stderr"), **pin(stderr))
         and not stderr, "both complete original actual supervisor streams")
    need(stage["complete_original_reader_replayed_twice"] is True
         and stage["all_complete_input_bytes_and_versions_unchanged"] is True
         and stage["original_inner_timeout_seconds"] == 600
         and stage["original_supervisor_timeout_seconds"] == 610
         and stage["original_output_cap_bytes"] == 12582912
         and stage["original_free_floor_bytes"] == 402653184
         and stage["original_MemAvailable_floor_bytes"] == 2147483648
         and stage["genuine_new_Torch_execution"] is True
         and stage["historical_H_qualification_inherited"] is False,
         "all original complete populations, reader and resource predicates")
    need(stage["reference_report"] == reference_entry["reference_report"]
         and stage["complete_reference_readback"] == reference_entry["complete_reference_readback"],
         "the full current reference pipeline names the actual complete results")
    for row in stage["input_files"]:
        take(row)
        need(list(D.version(Path(row["path"]).lstat())) == row["version"],
             "every actual reference-stage input preserves its entire physical version")
    return stage, root, stdout


def verify(strict, fixed, controls):
    need(type(fixed) is dict and set(fixed) == {
        "schema", "root", "repository", "report", "files", "bundle", "transport", "ci_authority"}
        and fixed["schema"] == SCHEMA, "closed explicit current CI reference producer declaration")
    authority = fixed["ci_authority"]
    need(type(authority) is dict and set(authority) == {
        "head", "run_id", "attempt", "reference_pipeline", "reference_driver", "reference_factory"},
        "complete independent CI reference authority")
    take, bind, final, watched = observer(strict)
    pipeline = parse(take(authority["reference_pipeline"]))
    need(pipeline["schema"] == "heptatorch.classification1799.complete-reference-pipeline.v1"
         and pipeline["status"] == "PASS_COMPLETE1799_GENUINE_INDEPENDENT_TORCH_REFERENCES"
         and pipeline["head"] == authority["head"] and pipeline["run_id"] == authority["run_id"]
         and pipeline["attempt"] == authority["attempt"]
         and pipeline["cases"] == 1799 and pipeline["calls"] == 5397 and pipeline["error_calls"] == 0
         and pipeline["source_populations"] == {"original": 731, "additional": 1068, "total": 1799}
         and pipeline["source_calls"] == {"original": 2193, "additional": 3204, "total": 5397}
         and pipeline["both_genuine_reference_populations_executed"] is True
         and pipeline["all_complete_inputs_unchanged"] is True
         and pipeline["complete_native_comparison_still_required"] is True
         and pipeline["H_original_qualification_inherited"] is False
         and pipeline["native_executed"] is False and pipeline["native_qualification"] is None,
         "both entire original reference populations completed in this new CI job")
    need(set(pipeline["actual_references"]) == {"original731", "additional1068"}
         and pipeline["reference_binding"] == fixed["report"],
         "same exact current reference input producer and two roles")
    driver_raw = take(authority["reference_driver"])
    need(pin(driver_raw) == DRIVER_PIN and pin(take(authority["reference_factory"])) == FACTORY_PIN,
         "entire approved production reference driver and pure binder")
    D = load(driver_raw, authority["reference_driver"]["path"], "_classification1799_complete_reference_readback")
    factory, ready, plan, products, product_rows, preparation = D.replay_reference_binding(
        Path(authority["reference_factory"]["path"]), Path(fixed["report"]["path"]), bind)
    binding_root = Path(fixed["report"]["path"]).parent
    source_root = binding_root / "reference-inputs"
    need(Path(fixed["root"]) == source_root and fixed["repository"] == str(source_root / "repository")
         and len(fixed["files"]) == 92 and fixed["files"] == plan["files"],
         "all92 actual producer files stay at the actual collector paths")
    need(fixed["bundle"] == product_rows["SOURCE_PLAN.json"]
         and fixed["transport"] == product_rows["COMPLETE92_SOURCE_RELATION.json"]
         and take(fixed["bundle"]) == products["SOURCE_PLAN.json"]
         and take(fixed["transport"]) == products["COMPLETE92_SOURCE_RELATION.json"],
         "complete explicit producer plan and all92 unchanged original source files")
    environment_row = product_rows["COMPLETE_ENVIRONMENT_BINDING.json"]
    declaration_raw = take(environment_row)
    declaration = parse(declaration_raw)
    need(declaration_raw == products["COMPLETE_ENVIRONMENT_BINDING.json"]
         and declaration["schema"] == "r54.classification1799.independent-environment-to-original1799.v1"
         and declaration["status"] == "PASS_COMPLETE_ENVIRONMENT_AND_SOURCE_RELATIONS_ONLY"
         and declaration["actual_pipeline"] == pipeline["actual_environment_pipeline"]
         and declaration["original731"] == 731 and declaration["additional1068"] == 1068
         and declaration["total_cases"] == 1799 and declaration["total_calls"] == 5397
         and declaration["source_files"] == declaration["complete_original_files_unchanged"] == 92
         and declaration["all_original_classification_files_unchanged"] is True
         and declaration["H_environment_qualification_inherited"] is False,
         "whole same-job genuine environment relation and all92 unchanged producers")
    environment = parse(take(declaration["actual_pipeline"]))
    need(environment["head"] == authority["head"]
         and environment["run_id"] == authority["run_id"]
         and environment["attempt"] == authority["attempt"],
         "same complete actual independent environment checkout/run/attempt")
    observations = {}
    for role, count in (("original731", 731), ("additional1068", 1068)):
        actual = pipeline["actual_references"][role]
        need(actual["cases"] == count and actual["calls"] == 3 * count, "exact original role population")
        launch = parse(products[role.upper() + "_EXECUTION_ARGS.json"])
        stage, stage_root, stdout = stage_documents(
            strict, D, actual["stage_report"], actual, role, count, authority["head"],
            launch, preparation, take, bind)
        saved_row = row3(stage["complete_reference_readback"])
        needed_path = stage_root / "COMPLETE_REFERENCE_READBACK.json"
        need(saved_row["path"] == str(needed_path), "exact whole original reader proof path")
        def existing_save(path, value, saved_row=saved_row, needed_path=needed_path):
            need(Path(path) == needed_path and take(saved_row) == enc(value),
                 "unchanged whole reader output exactly equals the original actual readback")
            return pin(enc(value))
        scope = dict(D.reference_readback.__globals__)
        scope["save"] = existing_save
        reader = types.FunctionType(D.reference_readback.__code__, scope,
                                    D.reference_readback.__name__, D.reference_readback.__defaults__,
                                    D.reference_readback.__closure__)
        need(reader.__code__ is D.reference_readback.__code__
             and all(scope[k] is v for k, v in D.reference_readback.__globals__.items() if k != "save"),
             "entire original reader code and all non-output globals are identical")
        readback, report_row, captures, supervisor = reader(role, launch, plan, stage_root)
        need(enc(readback) == take(saved_row) and report_row == stage["reference_report"],
             "entire actual reference, case words and physical evidence recomputed without writes")
        need(parse(stdout) == parse(take(supervisor["files"]["process.json"])),
             "whole actual supervisor terminal equals its complete process record")
        for tree in (captures, supervisor):
            for row in tree["files"].values():
                take(row)
        observations[role] = {
            "stage": actual["stage_report"], "reference": row3(report_row),
            "readback": saved_row, "cases": count, "calls": 3 * count,
            "original_reader_code_object_identical": True,
            "only_output_writer_replaced_by_exact_existing_byte_comparison": True,
            "complete_original_input_result_identity": readback["lossless_complete_python_result"],
        }
    for row in fixed["files"].values():
        take(row)
    for row in list(factory.WATCH.values()):
        factory.whole(row)
        take(row)
    for row in pipeline["complete_input_rows"]:
        take(row)
        need(list(D.version(Path(row["path"]).lstat())) == row["version"],
             "all current reference pipeline physical inputs remain unchanged")
    final()
    fact = {
        "schema": "heptatorch.classification1799.ci-classification1799.complete-live-reference-provenance.v1",
        "reference_pipeline": authority["reference_pipeline"], "head": authority["head"],
        "run_id": authority["run_id"], "attempt": authority["attempt"],
        "complete_current_preparation_replay": preparation, "original_reader_replays": observations,
        "all92_original_producers_fully_read": True,
        "all92_complete_original_sources_unchanged": True,
        "complete_actual_environment_relation_replayed": True,
        "all1799_case_objects_and5397_result_calls_preserved": True,
        "all_original_resource_guards_preserved": True, "all_inputs": watched,
        "historical_H_qualification_inherited": False, "native_executed": False,
        "native_qualification": None,
    }
    return fact, watched


def producer_inputs(strict, fixed, controls):
    fact, watched = verify(strict, fixed, controls)
    before = strict.read(Path(controls) / "PRODUCER_BINDING.json")
    need(parse(before) == fixed, "entire current producer declaration")
    observed = {p: {k: row[k] for k in ("bytes", "sha256")} for p, row in watched.items()}
    observed[str(Path(controls) / "PRODUCER_BINDING.json")] = pin(before)
    need(strict.read(Path(controls) / "PRODUCER_BINDING.json") == before,
         "complete producer declaration unchanged after both original reference readbacks")
    return observed
