#!/usr/bin/env python3
"""Preserve one fixed successful Generator131 artifact; never execute native or Torch."""
import argparse
import gzip
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import shutil
import stat
import sys
import tarfile
import traceback
import urllib.error
import urllib.parse
import urllib.request
import zipfile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
BLOCK = 1024 * 1024
MAX_JSON = 512 * BLOCK
PROFILE = HERE / "source-run.json"


def need(value, message):
    if not value:
        raise ValueError(message)


def object_pairs(pairs):
    result = {}
    for name, value in pairs:
        need(name not in result, "no duplicate JSON keys")
        result[name] = value
    return result


def decode(raw):
    return json.loads(raw, object_pairs_hook=object_pairs,
                      parse_constant=lambda value: (_ for _ in ()).throw(ValueError("finite JSON")))


def encode(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()


def save(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("xb") as stream:
        stream.write(encode(value))
        stream.flush()
        os.fsync(stream.fileno())


def identity(path):
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1 and not path.is_symlink(),
         "complete ordinary source file: " + str(path))
    size, digest = 0, hashlib.sha256()
    with path.open("rb") as stream:
        while data := stream.read(BLOCK):
            size += len(data)
            digest.update(data)
    after = path.lstat()
    fields = ("st_dev", "st_ino", "st_mode", "st_nlink", "st_size", "st_mtime_ns", "st_ctime_ns")
    need(all(getattr(before, key) == getattr(after, key) for key in fields)
         and size == before.st_size, "unchanged complete source file")
    return dict(bytes=size, sha256=digest.hexdigest())


def whole_json(path, limit=MAX_JSON):
    need(path.stat().st_size <= limit, "bounded complete JSON file")
    raw = path.read_bytes()
    need(len(raw) <= limit, "bounded complete JSON bytes")
    return decode(raw)


def source_inputs(profile):
    paths = [HERE / name for name in ("run.py", "source-run.json", "split.py")]
    paths += [ROOT / ".github/workflows/hia-generator131-preserve.yml"]
    paths += [ROOT / name for name in profile["original_transport_producers"]]
    paths += [ROOT / profile["source_job_log"]["path"]]
    result = {str(path.relative_to(ROOT)): identity(path) for path in paths}
    for name, sha in profile["original_transport_producers"].items():
        need(result[name]["sha256"] == sha, "unchanged whole original transport producer: " + name)
    log = profile["source_job_log"]
    need(result[log["path"]] == {key: log[key] for key in ("bytes", "sha256")},
         "complete already-published source job log")
    return result


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, request, fp, code, message, headers, newurl):
        return None


def api_request(path, token):
    need(path.startswith("/repos/TrillionniumFoundation/HeptaTorch/"),
         "fixed repository API only")
    return urllib.request.Request("https://api.github.com" + path, headers={
        "Accept": "application/vnd.github+json",
        "Authorization": "Bearer " + token,
        "X-GitHub-Api-Version": "2022-11-28",
        "User-Agent": "HeptaTorch-fixed-Generator131-preserver",
    })


def api_json(path, token):
    try:
        with urllib.request.build_opener(NoRedirect()).open(api_request(path, token), timeout=60) as stream:
            raw = stream.read(16 * BLOCK + 1)
        need(len(raw) <= 16 * BLOCK, "bounded complete official source metadata")
        return decode(raw)
    except (urllib.error.URLError, TimeoutError) as error:
        raise RuntimeError("official GitHub metadata read failed: " + type(error).__name__) from None


