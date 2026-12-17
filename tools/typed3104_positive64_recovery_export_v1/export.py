#!/usr/bin/env python3
"""Export exact saved recovery reports and session metadata after complete archive authentication.

This reads the successful recovery artifact. It neither reruns that recovery nor
executes an archived source, numerical program or Torch reference. Whole Owner
payloads and all prior diagnostic records remain inside the retained exact ZIP;
the four console channels carry only complete selected diagnostic files.
"""
import argparse
import base64
from decimal import Decimal
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import re
import tarfile
import urllib.error
import urllib.parse
import urllib.request
import zipfile
import zlib


def need(ok, reason):
    if not ok:
        raise AssertionError("typed3104 failed-session evidence recovery: " + reason)


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def normalized(value):
    need(type(value) is str and value and "\0" not in value, "nonempty complete path text")
    parsed = PurePosixPath(value)
    need(not parsed.is_absolute() and str(parsed) == value
         and not any(part in ("", ".", "..") for part in parsed.parts),
         "one normalized relative archive path")
    return parsed


class WholeStream:
    def __init__(self, stream):
        self.stream = stream
        self.digest = hashlib.sha256()
        self.size = 0

    def read(self, count=-1):
        value = self.stream.read(count)
        self.digest.update(value)
        self.size += len(value)
        return value

    def finish(self):
        while self.read(1 << 20):
            pass
        return dict(bytes=self.size, sha256=self.digest.hexdigest())


def header_matches(info, row):
    expected = normalized(row["path"])
    need(info.name.rstrip("/") == str(expected) and info.mode == int(row["mode"], 8)
         and info.uid == row["uid"] and info.gid == row["gid"]
         and not getattr(info, "sparse", None)
         and set(info.pax_headers) <= {"path", "linkpath", "mtime"},
         "all original TAR names, modes, ownership and ordinary PAX metadata")
    timestamp = Decimal(info.pax_headers.get("mtime", str(info.mtime))) * 1_000_000_000
    need(timestamp == row["mtime_ns"], "every exact original nanosecond timestamp")
    if row["kind"] == "directory":
        need(info.type == tarfile.DIRTYPE and info.size == 0, "exact empty directory header")
    elif row["kind"] == "symlink":
        need(info.type == tarfile.SYMTYPE and info.size == 0 and info.linkname == row["target"],
             "entire symlink target and zero payload")
    elif "hardlink_to" in row:
        need(info.type == tarfile.LNKTYPE and info.size == 0 and info.linkname == row["hardlink_to"],
             "entire prior hardlink target and zero inline payload")
    else:
        need(info.type == tarfile.REGTYPE and info.size == row["size"],
             "complete regular-file extent from the original manifest")


def parse_tar(archive, manifest, members, visitor=None):
    seen = []
    with archive.open("native-evidence.tar", "r") as zipped:
        stream = WholeStream(zipped)
        with tarfile.open(fileobj=stream, mode="r|") as tar:
            for info in tar:
                name = info.name.rstrip("/")
                need(len(seen) < len(members) and name == manifest["members"][len(seen)]["path"],
                     "every TAR member appears once in its entire original order")
                row = members[name]
                header_matches(info, row)
                source = tar.extractfile(info) if row["kind"] == "file" and "hardlink_to" not in row else None
                digest, size = hashlib.sha256(), 0
                sink = visitor("begin", row, None) if visitor is not None else None
                try:
                    if source is not None:
                        while block := source.read(1 << 20):
                            digest.update(block)
                            size += len(block)
                            if sink is not None:
                                sink.write(block)
                        need(size == row["size"] and digest.hexdigest() == row["sha256"],
                             "every original ordinary file completely read and hashed through EOF")
                    if visitor is not None:
                        visitor("end", row, sink)
                finally:
                    if source is not None:
                        source.close()
                    if sink is not None:
                        sink.close()
                seen.append(name)
        whole = stream.finish()
    need(seen == list(members) and whole == dict(bytes=manifest["archive"]["size"],
                                               sha256=manifest["archive"]["sha256"]),
         "entire TAR, all headers, padding, data and trailing bytes through ZIP CRC/EOF")
    return whole


def no_duplicate_keys(pairs):
    result = {}
    for key, value in pairs:
        need(key not in result, "no duplicate JSON keys")
        result[key] = value
    return result


def parse_json(raw):
    return json.loads(raw.decode("utf-8"), object_pairs_hook=no_duplicate_keys,
                      parse_constant=lambda value: (_ for _ in ()).throw(ValueError(value)))


def write_json(path, value):
    path.write_text(json.dumps(value, indent=2, sort_keys=True) + "\n", encoding="utf-8")


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, request, fp, code, message, headers, target):
        return None


def api_request(contract, suffix, token):
    url = "https://api.github.com/repos/" + contract["repository"] + suffix
    request = urllib.request.Request(url, headers={
        "Authorization": "Bearer " + token,
        "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28",
        "User-Agent": "HeptaTorch-typed3104-failure-evidence-recovery"})
    return urllib.request.build_opener(NoRedirect).open(request, timeout=180)


