#!/usr/bin/env python3
"""Read one exact failed typed3104 reference artifact; execute no retained producer, Torch or native image."""
import argparse
import collections
import decimal
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import sys
import tarfile
import traceback
import urllib.parse
import urllib.request
import zipfile
import zlib

REPO = "TrillionniumFoundation/HeptaTorch"
RUN = 49707258197
JOB = 153118817088
HEAD = "edb375c1e9ef5a347bf69790634f50bf54dc1743"
ARTIFACT = 16961606115
ZIP_BYTES = 839094233
ZIP_SHA = "aa8d09d69b3ebe636d2ec6917dbb2eeb16bf3ba89a2636918a50640ff5f1cb49"
TAR_SHA = "58ee381cf84955f06461855774f480833208864fe42a5290c657d4bd82e82198"
MEMBERS = 18827
API = "https://api.github.com/repos/" + REPO
EVIDENCE = "runner-temp/hia-typed-triangle-reference/evidence/"
PREFIX = EVIDENCE + "typed-reference/"
SELECTED = {
    PREFIX + "execution/runner.json": "runner.json",
    PREFIX + "execution/runner.stdout": "runner.stdout",
    PREFIX + "execution/runner.stderr": "runner.stderr",
    PREFIX + "report.json": "collection-report.json",
    PREFIX + "observed/report.json": "observed-report.json",
    PREFIX + "observed/cases.jsonl.gz": "cases.jsonl.gz",
    PREFIX + "observed/population.json": "population.json",
    EVIDENCE + "reference-source-check.json": "reference-source-check.json",
}
SOURCES = {
    "workspace/tests/typed_triangle60011_v2/reference.py": "1e37a39725aba067175bbe7bc20936b3faf37eaee037acb145b1f05cdced53f9",
    "workspace/tests/typed_triangle60011_v2/collect.py": "2a9f1e0d122bebaf354598894457ab1afceb745aa9b9e0017dfd43d22118eac2",
    "workspace/tests/typed_triangle60011_v2/reference_admission.py": "b5fa0c40d973926c880dc520c8f8f5c67d875a81031e96393f4957114eaef8de",
    "workspace/tests/typed_triangle60011_v2/cases.py": "85fc2beb1cd5210aeab412f9079d472498de5bf7e4b69f7692758153e8e9af3c",
    "workspace/tests/current_runtime_process.py": "36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523",
    "workspace/.github/workflows/hia-typed-triangle-reference.yml": "c711f426dfa0f9626fab17d93e82a0b20a6eb6f63946cec9d50f44627e9aadc1",
}


def need(value, reason):
    if not value:
        raise ValueError(reason)


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False)


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def identity(path):
    size, state = 0, hashlib.sha256()
    with path.open("rb") as stream:
        for raw in iter(lambda: stream.read(1 << 20), b""):
            state.update(raw)
            size += len(raw)
    return dict(bytes=size, sha256=state.hexdigest())


def dump(path, value):
    with path.open("x", encoding="utf-8") as stream:
        stream.write(canonical(value) + "\n")


class Redirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        need(urllib.parse.urlsplit(newurl).scheme == "https", "HTTPS artifact redirect")
        result = super().redirect_request(req, fp, code, msg, headers, newurl)
        if result is not None and urllib.parse.urlsplit(newurl).netloc != "api.github.com":
            result.remove_header("Authorization")
        return result


def download(path, target, maximum):
    request = urllib.request.Request(API + path, headers={
        "Authorization": "Bearer " + os.environ["GH_TOKEN"],
        "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28",
        "User-Agent": "HeptaTorch-fixed-typed3104-failure-reader",
    })
    count, state = 0, hashlib.sha256()
    with urllib.request.build_opener(Redirect()).open(request, timeout=120) as response:
        with target.open("xb") as stream:
            for raw in iter(lambda: response.read(1 << 20), b""):
                count += len(raw)
                need(count <= maximum, "bounded complete GitHub response")
                stream.write(raw)
                state.update(raw)
    return dict(bytes=count, sha256=state.hexdigest())


class DigestReader:
    def __init__(self, stream):
        self.stream, self.size, self.state = stream, 0, hashlib.sha256()

    def read(self, amount=-1):
        raw = self.stream.read(amount)
        self.size += len(raw)
        self.state.update(raw)
        return raw


