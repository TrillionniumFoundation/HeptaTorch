#!/usr/bin/env python3
"""Receive only the fixed successful3884 original16 archive and its complete custody; execute no archived code."""
import argparse
import ast
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import stat
import sys
import traceback
import types

HERE = Path(__file__).resolve(strict=True).parent
PHYSICAL = ("st_dev", "st_ino", "st_mode", "st_size", "st_mtime_ns", "st_ctime_ns", "st_nlink")

FAMILY = "heptatorch.main3884.original-adam16.actual50519250634"
INNER_GZIP = "applications/step16x2/original-adam16-archive/complete-evidence.tar.gz"
INNER_MANIFEST = "applications/step16x2/original-adam16-archive/complete-archive.json"
OUTER_SELECTED = (
    INNER_MANIFEST, INNER_GZIP,
    "applications/step16x2/original-adam16-extension.json",
    "applications/step16x2/report.json",
    "cold/result.json", "custody/result.json", "run.json")
SHARED_EXPORTS = ("gzip-plan.json", "receipt-summary.json", "source-admission.json") + tuple(
    stage + "/" + name + ".json" for stage in ("official-before", "official-after")
    for name in ("run", "jobs", "artifacts", "artifact"))
METADATA_EXPORTS = (
    "complete-members/complete-archive.json", "complete-members/complete-export-plan.json",
    "complete-members/export-result.json", "outer-ZIP-readback.json",
    "outer-TAR-readback.json", "inner-TAR-readback.json",
    "original-case-file-availability.json", "inner-selected/run.json") + tuple(
    "selected-originals/" + name for name in OUTER_SELECTED if name != INNER_GZIP)


def require(value, message):
    if not value:
        raise AssertionError("fixed original Adam16 ZIP relay: " + message)


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def parse_json(raw):
    def pairs(items):
        result = {}
        for key, value in items:
            require(key not in result, "no repeated JSON object member")
            result[key] = value
        return result
    return json.loads(raw.decode("utf-8", "strict"), object_pairs_hook=pairs,
                      parse_constant=lambda value: (_ for _ in ()).throw(ValueError(value)))


def stable(path, expected=None):
    path = Path(path)
    require(path.is_absolute() and path.resolve(strict=True) == path, "canonical complete input")
    before = path.lstat()
    require(stat.S_ISREG(before.st_mode) and before.st_nlink == 1, "ordinary independent input")
    fields = {key: getattr(before, key) for key in PHYSICAL}
    with path.open("rb") as source:
        require(fields == {key: getattr(os.fstat(source.fileno()), key) for key in PHYSICAL},
                "opened physical input equals the original complete input")
        raw = source.read()
        require(fields == {key: getattr(os.fstat(source.fileno()), key) for key in PHYSICAL},
                "same physical input through complete EOF")
    require(fields == {key: getattr(path.lstat(), key) for key in PHYSICAL}
            and len(raw) == before.st_size, "all input bytes and physical fields unchanged")
    if expected is not None:
        require(identity(raw) == expected, "whole fixed source or evidence identity: " + str(path))
    return raw, fields


def encoded(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode("utf-8")


def save_raw(path, raw):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    require(path.is_absolute() and path.resolve() == path and not path.exists()
            and not path.is_symlink(), "one fresh normalized output")
    with path.open("xb") as target:
        require(target.write(raw) == len(raw), "complete output write")
    require(stable(path, identity(raw))[0] == raw, "full independent output readback")
    return identity(raw)


def save(path, value):
    raw = encoded(value)
    require(len(raw) <= 16777216, "whole generated report within the original sixteen-MiB proof bound")
    return save_raw(path, raw)


def module(name, path, raw):
    value = types.ModuleType(name)
    value.__file__ = str(path)
    value.__package__ = ""
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), value.__dict__)
    return value