def api_json(contract, suffix, token, destination):
    with api_request(contract, suffix, token) as response:
        need(response.status == 200, "complete official metadata response")
        raw = response.read((32 << 20) + 1)
        need(len(raw) <= 32 << 20 and not response.read(1), "bounded whole metadata through EOF")
    destination.write_bytes(raw)
    return parse_json(raw)


def download(contract, token, destination):
    try:
        response = api_request(contract, "/actions/artifacts/" + str(contract["artifact_id"]) + "/zip", token)
    except urllib.error.HTTPError as error:
        need(error.code in (301, 302, 303, 307, 308), "official artifact download redirect")
        target = error.headers.get("Location", "")
        error.close()
        parsed = urllib.parse.urlsplit(target)
        need(parsed.scheme == "https" and parsed.hostname and not parsed.username
             and not parsed.password and not parsed.fragment, "one authenticated HTTPS artifact redirect")
        # The API credential is deliberately absent from the signed storage request.
        response = urllib.request.build_opener(NoRedirect).open(
            urllib.request.Request(target, headers={"User-Agent": "HeptaTorch-artifact-recovery"}),
            timeout=180)
    digest, size = hashlib.sha256(), 0
    with response, destination.open("xb") as output:
        need(response.status == 200, "successful artifact bytes response")
        while block := response.read(1 << 20):
            size += len(block)
            need(size <= contract["zip"]["bytes"], "no bytes beyond the fixed original ZIP extent")
            digest.update(block)
            output.write(block)
    actual = dict(bytes=size, sha256=digest.hexdigest())
    need(actual == contract["zip"], "all original ZIP bytes and fixed complete SHA-256 through EOF")
    return actual


class MultipleFiles:
    def __init__(self, destinations):
        self.streams = []
        for destination in destinations:
            destination.parent.mkdir(parents=True, exist_ok=True)
            self.streams.append(destination.open("xb"))

    def write(self, block):
        for stream in self.streams:
            stream.write(block)

    def close(self):
        for stream in self.streams:
            stream.close()


def file_identity(path):
    digest, size = hashlib.sha256(), 0
    with path.open("rb") as stream:
        while block := stream.read(1 << 20):
            digest.update(block)
            size += len(block)
    return dict(bytes=size, sha256=digest.hexdigest())


def member_table(manifest, expected_roots, expected_inputs=None, source_pins=None):
    need(set(manifest) == {"schema", "qualification", "source_roots", "requested_inputs",
                          "missing_inputs", "archive", "members"}
         and manifest["schema"] == "heptatorch-evidence-archive-v1"
         and manifest["qualification"] == "transport-only"
         and manifest["missing_inputs"] == []
         and set(manifest["source_roots"]) == set(expected_roots)
         and all(type(value) is str and value for value in manifest["source_roots"].values()),
         "whole archive format, root labels and no missing publication inputs")
    need(type(manifest["requested_inputs"]) is list
         and len(manifest["requested_inputs"]) == len(set(manifest["requested_inputs"]))
         and all(str(normalized(path)) == path for path in manifest["requested_inputs"]),
         "complete unique declared archive inputs")
    if expected_inputs is not None:
        need(manifest["requested_inputs"] == expected_inputs,
             "every requested original recovery publication input in order")
    need(set(manifest["archive"]) == {"path", "size", "sha256"}
         and manifest["archive"]["path"] == "native-evidence.tar"
         and type(manifest["archive"]["size"]) is int
         and 0 < manifest["archive"]["size"] <= 16 * (1 << 30)
         and re.fullmatch(r"[0-9a-f]{64}", manifest["archive"]["sha256"]) is not None
         and type(manifest["members"]) is list and manifest["members"],
         "whole fixed-ZIP-bound TAR identity and a nonempty complete manifest")
    members = {}
    common = {"path", "mode", "uid", "gid", "mtime_ns", "kind"}
    for row in manifest["members"]:
        path = str(normalized(row["path"]))
        need(path not in members and normalized(path).parts[0] in manifest["source_roots"]
             and re.fullmatch(r"[0-7]{4}", row["mode"]) is not None
             and all(type(row[key]) is int for key in ("uid", "gid", "mtime_ns")),
             "unique safe complete member path and original mode/ownership/time")
        if row["kind"] == "file":
            extra = {"size", "sha256"} | ({"hardlink_to"} if "hardlink_to" in row else set())
            need(set(row) == common | extra and type(row["size"]) is int and row["size"] >= 0
                 and re.fullmatch(r"[0-9a-f]{64}", row["sha256"]) is not None,
                 "every complete regular file extent and digest")
            if "hardlink_to" in row:
                target = str(normalized(row["hardlink_to"]))
                need(target in members and members[target]["kind"] == "file"
                     and members[target]["sha256"] == row["sha256"]
                     and members[target]["size"] == row["size"],
                     "complete prior hardlink payload without following a filesystem link")
        elif row["kind"] == "symlink":
            need(set(row) == common | {"target", "target_sha256"}
                 and type(row["target"]) is str and "\0" not in row["target"]
                 and hashlib.sha256(os.fsencode(row["target"])).hexdigest() == row["target_sha256"],
                 "entire symbolic target spelling and digest without following it")
        else:
            need(row["kind"] == "directory" and set(row) == common,
                 "all remaining entries are exact ordinary directories")
        members[path] = row
    for path, expected in (source_pins or {}).items():
        need(path in members and members[path]["kind"] == "file"
             and dict(bytes=members[path]["size"], sha256=members[path]["sha256"]) == expected,
             "whole archived source or source-contract pin: " + path)
    return members