def normalized(name):
    path = PurePosixPath(name)
    need(name and not path.is_absolute() and str(path) == name
         and all(part not in (".", "..") for part in path.parts)
         and "\0" not in name, "exact normalized original archive member")
    return name


def unpack(zip_path, output):
    selected = output / "selected"
    selected.mkdir()
    with zipfile.ZipFile(zip_path) as zipped:
        names = zipped.namelist()
        dump(output / "zip-index.json", [dict(path=info.filename, size=info.file_size,
             compressed=info.compress_size, crc=info.CRC) for info in zipped.infolist()])
        need(len(names) == len(set(names)) == 3
             and set(names) == {"manifest.json", "native-evidence.tar", "SHA256SUMS"},
             "entire original three-file evidence archive")
        manifest_raw = zipped.read("manifest.json")
        checksum_raw = zipped.read("SHA256SUMS")
        (output / "manifest.json").write_bytes(manifest_raw)
        (output / "SHA256SUMS").write_bytes(checksum_raw)
        manifest = json.loads(manifest_raw)
        need(manifest["schema"] == "heptatorch-evidence-archive-v1"
             and manifest["qualification"] == "transport-only"
             and manifest["missing_inputs"] == []
             and manifest["archive"]["path"] == "native-evidence.tar"
             and manifest["archive"]["sha256"] == TAR_SHA
             and len(manifest["members"]) == MEMBERS,
             "exact original transport-only manifest and whole tar anchor")
        expected_checksums = (TAR_SHA + "  native-evidence.tar\n"
                              + digest(manifest_raw) + "  manifest.json\n").encode("ascii")
        need(checksum_raw == expected_checksums, "complete original archive checksum bytes")
        records = manifest["members"]
        need(len({record["path"] for record in records}) == len(records),
             "every original manifest path is unique")
        dump(output / "member-index.json", [dict(path=row["path"], kind=row["kind"],
             mode=row["mode"], size=row.get("size")) for row in records])
        visited, facts, source_facts, retained = [], {}, {}, {}
        with zipped.open("native-evidence.tar") as source:
            reader = DigestReader(source)
            with tarfile.open(fileobj=reader, mode="r|") as archive:
                for index, member in enumerate(archive):
                    need(index < len(records), "no surplus original tar member")
                    record = records[index]
                    name = normalized(member.name)
                    need(name == record["path"] and name not in facts
                         and format(member.mode, "04o") == record["mode"]
                         and member.uid == record["uid"] and member.gid == record["gid"],
                         "complete manifest order, path, mode and ownership")
                    nanos = int(decimal.Decimal(member.pax_headers.get("mtime", str(member.mtime))) * 1000000000)
                    need(nanos == record["mtime_ns"], "complete original PAX timestamp")
                    fact = dict(kind=record["kind"], mode=record["mode"])
                    if member.isdir():
                        need(record["kind"] == "directory", "original directory kind")
                    elif member.issym():
                        need(record["kind"] == "symlink" and member.linkname == record["target"]
                             and digest(os.fsencode(member.linkname)) == record["target_sha256"],
                             "original symbolic link is recorded without following it")
                    elif member.islnk():
                        need(record["kind"] == "file" and member.linkname == record["hardlink_to"]
                             and member.linkname in facts, "original hardlink refers to an earlier whole file")
                        prior = facts[member.linkname]
                        need(prior["bytes"] == record["size"] and prior["sha256"] == record["sha256"],
                             "complete original hardlink payload identity")
                        fact.update(bytes=prior["bytes"], sha256=prior["sha256"])
                        need(name not in SELECTED and name not in SOURCES, "selected original files are direct regular payloads")
                    else:
                        need(member.isfile() and record["kind"] == "file" and "hardlink_to" not in record
                             and member.size == record["size"], "original regular file type and complete length")
                        payload = archive.extractfile(member)
                        need(payload is not None, "entire original member payload is readable")
                        count, state = 0, hashlib.sha256()
                        target = (selected / SELECTED[name]).open("xb") if name in SELECTED else None
                        try:
                            for raw in iter(lambda: payload.read(1 << 20), b""):
                                count += len(raw)
                                state.update(raw)
                                if target is not None:
                                    target.write(raw)
                        finally:
                            if target is not None:
                                target.close()
                            payload.close()
                        need(count == record["size"] and state.hexdigest() == record["sha256"],
                             "all complete archived file payload bytes and hashes match")
                        fact.update(bytes=count, sha256=state.hexdigest())
                        if name in SELECTED:
                            need(identity(selected / SELECTED[name]) == dict(bytes=count, sha256=state.hexdigest()),
                                 "retained selected bytes equal the original entire archive member")
                            retained[name] = dict(output="selected/" + SELECTED[name], **fact)
                        if name in SOURCES:
                            need(fact["sha256"] == SOURCES[name], "whole actual frozen producer source")
                            source_facts[name] = fact
                    facts[name] = fact
                    visited.append(name)
            for _ in iter(lambda: reader.read(1 << 20), b""):
                pass
        need(visited == [record["path"] for record in records]
             and reader.size == manifest["archive"]["size"]
             and reader.state.hexdigest() == TAR_SHA
             and set(source_facts) == set(SOURCES),
             "all18827 members, complete original tar bytes and all fixed producer files consumed")
    return dict(manifest=identity(output / "manifest.json"), tar=dict(bytes=reader.size, sha256=TAR_SHA),
                members=len(visited), selected=retained, source_files=source_facts,
                optional_selected_absent=sorted(set(SELECTED) - set(retained)),
                all_original_file_hashes_modes_links_and_timestamps_verified=True)


