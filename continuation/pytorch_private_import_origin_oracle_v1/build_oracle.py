#!/usr/bin/env python3
"""Build a separate CPU oracle from the exact frozen Git commit.

This producer never replaces the official wheel oracle or grants full
PyTorch/HIA acceptance. All acquisition, compilation and import facts are
created by this job and independently read after its children have stopped.
"""
import argparse
import base64
import configparser
import email
import gzip
import hashlib
import io
import json
import os
from pathlib import Path, PurePosixPath
import platform
import re
import shutil
import signal
import stat
import struct
import subprocess
import sys
import tarfile
import time
import traceback
import zipfile

PREFIX = "continuation/pytorch_private_import_origin_oracle_v1/"
SCHEMA = "heptatorch.frozen-pytorch-source.build.v1"
PASS = "PASS_EXACT_FROZEN_SOURCE_CPU_BUILD_AND_IDENTITY_ONLY"
REPORT_LIMIT = 512 << 20
FILE_LIMIT = 2 << 30
SOURCE_LIMIT = 32 << 30
ARCHIVE_LIMIT = 16 << 30
STREAM_LIMIT = 512 << 20
CONTEXT_KEYS = ("GITHUB_REPOSITORY", "GITHUB_SHA", "GITHUB_REF", "GITHUB_WORKFLOW",
                "GITHUB_JOB", "GITHUB_RUN_ID", "GITHUB_RUN_ATTEMPT",
                "GITHUB_ACTOR", "GITHUB_EVENT_NAME", "GITHUB_SERVER_URL")

def need(value, message):
    if not value:
        raise ValueError(message)

def encode(value):
    return (json.dumps(value, sort_keys=True, indent=2, ensure_ascii=True) + "\n").encode()

def decode(raw):
    return json.loads(raw)

def identity(raw, kind="blob"):
    prefix = kind.encode() + b" " + str(len(raw)).encode() + b"\0"
    return dict(blob_sha=hashlib.sha1(prefix + raw, usedforsecurity=False).hexdigest(),
                bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())

def fields(st):
    return {name: getattr(st, name) for name in (
        "st_dev", "st_ino", "st_mode", "st_nlink", "st_uid", "st_gid",
        "st_size", "st_mtime_ns", "st_ctime_ns")}

def plain(path):
    path = Path(path).absolute()
    need(path.is_absolute(), "absolute physical path")
    current = path
    while True:
        need(not current.is_symlink(), "no symlink in controlled output path")
        if current.parent == current:
            break
        current = current.parent
    return path

def file_fact(path, limit=FILE_LIMIT, symlink=False):
    path = Path(path)
    before = fields(path.lstat())
    need(before["st_size"] <= limit and before["st_size"] >= 0, "fixed complete file bound")
    if symlink:
        need(stat.S_ISLNK(before["st_mode"]), "canonical source symlink")
        raw = os.fsencode(os.readlink(path))
        pin = identity(raw)
    else:
        need(stat.S_ISREG(before["st_mode"]), "complete regular file")
        sha1 = hashlib.sha1(b"blob " + str(before["st_size"]).encode() + b"\0",
                            usedforsecurity=False)
        sha256 = hashlib.sha256()
        count = 0
        with path.open("rb") as handle:
            need(fields(os.fstat(handle.fileno())) == before, "opened original physical file")
            while True:
                block = handle.read(1 << 20)
                if not block:
                    break
                count += len(block)
                sha1.update(block)
                sha256.update(block)
            need(fields(os.fstat(handle.fileno())) == before, "stable descriptor after whole read")
        need(count == before["st_size"], "complete file byte count")
        pin = dict(blob_sha=sha1.hexdigest(), bytes=count, sha256=sha256.hexdigest())
    after = fields(path.lstat())
    need(before == after, "stable file nine fields")
    return dict(path=str(path), **pin, stat=after)

def simple(fact):
    return {key: fact[key] for key in ("blob_sha", "bytes", "sha256")}

def read_bytes(path, limit=REPORT_LIMIT, pin=None):
    fact = file_fact(path, limit)
    raw = Path(path).read_bytes()
    need(identity(raw) == simple(fact) and fields(Path(path).lstat()) == fact["stat"],
         "complete second read unchanged")
    if pin is not None:
        need(simple(fact) == simple(pin), "all three fixed file identities")
    return raw, fact

def save(path, value):
    path = Path(path)
    raw = encode(value)
    need(len(raw) <= REPORT_LIMIT, "complete JSON report bound")
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("xb") as handle:
        handle.write(raw)
    return file_fact(path, REPORT_LIMIT)

def relative(name):
    need(isinstance(name, str) and name and "\\" not in name and "\0" not in name,
         "canonical relative path")
    path = PurePosixPath(name)
    need(not path.is_absolute() and all(part not in ("", ".", "..") for part in path.parts),
         "relative path without traversal")
    need(str(path) == name, "canonical source spelling")
    return path

def canonical_name(name):
    return re.sub(r"[-_.]+", "-", name).lower()

def context(repository, output, mode):
    actual = {name: os.environ.get(name) for name in CONTEXT_KEYS}
    need(actual["GITHUB_REPOSITORY"] == "TrillionniumFoundation/HeptaTorch",
         "actual project repository")
    need(actual["GITHUB_JOB"] == "frozen-pytorch-cpu-canonical", "actual workflow job")
    need(re.fullmatch(r"[0-9a-f]{40}", actual["GITHUB_SHA"] or ""), "actual checkout commit")
    need(actual["GITHUB_REF"] == "refs/heads/hia/continuation-20261215", "actual designated branch")
    for name in ("GITHUB_RUN_ID", "GITHUB_RUN_ATTEMPT"):
        need(re.fullmatch(r"[1-9][0-9]*", actual[name] or ""), "actual run and attempt")
    need(actual["GITHUB_EVENT_NAME"] in ("push", "workflow_dispatch"), "explicit workflow event")
    need(Path(os.environ["GITHUB_WORKSPACE"]).resolve() == repository, "actual checkout root")
    expected = Path(os.environ["RUNNER_TEMP"]).resolve() / (
        "heptatorch-frozen-pytorch-cpu-canonical-" + actual["GITHUB_RUN_ID"] + "-" + actual["GITHUB_RUN_ATTEMPT"])
    need(output == expected, "fresh run/attempt output scope")
    if mode == "run":
        need(not output.exists(), "output has never been used")
    else:
        need(output.is_dir(), "original completed output exists")
    return actual

def bind(repository, input_path, input_sha256):
    raw, pin = read_bytes(input_path, 8 << 20)
    need(pin["sha256"] == input_sha256, "complete input SHA256")
    value = decode(raw)
    need(value["schema"] == "heptatorch.frozen-pytorch-source.input.v1", "fixed input schema")
    facts = {}
    for descriptor in value["files"]:
        path = repository / relative(descriptor["path"])
        _, fact = read_bytes(path, 8 << 20, descriptor)
        need(descriptor["path"] not in facts, "unique fixed input")
        facts[descriptor["path"]] = fact
    need(len(facts) == value["file_count"]
         and sum(row["bytes"] for row in facts.values()) == value["file_bytes"],
         "derived fixed input census")
    need(simple(facts[value["programs"]["build"]["path"]]) == simple(value["programs"]["build"]),
         "actual producer binding")
    need(Path(__file__).resolve() == repository / value["programs"]["build"]["path"],
         "exact producer path")
    upstream = decode(read_bytes(repository / value["locks"]["upstream"]["path"],
                                 1 << 20, value["locks"]["upstream"])[0])
    oracle = decode(read_bytes(repository / value["locks"]["oracle"]["path"],
                               1 << 20, value["locks"]["oracle"])[0])
    need(upstream["commit"] == value["source"]["commit"], "unchanged upstream commit lock")
    need(oracle["oracle"]["git_commit"] == value["source"]["previous_wheel_commit"],
         "old wheel identity remains separately recorded")
    need(value["source"]["commit"] != value["source"]["previous_wheel_commit"],
         "different source identities are not equated")
    anchor = decode(read_bytes(repository / value["locks"]["wheel_members"]["path"],
                               8 << 20, value["locks"]["wheel_members"])[0])
    need(anchor["schema"] == "heptatorch.pinned-pytorch-wheel-members.v1",
         "complete previous official wheel anchor")
    for key in ("filename", "url", "sha256"):
        need(anchor["wheel"][key] == oracle["oracle"]["wheel"][key],
             "previous wheel metadata agrees with the unchanged oracle lock")
    need(anchor["wheel"]["bytes"] == 209530490 and anchor["member_count"] == 13337,
         "complete previous wheel population, no source-build equivalence")
    return value, pin, facts