def read_metadata(archive, manifest_limit=256 << 20):
    infos = archive.infolist()
    need(len(infos) == 3 and {info.filename for info in infos} ==
         {"native-evidence.tar", "manifest.json", "SHA256SUMS"}
         and all(info.orig_filename == info.filename and not info.is_dir()
                 and not info.flag_bits & 1 for info in infos),
         "the three exact unencrypted recovery ZIP members without duplicates")
    need(archive.getinfo("manifest.json").file_size <= manifest_limit
         and archive.getinfo("SHA256SUMS").file_size <= 1024,
         "bounded whole recovery metadata")
    manifest_raw, sums = archive.read("manifest.json"), archive.read("SHA256SUMS")
    manifest = parse_json(manifest_raw)
    need(sums == (manifest["archive"]["sha256"] + "  native-evidence.tar\n"
                  + hashlib.sha256(manifest_raw).hexdigest() + "  manifest.json\n").encode("ascii")
         and archive.getinfo("native-evidence.tar").file_size == manifest["archive"]["size"],
         "both exact SHA256SUMS lines and the entire TAR extent from the ZIP directory")
    inventory = [dict(name=info.filename, bytes=info.file_size, compressed_bytes=info.compress_size,
                      CRC=info.CRC, flags=info.flag_bits, compression=info.compress_type)
                 for info in infos]
    return manifest_raw, sums, manifest, inventory


def original_contract(contract, members):
    path = contract["recovery_evidence_prefix"] + "/source-contract.json"
    need(path in members and dict(bytes=members[path]["size"], sha256=members[path]["sha256"])
         == contract["original_contract_identity"], "exact original failed-run recovery contract")
    return path


def select_files(contract, members):
    base = contract["recovery_evidence_prefix"]
    original = contract["original_failure_contract"]
    essential = {base + "/" + name for name in contract["complete_recovery_records"]}
    essential |= {base + "/original-members/" + path for path in original["source_pins"]}
    essential |= {base + "/original-members/" + path for path in original["required_files"]
                  if base + "/original-members/" + path in members}
    prefix = base + "/original-members/" + original["native_prefix"]
    pattern = re.compile(re.escape(prefix) + r"/batch-([0-9]{4})$")
    sessions = sorted((int(match.group(1)), path) for path, row in members.items()
                      if row["kind"] == "directory" and (match := pattern.fullmatch(path)))
    need(len(sessions) == 2 and len({number for number, path in sessions}) == 2,
         "the completed recovery retains both exact selected session directories")
    session_roots = [path for number, path in sessions]
    process_prefix = base + "/original-members/" + original["complete_prefixes"][1]
    need(process_prefix in members and members[process_prefix]["kind"] == "directory",
         "complete saved original native supervisor directory")
    for path, row in members.items():
        if row["kind"] != "file":
            continue
        if path.startswith(process_prefix + "/"):
            essential.add(path)
        if any(path.startswith(session + "/") for session in session_roots):
            if "/owner-cas/" not in path:
                essential.add(path)
    need(essential <= set(members)
         and all(members[path]["kind"] == "file" for path in essential),
         "every requested complete diagnostic record and source exists as a file")
    return [path for path in members if path in essential], session_roots, process_prefix


def complete_archive(zip_path, contract, output):
    with zipfile.ZipFile(zip_path, "r") as archive:
        manifest_raw, sums, manifest, inventory = read_metadata(archive)
        members = member_table(manifest, contract["recovery_source_roots"],
                               contract["recovery_requested_inputs"], contract["recovery_source_pins"])
        original_contract(contract, members)
        selected, sessions, process_prefix = select_files(contract, members)
        (output / "recovery-manifest.json").write_bytes(manifest_raw)
        (output / "recovery-SHA256SUMS").write_bytes(sums)
        write_json(output / "recovery-ZIP-central-directory.json", inventory)
        destinations = {path: output / "recovery-members" / Path(path) for path in selected}
        by_terminal = {}
        for path, destination in destinations.items():
            terminal = path
            while "hardlink_to" in members[terminal]:
                terminal = members[terminal]["hardlink_to"]
            by_terminal.setdefault(terminal, []).append(destination)
        visited = []
        def visitor(event, row, sink):
            if event == "begin" and row["path"] in by_terminal:
                visited.append(row["path"])
                return MultipleFiles(by_terminal[row["path"]])
            return None
        whole = parse_tar(archive, manifest, members, visitor)
        need(set(visited) == set(by_terminal), "every selected complete payload materialized exactly")
    for path, destination in destinations.items():
        need(file_identity(destination) == dict(bytes=members[path]["size"], sha256=members[path]["sha256"]),
             "independent full selected payload readback: " + path)
    write_json(output / "selected-recovery-member-manifest.json", [members[path] for path in selected])
    proof = dict(schema="heptatorch.typed3104-positive64-recovery-export.archive.v1",
        zip=file_identity(zip_path), archive=whole, manifest=identity(manifest_raw), checksums=identity(sums),
        complete_ZIP_members=3, complete_TAR_members=len(members),
        complete_regular_file_payloads=sum(row["kind"] == "file" for row in members.values()),
        complete_selected_files=len(selected), all_ZIP_members_read_through_CRC_and_EOF=True,
        whole_TAR_read_through_EOF=True, every_file_hash_and_link_metadata_verified=True,
        retained_original_ZIP=True, archived_source_executed=False)
    write_json(output / "complete-recovery-archive-readback.json", proof)
    return proof, members, selected, sessions, process_prefix


