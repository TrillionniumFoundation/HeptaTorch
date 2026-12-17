"""Read all official ZIP/PAX bytes and restore only their exact original workdir."""
import gzip
import hashlib
import importlib.util
import io
import json
import os
from pathlib import Path
import shutil
import stat
import tarfile
import time
import urllib.error
import urllib.parse
import urllib.request
import zipfile

HERE = Path(__file__).resolve().parent
_spec = importlib.util.spec_from_file_location("common2711_readback_transport_common", HERE / "common.py")
C = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(C)
need, sha, identity, save, CHUNK = C.need, C.sha, C.identity, C.save, C.CHUNK
API = "https://api.github.com/repos/TrillionniumFoundation/HeptaTorch"
META_NAMES = ("original.manifest.jsonl.gz", "original.verification.json", "split-manifest.json")


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, request, fp, code, message, headers, newurl):
        return None


def api_open(endpoint):
    need(endpoint.startswith("/actions/") and "?" not in endpoint,
         "one fixed read-only GitHub Actions endpoint")
    token = os.environ.get("GITHUB_TOKEN")
    need(token and "\n" not in token and "\r" not in token, "read-only Actions token from environment")
    request = urllib.request.Request(API + endpoint, headers={
        "Authorization": "Bearer " + token, "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28", "User-Agent": "HeptaTorch-original-evidence-readback"})
    try:
        return urllib.request.build_opener(NoRedirect).open(request, timeout=60)
    except urllib.error.HTTPError as error:
        if error.code == 302:
            return error
        raise ValueError("fixed GitHub API HTTP status " + str(error.code)) from None
    except (OSError, urllib.error.URLError):
        raise ValueError("fixed GitHub API request failed; no credential or redirect URL recorded") from None


def get_json(endpoint, destination):
    with api_open(endpoint) as response:
        need(response.status == 200, "complete official JSON response")
        raw = response.read(4 * CHUNK + 1)
        need(len(raw) <= 4 * CHUNK and response.read(1) == b"", "bounded official JSON EOF")
    value = json.loads(raw)
    destination.write_bytes(raw)
    return value


def download_binary(endpoint, destination, expected=None):
    """A GitHub credential is used only at api.github.com, never on its redirect."""
    response = api_open(endpoint)
    if response.status == 302:
        location = response.headers.get("Location", "")
        parsed = urllib.parse.urlsplit(location)
        need(parsed.scheme == "https" and parsed.hostname and not parsed.username
             and not parsed.password and "\n" not in location and "\r" not in location,
             "one valid HTTPS redirect provided by the authenticated official API")
        response.close()
        try:
            response = urllib.request.urlopen(urllib.request.Request(location, headers={
                "User-Agent": "HeptaTorch-original-evidence-readback"}), timeout=60)
        except (OSError, urllib.error.URLError):
            raise ValueError("official artifact redirect fetch failed; URL and token are not recorded") from None
        del location
    limit = expected["size_in_bytes"] if expected else 16 * CHUNK
    started, count, digest = time.monotonic(), 0, hashlib.sha256()
    partial = destination.with_name(destination.name + ".partial")
    need(not destination.exists() and not partial.exists(), "fresh exact original provider target")
    try:
        with response, partial.open("xb") as target:
            need(response.status == 200, "successful original artifact or log response")
            if expected and response.headers.get("Content-Length") is not None:
                need(int(response.headers["Content-Length"]) == limit, "complete original provider Content-Length")
            while True:
                need(time.monotonic() - started < 600, "bounded complete artifact download")
                try:
                    raw = response.read(min(CHUNK, limit - count + 1))
                except (OSError, urllib.error.URLError):
                    raise ValueError("official response stream failed; partial bytes preserved without URL") from None
                if not raw:
                    break
                count += len(raw)
                need(count <= limit, "response cannot exceed exact artifact or bounded log bytes")
                target.write(raw)
                digest.update(raw)
            target.flush()
            os.fsync(target.fileno())
        if expected:
            need(count == limit and digest.hexdigest() == expected["digest"].removeprefix("sha256:"),
                 "complete official provider ZIP bytes and digest")
        need(identity(partial) == dict(bytes=count, sha256=digest.hexdigest()),
             "complete saved provider bytes rehashed from disk")
        os.replace(partial, destination)
        return dict(file=identity(destination), complete_response_EOF=True,
                    API_endpoint=endpoint, redirect_URL_recorded=False,
                    token_used_only_on_api_github_com=True)
    except BaseException:
        # Never remove a partial original response after a failed attempt.
        raise


