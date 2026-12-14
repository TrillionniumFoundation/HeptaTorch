#!/usr/bin/env python3
"""Pure full-byte fixed-wheel custody admission using the unchanged original reader."""
from pathlib import Path
import admission_io as io

need = io.need
PROCESS_KEYS = {"schema", "name", "pid", "ppid", "argv", "cwd", "python", "script",
                "flags", "python_runtime", "platform", "environment"}

def process_identity(actual, c, request):
    need(type(actual) is dict and set(actual) == PROCESS_KEYS
         and actual["schema"] == "heptatorch.pinned-reference.actual-process.v1"
         and actual["name"] == "fixed_reference", "whole original reference process schema")
    need(type(actual["pid"]) is int and actual["pid"] > 0
         and type(actual["ppid"]) is int and actual["ppid"] >= 0
         and actual["argv"] == [request["executable"], *request["args"]]
         and actual["cwd"] == c["repository"], "actual captured process matches original exact argv")
    need(actual["python"] == c["python"], "whole original reference interpreter entity")
    source = c["local_inputs"]["reference.py"]
    need(actual["script"] == dict(path=c["paths"]["package"]+"/reference.py",
                                 **{key: source[key] for key in ("bytes", "sha256", "mode")}),
         "whole original reference coordinator entity")
    need(actual["flags"] == dict(isolated=1, no_site=0, no_user_site=1,
                                ignore_environment=1, dont_write_bytecode=1, optimize=0),
         "original isolated CPython flags without no-site or optimization drift")
    runtime = actual["python_runtime"]
    need(set(runtime) == {"implementation", "version", "full_version"}
         and runtime["implementation"] == "cpython" and runtime["version"] == [3, 12]
         and type(runtime["full_version"]) is str and runtime["full_version"].startswith("3.12.16")
         and actual["platform"] == dict(sys_platform="linux", machine="x86_64"),
         "the original runtime and platform")
    need(type(actual["environment"]) is dict
         and all(actual["environment"].get(key) == value for key, value in request["env"].items()),
         "all five exact explicit Oracle environment entries")
    # Original custody includes the historical full environment. Its complete
    # source bytes remain evidence; no new full-environment receipt is created.
    return actual

def progress(raw, actual):
    stages = ("eleven-original-provenance-checks-passed", "before-installed-wheel-capture",
              "after-installed-wheel-capture", "before-final-installed-wheel-capture",
              "after-final-installed-wheel-capture")
    lines = raw.splitlines(keepends=True)
    need(len(lines) == 5 and all(line.endswith(b"\n") for line in lines),
         "all five complete original progress records")
    for index, (line, stage) in enumerate(zip(lines, stages)):
        row = io.parse(line)
        keys = {"stage", "pid", "memory"} | ({"installed_members"} if index in (2, 4) else set())
        need(set(row) == keys and row["stage"] == stage and row["pid"] == actual["pid"]
             and type(row["memory"]) is dict, "original ordered process and progress identity")
        if index in (2, 4):
            need(row["installed_members"] == 12567, "both complete original installed censuses")
    return 5