def materialized(output, path):
    normalized(path)
    return output / "recovery-members" / Path(path)


def complete_original_custody(contract, output, members, selected, sessions):
    base = contract["recovery_evidence_prefix"]
    def raw(name):
        return materialized(output, base + "/" + name).read_bytes()
    original_raw = raw("source-contract.json")
    need(identity(original_raw) == contract["original_contract_identity"]
         and parse_json(original_raw) == contract["original_failure_contract"],
         "the complete original failed-run contract is unchanged")
    original = contract["original_failure_contract"]
    result_raw = raw("recovery-result.json")
    result = parse_json(result_raw)
    need(result["schema"] == "heptatorch.typed3104-positive64-failure.complete-recovery.v1"
         and result["status"] == "PASS_COMPLETE_TYPED3104_POSITIVE64_FAILURE_BYTE_RECOVERY"
         and result["qualification"] == "failed-run-byte-recovery-only"
         and result["original_run"] == original["run_id"] and result["original_job"] == original["job_id"]
         and result["original_head"] == original["run_head"]
         and result["original_run_conclusion"] == "failure"
         and result["artifact_id"] == original["artifact_id"] and result["zip"] == original["zip"]
         and all(result[key] is False for key in ("archived_source_executed", "native_or_Torch_executed",
             "original_Owner_predicates_modified", "original_failure_reclassified",
             "failed_poststate_inferred", "typed3104_qualified", "public_acceptance_promoted")),
         "complete successful recovery retains the original failure and no execution qualification")
    original_manifest_raw, original_sums = raw("original-manifest.json"), raw("original-SHA256SUMS")
    original_manifest = parse_json(original_manifest_raw)
    original_members = member_table(original_manifest, original["source_roots"],
                                   source_pins=original["source_pins"])
    need(original_manifest["archive"] == dict(path="native-evidence.tar",
             size=original["maximum_tar_bytes"], sha256=original["tar_sha256"])
         and len(original_members) == original["members"]
         and original_sums == (original["tar_sha256"] + "  native-evidence.tar\n"
             + hashlib.sha256(original_manifest_raw).hexdigest() + "  manifest.json\n").encode("ascii"),
         "all original manifest records and exact original checksum list remain retained")
    readback = parse_json(raw("complete-archive-readback.json"))
    need(result["archive"] == readback
         and readback["archive"] == dict(bytes=original["maximum_tar_bytes"], sha256=original["tar_sha256"])
         and readback["members"] == original["members"]
         and readback["manifest"] == identity(original_manifest_raw)
         and readback["checksums"] == identity(original_sums)
         and all(readback[key] is True for key in ("all_regular_members_read_through_eof",
             "all_links_checked_without_following", "zip_crc_and_whole_tar_through_eof")),
         "the entire prior successful original-archive proof matches the complete recovery result")
    saved_presence = parse_json(raw("expected-original-file-presence.json"))
    expected_presence = [dict(path=path, present_in_complete_original_manifest=path in original_members,
        original_member=original_members.get(path),
        potentially_absent_after_native_process_termination=
            path in original["potentially_absent_after_native_process_termination"])
        for path in original["required_files"]]
    need(saved_presence == expected_presence == readback["expected_original_file_presence"]
         and readback["missing_expected_original_files"] ==
             [row["path"] for row in expected_presence if not row["present_in_complete_original_manifest"]]
         and set(readback["missing_expected_original_files"]) <=
             set(original["potentially_absent_after_native_process_termination"]),
         "complete original terminal-report presence or absence from every original manifest entry")
    prefix = base + "/original-members/"
    session_names = [path[len(prefix):] for path in sessions]
    need(result["actual_selected_session_roots"] == session_names
         == result["observed_failure"]["actual_selected_session_roots"],
         "both actual saved session roots are exactly the original complete recovery result")
    terminal = original["native_report"]
    need(result["observed_failure"]["native_report_present_in_complete_original_manifest"]
         is (terminal in original_members), "actual terminal-report presence, never an inferred result")
    if terminal in original_members:
        terminal_raw = materialized(output, prefix + terminal).read_bytes()
        need(result["observed_failure"]["complete_native_report"] == identity(terminal_raw),
             "entire actually retained terminal native report")
    else:
        need(result["observed_failure"]["complete_native_report"] is None
             and result["observed_failure"]["actual_native_report"] is None,
             "no invented terminal report or failed poststate")
    selected_original = parse_json(raw("selected-original-member-manifest.json"))
    need(type(selected_original) is list and len(selected_original) == readback["selected_members"]
         and len({row["path"] for row in selected_original}) == len(selected_original)
         and all(row == original_members[row["path"]] for row in selected_original),
         "every original selected member record remains byte-custody consistent")
    original_selected_files = {}
    for row in selected_original:
        if row["kind"] == "file":
            path = prefix + row["path"]
            need(path in members and members[path]["kind"] == "file"
                 and dict(bytes=members[path]["size"], sha256=members[path]["sha256"]) ==
                     dict(bytes=row["size"], sha256=row["sha256"]),
                 "every prior selected original file is still whole inside the recovery artifact")
            original_selected_files[row["path"]] = dict(bytes=row["size"], sha256=row["sha256"])
    need(len(original_selected_files) == readback["selected_regular_files"],
         "all selected original regular files without omission")
    record_path = base + "/complete-diagnostic-records.jsonl"
    need(record_path in members and members[record_path]["kind"] == "file"
         and result["complete_diagnostic_records"] ==
             dict(bytes=members[record_path]["size"], sha256=members[record_path]["sha256"]),
         "the entire original diagnostic record stream is retained unchanged, including Owner records")
    for name in ("run", "jobs", "artifact"):
        saved = parse_json(raw("official-original-" + name + ".json"))
        if name == "run":
            need(saved["id"] == original["run_id"] and saved["head_sha"] == original["run_head"]
                 and saved["status"] == "completed" and saved["conclusion"] == "failure",
                 "the saved original run is still a failure")
        elif name == "jobs":
            need(saved["total_count"] == len(saved["jobs"]) == 1
                 and saved["jobs"][0]["id"] == original["job_id"]
                 and saved["jobs"][0]["conclusion"] == "failure",
                 "the complete saved original job list retains the failure")
        else:
            need(saved["id"] == original["artifact_id"]
                 and saved["size_in_bytes"] == original["zip"]["bytes"]
                 and saved["digest"] == "sha256:" + original["zip"]["sha256"]
                 and saved["workflow_run"]["id"] == original["run_id"]
                 and saved["workflow_run"]["head_sha"] == original["run_head"],
                 "the full saved original artifact metadata remains bound")
    session_presence = []
    for session in session_names:
        for suffix in contract["session_presence_paths"]:
            path = session + "/" + suffix
            session_presence.append(dict(path=path, present_in_complete_original_manifest=path in original_members,
                original_member=original_members.get(path), retained_recovery_path=prefix + path
                if prefix + path in members else None))
    proof = dict(schema="heptatorch.typed3104-positive64-recovery-export.original-custody.v1",
        complete_recovery_result=identity(result_raw), complete_original_archive_proof=identity(raw("complete-archive-readback.json")),
        complete_original_manifest=identity(original_manifest_raw), complete_original_manifest_members=len(original_members),
        complete_original_selected_files=len(original_selected_files),
        original_terminal_report_presence=expected_presence, actual_session_presence=session_presence,
        actual_selected_session_roots=session_names,
        original_diagnostic_record_stream=result["complete_diagnostic_records"],
        original_complete_failure_log=identity(raw("original-official-job.log")),
        original_failure_reclassified=False, recovery_reexecuted=False, archived_source_executed=False)
    write_json(output / "complete-original-custody-readback.json", proof)
    return proof, result