def check_official_run(run, job, lock):
    need(run["id"] == lock["run_id"] and run["head_sha"] == lock["head_sha"]
         and run["run_attempt"] == 1 and run["status"] == "completed"
         and run["conclusion"] == "success", "complete fixed successful original run")
    need(job["id"] == lock["job_id"] and job["run_id"] == lock["run_id"]
         and job["head_sha"] == lock["head_sha"] and job["status"] == "completed"
         and job["conclusion"] == "success", "exact original complete job")
    steps = {row["name"]: row for row in job["steps"]}
    need(len(steps) == len(job["steps"])
         and all(row["conclusion"] in ("success", "skipped") for row in steps.values()),
         "every original official job step recorded without omission")
    for number in range(1, 17):
        name = "Preserve complete original evidence part %02d" % number
        need(steps[name]["conclusion"] == ("success" if number <= 6 else "skipped"),
             "all six actual uploads and ten unused transport parts")
    need(steps["Preserve full original inventory and transport receipts"]["conclusion"] == "success"
         and steps["Preserve an unsplit archive if split transport failed"]["conclusion"] == "skipped",
         "official complete receipt and unused fallback")


def download(root):
    lock = C.lock()
    output, records = root / "proof/download", []
    output.mkdir(parents=True, exist_ok=False)
    directory = root / "downloads"
    directory.mkdir()
    run = get_json("/actions/runs/" + str(lock["run_id"]), output / "official-run.json")
    job = get_json("/actions/jobs/" + str(lock["job_id"]), output / "official-job.json")
    check_official_run(run, job, lock)
    log = download_binary("/actions/jobs/" + str(lock["job_id"]) + "/logs",
                          output / "official-job.log")
    for fixed in lock["artifacts"]:
        actual = get_json("/actions/artifacts/" + str(fixed["id"]),
                          output / ("artifact-" + str(fixed["id"]) + ".json"))
        need(all(actual[key] == fixed[key] for key in ("id", "name", "size_in_bytes", "digest")),
             "every fixed complete official artifact identity")
        need(actual["expired"] is False and actual["workflow_run"]["id"] == lock["run_id"]
             and actual["workflow_run"]["head_sha"] == lock["head_sha"],
             "original artifact from the exact original run and head")
        target = directory / fixed["filename"]
        result = download_binary("/actions/artifacts/" + str(fixed["id"]) + "/zip", target, fixed)
        records.append(dict(artifact=fixed, path=str(target), **result))
    report = dict(status="PASS_ALL_SEVEN_ORIGINAL_OFFICIAL_ZIPS_AND_COMPLETE_JOB_LOG_DOWNLOADED",
                  run_id=lock["run_id"], job_id=lock["job_id"], head_sha=lock["head_sha"],
                  records=records, job_log=log, source=C.source_census(),
                  native_executed=False, Torch_executed=False)
    save(output / "report.json", report)
    return report


