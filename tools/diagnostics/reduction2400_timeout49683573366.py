#!/usr/bin/env python3
"""Read only the exact reduction2400 failed archive and all retained Int32 progress."""
import argparse
import collections
import hashlib
import json
from pathlib import Path, PurePosixPath
import re
import stat
import sys
import tarfile
import zipfile

ARTIFACT = {
    "id": 16958020406,
    "run_id": 49683573366,
    "job_id": 153038971905,
    "head_sha": "2a1d57a23a8b59d08f141a714115c03178d164b9",
    "bytes": 3283373504,
    "sha256": "083ca068b281fa9ccb187bc25e31cf921f4efca0c65eecfb2db23fea0573502f"
}
TAR = {
    "bytes": 8078008320,
    "sha256": "55da5c97810d248f943cdc1af80de49f7674662a5b86a7ca5a4366eb8b11ca6e",
    "members": 94501
}
SOURCE_SHA = "2090e4dc21efe689a055628036acad924a6fd1cd99a7d988258e1dbe483ad238"
BINARY_SHA = "bf8968f873c529b721436a8de2b56d6e8bd17943fede56652227fbe65c131314"
ROOT = "runner-temp/hia-int32-reduction2400/"
EVIDENCE = ROOT + "evidence/reduction-eighteen-stage/"
NATIVE = EVIDENCE + "native/int32-reduction/"
PROCESS = EVIDENCE + "processes/native-int32-reduction/"
SELECTED = (
    NATIVE + "inputs.json", NATIVE + "results.jsonl", ROOT + "application/candidate.json",
    EVIDENCE + "report.json",
    PROCESS + "runner.json", PROCESS + "runner.stdout", PROCESS + "runner.stderr",
)
SOURCES = {
    "tests/rankn_int32_reduction_v1/native.py": "a2ab4079449142614efa098986058bd1042d85692ad387e3eeaa4e70ce794cfa",
    "tests/rankn_int32_reduction_v1/execute.py": "6f551b5b290e5d6dc7ca19239307981ce8d90409439ec636939a266dc4b9ccaf",
    "tests/differentiable_view_native_review/protocol.py": "7a30d7bca140e3a4cc9d63a3e6930b92d2ffd60ad4503895419d8a63e67c8bd9"
}


def need(ok, message):
    if not ok:
        raise ValueError(message)


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def dump(path, value):
    with path.open("x") as stream:
        json.dump(value, stream, sort_keys=True, indent=2, allow_nan=False)
        stream.write("\n")


def safe(name):
    path = PurePosixPath(name)
    need(name and not path.is_absolute() and str(path) == name
         and not any(part in (".", "..") for part in path.parts) and "\0" not in name,
         "normalized contained original member")
    return path


class DigestReader:
    def __init__(self, stream):
        self.stream, self.digest, self.size = stream, hashlib.sha256(), 0

    def read(self, size=-1):
        raw = self.stream.read(size)
        self.digest.update(raw)
        self.size += len(raw)
        return raw


