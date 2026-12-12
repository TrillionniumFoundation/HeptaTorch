"""Verify the complete fixed cold/native archive without executing its programs."""
import argparse
import gzip
import hashlib
import io
import json
from pathlib import Path, PurePosixPath
import stat
import tarfile


ARCHIVE_SHA = "7a0ca7f626c8699349c800a70b3eeebef94682cecbdb3589b2e012b70eb0427b"
MANIFEST_SHA = "bc7c2e4619b3b5a9899f5238216e56185ea9572ac4b81fbd127340ed9ef77551"
COMPRESSED_MANIFEST_SHA = "85b38c4f09a7284b441bd624448ed3f123afcc72fb57c6f7c3675707fca68c8d"
PARTS = (
    (8294400, "fc9a14f929f78869ffce4d83e59a150c91ad533926f5585d0acc34cf0da1c414"),
    (8294400, "ee4199519db7552297f8958bcda2b546e85272a573c8c67d56ac91b253d1c65e"),
    (682605, "99bdb32bae4705cd74621e2371c937ff5952060686c809fb0a87592b1df6f71d"),
)
REPORTS = {
    "cold/native/build.json": "a31394b4b9bc683c2e5c89b829c2857f7ab9313f0b1c6adfd4a5cbe9f76a843f",
    "execution/native/report.json": "9aa68bdd974fc2ce377f96d8658a6ac88d962db90113d3555157073d03156269",
    "execution/pure.json": "dbb86e8fbee76aaaf4178ddfae7261b1d76c768574c2143ee073830df42dcde0",
}


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def need(condition, message):
    if not condition:
        raise ValueError("F32 archive: " + message)


def safe_name(name):
    p = PurePosixPath(name)
    need(not p.is_absolute() and bool(p.parts) and ".." not in p.parts
         and "." not in p.parts and str(p) == name, "literal relative file path")
    return p


def verify(directory, restore=None):
    directory = Path(directory).resolve()
    compressed_manifest = (directory / "manifest.json.gz").read_bytes()
    need(len(compressed_manifest) == 933677
         and sha(compressed_manifest) == COMPRESSED_MANIFEST_SHA,
         "complete compressed manifest identity")
    manifest_raw = gzip.decompress(compressed_manifest)
    need(len(manifest_raw) == 2936344 and sha(manifest_raw) == MANIFEST_SHA,
         "complete original manifest identity")
    manifest = json.loads(manifest_raw)
    need(manifest["file_count"] == len(manifest["files"]) == 11613
         and manifest["total_file_bytes"] == 68947547,
         "the fixed complete original file population")
    expected = {}
    for row in manifest["files"]:
        safe_name(row["path"])
        need(row["path"] not in expected, "no duplicate manifest entry")
        expected[row["path"]] = row
    chunks = []
    for index, (length, digest) in enumerate(PARTS):
        raw = (directory / ("records.tar.gz.part-%03d" % index)).read_bytes()
        need(len(raw) == length and sha(raw) == digest, "complete archive part identity")
        chunks.append(raw)
    archive = b"".join(chunks)
    need(len(archive) == 17271405 and sha(archive) == ARCHIVE_SHA,
         "complete original archive identity")
    destination = None
    if restore is not None:
        destination = Path(restore).absolute()
        need(not destination.exists(), "restore destination must be new")
        destination.mkdir(parents=True, exist_ok=False)
    seen = set()
    total = 0
    selected = {}
    with tarfile.open(fileobj=io.BytesIO(archive), mode="r:gz") as source:
        for member in source:
            name = member.name
            safe_name(name)
            need(member.isfile() and name not in seen, "only unique regular file members")
            seen.add(name)
            reader = source.extractfile(member)
            need(reader is not None, "readable complete member")
            raw = reader.read()
            need(len(raw) == member.size, "entire original member bytes")
            if name == "bundle-manifest.json":
                need(raw == manifest_raw, "inner and external original manifests coincide")
            else:
                need(name in expected, "no unlisted original member")
                row = expected[name]
                need(len(raw) == row["bytes"] and sha(raw) == row["sha256"]
                     and stat.S_IMODE(member.mode) == row["mode"],
                     "original member size, SHA-256 and mode")
                total += len(raw)
                if name in REPORTS:
                    need(sha(raw) == REPORTS[name], "original actual report identity")
                    selected[name] = json.loads(raw)
            if destination is not None:
                path = destination.joinpath(*PurePosixPath(name).parts)
                path.parent.mkdir(parents=True, exist_ok=True)
                with path.open("xb") as output:
                    output.write(raw)
                path.chmod(stat.S_IMODE(member.mode))
    need(seen == set(expected) | {"bundle-manifest.json"}
         and total == 68947547 and set(selected) == set(REPORTS),
         "all original files and exact total retained")
    native = selected["execution/native/report.json"]
    pure = selected["execution/pure.json"]
    need(native["native_executed"] is True and native["cases"] == pure["cases"] == 496
         and native["binary_calls"] == pure["binary_calls"] == 1488
         and native["frames"] == pure["frames"] == 3503
         and native["owner_observations"] == pure["owner_observations"] == 3472
         and pure["execution_report_sha256"] == REPORTS["execution/native/report.json"],
         "original native and complete replay reports agree")
    return {
        "schema": "heptatorch.f32-binary1525.fixed-archive-byte-verification.v1",
        "status": "PASS_ALL_ORIGINAL_COLD_NATIVE_ARCHIVE_BYTES",
        "archive_sha256": ARCHIVE_SHA, "manifest_sha256": MANIFEST_SHA,
        "original_files": len(expected), "original_file_bytes": total,
        "all_member_bytes_and_modes_verified": True,
        "original_report_sha256": REPORTS,
        "restored": destination is not None,
        "native_executed": False, "torch_executed": False,
        "numerical_replay_performed_by_this_reader": False,
        "reference_included": False, "full_pytorch_rewrite_complete": False,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive-directory", required=True)
    parser.add_argument("--restore")
    parser.add_argument("--output", required=True)
    args = parser.parse_args()
    report = verify(args.archive_directory, args.restore)
    raw = (json.dumps(report, sort_keys=True, indent=2) + "\n").encode()
    Path(args.output).write_bytes(raw)
    print(raw.decode(), end="")


if __name__ == "__main__":
    main()
