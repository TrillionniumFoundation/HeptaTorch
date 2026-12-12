#!/usr/bin/env python3
"""Materialize only the already frozen 115-file publication payload."""
from pathlib import Path, PurePosixPath
import hashlib
import json
import os
import re
import stat
import sys
import traceback

B = Path("/home/qq/heptatorch-work/20261210-96be4b2d")
P = Path("/home/qq/heptatorch-work/20261210-96be4b2d/publication-count-nonzero1451-code-reference-cold-physical-v2")
CONFIG = Path("/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/scope-count1451-physical-package-inputs-v2.json")
CONFIG_BYTES = 6434
CONFIG_SHA256 = "50db30cec12ddd3e948d755a054a4e03fcefe59d59d02a33fd5e96573000092c"
MANIFEST_BYTES = 64190
MANIFEST_SHA256 = "94462c4f89b1001bb4e2c3e1fd4f36198f4d8e91ed9757251ce3ccb06594bd07"
TREE_BYTES = 938447
TREE_SHA256 = "c48377b2b8df616f05fb588c519f709bdf00f23683e2358cbf3ea77d62a36127"
FAA_PATH = "evidence/rankn-i64-count-nonzero1451-source-reference-cold-v1/controllers/count1451-cold-handoff-mode-faa7-actual-failed-H.json"
FAA_BYTES = 1119265
FAA_SHA256 = "111a3ac743e3fedecc25ea504935712db87a66810e4634d2e09c5cb5371bc0bf"
FAA_GIT = "d85172e09fa1e8bb562da79f2e266fdad4c8cc56"
EXPECTED = (115, 106, 9, 9101028)
WATCH = {}
CREATED = False


def require(value, message):
    if not value:
        raise ValueError(message)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def git_sha(data):
    return hashlib.sha1(b"blob " + str(len(data)).encode("ascii") + b"\0" + data).hexdigest()


def unique_pairs(pairs):
    result = {}
    for key, value in pairs:
        require(key not in result, "duplicate JSON key: " + key)
        result[key] = value
    return result


def reject_constant(value):
    raise ValueError("nonfinite JSON token: " + value)


def parse(data):
    return json.loads(data.decode("utf-8"), object_pairs_hook=unique_pairs,
                      parse_constant=reject_constant)


def encode(value):
    return (json.dumps(value, sort_keys=True, indent=2, ensure_ascii=False,
                       allow_nan=False) + "\n").encode("utf-8")


def metadata(st):
    return (st.st_dev, st.st_ino, st.st_mode, st.st_nlink, st.st_size,
            st.st_mtime_ns, st.st_ctime_ns, st.st_uid, st.st_gid)


def parent_directories(path):
    require(path.is_absolute() and ".." not in path.parts,
            "noncanonical absolute input path")
    require(path == B or B in path.parents, "path outside fixed workspace")
    for directory in reversed(path.parents):
        st = directory.lstat()
        require(stat.S_ISDIR(st.st_mode) and not stat.S_ISLNK(st.st_mode),
                "non-directory or symlink ancestor: " + str(directory))


def stable_read(path, pin=None, watch=True):
    path = Path(path)
    parent_directories(path)
    first = path.lstat()
    require(stat.S_ISREG(first.st_mode) and first.st_nlink == 1,
            "input must be ordinary singly linked file: " + str(path))
    if pin is not None:
        require(type(pin["bytes"]) is int and first.st_size == pin["bytes"],
                "input size pin mismatch before read: " + str(path))
    fd = os.open(str(path), os.O_RDONLY | os.O_NOFOLLOW)
    try:
        opened = os.fstat(fd)
        require(metadata(first) == metadata(opened), "input changed before read")
        chunks = []
        total = 0
        while True:
            piece = os.read(fd, 1048576)
            if not piece:
                break
            total += len(piece)
            require(total <= first.st_size, "file grew during read")
            chunks.append(piece)
        data = b"".join(chunks)
        end = os.fstat(fd)
    finally:
        os.close(fd)
    last = path.lstat()
    parent_directories(path)
    require(metadata(first) == metadata(end) == metadata(last),
            "input identity, mode, size or timestamps changed during read")
    require(len(data) == first.st_size, "incomplete input read")
    if pin is not None:
        require(type(pin["bytes"]) is int and pin["bytes"] >= 0,
                "invalid byte-count pin")
        require(len(data) == pin["bytes"] and sha(data) == pin["sha256"],
                "input byte/SHA256 mismatch: " + str(path))
        if "git_blob_sha1" in pin:
            require(git_sha(data) == pin["git_blob_sha1"],
                    "input Git blob mismatch: " + str(path))
    if watch:
        old = WATCH.get(str(path))
        current = {"metadata": metadata(first), "bytes": len(data),
                   "sha256": sha(data), "git_blob_sha1": git_sha(data),
                   "mode": stat.S_IMODE(first.st_mode)}
        require(old is None or old == current, "same input changed between reads")
        WATCH[str(path)] = current
    return data