class Supervisor:
    def __init__(self, output, deadline, env):
        self.output = output
        self.deadline = deadline
        self.env = env
        self.records = []
        self.stage = "bootstrap"
        self.stage_deadline = deadline

    def start_stage(self, name, seconds):
        self.check()
        self.stage = name
        self.stage_deadline = min(self.deadline, time.monotonic() + seconds)

    def check(self):
        need(time.monotonic() < self.stage_deadline, "fixed stage deadline: " + self.stage)

    def command(self, argv, cwd, seconds, env=None):
        self.check()
        need(len(self.records) < 8192, "fixed process population bound")
        number = len(self.records)
        directory = self.output / "processes" / ("%04d" % number)
        directory.mkdir(parents=True)
        stdout_path = directory / "stdout"
        stderr_path = directory / "stderr"
        used_env = dict(self.env if env is None else env)
        started = time.monotonic()
        record = dict(schema="heptatorch.frozen-pytorch-source.process.v1",
                      stage=self.stage, argv=[str(arg) for arg in argv], cwd=str(cwd),
                      environment=used_env, timeout_seconds=seconds,
                      spawned=False, timed_out=False, stream_limit_exceeded=False,
                      process_group_cleanup=False, returncode=None)
        process = None
        original_error = None
        try:
            with stdout_path.open("xb") as stdout, stderr_path.open("xb") as stderr:
                process = subprocess.Popen(record["argv"], cwd=cwd, env=used_env,
                                           stdin=subprocess.DEVNULL, stdout=stdout,
                                           stderr=stderr, start_new_session=True, close_fds=True)
                record.update(spawned=True, pid=process.pid)
                end = min(self.stage_deadline, started + seconds)
                while process.poll() is None:
                    if time.monotonic() >= end:
                        record["timed_out"] = True
                        raise TimeoutError("fixed process or stage deadline")
                    if stdout_path.stat().st_size > STREAM_LIMIT or stderr_path.stat().st_size > STREAM_LIMIT:
                        record["stream_limit_exceeded"] = True
                        raise ValueError("complete process stream exceeded fixed bound")
                    time.sleep(0.2)
                record["returncode"] = process.wait()
        except BaseException as error:
            original_error = error
            record["error"] = dict(type=type(error).__name__, message=str(error))
        finally:
            if process is not None:
                try:
                    os.killpg(process.pid, 0)
                    record["process_group_cleanup"] = True
                    os.killpg(process.pid, signal.SIGTERM)
                    try:
                        process.wait(timeout=10)
                    except subprocess.TimeoutExpired:
                        os.killpg(process.pid, signal.SIGKILL)
                        process.wait(timeout=10)
                    try:
                        os.killpg(process.pid, signal.SIGKILL)
                    except ProcessLookupError:
                        pass
                except ProcessLookupError:
                    pass
                record["returncode"] = process.wait()
            record["elapsed_seconds"] = time.monotonic() - started
            record["stdout"] = file_fact(stdout_path, STREAM_LIMIT + (64 << 20))
            record["stderr"] = file_fact(stderr_path, STREAM_LIMIT + (64 << 20))
            record["fully_waited"] = process is None or process.poll() is not None
            record["receipt"] = str(directory / "process.json")
            save(directory / "process.json", record)
            self.records.append(record)
        if original_error is not None:
            raise original_error
        need(record["spawned"] and record["returncode"] == 0 and not record["timed_out"]
             and not record["stream_limit_exceeded"] and not record["process_group_cleanup"],
             "complete successful process: " + self.stage)
        self.check()
        return read_bytes(stdout_path, STREAM_LIMIT)[0]

def tree_identity(entries):
    root = {}
    for row in entries:
        parts = relative(row["path"]).parts
        current = root
        for part in parts[:-1]:
            current = current.setdefault(part, {})
            need(isinstance(current, dict), "nonoverlapping Git tree paths")
        need(parts[-1] not in current, "unique Git tree entry")
        current[parts[-1]] = (row["mode"], row["object"])
    trees = {}
    def visit(node, name):
        data = bytearray()
        ordered = sorted(node, key=lambda key: os.fsencode(key + ("/" if isinstance(node[key], dict) else "")))
        for key in ordered:
            item = node[key]
            if isinstance(item, dict):
                mode, object_id = "40000", visit(item, key if not name else name + "/" + key)
            else:
                mode, object_id = item
            data.extend(mode.encode() + b" " + os.fsencode(key) + b"\0" + bytes.fromhex(object_id))
        digest = identity(bytes(data), "tree")["blob_sha"]
        trees[name] = digest
        return digest
    return visit(root, ""), trees

def parse_tree(raw):
    entries = []
    need(raw.endswith(b"\0") or not raw, "complete NUL Git tree")
    for item in raw.split(b"\0"):
        if not item:
            continue
        head, name = item.split(b"\t", 1)
        mode, kind, object_id = head.decode("ascii").split(" ")
        need(mode in ("100644", "100755", "120000", "160000"), "known canonical Git entry")
        need(kind == ("commit" if mode == "160000" else "blob"), "Git object type")
        need(re.fullmatch(r"[0-9a-f]{40}", object_id), "complete Git object")
        path = os.fsdecode(name)
        relative(path)
        entries.append(dict(path=path, mode=mode, object=object_id))
    need(len({row["path"] for row in entries}) == len(entries), "complete unique Git entries")
    return entries

def module_urls(directory, entries):
    expected = {row["path"] for row in entries if row["mode"] == "160000"}
    if not expected:
        return {}
    descriptor = next((row for row in entries if row["path"] == ".gitmodules"), None)
    need(descriptor is not None, "every Gitlink has a tracked .gitmodules")
    raw, fact = read_bytes(directory / ".gitmodules", 1 << 20)
    need(fact["blob_sha"] == descriptor["object"], "complete .gitmodules object")
    config = configparser.ConfigParser(interpolation=None, strict=True)
    config.read_string(raw.decode())
    result = {}
    for section in config.sections():
        need(section.startswith('submodule "') and section.endswith('"'), "canonical submodule section")
        path = config.get(section, "path")
        url = config.get(section, "url")
        relative(path)
        need(path not in result, "unique submodule path")
        result[path] = url
    need(expected <= set(result), "every direct Gitlink is declared by the tracked .gitmodules")
    return result