def metadata(profile, token):
    prefix = "/repos/" + profile["repository"] + "/actions/"
    run = api_json(prefix + "runs/" + str(profile["run_id"]), token)
    job = api_json(prefix + "jobs/" + str(profile["job_id"]), token)
    artifact = api_json(prefix + "artifacts/" + str(profile["artifact"]["id"]), token)
    listing = api_json(prefix + "runs/" + str(profile["run_id"]) + "/artifacts?per_page=100", token)
    need(run["id"] == profile["run_id"] and run["head_sha"] == profile["source_head"]
         and run["run_attempt"] == profile["run_attempt"] and run["workflow_id"] == profile["workflow_id"]
         and run["status"] == "completed" and run["conclusion"] == "success",
         "one exact completed successful original source run")
    need(job["id"] == profile["job_id"] and job["run_id"] == profile["run_id"]
         and job["head_sha"] == profile["source_head"]
         and job["status"] == "completed" and job["conclusion"] == "success"
         and job["steps"] and all(row["status"] == "completed"
             and row["conclusion"] in ("success", "skipped") for row in job["steps"]),
         "same actual complete original successful job and every terminal step")
    expected = profile["artifact"]
    need(artifact["id"] == expected["id"] and artifact["name"] == expected["name"]
         and artifact["size_in_bytes"] == expected["bytes"] and artifact["expired"] is False
         and artifact["digest"] == "sha256:" + expected["sha256"]
         and artifact["workflow_run"]["id"] == profile["run_id"]
         and artifact["workflow_run"]["head_sha"] == profile["source_head"]
         and listing["total_count"] == len(listing["artifacts"]) == 1
         and listing["artifacts"][0] == artifact,
         "entire fixed original artifact in the same source run")
    return dict(run=run, job=job, artifact=artifact, complete_artifact_listing=listing)


def download(profile, token, destination):
    path = "/repos/" + profile["repository"] + "/actions/artifacts/" + str(profile["artifact"]["id"]) + "/zip"
    try:
        try:
            response = urllib.request.build_opener(NoRedirect()).open(api_request(path, token), timeout=60)
        except urllib.error.HTTPError as redirect:
            need(redirect.code in (301, 302, 303, 307, 308), "official artifact download redirect")
            location = redirect.headers["Location"]
            target = urllib.parse.urlsplit(location)
            need(target.scheme == "https" and target.hostname and target.username is None
                 and target.password is None and not target.fragment, "secure signed artifact location")
            # A new unauthenticated request prevents forwarding the GitHub credential.
            response = urllib.request.urlopen(urllib.request.Request(location, headers={
                "User-Agent": "HeptaTorch-fixed-Generator131-preserver"}), timeout=60)
        size, digest = 0, hashlib.sha256()
        with response, destination.open("xb") as stream:
            while data := response.read(BLOCK):
                size += len(data)
                need(size <= profile["artifact"]["bytes"], "bounded exact original artifact download")
                stream.write(data)
                digest.update(data)
            stream.flush()
            os.fsync(stream.fileno())
        result = dict(bytes=size, sha256=digest.hexdigest())
        need(result == {key: profile["artifact"][key] for key in ("bytes", "sha256")},
             "complete original artifact ZIP bytes and SHA256")
        return result
    except (urllib.error.URLError, TimeoutError) as error:
        # Signed locations and credentials never enter reports or stdout.
        raise RuntimeError("original artifact byte download failed: " + type(error).__name__) from None


def safe_name(name):
    need(isinstance(name, str) and name and "\x00" not in name and "\\" not in name,
         "ordinary original POSIX name")
    value = PurePosixPath(name)
    need(not value.is_absolute() and ".." not in value.parts and str(value) == name,
         "canonical original relative path")
    return name


def zip_members(path, output, profile):
    expected = set()
    for name in profile["archives"]:
        expected.update((name, name + ".manifest.jsonl.gz", name + ".verification.json"))
    output.mkdir(parents=True, exist_ok=False)
    rows = {}
    with zipfile.ZipFile(path) as archive:
        members = archive.infolist()
        need(len(members) == len(expected) and {row.filename for row in members} == expected,
             "all and only six original archive, manifest and verification members")
        for member in members:
            name = safe_name(member.filename)
            need(not member.is_dir() and not member.flag_bits & 1
                 and not stat.S_ISLNK(member.external_attr >> 16), "ordinary unencrypted original ZIP member")
            size, digest = 0, hashlib.sha256()
            with archive.open(member) as source, (output / name).open("xb") as destination:
                while data := source.read(BLOCK):
                    destination.write(data)
                    digest.update(data)
                    size += len(data)
                destination.flush()
                os.fsync(destination.fileno())
            need(size == member.file_size, "full original ZIP member through CRC and EOF")
            rows[name] = dict(bytes=size, sha256=digest.hexdigest(), zip_crc32=member.CRC)
    for name, row in profile["archives"].items():
        need({key: rows[name][key] for key in ("bytes", "sha256")}
             == {key: row[key] for key in ("bytes", "sha256")}, "fixed entire original PAX archive")
        need({key: rows[name + ".manifest.jsonl.gz"][key] for key in ("bytes", "sha256")}
             == row["manifest"], "fixed entire original member inventory")
    return rows


