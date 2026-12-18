"""Restore and verify every complete file in the source-only evidence archive."""
import argparse
import base64
import hashlib
import io
import json
from pathlib import Path, PurePosixPath
import tarfile


def need(value, message):
    if not value:
        raise ValueError("FE3485 evidence readback: " + message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--manifest", type=Path, default=Path(__file__).with_name("evidence.json"))
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    manifest = json.loads(args.manifest.read_bytes())
    chunks = []
    for row in manifest["chunks"]:
        need(Path(row["file"]).name == row["file"], "simple chunk filename")
        raw = (args.manifest.parent/row["file"]).read_bytes()
        need(len(raw) == row["bytes"] and sha(raw) == row["sha256"], "entire encoded chunk")
        chunks.append(raw)
    encoded = b"".join(chunks)
    need(len(encoded) == manifest["base64"]["bytes"] and sha(encoded) == manifest["base64"]["sha256"],
         "entire ordered base64 stream")
    archive = base64.b64decode(encoded, validate=True)
    need(len(archive) == manifest["archive"]["bytes"] and sha(archive) == manifest["archive"]["sha256"],
         "entire original compressed archive")
    expected = {r["path"]: r for r in manifest["members"]}
    need(len(expected) == len(manifest["members"]), "unique complete file inventory")
    args.output.mkdir(parents=True, exist_ok=False)
    with tarfile.open(fileobj=io.BytesIO(archive), mode="r:*") as stream:
        members = stream.getmembers()
        need(len(members) == len(expected) and {m.name for m in members} == set(expected),
             "all and only the full declared archive members")
        for member in members:
            name = PurePosixPath(member.name)
            need(member.isfile() and not name.is_absolute() and ".." not in name.parts
                 and str(name) == member.name and "\\" not in member.name, "regular safe complete member")
            raw = stream.extractfile(member).read()
            row = expected[member.name]
            need(len(raw) == row["bytes"] and sha(raw) == row["sha256"], "entire original member: " + member.name)
            target = args.output.joinpath(*name.parts)
            target.parent.mkdir(parents=True, exist_ok=True)
            with target.open("xb") as output:
                output.write(raw)
            need(target.read_bytes() == raw, "complete restored member readback")
    print(json.dumps(dict(status="PASS_COMPLETE_SOURCE_EVIDENCE_READBACK_ONLY", files=len(expected),
        bytes=sum(r["bytes"] for r in expected.values()), output=str(args.output),
        native_execution_performed=False), sort_keys=True))


if __name__ == "__main__":
    main()
