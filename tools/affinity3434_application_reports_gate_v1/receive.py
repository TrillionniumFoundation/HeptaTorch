#!/usr/bin/env python3
"""Receive a finalized gate artifact while preserving every original application outcome.
Only complete fixed bytes are read. No archived program or original qualifier is run.
"""
import argparse
import ast
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import re
import stat
import sys
import traceback
import types

HERE = Path(__file__).resolve(strict=True).parent
ROOT = HERE.parents[1]
NAMESPACE = "tools/affinity3434_application_reports_gate_v1"
SOURCE = {"bytes": 11274792, "sha256": "28d11035a9f15012ff1d03fceda9fecc4394291cfe059d8bbc5e71a676783718"}
GATE_PUBLICATION = "7dc9d95d44b0cbf24b24db2b1d40d42a2e878459"
PROFILES = {
    "native22": {
        "namespace": "tests/rankn_f32_dag22_affinity_native3434_v1",
        "contract": {
            "bytes": 31553,
            "sha256": "cc4d3ba997a5527d072e771a20a964ea8733573a0e047a60712929c5e5ba01b5"
        },
        "contract_schema": "heptatorch.rankn-f32-dag22-affinity3434.native-contract.v1",
        "application_schema": "heptatorch.rankn-f32-dag22-affinity3434.application.v1",
        "qualification_schema": "heptatorch.rankn-f32-dag22-affinity3434.qualification.v1",
        "binding_schema": "heptatorch.rankn-f32-dag22-affinity3434.actual-cold-binding.v1",
        "actual_status": "PASS_ACTUAL_DECLARED22_CURRENT3434_NATIVE_AND_REFERENCE",
        "bounded_status": "PASS_BOUNDED_DECLARED22_CURRENT3434_ONLY",
        "bounded_flag": "bounded_declared22_finite_matmul_qualified",
        "expected_counts": {
            "declared_case_count": 22,
            "actual_native_processes": 44,
            "actual_Torch_trajectories": 22,
            "complete_original_tensor_comparisons": 898,
            "actual_public_frames": 4230,
            "actual_protocol_refusals": 570,
            "paired_complete_Owner_bytes_comparisons": 2685,
            "actual_complete_Owner_observations": 5370
        }
    },
    "retained": {
        "namespace": "tests/rankn_explicit_retain_affinity_native3434_v1",
        "contract": {
            "bytes": 22119,
            "sha256": "35329e1048ab308b3a9344c0a59cf91491788c83a7c9e42761f9354e65980f52"
        },
        "contract_schema": "heptatorch.rankn-explicit-retain-affinity3434.native-contract.v1",
        "application_schema": "heptatorch.rankn-explicit-retain-affinity3434.application.v1",
        "qualification_schema": "heptatorch.rankn-explicit-retain-affinity3434.qualification.v1",
        "binding_schema": "heptatorch.rankn-explicit-retain-affinity3434.actual-cold-binding.v1",
        "actual_status": "PASS_ACTUAL_EXPLICIT_RETAIN_CURRENT3434_NATIVE_AND_REFERENCE",
        "bounded_status": "PASS_BOUNDED_EXPLICIT_RETAIN_CURRENT3434_ONLY",
        "bounded_flag": "bounded_explicit_retained_matmul_qualified",
        "expected_counts": {
            "declared_case_count": 1,
            "actual_native_processes": 2,
            "actual_Torch_trajectories": 1,
            "complete_original_tensor_comparisons": 314,
            "actual_public_frames": 700,
            "actual_protocol_refusals": 56,
            "paired_complete_Owner_bytes_comparisons": 406,
            "actual_complete_Owner_observations": 812
        }
    },
    "normal99": {
        "namespace": "tests/legacy_f32_leaf202_catstack99_native3434_v1",
        "contract": {
            "bytes": 16264,
            "sha256": "e2e15555ae0b674f902e4995c244c3a8b3d8bb01c3c010eebd55e38f9b5a0f50"
        },
        "contract_schema": "heptatorch.legacy202-catstack99-affinity3434.native-contract.v1",
        "application_schema": "heptatorch.legacy202-catstack99.application.v1",
        "qualification_schema": "heptatorch.legacy202-catstack99.qualification.v1",
        "binding_schema": "heptatorch.legacy202-catstack99-affinity3434.actual-cold-binding.v1",
        "actual_status": "PASS_ACTUAL_NORMAL99_CURRENT3434_NATIVE_AND_REFERENCE",
        "bounded_status": "PASS_BOUNDED_NORMAL99_CURRENT3434_ONLY",
        "bounded_flag": "bounded_normal99_catstack_qualified",
        "expected_counts": {
            "declared_case_count": 1,
            "actual_native_processes": 2,
            "actual_Torch_trajectories": 1,
            "complete_original_tensor_comparisons": 64,
            "actual_public_frames": 200,
            "actual_protocol_refusals": 0,
            "paired_complete_Owner_bytes_comparisons": 100,
            "actual_complete_Owner_observations": 200
        }
    }
}