def archive_readback(archive_path, expected, capture_name=None, capture_path=None):
    manifest_path = archive_path.with_name(archive_path.name + ".manifest.jsonl.gz")
    verification_path = archive_path.with_name(archive_path.name + ".verification.json")
    source_before = {p.name: identity(p) for p in (archive_path, manifest_path, verification_path)}
    verification = whole_json(verification_path, 2 * BLOCK)
    need(verification["schema"] == "heptatorch.complete-evidence-tar.v1"
         and verification["status"] == "PASS_COMPLETE_EVIDENCE_TAR_READBACK"
         and verification["all_original_paths_bytes_modes_and_links_retained"] is True
         and verification["full_gzip_crc_read"] is True and verification["original_inputs_unchanged"] is True
         and verification["numerical_qualification_added_by_packaging"] is False,
         "complete original packager receipt and finite scope")
    for key in ("entries", "files", "original_bytes", "exclusions"):
        need(verification[key] == expected[key], "fixed complete original " + key)
    for role, path in (("archive", archive_path), ("manifest", manifest_path)):
        need(source_before[path.name] == {key: verification[role][key] for key in ("bytes", "sha256")},
             "entire original packaging metadata bound to its physical archive")
    inventory = {}
    with gzip.open(manifest_path, "rb") as stream:
        for raw in stream:
            need(len(raw) <= BLOCK, "bounded whole manifest row")
            row = decode(raw)
            name = safe_name(row.pop("path"))
            need(name not in inventory and len(inventory) < expected["entries"], "unique complete original census")
            inventory[name] = row
    need(len(inventory) == expected["entries"] and inventory["."]["type"] == "directory",
         "complete original manifest including root")
    observed, file_count, byte_count = set(), 0, 0
    captured = None
    with tarfile.open(archive_path, "r|gz") as archive:
        for member in archive:
            name = safe_name(member.name)
            need(name in inventory and name not in observed, "one exact original PAX entry: " + name)
            row = dict(mode=member.mode)
            if member.isfile():
                size, digest = 0, hashlib.sha256()
                capture = capture_path.open("xb") if name == capture_name else None
                try:
                    with archive.extractfile(member) as source:
                        while data := source.read(BLOCK):
                            size += len(data)
                            digest.update(data)
                            if capture is not None:
                                need(size <= MAX_JSON, "bounded complete original qualification receipt")
                                capture.write(data)
                finally:
                    if capture is not None:
                        capture.flush()
                        os.fsync(capture.fileno())
                        capture.close()
                need(size == member.size, "entire original archived file through EOF")
                row.update(type="file", bytes=size, sha256=digest.hexdigest())
                file_count += 1
                byte_count += size
                if capture is not None:
                    captured = dict(path=name, bytes=size, sha256=digest.hexdigest())
            elif member.isdir():
                row.update(type="directory")
            elif member.issym():
                row.update(type="symlink", target=member.linkname)
            else:
                raise ValueError("unexpected original archived entry type: " + name)
            need(row == inventory[name], "every original file byte, mode and link target: " + name)
            observed.add(name)
    # Tar iteration may stop before the gzip trailer: consume the whole gzip again.
    with gzip.open(archive_path, "rb") as stream:
        while stream.read(BLOCK):
            pass
    need(observed == set(inventory) and file_count == expected["files"]
         and byte_count == expected["original_bytes"], "complete original path, file and byte census")
    need(capture_name is None or captured is not None, "complete original final qualification is present")
    need(source_before == {p.name: identity(p) for p in (archive_path, manifest_path, verification_path)},
         "all original packaging inputs unchanged after the full independent read")
    return dict(status="PASS_ALL_ORIGINAL_ARCHIVE_MEMBERS_BYTES_MODES_AND_LINKS",
                entries=len(observed), files=file_count, original_bytes=byte_count,
                full_gzip_crc_read=True, original_inputs_unchanged=True,
                source_files=source_before, exclusions=verification["exclusions"], captured=captured,
                native_or_Torch_executed=False, numerical_qualification_added=False)


