#!/usr/bin/env python3
"""Read the complete selected pool344 records without executing archived code.

This is serialization and source-entity verification. It does not reexecute the
344-case numerical matrix or grant the separate 938 image numerical credit.
"""
import argparse
import base64
import hashlib
import json
import lzma
from pathlib import Path, PurePosixPath
import stat
import tarfile


ORIGINAL_MANIFEST = "937f290137fb90f7e9b17e47225b1049edec8adb5cd9f44636494bab406b01cd"
RAW_CENSUS = "1acf79cbe1a2bd2851ac737a64a69bf7a958845e914f7d42b55fe71c108275ea"
SELECTED_FILES = 105
SELECTED_BYTES = 24624242
RAW_FILES = 4997
RAW_BYTES = 125084784
PART_BYTES = 48000


def need(value, message):
    if not value:
        raise ValueError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def git_sha(raw):
    return hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest()


def unique(pairs):
    result = {}
    for key, value in pairs:
        need(key not in result, "duplicate JSON key: " + key)
        result[key] = value
    return result


def parse(raw):
    return json.loads(raw, object_pairs_hook=unique)


def regular(path, expected=None):
    path = Path(path).absolute()
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and not path.is_symlink()
         and path.resolve(strict=True) == path, "regular physical file without symlink components")
    raw = path.read_bytes()
    after = path.lstat()
    fields = lambda s: (s.st_dev, s.st_ino, s.st_mode, s.st_size, s.st_mtime_ns, s.st_ctime_ns)
    need(fields(before) == fields(after), "input changed during complete read")
    need(expected is None or sha(raw) == expected, "complete input SHA256: " + str(path))
    return raw


def header(name, size, mode):
    info = tarfile.TarInfo(name)
    info.type = tarfile.REGTYPE
    info.size, info.mode, info.uid, info.gid, info.mtime = size, mode, 0, 0, 0
    info.uname = info.gname = ""
    return info.tobuf(format=tarfile.USTAR_FORMAT, encoding="ascii", errors="strict")


def take_member(tar, at, name, size, mode):
    need(type(size) is int and size >= 0 and type(mode) is int and 0 <= mode <= 0o777,
         "complete regular member size and mode")
    need(tar[at:at + 512] == header(name, size, mode),
         "exact canonical regular USTAR header, path, size, mode and metadata: " + name)
    start, end = at + 512, at + 512 + size
    raw = tar[start:end]
    padding = (-size) % 512
    need(len(raw) == size and tar[end:end + padding] == bytes(padding),
         "complete member bytes and zero block padding: " + name)
    return raw, end + padding