def original_sources_and_failure(contract, output, result):
    base = contract["recovery_evidence_prefix"]
    def raw(name):
        return materialized(output, base + "/" + name).read_bytes()
    original = contract["original_failure_contract"]
    previous, current, ledger_raw = raw("original-diagnostic-source.py"), raw("reader-source.py"), raw("source-edits.json")
    need(identity(previous) == original["base_reader"]["identity"]
         and identity(current) == original["reader"] and identity(ledger_raw) == original["source_edits"],
         "the complete original recovery source chain is retained exactly")
    ledger, value = parse_json(ledger_raw), previous
    for edit in ledger["edits"]:
        before, after = edit["before"].encode(), edit["after"].encode()
        need(value.count(before) == edit["count"], "all original recovery whole-source forward anchors")
        value = value.replace(before, after)
    need(value == current, "every original successful recovery source byte")
    for edit in reversed(ledger["edits"]):
        before, after = edit["before"].encode(), edit["after"].encode()
        need(value.count(after) == edit["count"], "all original recovery whole-source inverse anchors")
        value = value.replace(after, before)
    need(value == previous and result["source_proof"] == dict(
        original=identity(previous), current=identity(current), source_edits=identity(ledger_raw),
        complete_forward_and_inverse=True, archived_source_executed=False),
        "the entire original source proof joins its complete retained files without executing them")
    old_log = raw("original-official-job.log")
    need(identity(old_log) == original["official_log"]["identity"]
         and original["original_exception"] in old_log.decode("utf-8")
         and result["historical_failure"] == dict(official_log=identity(old_log),
             original_exception=original["original_exception"], original_run=original["run_id"],
             original_job=original["job_id"], original_conclusion="failure"),
         "the complete fixed original failure log and literal historical failure remain unchanged")
    return dict(original=identity(previous), current=identity(current), source_edits=identity(ledger_raw),
        complete_forward_and_inverse=True, official_original_failure_log=identity(old_log),
        archived_source_executed=False, original_failure_reclassified=False)


