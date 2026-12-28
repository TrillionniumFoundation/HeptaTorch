#!/usr/bin/env python3
"""Recover the exact composed-source parent from the successful CI17 artifact.

The archive is an input, never an executable or an authority for acceptance.
All 110 contents must match the independently pinned parent index. Only their
physical locators change; no source, client, resource limit, or result changes.
"""
import argparse
import hashlib
import json
from pathlib import Path, PurePosixPath
import stat
import zipfile

REPOSITORY = Path(__file__).resolve().parents[3]
INDEX = "tools/current_runtime/composed_half_query_ssa_source_r47_v1/EXPECTED_PARENT_INDEX.json"
INDEX_SHA256 = "0fd887340b4783b9b41c4f40eaf902f7184900f8ff682b592e8878e085253770"
ARCHIVE_BYTES = 253129631
ARCHIVE_SHA256 = "273ee3f74c9b989ea1c686f82c79062d818cf22d05007f74be3cb9e10fc6ea79"
GROUPS = (("source82", "source82", 82), ("client14", "client14", 14),
          ("canonical_client14", "canonical-client14", 14))


def require(condition, message):
    if not condition:
        raise ValueError(message)


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def unique_object(pairs):
    result = {}
    for key, value in pairs:
        require(key not in result, "duplicate JSON key: " + key)
        result[key] = value
    return result


def parse(raw):
    return json.loads(raw, object_pairs_hook=unique_object)


def normalized(name):
    path = PurePosixPath(name)
    require(name and str(path) == name and not path.is_absolute()
            and ".." not in path.parts and "\\" not in name, "unsafe member name")
    return path


def regular(path):
    require(not any(p.is_symlink() for p in (path, *path.parents)), "symlink input/output")
    info = path.stat()
    require(stat.S_ISREG(info.st_mode), "regular file required")
    return info


def physical(info):
    return tuple(getattr(info, key) for key in
                 ("st_dev", "st_ino", "st_size", "st_mtime_ns", "st_ctime_ns"))


def write_json(path, value):
    with path.open("xb") as stream:
        stream.write((json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode())


def recover(archive, output, repository=REPOSITORY):
    archive = archive.absolute()
    output = output.absolute()
    require(not output.exists() and not any(p.is_symlink() for p in output.parents),
            "fresh output without symlink ancestors required")
    before = regular(archive)
    require(before.st_size == ARCHIVE_BYTES, "wrong CI17 archive length")
    hasher = hashlib.sha256()
    with archive.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            hasher.update(block)
    require(hasher.hexdigest() == ARCHIVE_SHA256, "wrong CI17 archive identity")
    index_path = repository / INDEX
    regular(index_path)
    index_raw = index_path.read_bytes()
    require(digest(index_raw) == INDEX_SHA256, "wrong fixed parent index")
    expected = parse(index_raw)
    bindings = []
    with zipfile.ZipFile(archive) as zipped:
        entries = zipped.infolist()
        names = {entry.filename for entry in entries}
        require(len(names) == len(entries), "duplicate ZIP member")
        available = {}
        for name in sorted(names):
            if name.endswith("/STATIC_SOURCE_INDEX.json"):
                candidate_index = parse(zipped.read(name))
                for group, directory, _ in GROUPS:
                    for member, entry in candidate_index.get(group, {}).items():
                        normalized(member)
                        source = name.rsplit("/", 1)[0] + "/candidate/" + directory + "/" + member
                        if source in names:
                            available.setdefault(entry["sha256"], source)
        # Validate every required member before creating the output tree.
        contents = []
        for group, directory, count in GROUPS:
            require(len(expected[group]) == count, "incomplete fixed parent index")
            for member, entry in expected[group].items():
                relative = normalized(member)
                require(entry["sha256"] in available, "missing exact parent member: " + member)
                source = available[entry["sha256"]]
                raw = zipped.read(source)
                require(len(raw) == entry["bytes"] and digest(raw) == entry["sha256"],
                        "parent member content mismatch: " + member)
                target = output / "candidate" / directory / relative
                bindings.append(dict(group=group, member=member, zip_member=source,
                                     original_path=entry["path"], path=str(target),
                                     bytes=len(raw), sha256=entry["sha256"]))
                contents.append((target, raw))
                entry["path"] = str(target)
        require(physical(before) == physical(regular(archive)), "archive changed while reading")
        require(index_path.read_bytes() == index_raw, "fixed index changed while reading")
    output.mkdir(parents=True)
    for target, raw in contents:
        target.parent.mkdir(parents=True, exist_ok=True)
        with target.open("xb") as stream:
            stream.write(raw)
        require(target.read_bytes() == raw, "recovered member readback mismatch")
    write_json(output / "STATIC_SOURCE_INDEX.json", expected)
    report = dict(schema="heptatorch.ci17-parent-recovery.v1",
                  status="PASS_EXACT_110_PARENT_CONTENTS_RECOVERED",
                  source_run="https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/52191543114",
                  artifact_id=18010301120, archive_bytes=ARCHIVE_BYTES,
                  archive_sha256=ARCHIVE_SHA256, original_index_sha256=INDEX_SHA256,
                  members=len(contents), recovered_bytes=sum(len(raw) for _, raw in contents),
                  compiler_executed=False, native_executed=False,
                  full_PyTorch_qualification=False, bindings=bindings)
    write_json(output / "RECOVERY.json", report)
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--repository", type=Path, default=REPOSITORY)
    args = parser.parse_args()
    report = recover(args.archive, args.output, args.repository)
    print(json.dumps({key: report[key] for key in
                      ("status", "members", "recovered_bytes", "compiler_executed", "native_executed")}))


if __name__ == "__main__":
    main()
