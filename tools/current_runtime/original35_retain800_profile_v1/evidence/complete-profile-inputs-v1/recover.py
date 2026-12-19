"""Reconstruct complete frozen profile/input records; run no producer or oracle."""
import argparse, hashlib, json, stat, tarfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
ARCHIVE_SHA = "6e747bbb7b54623feb8e8527ec8b1d34b9fdab7006a95aa986189318d4aa1c49"
INDEX_SHA = "d982754d0a37021da0de7da87fdfbeab854c9e095cf9c232dff80ccbc2d55d80"

def need(ok, message):
    if not ok:
        raise ValueError("complete original35 records: " + message)

def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())

def encode(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()

def extract(archive, index_path, output, expected_count, expected_bytes):
    index_raw = index_path.read_bytes()
    index = json.loads(index_raw)
    need(len(index["files"]) == index["file_count"] == expected_count,
         "complete original file denominator")
    output.mkdir(parents=True, exist_ok=False)
    seen, total = set(), 0
    with tarfile.open(archive, "r:gz") as reader:
        for member in reader:
            name = Path(member.name)
            need(member.isfile() and member.name not in seen and not name.is_absolute()
                 and ".." not in name.parts and name.as_posix() == member.name,
                 "only unique canonical ordinary members")
            seen.add(member.name)
            raw = reader.extractfile(member).read()
            if member.name == "index.json":
                need(raw == index_raw, "whole original embedded index")
                continue
            row = index["files"][member.name]
            need(pin(raw) == {key: row[key] for key in ("bytes", "sha256")}
                 and member.mode == row["mode"], "complete original bytes and mode")
            target = output / name
            target.parent.mkdir(parents=True, exist_ok=True)
            with target.open("xb") as stream:
                stream.write(raw)
            target.chmod(row["mode"])
            physical = target.lstat()
            need(stat.S_ISREG(physical.st_mode) and physical.st_nlink == 1
                 and stat.S_IMODE(physical.st_mode) == row["mode"]
                 and target.read_bytes() == raw, "whole newly restored file independently reread")
            total += len(raw)
    need(set(index["files"]) <= seen and seen - set(index["files"]) in (set(), {"index.json"})
         and total == expected_bytes, "all original members and payload bytes")
    return dict(files=expected_count, payload_bytes=total, output=str(output),
                complete_bytes_and_modes_reread=True,
                original_physical_identity_claimed_for_copies=False)

def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    out = args.output.absolute()
    out.mkdir(parents=True, exist_ok=False)
    part_raw = (HERE / "parts.json").read_bytes()
    parts = json.loads(part_raw)
    index = (HERE / "index.json").read_bytes()
    need(pin(index) == dict(bytes=116735, sha256=INDEX_SHA), "entire original200 index")
    archive = out / "complete-input-and-profile-records.tar.gz"
    digest, size = hashlib.sha256(), 0
    with archive.open("xb") as target:
        for row in parts["parts"]:
            relative = Path(row["path"])
            need(not relative.is_absolute() and ".." not in relative.parts,
                 "canonical part path")
            raw = (HERE / relative).read_bytes()
            need(pin(raw) == {key: row[key] for key in ("bytes", "sha256")}, "whole transport part")
            target.write(raw)
            digest.update(raw)
            size += len(raw)
    need(size == 2076229 and digest.hexdigest() == ARCHIVE_SHA
         and parts["archive"] == dict(bytes=size, sha256=digest.hexdigest()), "entire original archive")
    top = extract(archive, HERE / "index.json", out / "original200", 200, 5026057)
    nested = out / "original200/profile-records-archive"
    need(pin((nested / "complete-profile-records.tar.gz").read_bytes()) ==
         dict(bytes=1551289, sha256="c7866926aab5bf2a675afe9e4ab1a9d2f86b8fc966a68fb9fd0b167e05b86d2c"),
         "whole embedded original profile archive")
    need(pin((nested / "index.json").read_bytes()) ==
         dict(bytes=44515, sha256="72b13fe0b655c85e0f51f7427ba83ee89221b7933049456cc559b5d5947b74da"),
         "whole embedded original profile index")
    profile = extract(nested / "complete-profile-records.tar.gz", nested / "index.json",
                      out / "original-profile84", 84, 10354305)
    result = dict(status="PASS_COMPLETE200_AND_NESTED84_RECORDS_RECONSTRUCTED_ONLY",
                  original200=top, original_profile84=profile,
                  external_materialized_repository_files=3349,
                  external_complete_validation_files=2829,
                  external_complete_validation_bytes=708963896,
                  native_executed=False, Torch_executed=False,
                  numerical_qualification_transferred=False)
    with (out / "report.json").open("xb") as target:
        target.write(encode(result))
    print(json.dumps(result, sort_keys=True), flush=True)

if __name__ == "__main__":
    main()