def official_metadata(contract, token, output):
    run = api_json(contract, "/actions/runs/" + str(contract["run_id"]), token,
                   output / "official-recovery-run.json")
    jobs = api_json(contract, "/actions/runs/" + str(contract["run_id"]) + "/jobs?per_page=100", token,
                    output / "official-recovery-jobs.json")
    artifacts = api_json(contract, "/actions/runs/" + str(contract["run_id"]) + "/artifacts?per_page=100", token,
                         output / "official-recovery-artifacts.json")
    artifact = api_json(contract, "/actions/artifacts/" + str(contract["artifact_id"]), token,
                        output / "official-recovery-artifact.json")
    need(run["id"] == contract["run_id"] and run["head_sha"] == contract["run_head"]
         and run["path"] == contract["workflow_path"] and run["status"] == "completed"
         and run["conclusion"] == "success", "the exact completed successful recovery is never rerun")
    need(jobs["total_count"] == len(jobs["jobs"]) == 1
         and jobs["jobs"][0]["id"] == contract["job_id"]
         and jobs["jobs"][0]["run_id"] == contract["run_id"]
         and jobs["jobs"][0]["status"] == "completed" and jobs["jobs"][0]["conclusion"] == "success",
         "the entire official successful recovery job list")
    need(artifacts["total_count"] == len(artifacts["artifacts"]) == 1
         and artifacts["artifacts"][0] == artifact
         and artifact["id"] == contract["artifact_id"] and not artifact["expired"]
         and artifact["size_in_bytes"] == contract["zip"]["bytes"]
         and artifact["digest"] == "sha256:" + contract["zip"]["sha256"]
         and artifact["workflow_run"]["id"] == contract["run_id"]
         and artifact["workflow_run"]["head_sha"] == contract["run_head"],
         "the complete official artifact list and exact successful-recovery ZIP")
    return {name: file_identity(output / ("official-recovery-" + name + ".json"))
            for name in ("run", "jobs", "artifacts", "artifact")}


def source_proof(contract, output):
    root = Path(__file__).resolve().parents[2]
    actual = {}
    for path, expected in contract["source_pins"].items():
        normalized(path)
        raw = (root / path).read_bytes()
        need(identity(raw) == expected, "entire current export or frozen supporting source: " + path)
        destination = output / "source-snapshot" / Path(path)
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_bytes(raw)
        actual[path] = identity(raw)
    own = Path(__file__).read_bytes()
    need(identity(own) == contract["source_pins"][contract["export_path"]],
         "this exact current exporter is source-bound")
    ledger = parse_json((root / contract["source_edits_path"]).read_bytes())
    original = (root / contract["parent_source_path"]).read_bytes()
    need(ledger["schema"] == "heptatorch.typed3104-positive64-recovery-export.source-edits.v1"
         and ledger["original"] == identity(original) and ledger["derived"] == identity(own)
         and len(ledger["edits"]) == 1, "complete declared parent-to-export source inverse")
    edit = ledger["edits"][0]
    need(edit["count"] == 1 and edit["before"].encode() == original
         and edit["after"].encode() == own and original.count(edit["before"].encode()) == 1
         and own.count(edit["after"].encode()) == 1
         and original.replace(edit["before"].encode(), edit["after"].encode()) == own
         and own.replace(edit["after"].encode(), edit["before"].encode()) == original,
         "whole forward and inverse images match every source byte")
    for name, body in ledger["complete_unchanged_helpers"].items():
        raw = body.encode()
        need(original.count(raw) == own.count(raw) == 1,
             "one complete unchanged transport helper: " + name)
    workflow_raw = (root / contract["export_workflow_path"]).read_bytes()
    workflow = parse_json(workflow_raw)
    need(workflow["permissions"] == {"contents": "read", "actions": "read"},
         "the export workflow has read-only repository and Actions permissions")
    literal = re.findall(r"^([0-9a-f]{64})  ([^\r\n]+)$", workflow["jobs"]["export"]["steps"][1]["run"],
                         re.MULTILINE)
    expected_pins = {path: fact["sha256"] for path, fact in contract["source_pins"].items()}
    expected_pins[contract["contract_path"]] = hashlib.sha256(
        (root / contract["contract_path"]).read_bytes()).hexdigest()
    need(len(literal) == len(expected_pins)
         and {path: digest for digest, path in literal} == expected_pins,
         "all complete literal source, ledger, contract and fixed API pins in the executed admission step")
    destination = output / "source-snapshot" / Path(contract["export_workflow_path"])
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_bytes(workflow_raw)
    (output / "export-source-contract.json").write_bytes((root / contract["contract_path"]).read_bytes())
    return dict(complete_sources=actual, complete_export_workflow=identity(workflow_raw),
        complete_source_inverse=True, complete_unchanged_transport_helpers=len(ledger["complete_unchanged_helpers"]),
        archived_source_executed=False, native_or_Torch_executed=False)