def materialize_checkout_blob(supervisor, source, directory, prefix, commit, row, path, observed):
    """Populate this fresh build checkout from the complete pinned Git object."""
    need(supervisor.stage == "complete-source-before"
         and row["mode"] in ("100644", "100755")
         and path.is_relative_to(source)
         and directory == (source if not prefix else source / relative(prefix)),
         "canonical materialization is confined to the fresh pre-build source")
    need(bool(observed["stat"]["st_mode"] & 0o111) == (row["mode"] == "100755"),
         "preserve the original executable mode")
    before_raw, before_fact = read_bytes(path, FILE_LIMIT)
    need(before_fact == observed, "entire original checkout file unchanged before materialization")
    records = supervisor.checkout_materializations
    need(len(records) < 8192, "original bounded process population also bounds materializations")
    number = len(records)
    directory_out = supervisor.output / "checkout-materialization" / ("%06d" % number)
    directory_out.mkdir(parents=True)
    original_path = directory_out / "worktree-before"
    with original_path.open("xb") as stream:
        need(stream.write(before_raw) == len(before_raw), "retain every original worktree byte")
    retained_before = file_fact(original_path, FILE_LIMIT)
    need(simple(retained_before) == simple(before_fact), "whole saved original worktree identity")
    record = dict(schema="heptatorch.frozen-source.canonical-materialization.v1",
        ordinal=number, repository_relative=prefix, commit=commit,
        relative=row["path"], mode=row["mode"], expected_git_blob=row["object"],
        original_worktree=before_fact, retained_original=retained_before,
        status="OBSERVED_CHECKOUT_BYTE_DIFFERENCE",
        actual_CPU_compilation=False, exact_source_oracle_qualification=False)
    process_index = len(supervisor.records)
    record["original_git_process_index"] = process_index
    save(directory_out / "observed.json", record)
    if number == 0:
        save(supervisor.output / "checkout-materialization-first.json", record)
    canonical = supervisor.command(["/usr/bin/git", "cat-file", "blob", row["object"]],
                                   directory, 120)
    canonical_pin = identity(canonical)
    need(canonical_pin["blob_sha"] == row["object"]
         and canonical_pin["bytes"] <= FILE_LIMIT,
         "the entire unfiltered Git blob matches the exact tree entry")
    process = supervisor.records[process_index]
    need(process["argv"] == ["/usr/bin/git", "cat-file", "blob", row["object"]]
         and simple(process["stdout"]) == canonical_pin
         and process["returncode"] == 0 and process["fully_waited"],
         "complete original Git object process and stdout")
    need(fields(path.lstat()) == before_fact["stat"], "original checkout file remains unchanged")
    with path.open("r+b") as stream:
        need(fields(os.fstat(stream.fileno())) == before_fact["stat"],
             "same owned source file before writing exact canonical bytes")
        need(stream.write(canonical) == len(canonical), "write the whole canonical Git object")
        stream.truncate(len(canonical))
    after = file_fact(path, FILE_LIMIT)
    need(simple(after) == canonical_pin
         and bool(after["stat"]["st_mode"] & 0o111) == (row["mode"] == "100755"),
         "complete materialized source and original executable mode")
    record.update(status="COMPLETE_PINNED_GIT_BLOB_MATERIALIZED",
        original_git_process_index=process_index, canonical_blob=canonical_pin,
        canonical_process_stdout=process["stdout"], materialized_worktree=after,
        crlf_to_lf_only=(before_raw.replace(b"\r\n", b"\n") == canonical))
    save(directory_out / "record.json", record)
    records.append(dict(record=file_fact(directory_out / "record.json", REPORT_LIMIT)))
    return after


def read_checkout_materializations(output, snapshot, process_records):
    raw, summary_fact = read_bytes(output / "checkout-materialization.json", REPORT_LIMIT)
    summary = decode(raw)
    need(summary["schema"] == "heptatorch.frozen-source.canonical-materializations.v1"
         and summary["complete_source_inventory_finished"] is True
         and summary["materialized_files"] == len(summary["records"])
         and summary["actual_CPU_compilation"] is False
         and summary["exact_source_oracle_qualification"] is False,
         "complete pre-build materialization report without build qualification")
    repositories = {row["relative"]: row for row in snapshot["repositories"]}
    source = output / "work/source"
    seen = set()
    for ordinal, descriptor in enumerate(summary["records"]):
        directory_out = output / "checkout-materialization" / ("%06d" % ordinal)
        record_raw, record_fact = read_bytes(directory_out / "record.json", REPORT_LIMIT)
        need(record_fact == descriptor["record"], "entire stopped materialization record")
        row = decode(record_raw)
        need(row["schema"] == "heptatorch.frozen-source.canonical-materialization.v1"
             and row["status"] == "COMPLETE_PINNED_GIT_BLOB_MATERIALIZED"
             and row["ordinal"] == ordinal and row["actual_CPU_compilation"] is False
             and row["exact_source_oracle_qualification"] is False,
             "original canonicalization observation scope")
        prefix, name = row["repository_relative"], row["relative"]
        need(prefix in repositories and (prefix, name) not in seen, "unique tracked source materialization")
        seen.add((prefix, name))
        repo = repositories[prefix]
        entries = {item["path"]: item for item in repo["entries"]}
        need(name in entries and row["commit"] == repo["commit"]
             and row["expected_git_blob"] == entries[name]["object"]
             and row["mode"] == entries[name]["mode"] in ("100644", "100755"),
             "same full Git tree entry and original object")
        original_raw, original = read_bytes(directory_out / "worktree-before", FILE_LIMIT)
        need(original == row["retained_original"]
             and simple(original) == simple(row["original_worktree"])
             and original["blob_sha"] != row["expected_git_blob"],
             "complete actual checkout preimage retained")
        observed_raw, _ = read_bytes(directory_out / "observed.json", REPORT_LIMIT)
        observed = decode(observed_raw)
        final_keys = ("canonical_blob", "canonical_process_stdout", "materialized_worktree", "crlf_to_lf_only")
        expected_observed = {key: val for key, val in row.items() if key not in final_keys}
        expected_observed["status"] = "OBSERVED_CHECKOUT_BYTE_DIFFERENCE"
        need(observed == expected_observed, "complete immutable before and after observations")
        if ordinal == 0:
            need(read_bytes(output / "checkout-materialization-first.json", REPORT_LIMIT)[0] == observed_raw,
                 "complete first observed mismatch retained before materialization")
        index = row["original_git_process_index"]
        need(type(index) is int and 0 <= index < len(process_records), "fixed actual Git process index")
        process = process_records[index]
        canonical_raw, canonical = read_bytes(Path(process["stdout"]["path"]), STREAM_LIMIT)
        directory = source if not prefix else source / relative(prefix)
        need(process["argv"] == ["/usr/bin/git", "cat-file", "blob", row["expected_git_blob"]]
             and process["cwd"] == str(directory) and process["stage"] == "complete-source-before"
             and process["timeout_seconds"] == 120 and process["returncode"] == 0
             and process["fully_waited"] is True and process["timed_out"] is False
             and process["stream_limit_exceeded"] is False and process["process_group_cleanup"] is False
             and canonical == process["stdout"] == row["canonical_process_stdout"]
             and simple(canonical) == row["canonical_blob"]
             and canonical["blob_sha"] == row["expected_git_blob"],
             "entire stopped canonical Git object and original command")
        target = directory / relative(name)
        current = file_fact(target, FILE_LIMIT)
        need(simple(current) == row["canonical_blob"] == simple(row["materialized_worktree"])
             and row["original_worktree"]["path"] == str(target)
             and row["materialized_worktree"]["path"] == str(target)
             and bool(current["stat"]["st_mode"] & 0o111) == (row["mode"] == "100755")
             and row["crlf_to_lf_only"] == (original_raw.replace(b"\r\n", b"\n") == canonical_raw),
             "whole final tracked source identity and complete observed byte relation")
    return dict(report=summary_fact, complete_materialized_files=len(seen),
                complete_original_worktree_and_canonical_Git_bytes_read=True)


