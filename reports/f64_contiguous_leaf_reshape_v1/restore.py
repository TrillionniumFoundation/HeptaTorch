"""Restore every original byte/mode in the finite native execution archive."""
import argparse
import base64
import hashlib
import io
import json
import lzma
from pathlib import Path, PurePosixPath
import tarfile


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--bundle", type=Path, default=Path(__file__).with_name("complete-native-originals-v1"))
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    manifest_raw = (args.bundle / "manifest.json").read_bytes()
    manifest = json.loads(manifest_raw)
    assert manifest["schema"] == "heptatorch.f64.contiguous-leaf-reshape.complete-originals.v1"
    chunks = []
    for row in manifest["parts"]:
        encoded = (args.bundle / row["path"]).read_bytes()
        assert len(encoded) == row["encoded_bytes"] and digest(encoded) == row["encoded_sha256"]
        raw = base64.b64decode(encoded.strip(), validate=True)
        assert len(raw) == row["bytes"] and digest(raw) == row["sha256"]
        chunks.append(raw)
    packed = b"".join(chunks)
    assert len(packed) == manifest["compressed_bytes"] and digest(packed) == manifest["compressed_sha256"]
    decoder = lzma.LZMADecompressor()
    tar_raw = decoder.decompress(packed)
    assert decoder.eof and not decoder.unused_data
    assert len(tar_raw) == manifest["tar_bytes"] and digest(tar_raw) == manifest["tar_sha256"]
    expected = {row["path"]: row for row in manifest["members"]}
    assert len(expected) == len(manifest["members"])
    actual = []
    with tarfile.open(fileobj=io.BytesIO(tar_raw), mode="r:") as tar:
        for item in tar:
            name = PurePosixPath(item.name)
            assert item.isfile() and not name.is_absolute() and ".." not in name.parts
            assert str(name) == item.name and item.name in expected
            row = expected[item.name]
            raw = tar.extractfile(item).read()
            assert item.size == row["bytes"] == len(raw)
            assert item.mode == row["mode"] and 0 <= item.mode <= 0o777
            assert digest(raw) == row["sha256"]
            actual.append((item.name, row, raw))
    assert len(actual) == len(expected) and len({name for name, _, _ in actual}) == len(expected)
    args.output.mkdir(parents=True, exist_ok=False)
    for name, row, raw in actual:
        path = args.output / name
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("xb") as stream:
            stream.write(raw)
        path.chmod(row["mode"])
        assert path.read_bytes() == raw and path.stat().st_mode & 0o777 == row["mode"]
    report = dict(status="PASS_COMPLETE_ORIGINAL_BYTE_MODE_RESTORATION",
                  manifest_sha256=digest(manifest_raw), members=len(actual),
                  original_bytes=sum(len(raw) for _, _, raw in actual),
                  compressed_sha256=digest(packed), tar_sha256=digest(tar_raw),
                  native_executed=False, torch_executed=False,
                  numerical_qualification_transferred=False)
    (args.output / "restoration.json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    print(json.dumps(report, sort_keys=True))


if __name__ == "__main__":
    main()
