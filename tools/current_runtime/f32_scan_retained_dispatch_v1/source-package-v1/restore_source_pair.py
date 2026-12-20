from __future__ import annotations
import argparse, base64, hashlib, io, json, tarfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent

def pin(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}

def verified_sources():
    if not __debug__:
        raise RuntimeError("assertion checking must be enabled")
    index = json.loads((ROOT / "source-pair-index.json").read_bytes())
    encoded = bytearray()
    for row in index["parts"]:
        raw = (ROOT / row["path"]).read_bytes()
        assert pin(raw) == {k: row[k] for k in ("bytes", "sha256")}
        encoded.extend(raw)
    encoded = bytes(encoded)
    assert pin(encoded) == index["base64"]
    archive = base64.b64decode(encoded, validate=True)
    assert base64.b64encode(archive) == encoded and pin(archive) == index["archive"]
    result = {}
    with tarfile.open(fileobj=io.BytesIO(archive), mode="r:*") as tar:
        for member in tar:
            assert member.isfile() and member.name not in result and member.mode == 0o644
            stream = tar.extractfile(member)
            assert stream is not None
            result[member.name] = stream.read()
    expected = {row["path"]: {k: row[k] for k in ("bytes", "sha256")} for row in index["members"]}
    assert set(result) == set(expected) == {"baseline-runtime.hepta", "candidate-runtime.hepta"}
    assert all(pin(result[name]) == identity for name, identity in expected.items())
    return result, index

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    sources, index = verified_sources()
    args.output.mkdir(parents=True, exist_ok=True)
    for name, data in sources.items():
        target = args.output / name
        if target.exists():
            assert target.is_file() and not target.is_symlink() and target.read_bytes() == data
        else:
            with target.open("xb") as stream:
                stream.write(data)
    print(json.dumps({"status": "PASS_COMPLETE_SOURCE_PAIR", "members": index["members"]}, sort_keys=True))

if __name__ == "__main__":
    main()