def need(ok, reason):
    if not ok:
        raise AssertionError("fixed guarded2487 pure join: " + reason)

def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())

def read_stable(path, expected=None):
    path = Path(path)
    need(path.is_absolute() and path.resolve(strict=True) == path, "canonical actual input path")
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1, "independent ordinary complete input")
    fields = ("st_dev", "st_ino", "st_mode", "st_size", "st_mtime_ns", "st_ctime_ns", "st_nlink")
    physical = {key: getattr(before, key) for key in fields}
    with path.open("rb") as stream:
        need(all(getattr(os.fstat(stream.fileno()), key) == value for key, value in physical.items()),
             "opened input is the observed complete physical file")
        raw = stream.read()
        need(all(getattr(os.fstat(stream.fileno()), key) == value for key, value in physical.items()),
             "complete input remains physically unchanged through EOF")
    after = path.lstat()
    need(physical == {key: getattr(after, key) for key in fields} and len(raw) == before.st_size,
         "all complete input bytes and physical fields remain unchanged")
    if expected is not None:
        need(identity(raw) == expected, "complete fixed input identity: " + str(path))
    return raw, physical

def compact_summary(result, report_identity):
    profiles = {}
    for role in PROFILES:
        row = result.get("profiles", {}).get(role)
        if row is None:
            profiles[role] = {"join_status": "NOT_OBSERVED", "attempt_state": "UNKNOWN",
                              "actual_counts": None, "reports": None}
            continue
        reports = {name: {"state": row["inputs"][name]["state"],
                          "identity": row["inputs"][name]["identity"],
                          "path": row["inputs"][name]["path"]}
                   for name in ("application", "qualification", "binding")}
        profiles[role] = {
            "join_status": row["status"], "bounded_qualified": row["bounded_qualified"],
            "observed": row["observed"], "actual_counts": row["actual_counts"],
            "reports": reports, "error": row["error"],
        }
    gate = result.get("gate")
    images = None
    if type(gate) is dict:
        images = {side: {kind: {"state": fact["state"], "path": fact["path"],
                                "identity": fact["identity"], "physical": fact["physical"]}
                         for kind, fact in records.items()}
                  for side, records in gate["images"].items()}
    return {
        "schema": "heptatorch.affinity3434.three-application-join.summary.v1",
        "status": result["status"], "qualification": result["qualification"],
        "source": SOURCE, "gate_publication": GATE_PUBLICATION,
        "complete_report": report_identity,
        "gate_status": gate["status"] if type(gate) is dict else "NOT_OBSERVED",
        "gate_run_identity": gate["registry_fact"]["identity"] if type(gate) is dict else None,
        "same_actual_images": images,
        "image_continuity_verified": bool(type(gate) is dict and gate["valid"] is True
                                         and result.get("complete_inputs_unchanged") is True),
        "profiles": profiles, "actual_count_contributors": result.get("actual_count_contributors", []),
        "actual_verified_subset_counts": result.get("actual_verified_subset_counts"),
        "actual_all_three_counts": result.get("actual_all_three_counts"),
        "all_three_bounded_qualified": result.get("all_three_bounded_qualified", False),
        "native_executed_by_join": False, "Torch_executed_by_join": False,
        "original_qualifiers_reexecuted": False, "runtime_qualified": False,
        "full_pytorch_rewrite_complete": False, "missing_is_unknown_not_unattempted": True,
        "errors": result.get("errors", []),
    }


def require(ok, reason):
    if not ok:
        raise AssertionError("fixed affinity3434 gate-only receipt: " + reason)


def emit(value):
    print(json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False), flush=True)


def write_new(path, raw):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    require(path.is_absolute() and path.parent.resolve(strict=True) == path.parent
            and not path.exists() and not path.is_symlink(), "fresh canonical complete output")
    with path.open("xb") as stream:
        stream.write(raw)
    require(read_stable(path)[0] == raw, "complete output independently reread through EOF")
    return identity(raw)