def repo_path(value):
    require(type(value) is str and value != "", "invalid repository path")
    p = PurePosixPath(value)
    require(not p.is_absolute() and str(p) == value and
            all(x not in ("", ".", "..") for x in p.parts),
            "noncanonical repository-relative path")
    require("\\" not in value and "\0" not in value,
            "invalid repository path character")
    return value


def file_pin(row, data):
    require(row["mode"] == "100644", "unexpected publication mode")
    require(type(row["bytes"]) is int and row["bytes"] == len(data),
            "publication size mismatch")
    require(re.fullmatch("[0-9a-f]{64}", row["sha256"]) is not None,
            "invalid SHA256")
    require(re.fullmatch("[0-9a-f]{40}", row["git_blob_sha1"]) is not None,
            "invalid Git SHA1")
    require(sha(data) == row["sha256"] and git_sha(data) == row["git_blob_sha1"],
            "publication full-byte hash mismatch: " + row["path"])


def create_file(path, data):
    path = Path(path)
    require(P in path.parents, "write outside fresh package")
    path.parent.mkdir(parents=True, exist_ok=True)
    parent_directories(path)
    fd = os.open(str(path), os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW,
                 0o644)
    try:
        os.fchmod(fd, 0o644)
        position = 0
        while position < len(data):
            written = os.write(fd, data[position:])
            require(written > 0, "short write")
            position += written
        os.fsync(fd)
        st = os.fstat(fd)
        require(stat.S_ISREG(st.st_mode) and st.st_nlink == 1 and
                stat.S_IMODE(st.st_mode) == 0o644 and st.st_size == len(data),
                "created file metadata mismatch")
    finally:
        os.close(fd)


def payload_census(root):
    files = []
    for directory, subdirs, names in os.walk(root, followlinks=False):
        for name in subdirs:
            st = (Path(directory) / name).lstat()
            require(stat.S_ISDIR(st.st_mode) and not stat.S_ISLNK(st.st_mode),
                    "unexpected payload directory type")
        for name in names:
            path = Path(directory) / name
            st = path.lstat()
            require(stat.S_ISREG(st.st_mode) and st.st_nlink == 1 and
                    stat.S_IMODE(st.st_mode) == 0o644,
                    "unexpected payload file type/mode/link count")
            files.append(path.relative_to(root).as_posix())
    return sorted(files)