def fixed_inputs(root):
    lock = C.lock()
    helper, derived, proof = C.whole_preserve()
    receipt = root / "downloads" / lock["artifacts"][-1]["filename"]
    fixed = lock["artifacts"][-1]
    need(identity(receipt) == dict(bytes=fixed["size_in_bytes"],
                                  sha256=fixed["digest"].removeprefix("sha256:")),
         "entire exact original receipt ZIP")
    names = lock["receipt_members"]
    with zipfile.ZipFile(receipt) as archive:
        infos = archive.infolist()
        need(len(infos) == len({item.filename for item in infos}) == len(names) == 4
             and {item.filename for item in infos} == set(names), "exact four original receipt members")
        blobs = {}
        for item in infos:
            C.safe_relative(item.filename)
            need(not item.is_dir() and not (item.flag_bits & 1)
                 and item.external_attr >> 16 == 0o100644, "complete original ordinary receipt ZIP mode")
            raw = archive.read(item)
            need(dict(bytes=len(raw), sha256=sha(raw)) == names[item.filename],
                 "entire original receipt member bytes, CRC and SHA")
            blobs[item.filename] = raw
        need(archive.testzip() is None, "all original receipt member CRC and EOF")
    index_name, verify_name, split_name, report_name = lock["receipt_order"]
    raw_index, raw_verify, raw_split, raw_report = (blobs[name] for name in lock["receipt_order"])
    rows = helper["manifest_rows"](raw_index)
    verify, split, split_report = (json.loads(x) for x in (raw_verify, raw_split, raw_report))
    need(len(rows) == verify["entries"] == lock["entries"]
         and sum(row["type"] == "file" for row in rows.values()) == verify["files"] == lock["files"]
         and sum(row.get("bytes", 0) for row in rows.values()) == verify["original_bytes"] == lock["original_bytes"],
         "entire original PAX member/file/byte census")
    need(verify["status"] == "PASS_COMPLETE_EVIDENCE_TAR_READBACK"
         and verify["full_gzip_crc_read"] is True and verify["original_inputs_unchanged"] is True
         and verify["all_original_paths_bytes_modes_and_links_retained"] is True
         and verify["exclusions"] == ["HeptaTorch"], "complete original packager proof and explicit checkout exclusion")
    need(split["part_count"] == len(split["parts"]) == 6 and split["maximum_part_count"] == 16
         and split_report["status"] == "PASS_COMPLETE_EVIDENCE_SPLIT_AND_REASSEMBLY",
         "all actual six original parts under the unchanged sixteen-part ceiling")
    need(split["complete_reassembly"]["bytes"] == lock["archive"]["bytes"]
         and split["complete_reassembly"]["sha256"] == lock["archive"]["sha256"]
         and split["complete_reassembly"]["complete_ordered_stream_rehashed"] is True
         and split["complete_reassembly"]["every_part_completely_rehashed"] is True,
         "original whole archive reassembly")
    for key, raw in (("manifest", raw_index), ("verification", raw_verify)):
        need({name: split["source_files"][key][name] for name in ("bytes", "sha256")}
             == dict(bytes=len(raw), sha256=sha(raw)), "complete original repeated split metadata")
    expected, paths, offset = [], [], 0
    for number, (part, raw_pin, artifact) in enumerate(zip(split["parts"], lock["raw_parts"], lock["artifacts"][:-1]), 1):
        need(part["index"] == number and part["offset"] == offset
             and all(part[key] == raw_pin[key] for key in ("filename", "bytes", "sha256")),
             "exact raw part order, offset, size and complete digest")
        offset += part["bytes"]
        expected.append(dict(index=number, raw=part, official=artifact))
        paths.append(root / "downloads" / artifact["filename"])
    need(offset == lock["archive"]["bytes"], "every original compressed byte counted exactly once")
    return dict(lock=lock, helper=helper, derived=derived, inverse=proof,
                rows=rows, verify=verify, split=split, paths=paths, expected=expected,
                metadata=dict(zip(META_NAMES, (raw_index, raw_verify, raw_split))))


def read_all(root):
    inputs = fixed_inputs(root)
    output = root / "proof/transport"
    report = inputs["helper"]["read_all"](
        inputs["paths"], inputs["expected"], inputs["metadata"], inputs["rows"],
        inputs["lock"]["archive"], output, enforce_resource=False,
        input_pins=[inputs["helper"]["identity"](HERE / "original_preserve.py")])
    save(root / "proof/transport-capacity-inverse.json", inputs["inverse"])
    (root / "proof/transport-derived.py").write_bytes(inputs["derived"])
    need(report["entries"] == inputs["lock"]["entries"]
         and report["files"] == inputs["lock"]["files"]
         and report["original_bytes"] == inputs["lock"]["original_bytes"],
         "whole original helper completed the complete fixed PAX population")
    return report