def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,
         "unoptimized Python -I -S -B")
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("zip", "metadata", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    need(not args.output.exists(), "fresh independent diagnostic directory")
    before = args.zip.stat()
    need(stat.S_ISREG(before.st_mode) and before.st_size == ARTIFACT["bytes"], "exact original ZIP extent")
    with args.zip.open("rb") as stream:
        digest = DigestReader(stream)
        while digest.read(1 << 20):
            pass
    need(digest.digest.hexdigest() == ARTIFACT["sha256"], "entire exact original ZIP SHA-256")
    metadata = json.loads(args.metadata.read_bytes())
    need(metadata["id"] == ARTIFACT["id"] and metadata["size_in_bytes"] == ARTIFACT["bytes"]
         and metadata["digest"] == "sha256:" + ARTIFACT["sha256"] and not metadata["expired"]
         and metadata["workflow_run"]["id"] == ARTIFACT["run_id"]
         and metadata["workflow_run"]["head_sha"] == ARTIFACT["head_sha"],
         "exact official producer/run/head artifact identity")
    selected, seen, regular_hashes, captured_bytes = {}, set(), {}, 0
    with zipfile.ZipFile(args.zip) as zipped:
        infos = zipped.infolist()
        bundle = {"native-evidence.tar", "manifest.json", "SHA256SUMS", "native-member-readback.json"}
        need(len(infos) == len(bundle) and {i.filename for i in infos} == bundle
             and all(not i.is_dir() for i in infos), "whole original four-member ZIP bundle")
        need(zipped.getinfo("manifest.json").file_size <= 256 << 20, "bounded complete manifest")
        manifest_raw = zipped.read("manifest.json")
        manifest = json.loads(manifest_raw)
        need(zipped.read("SHA256SUMS").decode("ascii").splitlines() ==
             [TAR["sha256"] + "  native-evidence.tar",
              identity(manifest_raw)["sha256"] + "  manifest.json"], "full manifest and TAR checksum receipt")
        need(manifest["schema"] == "heptatorch-evidence-archive-v1"
             and manifest["qualification"] == "transport-only" and not manifest["missing_inputs"]
             and manifest["archive"]["sha256"] == TAR["sha256"]
             and manifest["archive"]["size"] == TAR["bytes"], "whole original archive receipt")
        index = {row["path"]: row for row in manifest["members"]}
        need(len(index) == len(manifest["members"]) == TAR["members"], "complete exact original member census")
        source_paths = sorted(name for name, row in index.items()
                              if row.get("sha256") == SOURCE_SHA and row["kind"] == "file")
        need(source_paths, "actual complete2400 HIA source retained by exact digest")
        wanted = set(SELECTED) | {"workspace/" + name for name in SOURCES} | set(source_paths)
        wanted.update(name for name, row in index.items()
                      if name.startswith(NATIVE + "batch-") and row["kind"] == "file"
                      and name.endswith((".json", ".jsonl")))
        wanted.update(name for name in (NATIVE + "failure.json", NATIVE + "report.json")
                      if name in index and index[name]["kind"] == "file")
        pending = list(wanted)
        while pending:
            name = pending.pop()
            need(name in index and index[name]["kind"] == "file", "selected original file exists: " + name)
            link = index[name].get("hardlink_to")
            if link and link not in wanted:
                wanted.add(link)
                pending.append(link)
        with zipped.open("native-evidence.tar") as packed:
            stream = DigestReader(packed)
            with tarfile.open(fileobj=stream, mode="r|") as tar:
                for info in tar:
                    safe(info.name)
                    need(info.name in index and info.name not in seen, "each manifested original member exactly once")
                    seen.add(info.name)
                    row = index[info.name]
                    need(info.mode == int(row["mode"], 8) and info.uid == row["uid"] and info.gid == row["gid"],
                         "every original member mode/uid/gid")
                    if info.isdir():
                        need(row["kind"] == "directory", "exact directory kind")
                    elif info.issym():
                        need(row["kind"] == "symlink" and info.linkname == row["target"], "complete symlink identity")
                    elif info.islnk():
                        safe(info.linkname)
                        need(row["kind"] == "file" and info.linkname == row["hardlink_to"], "complete hardlink identity")
                    else:
                        need(info.isfile() and row["kind"] == "file" and info.size == row["size"],
                             "every actual complete regular file extent")
                        payload = tar.extractfile(info)
                        need(payload is not None, "whole original file stream")
                        read = DigestReader(payload)
                        chunks = []
                        while True:
                            chunk = read.read(1 << 20)
                            if not chunk:
                                break
                            if info.name in wanted:
                                chunks.append(chunk)
                                captured_bytes += len(chunk)
                                need(info.size <= 96 << 20 and captured_bytes <= 512 << 20,
                                     "bounded selected original evidence")
                        fact = dict(bytes=read.size, sha256=read.digest.hexdigest())
                        need(fact == dict(bytes=row["size"], sha256=row["sha256"]),
                             "every original regular file SHA-256 and extent: " + info.name)
                        regular_hashes[info.name] = fact
                        if info.name in wanted:
                            selected[info.name] = b"".join(chunks)
            while stream.read(1 << 20):
                pass
            need(stream.size == TAR["bytes"] and stream.digest.hexdigest() == TAR["sha256"],
                 "whole sequential TAR SHA-256 including padding and EOF")
        need(seen == set(index), "all94501 original members visited")
        for name, row in index.items():
            if row["kind"] != "file" or "hardlink_to" not in row:
                continue
            chain, at = set(), name
            while at not in regular_hashes:
                need(at not in chain and at in index and "hardlink_to" in index[at],
                     "original hardlink resolves only within exact archive")
                chain.add(at)
                at = index[at]["hardlink_to"]
            need(regular_hashes[at] == dict(bytes=row["size"], sha256=row["sha256"]),
                 "every hardlink has exact full resolved content identity")
            if name in wanted:
                need(at in selected, "selected hardlink payload retained")
                selected[name] = selected[at]
        native_readback = zipped.read("native-member-readback.json")
    key = lambda value: (value.st_dev, value.st_ino, value.st_mode, value.st_size,
                         value.st_mtime_ns, value.st_ctime_ns)
    need(key(before) == key(args.zip.stat()), "entire downloaded original archive unchanged")
    need(set(SELECTED) <= set(selected), "all original failure and supervision files present")
    for name, digest in SOURCES.items():
        need(identity(selected["workspace/" + name])["sha256"] == digest,
             "complete exact failed producer source: " + name)
    sources = [selected[name] for name in source_paths]
    need(all(identity(raw)["sha256"] == SOURCE_SHA for raw in sources),
         "all whole retained source copies equal the actual compiled source")
    functions = re.findall(rb"^fn ([A-Za-z0-9_]+)\(", sources[0], re.M)
    need(len(functions) == len(set(functions)) == 2400, "whole actual2400 native function census")
    native_path = ROOT + "application/native/heptatorch"
    need(index[native_path]["kind"] == "file" and index[native_path]["size"] == 9031680
         and index[native_path]["sha256"] == BINARY_SHA, "exact original executed native image")
    receipt = json.loads(selected[PROCESS + "runner.json"])
    need(receipt["started"] is True and receipt["exit_code"] == -9
         and receipt["timed_out"] is True, "actual original forced timeout exit")
    stdout, stderr = selected[PROCESS + "runner.stdout"], selected[PROCESS + "runner.stderr"]
    need(identity(stdout) == dict(bytes=6126, sha256=
         "31a1b84f0f79988e47a10aa6b8d0c461ca1afe8af86b98b3787f6c433d8993c0")
         and stderr == b"", "entire actual progress stdout and empty stderr")
    progress = [json.loads(line) for line in stdout.splitlines()]
    need(progress and all(row == dict(stage="actual-native-int32-reduction",
             completed=min((number + 1) * 32, 3086), total=3086)
             for number, row in enumerate(progress)),
         "every original ordered progress line without omissions")
    need(stdout == b"".join((json.dumps(row) + "\n").encode() for row in progress),
         "exact original progress serialization")
    completed_progress = progress[-1]["completed"]
    data = selected[NATIVE + "results.jsonl"]
    lines = data.splitlines(keepends=True)
    trailing = b""
    if lines and not lines[-1].endswith(b"\n"):
        trailing = lines.pop()
    results = [json.loads(line) for line in lines]
    need(completed_progress <= len(results) <= min(3086, completed_progress + 32),
         "complete result rows cover all flushed progress batches and at most the interrupted batch")
    need(len({row["id"] for row in results}) == len(results), "every complete result identity is unique")
    for number, row in enumerate(results):
        need(row["status"] == "PASS" and row["directory"] == "batch-%03d" % (number // 32)
             and type(row["frame_start"]) is int and type(row["frame_end"]) is int
             and 0 < row["frame_start"] <= row["frame_end"]
             and all(type(row[key]) is int and row[key] >= 0 for key in ("successes", "refusals")),
             "all original complete numerical-result rows retain their original status and batch")
    batch_names = sorted({name[len(NATIVE):].split("/", 1)[0] for name in index
                          if name.startswith(NATIVE + "batch-")})
    need(all(re.fullmatch(r"batch-[0-9]{3}", name) for name in batch_names)
         and batch_names == ["batch-%03d" % i for i in range(len(batch_names))],
         "whole original native batch directory census")
    batches = []
    for number, name in enumerate(batch_names):
        prefix = NATIVE + name + "/"
        members = {path: row for path, row in index.items()
                   if path.startswith(prefix) and row["kind"] == "file"}
        path = prefix + "observations.json"
        records = [row for row in results if row["directory"] == name]
        observation = json.loads(selected[path]) if path in selected else None
        row = dict(directory=name, complete_result_rows=len(records),
                   retained_files=len(members), retained_bytes=sum(item["size"] for item in members.values()),
                   observations_present=observation is not None,
                   result_first=records[0]["id"] if records else None,
                   result_last=records[-1]["id"] if records else None)
        if observation is not None:
            frames = observation["frames"]
            need([frame["frame"] for frame in frames] == list(range(1, len(frames) + 1))
                 and all(frame["observed_status"] == frame["expected_status"] for frame in frames)
                 and all(record["frame_end"] <= len(frames) for record in records),
                 "all complete saved batch frame status records and case extents")
            row.update(observations_identity=identity(selected[path]), frames=len(frames),
                       owner_records=len(observation["owners"]),
                       structural_records=len(observation["structural"]),
                       rollback_bytes=observation["rollback_bytes"],
                       readonly_bytes=observation["readonly_bytes"])
        if number < len(progress):
            need(len(records) == 32 and observation is not None,
                 "each explicitly completed progress batch has all32 complete results and saved observations")
        batches.append(row)
    final_report_present = NATIVE + "report.json" in index
    need(not final_report_present and completed_progress < 3086,
         "original native stage has no final success report and retains incomplete scope")
    full = json.loads(selected[EVIDENCE + "report.json"])
    need(full["status"] == "FAIL_COMPLETE_REDUCTION2400_WITH_PRIVATE_AND_COLD_CUSTODY",
         "original outer whole-stage failure remains unchanged")
    facts = dict(schema="heptatorch.reduction2400.original-timeout-readback.v1",
        status="PASS_COMPLETE_ORIGINAL_REDUCTION2400_TIMEOUT_READBACK",
        original_artifact=ARTIFACT, original_tar=TAR, complete_members=len(seen),
        complete_regular_files=len(regular_hashes), all_original_member_bytes_modes_and_links_checked=True,
        original_outer_status=full["status"], original_supervisor=receipt,
        original_progress_stdout=identity(stdout), original_stderr=identity(stderr),
        progress_lines=progress, progress_completed_inputs=completed_progress,
        total_required_inputs=3086, inputs_after_last_completed_progress=3086-completed_progress,
        complete_result_rows=len(results), result_status_counts=dict(collections.Counter(
            row["status"] for row in results)), unterminated_result_tail=identity(trailing),
        last_complete_result=results[-1] if results else None,
        all_complete_result_successes=sum(row["successes"] for row in results),
        all_complete_result_refusals=sum(row["refusals"] for row in results),
        batches=batches, final_native_report_present=final_report_present,
        original_exception_report_present=NATIVE + "failure.json" in index,
        whole_actual_source=identity(sources[0]), native_functions=len(functions),
        whole_actual_binary=dict(bytes=9031680,sha256=BINARY_SHA),
        original_failure_preserved=True, original_failure_relabelled_as_pass=False,
        diagnostic_runs_original_producer=False, retained_code_imported=False,
        retained_code_executed=False, native_executed=False, Torch_imported=False,
        numerical_qualification_granted=False, partial_results_promoted_to_complete=False,
        original_comparator_modified=False, original_timeout_changed=False,
        original_archive_modified=False, full_pytorch_rewrite_complete=False)
    args.output.mkdir()
    dump(args.output / "diagnosis.json", facts)
    dump(args.output / "selected-member-identities.json",
         {name: identity(raw) for name, raw in selected.items()})
    dump(args.output / "complete-native-member-inventory.json",
         {name: row for name, row in index.items() if name.startswith(NATIVE)})
    (args.output / "original-native-member-readback.json").write_bytes(native_readback)
    for name, raw in selected.items():
        target = args.output / "originals" / safe(name)
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(raw)
    print(json.dumps(dict(status=facts["status"], original_outer_status=facts["original_outer_status"],
        complete_members=len(seen), progress_lines=len(progress),
        progress_completed_inputs=completed_progress, complete_result_rows=len(results),
        remaining_inputs_after_last_progress=3086-completed_progress,
        batches=batches, actual_supervisor=receipt,
        last_complete_result=facts["last_complete_result"],
        unterminated_result_tail=facts["unterminated_result_tail"],
        source=facts["whole_actual_source"], binary=facts["whole_actual_binary"],
        original_failure_preserved=True, numerical_qualification_granted=False,
        native_executed_by_diagnostic=False), sort_keys=True), flush=True)


if __name__ == "__main__":
    main()