def collect_source(supervisor, source, spec, upstream_files, *, canonicalize=False):
    queue = [("", spec["commit"], spec["repository"])]
    repositories = []
    total = 0
    count = 0
    seen = set()
    while queue:
        supervisor.check()
        prefix, expected_commit, url = queue.pop(0)
        need(prefix not in seen and len(seen) < 512, "bounded unique recursive repositories")
        seen.add(prefix)
        directory = source if not prefix else source / relative(prefix)
        need(directory.is_dir() and not directory.is_symlink(), "materialized recursive source directory")
        head = supervisor.command(["/usr/bin/git", "rev-parse", "HEAD"], directory, 120).decode().strip()
        need(head == expected_commit, "every checkout matches its exact parent Gitlink")
        commit = supervisor.command(["/usr/bin/git", "cat-file", "commit", head], directory, 120)
        need(identity(commit, "commit")["blob_sha"] == head, "whole original Git commit object")
        first = commit.splitlines()[0].decode()
        need(re.fullmatch(r"tree [0-9a-f]{40}", first), "commit root tree field")
        expected_tree = first[5:]
        raw = supervisor.command(["/usr/bin/git", "ls-tree", "-r", "-z", "--full-tree", head],
                                 directory, 180)
        entries = parse_tree(raw)
        tree, trees = tree_identity(entries)
        need(tree == expected_tree, "whole recursive Git tree reconstructed from all entries")
        urls = module_urls(directory, entries)
        files = []
        for row in entries:
            supervisor.check()
            if row["mode"] == "160000":
                nested = row["path"] if not prefix else prefix + "/" + row["path"]
                need(len(PurePosixPath(nested).parts) <= 32, "bounded submodule nesting")
                queue.append((nested, row["object"], urls[row["path"]]))
                continue
            path = directory / relative(row["path"])
            fact = file_fact(path, FILE_LIMIT, row["mode"] == "120000")
            if canonicalize and fact["blob_sha"] != row["object"]:
                fact = materialize_checkout_blob(supervisor, source, directory, prefix, head, row, path, fact)
            need(fact["blob_sha"] == row["object"], "every complete worktree blob matches Git")
            if row["mode"] != "120000":
                need(bool(fact["stat"]["st_mode"] & 0o111) == (row["mode"] == "100755"),
                     "canonical executable mode")
            total += fact["bytes"]
            count += 1
            need(total <= SOURCE_LIMIT and count <= 1000000, "complete source population and byte budget")
            files.append(dict(relative=row["path"], mode=row["mode"], fact=fact))
        if not prefix:
            need(tree == spec["tree"], "exact frozen upstream root")
            for name, expected in spec["subtree_roots"].items():
                need(trees[name] == expected, "frozen subtree " + name)
            direct = sorted((dict(path=row["path"], commit=row["object"])
                             for row in entries if row["mode"] == "160000"),
                            key=lambda row: row["path"])
            need(direct == spec["direct_gitlinks"], "all 36 original direct Gitlinks")
            by_path = {row["relative"]: row for row in files}
            for name, expected in spec["fixed_source_blobs"].items():
                need(by_path[name]["fact"]["blob_sha"] == expected, "frozen inventory source blob " + name)
            for expected in spec["subtree_counts"]:
                items = [row for row in entries if row["path"].startswith(expected["path"] + "/")]
                need(sum(row["mode"] != "160000" for row in items) == expected["blobs"]
                     and sum(row["mode"] == "160000" for row in items) == expected["gitlinks"],
                     "complete frozen subtree population " + expected["path"])
            for fixture in upstream_files:
                need(simple(by_path[fixture["upstream_path"]]["fact"]) == simple(fixture["pin"]),
                     "complete official build source fixture")
        repositories.append(dict(relative=prefix, url=url, commit=head, tree=tree,
                                 commit_object_hex=commit.hex(), entries=entries,
                                 files=files, submodule_urls=urls))
    return dict(schema="heptatorch.frozen-pytorch-source.complete-snapshot.v1",
                root_commit=spec["commit"], root_tree=spec["tree"],
                repository_count=len(repositories), complete_file_count=count,
                complete_file_bytes=total, repositories=repositories)

def semantic_source(snapshot):
    return dict(root_commit=snapshot["root_commit"], root_tree=snapshot["root_tree"],
                repository_count=snapshot["repository_count"],
                complete_file_count=snapshot["complete_file_count"],
                complete_file_bytes=snapshot["complete_file_bytes"],
                repositories=[
                    dict(relative=repo["relative"], url=repo["url"], commit=repo["commit"],
                         tree=repo["tree"], commit_object_hex=repo["commit_object_hex"],
                         entries=repo["entries"], submodule_urls=repo["submodule_urls"],
                         files=[dict(relative=row["relative"], mode=row["mode"],
                                     identity=simple(row["fact"])) for row in repo["files"]])
                    for repo in snapshot["repositories"]])

def write_source_archive(source, snapshot, output, supervisor):
    target = output / "source-tracked-complete.tar.gz"
    records = {}
    for repo in snapshot["repositories"]:
        for row in repo["files"]:
            name = row["relative"] if not repo["relative"] else repo["relative"] + "/" + row["relative"]
            need(name not in records, "archive includes each recursive source exactly once")
            records[name] = row
    with target.open("xb") as original, gzip.GzipFile(filename="", mode="wb", fileobj=original,
                                                     compresslevel=1, mtime=0) as compressed:
        with tarfile.open(fileobj=compressed, mode="w|", format=tarfile.PAX_FORMAT) as archive:
            for name in sorted(records):
                supervisor.check()
                row = records[name]
                info = tarfile.TarInfo(name)
                info.uid = info.gid = 0
                info.uname = info.gname = ""
                info.mtime = 0
                path = source / relative(name)
                if row["mode"] == "120000":
                    info.type = tarfile.SYMTYPE
                    info.mode = 0o777
                    info.linkname = os.readlink(path)
                    archive.addfile(info)
                else:
                    info.type = tarfile.REGTYPE
                    info.mode = 0o755 if row["mode"] == "100755" else 0o644
                    info.size = row["fact"]["bytes"]
                    with path.open("rb") as handle:
                        archive.addfile(info, handle)
                need(original.tell() <= ARCHIVE_LIMIT, "complete canonical source archive budget")
    return file_fact(target, ARCHIVE_LIMIT)

def archive_readback(path, snapshot):
    expected = {}
    for repo in snapshot["repositories"]:
        for row in repo["files"]:
            name = row["relative"] if not repo["relative"] else repo["relative"] + "/" + row["relative"]
            expected[name] = row
    seen = set()
    with tarfile.open(path, "r|gz") as archive:
        for member in archive:
            need(member.name in expected and member.name not in seen, "complete exact source archive members")
            seen.add(member.name)
            row = expected[member.name]
            if row["mode"] == "120000":
                need(member.issym(), "original canonical symlink in archive")
                actual = identity(os.fsencode(member.linkname))
            else:
                need(member.isfile() and member.size == row["fact"]["bytes"],
                     "whole canonical regular source member")
                handle = archive.extractfile(member)
                sha1 = hashlib.sha1(b"blob " + str(member.size).encode() + b"\0", usedforsecurity=False)
                sha256 = hashlib.sha256()
                total = 0
                while True:
                    raw = handle.read(1 << 20)
                    if not raw:
                        break
                    total += len(raw)
                    sha1.update(raw)
                    sha256.update(raw)
                actual = dict(blob_sha=sha1.hexdigest(), bytes=total, sha256=sha256.hexdigest())
            need(actual == simple(row["fact"]), "whole archived source three identities")
    need(seen == set(expected), "no absent source member")
    return dict(complete_members=len(seen), complete_bytes=snapshot["complete_file_bytes"])

def wheel_details(path, include_members=True):
    fact = file_fact(path, 4 << 30)
    entries = []
    metadata = []
    seen = set()
    payload = 0
    with zipfile.ZipFile(path) as archive:
        for info in archive.infolist():
            name = info.filename[:-1] if info.is_dir() else info.filename
            relative(name)
            need(name not in seen, "unique complete wheel path")
            seen.add(name)
            need(info.file_size <= FILE_LIMIT, "whole wheel member bound")
            payload += info.file_size
            need(payload <= SOURCE_LIMIT, "whole wheel payload budget")
            if info.is_dir():
                need(info.file_size == 0, "wheel directory has no payload")
                continue
            sha1 = hashlib.sha1(b"blob " + str(info.file_size).encode() + b"\0", usedforsecurity=False)
            sha256 = hashlib.sha256()
            count = 0
            collect = name.endswith(".dist-info/METADATA") or name.endswith(".dist-info/WHEEL")
            body = bytearray()
            with archive.open(info) as member:
                while True:
                    raw = member.read(1 << 20)
                    if not raw:
                        break
                    count += len(raw)
                    sha1.update(raw)
                    sha256.update(raw)
                    if collect:
                        need(len(body) + len(raw) <= (4 << 20), "whole package metadata bound")
                        body.extend(raw)
            need(count == info.file_size, "complete CRC-checked wheel member")
            pin = dict(blob_sha=sha1.hexdigest(), bytes=count, sha256=sha256.hexdigest())
            if include_members:
                entries.append(dict(path=name, **pin, crc32=info.CRC,
                                    compressed_bytes=info.compress_size,
                                    external_attributes=info.external_attr))
            if name.count("/") == 1 and name.endswith(".dist-info/METADATA"):
                parsed = email.message_from_bytes(bytes(body))
                metadata.append(dict(path=name, name=parsed["Name"], version=parsed["Version"],
                                     requires_dist=parsed.get_all("Requires-Dist", []),
                                     requires_python=parsed["Requires-Python"],
                                     raw_utf8=bytes(body).decode("utf-8"), **pin))
    need(len(metadata) == 1 and metadata[0]["name"] and metadata[0]["version"],
         "one complete wheel distribution metadata")
    need(file_fact(path, 4 << 30) == fact, "wheel stable after every member")
    return dict(file=fact, metadata=metadata[0], complete_member_count=len(seen),
                complete_payload_bytes=payload, members=entries)

