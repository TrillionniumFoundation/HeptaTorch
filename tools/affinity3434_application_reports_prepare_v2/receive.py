#!/usr/bin/env python3
"""Read three fixed original application archives and preserve complete failed reports.
Prepare exact lossless parts and full read-only case diagnostics; no original program,
qualifier, compiler, native process or Torch calculation is run by this receiver.
"""
import argparse
import ast
import base64
import zlib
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
NAMESPACE = "tools/affinity3434_application_reports_prepare_v2"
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
        raise AssertionError("fixed affinity3434 original-report prepare v2: " + reason)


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
    require(lock["schema"] == "heptatorch.affinity3434.application-report-preparation.source-lock.v2"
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
    require(contract["current_namespace"] == NAMESPACE and contract["parent_terminal_required"] is True,
            "isolated v2 prepare retains the actual completed-failure original run")
    summary_raw = sources[NAMESPACE + "/actual-terminal-summary.json"]
    require(identity(summary_raw) == contract["actual_terminal_summary"],
            "complete original terminal stdout summary identity")
    summary = P.parse_json(summary_raw)
    require(summary["complete_report"] == contract["known_exact_original_report_pins"]["application-join/report.json"]
            and summary["source"] == SOURCE and summary["all_three_bounded_qualified"] is False,
            "known complete original join report, no all-profile success inferred")
    for role in PROFILES:
        for label in ("application", "qualification", "binding"):
            key = "application-join/received/" + role + "-" + label + ".json"
            require(summary["profiles"][role]["reports"][label]["identity"] ==
                    contract["known_exact_original_report_pins"][key],
                    "all nine exact original report identities from the complete official stdout summary")
    require(sum(row["bytes"] for row in contract["known_exact_original_report_pins"].values()) ==
            contract["known_exact_original_report_bytes"] == 368184806
            and contract["window_plan"]["maximum_original_gate_selected_bytes"] ==
                contract["known_exact_original_report_bytes"] + contract["limits"]["maximum_selected_original_bytes"]
            and contract["window_plan"]["part_bytes"] == 1048576
            and contract["window_plan"]["maximum_window_encoded_characters"] ==
                contract["limits"]["maximum_encoded_characters"] == 16777216
            and contract["window_plan"]["maximum_window_part_encoded_characters"] +
                contract["window_plan"]["maximum_window_index_encoded_characters"] == 16777216,
            "actual fixed large-report extents and bounded lossless original-codec windows")
    receiver_derivation = P.parse_json(sources[NAMESPACE + "/receiver-derivation.json"])
    receiver_inverse = apply_complete_source_edits(receiver_derivation,
        sources[NAMESPACE + "/original_gate_receiver.py"], sources[NAMESPACE + "/receive.py"])
    Q, ordinary_proof = admit_ordinary_reader(P, sources)
    D, diagnostic_proof = admit_diagnostic(P, contract, sources)
    workflow_raw, workflow_physical = read_stable(ROOT / contract["current_workflow"])
    workflow = P.parse_json(workflow_raw)
    job = workflow["jobs"]["prepare"]
    require(workflow["permissions"] == dict(contents="read", actions="read")
            and job["runs-on"] == "ubuntu-24.04" and job["timeout-minutes"] == 30
            and lock_sha in job["steps"][1]["run"] and lock_sha in job["steps"][2]["run"],
            "current fixed read-only workflow and complete source lock")
    for name, raw in sources.items():
        require(read_stable(ROOT / name, identity(raw))[0] == raw, "all complete fixed source bytes unchanged")
    require(read_stable(HERE / "source-lock.json") == (lock_raw, lock_physical)
            and read_stable(ROOT / contract["current_workflow"]) == (workflow_raw, workflow_physical),
            "whole source lock and workflow physically unchanged")
    report = dict(schema="heptatorch.affinity3434.application-report-preparation.source-admission.v2",
        status="PASS_COMPLETE_FIXED_ORIGINAL_REPORT_PREPARATION_SOURCE_ONLY",
        source_lock=identity(lock_raw), complete_fixed_inputs=facts, complete_workflow=identity(workflow_raw),
        archive_reader_complete_derivation=archive_derivation, original_snapshot_observation=observed,
        complete_receiver_derivation=receiver_inverse, ordinary_reader_complete_derivation=ordinary_proof,
        diagnostic_complete_source_derivation=diagnostic_proof,
        current_run=int(os.environ["GITHUB_RUN_ID"]), current_head=os.environ["GITHUB_SHA"],
        original_ZIP_received=False, generic_controls_reexecuted=False,
        Python_source_compiled=True, archived_code_executed=False, compiler_executed=False,
        native_executed=False, Torch_executed=False, original_qualifiers_reexecuted=False,
        original_application_outcomes_changed=False, runtime_qualified=False, qualification="HOLD")
    P.save(output / "source-proof.json", report)
    return P, R, A, Q, D, contract, report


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
    exact = contract["known_exact_original_report_pins"]
    require(set(exact) <= set(selected) and all(pins[name] == pin for name, pin in exact.items()),
            "all ten complete large original reports have their actual independent fixed identities")
    other = [name for name in selected if name not in exact]
    require(0 < len(selected) <= contract["limits"]["maximum_selected_file_count"]
            and all(pins[name]["bytes"] <= contract["limits"]["maximum_member_bytes"] for name in other)
            and sum(pins[name]["bytes"] for name in other) <= contract["limits"]["maximum_selected_original_bytes"]
            and sum(pins[name]["bytes"] for name in selected) <=
                contract["window_plan"]["maximum_original_gate_selected_bytes"],
            "only fixed known large originals use their exact extents; all other complete files keep original bounds")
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
    fixed_summary_raw = read_stable(HERE / "actual-terminal-summary.json", contract["actual_terminal_summary"])[0]
    require(summary == P.parse_json(fixed_summary_raw),
            "all actual original join values also equal the whole terminal official-log summary")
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


def apply_complete_source_edits(ledger, original, expected):
    require(identity(original) == ledger["input"], "whole independent source derivation input")
    raw = original
    for edit in ledger["edits"]:
        before, after = edit["before"].encode(), edit["after"].encode()
        count = edit["count"]
        require(identity(raw) == edit["input"] and raw.count(before) == count and count > 0,
                "whole original edit input and occurrence count")
        transformed = raw.replace(before, after)
        require(identity(transformed) == edit["output"] and transformed.count(after) == count
                and transformed.replace(after, before) == raw,
                "entire source forward and global inverse")
        positions, cursor, shift = [], 0, 0
        while True:
            at = raw.find(before, cursor)
            if at < 0:
                break
            positions.append(dict(before_byte_offset=at, after_byte_offset=at + shift))
            cursor = at + len(before)
            shift += len(after) - len(before)
        require(positions == edit["positions"], "all original source edit coordinates")
        inverted = transformed
        for position in reversed(positions):
            at = position["after_byte_offset"]
            require(inverted[at:at + len(after)] == after, "whole coordinate inverse interval")
            inverted = inverted[:at] + before + inverted[at + len(after):]
        require(inverted == raw, "whole coordinate inverse restores every source byte")
        raw = transformed
    require(raw == expected and identity(raw) == ledger["output"], "complete derived production source")
    return dict(input=ledger["input"], output=ledger["output"], edits=len(ledger["edits"]),
                whole_forward_global_and_coordinate_inverses=True)


def admit_diagnostic(P, contract, sources):
    subject = P.parse_json(sources[NAMESPACE + "/diagnostic-source-provenance.json"])
    raw = sources[NAMESPACE + "/diagnostic.py"]
    require(identity(raw) == contract["actual_diagnostic_source"] == subject["diagnostic_identity"]
            and identity(sources[NAMESPACE + "/diagnostic-source-provenance.json"]) ==
                contract["diagnostic_source_provenance"]
            and subject["fixed_application_commit"] == contract["run_head"]
            and raw == subject["complete_diagnostic_source"].encode(),
            "entire fixed read-only diagnostic and original-source provenance")
    originals = subject["complete_original_sources"]
    require(set(originals) == {role + "/" + leaf for role in ("native22", "retained")
            for leaf in ("qualify.py", "native.py", "torch_case.py")},
            "exact six complete original diagnostic interfaces")
    for name, row in originals.items():
        role, leaf = name.split("/")
        expected_path = PROFILES[role]["namespace"] + "/" + leaf
        require(row["commit"] == contract["run_head"] and row["path"] == expected_path
                and row["repository"] == contract["repository"]
                and identity(row["complete_text"].encode()) == row["identity"] ==
                    dict(bytes=row["identity"]["bytes"] if leaf == "torch_case.py" else row["bytes"],
                         sha256=row["identity"]["sha256"] if leaf == "torch_case.py" else row["sha256"])
                and row["identity"] == contract["application_archives"][role]
                    ["complete_staged_input_pins"]["staged-repository/" + expected_path],
                "each complete fixed original native/qualifier/Torch source bound to the archive-stage pin")
        compile(row["complete_text"], expected_path, "exec", dont_inherit=True, optimize=0)
    derivation = apply_complete_source_edits(subject["derivation"],
        subject["complete_initial_draft"].encode(), raw)
    module = types.ModuleType("fixed_original_application_failure_diagnostic")
    module.__file__ = str(HERE / "diagnostic.py")
    exec(compile(raw, module.__file__, "exec", dont_inherit=True, optimize=0), module.__dict__)
    require(tuple(module.TENSOR_FIELDS) == ("dtype", "element_size", "shape", "strides", "numel",
            "storage_bytes", "storage_offset_elements", "version", "requires_grad", "is_leaf", "is_view",
            "logical_bytes", "logical_bytes_hex", "storage_bytes_hex") and module.CURRENT_SOURCE == SOURCE,
            "entire original14 field order and fixed current3434 source")
    return module, dict(module=identity(raw), complete_original_sources=6,
                        complete_derivation=derivation, actual_diagnosis_executed=False,
                        original_qualifier_imported=False, native_executed=False, Torch_executed=False)


def admit_ordinary_reader(P, sources):
    ledger = P.parse_json(sources[NAMESPACE + "/ordinary-reader-derivation.json"])
    require(ledger["schema"] == "heptatorch.affinity3434.original-ordinary-archive-reader-assembly.v1"
            and ledger["entire_unchanged_definition_count"] == 10
            and ledger["whole_derived_definition_count"] == 1,
            "whole fixed ordinary ZIP/XZ/TAR reader assembly")
    original_paths = {
        "tools/current_f32_small_reduce_failure_recovery_v1/receive.py": "original_ordinary_receiver.py",
        "tools/current_f32_opcode69_view_success_reports_v1/receive.py": "original_ordinary_success_receiver.py"}
    joined = []
    for part in ledger["complete_source_assembly"]:
        raw = part["source"].encode("utf-8")
        require(identity(raw) == part["identity"], "entire assembled ordinary reader component")
        if part["kind"] != "literal":
            parent = sources[NAMESPACE + "/" + original_paths[part["path"]]]
            require(identity(parent) == ledger["original_whole_sources"][part["path"]],
                    "whole independent ordinary archive reader source")
            original = (part["original_source"] if part["kind"] == "whole_definition_derivation"
                        else part["source"]).encode("utf-8")
            start = part["offset"]
            require(parent[start:start + len(original)] == original and parent.count(original) == 1,
                    "complete original definition at its exact whole-source offset")
            if part["kind"] == "whole_definition_derivation":
                current = original
                for edit in part["edits"]:
                    before, after = edit["before"].encode(), edit["after"].encode()
                    require(identity(current) == edit["input"] and current.count(before) == edit["count"] == 1,
                            "ordinary TAR derivation whole input")
                    next_source = current.replace(before, after)
                    require(identity(next_source) == edit["output"] and next_source.count(after) == 1
                            and next_source.replace(after, before) == current,
                            "whole ordinary TAR forward/global inverse")
                    at = edit["positions"][0]["before_byte_offset"]
                    require(at == current.index(before) == edit["positions"][0]["after_byte_offset"]
                            and next_source[:at] + before + next_source[at + len(after):] == current,
                            "whole ordinary TAR coordinate inverse")
                    current = next_source
                require(current == raw, "only helper rename and exact current staging-custody path")
        joined.append(raw + part.get("source_suffix", "").encode())
    module_raw = b"".join(joined)
    require(module_raw == sources[NAMESPACE + "/ordinary_archive_reader.py"]
            and identity(module_raw) == ledger["module"],
            "every complete ordinary archive reader byte comes from the fixed original definitions")
    module = types.ModuleType("fixed_ordinary_application_archive_reader")
    module.__file__ = str(HERE / "ordinary_archive_reader.py")
    exec(compile(module_raw, module.__file__, "exec", dont_inherit=True, optimize=0), module.__dict__)
    return module, dict(module=identity(module_raw), entire_unchanged_definitions=10,
        complete_whole_definition_derivation=True, old_controls_reexecuted=False,
        archived_code_executed=False)


def ordinary_official(R, contract, role, token, directory):
    directory.mkdir(parents=True, exist_ok=False)
    spec = contract["application_archives"][role]
    artifact = R.api_json(contract, "/actions/artifacts/" + str(spec["artifact_id"]),
                          token, directory / "artifact.json")
    require(artifact["id"] == spec["artifact_id"] and artifact["name"] == spec["artifact_name"]
            and artifact["size_in_bytes"] == spec["zip"]["bytes"]
            and artifact["digest"] == "sha256:" + spec["zip"]["sha256"]
            and artifact["expired"] is False
            and artifact["workflow_run"]["id"] == contract["run_id"]
            and artifact["workflow_run"]["head_sha"] == contract["run_head"]
            and artifact["workflow_run"]["head_branch"] == contract["branch"]
            and artifact["workflow_run"]["repository_id"] == contract["repository_id"]
            and artifact["workflow_run"]["head_repository_id"] == contract["repository_id"],
            "one already-finalized exact original failed application artifact")
    return artifact


def ordinary_manifest(P, Q, contract, role, zip_report, directory, output):
    limits = contract["application_limits"]
    metadata = {}
    for name in ("manifest.json", "checksums.json", "readback.json"):
        pin = zip_report["complete_members"][name]["identity"]
        require(pin["bytes"] <= limits["maximum_manifest_bytes"], "bounded whole original ordinary archive metadata")
        raw, physical = read_stable(directory / name, pin)
        metadata[name] = dict(identity=pin, physical=physical, value=P.parse_json(raw))
        write_new(output / "archive-metadata" / name, raw)
    manifest, checksums, readback = (metadata[name]["value"]
        for name in ("manifest.json", "checksums.json", "readback.json"))
    xz = zip_report["complete_members"]["evidence.tar.xz"]["identity"]
    require(set(manifest) == {"schema", "root", "files", "file_count", "file_bytes"}
            and manifest["schema"] == "heptatorch.current-f32-small-reduce.whole-native-evidence.v1"
            and manifest["root"] == contract["application_archives"][role]["root"]
            and type(manifest["files"]) is dict
            and manifest["file_count"] == len(manifest["files"])
            and 0 < manifest["file_count"] <= limits["maximum_original_file_count"],
            "entire fixed original ordinary manifest, actual root and full member census")
    require(checksums == dict(archive=xz, manifest=metadata["manifest.json"]["identity"])
            and set(readback) == {"schema", "status", "native_build_success_inferred",
                "native_qualification_inferred", "Torch_qualification_inferred", "transport_only",
                "file_count", "file_bytes", "archive", "manifest", "checksums",
                "every_member_whole_SHA256_verified", "complete_original_inventory_reread"}
            and readback["schema"] == "heptatorch.current-f32-small-reduce.whole-native-archive-readback.v1"
            and readback["status"] == "PASS_COMPLETE_NATIVE_EVIDENCE_TAR_READBACK"
            and readback["archive"] == xz and readback["manifest"] == metadata["manifest.json"]["identity"]
            and readback["checksums"] == metadata["checksums.json"]["identity"]
            and readback["file_count"] == manifest["file_count"] and readback["file_bytes"] == manifest["file_bytes"]
            and readback["transport_only"] is True
            and readback["every_member_whole_SHA256_verified"] is True
            and readback["complete_original_inventory_reread"] is True
            and all(readback[k] is False for k in ("native_build_success_inferred",
                "native_qualification_inferred", "Torch_qualification_inferred")),
            "all complete original ordinary checksums and original archive-readback fields")
    physical_fields = {"st_dev", "st_ino", "st_mode", "st_nlink", "st_size", "st_mtime_ns", "st_ctime_ns"}
    total = 0
    for name, row in manifest["files"].items():
        Q.canonical_member(name)
        require(set(row) == {"identity", "physical", "mode"}
                and set(row["identity"]) == {"bytes", "sha256"}
                and type(row["identity"]["bytes"]) is int and row["identity"]["bytes"] >= 0
                and re.fullmatch("[0-9a-f]{64}", row["identity"]["sha256"]) is not None
                and set(row["physical"]) == physical_fields
                and all(type(v) is int for v in row["physical"].values())
                and row["physical"]["st_size"] == row["identity"]["bytes"]
                and stat.S_ISREG(row["physical"]["st_mode"]) and row["physical"]["st_nlink"] == 1
                and type(row["mode"]) is int and row["mode"] == stat.S_IMODE(row["physical"]["st_mode"]),
                "every complete original ordinary identity, physical record and mode")
        total += row["identity"]["bytes"]
        require(total <= limits["maximum_tar_bytes"], "original whole ordinary payload byte budget")
    require(total == manifest["file_bytes"], "every whole original ordinary payload counted")
    for path, pin in contract["application_archives"][role]["complete_staged_input_pins"].items():
        require(path in manifest["files"] and manifest["files"][path]["identity"] == pin,
                "every complete original staged source retains its independent fixed identity")
    return manifest, metadata, xz


def receive_application(P, R, Q, contract, role, token, cache, output):
    spec, limits = contract["application_archives"][role], contract["application_limits"]
    target = output / "applications" / role
    target.mkdir(parents=True, exist_ok=False)
    directory = cache / "applications" / role
    directory.mkdir(parents=True, exist_ok=False)
    before = ordinary_official(R, contract, role, token, target / "official/before")
    original = dict(repository=contract["repository"], artifact_id=spec["artifact_id"], zip=spec["zip"])
    path = directory / "original-application.zip"
    R.download(original, token, path)
    zip_raw = read_stable(path, spec["zip"])[0]
    require(len(zip_raw) <= limits["maximum_original_zip_bytes"], "fixed original application ZIP bound")
    zip_report = Q.whole_zip(zip_raw,
        ["evidence.tar.xz", "manifest.json", "checksums.json", "readback.json"], {},
        limits["maximum_original_zip_bytes"], directory / "ZIP")
    del zip_raw
    P.save(target / "complete-ZIP-readback.json", zip_report)
    manifest, metadata, xz = ordinary_manifest(P, Q, contract, role, zip_report,
        directory / "ZIP/complete-members", target)
    gate_prefix = output / "selected/application-join/received"
    app_raw = read_stable(gate_prefix / (role + "-application.json"),
        contract["known_exact_original_report_pins"]["application-join/received/" + role + "-application.json"])[0]
    q_raw = read_stable(gate_prefix / (role + "-qualification.json"),
        contract["known_exact_original_report_pins"]["application-join/received/" + role + "-qualification.json"])[0]
    qualifier = P.parse_json(q_raw)
    require(qualifier["schema"] == PROFILES[role]["qualification_schema"]
            and qualifier["status"] == "FAIL_BOUNDED_ACTUAL_QUALIFICATION"
            and qualifier["runtime_qualified"] is False
            and qualifier["full_pytorch_rewrite_complete"] is False
            and qualifier["native_executed_by_reader"] is False and qualifier["Torch_executed_by_reader"] is False
            and qualifier["qualification"] == "HOLD" and type(qualifier["captured_inputs"]) is dict,
            "entire actual original failed qualifier and its exact captured-input directory")
    expected = {}
    for label, member in (("application", "application/report.json"),
                          ("qualification", "application/qualification/report.json"),
                          ("binding", "application/cold-binding/binding.json")):
        expected[member] = spec["whole_original_reports"][label]["identity"]
    original_inputs = {}
    for label in ("native", "pure", "reference"):
        member = "application/" + label + "/report.json"
        complete_path = spec["root"] + "/" + member
        require(complete_path in qualifier["captured_inputs"],
                "original failed qualifier actually read the requested whole " + label + " report")
        row = qualifier["captured_inputs"][complete_path]
        expected[member] = row["identity"]
        original_inputs[label] = dict(member=member, original_path=complete_path, complete_captured_input=row)
    selected = sorted(set(expected) | {"staged-repository/stage-custody.json", "workflow-archive-context.json"})
    require(len(selected) + 3 <= limits["maximum_selected_files"]
            and all(name in manifest["files"] for name in selected),
            "all and only eight exact selected original app members and three ZIP metadata files")
    for name, pin in expected.items():
        require(manifest["files"][name]["identity"] == pin,
                "original qualifier or gate input identity also equals complete application manifest")
    for label, row in original_inputs.items():
        require(manifest["files"][row["member"]]["physical"] == row["complete_captured_input"]["physical"],
                "entire original report physical record agrees across qualifier read and archive")
    selected_bytes = sum(manifest["files"][name]["identity"]["bytes"] for name in selected)
    selected_bytes += sum(row["identity"]["bytes"] for row in metadata.values())
    require(all(manifest["files"][name]["identity"]["bytes"] <= limits["maximum_selected_member_bytes"]
                for name in selected) and selected_bytes <= limits["maximum_selected_total_bytes"],
            "every full selected original app report remains within the original ordinary-receiver budgets")
    tar_contract = dict(known_zip_member_pins={"evidence.tar.xz": xz},
        limits=dict(maximum_tar_bytes=limits["maximum_tar_bytes"],
                    xz_decoder_memory_bytes=limits["xz_decoder_memory_bytes"],
                    maximum_selected_member_bytes=limits["maximum_selected_member_bytes"]))
    tar_report, stage_raw = Q.application_complete_tar(
        directory / "ZIP/complete-members/evidence.tar.xz", manifest, selected, tar_contract, target)
    require(stage_raw is not None, "complete actual current staged-repository custody received")
    require(read_stable(target / "selected/application/report.json", expected["application/report.json"])[0] == app_raw
            and read_stable(target / "selected/application/qualification/report.json",
                            expected["application/qualification/report.json"])[0] == q_raw,
            "the original gate copies and the failed app archive retain exactly the same complete raw reports")
    after = ordinary_official(R, contract, role, token, target / "official/after")
    require(before == after, "entire finalized original failed app artifact object unchanged")
    P.save(target / "complete-TAR-readback.json", tar_report)
    binding = dict(schema="heptatorch.affinity3434.application-report-preparation.original-app-binding.v2",
        role=role, original_artifact_before=before, original_artifact_after=after,
        original_ZIP=spec["zip"], complete_original_XZ=xz,
        complete_original_manifest=metadata["manifest.json"]["identity"],
        complete_original_manifest_file_count=manifest["file_count"],
        complete_original_manifest_file_bytes=manifest["file_bytes"],
        complete_qualifier_captured_report_inputs=original_inputs,
        complete_stage_source_pins=spec["complete_staged_input_pins"],
        gate_application_copy_equals_original_archive=True,
        gate_qualification_copy_equals_original_archive=True,
        all_original_TAR_members_and_payloads_received=True,
        all_original_physical_report_records_verified=True,
        original_qualifier_reexecuted=False, archived_code_executed=False,
        native_executed=False, Torch_executed=False, original_failure_reclassified=False,
        original_failures_preserved=True, qualification="HOLD")
    P.save(target / "complete-original-app-binding.json", binding)
    report_raw = {}
    for label, row in original_inputs.items():
        report_raw[label] = read_stable(target / "selected" / row["member"], expected[row["member"]])[0]
    files = ["applications/" + role + "/selected/" + name for name in selected]
    files += ["applications/" + role + "/archive-metadata/" + name for name in metadata]
    proofs = ["applications/" + role + "/" + name for name in (
        "complete-ZIP-readback.json", "complete-TAR-readback.json", "complete-original-app-binding.json",
        "official/before/artifact.json", "official/after/artifact.json")]
    return dict(qualifier_raw=q_raw, report_raw=report_raw, files=files, proofs=proofs,
                binding=binding, selected_bytes=selected_bytes)



def emit_complete_diagnostic(P, R, contract, role, application, diagnostic_module, output):
    original = {name: P.parse_json(raw) for name, raw in application["report_raw"].items()}
    qualifier = P.parse_json(application["qualifier_raw"])
    diagnostic = diagnostic_module.diagnose(role, qualifier,
        original["native"], original["pure"], original["reference"])
    require(type(diagnostic) is dict, "one complete derived read-only failure diagnostic")
    path = output / "diagnostics" / (role + ".json")
    raw = (json.dumps(diagnostic, sort_keys=True, indent=2, allow_nan=False) + "\n").encode("ascii")
    require(len(raw) <= contract["window_plan"]["maximum_diagnostic_total_bytes"],
            "whole diagnostic file bounded without trimming any selected observation")
    write_new(path, raw)
    chunks = R.binary_chunks("diagnostics/" + role + ".json", raw,
                             "complete-read-only-original-failure-diagnostic")
    encoded = sum(len(row["encoded"]) for row in chunks)
    require(encoded <= contract["limits"]["maximum_encoded_characters"],
            "whole early diagnostic encoded stdout budget; no partial diagnostic is presented as complete")
    receipt = dict(schema="heptatorch.affinity3434.application-report-preparation.diagnostic.v2",
        status="COMPLETE_READ_ONLY_ORIGINAL_FAILURE_DIAGNOSTIC",
        role=role, original_gate_artifact=contract["artifact_id"],
        original_application_artifact=contract["application_archives"][role]["artifact_id"],
        complete_original_qualification=identity(application["qualifier_raw"]),
        complete_original_report_inputs={name: identity(value) for name, value in application["report_raw"].items()},
        diagnostic_identity=identity(raw), compressed_identity=chunks[0]["compressed_identity"],
        encoded_characters=encoded, chunk_count=len(chunks),
        original_failure_preserved=True, original_qualifier_reexecuted=False,
        native_executed=False, Torch_executed=False, qualification="HOLD")
    emit(receipt)
    for row in chunks:
        emit(row)
    P.save(output / "diagnostics" / (role + "-receipt.json"), receipt)
    return dict(path="diagnostics/" + role + ".json",
                receipt_path="diagnostics/" + role + "-receipt.json", receipt=receipt)



def prepare_complete_parts(P, R, contract, selected, applications, diagnostics, output, handoff):
    handoff.mkdir(parents=True, exist_ok=False)
    require(handoff.resolve(strict=True) == handoff and not handoff.is_relative_to(output)
            and not output.is_relative_to(handoff), "one fresh separate durable report-part artifact root")
    paths = ["source-admission/source-proof.json", "complete-archive.json",
             "complete-ZIP-readback.json", "complete-TAR-readback.json",
             "complete-official-custody.json", "complete-join-copy-bindings.json"]
    paths += ["official/" + phase + "/" + name + ".json"
              for phase in ("before", "after") for name in ("run", "jobs", "artifacts", "artifact")]
    paths += ["selected/" + name for name in selected]
    app_files, app_proofs = [], []
    for application in applications:
        app_files.extend(application["files"])
        app_proofs.extend(application["proofs"])
    diagnostic_files = [row["path"] for row in diagnostics]
    diagnostic_proofs = [row["receipt_path"] for row in diagnostics]
    paths += app_files + app_proofs + diagnostic_files + diagnostic_proofs
    require(len(paths) == len(set(paths)) and len(paths) <= contract["window_plan"]["maximum_export_files"],
            "all exact complete source/proof/original/diagnostic files once")
    files, parts, total = [], [], 0
    proof_bytes = diagnostic_bytes = 0
    app_file_set, diagnostic_set = set(app_files), set(diagnostic_files)
    piece_directory = handoff / "pieces"
    piece_directory.mkdir()
    for file_index, name in enumerate(paths):
        raw, physical = read_stable(output / name)
        whole = identity(raw)
        if name in diagnostic_set:
            diagnostic_bytes += len(raw)
            require(diagnostic_bytes <= contract["window_plan"]["maximum_diagnostic_total_bytes"],
                    "all complete read-only diagnostics share one finite total budget")
            classification = "complete-derived-diagnostic"
        elif name.startswith("selected/"):
            original_name = name[len("selected/"):]
            exact = contract["known_exact_original_report_pins"].get(original_name)
            if exact is not None:
                require(whole == exact, "every known complete large original retains its actual fixed identity")
            else:
                require(len(raw) <= contract["limits"]["maximum_member_bytes"],
                        "every other entire original retains the original per-file bound")
            classification = "complete-original-gate-file"
        elif name in app_file_set:
            require(len(raw) <= contract["application_limits"]["maximum_selected_member_bytes"],
                    "whole selected ordinary application file retains its original64MiB bound")
            classification = "complete-original-application-file"
        else:
            proof_bytes += len(raw)
            require(len(raw) <= contract["limits"]["maximum_new_proof_bytes"]
                    and proof_bytes <= contract["limits"]["maximum_total_export_bytes"] -
                                       contract["limits"]["maximum_selected_original_bytes"],
                    "all complete ordinary receiver proofs retain original individual and total overhead bounds")
            classification = "complete-receiver-proof"
        count = max(1, (len(raw) + contract["window_plan"]["part_bytes"] - 1) //
                       contract["window_plan"]["part_bytes"])
        file_parts = []
        for ordinal in range(count):
            at = ordinal * contract["window_plan"]["part_bytes"]
            part_raw = raw[at:at + contract["window_plan"]["part_bytes"]]
            index = len(parts)
            member = "pieces/part-%06d.zlib" % index
            logical_member = "complete-report-part-%06d.bin" % index
            chunks = R.binary_chunks(logical_member, part_raw,
                                     "complete-fixed-original-or-diagnostic-file-part")
            encoded = "".join(row["encoded"] for row in chunks)
            require(len(encoded) <= contract["window_plan"]["maximum_part_encoded_characters"],
                    "each complete1MiB original interval has a finite exact encoded extent")
            compressed = base64.b64decode(encoded, validate=True)
            require(identity(compressed) == chunks[0]["compressed_identity"],
                    "entire stored compressed part equals the original unchanged codec")
            decoder = zlib.decompressobj()
            restored = decoder.decompress(compressed) + decoder.flush()
            require(decoder.eof and not decoder.unused_data and not decoder.unconsumed_tail
                    and restored == part_raw, "whole stored original part has complete zlib EOF and exact original bytes")
            write_new(handoff / member, compressed)
            part = dict(index=index, file_index=file_index, file=name, ordinal=ordinal,
                file_offset=at, raw_identity=identity(part_raw), compressed_member=member,
                compressed_identity=identity(compressed), transport_member=logical_member,
                transport_role="complete-fixed-original-or-diagnostic-file-part",
                encoded_characters=len(encoded), chunk_count=len(chunks), chunk_characters=16384)
            parts.append(part)
            file_parts.append(index)
            require(len(parts) <= contract["window_plan"]["maximum_parts"], "bounded complete report-part population")
        require(sum(parts[i]["raw_identity"]["bytes"] for i in file_parts) == len(raw),
                "every entire original file is partitioned without gap or omitted tail")
        files.append(dict(index=file_index, path=name, identity=whole, classification=classification,
                          original_received_physical={key: str(value) for key, value in physical.items()},
                          parts=file_parts, part_count=len(file_parts)))
        total += len(raw)
        require(total <= contract["window_plan"]["maximum_total_export_bytes"],
                "complete original+diagnostic+proof total stays within its explicit new aggregate bound")
        require(read_stable(output / name, whole) == (raw, physical),
                "each original source file remains whole and physically unchanged after all its parts")
    windows, current, encoded_count, raw_count = [], [], 0, 0
    def close_window():
        nonlocal current, encoded_count, raw_count
        if current:
            windows.append(dict(index=len(windows), parts=current,
                raw_bytes=raw_count, part_encoded_characters=encoded_count))
            current, encoded_count, raw_count = [], 0, 0
    for part in parts:
        if current and (encoded_count + part["encoded_characters"] >
                        contract["window_plan"]["maximum_window_part_encoded_characters"]
                        or raw_count + part["raw_identity"]["bytes"] >
                        contract["window_plan"]["maximum_window_original_bytes"]
                        or len(current) >= 128):
            close_window()
        current.append(part["index"])
        encoded_count += part["encoded_characters"]
        raw_count += part["raw_identity"]["bytes"]
    close_window()
    require(0 < len(windows) <= contract["window_plan"]["maximum_windows"]
            and [index for window in windows for index in window["parts"]] == list(range(len(parts))),
            "all original intervals appear once in contiguous explicitly bounded actual windows")
    plan = dict(schema="heptatorch.affinity3434.application-report-preparation.complete-part-plan.v2",
        status="COMPLETE_FIXED_ORIGINAL_REPORT_PART_PLAN",
        preparing_run=int(os.environ["GITHUB_RUN_ID"]), preparing_attempt=int(os.environ["GITHUB_RUN_ATTEMPT"]),
        preparing_head=os.environ["GITHUB_SHA"], original_run=contract["run_id"],
        original_head=contract["run_head"], original_gate_artifact=contract["artifact_id"],
        whole_original_gate_ZIP=contract["zip"],
        original_application_archives={role: dict(artifact_id=spec["artifact_id"], ZIP=spec["zip"])
                                      for role, spec in contract["application_archives"].items()},
        limits=contract["window_plan"], files=files, parts=parts, windows=windows,
        file_count=len(files), part_count=len(parts), window_count=len(windows), complete_raw_bytes=total,
        complete_compressed_part_bytes=sum(p["compressed_identity"]["bytes"] for p in parts),
        actual_diagnostic_receipts=[row["receipt"] for row in diagnostics],
        all_original_raw_files_retained_losslessly=True,
        every_original_file_has_exact_offset_and_whole_SHA256=True,
        stored_part_encoding="one complete original-codec zlib stream per exact raw interval",
        original_bytes_truncated=False, original_bytes_changed=False,
        original_failures_preserved=True, original_qualifiers_reexecuted=False,
        native_executed=False, Torch_executed=False, qualification="HOLD")
    P.save(handoff / "complete-part-plan.json", plan)
    plan_raw = read_stable(handoff / "complete-part-plan.json")[0]
    require(len(plan_raw) <= contract["window_plan"]["maximum_handoff_index_bytes"],
            "bounded whole complete part index")
    plan_chunks = R.binary_chunks("complete-part-plan.json", plan_raw,
                                  "complete-original-file-and-window-index")
    plan_encoded = sum(len(row["encoded"]) for row in plan_chunks)
    require(plan_encoded <= contract["window_plan"]["maximum_window_index_encoded_characters"],
            "complete original index fits every reserved window-index extent")
    for window in windows:
        require(window["part_encoded_characters"] + plan_encoded <=
                contract["window_plan"]["maximum_window_encoded_characters"],
                "each actual original window plus the complete original index retains the original16MiB encoding bound")
    for row in plan_chunks:
        emit(row)
    result = dict(complete_plan=identity(plan_raw), file_count=len(files), part_count=len(parts),
                  window_count=len(windows), windows=[row["index"] for row in windows],
                  complete_raw_bytes=total, complete_compressed_part_bytes=plan["complete_compressed_part_bytes"],
                  complete_index_encoded_characters=plan_encoded,
                  all_original_files_stored_as_full_lossless_intervals=True,
                  full_window_host_receipt_pending=True)
    P.save(output / "complete-part-plan-receipt.json", result)
    return result


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False, description=__doc__)
    parser.add_argument("--source-lock-sha256", required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--cache", type=Path)
    parser.add_argument("--handoff", type=Path)
    parser.add_argument("--zip", type=Path)
    parser.add_argument("--check-only", action="store_true")
    args = parser.parse_args()
    output = args.output.absolute()
    output.mkdir(parents=True, exist_ok=False)
    require(output.resolve(strict=True) == output, "fresh canonical receiver output")
    source_output = output if args.check_only else output / "source-admission"
    source_output.mkdir(parents=True, exist_ok=True)
    try:
        P, R, A, Q, D, contract, source_report = source_proof(args.source_lock_sha256, source_output)
        if args.check_only:
            emit(source_report)
            return
        require(args.cache is not None and args.handoff is not None,
                "separate bounded archive cache and complete report-part handoff are explicit")
        cache, handoff = args.cache.absolute(), args.handoff.absolute()
        cache.mkdir(parents=True, exist_ok=False)
        require(cache.resolve(strict=True) == cache and not cache.is_relative_to(output)
                and not output.is_relative_to(cache), "cache and all retained reports are distinct")
        require(not handoff.exists() and not handoff.is_symlink()
                and not handoff.is_relative_to(output) and not output.is_relative_to(handoff)
                and not handoff.is_relative_to(cache) and not cache.is_relative_to(handoff),
                "handoff and both original receiving roots remain separate")
        token = os.environ.pop("GITHUB_TOKEN")
        applications, diagnostics = [], []
        try:
            before, before_observed = official(R, contract, token, output / "official/before")
            require(before_observed["run_status"] == before_observed["job_status"] == "completed"
                    and before_observed["run_conclusion"] == before_observed["job_conclusion"] == "failure"
                    and before_observed["original_artifact_count"] == 4,
                    "actual original run is terminal failure with its four finalized artifacts")
            artifacts_by_id = {row["id"]: row for row in before["artifacts"]["artifacts"]}
            for role, spec in contract["application_archives"].items():
                require(spec["artifact_id"] in artifacts_by_id
                        and artifacts_by_id[spec["artifact_id"]]["name"] == spec["artifact_name"]
                        and artifacts_by_id[spec["artifact_id"]]["size_in_bytes"] == spec["zip"]["bytes"]
                        and artifacts_by_id[spec["artifact_id"]]["digest"] == "sha256:" + spec["zip"]["sha256"]
                        and artifacts_by_id[spec["artifact_id"]]["expired"] is False,
                        "each exact original failed application ZIP is finalized in the complete original run page")
            fourth = contract["fourth_original_finalized_artifact"]
            require(fourth["id"] in artifacts_by_id
                    and all(artifacts_by_id[fourth["id"]][key] == fourth[key]
                            for key in ("id", "name", "size_in_bytes", "digest"))
                    and artifacts_by_id[fourth["id"]]["expired"] is False,
                    "fourth finalized archive metadata recorded without claiming its ZIP was received")
            if args.zip is None:
                zip_path = cache / "original-gate-artifact.zip"
                R.download(contract, token, zip_path)
            else:
                zip_path = args.zip.absolute()
                require(not zip_path.is_relative_to(output) and not zip_path.is_relative_to(cache)
                        and not zip_path.is_relative_to(handoff),
                        "supplied exact gate ZIP is a separate read-only input")
                read_stable(zip_path, contract["zip"])
            archive, pins, selected, zip_report, tar_report = receive_archive(
                P, A, contract, zip_path, cache, output)
            bindings = bind_join_copies(P, contract, pins, selected, output)
            for role in ("native22", "retained"):
                application = receive_application(P, R, Q, contract, role, token, cache, output)
                require(application["binding"]["original_artifact_before"] == artifacts_by_id[
                        contract["application_archives"][role]["artifact_id"]],
                        "entire direct original app artifact metadata equals the original complete run list record")
                diagnostics.append(emit_complete_diagnostic(P, R, contract, role, application, D, output))
                applications.append({key: application[key] for key in ("files", "proofs", "binding", "selected_bytes")})
                del application
            after, after_observed = official(R, contract, token, output / "official/after")
        finally:
            del token
        require(before["artifact"] == after["artifact"] == contract["complete_fixed_artifact"]
                and before["artifacts"] == after["artifacts"],
                "all four finalized original artifact records unchanged during complete receipt")
        require(after_observed["run_status"] == after_observed["job_status"] == "completed"
                and after_observed["run_conclusion"] == after_observed["job_conclusion"] == "failure",
                "the actual original terminal failure is preserved")
        custody = dict(schema="heptatorch.affinity3434.application-report-preparation.official-custody.v2",
            before=before, after=after, before_observation=before_observed, after_observation=after_observed,
            whole_finalized_artifact_unchanged=True, parent_terminal_required=True,
            parent_success_claimed=False, original_source_run=contract["run_id"],
            original_source_head=contract["run_head"], original_application_outcomes_changed=False,
            complete_received_artifact_ids=[contract["artifact_id"]] +
                [contract["application_archives"][role]["artifact_id"] for role in ("native22", "retained")],
            all_four_artifact_metadata_received=True, four_archives_received=False,
            original_qualifiers_reexecuted=False, native_executed=False, Torch_executed=False, qualification="HOLD")
        P.save(output / "complete-official-custody.json", custody)
        prepared = prepare_complete_parts(P, R, contract, selected, applications, diagnostics, output, handoff)
        result = dict(schema="heptatorch.affinity3434.application-report-preparation.result.v2",
            status="PASS_COMPLETE_FIXED_REPORT_BYTES_AND_LOSSLESS_PART_PREPARATION_ONLY",
            current_run=int(os.environ["GITHUB_RUN_ID"]), current_head=os.environ["GITHUB_SHA"],
            current_run_attempt=int(os.environ["GITHUB_RUN_ATTEMPT"]),
            original_run=contract["run_id"], original_job=contract["job_id"], original_head=contract["run_head"],
            original_gate_artifact=contract["artifact_id"], whole_original_gate_ZIP=contract["zip"],
            whole_original_gzip=archive["archive"], whole_original_gate_TAR=tar_report["complete_materialized_TAR_identity"],
            complete_original_gate_file_count=tar_report["original_file_count"],
            complete_selected_original_gate_file_count=len(selected), complete_part_preparation=prepared,
            complete_application_bindings=[row["binding"] for row in applications],
            early_complete_diagnostic_receipts=[row["receipt"] for row in diagnostics],
            original_profile_observations=bindings["original_profile_observations"],
            original_join_status=bindings["original_summary"]["status"],
            all_three_received_archive_members_and_payloads_verified=True,
            original_failures_preserved=True, original_report_bytes_changed=False, original_report_bytes_truncated=False,
            archived_code_executed=False, original_qualifiers_reexecuted=False,
            compiler_executed=False, native_executed=False, Torch_executed=False,
            fourth_application_ZIP_received=False, full_window_host_receipt_pending=True,
            final_all_application_certification="UNKNOWN", runtime_qualified=False,
            full_pytorch_rewrite_complete=False, qualification="HOLD")
        P.save(output / "result.json", result)
        emit(result)
    except BaseException:
        write_new(output / "failure.txt", traceback.format_exc().encode("utf-8"))
        raise


if __name__ == "__main__":
    main()