def source_proof(output):
    require(__debug__ and sys.implementation.name == "cpython" and sys.version_info[:2] == (3, 12)
            and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
            and not sys.flags.optimize, "fixed isolated checked CPython 3.12 source reader")
    lock_raw, lock_physical = stable(HERE / "source-lock.json")
    lock = parse_json(lock_raw)
    require(lock["schema"] == FAMILY + ".relay-source-lock.v1", "exact complete source-lock schema")
    facts, raws = {}, {}
    for name, wanted in sorted(lock["files"].items()):
        relative = PurePosixPath(name)
        require(str(relative) == name and not relative.is_absolute()
                and all(part not in (".", "..") for part in relative.parts), "one relative locked input")
        path = HERE.joinpath(*relative.parts)
        raw, physical = stable(path, wanted)
        raws[name] = raw
        facts[name] = dict(identity=identity(raw), physical=physical, path=str(path))
        if name.endswith(".py"):
            ast.parse(raw.decode("utf-8", "strict"), filename=str(path))
            compile(raw, str(path), "exec", dont_inherit=True, optimize=0)
    require(sorted(path.relative_to(HERE).as_posix() for path in HERE.rglob("*") if path.is_file())
            == sorted(list(lock["files"]) + ["source-lock.json"]),
            "complete independent source namespace has exactly the locked original inputs")
    contract = parse_json(raws["source-contract.json"])
    require(contract["schema"] == FAMILY + ".fixed-inner-archive-relay.v1"
            and contract["namespace"] == HERE.name
            and contract["zip"] == dict(bytes=146455455, sha256="d9379adf8fae5bfa4f5bff6417c29022e09e4e86cdb7a8870fbb4c4fdabbfe87")
            and contract["outer_gzip"] == dict(bytes=147944886, sha256="184415b7f6f927a0d22d1b9259eef4a7ab6591c1903f1b40519ebc16b79166a8")
            and contract["inner_gzip"] == dict(bytes=3023805, sha256="051d212dcc75f048085cb835c3194f30fc7f16fe5b1295b8f37357620a306a6c")
            and (contract["outer_count"], contract["inner_count"]) == (4308, 314)
            and contract["windows"] == [0, 1] and contract["part_bytes"] == 675000
            and contract["outer_selected_paths"] == sorted(OUTER_SELECTED)
            and contract["inner_gzip_path"] == INNER_GZIP and contract["inner_manifest_path"] == INNER_MANIFEST,
            "exact successful producing archive, nested application and fixed two transport scopes")
    require(contract["files"] == {name: wanted for name, wanted in lock["files"].items()
                                 if name != "source-contract.json"},
            "all complete source and original-evidence identities agree")
    R = module("original16_current3884_fixed_download_codec", HERE / "original_download_codec.py",
               raws["original_download_codec.py"])
    Z = module("original16_current3884_fixed_zip_receiver", HERE / "original_zip_receiver.py",
               raws["original_zip_receiver.py"])
    O = module("original16_current3884_outer_archive_reader", HERE / "outer_archive_reader.py",
               raws["outer_archive_reader.py"])
    I = module("original16_current3884_inner_archive_reader", HERE / "inner_archive_reader.py",
               raws["inner_archive_reader.py"])
    original = {name: parse_json(raws["original-" + name + ".json"])
                for name in ("run", "jobs", "artifacts")}
    validate_metadata(contract, original["run"], original["jobs"], original["artifacts"])
    app = parse_json(raws["original_application_contract.json"])
    require(app["source"] == contract["application_source"]
            and app["Owner_source"] == contract["Owner_source"]
            and app["fixed_case_source"] == identity(raws["original-cases.json"])
            and app["fixed_reference"] == contract["fixed_reference"]
            and app["files"]["native.py"] == identity(raws["original_native.py"])
            and app["files"]["public_wire.py"] == identity(raws["original_public_wire.py"])
            and app["files"]["archive.py"] == identity(raws["original_application_archive.py"])
            and app["files"]["controller.py"] == identity(raws["original_application_controller.py"]),
            "entire current application source, original fixture/reference and unchanged public wire bindings")
    proof = dict(schema=FAMILY + ".relay-source-admission.v1",
                 status="PASS_COMPLETE_FIXED_RELAY_SOURCES_ONLY",
                 lock=dict(identity=identity(lock_raw), physical=lock_physical, path=str(HERE / "source-lock.json")),
                 complete_inputs=facts, all_fixed_source_bytes_compiled=True,
                 original_snapshot_metadata_preserved=True, archived_code_executed=False,
                 native_executed=False, Torch_executed=False, qualification="TRANSPORT_ONLY")
    save(output / "source-admission.json", proof)
    return contract, R, Z, O, I, proof, raws