def ensure_parents(root, target):
    need(target.is_relative_to(root) and target != root, "one literal destination beneath the exact restored root")
    current = root
    for part in target.relative_to(root).parts[:-1]:
        current = current / part
        if current.exists() or current.is_symlink():
            need(current.is_dir() and not current.is_symlink(), "never follow an archive link during extraction")
        else:
            current.mkdir(mode=0o700)


def extract_members(inputs, destination, index_path):
    """Second independent complete stream; no tarfile extraction or link traversal."""
    need(not destination.exists() and not destination.is_symlink(), "fresh literal original hosted root")
    destination.mkdir(mode=0o700)
    original, seen, directories = inputs["rows"], set(), []
    stream = inputs["helper"]["ConcatenatedParts"](inputs["paths"], inputs["expected"], inputs["metadata"])
    file_count = logical_bytes = 0
    with index_path.open("xb") as index:
        with io.BufferedReader(stream, buffer_size=CHUNK) as concatenation:
            with gzip.GzipFile(fileobj=concatenation, mode="rb") as inflated:
                with tarfile.open(fileobj=inflated, mode="r|", bufsize=10240) as archive:
                    for member in archive:
                        name = member.name
                        need(name in original and name not in seen, "one exact original PAX member on the second complete pass")
                        if name == ".":
                            need(member.isdir() and original[name] == dict(type="directory", mode=member.mode),
                                 "the explicit original PAX root is a directory only")
                            directories.append((destination, member.mode))
                            seen.add(name)
                            index.write((json.dumps(dict(path=name, **original[name]), sort_keys=True) + "\n").encode())
                            continue
                        rel = C.safe_relative(name)
                        target = destination.joinpath(*rel.parts)
                        ensure_parents(destination, target)
                        row = dict(mode=member.mode)
                        if member.isfile():
                            need(not target.exists() and not target.is_symlink(), "fresh complete original ordinary file")
                            source = archive.extractfile(member)
                            need(source is not None, "complete original PAX member stream")
                            count, digest = 0, hashlib.sha256()
                            with source, target.open("xb") as saved:
                                while True:
                                    block = source.read(CHUNK)
                                    if not block:
                                        break
                                    saved.write(block)
                                    count += len(block)
                                    digest.update(block)
                            need(count == member.size, "complete original physical file size")
                            target.chmod(member.mode)
                            row.update(type="file", bytes=count, sha256=digest.hexdigest())
                            logical_bytes += count
                            file_count += 1
                        elif member.isdir():
                            need(not target.is_symlink() and (not target.exists() or target.is_dir()),
                                 "ordinary original directory, never a preexisting file or symlink")
                            target.mkdir(mode=0o700, exist_ok=True)
                            directories.append((target, member.mode))
                            row.update(type="directory")
                        elif member.issym():
                            need(not target.exists() and not target.is_symlink(), "fresh literal original symlink")
                            os.symlink(member.linkname, target)
                            row.update(type="symlink", target=member.linkname)
                        else:
                            raise ValueError("original PAX hardlink/device/special member is not admitted")
                        need(row == original[name], "entire original PAX path/mode/bytes/hash/literal-link record")
                        seen.add(name)
                        index.write((json.dumps(dict(path=name, **row), sort_keys=True) + "\n").encode())
                while inflated.read(CHUNK):
                    pass
            need(concatenation.read(1) == b"", "every raw part and complete gzip CRC/EOF after extraction")
        index.flush()
        os.fsync(index.fileno())
    need(seen == set(original) and stream.eof and len(stream.verified) == len(inputs["paths"])
         and stream.archive_bytes == inputs["lock"]["archive"]["bytes"]
         and stream.archive_digest.hexdigest() == inputs["lock"]["archive"]["sha256"],
         "complete original archive and all members restored exactly once")
    for target, mode in reversed(directories):
        target.chmod(mode)
    for name, row in original.items():
        target = destination if name == "." else destination.joinpath(*C.safe_relative(name).parts)
        observed = target.lstat()
        need(stat.S_IMODE(observed.st_mode) == row["mode"], "physical original restored permission bits")
        if row["type"] == "file":
            need(stat.S_ISREG(observed.st_mode) and identity(target)
                 == {key: row[key] for key in ("bytes", "sha256")}, "every physical restored byte re-read")
        elif row["type"] == "directory":
            need(stat.S_ISDIR(observed.st_mode), "physical original directory")
        else:
            need(stat.S_ISLNK(observed.st_mode) and os.readlink(target) == row["target"],
                 "unchanged physical literal original link")
    return dict(entries=len(seen), files=file_count, original_bytes=logical_bytes,
                archive=dict(bytes=stream.archive_bytes, sha256=stream.archive_digest.hexdigest()),
                raw_parts=stream.verified, every_physical_member_rehashed_after_write=True,
                original_paths_and_modes_retained=True, source_or_report_paths_rewritten=False)


