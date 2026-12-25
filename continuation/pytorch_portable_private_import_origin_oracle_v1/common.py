#!/usr/bin/env python3
"""Physical and Git provenance helpers for the independent portable CPU consumer."""
import contextlib
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import re
import signal
import stat
import sys
import time

REPORT_LIMIT = 512 << 20
FILE_LIMIT = 2 << 30
ARCHIVE_LIMIT = 16 << 30
CONTEXT_KEYS = ("GITHUB_REPOSITORY", "GITHUB_SHA", "GITHUB_REF", "GITHUB_WORKFLOW",
                "GITHUB_JOB", "GITHUB_RUN_ID", "GITHUB_RUN_ATTEMPT",
                "GITHUB_ACTOR", "GITHUB_EVENT_NAME", "GITHUB_SERVER_URL")

def need(ok, message):
    if not ok:
        raise ValueError(message)

def same(left, right):
    if type(left) is not type(right):
        return False
    if type(left) is dict:
        return set(left) == set(right) and all(same(left[k], right[k]) for k in left)
    if type(left) is list:
        return len(left) == len(right) and all(same(a, b) for a, b in zip(left, right))
    return left == right

def encode(value):
    return (json.dumps(value, sort_keys=True, indent=2, ensure_ascii=True, allow_nan=False) + "\n").encode()

def decode(raw):
    def object_pairs(items):
        result = {}
        for name, value in items:
            need(name not in result, "unique complete JSON field")
            result[name] = value
        return result
    return json.loads(raw, object_pairs_hook=object_pairs,
                      parse_constant=lambda value: (_ for _ in ()).throw(ValueError("finite JSON values")))

def identity(raw, kind="blob"):
    return dict(blob_sha=hashlib.sha1(kind.encode() + b" " + str(len(raw)).encode() + b"\0" + raw,
                                    usedforsecurity=False).hexdigest(),
                bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())

def simple(fact):
    return {key: fact[key] for key in ("blob_sha", "bytes", "sha256")}

def fields(st):
    return {name: getattr(st, name) for name in (
        "st_dev", "st_ino", "st_mode", "st_nlink", "st_uid", "st_gid",
        "st_size", "st_mtime_ns", "st_ctime_ns")}

def relative(name):
    need(type(name) is str and name and "\\" not in name, "explicit relative POSIX path")
    path = PurePosixPath(name)
    need(not path.is_absolute() and path.as_posix() == name
         and all(part not in ("", ".", "..") for part in path.parts), "canonical relative path")
    return Path(*path.parts)

def plain(path):
    path = Path(path).absolute()
    for part in (path, *path.parents):
        need(not part.is_symlink(), "physical path without symlink parents")
    return path

def inventory(root):
    root = plain(root)
    need(root.is_dir(), "complete physical directory")
    result = []
    for directory, directories, filenames in os.walk(root, followlinks=False):
        for name in directories:
            need(not (Path(directory) / name).is_symlink(), "physical retained directory")
        for name in filenames:
            path = plain(Path(directory) / name)
            need(path.is_file(), "retained regular file")
            result.append(path.relative_to(root).as_posix())
    need(len(result) == len(set(result)), "unique complete inventory")
    return sorted(result)