def verify(bundle):
    bundle = Path(bundle).resolve(strict=True)
    index_raw = regular(bundle / "archive.json")
    index = parse(index_raw)
    need(index["schema"] == "heptatorch.pool344.selected-records-lossless-archive.v1"
         and index["original_manifest_sha256"] == ORIGINAL_MANIFEST
         and index["selected_files"] == SELECTED_FILES
         and index["selected_bytes"] == SELECTED_BYTES
         and index["retained_raw_files"] == RAW_FILES
         and index["retained_raw_bytes"] == RAW_BYTES
         and index["complete_retained_raw_set_in_archive"] is False
         and index["combined938_numeric_credit"] is False,
         "fixed complete selected-record scope without cross-image or complete-raw credit")
    need(index["encoding"] == "strict-base64-parts-of-one-XZ-USTAR-stream"
         and index["part_raw_limit"] == PART_BYTES and index["tar_members"] == SELECTED_FILES + 1,
         "exact serialization and complete member census")
    parts = index["parts"]
    need(isinstance(parts, list) and 1 <= len(parts) <= 1024, "bounded nonempty part census")
    compressed = bytearray()
    seen = set()
    bound = [(bundle / "archive.json", sha(index_raw))]
    for ordinal, row in enumerate(parts):
        name = "parts/selected-records.tar.xz.b64.part-%04d" % ordinal
        need(set(row) == {"index", "path", "bytes", "sha256", "git_blob_sha", "raw_bytes", "raw_sha256"}
             and row["index"] == ordinal and row["path"] == name and name not in seen,
             "complete contiguous unique text-part role")
        seen.add(name)
        text = regular(bundle / name, row["sha256"])
        need(len(text) == row["bytes"] and git_sha(text) == row["git_blob_sha"],
             "complete text part byte and Git identity")
        raw = base64.b64decode(text, validate=True)
        need(base64.b64encode(raw) == text and len(raw) == row["raw_bytes"]
             and sha(raw) == row["raw_sha256"] and 0 < len(raw) <= PART_BYTES
             and (ordinal == len(parts) - 1 or len(raw) == PART_BYTES),
             "strict canonical base64 and exact complete compressed slice")
        compressed.extend(raw)
        bound.append((bundle / name, row["sha256"]))
    need({str(p.relative_to(bundle)) for p in (bundle / "parts").iterdir()} == seen,
         "exact text-part directory census without extra or missing input")
    compressed = bytes(compressed)
    need(len(compressed) == index["xz_bytes"] and sha(compressed) == index["xz_sha256"],
         "complete one-stream compressed byte identity")
    need(type(index["tar_bytes"]) is int
         and SELECTED_BYTES < index["tar_bytes"] <= SELECTED_BYTES + 2097152,
         "fixed bounded total TAR extent")
    decoder = lzma.LZMADecompressor(format=lzma.FORMAT_XZ, memlimit=256 * 1024 * 1024)
    tar = decoder.decompress(compressed, max_length=index["tar_bytes"] + 1)
    need(decoder.eof and decoder.unused_data == b"" and len(tar) == index["tar_bytes"]
         and sha(tar) == index["tar_sha256"],
         "one complete XZ stream, no concatenation, no trailing or unused input, exact TAR bytes")
    need(index["original_manifest_bytes"] == 83981 and index["original_manifest_mode"] == 0o444,
         "complete original pinned manifest entity")
    manifest_raw, at = take_member(tar, 0, "original-publication-manifest.json",
                                  index["original_manifest_bytes"], index["original_manifest_mode"])
    need(sha(manifest_raw) == ORIGINAL_MANIFEST, "full original manifest pin")
    manifest = parse(manifest_raw)
    need(manifest["schema"] == "heptatorch.pool2d-no-grad-route.publication-preparation.v1"
         and manifest["files"] == SELECTED_FILES and manifest["raw_bytes"] == SELECTED_BYTES
         and manifest["retained_capture_files"] == RAW_FILES
         and manifest["retained_capture_bytes"] == RAW_BYTES
         and manifest["combined938_scope"] == "COLD_BUILD_ONLY_NO_NUMERIC_TRANSFER"
         and manifest["github_blobs_uploaded"] is False
         and manifest["git_commit_created"] is manifest["git_ref_changed"] is False,
         "original selected-file and retained-capture scope")
    entries = manifest["entries"]
    need(len(entries) == SELECTED_FILES and len(manifest["tree_entries"]) == SELECTED_FILES,
         "full original selection and publication-role census")
    paths, raw_census_found, total = set(), False, 0
    verified = []
    for ordinal, row in enumerate(entries):
        path = row["path"]
        need(isinstance(path, str) and path not in paths and not path.startswith("/")
             and ".." not in PurePosixPath(path).parts and str(PurePosixPath(path)) == path
             and row["type"] == "blob" and row["mode"] in ("100644", "100755")
             and Path(row["source_path"]).is_absolute(), "exact source and publication path mapping")
        paths.add(path)
        need(manifest["tree_entries"][ordinal] == {key: row[key] for key in ("mode", "path", "sha", "type")},
             "complete original tree entry and payload mapping")
        raw, at = take_member(tar, at, "entities/entry-%06d.bin" % ordinal,
                              row["bytes"], row["source_mode"])
        need(sha(raw) == row["sha256"] and git_sha(raw) == row["sha"],
             "complete selected entity SHA256 and Git blob identity: " + path)
        if row["sha256"] == RAW_CENSUS:
            need(not raw_census_found and path.endswith("retained-raw-capture-manifest.json"),
                 "unique complete retained-raw census with its original role")
            parse(raw)
            raw_census_found = True
        verified.append({key: row[key] for key in ("path", "bytes", "sha256", "source_path", "source_mode", "sha")})
        total += len(raw)
    need(total == SELECTED_BYTES and raw_census_found, "all original selected bytes and retained-raw census present")
    expected_size = ((at + 1024 + 10239) // 10240) * 10240
    need(len(tar) == expected_size and tar[at:] == bytes(expected_size - at),
         "exact canonical two-block TAR end and zero record padding without hidden members or tail")
    for path, digest in bound:
        regular(path, digest)
    return dict(schema="heptatorch.pool344.selected-records-lossless-readback.v1",
                status="PASS_COMPLETE_SELECTED_RECORD_SERIALIZATION", selected_files=SELECTED_FILES,
                selected_bytes=SELECTED_BYTES, selected_members_verified=verified,
                original_manifest_sha256=ORIGINAL_MANIFEST, archive_json_sha256=sha(index_raw),
                xz_sha256=sha(compressed), xz_bytes=len(compressed), tar_sha256=sha(tar), tar_bytes=len(tar),
                strict_base64_parts=len(parts), single_XZ_stream=True, complete_regular_TAR_members=True,
                no_unused_or_trailing_input=True, complete_selected_paths_modes_and_bytes_verified=True,
                retained_raw_census_sha256=RAW_CENSUS, retained_raw_files=RAW_FILES,
                retained_raw_bytes=RAW_BYTES, complete_retained_raw_set_in_archive=False,
                native_or_Torch_or_compiler_executed=False, archived_source_executed=False,
                numerical_qualification_reexecuted=False, combined938_numeric_credit=False,
                all_serialized_inputs_unchanged=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("bundle", type=Path)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    report = verify(args.bundle)
    raw = (json.dumps(report, indent=2, sort_keys=True, allow_nan=False) + "\n").encode()
    if args.output:
        with args.output.open("xb") as stream:
            stream.write(raw)
    print(json.dumps({key: report[key] for key in ("status", "selected_files", "selected_bytes", "xz_sha256",
                     "native_or_Torch_or_compiler_executed", "complete_retained_raw_set_in_archive")}, sort_keys=True))


if __name__ == "__main__":
    main()