def freeze_dependencies(directory, requirements, output):
    wheels = sorted(directory.glob("*.whl"))
    need(wheels and all(path.is_file() and not path.is_symlink() for path in wheels),
         "complete downloaded dependency wheels")
    need(set(directory.iterdir()) == set(wheels), "only complete wheels in download directory")
    records = [wheel_details(path, include_members=False) for path in wheels]
    by_name = {}
    for row in records:
        name = canonical_name(row["metadata"]["name"])
        need(name not in by_name and name != "torch", "one version per dependency; no downloaded Torch wheel")
        by_name[name] = row
    for expected in requirements:
        name, version = expected.split("==")
        need(by_name[canonical_name(name)]["metadata"]["version"] == version, "exact direct dependency version")
    lines = ["%s==%s --hash=sha256:%s" % (
        row["metadata"]["name"], row["metadata"]["version"], row["file"]["sha256"])
             for _, row in sorted(by_name.items())]
    lock = ("\n".join(lines) + "\n").encode()
    (output / "dependencies.lock").write_bytes(lock)
    runtime_names = {"pip", "setuptools", "filelock", "typing-extensions", "sympy",
                     "networkx", "jinja2", "fsspec", "numpy", "intel-openmp"}
    need(runtime_names <= set(by_name), "complete frozen runtime dependency roots")
    # A conservative name closure over already acquired wheels. Original PEP508
    # markers/specifiers remain enforced by pip --require-hashes and pip check.
    pending = list(runtime_names)
    while pending:
        name = pending.pop()
        for requirement in by_name[name]["metadata"]["requires_dist"]:
            match = re.match(r"\s*([A-Za-z0-9][A-Za-z0-9_.-]*)", requirement)
            need(match is not None, "dependency metadata starts with a distribution name")
            dependency = canonical_name(match.group(1))
            if dependency in by_name and dependency not in runtime_names:
                runtime_names.add(dependency)
                pending.append(dependency)
    runtime = ["%s==%s --hash=sha256:%s" % (
        by_name[name]["metadata"]["name"], by_name[name]["metadata"]["version"],
        by_name[name]["file"]["sha256"]) for name in sorted(runtime_names)]
    (output / "runtime-dependencies.lock").write_bytes(("\n".join(runtime) + "\n").encode())
    return dict(schema="heptatorch.frozen-pytorch-source.dependencies.v1",
                identity_scope="Actual complete wheels resolved once; frozen before offline installation",
                direct_requirements=requirements, complete_wheels=records,
                dependencies_lock=file_fact(output / "dependencies.lock"),
                runtime_lock=file_fact(output / "runtime-dependencies.lock"),
                runtime_distribution_names=sorted(runtime_names),
                dependency_versions_pinned_before_acquisition=False,
                direct_versions_pinned_before_acquisition=True,
                transitive_versions_and_all_hashes_frozen_before_build=True)

def installed_wheel_files(wheel, environment):
    site = environment / "lib/python3.12/site-packages"
    need(site.is_dir(), "exact CPython3.12 installed site-packages")
    facts = {}
    rewritten = []
    for row in wheel["members"]:
        path = row["path"]
        if path.endswith(".dist-info/RECORD"):
            actual = file_fact(site / relative(path))
            rewritten.append(dict(path=path, reason="pip installed RECORD includes generated entry points",
                                  wheel=simple(row), installed=actual))
            continue
        need(".data/" not in path, "this fixed source wheel uses the audited package-root layout")
        actual = file_fact(site / relative(path), FILE_LIMIT)
        need(simple(actual) == simple(row), "every installed canonical wheel member is byte-identical")
        facts[path] = actual
    need(len(rewritten) == 1, "one original wheel RECORD relocation")
    for required in ("torch/__init__.py", "torch/version.py"):
        need(required in facts, "complete installed Torch identity member")
    return dict(complete_compared_members=len(facts), files=facts, installer_rewritten=rewritten)

def read_snapshot_files(snapshot, source):
    total = 0
    count = 0
    for repo in snapshot["repositories"]:
        commit = bytes.fromhex(repo["commit_object_hex"])
        need(identity(commit, "commit")["blob_sha"] == repo["commit"],
             "stopped complete Git commit object")
        need(commit.splitlines()[0].decode() == "tree " + repo["tree"], "stopped commit tree binding")
        root, _ = tree_identity(repo["entries"])
        need(root == repo["tree"], "stopped complete Git tree reconstruction")
        expected = {row["path"]: row for row in repo["entries"] if row["mode"] != "160000"}
        need(set(expected) == {row["relative"] for row in repo["files"]}, "complete stopped source roster")
        for row in repo["files"]:
            path = source / repo["relative"] / row["relative"]
            actual = file_fact(path, FILE_LIMIT, row["mode"] == "120000")
            need(actual == row["fact"] and actual["blob_sha"] == expected[row["relative"]]["object"],
                 "stopped whole source file and nine physical fields")
            count += 1
            total += actual["bytes"]
    need(count == snapshot["complete_file_count"] and total == snapshot["complete_file_bytes"],
         "stopped complete source census")

def cache_values(raw):
    result = {}
    for line in raw.decode("utf-8").splitlines():
        if not line or line.startswith(("#", "//")):
            continue
        if "=" not in line or ":" not in line.split("=", 1)[0]:
            continue
        header, value = line.split("=", 1)
        name, kind = header.split(":", 1)
        need(name not in result, "one complete CMake cache value")
        result[name] = dict(type=kind, value=value)
    return result

def verify_cache(raw, expected):
    values = cache_values(raw)
    for name, wanted in expected.items():
        need(name in values, "actual configured CMake option " + name)
        value = values[name]["value"]
        if wanted is True:
            need(value.upper() in ("ON", "YES", "TRUE", "1"), "actual enabled CPU option " + name)
        elif wanted is False:
            need(value.upper() in ("OFF", "NO", "FALSE", "0"), "actual disabled accelerator/test option " + name)
        else:
            need(value == wanted, "actual exact build option " + name)
    return values

def retain_build_files(source, output):
    result = {}
    for name in ("CMakeCache.txt", "build.ninja", "compile_commands.json",
                 "CMakeFiles/CMakeConfigureLog.yaml"):
        original = source / "build" / name
        if original.is_file():
            destination = output / "build-records" / name
            destination.parent.mkdir(parents=True, exist_ok=True)
            original_fact = file_fact(original, REPORT_LIMIT)
            shutil.copyfile(original, destination)
            fact = file_fact(destination, REPORT_LIMIT)
            need(simple(original_fact) == simple(fact), "whole build record retained")
            result[name] = fact
    return result

def retained_files(output):
    rows = []
    for directory, directories, filenames in os.walk(output, followlinks=False):
        relative_directory = Path(directory).relative_to(output)
        if relative_directory == Path("."):
            directories[:] = [name for name in directories if name != "work"]
        for name in directories:
            need(not (Path(directory) / name).is_symlink(), "retained directory is physical")
        for name in sorted(filenames):
            path = Path(directory) / name
            rel = str(path.relative_to(output))
            if rel in ("REPORT.json", "READBACK.json", "READBACK-FAILURE.json", "console-index.json"):
                continue
            rows.append(dict(relative=rel, fact=file_fact(path, ARCHIVE_LIMIT)))
    return sorted(rows, key=lambda row: row["relative"])

def stopped_processes(report):
    records = []
    for expected in report["processes"]:
        raw, fact = read_bytes(expected["receipt"], 2 << 20)
        row = decode(raw)
        need(row == expected, "whole original process receipt")
        need(row["fully_waited"] is True, "every launched child was waited")
        for field in ("stdout", "stderr"):
            need(file_fact(row[field]["path"], STREAM_LIMIT + (64 << 20)) == row[field],
                 "all original complete child streams and nine fields")
        records.append(dict(receipt=fact, value=row))
    return records