def log_plan(contract, members, selected, sessions, process_prefix):
    base, original = contract["recovery_evidence_prefix"], contract["original_failure_contract"]
    prefix = base + "/original-members/"
    groups = {name: [] for name in ("overview", "process", "previous", "latest")}
    overview_names = ["recovery-result.json", "complete-archive-readback.json",
        "expected-original-file-presence.json", "original-native-member-readback.json",
        "original-ZIP-central-directory.json", "official-original-run.json",
        "official-original-jobs.json", "official-original-artifact.json"]
    groups["overview"] = [base + "/" + name for name in overview_names]
    for path in selected:
        if path.startswith(process_prefix + "/") or path in {
                prefix + name for name in original["complete_logged_reports"]}:
            groups["process"].append(path)
    for channel, session in zip(("previous", "latest"), sessions):
        groups[channel] = [path for path in selected if path.startswith(session + "/")
            and "/owner-cas/" not in path and path.endswith(
                (".json", ".jsonl", ".stdout", ".stderr", ".log", ".txt", ".frames.bin", ".maps", ".limits"))]
    flattened = [path for paths in groups.values() for path in paths]
    need(len(flattened) == len(set(flattened)) and set(flattened) <= set(selected),
         "every console payload appears in one exact channel and retains its complete file")
    need(prefix + original["complete_prefixes"][1] + "/runner.json" in groups["process"]
         and prefix + original["complete_prefixes"][1] + "/runner.stdout" in groups["process"]
         and prefix + original["complete_prefixes"][1] + "/runner.stderr" in groups["process"],
         "the entire actual original supervisor receipt and both complete output streams")
    return groups


