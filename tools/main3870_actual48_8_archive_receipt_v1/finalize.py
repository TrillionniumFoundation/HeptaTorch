#!/usr/bin/env python3
"""Finalize only the current relay artifacts; preserve all underlying step outcomes."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import sys
import traceback
import types

HERE = Path(__file__).resolve(strict=True).parent

def need(ok, why):
    if not ok:
        raise AssertionError("main3870 readonly relay artifact finalization: " + why)

def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())

def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--source-lock-sha256", required=True)
    parser.add_argument("--role", choices=("prepare", "window"), required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    output = args.output.absolute()
    output.mkdir(parents=True, exist_ok=False)
    report = dict(schema="heptatorch.main3870.original-archive-relay-artifacts.v1",
        status="FAIL_OR_INCOMPLETE_FINALIZATION", role=args.role,
        receive_step_outcome=os.environ.get("RECEIPT_OUTCOME"),
        complete_artifacts={}, original_application_outcomes_changed=False,
        native_reexecuted=False, Torch_reexecuted=False, qualification="TRANSPORT_ONLY")
    try:
        need(__debug__ and sys.implementation.name == "cpython" and sys.version_info[:2] == (3,12)
             and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
             and not sys.flags.optimize, "exact isolated unoptimized CPython environment")
        lock_raw = (HERE / "source-lock.json").read_bytes()
        need(pin(lock_raw)["sha256"] == args.source_lock_sha256, "externally fixed complete source lock")
        lock = json.loads(lock_raw)
        raw = (HERE / "receive.py").read_bytes()
        need(pin(raw) == lock["files"]["receive.py"], "complete receipt implementation fixed before import")
        module = types.ModuleType("main3870_complete_relay_finalization")
        module.__file__ = str(HERE / "receive.py")
        exec(compile(raw, module.__file__, "exec", dont_inherit=True, optimize=0), module.__dict__)
        source = output / "source-admission"; source.mkdir()
        P, R, A, S, T, contract, gate, app, source_pin, proof = module.source_proof(args.source_lock_sha256, source)
        current = module.context(contract)
        need(current["GITHUB_JOB"] == args.role, "exact actual receiving job role")
        report["current_context"] = current
        report["complete_source_lock"] = pin(lock_raw)
        run, attempt = current["GITHUB_RUN_ID"], current["GITHUB_RUN_ATTEMPT"]
        if args.role == "prepare":
            groups = [("HANDOFF", "main3870-actual48-8-handoff-" + run + "-" + attempt),
                      ("EVIDENCE", "main3870-actual48-8-prepare-" + run + "-" + attempt)]
        else:
            index = os.environ["WINDOW_INDEX"]
            need(re.fullmatch("0|[1-9][0-9]*", index) and int(index) < contract["limits"]["maximum_windows"],
                 "one actual original-data window ordinal")
            groups = [("EVIDENCE", "main3870-actual48-8-window-" + index + "-" + run + "-" + attempt)]
        token = os.environ.pop("GITHUB_TOKEN")
        try:
            for role, name in groups:
                outcome = os.environ[role + "_OUTCOME"]
                identifier = os.environ.get(role + "_ID", "")
                digest = os.environ.get(role + "_DIGEST", "")
                row = dict(upload_outcome=outcome, artifact_id_text=identifier, digest_text=digest,
                           expected_name=name, complete_official_artifact=None)
                report["complete_artifacts"][role.lower()] = row
                need(outcome == "success" and re.fullmatch("[1-9][0-9]*", identifier)
                     and re.fullmatch("[0-9a-f]{64}", digest), "one finalized complete upload identity")
                official = R.api_json(contract, "/actions/artifacts/" + identifier, token,
                                      output / ("official-" + role.lower() + ".json"))
                row["complete_official_artifact"] = official
                need(official["id"] == int(identifier) and official["name"] == name
                     and official["digest"] == "sha256:" + digest and official["expired"] is False
                     and type(official["size_in_bytes"]) is int and 0 < official["size_in_bytes"] <= 2 << 30
                     and official["workflow_run"]["id"] == int(run)
                     and official["workflow_run"]["head_sha"] == current["GITHUB_SHA"]
                     and official["workflow_run"]["repository_id"] == contract["repository_id"]
                     and official["workflow_run"]["head_repository_id"] == contract["repository_id"],
                     "entire current finalized artifact remains attached to this exact current execution")
                if role == "HANDOFF":
                    module.github_output(dict(handoff_id=identifier, handoff_sha256=digest,
                        handoff_bytes=official["size_in_bytes"]))
        finally:
            del token
        report["status"] = "PASS_COMPLETE_CURRENT_READONLY_RELAY_ARTIFACT_IDENTITIES"
        return 0
    except BaseException:
        report["complete_failure"] = traceback.format_exc()
        raise
    finally:
        raw = (json.dumps(report, indent=2, sort_keys=True, allow_nan=False) + "\n").encode("utf-8")
        path = output / "result.json"
        with path.open("xb") as stream:
            stream.write(raw)
        need(path.read_bytes() == raw, "entire finalization result independently reread")
        print(json.dumps(report, sort_keys=True, separators=(",", ":"), allow_nan=False), flush=True)

if __name__ == "__main__":
    raise SystemExit(main())