def read_complete(repository, value, input_pin, facts, output):
    raw, report_fact = read_bytes(output / "REPORT.json", REPORT_LIMIT)
    report = decode(raw)
    need(report["schema"] == SCHEMA and report["input"] == simple(input_pin),
         "original build report and fixed input")
    need(report["context"] == context(repository, output, "read"), "same actual job and checkout")
    need(report["fixed_inputs"] == facts, "all original fixed input identities and physical fields")
    records = stopped_processes(report)
    observed = retained_files(output)
    need(observed == report["retained_files"], "all retained original outputs and complete bytes")
    if report["status"] != PASS:
        return dict(schema="heptatorch.frozen-pytorch-source.stopped.v1",
                    status="PASS_COMPLETE_STOPPED_FAILED_SOURCE_BUILD_RETENTION",
                    original_report=dict(fact=report_fact, value=report),
                    complete_process_count=len(records), original_error=report["error"],
                    exact_source_oracle_qualification=False,
                    native_numeric_qualification=False, full_PyTorch_qualification=False)
    critical = report["critical_processes"]
    need(len(set(critical.values())) == len(critical), "unique actual critical process bindings")
    for name, index in critical.items():
        need(type(index) is int and 0 <= index < len(report["processes"]), "complete critical receipt index")
    for name in ("git-fetch", "submodule-checkout", "cpu-build", "offline-source-wheel", "installed-identity"):
        row = report["processes"][critical[name]]
        need(row["spawned"] is True and row["returncode"] == 0 and row["timed_out"] is False
             and row["process_group_cleanup"] is False, "successful fixed process role " + name)
    fetch = report["processes"][critical["git-fetch"]]
    need(fetch["argv"] == ["/usr/bin/git", "fetch", "--depth=1", "--no-tags", "origin",
                           value["source"]["commit"]], "exact source fetched, no tag or alternate commit")
    build = report["processes"][critical["cpu-build"]]
    need(build["argv"] == [str(output / "work/build-environment/bin/python"), "-I", "-m", "build",
                           "--wheel", "--no-isolation", "--outdir", str(output / "wheels"),
                           str(output / "work/source")]
         and build["cwd"] == str(output / "work/source")
         and build["timeout_seconds"] == value["budgets"]["build_seconds"]
         and build["environment"] == report["build_environment"], "complete original wheel build command")
    before = decode(read_bytes(output / "source-before.json", REPORT_LIMIT)[0])
    after = decode(read_bytes(output / "source-after.json", REPORT_LIMIT)[0])
    need(semantic_source(before) == semantic_source(after), "all canonical sources unchanged by compilation")
    read_snapshot_files(after, output / "work/source")
    need(read_checkout_materializations(output, after, report["processes"]) == report["source_materializations"],
         "all original checkout differences and exact Git materializations independently read")
    archived = archive_readback(output / "source-tracked-complete.tar.gz", before)
    wheel = decode(read_bytes(output / "wheel.json", REPORT_LIMIT)[0])
    actual_wheel = wheel_details(wheel["file"]["path"])
    need(actual_wheel == wheel, "complete stopped built wheel and all CRC-checked members")
    installed = installed_wheel_files(wheel, output / "work/installed")
    need(installed == decode(read_bytes(output / "installed-files.json", REPORT_LIMIT)[0]),
         "whole stopped installed payload")
    probe = decode(read_bytes(output / "identity.json", REPORT_LIMIT)[0])
    need(probe["status"] == "PASS_EXACT_FROZEN_COMMIT_CPU_IDENTITY_ONLY"
         and probe["actual_Torch_executed"] is True
         and probe["version"]["git_version"] == value["source"]["commit"]
         and probe["version"]["version"] == value["build_version"],
         "actual exact frozen commit identity")
    need(all(probe["version"][key] is None for key in ("cuda", "hip", "rocm", "xpu")),
         "stopped CPU backend identity")
    child = report["processes"][critical["installed-identity"]]
    need(probe["process"]["pid"] == child["pid"], "original actual identity child")
    request_raw, request_fact = read_bytes(output / "identity-request.json", 1 << 20)
    need(probe["request"] == request_fact, "complete original identity request")
    request = decode(request_raw)
    need(request["context"] == report["context"] and request["source_commit"] == value["source"]["commit"]
         and request["build_version"] == value["build_version"]
         and request["wheel"] == wheel["file"], "exact source/wheel/job identity binding")
    need(child["argv"] == [str(output / "work/installed/bin/python"), "-I", "-B",
                           str(repository / value["programs"]["probe"]["path"]),
                           "--request", str(output / "identity-request.json"),
                           "--request-sha256", request_fact["sha256"],
                           "--output", str(output / "identity.json")], "exact identity child command")
    for path in probe["files"].values():
        need(file_fact(path["path"], FILE_LIMIT) == path, "whole imported identity file")
    import_origins = read_private_import_origins(probe, installed, output / "work/installed",
                                                value["private_import_origins"])
    cache, _ = read_bytes(output / "build-records/CMakeCache.txt", REPORT_LIMIT)
    verify_cache(cache, value["cmake_expected"])
    need(report["source_archive"] == file_fact(output / "source-tracked-complete.tar.gz", ARCHIVE_LIMIT),
         "complete stopped source archive")
    return dict(schema="heptatorch.frozen-pytorch-source.stopped.v1",
                status="PASS_COMPLETE_EXACT_FROZEN_CPU_SOURCE_BUILD_READBACK",
                original_report=dict(fact=report_fact, value=report),
                complete_process_count=len(records), archive=archived,
                source=dict(commit=after["root_commit"], tree=after["root_tree"],
                            repositories=after["repository_count"], files=after["complete_file_count"],
                            bytes=after["complete_file_bytes"]),
                complete_built_wheel=wheel["file"], installed_members=installed["complete_compared_members"],
                identity=probe["version"], private_import_origins=import_origins,
                actual_Torch_executed=True,
                exact_source_oracle_qualification=True, actual_HIA=False,
                native_numeric_qualification=False, full_PyTorch_qualification=False)

def read_private_import_origins(probe, installed, environment, contract):
    need(contract["schema"] == "heptatorch.frozen-pytorch.private-import-origins.v1"
         and contract["source_commit"] == probe["version"]["git_version"],
         "fixed private import contract and exact source identity")
    need(probe["import_origin_contract"] == contract
         and probe["import_origin_scan_complete"] is True,
         "complete original private namespace inspection")
    owners = probe["import_origin_owner_files"]
    need(set(owners) == set(contract["source_files"]), "exact frozen namespace owner population")
    site = environment / "lib/python3.12/site-packages"
    for name, descriptor in contract["source_files"].items():
        relative_name = descriptor["relative"]
        expected = installed["files"][relative_name]
        need(owners[name] == expected
             and expected["path"] == str(site / relative_name)
             and simple(expected) == descriptor["identity"]
             and file_fact(expected["path"], 1 << 20) == expected,
             "whole stopped namespace owner and installed wheel membership: " + name)
    synthetic = probe["synthetic_torch_modules"]
    need(set(synthetic) == set(contract["synthetic_namespaces"]),
         "exact complete synthetic namespace population")
    for name, spec in contract["synthetic_namespaces"].items():
        expected = dict(owner=spec["owner"], class_name=spec["class_name"],
                        export_name=spec["export_name"], torch_attribute=spec["torch_attribute"],
                        sentinel=spec["sentinel"], owner_file=owners[spec["owner"]],
                        exact_registered_object=True, exact_owner_class=True,
                        class_filename_sentinel=True, no_physical_loader_origin=True)
        need(synthetic[name] == expected, "complete stopped synthetic namespace origin: " + name)
    imported = probe["imported_torch_modules"]
    need(isinstance(imported, dict) and set(owners) <= set(imported),
         "all frozen physical owner modules remain in the ordinary import roster")
    for name, location in imported.items():
        need((name == "torch" or name.startswith("torch.")) and name not in synthetic,
             "ordinary and synthetic namespace populations are distinct")
        path = Path(location)
        need(path.is_absolute() and path.resolve() == path and path.is_relative_to(site),
             "every ordinary imported Torch file is privately installed: " + name)
        relative_name = str(path.relative_to(site))
        need(relative_name in installed["files"]
             and installed["files"][relative_name]["path"] == location,
             "every ordinary imported Torch file belongs to the whole verified wheel: " + name)
    for name, role in (("torch", "torch_init"), ("torch._C", "torch_extension"),
                       ("torch.version", "torch_version")):
        need(imported[name] == probe["files"][role]["path"],
             "ordinary import roster retains each original identity file: " + name)
    return dict(ordinary_modules=len(imported), synthetic_namespaces=len(synthetic),
                whole_frozen_owner_files=len(owners), every_ordinary_file_in_complete_wheel=True)