def qualification_readback(path, profile):
    value, expected = whole_json(path), profile["qualification"]
    for key in ("schema", "status", "source_sha256", "native_sha256", "counts",
                "original_case_groups", "complete_bound_files", "original_evidence_files"):
        need(value[key] == expected[key], "exact original final qualification " + key)
    need(value["official_run"] == dict(id=str(profile["run_id"]), attempt=str(profile["run_attempt"]),
            head_sha=profile["source_head"], prior_pipeline_status="success"),
         "same exact original official successful run identity")
    need(value["independent_CI_qualified"] is True
         and value["complete_original_predicates_preserved"] is True
         and value["complete_current_source_inputs_rebound"] is True
         and value["source_and_original_evidence_unchanged"] is True
         and value["historical_ancestor_cold_builds_claimed"] is False
         and value["actual_application_cold_builds"] == [2711, 2757]
         and value["nonempty_Saved_coverage_qualified"] is False
         and value["full_pytorch_rewrite_complete"] is False,
         "preserve every original finite qualification boundary")
    need(len(value["inputs"]) == len(value["physical_inputs"]) == expected["complete_bound_files"]
         and set(value["inputs"]) == set(value["physical_inputs"]),
         "complete original final bound and physical input populations")
    pair = value["whole_abi_pair"]
    need(pair["status"] == "PASS_COMPLETE_NATIVE_TOOL_COLD_PAIR"
         and pair["total_input_files"] == expected["total_workspace32_input_files"]
         and pair["native_processes"] == 20 and pair["total_artifacts"] == 108
         and pair["identical_nonreport_artifact_pairs"] == 53
         and pair["ABI59_qualified"] is False and pair["application_executed"] is False,
         "whole original workspace32 pair scope: 425 total inputs, including three wrapper sources")
    domain = value["corrected_Saved_domain"]
    need(domain["observations"] == expected["corrected_domain_observations"]
         and domain["live_Saved_rows_across_observations"] == expected["live_Saved_rows"],
         "original corrected Tensor/Saved domain remains explicitly without live Saved coverage")
    custody = value["private_custody"]
    private = custody["complete_private_profile"]
    need(private["installation_files"] == expected["copied_private_files"]
         and custody["original_full_population_predicates_preserved"] is True
         and custody["actual_original131_private_interpreter_verified"] is True,
         "original complete copied private installation")
    wheel = custody["complete_environment"]["wheel"]
    environment = custody["complete_environment"]
    need(environment["installation_files"] == expected["copied_private_files"]
         and environment["wheel_members"] == expected["official_wheel_members"]
         and environment["copied_dependency_and_python_files"] == expected["private_dependency_files"]
         and environment["complete_wheel_member_bytes_and_modes_verified"] is True,
         "complete original wheel member and private dependency populations")
    need({key: wheel[key] for key in ("bytes", "sha256")} == expected["wheel"],
         "same entire original official reference wheel")
    return dict(status="PASS_FIXED_SOURCE_CI_RECEIPT_IDENTITY_AND_SCOPE",
                source_receipt=identity(path), original_run=value["official_run"],
                original_status=value["status"], counts=value["counts"],
                original_case_groups=value["original_case_groups"],
                complete_bound_files=value["complete_bound_files"],
                original_evidence_files=value["original_evidence_files"],
                whole_workspace32_input_files=pair["total_input_files"],
                original_workspace32_input_files=expected["original_workspace32_input_files"],
                corrected_Saved_domain=domain, original_CI_qualification_reexecuted=False,
                native_or_Torch_executed=False, numerical_qualification_added=False,
                nonempty_Saved_coverage_qualified=False, full_pytorch_rewrite_complete=False)