def apply_archive_derivation(P, ledger, actual):
    raw = ledger["complete_original_source"].encode("utf-8")
    require(identity(raw) == ledger["input"], "whole original archive-reader body")
    for edit in ledger["edits"]:
        before, after = edit["before"].encode(), edit["after"].encode()
        require(identity(raw) == edit["input"] and raw.count(before) == edit["count"],
                "complete archive-reader edit input and exact multiplicity")
        transformed = raw.replace(before, after)
        require(identity(transformed) == edit["output"] and transformed.count(after) == edit["count"]
                and transformed.replace(after, before) == raw, "whole forward and global inverse")
        cursor, shifts, positions = 0, 0, []
        while True:
            at = raw.find(before, cursor)
            if at < 0:
                break
            positions.append(dict(before_byte_offset=at, after_byte_offset=at + shifts))
            shifts += len(after) - len(before)
            cursor = at + len(before)
        require(positions == edit["positions"], "all exact whole-source edit positions")
        inverse = transformed
        for position in reversed(positions):
            at = position["after_byte_offset"]
            require(inverse[at:at + len(after)] == after, "complete coordinate inverse interval")
            inverse = inverse[:at] + before + inverse[at + len(after):]
        require(inverse == raw, "whole coordinate inverse restores every original byte")
        raw = transformed
    require(raw == actual and identity(raw) == ledger["output"]
            and ledger["only_schema_literals_changed"] is True, "only two complete schema literal edits")
    return dict(original=ledger["input"], received=identity(actual),
                edits=len(ledger["edits"]), complete_forward_and_both_inverses=True)


def validate_metadata(contract, run, jobs, artifacts, artifact=None):
    require(run["id"] == contract["run_id"] and run["head_sha"] == contract["run_head"]
            and run["repository"]["full_name"] == contract["repository"]
            and run["head_repository"]["full_name"] == contract["repository"]
            and run["repository"]["id"] == contract["repository_id"]
            and run["head_repository"]["id"] == contract["repository_id"]
            and run["workflow_id"] == contract["workflow_id"] and run["run_attempt"] == 1
            and run["event"] == "push" and run["head_branch"] == contract["branch"]
            and run["path"] == contract["original_workflow"], "exact original run, attempt, repository and workflow")
    require((run["status"], run["conclusion"]) in (("in_progress", None), ("completed", "failure")),
            "truthful unfinished or ultimately failed parent run, never inferred success")
    require(type(jobs["total_count"]) is int and jobs["total_count"] == len(jobs["jobs"]) == 1,
            "whole original single-job metadata page")
    job = jobs["jobs"][0]
    require(job["id"] == contract["job_id"] and job["run_id"] == run["id"]
            and job["head_sha"] == contract["run_head"] and job["run_attempt"] == 1
            and job["name"] == "native" and job["head_branch"] == contract["branch"],
            "exact original producing job")
    require((job["status"], job["conclusion"]) in (("in_progress", None), ("completed", "failure")),
            "truthful job status without requiring unfinished later uploads")
    steps = job["steps"]
    require(type(steps) is list and all(type(row["number"]) is int for row in steps)
            and len({row["number"] for row in steps}) == len(steps),
            "all complete official step records have unique numbers")
    by_number = {row["number"]: row for row in steps}
    for number, name in enumerate(contract["original_core_step_names"], 1):
        require(number in by_number and by_number[number]["name"] == name,
                "every original core workflow step name and number")
    for expected in contract["already_completed_steps"]:
        require(by_number[expected["number"]] == expected,
                "all already completed source/cold/application/join/archive/upload records unchanged")
    require(type(artifacts["total_count"]) is int
            and artifacts["total_count"] == len(artifacts["artifacts"])
            and 1 <= len(artifacts["artifacts"]) <= 4
            and len({row["id"] for row in artifacts["artifacts"]}) == len(artifacts["artifacts"]),
            "whole original artifact page, with no missing pagination or duplicate artifacts")
    require(all(row["name"] in contract["possible_original_artifact_names"]
                and row["workflow_run"]["id"] == run["id"]
                and row["workflow_run"]["head_sha"] == contract["run_head"]
                for row in artifacts["artifacts"]), "only original four application workflow outputs")
    matches = [row for row in artifacts["artifacts"] if row["id"] == contract["artifact_id"]]
    require(matches == [contract["complete_fixed_artifact"]],
            "entire finalized gate artifact object equals the original official list object")
    if artifact is not None:
        require(artifact == matches[0], "entire direct artifact endpoint equals its complete list record")
    return dict(run_status=run["status"], run_conclusion=run["conclusion"],
                job_status=job["status"], job_conclusion=job["conclusion"],
                complete_gate_artifact=matches[0],
                application_step_outcomes={str(n): by_number[n]["conclusion"] for n in (21, 22, 23, 24)},
                original_artifact_count=len(artifacts["artifacts"]))