def clean_environment(output):
    cache = output / "work/cache"
    cache.mkdir(parents=True)
    env = dict(PATH="/usr/bin:/bin", HOME=os.environ["HOME"], LANG="C.UTF-8", LC_ALL="C.UTF-8",
               PYTHONNOUSERSITE="1", PYTHONDONTWRITEBYTECODE="1",
               PIP_DISABLE_PIP_VERSION_CHECK="1", PIP_NO_CACHE_DIR="1",
               PIP_CONFIG_FILE="/dev/null", PIP_NO_INPUT="1",
               GIT_TERMINAL_PROMPT="0", GIT_CONFIG_NOSYSTEM="1",
               GIT_CONFIG_GLOBAL="/dev/null", GIT_CONFIG_SYSTEM="/dev/null",
               XDG_CACHE_HOME=str(cache), OMP_NUM_THREADS="1", MKL_NUM_THREADS="1",
               TORCHINDUCTOR_CACHE_DIR=str(cache / "torchinductor"))
    git_config = [("core.autocrlf", "false"), ("gc.auto", "0"), ("maintenance.auto", "false"),
                  ("protocol.file.allow", "never"), ("protocol.ssh.allow", "never"),
                  ("protocol.git.allow", "never")]
    env["GIT_CONFIG_COUNT"] = str(len(git_config))
    for index, (key, value) in enumerate(git_config):
        env["GIT_CONFIG_KEY_" + str(index)] = key
        env["GIT_CONFIG_VALUE_" + str(index)] = value
    return env

def resources(output):
    disk = shutil.disk_usage(output)
    mem = Path("/proc/meminfo").read_text()
    match = re.search(r"^MemTotal:\s+([0-9]+)\s+kB$", mem, re.MULTILINE)
    need(match is not None, "actual Linux memory record")
    return dict(disk=dict(total=disk.total, used=disk.used, free=disk.free),
                memory_bytes=int(match.group(1)) * 1024, cpu_count=os.cpu_count(),
                platform=platform.platform(), machine=platform.machine(),
                python_version=sys.version, executable=sys.executable)

