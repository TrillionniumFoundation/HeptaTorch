#!/usr/bin/env python3
"""Receive the one fixed failed Adam16 application ZIP; execute no archived code."""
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
    require(lock["schema"] == "heptatorch.adam16.actual50498695624.relay-source-lock.v1",
            "exact complete source-lock schema")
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
    require(contract["schema"] == "heptatorch.adam16.actual50498695624.fixed-original-ZIP-relay.v1"
            and contract["namespace"] == HERE.name
            and contract["zip"] == dict(bytes=1732762, sha256="c61bc1d465128c0c4c476a63f2f2319abcd2b60d9125884fc0d62716352a6b39")
            and contract["gzip"] == dict(bytes=1763162, sha256="c031e238b9a87d94ab0ca4170a9e1839c01caaad15759534d350cb9f2b97b520")
            and contract["original_complete_file_count"] == 310,
            "the original finalized ZIP, complete gzip and exact original census are fixed")
    require(contract["files"] == {name: wanted for name, wanted in lock["files"].items()
                                 if name != "source-contract.json"},
            "all complete source and original-evidence identities agree")
    R = module("adam16_fixed_original_download_codec", HERE / "original_download_codec.py",
               raws["original_download_codec.py"])
    Z = module("adam16_fixed_original_zip_receiver", HERE / "original_zip_receiver.py",
               raws["original_zip_receiver.py"])
    A = module("adam16_fixed_complete_application_archive_reader", HERE / "archive_reader.py",
               raws["archive_reader.py"])
    original = {name: parse_json(raws["original-" + name + ".json"])
                for name in ("run", "jobs", "artifacts")}
    validate_metadata(contract, original["run"], original["jobs"], original["artifacts"])
    proof = dict(schema="heptatorch.adam16.actual50498695624.relay-source-admission.v1",
                 status="PASS_COMPLETE_FIXED_RELAY_SOURCES_ONLY",
                 lock=dict(identity=identity(lock_raw), physical=lock_physical, path=str(HERE / "source-lock.json")),
                 complete_inputs=facts, all_fixed_source_bytes_compiled=True,
                 original_snapshot_metadata_preserved=True, archived_code_executed=False,
                 native_executed=False, Torch_executed=False, qualification="TRANSPORT_ONLY")
    save(output / "source-admission.json", proof)
    return contract, R, Z, A, proof, raws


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
            and (run["status"], run["conclusion"]) == ("completed", "failure"),
            "exact original failed terminal run and attempt")
    require(type(jobs["total_count"]) is int and jobs["total_count"] == len(jobs["jobs"]) == 1,
            "complete original single-job metadata page")
    job = jobs["jobs"][0]
    require(job["id"] == contract["job_id"] and job["run_id"] == run["id"]
            and job["head_sha"] == contract["run_head"] and job["run_attempt"] == 1
            and job["name"] == "native" and job["head_branch"] == contract["branch"]
            and (job["status"], job["conclusion"]) == ("completed", "failure"),
            "exact original failed producing job")
    require(job["steps"] == contract["complete_original_steps"],
            "all original completed step records, numbers, timestamps and conclusions preserved")
    require(type(artifacts["total_count"]) is int
            and artifacts["total_count"] == len(artifacts["artifacts"]) == 2
            and artifacts["artifacts"] == contract["complete_original_artifacts"]
            and [row for row in artifacts["artifacts"] if row["id"] == contract["artifact_id"]]
                == [contract["complete_fixed_artifact"]],
            "whole original two-artifact metadata page and exact selected application artifact")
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
                head=run["head_sha"], original_run_conclusion="failure",
                original_job_conclusion="failure", complete_original_steps=job["steps"],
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
    return dict(schema="heptatorch.adam16.actual50498695624.original-case-file-availability.v1",
                original_case_objects_unchanged=True, planned_original_case_instances=32,
                complete_original_case_file_population=records,
                absence_is_not_success=True, actual_case_results_decoded=False,
                original_observer_process_memory_accessed=False,
                raw_Owner_memory_not_collected_by_original_observer=True,
                complete_native_Owner_request_and_response_envelopes_preserved_in_ZIP=True,
                numeric_failure_cause=None)