def official(R, contract, token, directory):
    directory.mkdir(parents=True, exist_ok=False)
    values = {}
    for name, suffix in (
        ("run", "/actions/runs/" + str(contract["run_id"])),
        ("jobs", "/actions/runs/" + str(contract["run_id"]) + "/jobs?per_page=100"),
        ("artifacts", "/actions/runs/" + str(contract["run_id"]) + "/artifacts?per_page=100"),
        ("artifact", "/actions/artifacts/" + str(contract["artifact_id"]))):
        values[name] = R.api_json(contract, suffix, token, directory / (name + ".json"))
    observed = validate_metadata(contract, values["run"], values["jobs"], values["artifacts"], values["artifact"])
    return values, observed


def source_proof(lock_sha, output):
    require(__debug__ and sys.implementation.name == "cpython" and sys.version_info[:2] == (3, 12)
            and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
            and not sys.flags.optimize, "isolated original CPython3.12 -I -S -B")
    require(re.fullmatch("[0-9a-f]{64}", lock_sha) is not None, "complete source-lock pin")
    lock_raw, lock_physical = read_stable(HERE / "source-lock.json")
    require(len(lock_raw) <= 2 << 20 and identity(lock_raw)["sha256"] == lock_sha, "workflow-pinned whole source lock")
    lock = json.loads(lock_raw)
    require(lock["schema"] == "heptatorch.affinity3434.application-gate.source-lock.v1"
            and type(lock["files"]) is dict and lock["files"], "fixed complete source-lock schema")
    sources, facts = {}, {}
    for name, expected in sorted(lock["files"].items()):
        require(type(name) is str and str(PurePosixPath(name)) == name
                and name.startswith(NAMESPACE + "/") and ".." not in PurePosixPath(name).parts,
                "contained fixed receiver source")
        raw, physical = read_stable(ROOT / name, expected)
        sources[name] = raw
        facts[name] = dict(identity=identity(raw), physical={k: str(v) for k, v in physical.items()})
        if name.endswith(".py"):
            compile(raw, str(ROOT / name), "exec", dont_inherit=True, optimize=0)
    modules = []
    for leaf, module_name in (("original_zip_receiver.py", "fixed_complete_ZIP_reader"),
                             ("original_download_codec.py", "fixed_download_and_byte_codec"),
                             ("archive_reader.py", "fixed_complete_gzip_TAR_reader")):
        path = NAMESPACE + "/" + leaf
        module = types.ModuleType(module_name)
        module.__file__ = str(ROOT / path)
        exec(compile(sources[path], module.__file__, "exec", dont_inherit=True, optimize=0), module.__dict__)
        modules.append(module)
    P, R, A = modules
    require(P.parse_json(lock_raw) == lock, "duplicate-free whole source-lock JSON")
    contract = P.parse_json(sources[NAMESPACE + "/source-contract.json"])
    require(contract["repository"] == "TrillionniumFoundation/HeptaTorch"
            and contract["run_id"] == 50383691952 and contract["job_id"] == 155442972568
            and contract["run_head"] == "39a1718248241ca58634e7f2abaada5dd75f2bfc"
            and contract["artifact_id"] == 17268435533
            and contract["zip"] == dict(bytes=171068066,
                sha256="4f85307bcaa75b3722192a2c96b724115c400542bcf7daaed1ea2d98422861b7"),
            "one exact already-finalized original gate artifact")
    require(contract["zip_members"] == ["complete-evidence.tar.gz", "complete-archive.json"]
            and contract["source"] == SOURCE and contract["profile_spec"] == PROFILES,
            "fixed two-member ZIP and unchanged current3434 application source")
    copied = P.definitions(sources[NAMESPACE + "/receive.py"])
    original = P.definitions(sources[NAMESPACE + "/original_zip_receiver.py"])
    for name in ("need", "identity", "read_stable"):
        require(copied[name] == original[name], "complete original bootstrap body unchanged: " + name)
    join_raw = sources[NAMESPACE + "/original_join.py"]
    require(copied["compact_summary"] == P.definitions(join_raw)["compact_summary"],
            "whole original pure summary projection; no qualifier or join execution")
    constants = {node.targets[0].id: ast.literal_eval(node.value)
                 for node in ast.parse(join_raw).body
                 if isinstance(node, ast.Assign) and len(node.targets) == 1
                 and isinstance(node.targets[0], ast.Name)
                 and node.targets[0].id in ("PROFILES", "SOURCE", "GATE_PUBLICATION")}
    require(constants == dict(PROFILES=PROFILES, SOURCE=SOURCE, GATE_PUBLICATION=GATE_PUBLICATION),
            "whole original summary constants")
    archive_derivation = apply_archive_derivation(P,
        P.parse_json(sources[NAMESPACE + "/archive-derivation.json"]),
        sources[NAMESPACE + "/archive_reader.py"])
    snapshot = {name: P.parse_json(sources[NAMESPACE + "/original-" + name + ".json"])
                for name in ("run", "jobs", "artifacts")}
    observed = validate_metadata(contract, snapshot["run"], snapshot["jobs"], snapshot["artifacts"])
    original_workflow = P.parse_json(sources[NAMESPACE + "/original_workflow.json"])
    require(contract["original_core_step_names"] ==
            ["Set up job"] + [row["name"] for row in original_workflow["jobs"]["native"]["steps"]],
            "all exact original workflow core step names")
    original_gate_contract = P.parse_json(sources[NAMESPACE + "/original_gate_contract.json"])
    require(original_gate_contract["candidate"] == SOURCE and original_gate_contract["functions"] == 3434
            and original_gate_contract["units"] == 62 and original_gate_contract["cold_builds"] == 2,
            "whole original gate contract candidate and unchanged native plan")
    workflow_raw, workflow_physical = read_stable(ROOT / contract["current_workflow"])
    workflow = P.parse_json(workflow_raw)
    job = workflow["jobs"]["receive"]
    require(workflow["permissions"] == dict(contents="read", actions="read")
            and job["runs-on"] == "ubuntu-24.04" and job["timeout-minutes"] == 30
            and lock_sha in job["steps"][1]["run"] and lock_sha in job["steps"][2]["run"],
            "current fixed read-only workflow and complete source lock")
    for name, raw in sources.items():
        require(read_stable(ROOT / name, identity(raw))[0] == raw, "all complete fixed source bytes unchanged")
    require(read_stable(HERE / "source-lock.json") == (lock_raw, lock_physical)
            and read_stable(ROOT / contract["current_workflow"]) == (workflow_raw, workflow_physical),
            "whole source lock and workflow physically unchanged")
    report = dict(schema="heptatorch.affinity3434.application-gate.source-admission.v1",
        status="PASS_COMPLETE_FIXED_GATE_REPORT_RECEIVER_SOURCE_ONLY",
        source_lock=identity(lock_raw), complete_fixed_inputs=facts, complete_workflow=identity(workflow_raw),
        archive_reader_complete_derivation=archive_derivation, original_snapshot_observation=observed,
        current_run=int(os.environ["GITHUB_RUN_ID"]), current_head=os.environ["GITHUB_SHA"],
        original_ZIP_received=False, generic_controls_reexecuted=False,
        Python_source_compiled=True, archived_code_executed=False, compiler_executed=False,
        native_executed=False, Torch_executed=False, original_qualifiers_reexecuted=False,
        original_application_outcomes_changed=False, runtime_qualified=False, qualification="HOLD")
    P.save(output / "source-proof.json", report)
    return P, R, A, contract, report