def finish_sources(proof):
    for row in proof["complete_inputs"].values():
        raw, physical = stable(Path(row["path"]), row["identity"])
        require(physical == row["physical"], "every original source physical field remains unchanged")
    raw, physical = stable(Path(proof["lock"]["path"]), proof["lock"]["identity"])
    require(physical == proof["lock"]["physical"], "same complete original source-lock through completion")


def validate_metadata(contract, run, jobs, artifacts, artifact=None):
    require(run["id"] == contract["run_id"] and run["head_sha"] == contract["run_head"]
            and run["repository"]["full_name"] == contract["repository"]
            and run["head_repository"]["full_name"] == contract["repository"]
            and run["repository"]["id"] == contract["repository_id"]
            and run["head_repository"]["id"] == contract["repository_id"]
            and run["workflow_id"] == contract["workflow_id"] and run["run_attempt"] == 1
            and run["event"] == "push" and run["head_branch"] == contract["branch"]
            and run["path"] == contract["original_workflow"]
            and (run["status"], run["conclusion"]) == ("completed", "success"),
            "exact original successful terminal run and attempt")
    require(type(jobs["total_count"]) is int and jobs["total_count"] == len(jobs["jobs"]) == 1,
            "complete original single-job metadata page")
    job = jobs["jobs"][0]
    require(job["id"] == contract["job_id"] and job["run_id"] == run["id"]
            and job["head_sha"] == contract["run_head"] and job["run_attempt"] == 1
            and job["name"] == "native" and job["head_branch"] == contract["branch"]
            and (job["status"], job["conclusion"]) == ("completed", "success"),
            "exact original successful producing job")
    require(job["steps"] == contract["complete_original_steps"],
            "all original completed step records, numbers, timestamps and conclusions preserved")
    require(type(artifacts["total_count"]) is int
            and artifacts["total_count"] == len(artifacts["artifacts"]) == 1
            and artifacts["artifacts"] == contract["complete_original_artifacts"]
            and [row for row in artifacts["artifacts"] if row["id"] == contract["artifact_id"]]
                == [contract["complete_fixed_artifact"]],
            "whole original single-artifact metadata page and exact selected evidence artifact")
    fixed = contract["complete_fixed_artifact"]
    require(fixed["id"] == contract["artifact_id"] and fixed["expired"] is False
            and fixed["size_in_bytes"] == contract["zip"]["bytes"]
            and fixed["digest"] == "sha256:" + contract["zip"]["sha256"]
            and fixed["workflow_run"]["id"] == contract["run_id"]
            and fixed["workflow_run"]["head_sha"] == contract["run_head"]
            and fixed["workflow_run"]["repository_id"] == contract["repository_id"]
            and fixed["workflow_run"]["head_repository_id"] == contract["repository_id"]
            and fixed["workflow_run"]["head_branch"] == contract["branch"],
            "fixed artifact whole ZIP identity and complete original run association")
    if artifact is not None:
        require(artifact == contract["complete_fixed_artifact"],
                "complete direct artifact endpoint equals its fixed original list record")
    return dict(original_run=run["id"], original_job=job["id"], run_attempt=1,
                head=run["head_sha"], original_run_conclusion="success",
                original_job_conclusion="success", complete_original_steps=job["steps"],
                complete_fixed_artifact=fixed,
                complete_original_artifacts=artifacts["artifacts"],
                metadata_substituted_for_inner_reports=False)



def official(R, contract, token, directory):
    directory.mkdir(parents=True, exist_ok=False)
    base = "/actions/runs/" + str(contract["run_id"])
    values = {}
    for name, suffix in (
        ("run", base + "/attempts/1"),
        ("jobs", base + "/attempts/1/jobs?per_page=100"),
        ("artifacts", base + "/artifacts?per_page=100"),
        ("artifact", "/actions/artifacts/" + str(contract["artifact_id"]))):
        values[name] = R.api_json(contract, suffix, token, directory / (name + ".json"))
    return values, validate_metadata(contract, values["run"], values["jobs"],
                                     values["artifacts"], values["artifact"])