def execute(output, profile, local_zip=None):
    need(not output.exists(), "fresh preservation directory")
    output.mkdir(parents=True)
    report = dict(schema="heptatorch.generator131.fixed-artifact-preservation.v1", status="RUNNING",
                  source_run_id=profile["run_id"], source_artifact_id=profile["artifact"]["id"],
                  original_artifact_deleted=False, native_or_Torch_executed=False,
                  numerical_qualification_added=False, original_CI_qualification_reexecuted=False)
    try:
        need(shutil.disk_usage(output).free >= 20 * 1024 ** 3,
             "at least 20 GiB free for complete original ZIP, readback and independent full transport")
        before = source_inputs(profile)
        transport, readback = output / "transport-input", output / "readback"
        transport.mkdir()
        readback.mkdir()
        provenance = transport / "provenance"
        provenance.mkdir()
        token = os.environ.get("GH_TOKEN") or os.environ.get("GITHUB_TOKEN")
        need(bool(token), "authorized read-only GitHub token for exact original run metadata")
        first = metadata(profile, token)
        save(provenance / "official-source-before.json", first)
        original_zip = transport / "original-17087536146.zip"
        if local_zip is None:
            zip_identity = download(profile, token, original_zip)
        else:
            need(identity(local_zip) == {key: profile["artifact"][key] for key in ("bytes", "sha256")},
                 "fixed complete local original ZIP")
            shutil.copyfile(local_zip, original_zip)
            zip_identity = identity(original_zip)
        need(zip_identity == {key: profile["artifact"][key] for key in ("bytes", "sha256")},
             "fixed full original ZIP bytes")
        members = zip_members(original_zip, readback / "original-members", profile)
        save(provenance / "original-zip-members.json", members)
        tar_reports = {}
        for name, expected in profile["archives"].items():
            capture_name = profile["qualification"]["path"] if name == "evidence.tar.gz" else None
            capture_path = readback / "original-ci-qualification.json" if capture_name else None
            tar_reports[name] = archive_readback(readback / "original-members" / name, expected,
                                                capture_name, capture_path)
            save(provenance / (name + ".complete-readback.json"), tar_reports[name])
            print(json.dumps(dict(archive=name, **{key: tar_reports[name][key]
                  for key in ("status", "entries", "files", "original_bytes")}), sort_keys=True), flush=True)
        qualification = qualification_readback(readback / "original-ci-qualification.json", profile)
        save(provenance / "original-ci-qualification-scope.json", qualification)
        second = metadata(profile, token)
        save(provenance / "official-source-after.json", second)
        need(first["artifact"] == second["artifact"]
             and first["run"]["head_sha"] == second["run"]["head_sha"],
             "same fixed source artifact and successful source head after complete independent readback")
        need(identity(original_zip) == zip_identity and source_inputs(profile) == before,
             "entire original ZIP and every preserver source unchanged after complete readback")
        for relative, pin in before.items():
            destination = transport / "preserver-source" / relative
            destination.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(ROOT / relative, destination)
            need(identity(destination) == pin, "complete unchanged preservation producer copy")
        report.update(status="PASS_FIXED_ORIGINAL_GENERATOR131_ZIP_AND_ALL_ARCHIVED_BYTES",
            original_zip=dict(path=str(original_zip), **zip_identity), source_inputs=before,
            all_original_zip_members=members, complete_original_archive_readbacks=tar_reports,
            original_qualification=qualification, original_bytes_preserved=True,
            all_original_inputs_unchanged=True, original_artifact_extracted_for_readback_only=True,
            original_artifact_ZIP_repacked=False, transport_input=str(transport),
            preservation_run=dict(id=os.environ.get("GITHUB_RUN_ID"),
                                  attempt=os.environ.get("GITHUB_RUN_ATTEMPT"),
                                  head_sha=os.environ.get("GITHUB_SHA")))
        save(provenance / "complete-preservation.json", report)
        save(output / "report.json", report)
        print(json.dumps({key: report[key] for key in ("status", "source_run_id", "source_artifact_id",
              "original_zip", "native_or_Torch_executed", "numerical_qualification_added")}, sort_keys=True), flush=True)
        return report
    except BaseException:
        report.update(status="FAIL_FIXED_ORIGINAL_GENERATOR131_ARTIFACT_PRESERVATION",
                      error=traceback.format_exc(), original_artifact_deleted=False)
        save(output / "report.json", report)
        raise


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--plan", action="store_true")
    parser.add_argument("--local-zip", type=Path)
    args = parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "assertion-enabled isolated Python -I -S -B")
    profile = whole_json(PROFILE, 2 * BLOCK)
    if args.plan:
        print(json.dumps(dict(schema="heptatorch.generator131.fixed-preservation-plan.v1",
              fixed_source=profile, inputs=source_inputs(profile), output=str(args.output.resolve()),
              minimum_free_bytes=20 * 1024 ** 3, split_bytes=96 * BLOCK, maximum_parts=64,
              original_ZIP_bytes_preserved=True, native_or_Torch_executed=False,
              numerical_qualification_added=False), sort_keys=True))
        return 0
    execute(args.output.resolve(), profile, args.local_zip)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