class Custody:
    def __init__(self):
        self.facts = {}
        self.reads = []

    def fact(self, path, expected=None, limit=FILE_LIMIT):
        path = plain(path)
        before = fields(path.lstat())
        need(type(limit) is int and 0 <= before["st_size"] <= limit
             and stat.S_ISREG(before["st_mode"]) and before["st_nlink"] == 1,
             "whole single-link regular file within explicit bound")
        h1 = hashlib.sha1(b"blob " + str(before["st_size"]).encode() + b"\0", usedforsecurity=False)
        h2, count = hashlib.sha256(), 0
        with path.open("rb") as handle:
            need(fields(os.fstat(handle.fileno())) == before, "same opened file")
            while True:
                block = handle.read(1 << 20)
                if not block:
                    break
                count += len(block)
                h1.update(block)
                h2.update(block)
            need(fields(os.fstat(handle.fileno())) == before, "whole descriptor stable")
        need(fields(path.lstat()) == before and count == before["st_size"], "whole path and count stable")
        fact = dict(path=str(path), blob_sha=h1.hexdigest(), bytes=count, sha256=h2.hexdigest(), stat=before)
        if expected is not None:
            need(same(simple(fact), simple(expected)), "all three complete fixed content identities")
        old = self.facts.get(str(path))
        need(old is None or same(old, fact), "each current physical input remains unchanged")
        self.facts[str(path)] = fact
        self.reads.append(dict(path=str(path), limit=limit))
        return fact

    def read(self, path, expected=None, limit=REPORT_LIMIT):
        fact = self.fact(path, expected, limit)
        raw = Path(path).read_bytes()
        need(same(identity(raw), simple(fact))
             and same(fields(Path(path).lstat()), fact["stat"]), "complete second read and nine fields")
        return raw

    def stable(self):
        for path, fact in self.facts.items():
            need(same(fields(Path(path).lstat()), fact["stat"]), "all current physical facts remain stable")

    def selected(self, paths):
        return {str(Path(path).absolute()): self.facts[str(Path(path).absolute())]
                for path in sorted(map(str, paths))}

def save(path, value):
    path = plain(path)
    need(not path.exists() and path.parent.is_dir(), "fresh complete JSON report")
    raw = encode(value)
    need(len(raw) <= REPORT_LIMIT, "complete JSON report bound")
    with path.open("xb") as handle:
        handle.write(raw)
    return Custody().fact(path, limit=REPORT_LIMIT)

@contextlib.contextmanager
def deadline(seconds, label):
    need(type(seconds) is int and seconds > 0, "positive fixed deadline")
    start = time.monotonic()
    old_handler = signal.getsignal(signal.SIGALRM)
    old_timer = signal.getitimer(signal.ITIMER_REAL)
    expired = [False]
    def handler(signum, frame):
        expired[0] = True
        raise TimeoutError(label)
    signal.signal(signal.SIGALRM, handler)
    delay = min(seconds, old_timer[0]) if old_timer[0] > 0 else seconds
    signal.setitimer(signal.ITIMER_REAL, delay)
    primary = None
    try:
        yield
    except BaseException as error:
        primary = error
        raise
    finally:
        elapsed = time.monotonic() - start
        signal.setitimer(signal.ITIMER_REAL, 0)
        signal.signal(signal.SIGALRM, old_handler)
        if old_timer[0] > 0:
            signal.setitimer(signal.ITIMER_REAL, max(0.000001, old_timer[0] - elapsed), old_timer[1])
        if primary is None:
            need(not expired[0] and elapsed < seconds, "fixed deadline completed: " + label)

def consumer_context(repository, output, spec, mode):
    need(sys.implementation.name == "cpython" and sys.version_info[:2] == (3, 12)
         and sys.flags.isolated == 1 and sys.flags.no_site == 1
         and sys.flags.dont_write_bytecode == 1 and sys.flags.optimize == 0
         and sys.platform == "linux" and os.uname().machine == "x86_64", "actual isolated CPython3.12/Linux/x86_64")
    root, output = plain(repository), plain(output)
    need(root.is_dir() and root.resolve() == root and Path.cwd() == root, "actual consumer checkout root")
    job = {name: os.environ.get(name) for name in CONTEXT_KEYS}
    need(all(type(v) is str and v for v in job.values()), "complete actual consumer GitHub context")
    need(job["GITHUB_REPOSITORY"] == "TrillionniumFoundation/HeptaTorch"
         and job["GITHUB_REF"] == "refs/heads/hia/continuation-20261215"
         and job["GITHUB_SERVER_URL"] == "https://github.com"
         and job["GITHUB_JOB"] == spec["consumer_job"]
         and job["GITHUB_EVENT_NAME"] in ("push", "workflow_dispatch")
         and re.fullmatch(r"[0-9a-f]{40}", job["GITHUB_SHA"]) is not None
         and all(re.fullmatch(r"[1-9][0-9]*", job[k]) is not None
                 for k in ("GITHUB_RUN_ID", "GITHUB_RUN_ATTEMPT")), "explicit current consumer identity")
    need(Path(os.environ["GITHUB_WORKSPACE"]).resolve() == root, "actual current workspace")
    expected = Path(os.environ["RUNNER_TEMP"]).resolve() / (
        spec["consumer_scope"] + "-" + job["GITHUB_RUN_ID"] + "-" + job["GITHUB_RUN_ATTEMPT"])
    need(output == expected and not output.is_relative_to(root) and not root.is_relative_to(output),
         "fresh independent current run/attempt scope")
    need(not output.exists() if mode == "run" else output.is_dir(), "run/read output existence")
    return job