def observation_prefix(path, population):
    """Decode complete retained JSON lines; an incomplete gzip trailer or final line never means PASS."""
    decoder = zlib.decompressobj(16 + zlib.MAX_WBITS)
    pending, count, raw_bytes = bytearray(), 0, 0
    state, counts = hashlib.sha256(), collections.Counter()
    tail, errors, failure = collections.deque(maxlen=24), [], None

    def consume(raw):
        nonlocal count, raw_bytes
        raw_bytes += len(raw)
        state.update(raw)
        pending.extend(raw)
        while True:
            end = pending.find(b"\n")
            if end < 0:
                break
            line = bytes(pending[:end + 1])
            del pending[:end + 1]
            need(line.strip() and count < len(population), "bounded complete original observation line")
            value = json.loads(line)
            need(value["id"] == population[count]["id"] and line == (canonical(value) + "\n").encode(),
                 "every retained complete observation follows the original3104 population without rewriting")
            outcome = value["outcome"]
            counts[outcome["status"]] += 1
            for backward in outcome.get("backward", []):
                counts["backward_" + backward["status"]] += 1
            item = dict(index=count, id=value["id"], category=population[count]["category"],
                        status=outcome["status"], entire_line=dict(bytes=len(line), sha256=digest(line)),
                        backward_calls=len(outcome.get("backward", [])),
                        phase_count=len(outcome.get("phases", outcome.get("completed_phases", []))))
            if outcome["status"] != "success":
                item.update(exception_type=outcome.get("exception_type"), phase=outcome.get("phase"),
                            message=outcome.get("message"))
                errors.append(item)
            tail.append(item)
            count += 1
        need(len(pending) <= 256 << 20, "one bounded complete original observation record")

    try:
        with path.open("rb") as stream:
            for raw in iter(lambda: stream.read(1 << 20), b""):
                data = raw
                while data:
                    decoded = decoder.decompress(data, 1 << 20)
                    consume(decoded)
                    data = decoder.unconsumed_tail
                    need(not decoder.unused_data, "no extra original gzip member or suffix")
            consume(decoder.flush())
    except zlib.error as exc:
        failure = dict(type=type(exc).__name__, message=str(exc))
    return dict(compressed=identity(path), complete_original_lines=count, planned=len(population),
        counts=dict(counts), tail=list(tail), actual_recorded_errors=errors,
        next_population_recipe=None if count == len(population) else dict(
            index=count, id=population[count]["id"], category=population[count]["category"],
            dtype=population[count]["dtype"], rank=population[count]["rank"], kind=population[count]["kind"],
            complete_recipe_sha256=digest(canonical(population[count]).encode())),
        decoded_bytes=raw_bytes, decoded_sha256=state.hexdigest(),
        partial_final_line=dict(bytes=len(pending), sha256=digest(pending)),
        gzip_eof=decoder.eof, gzip_error=failure,
        completed_reference_qualification=False, prefix_observation_only=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "isolated unoptimized Python -I -S -B")
    output = args.output.absolute()
    need(output == output.resolve() and not output.exists(), "new canonical diagnostic output")
    output.mkdir(parents=True)
    report = dict(schema="heptatorch.typed3104-reference-failure-readback.v1", status="RUNNING",
        run=RUN, job=JOB, head=HEAD, artifact=ARTIFACT,
        original_run_conclusion="failure", native_executed=False, Torch_executed=False,
        retained_producer_imported=False, original_failure_reclassified=False,
        native_or_reference_qualification_transferred=False)
    try:
        for endpoint, name in ((f"/actions/runs/{RUN}", "official-run.json"),
                               (f"/actions/jobs/{JOB}", "official-job.json"),
                               (f"/actions/artifacts/{ARTIFACT}", "official-artifact.json")):
            download(endpoint, output / name, 8 << 20)
        run = json.loads((output / "official-run.json").read_bytes())
        job = json.loads((output / "official-job.json").read_bytes())
        artifact = json.loads((output / "official-artifact.json").read_bytes())
        need(run["id"] == RUN and run["head_sha"] == HEAD
             and run["status"] == "completed" and run["conclusion"] == "failure"
             and job["id"] == JOB and job["run_id"] == RUN and job["head_sha"] == HEAD
             and job["status"] == "completed" and job["conclusion"] == "failure",
             "exact original official failed run and job")
        need(artifact["id"] == ARTIFACT and artifact["size_in_bytes"] == ZIP_BYTES
             and artifact["digest"] == "sha256:" + ZIP_SHA and artifact["expired"] is False
             and artifact["workflow_run"]["id"] == RUN and artifact["workflow_run"]["head_sha"] == HEAD,
             "exact original official artifact and immutable ZIP identity")
        zip_path = output / "retained-original.zip"
        report["zip"] = download(f"/actions/artifacts/{ARTIFACT}/zip", zip_path, ZIP_BYTES)
        need(report["zip"] == dict(bytes=ZIP_BYTES, sha256=ZIP_SHA), "complete original839094233-byte ZIP")
        report["archive"] = unpack(zip_path, output)
        selected = output / "selected"
        for name in ("runner.json", "runner.stdout", "runner.stderr", "collection-report.json", "population.json", "cases.jsonl.gz"):
            need((selected / name).is_file(), "required original selected evidence: " + name)
        receipt = json.loads((selected / "runner.json").read_bytes())
        for name in ("stdout", "stderr"):
            need(identity(selected / ("runner." + name)) == dict(bytes=receipt[name + "_bytes"],
                 sha256=receipt[name + "_sha256"]), "full original supervisor stream bytes")
        need(receipt["timeout_seconds"] == 3600 and receipt["started"] is True,
             "actual original complete collector budget and process")
        collection = json.loads((selected / "collection-report.json").read_bytes())
        population = json.loads((selected / "population.json").read_bytes())
        need(len(population) == 3104 and [row["index"] for row in population] == list(range(3104)),
             "entire actual archived original population order")
        report.update(actual_runner=receipt, actual_collection_report=collection,
            actual_stdout=(selected / "runner.stdout").read_bytes().decode("utf-8", errors="strict"),
            actual_stderr=(selected / "runner.stderr").read_bytes().decode("utf-8", errors="strict"),
            observed_report_present=(selected / "observed-report.json").exists(),
            actual_observation_prefix=observation_prefix(selected / "cases.jsonl.gz", population))
        if report["observed_report_present"]:
            report["actual_observed_report"] = json.loads((selected / "observed-report.json").read_bytes())
        report.update(status="PASS_READ_ONLY_EXACT_FAILED_TYPED3104_REFERENCE_ARTIFACT",
                      all_complete_original_archive_bytes_consumed=True)
    except BaseException as exc:
        report.update(status="FAIL_READ_ONLY_TYPED3104_ARTIFACT_DIAGNOSTIC",
                      exception_type=type(exc).__name__, message=str(exc), traceback=traceback.format_exc())
        raise
    finally:
        dump(output / "report.json", report)
        print(canonical(report), flush=True)


if __name__ == "__main__":
    main()
