"""Restore complete original byte records from a pinned, single-member gzip archive."""
import argparse
import base64
import hashlib
import json
from pathlib import Path
import stat
import zlib


def need(value, message):
    if not value:
        raise ValueError(message)


def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def encoded(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()


def write(path, raw, mode=0o644):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("xb") as stream:
        stream.write(raw)
    path.chmod(mode)
    need(path.read_bytes() == raw and stat.S_IMODE(path.stat().st_mode) == mode,
         "whole restored bytes and mode")


def restore(index_path, archive_path, output):
    index_raw = index_path.read_bytes()
    index = json.loads(index_raw)
    archive = archive_path.read_bytes()
    need(pin(archive) == index["archive"], "whole compressed archive")
    decoder = zlib.decompressobj(31)
    envelope = decoder.decompress(archive) + decoder.flush()
    need(decoder.eof and not decoder.unused_data and not decoder.unconsumed_tail,
         "single complete gzip member, CRC, EOF and no appended data")
    need(pin(envelope) == index["envelope"], "whole original envelope")
    data = json.loads(envelope)
    rows = data["files"]
    expected = {row["path"]: row for row in index["files"]}
    need(len(rows) == len(expected) == index["original_files"], "full unique record set")
    prepared, seen = [], set()
    for row in rows:
        rel = Path(row["path"])
        need(not rel.is_absolute() and rel.parts and ".." not in rel.parts
             and "." not in rel.parts and str(rel) == row["path"]
             and row["path"] not in seen, "unique ordinary relative record path")
        seen.add(row["path"])
        wanted = expected[row["path"]]
        raw = base64.b64decode(row["data_base64"], validate=True)
        need(pin(raw) == {k: row[k] for k in ("bytes", "sha256")}
             == {k: wanted[k] for k in ("bytes", "sha256")}, "whole original record")
        need(row["mode"] == wanted["mode"] and row["mode"] in (0o644, 0o755),
             "original file mode")
        prepared.append((rel, raw, row["mode"]))
    need(seen == set(expected) and sum(len(raw) for _, raw, _ in prepared)
         == index["original_bytes"], "all original bytes")
    output.mkdir(parents=True, exist_ok=False)
    for rel, raw, mode in prepared:
        write(output / "originals" / rel, raw, mode)
    write(output / "index.json", index_raw)
    write(output / "complete-records.json.gz", archive)
    need(index_path.read_bytes() == index_raw and archive_path.read_bytes() == archive,
         "all inputs unchanged")
    report = dict(status="PASS_COMPLETE_ORIGINAL_RECORD_RESTORE",
                  original_files=len(prepared), original_bytes=index["original_bytes"],
                  archive=pin(archive), envelope=pin(envelope), index=pin(index_raw),
                  all_bytes_and_modes_rechecked=True, gzip_CRC_and_EOF_checked=True,
                  new_native_executed=False, new_Torch_executed=False,
                  new_physical_admission_granted=False)
    write(output / "restore-report.json", encoded(report))
    return report


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--index", type=Path, default=Path(__file__).with_name("index.json"))
    parser.add_argument("--archive", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    archive = args.archive
    if archive is None:
        directory = Path(__file__).parent
        parts = json.loads((directory / "archive-parts.json").read_bytes())
        blocks = []
        for ordinal, row in enumerate(parts["parts"]):
            need(row["ordinal"] == ordinal and Path(row["path"]).name == row["path"],
                 "ordered archive part")
            encoded_part = (directory / row["path"]).read_bytes()
            need(pin(encoded_part) == row["encoded"], "whole encoded part")
            need(encoded_part.endswith(b"\n"), "exact encoded part line ending")
            raw = base64.b64decode(encoded_part[:-1], validate=True)
            need(pin(raw) == row["raw"], "whole decoded part")
            blocks.append(raw)
        packed = b"".join(blocks)
        need(pin(packed) == parts["archive"], "full reconstructed archive")
        archive = args.output.with_name(args.output.name + ".archive.json.gz")
        write(archive, packed)
    print(json.dumps(restore(args.index, archive, args.output), sort_keys=True))


if __name__ == "__main__":
    main()