def clean_environment(output):
    work = output / "work"
    cache = work / "cache"
    for path in (cache, work / "home", work / "tmp"):
        path.mkdir(parents=True, exist_ok=False)
    env = dict(PATH="/usr/bin:/bin", HOME=str(work / "home"), TMPDIR=str(work / "tmp"),
               LANG="C.UTF-8", LC_ALL="C.UTF-8", PYTHONNOUSERSITE="1",
               PYTHONDONTWRITEBYTECODE="1", PIP_DISABLE_PIP_VERSION_CHECK="1",
               PIP_NO_CACHE_DIR="1", PIP_CONFIG_FILE="/dev/null", PIP_NO_INPUT="1", PIP_NO_INDEX="1",
               GIT_TERMINAL_PROMPT="0", GIT_CONFIG_NOSYSTEM="1", GIT_NO_REPLACE_OBJECTS="1",
               GIT_CONFIG_GLOBAL="/dev/null", GIT_CONFIG_SYSTEM="/dev/null",
               GIT_CONFIG_COUNT="1", GIT_CONFIG_KEY_0="protocol.allow", GIT_CONFIG_VALUE_0="never",
               XDG_CACHE_HOME=str(cache), OMP_NUM_THREADS="1", MKL_NUM_THREADS="1",
               TORCHINDUCTOR_CACHE_DIR=str(cache / "torchinductor"))
    return env

def tree_rows(raw):
    rows, offset = [], 0
    while offset < len(raw):
        space = raw.find(b" ", offset)
        zero = raw.find(b"\0", space + 1)
        need(space > offset and zero > space + 1 and zero + 21 <= len(raw), "complete original tree entry")
        mode = raw[offset:space].decode("ascii")
        name = raw[space + 1:zero].decode("utf-8")
        need(mode in ("40000", "100644", "100755", "120000", "160000")
             and "/" not in name and "\\" not in name and name not in ("", ".", ".."),
             "complete Git tree mode and name")
        rows.append(dict(mode=mode, name=name, object=raw[zero + 1:zero + 21].hex()))
        offset = zero + 21
    need(offset == len(raw) and len({r["name"] for r in rows}) == len(rows), "entire unique Git tree")
    return rows

def checkout_spec(OI, original_input, workflow):
    rows = [*OI["files"], original_input, workflow]
    need(len(rows) == 27 and len({p["path"] for p in rows}) == 27, "original25 plus input and workflow")
    return sorted(rows, key=lambda p: p["path"])

def collect_checkout(supervisor, checkout, head, descriptors):
    checkout = plain(checkout)
    records = dict(schema="heptatorch.portable-source.producer-checkout-proof.v1",
                   checkout=str(checkout), expected_commit=head, tree_processes=[], paths=[])
    def command(argv, seconds):
        index = len(supervisor.records)
        return index, supervisor.command(argv, checkout, seconds)
    records["head_process"], raw = command(["/usr/bin/git", "rev-parse", "HEAD"], 60)
    need(raw == (head + "\n").encode(), "actual original producer checkout HEAD")
    records["commit_process"], raw = command(["/usr/bin/git", "cat-file", "commit", head], 120)
    need(identity(raw, "commit")["blob_sha"] == head, "complete producer Git commit object")
    first = raw.splitlines()[0].decode()
    need(re.fullmatch(r"tree [0-9a-f]{40}", first) is not None, "producer complete commit root tree")
    root_tree = first[5:]
    records["root_tree"] = root_tree
    trees = {}
    def tree(oid):
        if oid not in trees:
            index, body = command(["/usr/bin/git", "cat-file", "tree", oid], 120)
            need(identity(body, "tree")["blob_sha"] == oid, "complete producer tree object")
            trees[oid] = {r["name"]: r for r in tree_rows(body)}
            records["tree_processes"].append(dict(object=oid, process=index))
        return trees[oid]
    for pin in descriptors:
        parts, oid = relative(pin["path"]).parts, root_tree
        for number, name in enumerate(parts):
            row = tree(oid)[name]
            if number + 1 < len(parts):
                need(row["mode"] == "40000", "producer fixed path directory")
                oid = row["object"]
            else:
                need(row["mode"] in ("100644", "100755") and row["object"] == pin["blob_sha"],
                     "producer original commit contains the exact fixed file")
                records["paths"].append(dict(path=pin["path"], mode=row["mode"], blob_sha=row["object"]))
    return records