def build_exports(R, contract, output, zip_raw, receipt):
    limits = contract["limits"]
    require(limits["maximum_part_bytes"] == 900000
            and limits["maximum_original_stream_bytes"] == 1048576
            and limits["maximum_encoded_characters"] == 4194304
            and limits["chunk_characters"] == 16384
            and contract["part_bytes"] == 675000, "all inherited byte and chunk bounds remain fixed")
    pieces, stream_inputs, offset = [], [], 0
    while offset < len(zip_raw):
        part = zip_raw[offset:offset + contract["part_bytes"]]
        ordinal = len(pieces)
        name = "zip/part-" + str(ordinal).zfill(3) + ".bin"
        actual = save_raw(output / name, part)
        row = dict(ordinal=ordinal, path=name, offset=offset, end=offset + len(part),
                   identity=actual)
        pieces.append(row)
        stream_inputs.append((name, part, "complete-original-ZIP-part"))
        offset += len(part)
    require(len(pieces) == 3 and [p["identity"]["bytes"] for p in pieces] == [675000, 675000, 382762]
            and offset == len(zip_raw) and b"".join(row[1] for row in stream_inputs) == zip_raw,
            "three exact nonempty contiguous original ZIP parts without overlap or omissions")
    plan = dict(schema="heptatorch.adam16.actual50498695624.complete-ZIP-parts.v1",
                status="PASS_COMPLETE_ORIGINAL_ZIP_PARTS_ONLY",
                producing_run=contract["run_id"], producing_job=contract["job_id"],
                producing_head=contract["run_head"], producing_attempt=1,
                artifact_id=contract["artifact_id"], complete_original_ZIP=contract["zip"],
                complete_original_gzip=contract["gzip"], original_complete_file_count=310,
                parts=pieces, complete_original_ZIP_received=True,
                every_original_ZIP_member_and_TAR_file_verified=True,
                original_application_status="INCOMPLETE_OR_FAILED",
                original_application_qualification="HOLD",
                original_failure_reclassified=False, native_or_Torch_reexecuted=False)
    save(output / "zip-plan.json", plan)
    for name, role in (
        ("zip-plan.json", "complete-original-ZIP-plan"),
        ("receipt-summary.json", "complete-receipt-summary"),
        ("source-admission.json", "complete-source-admission")):
        stream_inputs.append((name, stable(output / name)[0], role))
    for stage in ("official-before", "official-after"):
        for name in ("run", "jobs", "artifacts", "artifact"):
            relative = stage + "/" + name + ".json"
            stream_inputs.append((relative, stable(output / relative)[0], "complete-official-metadata"))
    require(sum(len(row[1]) for row in stream_inputs) <= limits["maximum_total_export_bytes"],
            "all complete original relay bytes within the unchanged total export bound")
    all_rows, stream_index, encoded_total = [], [], 0
    require(len(stream_inputs) == 14, "exact complete three-part and eleven-metadata stream population")
    for name, raw, role in stream_inputs:
        require(0 < len(raw) <= limits["maximum_original_stream_bytes"],
                "whole original stream remains within the unchanged one-MiB bound")
        chunks = R.binary_chunks(name, raw, role)
        count = sum(len(row["encoded"]) for row in chunks)
        require(count <= limits["maximum_original_stream_bytes"],
                "one complete encoded stream stays within one MiB")
        encoded_total += count
        require(encoded_total <= limits["maximum_encoded_characters"],
                "complete relay encoded population stays within the original four-MiB bound")
        require(chunks and all(set(row) == {"status", "original_member", "role", "complete_identity",
                    "compressed_identity", "encoding", "chunk_index", "chunk_count", "text_offset",
                    "chunk_text_sha256", "complete_zlib_EOF_and_byte_roundtrip", "encoded"}
                and 0 < len(row["encoded"]) <= limits["chunk_characters"] for row in chunks),
                "entire inherited twelve-field chunk schema and original character bound")
        stream_index.append(dict(original_member=name, role=role, complete_identity=identity(raw),
                                 compressed_identity=chunks[0]["compressed_identity"],
                                 chunk_count=len(chunks), encoded_characters=count))
        all_rows.extend(chunks)
    ledger = dict(schema="heptatorch.adam16.actual50498695624.stdout-complete-population.v1",
                  status="PASS_COMPLETE_ORIGINAL_FAILED_ADAM16_ZIP_ONLY",
                  complete_original_ZIP=contract["zip"], complete_original_gzip=contract["gzip"],
                  producing_run=contract["run_id"], producing_job=contract["job_id"], producing_attempt=1,
                  producing_head=contract["run_head"], artifact_id=contract["artifact_id"],
                  complete_streams=stream_index, stream_count=len(stream_index), chunk_count=len(all_rows),
                  total_encoded_characters=encoded_total, all_limits=limits,
                  complete_receipt=identity(stable(output / "receipt-summary.json")[0]),
                  original_application_status="INCOMPLETE_OR_FAILED",
                  original_failure_reclassified=False, numeric_failure_cause=None,
                  native_or_Torch_reexecuted=False, application_qualification="HOLD")
    ledger_pin = save(output / "stdout-ledger.json", ledger)
    save(output / "stdout-ledger-identity.json", ledger_pin)
    print(json.dumps(dict(status="BEGIN_FIXED_ORIGINAL_ADAM16_ZIP_RELAY",
                          complete_ledger=ledger_pin, stream_count=14), sort_keys=True), flush=True)
    for row in all_rows:
        print(json.dumps(row, sort_keys=True, separators=(",", ":"), allow_nan=False), flush=True)
    print(json.dumps(dict(status="END_FIXED_ORIGINAL_ADAM16_ZIP_RELAY",
                          complete_ledger=ledger_pin, complete_population=ledger),
                     sort_keys=True, separators=(",", ":"), allow_nan=False), flush=True)
    return ledger


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--check-only", action="store_true")
    args = parser.parse_args()
    output = args.output.absolute()
    output.parent.mkdir(parents=True, exist_ok=True)
    require(output.resolve() == output and not output.exists() and not output.is_symlink()
            and output != HERE and HERE not in output.parents and output not in HERE.parents,
            "fresh canonical output separate from every complete source input")
    output.mkdir()
    report = dict(schema="heptatorch.adam16.actual50498695624.relay-result.v1",
                  status="FAIL_RETAINED", archive_received=False,
                  original_application_status="INCOMPLETE_OR_FAILED",
                  original_failure_reclassified=False, numeric_failure_cause=None,
                  native_executed=False, Torch_executed=False, qualification="TRANSPORT_ONLY")
    try:
        contract, R, Z, A, proof, raws = source_proof(output)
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
            zip_proof = Z.whole_zip(zip_raw, ["complete-evidence.tar.gz", "complete-archive.json"],
                                   {"complete-evidence.tar.gz": contract["gzip"]},
                                   contract["limits"]["maximum_outer_member_bytes"], output)
            zip_proof_pin = save(output / "complete-ZIP-readback.json", zip_proof)
            manifest_path = output / "complete-members/complete-archive.json"
            manifest_raw, manifest_physical = stable(manifest_path,
                zip_proof["complete_members"]["complete-archive.json"]["identity"])
            require(len(manifest_raw) <= contract["limits"]["maximum_manifest_bytes"],
                    "complete original manifest within unchanged sixteen-MiB bound")
            archive = Z.parse_json(manifest_raw)
            require(len(archive["complete_files"]) == contract["original_complete_file_count"]
                    <= contract["limits"]["maximum_original_file_count"],
                    "all original file records, with no subset or missing-field defaults")
            cache = output / "cache"
            cache.mkdir()
            tar_proof = A.materialize_and_receive(Z, archive,
                output / "complete-members/complete-evidence.tar.gz", contract["gzip"],
                contract["original_complete_file_count"], [], cache, output / "selected-originals")
            tar_proof_pin = save(output / "complete-gzip-TAR-readback.json", tar_proof)
            available = original_case_availability(archive, raws["original-cases.json"])
            availability_pin = save(output / "original-case-file-availability.json", available)
            after, metadata_after = official(R, contract, token, output / "official-after")
            require(before == after and metadata == metadata_after,
                    "all original official run/job/artifact fields unchanged through the complete receipt")
            require(stable(zip_path, contract["zip"]) == (zip_raw, zip_physical)
                    and stable(manifest_path, identity(manifest_raw))[1] == manifest_physical,
                    "whole original ZIP and complete manifest remain physically unchanged")
            finish_sources(proof)
            receipt = dict(schema="heptatorch.adam16.actual50498695624.complete-ZIP-receipt.v1",
                           status="PASS_COMPLETE_ORIGINAL_FAILED_ADAM16_ZIP_ONLY",
                           complete_original_metadata=metadata,
                           complete_original_ZIP=contract["zip"], complete_original_gzip=contract["gzip"],
                           complete_original_archive_manifest=identity(manifest_raw),
                           complete_original_file_count=310,
                           complete_original_TAR=tar_proof["complete_materialized_TAR_identity"],
                           complete_ZIP_reader=zip_proof_pin, complete_gzip_TAR_reader=tar_proof_pin,
                           original_case_file_availability=availability_pin,
                           complete_original_ZIP_received=True, every_original_TAR_payload_verified=True,
                           whole_original_report_fields_preserved_in_ZIP=True,
                           no_archived_code_executed=True, native_or_Torch_reexecuted=False,
                           original_application_status=archive["original_application_status"],
                           original_application_qualification=archive["original_application_qualification"],
                           original_failure_reclassified=False, actual_case_results_decoded=False,
                           numeric_failure_cause=None, qualification="TRANSPORT_ONLY")
            save(output / "receipt-summary.json", receipt)
            ledger = build_exports(R, contract, output, zip_raw, receipt)
            report.update(status="PASS_COMPLETE_ORIGINAL_FAILED_ADAM16_ZIP_ONLY",
                          archive_received=True, complete_stdout_ledger=identity(encoded(ledger)),
                          original_complete_file_count=310, complete_original_ZIP=contract["zip"])
    except BaseException:
        report["error"] = traceback.format_exc()
        save_raw(output / "failure.txt", report["error"].encode("utf-8"))
    save(output / "result.json", report)
    print(json.dumps(report, sort_keys=True, separators=(",", ":"), allow_nan=False), flush=True)
    return int(report["status"] not in ("PASS_COMPLETE_FIXED_RELAY_SOURCES_ONLY",
                                      "PASS_COMPLETE_ORIGINAL_FAILED_ADAM16_ZIP_ONLY"))


if __name__ == "__main__":
    raise SystemExit(main())