def receive_archive(P, A, contract, zip_path, cache, output):
    zip_raw = read_stable(zip_path, contract["zip"])[0]
    zip_report = P.whole_zip(zip_raw, contract["zip_members"], {},
        contract["limits"]["maximum_outer_member_bytes"], cache / "ZIP")
    del zip_raw
    P.save(output / "complete-ZIP-readback.json", zip_report)
    members = zip_report["complete_members"]
    archive_path = cache / "ZIP/complete-members/complete-archive.json"
    archive_raw = read_stable(archive_path, members["complete-archive.json"]["identity"])[0]
    require(len(archive_raw) <= contract["limits"]["maximum_manifest_bytes"],
            "bounded complete original archive manifest")
    archive = P.parse_json(archive_raw)
    write_new(output / "complete-archive.json", archive_raw)
    require(archive["archive"] == members["complete-evidence.tar.gz"]["identity"],
            "original manifest names the exact entire gzip payload inside the fixed ZIP")
    rows = archive["complete_files"]
    require(type(rows) is list and 0 < len(rows) <= contract["limits"]["maximum_original_file_count"],
            "bounded complete original archive census taken from its fixed bytes")
    all_names = [row["path"] for row in rows]
    A.rows_and_extent(archive, len(rows))
    selected = [name for name in all_names if name.startswith("application-join/")]
    require(all(name.endswith(".json") for name in selected),
            "all original join directory payloads are retained whole JSON files")
    require(set(contract["required_join_members"]) <= set(selected), "original join and all three actual application reports")
    selected = sorted(set(selected) | (set(contract["gate_context_members"]) & set(all_names)))
    require(set(contract["required_gate_context_members"]) <= set(selected),
            "whole final gate registry, actual cold result and original custody result")
    pins = {row["path"]: row["identity"] for row in rows}
    require(0 < len(selected) <= contract["limits"]["maximum_selected_file_count"]
            and all(pins[name]["bytes"] <= contract["limits"]["maximum_member_bytes"] for name in selected)
            and sum(pins[name]["bytes"] for name in selected) <= contract["limits"]["maximum_selected_original_bytes"],
            "fixed complete selected-file and byte limits, never truncated")
    proof = A.materialize_and_receive(P, archive,
        cache / "ZIP/complete-members/complete-evidence.tar.gz", archive["archive"],
        len(rows), selected, cache, output / "selected")
    P.save(output / "complete-TAR-readback.json", proof)
    return archive, pins, selected, zip_report, proof