def run(repository, value, input_pin, facts, output, job):
    output.mkdir()
    (output / "work").mkdir()
    env = clean_environment(output)
    supervisor = Supervisor(output, time.monotonic() + value["budgets"]["parent_seconds"], env)
    result = dict(schema=SCHEMA, status="FAIL_EXACT_FROZEN_SOURCE_CPU_BUILD",
                  input=simple(input_pin), context=job, repository=str(repository), output=str(output),
                  fixed_inputs=facts, source_contract=value["source"], build_version=value["build_version"],
                  actual_CPU_compilation=False, actual_Torch_executed=False,
                  actual_HIA=False, native_numeric_qualification=False, full_PyTorch_qualification=False,
                  original_oracle_unchanged=True, source_commits_equated=False,
                  cross_run_binary_reproducibility_claimed=False, hermetic_build_claimed=False)
    source = output / "work/source"
    build_environment = output / "work/build-environment"
    installed = output / "work/installed"
    acquisition = output / "dependency-wheels"
    wheels = output / "wheels"
    roles = {}
    def invoke(role, argv, cwd, seconds, environment=None):
        need(role not in roles, "unique critical process role")
        roles[role] = len(supervisor.records)
        return supervisor.command(argv, cwd, seconds, environment)
    try:
        need(sys.version_info[:2] == (3, 12) and sys.platform == "linux"
             and platform.machine() == "x86_64", "actual CPython3.12/Linux/x86_64 builder")
        result["initial_resources"] = resources(output)
        need(result["initial_resources"]["memory_bytes"] >= (8 << 30), "at least 8GiB actual host memory")
        need(result["initial_resources"]["disk"]["free"] >= (12 << 30),
             "at least 12GiB actual free storage before source acquisition")
        supervisor.start_stage("toolchain", 300)
        tools = {}
        for role, path in (("git", "/usr/bin/git"), ("gcc", "/usr/bin/gcc"),
                           ("gxx", "/usr/bin/g++"), ("python", "/usr/bin/python3.12")):
            resolved = Path(path).resolve()
            fact = file_fact(resolved, FILE_LIMIT)
            version = invoke(role + "-version", [path, "--version"], repository, 60).decode("utf-8")
            tools[role] = dict(requested_path=path, file=fact, complete_version_stdout=version)
        result["toolchain"] = tools
        checkout = invoke("project-head", ["/usr/bin/git", "rev-parse", "HEAD"], repository, 60).decode().strip()
        need(checkout == job["GITHUB_SHA"], "actual source producer checkout equals job HEAD")
        supervisor.start_stage("source-acquisition", value["budgets"]["source_seconds"])
        source.mkdir()
        invoke("git-init", ["/usr/bin/git", "init"], source, 120)
        invoke("git-origin", ["/usr/bin/git", "remote", "add", "origin", value["source"]["repository"]],
               source, 120)
        invoke("git-fetch", ["/usr/bin/git", "fetch", "--depth=1", "--no-tags", "origin",
                             value["source"]["commit"]], source, 1200)
        invoke("git-checkout", ["/usr/bin/git", "checkout", "--detach", value["source"]["commit"]],
               source, 600)
        invoke("submodule-sync", ["/usr/bin/git", "submodule", "sync", "--recursive"], source, 120)
        invoke("submodule-checkout",
               ["/usr/bin/git", "submodule", "update", "--init", "--recursive",
                "--checkout", "--depth=1", "--jobs=2"], source, value["budgets"]["source_seconds"])
        supervisor.start_stage("complete-source-before", value["budgets"]["source_check_seconds"])
        supervisor.checkout_materializations = []
        before = collect_source(supervisor, source, value["source"], value["upstream_files"], canonicalize=True)
        save(output / "checkout-materialization.json",
             dict(schema="heptatorch.frozen-source.canonical-materializations.v1",
                  complete_source_inventory_finished=True,
                  records=supervisor.checkout_materializations,
                  materialized_files=len(supervisor.checkout_materializations),
                  actual_CPU_compilation=False, exact_source_oracle_qualification=False))
        result["source_materializations"] = read_checkout_materializations(output, before, supervisor.records)
        save(output / "source-before.json", before)
        archive = write_source_archive(source, before, output, supervisor)
        need(archive_readback(archive["path"], before)["complete_members"] == before["complete_file_count"],
             "all archived original sources independently re-read")
        result["source_archive"] = archive
        save(output / "source-summary.json",
             dict(commit=before["root_commit"], tree=before["root_tree"],
                  repository_count=before["repository_count"], files=before["complete_file_count"],
                  bytes=before["complete_file_bytes"], source_archive=archive,
                  previous_wheel_commit=value["source"]["previous_wheel_commit"],
                  source_commits_equated=False))
        supervisor.start_stage("dependencies", value["budgets"]["dependency_seconds"])
        invoke("build-venv", ["/usr/bin/python3.12", "-I", "-m", "venv", str(build_environment)],
               output, 180)
        acquisition.mkdir()
        requirements = output / "build-requirements.txt"
        requirements.write_text("\n".join(value["requirements"]) + "\n")
        python = build_environment / "bin/python"
        invoke("dependency-download",
               [str(python), "-I", "-m", "pip", "download", "--only-binary=:all:",
                "--index-url", "https://pypi.org/simple", "--retries=0", "--timeout=60",
                "--dest", str(acquisition),
                "--requirement", str(requirements)], output, value["budgets"]["dependency_seconds"])
        dependencies = freeze_dependencies(acquisition, value["requirements"], output)
        save(output / "dependencies.json", dependencies)
        invoke("offline-build-dependencies",
               [str(python), "-I", "-m", "pip", "install", "--no-index",
                "--find-links", str(acquisition), "--require-hashes", "--no-compile",
                "--report", str(output / "build-dependency-install.json"),
                "--requirement", str(output / "dependencies.lock")], output, 600)
        invoke("build-dependency-check", [str(python), "-I", "-m", "pip", "check"], output, 120)
        build_env = dict(env)
        build_env.update(value["build_environment"])
        build_env.update(PATH=str(build_environment / "bin") + ":/usr/bin:/bin",
                         VIRTUAL_ENV=str(build_environment), CMAKE_PREFIX_PATH=str(build_environment),
                         MKLROOT=str(build_environment),
                         LD_LIBRARY_PATH=str(build_environment / "lib"),
                         PYTORCH_BUILD_VERSION=value["build_version"], PYTORCH_BUILD_NUMBER="1",
                         PIP_NO_INDEX="1")
        result["build_environment"] = build_env
        result["pre_build_resources"] = resources(output)
        need(result["pre_build_resources"]["disk"]["free"] >= (8 << 30),
             "at least 8GiB actual free storage before compilation")
        wheels.mkdir()
        supervisor.start_stage("cpu-compilation", value["budgets"]["build_seconds"])
        result["actual_CPU_compilation"] = None
        invoke("cpu-build", [str(python), "-I", "-m", "build", "--wheel", "--no-isolation",
                              "--outdir", str(wheels), str(source)], source,
               value["budgets"]["build_seconds"], build_env)
        result["actual_CPU_compilation"] = True
        result["build_records"] = retain_build_files(source, output)
        need("CMakeCache.txt" in result["build_records"], "complete actual CMake configuration")
        cache, _ = read_bytes(output / "build-records/CMakeCache.txt", REPORT_LIMIT)
        verify_cache(cache, value["cmake_expected"])
        supervisor.start_stage("complete-source-after", value["budgets"]["source_check_seconds"])
        after = collect_source(supervisor, source, value["source"], value["upstream_files"])
        save(output / "source-after.json", after)
        need(semantic_source(before) == semantic_source(after),
             "every original source, subtree and recursive submodule unchanged after build")
        candidates = sorted(wheels.glob("*.whl"))
        need(len(candidates) == 1 and set(wheels.iterdir()) == set(candidates), "one complete newly built wheel")
        wheel = wheel_details(candidates[0])
        need(canonical_name(wheel["metadata"]["name"]) == "torch"
             and wheel["metadata"]["version"] == value["build_version"], "distinct exact source wheel metadata")
        save(output / "wheel.json", wheel)
        save(output / "wheel-summary.json",
             {key: wheel[key] for key in ("file", "metadata", "complete_member_count", "complete_payload_bytes")})
        supervisor.start_stage("fresh-installation", value["budgets"]["install_seconds"])
        invoke("installed-venv", ["/usr/bin/python3.12", "-I", "-m", "venv", str(installed)], output, 180)
        install_python = installed / "bin/python"
        invoke("offline-runtime-dependencies",
               [str(install_python), "-I", "-m", "pip", "install", "--no-index",
                "--find-links", str(acquisition), "--require-hashes", "--no-compile",
                "--report", str(output / "runtime-dependency-install.json"),
                "--requirement", str(output / "runtime-dependencies.lock")], output, 600)
        source_wheel_lock = output / "source-wheel.lock"
        source_wheel_lock.write_text("torch @ " + candidates[0].as_uri() +
                                     " --hash=sha256:" + wheel["file"]["sha256"] + "\n")
        invoke("offline-source-wheel",
               [str(install_python), "-I", "-m", "pip", "install", "--no-index", "--no-deps",
                "--no-compile", "--require-hashes", "--report", str(output / "source-wheel-install.json"),
                "--requirement", str(source_wheel_lock)], output, 300)
        invoke("installed-dependency-check", [str(install_python), "-I", "-m", "pip", "check"], output, 120)
        import_directory = output / "work/import-directory"
        import_directory.mkdir()
        request = dict(schema="heptatorch.frozen-pytorch-source.identity-request.v1",
                       source_commit=value["source"]["commit"], build_version=value["build_version"],
                       environment=str(installed), source=str(source), cwd=str(import_directory),
                       wheel=wheel["file"], context=job)
        request_fact = save(output / "identity-request.json", request)
        probe_env = dict(env)
        probe_env.update(PATH=str(installed / "bin") + ":/usr/bin:/bin", VIRTUAL_ENV=str(installed),
                         LD_LIBRARY_PATH=str(installed / "lib"), PIP_NO_INDEX="1")
        supervisor.start_stage("installed-cpu-identity", value["budgets"]["identity_seconds"])
        result["actual_Torch_executed"] = None
        invoke("installed-identity",
               [str(install_python), "-I", "-B", str(repository / value["programs"]["probe"]["path"]),
                "--request", str(output / "identity-request.json"),
                "--request-sha256", request_fact["sha256"], "--output", str(output / "identity.json")],
               import_directory, value["budgets"]["identity_seconds"], probe_env)
        identity_value = decode(read_bytes(output / "identity.json", REPORT_LIMIT)[0])
        need(identity_value["status"] == "PASS_EXACT_FROZEN_COMMIT_CPU_IDENTITY_ONLY"
             and identity_value["actual_Torch_executed"] is True
             and identity_value["import_origin_scan_complete"] is True
             and identity_value["import_origin_contract"] == value["private_import_origins"],
             "real installed Torch identity report and exact private namespace origins")
        need(identity_value["process"]["pid"] == supervisor.records[roles["installed-identity"]]["pid"],
             "identity came from this exact supervised child")
        result["actual_Torch_executed"] = True
        installed_files = installed_wheel_files(wheel, installed)
        save(output / "installed-files.json", installed_files)
        supervisor.check()
        result.update(status=PASS, complete_source_commit=after["root_commit"],
                      complete_source_tree=after["root_tree"], complete_recursive_repositories=after["repository_count"],
                      complete_source_files=after["complete_file_count"], built_wheel=wheel["file"],
                      installed_identity=identity_value["version"],
                      exact_source_oracle_qualification=True)
    except BaseException as error:
        result["error"] = dict(type=type(error).__name__, message=str(error),
                               traceback=traceback.format_exc(), stage=supervisor.stage)
        save(output / "FAILURE.json", result["error"])
    finally:
        if source.is_dir():
            try:
                result["build_records"] = retain_build_files(source, output)
            except BaseException as error:
                result["build_record_retention_error"] = dict(type=type(error).__name__, message=str(error))
                if result["status"] == PASS:
                    result["status"] = "FAIL_BUILD_RECORD_RETENTION"
                    result["error"] = result["build_record_retention_error"]
        result["critical_processes"] = roles
        result["processes"] = supervisor.records
        if result["status"] != PASS:
            result["exact_source_oracle_qualification"] = False
        result["final_resources"] = resources(output)
        result["retained_files"] = retained_files(output)
        save(output / "REPORT.json", result)
    return result

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("mode", choices=("run", "read"))
    parser.add_argument("--repository", required=True)
    parser.add_argument("--input", required=True)
    parser.add_argument("--input-sha256", required=True)
    parser.add_argument("--output", required=True)
    args = parser.parse_args()
    repository = Path(args.repository).resolve()
    output = plain(args.output)
    value, input_pin, facts = bind(repository, Path(args.input).resolve(), args.input_sha256)
    job = context(repository, output, args.mode)
    if args.mode == "run":
        def interrupted(signum, frame):
            raise InterruptedError("parent received signal " + str(signum))
        signal.signal(signal.SIGTERM, interrupted)
        signal.signal(signal.SIGINT, interrupted)
        result = run(repository, value, input_pin, facts, output, job)
        print(json.dumps(dict(schema=SCHEMA, status=result["status"],
                              actual_CPU_compilation=result["actual_CPU_compilation"],
                              actual_Torch_executed=result["actual_Torch_executed"],
                              report=simple(file_fact(output / "REPORT.json", REPORT_LIMIT))),
                         sort_keys=True))
        return 0 if result["status"] == PASS else 1
    try:
        result = read_complete(repository, value, input_pin, facts, output)
        save(output / "READBACK.json", result)
        print(json.dumps(dict(status=result["status"],
                              original_report=simple(result["original_report"]["fact"]),
                              exact_source_oracle_qualification=result["exact_source_oracle_qualification"]),
                         sort_keys=True))
        return 0
    except BaseException as error:
        failure = dict(status="FAIL_COMPLETE_STOPPED_SOURCE_BUILD_READBACK",
                       error=dict(type=type(error).__name__, message=str(error),
                                  traceback=traceback.format_exc()),
                       exact_source_oracle_qualification=False,
                       native_numeric_qualification=False, full_PyTorch_qualification=False)
        save(output / "READBACK-FAILURE.json", failure)
        print(json.dumps(failure, sort_keys=True))
        return 1

if __name__ == "__main__":
    raise SystemExit(main())
