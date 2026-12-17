#!/usr/bin/env python3
"""Restore the complete failed and succeeding source preflights without execution."""
import argparse
import base64
import hashlib
import io
import json
import lzma
from pathlib import Path, PurePosixPath
import stat
import sys
import tarfile

HERE = Path(__file__).resolve().parent


def need(ok, message):
    if not ok:
        raise ValueError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,
         "real assertion-enabled isolated restoration")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    output = args.output.absolute()
    need(not output.exists() and output.resolve() == output, "fresh canonical output")
    original = (HERE / "manifest.json").read_bytes()
    manifest = json.loads(original)
    need(manifest["schema"] == "heptatorch.workspace32.CI-source-preflight-complete-physical.v1",
         "complete original source-preflight capsule")
    members, archive = manifest["files"], manifest["archive"]
    text = (HERE / archive["path"]).read_bytes()
    need(len(text) == archive["text_bytes"] and sha(text) == archive["text_sha256"],
         "entire Git base64 text")
    packed = base64.b64decode(text.strip(), validate=True)
    need(len(packed) == archive["decoded_bytes"] and sha(packed) == archive["decoded_sha256"],
         "entire original compressed archive")
    decoder = lzma.LZMADecompressor(format=lzma.FORMAT_XZ)
    raw = decoder.decompress(packed, max_length=manifest["payload_bytes"] + len(members) * 4096 + 1048576)
    need(decoder.eof and not decoder.unused_data, "one complete XZ stream")
    output.mkdir(parents=True)
    seen = set()
    with tarfile.open(fileobj=io.BytesIO(raw), mode="r:") as source:
        for member in source:
            relative = PurePosixPath(member.name)
            need(not relative.is_absolute() and ".." not in relative.parts
                 and str(relative) == member.name and "\\" not in member.name,
                 "safe original member name")
            need(member.isfile() and member.name in members and member.name not in seen,
                 "unique declared regular member")
            wanted = members[member.name]
            need(member.mode == wanted["mode"] and member.size == wanted["bytes"]
                 and member.uid == member.gid == member.mtime == 0, "original mode and canonical metadata")
            payload = source.extractfile(member).read()
            need(len(payload) == wanted["bytes"] and sha(payload) == wanted["sha256"], "complete original member")
            path = output.joinpath(*relative.parts)
            path.parent.mkdir(parents=True, exist_ok=True)
            with path.open("xb") as target:
                target.write(payload)
            path.chmod(wanted["mode"])
            seen.add(member.name)
        need(all(byte == 0 for byte in raw[source.offset:]), "only canonical zero tar padding")
    need(seen == set(members) and len(seen) == manifest["file_count"], "all complete original files")
    for name, wanted in members.items():
        path = output / name
        need(path.is_file() and not path.is_symlink() and path.stat().st_nlink == 1
             and stat.S_IMODE(path.stat().st_mode) == wanted["mode"], "restored complete physical file")
        payload = path.read_bytes()
        need(len(payload) == wanted["bytes"] and sha(payload) == wanted["sha256"],
             "second full read of every original byte")
    need((HERE / "manifest.json").read_bytes() == original, "original manifest unchanged")
    report = dict(status="PASS_ALL_COMPLETE_SOURCE_PREFLIGHT_FILES_AND_MODES_RESTORED",
        files=len(members), payload_bytes=manifest["payload_bytes"],
        manifest_sha256=sha(original), original_failed_exit=1, succeeding_source_exit=0,
        native_executed=False, original59_qualified=False)
    with output.with_name(output.name + "-restore-report.json").open("x") as stream:
        stream.write(json.dumps(report, sort_keys=True, indent=2) + "\n")
    print(json.dumps(report, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