def main():
    global CREATED
    require(len(sys.argv) == 1, "controller accepts no arguments")
    require(not os.path.lexists(P), "create-only package root already exists")
    cfg_bytes = stable_read(CONFIG, {"bytes": CONFIG_BYTES, "sha256": CONFIG_SHA256})
    cfg = parse(cfg_bytes)
    require(cfg["schema"] == "heptatorch.count1451.final115-physical-package-inputs.v1",
            "wrong config schema")
    require(cfg["package_root"] == str(P) and
            (cfg["source_entries"], cfg["inline_entries"], cfg["large_entries"],
             cfg["total_leaf_bytes"]) == EXPECTED,
            "wrong fixed package identity or denominator")
    require(cfg["published_payload_mode"] == 0o644 and
            cfg["unchanged_original_manifest_and_tree"] is True and
            cfg["source_originals_never_written"] is True and
            cfg["root_only_git_tree_commit_ref"] is True and
            cfg["full_faa7_from_two_exact_pieces"] is True,
            "wrong materialization boundary")
    require(cfg["manifest"]["bytes"] == MANIFEST_BYTES and
            cfg["manifest"]["sha256"] == MANIFEST_SHA256 and
            cfg["tree"]["bytes"] == TREE_BYTES and
            cfg["tree"]["sha256"] == TREE_SHA256,
            "original manifest/tree pin changed")
    manifest_bytes = stable_read(cfg["manifest"]["path"], cfg["manifest"])
    tree_bytes = stable_read(cfg["tree"]["path"], cfg["tree"])
    manifest = parse(manifest_bytes)
    entries = parse(tree_bytes)
    rows = manifest["files"]
    require(type(rows) is list and type(entries) is list and
            len(rows) == len(entries) == EXPECTED[0], "wrong full file census")
    paths = [repo_path(row["path"]) for row in rows]
    require(paths == sorted(paths) and len(set(paths)) == len(paths),
            "duplicate or unordered manifest paths")
    require([repo_path(entry["path"]) for entry in entries] == paths,
            "tree and manifest full order differ")
    require(manifest["complete_offline_restore"] is False and
            manifest["no_Tensor_execution"] is True,
            "publication scope changed")
    require(type(cfg["sources"]) is dict and len(cfg["sources"]) == EXPECTED[2],
            "wrong large-source census")

    prepared = []
    used_sources = set()
    inline = 0
    for row, entry in zip(rows, entries):
        path = row["path"]
        require(entry["mode"] == row["mode"] == "100644" and
                entry["type"] == "blob", "tree entry type/mode mismatch")
        if "content" in entry:
            require(set(entry) == {"path", "mode", "type", "content"} and
                    type(entry["content"]) is str and path not in cfg["sources"],
                    "invalid inline entry")
            data = entry["content"].encode("utf-8")
            inline += 1
        else:
            require(set(entry) == {"path", "mode", "type", "sha"} and
                    entry["sha"] == row["git_blob_sha1"] and
                    path in cfg["sources"], "invalid large entry")
            spec = cfg["sources"][path]
            used_sources.add(path)
            require(all(spec[key] == row[key] for key in
                        ("bytes", "sha256", "git_blob_sha1")),
                    "large-source pin differs from original manifest")
            if spec["kind"] == "exact_original_path":
                require(spec["complete_read_required_before_package_creation"] is True,
                        "large original must be read before writes")
                data = stable_read(spec["path"], spec)
            else:
                require(spec["kind"] == "exact_ordered_utf8_parts" and path == FAA_PATH
                        and spec["original_full_physical_path_not_known"] is True,
                        "unexpected split-source entry")
                parts = spec["parts"]
                require(len(parts) == 2 and [x["bytes"] for x in parts] == [600000, 519265]
                        and parts[0]["path"] != parts[1]["path"],
                        "wrong faa7 two-part order")
                pieces = [stable_read(part["path"], part) for part in parts]
                for piece in pieces:
                    piece.decode("utf-8")
                data = b"".join(pieces)
                require(len(data) == FAA_BYTES and sha(data) == FAA_SHA256
                        and git_sha(data) == FAA_GIT, "full original faa7 differs")
        file_pin(row, data)
        prepared.append((row, data))
    require((len(prepared), inline, len(used_sources),
             sum(len(data) for _, data in prepared)) == EXPECTED and
            used_sources == set(cfg["sources"]), "complete 115 denominator differs")
    controller = stable_read(Path(__file__))
    original_inputs = dict(WATCH)

    parent_directories(P)
    P.mkdir(mode=0o755, exist_ok=False)
    CREATED = True
    payload = P / "payload"
    payload.mkdir(mode=0o755, exist_ok=False)
    for row, data in prepared:
        create_file(payload / row["path"], data)
    create_file(P / "manifest.json", manifest_bytes)
    create_file(P / "tree-entries.json", tree_bytes)
    create_file(P / "prepare.py", controller)
    require(payload_census(payload) == paths, "physical payload exact census differs")

    physical = []
    for row, expected in prepared:
        actual_path = payload / row["path"]
        data = stable_read(actual_path, row, watch=False)
        require(data == expected, "payload full byte comparison differs")
        physical.append(dict(row, input_path=str(actual_path), physical_mode=0o644))
    require(stable_read(P / "manifest.json", watch=False) == manifest_bytes and
            stable_read(P / "tree-entries.json", watch=False) == tree_bytes,
            "original metadata bytes not preserved")
    for path, expected in original_inputs.items():
        stable_read(path, expected)
        require(WATCH[path] == expected, "original input changed")
    physical_manifest = {
        "schema": "heptatorch.count1451.final115.physical-input-manifest.v1",
        "package_root": str(P), "files": physical,
        "original_manifest": cfg["manifest"], "original_tree": cfg["tree"],
        "complete_offline_restore": False, "native_qualification": False,
        "no_product_or_reference_execution": True,
    }
    physical_bytes = encode(physical_manifest)
    create_file(P / "physical-input-manifest.json", physical_bytes)
    create_file(P / "source-inputs.json", encode({
        "schema": "heptatorch.count1451.final115.materialization-inputs.v1",
        "files": [{"path": path, **item} for path, item in sorted(original_inputs.items())],
        "originals_bytes_modes_and_identities_unchanged": True,
    }))
    report = {
        "schema": "heptatorch.count1451.final115.physical-materialization-report.v1",
        "status": "PASS", "package_root": str(P),
        "files": EXPECTED[0], "inline_files": EXPECTED[1], "large_files": EXPECTED[2],
        "payload_bytes": EXPECTED[3], "payload_mode": 0o644,
        "manifest": {"bytes": len(manifest_bytes), "sha256": sha(manifest_bytes)},
        "tree": {"bytes": len(tree_bytes), "sha256": sha(tree_bytes)},
        "physical_input_manifest": {"bytes": len(physical_bytes),
                                    "sha256": sha(physical_bytes)},
        "faa7_full_bytes_sha256_git_verified": True,
        "all_payload_files_full_bytes_mode_sha256_git_verified": True,
        "all_original_inputs_identity_mode_and_bytes_unchanged": True,
        "complete_offline_restore": False, "native_qualification": False,
        "source_gate_rerun": False, "product_reference_compiler_executed": False,
        "git_tree_commit_ref_mutations": False,
    }
    create_file(P / "report.json", encode(report))
    print(encode(report).decode("utf-8"), end="", flush=True)


if __name__ == "__main__":
    try:
        main()
    except BaseException as exc:
        if CREATED:
            try:
                create_file(P / "failed.json", encode({
                    "schema": "heptatorch.count1451.final115.physical-materialization-failure.v1",
                    "status": "FAILED", "error_type": type(exc).__name__,
                    "error": str(exc), "traceback": traceback.format_exc(),
                    "partial_outputs_preserved": True,
                }))
            except BaseException:
                pass
        raise