def console_file(path, raw):
    """Emit every byte of one chosen file; Owner payloads are never a console selection."""
    whole = identity(raw)
    if path.endswith((".jsonl", ".frames.bin")):
        compressed = zlib.compress(raw, 9)
        encoded = base64.b64encode(compressed).decode("ascii")
        width = 16384
        count = max(1, (len(encoded) + width - 1) // width)
        for index in range(count):
            text = encoded[index * width:(index + 1) * width]
            yield dict(status="COMPLETE_SAVED_DIAGNOSTIC_FILE_CHUNK", original_member=path,
                complete_identity=whole, encoding="base64-zlib", compressed_identity=identity(compressed),
                chunk_index=index, chunk_count=count, encoded_offset=index * width, encoded=text)
    else:
        text = raw.decode("utf-8")
        width, offset = 8192, 0
        count = max(1, (len(text) + width - 1) // width)
        for index in range(count):
            piece = text[index * width:(index + 1) * width]
            value = piece.encode("utf-8")
            yield dict(status="COMPLETE_SAVED_DIAGNOSTIC_FILE_CHUNK", original_member=path,
                complete_identity=whole, encoding="utf-8", chunk_index=index, chunk_count=count,
                byte_offset=offset, chunk_identity=identity(value), raw_text=piece)
            offset += len(value)
        need(offset == len(raw), "all complete text bytes, including empty stdout or stderr")


def emit_channel(contract, output, channel, groups, export_result):
    paths = groups[channel]
    index = []
    record_count, encoded_bytes = 0, 0
    log_path = output / ("console-" + channel + ".jsonl")
    with log_path.open("xb") as stream:
        def emit(row):
            nonlocal record_count, encoded_bytes
            raw = (json.dumps(row, sort_keys=True, separators=(",", ":"), allow_nan=False) + "\n").encode("ascii")
            stream.write(raw)
            print(raw.decode("ascii").rstrip("\n"), flush=True)
            record_count += 1
            encoded_bytes += len(raw)
        emit(dict(status="BEGIN_COMPLETE_SAVED_RECOVERY_EXPORT_CHANNEL", channel=channel,
            recovery_run=contract["run_id"], recovery_job=contract["job_id"],
            original_run=contract["original_failure_contract"]["run_id"], original_conclusion="failure",
            complete_payload_files=len(paths), original_recovery_reexecuted=False))
        for path in paths:
            raw = materialized(output, path).read_bytes()
            index.append(dict(original_member=path, complete_identity=identity(raw)))
            for row in console_file(path, raw):
                emit(row)
        if channel == "overview":
            for name in ("complete-original-custody-readback.json", "complete-recovery-archive-readback.json"):
                for row in console_file("export/" + name, (output / name).read_bytes()):
                    emit(row)
        emit(dict(status="END_COMPLETE_SAVED_RECOVERY_EXPORT_CHANNEL", channel=channel,
            complete_files=index, original_failure_reclassified=False,
            recovery_reexecuted=False, archived_source_executed=False, native_or_Torch_executed=False,
            qualification="saved-byte-diagnostic-export-only"))
    return dict(channel=channel, complete_files=index, records=record_count, console_bytes=encoded_bytes,
                complete_jsonl=file_identity(log_path))


class DirectoryBundle:
    """Read an already generated archive_evidence bundle without importing its contents."""
    def __init__(self, directory):
        self.directory = directory

    def open(self, name, mode):
        need(name == "native-evidence.tar" and mode == "r", "only the complete transport TAR is opened")
        return (self.directory / name).open("rb")


def verify_export_archive(directory, output, contract):
    need(not output.exists(), "fresh complete transport readback receipt")
    names = {path.name for path in directory.iterdir()}
    need(names == {"native-evidence.tar", "manifest.json", "SHA256SUMS"},
         "the complete exporter transport bundle has exactly three files")
    manifest_raw = (directory / "manifest.json").read_bytes()
    sums = (directory / "SHA256SUMS").read_bytes()
    manifest = parse_json(manifest_raw)
    members = member_table(manifest, ["diagnostic", "workspace"])
    need(sums == (manifest["archive"]["sha256"] + "  native-evidence.tar\n"
                  + hashlib.sha256(manifest_raw).hexdigest() + "  manifest.json\n").encode("ascii"),
         "both exact exporter transport checksums")
    retained_zip = "diagnostic/recovery.zip"
    need(retained_zip in members and members[retained_zip]["kind"] == "file"
         and dict(bytes=members[retained_zip]["size"], sha256=members[retained_zip]["sha256"]) == contract["zip"],
         "the complete fixed original recovery ZIP is retained in the exported transport")
    for path, expected in contract["source_pins"].items():
        name = "workspace/" + path
        need(name in members and members[name]["kind"] == "file"
             and dict(bytes=members[name]["size"], sha256=members[name]["sha256"]) == expected,
             "every source and frozen metadata input retained in the transport: " + path)
    whole = parse_tar(DirectoryBundle(directory), manifest, members)
    proof = dict(schema="heptatorch.typed3104-positive64-recovery-export.transport-readback.v1",
        status="PASS_COMPLETE_SAVED_RECOVERY_EXPORT_TRANSPORT_READBACK", qualification="transport-only",
        complete_archive=whole, complete_manifest=identity(manifest_raw), complete_checksums=identity(sums),
        complete_members=len(members), original_complete_recovery_ZIP=contract["zip"],
        all_declared_members_payloads_modes_links_and_EOF_verified=True,
        original_failure_reclassified=False, original_recovery_reexecuted=False,
        archived_source_executed=False, native_or_Torch_executed=False, runtime_qualified=False)
    output.parent.mkdir(parents=True, exist_ok=True)
    write_json(output, proof)
    print(json.dumps(proof, sort_keys=True, separators=(",", ":")), flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path)
    parser.add_argument("--zip", type=Path)
    parser.add_argument("--channel", choices=("overview", "process", "previous", "latest"))
    parser.add_argument("--verify-archive", type=Path)
    parser.add_argument("--readback-output", type=Path)
    args = parser.parse_args()
    contract_raw = Path(__file__).with_name("source-contract.json").read_bytes()
    contract = parse_json(contract_raw)
    need(contract["schema"] == "heptatorch.typed3104-positive64-recovery-export.contract.v1"
         and contract["required_recovery_conclusion"] == "success"
         and contract["original_failure_contract"]["required_original_conclusion"] == "failure",
         "separate successful recovery and original failed numerical run scopes")
    if args.verify_archive is not None:
        need(args.readback_output is not None and args.output is None and args.zip is None
             and args.channel is None, "only complete transport readback arguments")
        verify_export_archive(args.verify_archive.resolve(strict=True), args.readback_output.absolute(), contract)
        return
    need(args.output is not None and args.zip is not None and args.channel is not None
         and args.readback_output is None, "all exact saved-artifact export arguments")
    output, zip_path = args.output.absolute(), args.zip.absolute()
    need(not output.exists() and not zip_path.exists(), "fresh saved-artifact export destinations")
    output.mkdir(parents=True)
    zip_path.parent.mkdir(parents=True, exist_ok=True)
    source = source_proof(contract, output)
    token = os.environ.pop("GITHUB_TOKEN")
    metadata = official_metadata(contract, token, output)
    zip_proof = download(contract, token, zip_path)
    del token
    archive, members, selected, sessions, process_prefix = complete_archive(zip_path, contract, output)
    custody, recovery_result = complete_original_custody(contract, output, members, selected, sessions)
    prior_sources = original_sources_and_failure(contract, output, recovery_result)
    groups = log_plan(contract, members, selected, sessions, process_prefix)
    write_json(output / "complete-console-file-plan.json",
               {name: [dict(path=path, identity=dict(bytes=members[path]["size"], sha256=members[path]["sha256"]))
                       for path in paths] for name, paths in groups.items()})
    result = dict(schema="heptatorch.typed3104-positive64-recovery-export.result.v1",
        status="PASS_COMPLETE_SAVED_RECOVERY_ARTIFACT_DIAGNOSTIC_EXPORT",
        qualification="saved-byte-diagnostic-export-only", channel=args.channel,
        recovery_run=contract["run_id"], recovery_job=contract["job_id"], recovery_head=contract["run_head"],
        recovery_artifact=contract["artifact_id"], complete_recovery_ZIP=zip_proof,
        complete_recovery_archive=archive, complete_original_custody=custody,
        complete_original_source_and_failure_proof=prior_sources, source_proof=source,
        complete_official_recovery_metadata=metadata,
        complete_console_file_plan=file_identity(output / "complete-console-file-plan.json"),
        original_failure_reclassified=False, successful_recovery_reexecuted=False,
        all_original_recovery_bytes_retained_in_ZIP=True, archived_source_executed=False,
        native_or_Torch_executed=False, missing_poststate_inferred=False,
        typed3104_qualified=False, public_acceptance_promoted=False)
    write_json(output / "export-result.json", result)
    console = emit_channel(contract, output, args.channel, groups, result)
    write_json(output / "console-readback.json", console)
    print(json.dumps(dict(status=result["status"], channel=args.channel,
        complete_export_result=file_identity(output / "export-result.json"), console=console,
        complete_recovery_ZIP=zip_proof, complete_TAR_members=archive["complete_TAR_members"],
        original_failure_reclassified=False, qualification=result["qualification"]),
        sort_keys=True, separators=(",", ":")), flush=True)


if __name__ == "__main__":
    main()