def bind_join_copies(P, contract, pins, selected, output):
    prefix = "application-join/"
    def raw(name):
        require(name in pins and name in selected, "one entire selected original")
        return read_stable(output / "selected" / name, pins[name])[0]
    report_raw = raw(prefix + "report.json")
    report = P.parse_json(report_raw)
    summary = P.parse_json(raw(prefix + "summary.json"))
    require(report["schema"] == "heptatorch.affinity3434.three-application-join.v1"
            and report["source"] == SOURCE and report["runtime_qualified"] is False
            and report["full_pytorch_rewrite_complete"] is False
            and report["native_executed_by_join"] is False and report["Torch_executed_by_join"] is False
            and report["old_qualifiers_reexecuted"] is False, "whole original bounded read-only join report")
    require(summary == compact_summary(report, identity(report_raw)),
            "every original summary value equals the original whole-report projection")
    observations = report.get("complete_input_observations", {})
    require(type(observations) is dict, "whole original join input observations")
    expected_copies, bindings = [], {}
    for label, row in observations.items():
        snapshot = row.get("snapshot")
        if snapshot is None:
            continue
        require(snapshot == "received/" + label + ".json"
                and str(PurePosixPath(snapshot)) == snapshot and ".." not in PurePosixPath(snapshot).parts,
                "one exact original snapshot label")
        name = prefix + snapshot
        payload = raw(name)
        require(identity(payload) == row["identity"], "whole original join snapshot identity")
        parsed = None
        if row["state"] == "READ":
            parsed = P.parse_json(payload)
            require(type(parsed) is dict, "whole original successfully read JSON object")
        else:
            require(row["state"] == "READ_ERROR", "failed copied input retains its original error")
        expected_copies.append(name)
        bindings[label] = dict(original_snapshot=name, complete_identity=identity(payload),
                               original_state=row["state"], original_path=row["path"],
                               complete_original_observation=row,
                               original_status=parsed.get("status") if parsed is not None else None)
    actual_copies = sorted(name for name in selected if name.startswith(prefix + "received/"))
    require(sorted(expected_copies) == actual_copies, "every original received copy accounted for without omission")
    for role in PROFILES:
        require(role + "-application" in bindings, "each original whole attempted application report")
    profile_observations = {}
    for role in PROFILES:
        app = P.parse_json(raw(prefix + "received/" + role + "-application.json"))
        q_name, b_name = role + "-qualification", role + "-binding"
        row = report.get("profiles", {}).get(role, {})
        if q_name in bindings and bindings[q_name]["original_state"] == "READ":
            q = P.parse_json(raw(prefix + "received/" + q_name + ".json"))
            if app.get("actual_qualification") is not None:
                require(app["actual_qualification"] == q, "whole application qualification copy equality")
            if b_name in bindings and q.get("binding_identity") is not None:
                require(q["binding_identity"] == bindings[b_name]["complete_identity"],
                        "whole binding identity from the original qualifier")
        if row.get("bounded_qualified") is not True:
            require(row.get("actual_counts") is None, "failed or missing original qualification keeps actual counts null")
        profile_observations[role] = dict(application_identity=bindings[role + "-application"]["complete_identity"],
            application_status=app.get("status"), original_join_status=row.get("status"),
            original_join_bounded_qualified=row.get("bounded_qualified"),
            original_join_actual_counts=row.get("actual_counts"),
            qualification_identity=bindings.get(q_name, {}).get("complete_identity"),
            binding_identity=bindings.get(b_name, {}).get("complete_identity"))
    result = dict(schema="heptatorch.affinity3434.application-gate.original-copy-bindings.v1",
        status="PASS_COMPLETE_ORIGINAL_JOIN_SNAPSHOT_IDENTITIES_ONLY",
        complete_report=identity(report_raw), original_summary=summary,
        complete_original_snapshot_bindings=bindings, original_profile_observations=profile_observations,
        all_original_copies_received_without_modification=True, original_failures_preserved=True,
        original_gate_registry_is_a_point_in_time_snapshot=True,
        snapshot_registry_not_conflated_with_later_custody_registry=True,
        original_summary_projection_recomputed=True, original_qualifiers_reexecuted=False,
        original_join_reexecuted=False, original14_fields_or_Owner_comparison_reexecuted=False,
        four_application_archives_received=False, final_all_application_certification="UNKNOWN",
        compiler_executed=False, native_executed=False, Torch_executed=False,
        runtime_qualified=False, qualification="HOLD")
    P.save(output / "complete-join-copy-bindings.json", result)
    return result