def original_case_availability(archive, cases_raw):
    cases = parse_json(cases_raw)
    require(cases["expected_case_count"] == len(cases["cases"]) == 16,
            "full original sixteen-case fixture remains fixed")
    names = {row["path"] for row in archive["complete_files"]}
    suffixes = ("requests.frames.bin", "responses.frames.bin", "stderr.bin",
                "stdout-after-eof.bin", "transport.json", "frames.json", "report.json")
    records = []
    for side in ("a", "b"):
        for ordinal, case in enumerate(cases["cases"]):
            base = side + "/observed/native/" + str(ordinal).zfill(2) + "/"
            expected = [base + suffix for suffix in suffixes]
            records.append(dict(side=side, ordinal=ordinal, original_case_name=case["name"],
                                complete_available_paths=[name for name in expected if name in names],
                                missing_paths=[name for name in expected if name not in names]))
    return dict(schema="heptatorch.main3884.original-adam16.actual50519250634.original-case-file-availability.v1",
                original_case_objects_unchanged=True, planned_original_case_instances=32,
                complete_original_case_file_population=records,
                absence_is_not_success=True, actual_case_results_decoded=False,
                original_observer_process_memory_accessed=False,
                raw_Owner_memory_not_collected_by_original_observer=True,
                complete_native_Owner_request_and_response_envelopes_preserved_in_ZIP=True,
                numeric_failure_cause=None)