def validate_restore_parent(root):
    need(root.parent == C.HOST.parent and root != C.HOST
         and root == root.absolute() and root.parent.resolve() == root.parent,
         "literal original hosted parent without any environment or path-remapping dependency")


def restore(root):
    validate_restore_parent(root)
    inputs = fixed_inputs(root)
    original_readback = json.loads((root / "proof/transport/report.json").read_bytes())
    need(original_readback["status"] == "PASS_COMPLETE_PROVIDER_ZIPS_ORDERED_PARTS_GZIP_AND_ALL_PAX_MEMBERS"
         and original_readback["entries"] == inputs["lock"]["entries"], "whole first transport readback precedes restoration")
    need(all(not (name == "HeptaTorch" or name.startswith("HeptaTorch/")) for name in inputs["rows"]),
         "original checkout exclusion; reconstruct solely from the three archived complete source copies")
    output = root / "proof/restoration"
    output.mkdir()
    report = extract_members(inputs, C.HOST, output / "complete-restored-members.jsonl")
    need(report["raw_parts"] == original_readback["parts"], "both complete independent raw-part/member passes agree")
    source = json.loads((C.HOST / "execution/plan.json").read_bytes())["source_inputs"]
    need(len(source) == 338, "all original initial executable source inputs")
    C.ORIGINAL_ROOT.mkdir()
    prefixes = ("initial-producers", "source-preflight/producer", "execution/coordinator-producers")
    for relative, expected in source.items():
        rel = C.safe_relative(relative)
        original = C.HOST / prefixes[-1] / relative
        for prefix in prefixes:
            need(identity(C.HOST / prefix / relative) == expected,
                 "each complete original source copy agrees before exact checkout restoration")
        target = C.ORIGINAL_ROOT.joinpath(*rel.parts)
        ensure_parents(C.ORIGINAL_ROOT, target)
        need(not target.exists(), "fresh exact original source checkout member")
        shutil.copy2(original, target)
        need(identity(target) == expected and stat.S_IMODE(target.stat().st_mode)
             == inputs["rows"][prefixes[-1] + "/" + relative]["mode"],
             "entire actual old source and mode restored without editing")
    observed = C.HOST / "execution/cold-observation/observed-execution-lock.json"
    need(identity(observed) == inputs["lock"]["observed_execution_lock"],
         "actual original observed native lock, never a guessed native identity")
    target = C.ORIGINAL_ROOT / "tests/rankn_clone_leaf_overlap_v1/execution-lock.json"
    need(not target.exists(), "sole generated source record absent from the fixed338 originals")
    shutil.copy2(observed, target)
    need(target.read_bytes() == observed.read_bytes(), "exact sole actual generated source restored")
    report.update(status="PASS_COMPLETE_ORIGINAL_WORKDIR_AND_338_SOURCES_RESTORED_WITHOUT_REWRITING",
                  literal_root=str(C.HOST), restored_fixed_sources=source,
                  generated_execution_lock=identity(target), original_generated_lock_bytes_unchanged=True,
                  transport_report=identity(root / "proof/transport/report.json"),
                  native_executed=False, Torch_executed=False)
    save(output / "report.json", report)
    return report