def export_complete(P, R, contract, selected, output):
    paths = ["source-admission/source-proof.json", "complete-archive.json",
             "complete-ZIP-readback.json", "complete-TAR-readback.json",
             "complete-official-custody.json", "complete-join-copy-bindings.json"]
    paths += ["official/" + phase + "/" + name + ".json"
              for phase in ("before", "after") for name in ("run", "jobs", "artifacts", "artifact")]
    paths += ["selected/" + name for name in selected]
    require(len(paths) == len(set(paths)), "every complete original or receiver report exported once")
    records, total, encoded = [], 0, 0
    for name in paths:
        raw = read_stable(output / name)[0]
        maximum = (contract["limits"]["maximum_member_bytes"] if name.startswith("selected/")
                   else contract["limits"]["maximum_new_proof_bytes"])
        require(len(raw) <= maximum, "each entire original or proof stays within the fixed budget")
        chunks = R.binary_chunks(name, raw, "complete-fixed-gate-original-or-receiver-proof")
        chars = sum(len(row["encoded"]) for row in chunks)
        total += len(raw)
        encoded += chars
        records.append(dict(path=name, identity=identity(raw), encoded_characters=chars,
                            chunk_count=len(chunks), compressed_identity=chunks[0]["compressed_identity"]))
    require(total <= contract["limits"]["maximum_total_export_bytes"], "complete uncompressed export budget")
    inventory = dict(schema="heptatorch.affinity3434.application-gate.complete-export.v1",
        status="COMPLETE_GATE_REPORT_EXPORT_PLAN", original_run=contract["run_id"],
        original_job=contract["job_id"], original_head=contract["run_head"],
        original_artifact=contract["artifact_id"], whole_original_ZIP=contract["zip"],
        files=records, file_count=len(records), complete_bytes=total,
        original_report_bytes_changed=False, original_report_bytes_truncated=False,
        native_executed=False, Torch_executed=False, qualification="HOLD")
    P.save(output / "export-inventory.json", inventory)
    inventory_raw = read_stable(output / "export-inventory.json")[0]
    initial = R.binary_chunks("export-inventory.json", inventory_raw, "complete-export-inventory-before-values")
    all_encoded = encoded + sum(len(row["encoded"]) for row in initial)
    require(all_encoded <= contract["limits"]["maximum_encoded_characters"],
            "fixed complete encoded stdout budget; excess fails without truncation")
    for row in initial:
        emit(row)
    for record in records:
        raw = read_stable(output / record["path"], record["identity"])[0]
        chunks = R.binary_chunks(record["path"], raw, "complete-fixed-gate-original-or-receiver-proof")
        require(len(chunks) == record["chunk_count"]
                and sum(len(row["encoded"]) for row in chunks) == record["encoded_characters"]
                and chunks[0]["compressed_identity"] == record["compressed_identity"],
                "entire previously planned stream remains identical")
        for row in chunks:
            emit(row)
    return dict(inventory=identity(inventory_raw), file_count=len(records) + 1,
                complete_bytes=total + len(inventory_raw), encoded_characters=all_encoded,
                complete_original_report_export=True)


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False, description=__doc__)
    parser.add_argument("--source-lock-sha256", required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--cache", type=Path)
    parser.add_argument("--zip", type=Path)
    parser.add_argument("--check-only", action="store_true")
    args = parser.parse_args()
    output = args.output.absolute()
    output.mkdir(parents=True, exist_ok=False)
    require(output.resolve(strict=True) == output, "fresh canonical receiver output")
    source_output = output if args.check_only else output / "source-admission"
    source_output.mkdir(parents=True, exist_ok=True)
    try:
        P, R, A, contract, source_report = source_proof(args.source_lock_sha256, source_output)
        if args.check_only:
            emit(source_report)
            return
        require(args.cache is not None, "separate bounded archive cache is explicit")
        cache = args.cache.absolute()
        cache.mkdir(parents=True, exist_ok=False)
        require(cache.resolve(strict=True) == cache and not cache.is_relative_to(output)
                and not output.is_relative_to(cache), "cache and all retained reports are distinct")
        token = os.environ.pop("GITHUB_TOKEN")
        try:
            before, before_observed = official(R, contract, token, output / "official/before")
            if args.zip is None:
                zip_path = cache / "original-gate-artifact.zip"
                R.download(contract, token, zip_path)
            else:
                zip_path = args.zip.absolute()
                require(not zip_path.is_relative_to(output) and not zip_path.is_relative_to(cache),
                        "supplied exact ZIP is a separate read-only input")
                read_stable(zip_path, contract["zip"])
            archive, pins, selected, zip_report, tar_report = receive_archive(
                P, A, contract, zip_path, cache, output)
            bindings = bind_join_copies(P, contract, pins, selected, output)
            after, after_observed = official(R, contract, token, output / "official/after")
        finally:
            del token
        require(before["artifact"] == after["artifact"] == contract["complete_fixed_artifact"],
                "finalized selected artifact unchanged during complete receipt")
        require(not (before_observed["run_status"] == "completed" and after_observed["run_status"] != "completed")
                and not (before_observed["job_status"] == "completed" and after_observed["job_status"] != "completed"),
                "parent progress can advance but is never forged or regressed")
        custody = dict(schema="heptatorch.affinity3434.application-gate.official-custody.v1",
            before=before, after=after, before_observation=before_observed, after_observation=after_observed,
            whole_finalized_artifact_unchanged=True, parent_metadata_may_advance=True,
            parent_terminal_required=False, parent_success_claimed=False,
            original_source_run=contract["run_id"], original_source_head=contract["run_head"],
            original_application_outcomes_changed=False, four_archives_received=False,
            native_executed=False, Torch_executed=False, qualification="HOLD")
        P.save(output / "complete-official-custody.json", custody)
        exported = export_complete(P, R, contract, selected, output)
        result = dict(schema="heptatorch.affinity3434.application-gate.result.v1",
            status="PASS_COMPLETE_FINALIZED_GATE_ARTIFACT_REPORT_BYTES_ONLY",
            current_run=int(os.environ["GITHUB_RUN_ID"]), current_head=os.environ["GITHUB_SHA"],
            current_run_attempt=int(os.environ["GITHUB_RUN_ATTEMPT"]),
            original_run=contract["run_id"], original_job=contract["job_id"],
            original_head=contract["run_head"], original_artifact=contract["artifact_id"],
            whole_original_ZIP=contract["zip"], whole_original_gzip=archive["archive"],
            whole_original_TAR=tar_report["complete_materialized_TAR_identity"],
            complete_original_file_count=tar_report["original_file_count"],
            complete_selected_original_file_count=len(selected),
            complete_export=exported, actual_parent_observation=after_observed,
            original_profile_observations=bindings["original_profile_observations"],
            original_join_status=bindings["original_summary"]["status"],
            all_original_archive_members_received=True, original_failures_preserved=True,
            original_report_bytes_changed=False, original_report_bytes_truncated=False,
            archived_code_executed=False, original_qualifiers_reexecuted=False,
            compiler_executed=False, native_executed=False, Torch_executed=False,
            four_application_archives_received=False, final_all_application_certification="UNKNOWN",
            runtime_qualified=False, full_pytorch_rewrite_complete=False, qualification="HOLD")
        P.save(output / "result.json", result)
        emit(result)
    except BaseException:
        write_new(output / "failure.txt", traceback.format_exc().encode("utf-8"))
        raise


if __name__ == "__main__":
    main()