def build_exports(R, contract, output, gzip_raw, receipt, window):
    limits = contract["limits"]
    require(limits["maximum_part_bytes"] == 900000
            and limits["maximum_original_stream_bytes"] == 1048576
            and limits["maximum_encoded_characters"] == 4194304
            and limits["chunk_characters"] == 16384
            and contract["part_bytes"] == 675000 and window in (0, 1),
            "all inherited per-window byte and chunk bounds remain fixed")
    pieces, offset = [], 0
    while offset < len(gzip_raw):
        part = gzip_raw[offset:offset + contract["part_bytes"]]
        ordinal = len(pieces)
        name = "gzip/part-" + str(ordinal).zfill(3) + ".bin"
        actual = save_raw(output / name, part)
        pieces.append(dict(ordinal=ordinal, path=name, offset=offset,
                           end=offset + len(part), identity=actual))
        offset += len(part)
    require(len(pieces) == 5 and [p["identity"]["bytes"] for p in pieces] == contract["planned_part_lengths"]
            == [675000, 675000, 675000, 675000, 323805]
            and offset == len(gzip_raw) and identity(gzip_raw) == contract["inner_gzip"],
            "five exact complete original gzip intervals, without recompression")
    gzip_plan = dict(schema=FAMILY + ".complete-inner-gzip-parts.v1",
        status="PASS_COMPLETE_ORIGINAL_INNER_GZIP_PARTS_ONLY",
        producing_run=contract["run_id"], producing_job=contract["job_id"],
        producing_head=contract["run_head"], producing_attempt=1,
        artifact_id=contract["artifact_id"], whole_outer_ZIP=contract["zip"],
        whole_outer_gzip=contract["outer_gzip"], whole_inner_gzip=contract["inner_gzip"],
        original_complete_file_count=contract["inner_count"], parts=pieces,
        full_payload_scope="every byte of the original inner gzip; not a regenerated archive",
        earlier_failures_reclassified=False, native_or_Torch_reexecuted=False,
        qualification="TRANSPORT_ONLY")
    save(output / "gzip-plan.json", gzip_plan)
    names = ([row["path"] for row in pieces] if window == 0 else list(METADATA_EXPORTS)) + list(SHARED_EXPORTS)
    require(len(names) == len(set(names)) and len(names) <= limits["maximum_selected_file_count"],
            "one exact complete fixed file population for this transport window")
    streams, files, total_raw, encoded_total = [], [], 0, 0
    for name in names:
        expected = receipt["complete_metadata_export_bindings"].get(name)
        raw, physical = stable(output / name, expected["identity"] if expected else None)
        if expected:
            require(physical == expected["current_received_physical"],
                    "same complete selected custody/source bytes before export")
        require(len(raw) <= limits["maximum_member_bytes"], "unchanged complete original relay file bound")
        total_raw += len(raw)
        parts = []
        spans = [(0, 0)] if not raw else [(at, min(at + limits["maximum_part_bytes"], len(raw)))
            for at in range(0, len(raw), limits["maximum_part_bytes"])]
        for ordinal, (start, end) in enumerate(spans):
            part = raw[start:end]
            member = "reports/" + name + ".part-" + str(ordinal).zfill(4) + ".bin"
            role = "complete-original16-inner-relay-file-part"
            chunks = R.binary_chunks(member, part, role)
            require(chunks and all(set(row) == {"status", "original_member", "role", "complete_identity",
                "compressed_identity", "encoding", "chunk_index", "chunk_count", "text_offset",
                "chunk_text_sha256", "complete_zlib_EOF_and_byte_roundtrip", "encoded"}
                and 0 < len(row["encoded"]) <= limits["chunk_characters"] for row in chunks),
                "unchanged complete twelve-field binary transport")
            count = sum(len(row["encoded"]) for row in chunks)
            require(len(part) <= limits["maximum_original_stream_bytes"]
                    and count <= limits["maximum_original_stream_bytes"],
                    "each complete raw and encoded stream remains within one MiB")
            fact = dict(member=member, role=role, ordinal=ordinal, start=start, end=end,
                complete_identity=identity(part), compressed_identity=chunks[0]["compressed_identity"],
                encoded_characters=count, chunk_count=len(chunks))
            parts.append(fact);streams.append((fact, chunks));encoded_total += count
        require(parts[0]["start"] == 0 and parts[-1]["end"] == len(raw)
                and all(a["end"] == b["start"] for a, b in zip(parts, parts[1:])),
                "complete contiguous original file byte population")
        files.append(dict(path=name, identity=identity(raw), current_received_physical=physical, parts=parts))
    plan = dict(schema=FAMILY + ".complete-window-plan.v1", window=window,
        producing_run=contract["run_id"], producing_job=contract["job_id"],
        producing_head=contract["run_head"], producing_attempt=1, artifact_id=contract["artifact_id"],
        whole_outer_ZIP=contract["zip"], whole_inner_gzip=contract["inner_gzip"],
        complete_files=files, whole_file_count=len(files), whole_raw_bytes=total_raw,
        windows=contract["windows"], per_window_limits=limits,
        single_global_four_MiB_claimed=False, archived_code_executed=False,
        new_application_qualification_claimed=False, qualification="TRANSPORT_ONLY")
    plan_pin = save(output / "window-plan.json", plan)
    raw_plan, _ = stable(output / "window-plan.json", plan_pin)
    require(len(raw_plan) <= limits["maximum_original_stream_bytes"],
            "one complete bounded window population index")
    plan_chunks = R.binary_chunks("window-plan.json", raw_plan, "complete-original16-inner-window-index")
    plan_encoded = sum(len(row["encoded"]) for row in plan_chunks)
    require(plan_encoded <= limits["maximum_original_stream_bytes"], "complete encoded population index within one MiB")
    plan_fact = dict(member="window-plan.json", role="complete-original16-inner-window-index",
        complete_identity=identity(raw_plan), compressed_identity=plan_chunks[0]["compressed_identity"],
        encoded_characters=plan_encoded, chunk_count=len(plan_chunks))
    encoded_total += plan_encoded
    streams.insert(0, (plan_fact, plan_chunks))
    diagnostic = dict(schema=FAMILY + ".complete-export-population-diagnostic.v1",
        window=window, whole_raw_bytes=total_raw + len(raw_plan), total_encoded_characters=encoded_total,
        complete_files=files, complete_streams=[fact for fact, _ in streams],
        raw_within_original_bound=total_raw + len(raw_plan) <= limits["maximum_total_export_bytes"],
        encoded_within_original_bound=encoded_total <= limits["maximum_encoded_characters"],
        single_global_four_MiB_claimed=False, qualification="TRANSPORT_ONLY")
    save(output / "export-population-diagnostic.json", diagnostic)
    require(diagnostic["raw_within_original_bound"] and diagnostic["encoded_within_original_bound"],
            "this entire window, including its complete index, satisfies both unchanged original export caps")
    for row in files:
        require(stable(output / row["path"], row["identity"])[1] == row["current_received_physical"],
                "all complete transmitted file bytes and current physical custody remain unchanged")
    ledger = dict(schema=FAMILY + ".stdout-complete-window.v1",
        status="PASS_COMPLETE_ORIGINAL16_INNER_RELAY_WINDOW",
        window=window, windows=contract["windows"], producing_run=contract["run_id"],
        producing_job=contract["job_id"], producing_head=contract["run_head"], producing_attempt=1,
        artifact_id=contract["artifact_id"], whole_outer_ZIP=contract["zip"],
        whole_inner_gzip=contract["inner_gzip"], complete_plan=plan_pin,
        complete_streams=[fact for fact, _ in streams], stream_count=len(streams),
        chunk_count=sum(len(rows) for _, rows in streams),
        total_encoded_characters=encoded_total, whole_raw_bytes=total_raw + len(raw_plan),
        all_limits=limits, original_run_conclusion="success", original_job_conclusion="success",
        historical_failed_run_reclassified=False, native_or_Torch_reexecuted=False,
        single_global_four_MiB_claimed=False, qualification="TRANSPORT_ONLY")
    ledger_pin = save(output / "stdout-ledger.json", ledger)
    save(output / "stdout-ledger-identity.json", ledger_pin)
    print(json.dumps(dict(status="BEGIN_FIXED_CURRENT3884_ORIGINAL16_RELAY",
        window=window, complete_ledger=ledger_pin, stream_count=len(streams)), sort_keys=True), flush=True)
    for _, chunks in streams:
        for row in chunks:
            print(json.dumps(row, sort_keys=True, separators=(",", ":"), allow_nan=False), flush=True)
    print(json.dumps(dict(status="END_FIXED_CURRENT3884_ORIGINAL16_RELAY", window=window,
        complete_ledger=ledger_pin, complete_population=ledger),
        sort_keys=True, separators=(",", ":"), allow_nan=False), flush=True)
    return ledger


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--window", type=int, choices=(0, 1), required=True)
    parser.add_argument("--check-only", action="store_true")
    args = parser.parse_args()
    output = args.output.absolute()
    output.parent.mkdir(parents=True, exist_ok=True)
    require(output.resolve() == output and not output.exists() and not output.is_symlink()
            and output != HERE and HERE not in output.parents and output not in HERE.parents,
            "fresh canonical output separate from every complete source input")
    output.mkdir()
    report = dict(schema=FAMILY + ".relay-result.v1", status="FAIL_RETAINED",
        window=args.window, archive_received=False, original_run_conclusion="success",
        original_job_conclusion="success", historical_failed_run_reclassified=False,
        native_executed=False, Torch_executed=False, application_semantics_reexecuted=False,
        single_global_four_MiB_claimed=False, qualification="TRANSPORT_ONLY")
    try:
        contract, R, Z, O, I, proof, raws = source_proof(output)
        if args.check_only:
            finish_sources(proof)
            report.update(status="PASS_COMPLETE_FIXED_RELAY_SOURCES_ONLY", source_only=True)
        else:
            token = os.environ.get("GITHUB_TOKEN", "")
            require(token and "\n" not in token and "\r" not in token, "one existing actions-read credential")
            before, metadata = official(R, contract, token, output / "official-before")
            zip_path = output / "complete-original.zip"
            R.download(contract, token, zip_path)
            zip_raw, zip_physical = stable(zip_path, contract["zip"])
            zip_proof = Z.whole_zip(zip_raw, contract["outer_zip_names"],
                {"complete-evidence.tar.gz": contract["outer_gzip"]},
                contract["limits"]["maximum_outer_member_bytes"], output)
            save(output / "outer-ZIP-readback.json", zip_proof)
            manifest_path = output / "complete-members/complete-archive.json"
            manifest_raw, manifest_physical = stable(manifest_path,
                zip_proof["complete_members"]["complete-archive.json"]["identity"])
            require(len(manifest_raw) <= contract["limits"]["maximum_manifest_bytes"],
                    "whole original outer manifest within unchanged sixteen-MiB bound")
            outer = parse_json(manifest_raw)
            require(len(outer["complete_files"]) == contract["outer_count"]
                    <= contract["limits"]["maximum_original_file_count"],
                    "every one of the complete original outer archive records")
            outer_rows = {row["path"]: row for row in outer["complete_files"]}
            require(len(outer_rows) == contract["outer_count"]
                    and set(OUTER_SELECTED) <= set(outer_rows),
                    "all exact original nested archive and custody paths exist")
            require(len(OUTER_SELECTED) <= contract["limits"]["maximum_selected_file_count"]
                    and all(outer_rows[name]["identity"]["bytes"] <= contract["limits"]["maximum_member_bytes"]
                            for name in OUTER_SELECTED)
                    and sum(outer_rows[name]["identity"]["bytes"] for name in OUTER_SELECTED)
                        <= contract["limits"]["maximum_selected_original_bytes"],
                    "all whole selected originals preserve every original count and size cap")
            require(outer_rows[INNER_GZIP]["identity"] == contract["inner_gzip"],
                    "full outer original manifest binds the independently logged exact inner gzip")
            (output / "outer-cache").mkdir()
            outer_tar = O.materialize_and_receive(Z, outer,
                output / "complete-members/complete-evidence.tar.gz", contract["outer_gzip"],
                contract["outer_count"], sorted(OUTER_SELECTED), output / "outer-cache",
                output / "selected-originals")
            save(output / "outer-TAR-readback.json", outer_tar)
            nested_manifest_path = output / "selected-originals" / INNER_MANIFEST
            nested_raw, nested_physical = stable(nested_manifest_path, outer_rows[INNER_MANIFEST]["identity"])
            require(len(nested_raw) <= contract["limits"]["maximum_manifest_bytes"],
                    "entire original nested application manifest within unchanged bound")
            inner = parse_json(nested_raw)
            require(len(inner["complete_files"]) == contract["inner_count"]
                    <= contract["limits"]["maximum_original_file_count"],
                    "the exact314 inner files, never the old310 failed population")
            (output / "inner-cache").mkdir()
            inner_tar = I.materialize_and_receive(Z, inner,
                output / "selected-originals" / INNER_GZIP, contract["inner_gzip"],
                contract["inner_count"], ["run.json"], output / "inner-cache",
                output / "inner-selected")
            save(output / "inner-TAR-readback.json", inner_tar)
            available = original_case_availability(inner, raws["original-cases.json"])
            require(len(available["complete_original_case_file_population"]) == 32
                    and all(not row["missing_paths"] and len(row["complete_available_paths"]) == 7
                            for row in available["complete_original_case_file_population"]),
                    "all32 complete original case seven-file populations exist")
            save(output / "original-case-file-availability.json", available)
            actual_run_raw, _ = stable(output / "inner-selected/run.json")
            actual_run = parse_json(actual_run_raw)
            require(actual_run["schema"] == "heptatorch.main3884-original-adam16.actual-double-cold-public16.v1"
                    and actual_run["status"] == "PASS_ORIGINAL_ADAM16_ON_BOTH_CURRENT_COLD_IMAGES"
                    and actual_run["source"] == contract["application_source"]
                    and actual_run["actual_native"] == contract["actual_native"]
                    and actual_run["original_fixed_reference"] == contract["fixed_reference"]
                    and actual_run["historical_reference_reexecuted"] is False
                    and actual_run["runtime_image_inherited"] is False
                    and actual_run["all_complete_source_inputs_unchanged"] is True
                    and actual_run["qualification"] == "ORIGINAL_ADAM16_PUBLIC_SCOPE_ONLY"
                    and (actual_run["native_case_processes_actual"], actual_run["cycles_actual"],
                         actual_run["snapshots_actual"], actual_run["frames_actual"]) == (32, 256, 6208, 25024),
                    "complete original successful report is received with its original exact source and scope")
            extension_raw, _ = stable(output / "selected-originals/applications/step16x2/original-adam16-extension.json")
            extension = parse_json(extension_raw)
            require(extension["status"] == "PASS_ORIGINAL_ADAM16_CURRENT_PAIR"
                    and extension["complete_run"] == identity(actual_run_raw)
                    and extension["complete_archive"] == identity(nested_raw)
                    and extension["actual_Torch_reexecuted"] is False
                    and extension["original_failure_conclusions_changed"] is False,
                    "original parent extension binds the exact full inner report and manifest")
            parent_raw, _ = stable(output / "selected-originals/applications/step16x2/report.json")
            parent = parse_json(parent_raw)
            require(parent["status"] == "PASS_CURRENT3884_ORIGINAL32_AND_ORIGINAL_ADAM16_ON_BOTH_COLD_IMAGES"
                    and parent["source"] == contract["application_source"]
                    and parent["original_adam16"] == extension
                    and parent["historical_reference_reexecuted"] is False and parent["Torch_executed"] is False,
                    "complete original parent records retain the actual original16 association")
            after, metadata_after = official(R, contract, token, output / "official-after")
            require(before == after and metadata == metadata_after,
                    "all original official run/job/artifact fields unchanged through complete receipt")
            require(stable(zip_path, contract["zip"]) == (zip_raw, zip_physical)
                    and stable(manifest_path, identity(manifest_raw))[1] == manifest_physical
                    and stable(nested_manifest_path, identity(nested_raw))[1] == nested_physical,
                    "whole outer ZIP and both original manifests unchanged through all reads")
            finish_sources(proof)
            binding_names = list(METADATA_EXPORTS) + [name for name in SHARED_EXPORTS
                if name not in ("gzip-plan.json", "receipt-summary.json")]
            bindings = {}
            for name in binding_names:
                raw, physical = stable(output / name)
                bindings[name] = dict(identity=identity(raw), current_received_physical=physical)
            receipt = dict(schema=FAMILY + ".complete-inner-archive-receipt.v1",
                status="PASS_COMPLETE_ORIGINAL16_NESTED_ARCHIVE_BYTES_ONLY",
                complete_original_metadata=metadata, whole_outer_ZIP=contract["zip"],
                whole_outer_gzip=contract["outer_gzip"], complete_outer_manifest=identity(manifest_raw),
                complete_outer_count=contract["outer_count"],
                complete_outer_TAR=outer_tar["complete_materialized_TAR_identity"],
                whole_inner_gzip=contract["inner_gzip"], complete_inner_manifest=identity(nested_raw),
                complete_inner_count=contract["inner_count"],
                complete_inner_TAR=inner_tar["complete_materialized_TAR_identity"],
                complete_metadata_export_bindings=bindings,
                complete_outer_selected_rows={name: outer_rows[name] for name in sorted(OUTER_SELECTED)},
                original_reported_application_status=actual_run["status"],
                original_reported_application_qualification=actual_run["qualification"],
                all_outer_and_inner_headers_payloads_and_EOF_verified=True,
                every_original_inner_file_preserved_in_gzip=True,
                no_archived_code_executed=True, native_or_Torch_reexecuted=False,
                actual_case_results_decoded=False, new_numeric_qualification_claimed=False,
                historical_failed_run_reclassified=False, qualification="TRANSPORT_ONLY")
            save(output / "receipt-summary.json", receipt)
            gzip_raw, gzip_physical = stable(output / "selected-originals" / INNER_GZIP, contract["inner_gzip"])
            ledger = build_exports(R, contract, output, gzip_raw, receipt, args.window)
            require(stable(output / "selected-originals" / INNER_GZIP, contract["inner_gzip"])
                    == (gzip_raw, gzip_physical), "whole inner gzip remains unchanged through export")
            finish_sources(proof)
            report.update(status="PASS_COMPLETE_ORIGINAL16_INNER_RELAY_WINDOW",
                archive_received=True, complete_stdout_ledger=identity(encoded(ledger)),
                complete_inner_file_count=314, whole_inner_gzip=contract["inner_gzip"],
                whole_outer_ZIP=contract["zip"])
    except BaseException:
        report["error"] = traceback.format_exc()
        save_raw(output / "failure.txt", report["error"].encode("utf-8"))
    save(output / "result.json", report)
    print(json.dumps(report, sort_keys=True, separators=(",", ":"), allow_nan=False), flush=True)
    return int(report["status"] not in ("PASS_COMPLETE_FIXED_RELAY_SOURCES_ONLY",
                                      "PASS_COMPLETE_ORIGINAL16_INNER_RELAY_WINDOW"))


if __name__ == "__main__":
    raise SystemExit(main())