def verify_checkout(custody, checkout, head, descriptors, proof, processes):
    checkout = plain(checkout)
    need(proof["schema"] == "heptatorch.portable-source.producer-checkout-proof.v1"
         and proof["checkout"] == str(checkout) and proof["expected_commit"] == head,
         "whole new producer-checkout proof binding")
    used = set()
    def read(index, argv, seconds):
        need(type(index) is int and 0 <= index < len(processes) and index not in used, "unique actual Git proof process")
        used.add(index)
        row = processes[index]
        need(same(decode(custody.read(row["receipt"], limit=2 << 20)), row),
             "complete actual new Git process receipt")
        need(row["stage"] == "producer-checkout" and row["argv"] == argv and row["cwd"] == str(checkout)
             and row["timeout_seconds"] == seconds and row["spawned"] is True
             and row["returncode"] == 0 and row["fully_waited"] is True
             and row["timed_out"] is False and row["stream_limit_exceeded"] is False
             and row["process_group_cleanup"] is False, "stopped original new Git proof command")
        raw = custody.read(row["stdout"]["path"], row["stdout"], 512 << 20)
        need(same(custody.fact(row["stdout"]["path"], limit=512 << 20), row["stdout"])
             and same(custody.fact(row["stderr"]["path"], limit=512 << 20), row["stderr"]),
             "both complete new Git process streams and current physical fields")
        return raw
    raw = read(proof["head_process"], ["/usr/bin/git", "rev-parse", "HEAD"], 60)
    need(raw == (head + "\n").encode(), "entire actual producer HEAD stdout")
    raw = read(proof["commit_process"], ["/usr/bin/git", "cat-file", "commit", head], 120)
    need(identity(raw, "commit")["blob_sha"] == head, "entire producer commit hash")
    first = raw.splitlines()[0].decode()
    need(first == "tree " + proof["root_tree"], "complete producer root tree")
    trees = {}
    for item in proof["tree_processes"]:
        oid = item["object"]
        need(oid not in trees, "unique complete original producer tree")
        body = read(item["process"], ["/usr/bin/git", "cat-file", "tree", oid], 120)
        need(identity(body, "tree")["blob_sha"] == oid, "complete source checkout tree bytes")
        trees[oid] = {r["name"]: r for r in tree_rows(body)}
    expected_paths, facts, traversed = [], {}, set()
    for pin in descriptors:
        parts, oid = relative(pin["path"]).parts, proof["root_tree"]
        for number, name in enumerate(parts):
            traversed.add(oid)
            row = trees[oid][name]
            if number + 1 < len(parts):
                need(row["mode"] == "40000", "whole source path traverses only directories")
                oid = row["object"]
            else:
                need(row["mode"] in ("100644", "100755") and row["object"] == pin["blob_sha"],
                     "all producer fixed files bound to original commit")
                expected_paths.append(dict(path=pin["path"], mode=row["mode"], blob_sha=row["object"]))
                fact = custody.fact(checkout / relative(pin["path"]), pin, 8 << 20)
                need(bool(fact["stat"]["st_mode"] & 0o111) == (row["mode"] == "100755"),
                     "fixed producer executable mode")
                facts[pin["path"]] = fact
    need(same(proof["paths"], expected_paths) and traversed == set(trees), "complete exact fixed path/tree proof")
    return dict(expected_commit=head, root_tree=proof["root_tree"], fixed_files=facts,
                complete_git_commit_and_tree_objects_recomputed=True, actual_git_processes=len(used),
                historical_producer_inodes_recreated=False)
