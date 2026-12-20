"""Verify and restore complete native detached-leaf repair evidence."""
import argparse
import base64
import hashlib
import io
import json
import os
from pathlib import Path, PurePosixPath
import stat
import sys
import tarfile
import zlib

SCHEMA = "heptatorch.f64-detach-leaf.complete-evidence.v3"


def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def need(condition, message):
    if not condition:
        raise ValueError(message)


def load_bundle(bundle, index_sha256):
    raw_index = (bundle / "index.json").read_bytes()
    need(pin(raw_index)["sha256"] == index_sha256, "complete expected index identity")
    index = json.loads(raw_index)
    need(index["schema"] == SCHEMA and index["chunk_bytes"] == 49152
         and index["encoded_chunk_bytes"] == 65537, "fixed schema and transport sizes")
    chunks = []
    need(index["chunks"], "nonempty complete compressed transport")
    for number, entry in enumerate(index["chunks"]):
        need(entry["path"] == "parts/" + str(number).zfill(4) + ".b64", "contiguous fixed chunk names")
        encoded = (bundle / entry["path"]).read_bytes()
        need(len(encoded) == 65537 and encoded[-1:] == b"\n"
             and pin(encoded) == entry["encoded"], "whole encoded chunk")
        decoded = base64.b64decode(encoded[:-1], validate=True)
        need(len(decoded) == 49152 and pin(decoded) == entry["decoded"]
             and base64.b64encode(decoded) + b"\n" == encoded, "canonical complete decoded chunk")
        chunks.append(decoded)
    need({p.name for p in (bundle / "parts").iterdir()} == {Path(e["path"]).name for e in index["chunks"]},
         "closed whole chunk population")
    padded = b"".join(chunks)
    need(pin(padded) == index["padded_compressed"], "whole padded compressed transport")
    size, padding = index["compressed"]["bytes"], index["padding_bytes"]
    need(type(padding) is int and 0 <= padding < 49152 and len(padded) == size + padding,
         "exact final transport padding")
    need(padded[size:] == b"\0" * padding, "all declared padding bytes are zero")
    compressed = padded[:size]
    need(pin(compressed) == index["compressed"], "whole actual compressed stream")
    decoder = zlib.decompressobj(16 + zlib.MAX_WBITS)
    raw = decoder.decompress(compressed) + decoder.flush()
    need(decoder.eof and not decoder.unused_data and not decoder.unconsumed_tail,
         "one complete gzip stream with CRC and EOF")
    need(pin(raw) == index["tar"], "whole decompressed tar stream")
    expected = {entry["path"]: entry for entry in index["members"]}
    need(len(expected) == len(index["members"]) == index["member_count"], "unique declared member set")
    files, observed = [], set()
    with tarfile.open(fileobj=io.BytesIO(raw), mode="r:") as archive:
        for member in archive.getmembers():
            path = PurePosixPath(member.name)
            need(not path.is_absolute() and path.parts and ".." not in path.parts and "." not in path.parts
                 and member.name == path.as_posix(), "safe member path")
            need(member.isfile() and member.name not in observed and member.name in expected,
                 "unique expected regular member")
            observed.add(member.name)
            wanted = expected[member.name]
            data = archive.extractfile(member).read()
            need(pin(data) == {key: wanted[key] for key in ("bytes", "sha256")}
                 and member.mode == wanted["mode"], "whole member bytes and mode")
            files.append((path, data, member.mode))
    need(observed == set(expected) and sum(len(data) for _, data, _ in files) == index["member_bytes"],
         "entire original member population")
    return raw_index, index, files


def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "use checked Python -I -S -B")
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--bundle", type=Path, required=True)
    parser.add_argument("--index-sha256", required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    raw_index, index, files = load_bundle(args.bundle, args.index_sha256)
    output = args.output.absolute()
    output.mkdir(parents=True, exist_ok=False)
    for path, data, mode in files:
        target = output.joinpath(*path.parts)
        target.parent.mkdir(parents=True, exist_ok=True)
        with target.open("xb") as stream:
            stream.write(data)
        os.chmod(target, mode)
        need(target.read_bytes() == data and stat.S_IMODE(target.stat().st_mode) == mode,
             "fresh physical member restoration")
    report = dict(schema="heptatorch.f64-detach-leaf.evidence-restoration.v3", status="PASS",
                  index=pin(raw_index), files=len(files), bytes=index["member_bytes"], output=str(output),
                  physical_files_are_new=True, archived_code_executed=False,
                  native_executable_executed=False, historical_physical_identity_transferred=False)
    with (output / "restoration.json").open("x") as stream:
        stream.write(json.dumps(report, sort_keys=True, indent=2) + "\n")
    print(json.dumps(report, sort_keys=True))


if __name__ == "__main__":
    main()