def admit(root, contract, inputs, c, output_rows, source_inputs, request, report):
    output = Path(c["paths"]["oracle_output"])
    capsule = output/"reference-capsule"
    def original(name):
        path = str(output/name)
        need(name in output_rows and output_rows[name]["path"] == path,
             ("only complete predeclared original reference files", name))
        return inputs.known(path)
    receipt_raw = original("reference-capsule/reference-inputs.json")
    receipt = io.parse(receipt_raw)
    actual = process_identity(receipt["actual_process"], c, request)
    progress_count = progress(original("process-progress.jsonl"), actual)
    runtime = c["custody"]["fixed_runtime_inputs"]
    need(set(receipt["inputs"]) == set(runtime) and len(runtime) == 15,
         "all15 exact original raw reference inputs")
    for name, fixed in runtime.items():
        row = receipt["inputs"][name]
        need(row == {key: fixed[key] for key in ("path", "bytes", "sha256", "mode")},
             ("whole original raw reference entity", name))
        copied = original("reference-capsule/reference-inputs/"+name)
        need(len(copied) == fixed["bytes"] and io.identity(copied)["sha256"] == fixed["sha256"]
             and copied == inputs.known(fixed["path"]), "whole original copy equals fixed current bytes")
    need(all(report["python"][key] == c["python"][key] for key in c["python"])
         and report["python"]["nlink"] == 1, "whole actual reference report interpreter")
    lock = report["oracle_lock"]
    need(lock["path"] == c["paths"]["oracle_lock"] and lock["bytes"] == 0 and lock["nlink"] == 1,
         "the actual original empty single-link lock")
    inputs.add(dict(io.physical(lock), git_blob_sha1=lock["git_blob_sha1"]))
    retained = io.module(root/"retained_reference_custody.py", "vjp1555_retained_reference_custody",
                         contract["files"]["retained_reference_custody.py"], inputs)
    official = c["custody"]["complete_official_member_anchor"]
    wheel = c["custody"]["full_wheel_archive"]
    # The official anchor keeps the ordinary single-link reader. Its mode
    # remains an observed original field, enforced on every later read.
    inputs.add(dict(path=official["path"], bytes=official["bytes"],
                    sha256=official["sha256"], mode=None,
                    **({"git_blob_sha1": official["git_blob_sha1"]}
                       if "git_blob_sha1" in official else {})), observed_mode=True)
    need({key: wheel[key] for key in ("path", "bytes", "sha256")}
         == {key: io.WHEEL_PIN[key] for key in ("path", "bytes", "sha256")},
         "the original declared archive is the one fixed four-link wheel")
    inputs.add_wheel()
    anchor_raw = inputs.known(official["path"])
    anchor = io.parse(anchor_raw)
    members = retained.immutable_members(anchor)
    need(len(members) == 12567 and anchor["member_count"] == len(anchor["members"]) == 13337
         and anchor["file_count"] == 12568 and anchor["directory_count"] == 769,
         "the complete independently pinned official member population")
    shared = Path(c["custody"]["shared_installed_snapshot_root"])
    for name, member in members.items():
        inputs.add(dict(path=str(shared/io.relative(name)), bytes=member["bytes"],
                        sha256=member["sha256"], mode=retained.installed_mode(member)))
    repository = Path(c["repository"])
    def historical_read(relative, expected=None):
        if relative.startswith("pytorch76/"):
            path = capsule/relative[len("pytorch76/"):]
        elif relative == "inputs/runtime/python.bin":
            path = capsule/"reference-inputs/python.bin"
        elif relative.startswith("inputs/repository/"):
            source = str(repository/io.relative(relative[len("inputs/repository/"):]))
            if source in source_inputs:
                path = output/source_inputs[source]["snapshot"]
            else:
                need(source in (official["path"], wheel["path"]),
                     ("no undeclared historical repository mapping", source))
                path = Path(source)
        else:
            need(False, ("no undeclared original custody callback", relative))
        return inputs.known(path, expected)
    provenance = io.parse(original("oracle-provenance.json"))
    context = dict(local_observed_oracle=False, paths=dict(repository=c["repository"]))
    checks = retained.read_reference(historical_read,
        dict(oracle_provenance=provenance, allow_unverified_local=False), context, actual)
    installed = retained.read_wheel_entities(repository, capsule, inputs.known, actual)
    need(checks["raw_reference_entities"] == 15
         and checks["original_eleven_checks_recomputed_from_raw_inputs"] is True
         and len(checks["original_checks"]) == 11 and all(checks["original_checks"].values())
         and installed["installed_wheel_members_verified"] == 12567
         and installed["installed_wheel_bytes_verified"] == 751277549,
         "all original11 checks and12567 whole installed members")
    need(report["receipt"] == dict(original_eleven_checks=checks["original_checks"],
            installed_before_members=12567, installed_after_members=12567),
         "the complete final reference receipt, without weakened provenance")
    return dict(original_check_report=checks, installed=installed,
        complete_raw_receipt=io.identity(receipt_raw), actual_process_pid=actual["pid"],
        process_identity_source="original fixed-reference raw receipt and all five progress records; H has no PID field",
        complete_original_raw_inputs=15, original_progress_records=progress_count,
        original_before_after_mapping_and_inode_records_preserved=True,
        current_restored_shared_bytes_and_modes_rechecked=True,
        historical_inode_not_reassigned_to_current_copy=True,
        archive_source_modes_observed_and_rechecked=True)
