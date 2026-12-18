"""Restore every complete independent sub36 readback output from immutable parts."""
import argparse
import base64
import hashlib
import io
import json
import os
from pathlib import Path, PurePosixPath
import stat
import tarfile
import zlib


def need(value, message):
    if not value:
        raise ValueError(message)


def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def read(path):
    first = path.lstat()
    need(stat.S_ISREG(first.st_mode) and first.st_nlink == 1, "regular single-link input")
    raw = path.read_bytes()
    last = path.lstat()
    fields = ("st_dev", "st_ino", "st_size", "st_mode", "st_mtime_ns", "st_ctime_ns", "st_nlink")
    need(len(raw) == first.st_size and all(getattr(first, k) == getattr(last, k) for k in fields),
         "complete stable input")
    return raw


def relative(name):
    need(type(name) is str and name and not name.startswith("/"), "relative output path")
    path = PurePosixPath(name)
    need(str(path) == name and all(p not in ("", ".", "..") for p in path.parts),
         "canonical output path")
    return name


def restore(directory, output):
    transport_raw = read(directory / "complete-outputs-transport.json")
    transport = json.loads(transport_raw)
    chunks = []
    inputs = {}
    next_offset = 0
    for row in transport["parts"]:
        name = relative(row["path"])
        raw = read(directory / name)
        need(pin(raw) == row["pin"] and row["offset"] == next_offset,
             "complete contiguous immutable transport part")
        next_offset += len(raw)
        need(row["end"] == next_offset, "whole transport part extent")
        inputs[name] = row["pin"]
        chunks.append(raw)
    encoded = b"".join(chunks)
    need(pin(encoded) == transport["base64"], "whole original base64 bytes")
    need(encoded.endswith(b"\n") and b"\n" not in encoded[:-1], "single base64 line")
    packed = base64.b64decode(encoded[:-1], validate=True)
    need(pin(packed) == transport["gzip"], "whole original gzip bytes")
    decoder = zlib.decompressobj(16 + zlib.MAX_WBITS)
    raw = decoder.decompress(packed, transport["tar"]["bytes"] + 1)
    need(decoder.eof and not decoder.unused_data and not decoder.unconsumed_tail,
         "one complete gzip with CRC and EOF")
    raw += decoder.flush()
    need(pin(raw) == transport["tar"], "whole original tar bytes")
    manifest_raw = read(directory / "complete-outputs-manifest.json")
    need(pin(manifest_raw) == transport["manifest"], "whole complete output manifest")
    manifest = json.loads(manifest_raw)
    need(not output.exists(), "fresh restoration output")
    output.mkdir(mode=0o700, parents=True)
    files = {}
    with tarfile.open(fileobj=io.BytesIO(raw), mode="r:") as archive:
        for member in archive:
            name = relative(member.name)
            need(member.isfile() and not member.linkname and name not in files
                 and name in manifest["files"], "unique expected regular member")
            stream = archive.extractfile(member)
            need(stream is not None, "complete member stream")
            data = stream.read()
            actual = dict(**pin(data), mode=member.mode)
            need(actual == manifest["files"][name] and member.size == len(data),
                 "whole archived output bytes and mode")
            target = output / name
            target.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
            fd = os.open(target, os.O_WRONLY | os.O_CREAT | os.O_EXCL, member.mode)
            with os.fdopen(fd, "wb") as stream:
                stream.write(data)
            os.chmod(target, member.mode)
            need(dict(**pin(read(target)), mode=stat.S_IMODE(target.lstat().st_mode)) == actual,
                 "complete restored output reread")
            files[name] = actual
            final = (member.offset_data + member.size + 511) // 512 * 512
        need(raw[final:] and not any(raw[final:]), "exact terminal tar padding")
    need(files == manifest["files"] and len(files) == manifest["file_count"]
         and sum(x["bytes"] for x in files.values()) == manifest["file_bytes"],
         "complete original output population")
    for name, expected in inputs.items():
        need(pin(read(directory / name)) == expected, "every transport input reread")
    need(read(directory / "complete-outputs-transport.json") == transport_raw
         and read(directory / "complete-outputs-manifest.json") == manifest_raw,
         "whole transport and manifest reread")
    return dict(status="PASS_ALL_COMPLETE_PHYSICAL_READBACK_OUTPUTS_RESTORED",
        files=len(files), bytes=sum(x["bytes"] for x in files.values()),
        complete_original_outputs=files, transport=pin(transport_raw),
        manifest=pin(manifest_raw), gzip=transport["gzip"], tar=transport["tar"],
        original_native_torch_or_replay_executed=False)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--directory", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    report = restore(args.directory, args.output)
    raw = (json.dumps(report, sort_keys=True, indent=2) + "\n").encode()
    path = args.output.parent / (args.output.name + "-restoration.json")
    with path.open("xb") as stream:
        stream.write(raw)
    need(read(path) == raw, "complete restoration report reread")
    print(json.dumps({k: report[k] for k in ("status", "files", "bytes")}, sort_keys=True))


if __name__ == "__main__":
    main()

