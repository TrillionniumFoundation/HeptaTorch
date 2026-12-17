"""Reexecute whole original build/reference readers and join every recorded stage."""
import gzip
import hashlib
import importlib.util
import json
from pathlib import Path
import sys
import time

HERE = Path(__file__).resolve().parent
_spec = importlib.util.spec_from_file_location("common2711_readback_join_common", HERE / "common.py")
C = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(C)
need, identity, save = C.need, C.identity, C.save


def deny_execution(event, arguments):
    if event in ("subprocess.Popen", "os.fork", "os.posix_spawn", "os.exec", "os.execve"):
        raise RuntimeError("read-only original evidence join cannot start a child process")
    if event == "import" and str(arguments[0]).split(".")[0] in ("torch", "numpy"):
        raise RuntimeError("read-only evidence join cannot import Torch or NumPy")


def execute(root):
    sys.addaudithook(deny_execution)
    started = time.monotonic()
    lock = C.lock()
    transport = C.load(HERE / "transport.py", "common2711_complete_readback_transport")
    inputs = transport.fixed_inputs(root)
    rows = inputs["rows"]
    output = root / "proof/original-join"
    output.mkdir()

    def pin(name):
        need(name in rows and rows[name]["type"] == "file", "one complete indexed original file: " + name)
        return {key: rows[name][key] for key in ("bytes", "sha256")}

    def raw(name):
        path = C.HOST.joinpath(*C.safe_relative(name).parts)
        value = path.read_bytes()
        need(dict(bytes=len(value), sha256=C.sha(value)) == pin(name), "whole actual restored original bytes: " + name)
        return value

    def read(name):
        return json.loads(raw(name))

    def host_name(path):
        path = str(path)
        prefix = str(C.ORIGINAL_ROOT) + "/"
        if path.startswith(prefix):
            relative = path[len(prefix):]
            if relative == "tests/rankn_clone_leaf_overlap_v1/execution-lock.json":
                return "execution/cold-observation/observed-execution-lock.json"
            return "execution/coordinator-producers/" + relative
        need(path.startswith(str(C.HOST) + "/"), "unchanged literal original hosted absolute path")
        return path[len(str(C.HOST)) + 1:]

    def bind_host(path, wanted):
        need(pin(host_name(path)) == {key: wanted[key] for key in ("bytes", "sha256")}
             and identity(Path(path)) == pin(host_name(path)),
             "exact original absolute path resolves to every original byte: " + str(path))

    restored = json.loads((root / "proof/restoration/report.json").read_bytes())
    complete_transport = json.loads((root / "proof/transport/report.json").read_bytes())
    need(restored["status"] == "PASS_COMPLETE_ORIGINAL_WORKDIR_AND_338_SOURCES_RESTORED_WITHOUT_REWRITING"
         and complete_transport["status"] == "PASS_COMPLETE_PROVIDER_ZIPS_ORDERED_PARTS_GZIP_AND_ALL_PAX_MEMBERS"
         and restored["entries"] == complete_transport["entries"] == lock["entries"],
         "both complete original transports precede this full read-only join")
    run = json.loads((root / "proof/download/official-run.json").read_bytes())
    job = json.loads((root / "proof/download/official-job.json").read_bytes())
    transport.check_official_run(run, job, lock)
    plan, final = read("execution/plan.json"), read("execution/report.json")
    need(pin("execution/report.json") == lock["original_final_report"]
         and final["status"] == lock["original_status"] and final["functions"] == 2711
         and final["source_sha256"] == lock["source_sha256"]
         and final["native_sha256"] == lock["native_sha256"]
         and final["native_units"] == 52 and final["portable_native_inputs"] == 60,
         "entire original successful report and exact actual native identity")
    need(final["fresh_actual_Torch_executed"] is True
         and final["historical_reference_numerical_qualification_reused"] is False
         and final["all_original35_groups_qualified"] is False
         and final["full_pytorch_rewrite_complete"] is False,
         "unchanged original finite qualification and unclosed global scope")
    sources = plan["source_inputs"]
    need(len(sources) == 338, "complete original338 source inputs")
    for relative, wanted in sources.items():
        for prefix in ("initial-producers/", "source-preflight/producer/", "execution/coordinator-producers/"):
            need(pin(prefix + relative) == wanted, "all three complete original source copies")
        need(identity(C.ORIGINAL_ROOT / relative) == wanted, "restored literal original source")
    for prefix in ("initial-producers/", "source-preflight/producer/", "execution/coordinator-producers/"):
        actual = {name[len(prefix):] for name, row in rows.items()
                  if name.startswith(prefix) and row["type"] == "file"}
        if prefix == "initial-producers/":
            actual -= {"manifest.json", "runner.json"}
        need(actual == set(sources), "each source census has no omission or additional source")
    runner = read("initial-producers/runner.json")
    need(runner["commit"] == lock["head_sha"] and runner["run_id"] == str(lock["run_id"])
         and runner["run_attempt"] == "1" and runner["repository"] == "TrillionniumFoundation/HeptaTorch"
         and runner["source_count"] == 338, "complete actual original runner identity")
    coordinator_path = C.ORIGINAL_ROOT / "tools/ci/common2711_clone_overlap_fresh_v1/run.py"
    need(identity(coordinator_path) == lock["original_coordinator"], "whole original coordinator, without a replacement function")
    coordinator = C.load(coordinator_path, "common2711_readback_whole_original_nineteen_stage_coordinator")
    original_lock, current_sources = coordinator.fixed_inputs()
    need(current_sources == sources and len(original_lock["frozen_2711_files"]) == 27,
         "complete unchanged original fixed-input resolver and all27 original files")
    resource = coordinator.resource_module(original_lock)
    original_body, original_inverse = resource.derived_process()
    limits = coordinator.resource_limits()
    need(plan["hosted_resource_profile"] == final["hosted_resource_profile"] == limits,
         "entire original explicit hosted resource profile")
    processes = read("execution/completed-processes.json")
    names = lock["stage_names"]
    need([row["name"] for row in plan["stages"]] == names
         == [row["name"] for row in processes] and processes == final["processes"],
         "all nineteen actual original planned and completed stages in exact order")
    stages = []
    for planned, completed in zip(plan["stages"], processes):
        name = planned["name"]
        base = "execution/processes/" + name + "/"
        wanted = json.loads(json.dumps(planned))
        if "bind_actual_native_report_sha256_at_execution" in wanted:
            native_pin = pin("execution/" + wanted["bind_actual_native_report_sha256_at_execution"])
            wanted["actual_native_report"] = native_pin
            wanted["argv"] += ["--native-report-sha256", native_pin["sha256"]]
        request, receipt, budget = read(base + "request.json"), read(base + "process.json"), read(base + "resource-report.json")
        need(request == wanted and read("execution/requests/" + name + ".json") == wanted
             and receipt == completed["receipt"] and receipt["argv"] == request["argv"],
             "every complete original planned command, dynamically bound native pin and actual request")
        coordinator.complete_process(receipt, C.HOST / base)
        need(receipt["started"] is True and receipt["exit_code"] == 0
             and receipt["stdout_EOF"] is receipt["stderr_EOF"] is True and receipt["stderr_bytes"] == 0
             and receipt.get("resource_violation") is None and not receipt["forced_cleanup"]
             and not receipt["cleanup_errors"] and not receipt["running_descendants_after_cleanup"]
             and not receipt["terminated_process_groups"]
             and receipt["timeout_seconds"] == planned["timeout_seconds"]
             and receipt["elapsed_seconds"] <= planned["timeout_seconds"] + 10,
             "every original process exit, exact-PID cleanup, timeout and two EOF predicates")
        for channel in ("stdout", "stderr"):
            need(pin(base + "runner." + channel)
                 == dict(bytes=receipt[channel + "_bytes"], sha256=receipt[channel + "_sha256"]),
                 "every complete original process stream")
        need(raw(base + "complete-process-derived.py") == original_body
             and read(base + "complete-process-inverse.json") == original_inverse
             == budget["complete_original_process_inverse"],
             "whole original process source inverse retained on every actual stage")
        need(budget["profile"] == limits and budget["actual_process_resource_violation"] is None
             and budget["final_resource_violation"] is None
             and resource.violation(budget["initial"], limits) is None
             and resource.violation(budget["final"], limits) is None
             and budget["minima"]["disk_free_bytes"] >= limits["disk_reserve_bytes"]
             and budget["minima"]["memory_available_bytes"] >= limits["memory_reserve_bytes"]
             and max(budget["peaks"]["group_logical_bytes"], budget["peaks"]["group_allocated_bytes"])
                 < limits["stop_before_group_bytes"],
             "all original two-second sampled resource decisions and full-output bounds")
        need(final["complete_stage_resource_reports"][name] == pin(base + "resource-report.json"),
             "every complete original stage resource report bound by terminal")
        stages.append(dict(name=name, request=pin(base + "request.json"),
                           process=pin(base + "process.json"), resource=pin(base + "resource-report.json"),
                           elapsed_seconds=receipt["elapsed_seconds"],
                           peak_owned_RSS_bytes=budget["peaks"]["sampled_owned_RSS_bytes"]))
    observations = final["hosted_resource_observations"]
    need(len(observations) == 39 and observations[0]["stage"] == "startup"
         and resource.violation(observations[0]["observation"], limits, startup=True) is None,
         "original startup observation and every stage boundary")
    for number, name in enumerate(names):
        for offset, suffix in ((1, ":before"), (2, ":after")):
            observed = observations[2 * number + offset]
            need(observed["stage"] == name + suffix
                 and resource.violation(observed["observation"], limits) is None,
                 "complete original thirty-eight stage boundary guards")
    builds = []
    for count, units in ((2671, 51), (2678, 51), (2699, 52), (2711, 52)):
        base = "execution/common%d-build/" % count
        record = read(base + "native/build.json")
        need(record["status"] == "PASS_NATIVE_BUILD_ONLY" and record["functions"] == count
             and len(record["units"]) == record["units_planned"] == units
             and len(record["processes"]) == units + 1 and record["objects_reused"] is False
             and record["all_inputs_unchanged"] is True and record["link_exit"] == 0,
             "all complete actual original cold-build objects and processes")
        need(pin(base + "aggregate.hepta")["sha256"] == record["source_sha256"]
             and pin(base + "native/heptatorch")
                 == dict(bytes=record["native_bytes"], sha256=record["native_sha256"]),
             "whole actual original source and executable")
        for path, wanted in record["inputs"].items():
            bind_host(path, wanted)
        need(len({unit["name"] for unit in record["units"]}) == units, "every original cold unit exactly once")
        for unit, process in zip(record["units"], record["processes"][:-1]):
            need(unit["name"] == process["name"] and unit["compiler_exit"] == 0
                 and unit["compiler_stderr_bytes"] == 0 and unit["source_sha256"] == process["input_sha256"]
                 and unit["object_sha256"] == process["stdout_sha256"]
                 and unit["object_bytes"] == process["stdout_bytes"], "entire unit/process/output join")
        for process in record["processes"]:
            name = process["name"]
            source_name = base + "native/" + ("link.request.bin" if name == "link" else name + ".hepta")
            target_name = base + "native/" + ("heptatorch" if name == "link" else name + ".o")
            need(process["started"] is True and process["exit_code"] == 0
                 and process["stdout_EOF"] is process["stderr_EOF"] is True and process["stderr_bytes"] == 0,
                 "every actual compiler/linker start, exit and stream EOF")
            need(pin(source_name) == dict(bytes=process["input_bytes"], sha256=process["input_sha256"])
                 and pin(target_name) == dict(bytes=process["stdout_bytes"], sha256=process["stdout_sha256"])
                 and pin(base + "native/" + name + ".stderr") == dict(bytes=0, sha256=C.EMPTY),
                 "all original compiler/linker requests, objects, executable and empty stderr bytes")
        builds.append(dict(functions=count, units=units, processes=units + 1,
                           portable_inputs=len(record["inputs"]), source=pin(base + "aggregate.hepta"),
                           native=pin(base + "native/heptatorch"), build=pin(base + "native/build.json")))
    prior = read("execution/complete-build-before.json")
    need(raw("execution/complete-build-before.json") == raw("execution/complete-build-after.json")
         and final["complete_build_before"] == pin("execution/complete-build-before.json")
         and final["complete_build_after"] == pin("execution/complete-build-after.json"),
         "complete original four-level admission bytes are unchanged before and after")
    # These are the complete original coordinator functions, not projected or rewritten predicates.
    observed_bound = coordinator.bind_build(C.HOST / "execution")
    need(observed_bound == prior, "new pure read executes the entire original four-build admission")
    save(output / "whole-original-build-admission.json", observed_bound)
    observed_results = coordinator.check_results(C.HOST / "execution", observed_bound)
    need(observed_results == final["populations"],
         "complete original8/300 result functions and12567-member reader reproduce every prior field")
    save(output / "whole-original-population-join.json", observed_results)
    for label, count, frames, owners in (("probe8", 8, 240, 320), ("full300", 300, 9000, 12000)):
        native = read("execution/" + label + "-native/report.json")
        pure = read("execution/" + label + "-pure/report.json")
        ref = "execution/fresh-reference" + ("8" if count == 8 else "300") + "/"
        recipes = read(ref + "recipes.json")
        need([row["id"] for row in native["results"]] == [row["id"] for row in recipes]
             and native["frames"] == pure["frames"] == frames
             and native["owner_observations"] == pure["owners"] == owners,
             "all original case order, actual wire frames and complete Owners")
        need(sum(row["prefix_rollbacks"] for row in native["results"]) == 6 * count
             and sum(row["stale_refusals"] for row in native["results"]) == count
             and sum(row["complete_owner_rollbacks"] for row in native["retained_controls"]) == 2 * count,
             "all original prefix/stale and unchanged retained-domain rollback populations")
    reference = read("execution/fresh-reference300/report.json")
    with gzip.open(C.HOST / "execution/fresh-reference300/installation-before.json.gz", "rt") as source:
        inventory = json.load(source)
    need(len(inventory["members"]) == 12567
         and sum(row["bytes"] for row in inventory["members"].values()) == 751277549,
         "whole physical original installed-member inventory")
    for name, record in inventory["members"].items():
        bind_host(record["path"], record)
        need(rows[host_name(record["path"])]["mode"] == record["mode"],
             "every physical original installed member mode")
    wheel = read("execution/complete-wheel-readback.json")
    bind_host(wheel["wheel"]["path"], wheel["wheel"])
    need(wheel["status"] == "PASS_FULL_OFFICIAL_WHEEL_EVERY_MEMBER_CRC_SHA_MODE_AND_EOF"
         and wheel["members"] == 13337 and wheel["member_bytes"] == 752615864
         and wheel["all_member_CRC_and_EOF_verified"] is True
         and wheel["all_zip_members_fully_read"] is True
         and wheel["wheel"]["sha256"] == "0955c7e3446326293f48af18fad67872fa31dee5a36a87690eb9e5be8b465be3",
         "original whole official wheel and all physical archived bytes")
    terminals = []
    for line in (root / "proof/download/official-job.log").read_text().splitlines():
        text = line.partition(" ")[2]
        if text.startswith("{"):
            try:
                item = json.loads(text)
            except json.JSONDecodeError:
                continue
            if item.get("status") == final["status"]:
                terminals.append(item)
    need(terminals == [dict(status=final["status"], functions=2711, populations=[8, 300],
                            fresh_actual_Torch_calls=[40, 1500], processes=19)],
         "exact original complete terminal in the official original job log")
    after_lock, after_sources = coordinator.fixed_inputs()
    need(after_lock == original_lock and after_sources == current_sources
         and C.source_census() == json.loads((root / "proof/source-before.json").read_bytes()),
         "every restored original source and every new reader source remains unchanged")
    result = dict(status="PASS_OFFICIAL_COMMON2711_ALL_19_STAGES_AND_COMPLETE_ORIGINAL_READERS",
                  run_id=lock["run_id"], job_id=lock["job_id"], head_sha=lock["head_sha"],
                  original_workdir=str(C.HOST), functions=2711,
                  source_sha256=lock["source_sha256"], native_sha256=lock["native_sha256"],
                  restored_fixed_sources=338, original_fixed_2711_files=27,
                  stages=stages, cold_builds=builds, populations=observed_results,
                  full_original_build_admission=identity(output / "whole-original-build-admission.json"),
                  full_original_population_join=identity(output / "whole-original-population-join.json"),
                  transport=identity(root / "proof/transport/report.json"),
                  restoration=identity(root / "proof/restoration/report.json"),
                  original_final_report=pin("execution/report.json"),
                  official_log=identity(root / "proof/download/official-job.log"),
                  original_functions_replaced_or_projected=False,
                  original_absolute_paths_rewritten=False,
                  original_numeric_or_Owner_gates_reexecuted=False,
                  complete_original_build_and_reference_readers_reexecuted=True,
                  native_executed=False, Torch_executed=False, child_processes_started_by_join=False,
                  prior_local_137_join_qualified=False, prior_missing_temporary_outputs_recreated_as_original=False,
                  all_original35_groups_qualified=False, full_pytorch_rewrite_complete=False,
                  elapsed_seconds=time.monotonic() - started)
    save(output / "report.json", result)
    return result
