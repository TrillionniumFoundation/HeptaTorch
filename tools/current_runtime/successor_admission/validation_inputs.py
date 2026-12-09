#!/usr/bin/env python3
"""Restore the entire immutable validation Git tree, with no numerical PASS transfer."""
import argparse
import hashlib
import json
from pathlib import Path
import stat

HERE = Path(__file__).resolve().parent
COMMIT = "a626a7d368b6ffc3440fbeb1bffc5db7ffc6df5a"
TREE = "1ecf4a6266a0f580cdd93d4cf43eba8dec5ef544"


def need(value, message):
    if not value:
        raise ValueError("immutable validation inputs: " + message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def git_hash(kind, raw):
    return hashlib.sha1(kind.encode() + b" " + str(len(raw)).encode() + b"\0" + raw).hexdigest()


def verify_manifest(value):
    need(value["schema"] == "heptatorch.successor.immutable-validation-git-tree.v1"
         and value["repository"] == "TrillionniumFoundation/HeptaTorch"
         and value["commit"] == COMMIT and value["validation_tree_sha1"] == TREE,
         "fixed immutable repository commit and complete validation root")
    entries = value["entries"]
    by_path = {row["path"]:row for row in entries}
    need(len(by_path) == len(entries), "no duplicate Git tree paths")
    directories = {"": []}
    files = {}
    for relative, row in by_path.items():
        path = Path(relative)
        need(not path.is_absolute() and path.as_posix() == relative
             and ".." not in path.parts and relative, "canonical relative Git path")
        parent = path.parent.as_posix()
        parent = "" if parent == "." else parent
        directories.setdefault(parent, []).append(row)
        if row["type"] == "tree":
            need(row["mode"] == "040000", "exact Git directory mode")
            directories.setdefault(relative, [])
        else:
            need(row["type"] == "blob" and row["mode"] in ("100644", "100755")
                 and type(row["size"]) is int and row["size"] >= 0, "complete regular fixture blob")
            files[relative] = row
    need(set(directories) == {""} | {p for p,r in by_path.items() if r["type"] == "tree"},
         "all parent directories explicitly present")
    for relative, rows in directories.items():
        ordered = sorted(rows, key=lambda r: (Path(r["path"]).name +
                         ("/" if r["type"] == "tree" else "")).encode())
        body = b""
        for row in ordered:
            mode = "40000" if row["type"] == "tree" else row["mode"]
            body += mode.encode() + b" " + Path(row["path"]).name.encode() + b"\0" + bytes.fromhex(row["sha"])
        expected = TREE if relative == "" else by_path[relative]["sha"]
        need(git_hash("tree", body) == expected, "complete immutable Git directory object: " + relative)
    need(len(files) == 2829 and sum(row["size"] for row in files.values()) == 708963896,
         "entire immutable validation inventory, including all original consumer closures")
    return files


def identity(path):
    s = path.lstat()
    return (s.st_dev, s.st_ino, s.st_mode, s.st_nlink, s.st_size, s.st_mtime_ns, s.st_ctime_ns)


def stable(path):
    path = Path(path).absolute()
    need(path.resolve(strict=True) == path and not path.is_symlink(), "physical original fixture path")
    before = identity(path)
    need(stat.S_ISREG(before[2]) and before[3] == 1, "one regular original fixture")
    raw = path.read_bytes()
    need(identity(path) == before, "entire original fixture remains stable")
    return raw, before


def inventory(source, bind=None):
    path = HERE / "frozen-validation-tree.json"
    manifest_raw = bind(path) if bind is not None else stable(path)[0]
    manifest = json.loads(manifest_raw)
    files = verify_manifest(manifest)
    source = Path(source).resolve(strict=True)
    matched, missing, mismatched = {}, [], []
    for relative, pin in sorted(files.items()):
        path = source / relative
        if not path.exists():
            missing.append(relative)
            continue
        raw, before = stable(path)
        if len(raw) != pin["size"] or git_hash("blob", raw) != pin["sha"]:
            mismatched.append(relative)
            continue
        matched[relative] = dict(bytes=len(raw), sha256=sha(raw), git_blob_sha1=pin["sha"],
                                 source_identity=before, source_mode=stat.S_IMODE(before[2]))
    return files, matched, dict(schema="heptatorch.successor.fixed-validation-inventory.v1",
        source=str(source), commit=COMMIT, validation_tree_sha1=TREE, manifest_sha256=sha(manifest_raw),
        expected_files=len(files), expected_bytes=sum(row["size"] for row in files.values()),
        matched_files=len(matched), missing=missing, mismatched=mismatched,
        numerical_qualification_transferred=False, native_executed=False, Torch_executed=False)


def materialize(source, candidate, bind, modes):
    files, matched, result = inventory(source, bind)
    need(not result["missing"] and not result["mismatched"],
         "complete fixed validation tree before materialization: " +
         repr(dict(missing=result["missing"], mismatched=result["mismatched"])))
    source, candidate = Path(source).resolve(strict=True), Path(candidate).resolve(strict=True)
    need(source != candidate / "validation" and not source.is_relative_to(candidate),
         "original fixed fixture source remains outside the new candidate")
    recorded = {}
    for relative, pin in sorted(files.items()):
        origin = source / relative
        row = matched[relative]
        raw = bind(origin, row["sha256"])
        need(len(raw) == pin["size"] and git_hash("blob", raw) == pin["sha"]
             and identity(origin) == tuple(row["source_identity"]), "original complete fixture recheck")
        target = candidate / "validation" / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        mode = modes.get("validation/" + relative, int(pin["mode"], 8) & 0o777)
        if target.exists():
            actual, _ = stable(target)
            need(actual == raw, "existing candidate fixture must already equal the complete immutable blob")
        else:
            with target.open("xb") as stream:
                stream.write(raw)
        target.chmod(mode)
        actual, after = stable(target)
        need(actual == raw and stat.S_IMODE(after[2]) == mode, "new complete fixture bytes and required mode")
        recorded[relative] = dict(bytes=len(raw), sha256=row["sha256"], git_blob_sha1=pin["sha"],
                                 mode=mode, source=str(origin))
    for relative, row in matched.items():
        raw, after = stable(source / relative)
        need(after == tuple(row["source_identity"]) and sha(raw) == row["sha256"],
             "all original fixture bytes and identities unchanged after copies")
    result.update(status="RESTORED_COMPLETE_IMMUTABLE_VALIDATION_TREE_ONLY", files=recorded,
                  candidate=str(candidate), all_original_inputs_unchanged=True,
                  historical_report_statuses_credited=False, full_pytorch_rewrite_complete=False)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--fixture-source", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    _, matched, result = inventory(args.fixture_source)
    result["status"] = "COMPLETE_IMMUTABLE_FIXTURE_INPUTS_ONLY" if not result["missing"] and not result["mismatched"] else "FAIL_INCOMPLETE_IMMUTABLE_FIXTURE_INPUTS"
    with args.output.open("x") as stream:
        stream.write(json.dumps(result, sort_keys=True, indent=2) + "\n")
    print(json.dumps(result, sort_keys=True), flush=True)
    return 0 if result["status"] == "COMPLETE_IMMUTABLE_FIXTURE_INPUTS_ONLY" else 1


if __name__ == "__main__":
    raise SystemExit(main())
