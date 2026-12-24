"""Verify the exact public projection membership, bytes and privacy constraints."""
import base64
import hashlib
import json
from pathlib import Path
import re
import stat
import sys

HOME = re.compile(r"/(?:home|Users)/[^/\\\s\"'<>]+")
IP = re.compile(r"(?<![0-9])(?:[0-9]{1,3}\.){3}[0-9]{1,3}(?![0-9])")
HEX = re.compile(r"[0-9a-fA-F]+")
B64 = re.compile(r"[A-Za-z0-9+/]+={0,2}")
TOKEN = re.compile(r"(?<![A-Za-z0-9_])[A-Za-z0-9+/=_-]{24,}(?![A-Za-z0-9_])")
CODE = re.compile(r"(?m)^(?:import |from [A-Za-z_].* import |def [A-Za-z_]|class [A-Za-z_]|fn [A-Za-z_].*effects\()")
COMPRESSED = (bytes.fromhex("fd377a585a00"), bytes.fromhex("1f8b"), b"PK", b"BZh")

def fingerprint(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}

def reveal(text):
    text = text.replace("\\/", "/")
    return re.sub(r"\\u([0-9a-fA-F]{4})", lambda m: chr(int(m.group(1), 16)), text)

def sensitive(text):
    text = reveal(text)
    if HOME.search(text):
        return True
    for m in IP.finditer(text):
        a, b, c, d = map(int, m.group().split("."))
        if max(a, b, c, d) <= 255 and (
            a == 10 or (a == 172 and 16 <= b <= 31) or
            (a == 192 and b == 168) or (a == 100 and 64 <= b <= 127)
        ):
            return True
    return False

def decoded_tokens(text):
    if len(text) >= 2 and len(text) % 2 == 0 and HEX.fullmatch(text):
        yield "hex", bytes.fromhex(text)
    elif len(text) >= 16 and len(text) % 4 == 0 and B64.fullmatch(text):
        try:
            raw = base64.b64decode(text, validate=True)
        except Exception:
            return
        if base64.b64encode(raw).decode() == text:
            yield "base64", raw
    for m in TOKEN.finditer(text):
        t = m.group()
        if t == text:
            continue
        if len(t) % 2 == 0 and HEX.fullmatch(t):
            yield "hex", bytes.fromhex(t)
        elif len(t) % 4 == 0 and B64.fullmatch(t):
            try:
                raw = base64.b64decode(t, validate=True)
            except Exception:
                continue
            if base64.b64encode(raw).decode() == t:
                yield "base64", raw

def inspect_text(text, depth=0):
    if depth > 32:
        raise AssertionError("nested representation depth")
    assert not sensitive(text), "unredacted private identity"
    t = text.strip()
    if t[:1] in ('{', '[', '"'):
        try:
            v = json.loads(t)
        except Exception:
            pass
        else:
            if isinstance(v, (dict, list, str)):
                inspect_value(v, depth + 1)
    for kind, raw in decoded_tokens(text):
        assert not sensitive(raw.decode("latin1")), "encoded private identity"
        assert not ((kind == "base64" or len(raw) > 256) and any(raw.startswith(m) for m in COMPRESSED)), "compressed stream published"
        try:
            decoded = raw.decode("utf-8")
        except UnicodeDecodeError:
            continue
        if decoded.strip()[:1] in ('{', '[', '"'):
            try:
                v = json.loads(decoded)
            except Exception:
                continue
            if isinstance(v, (dict, list, str)):
                inspect_value(v, depth + 1)

def inspect_value(value, depth=0):
    if isinstance(value, dict):
        for key, item in value.items():
            inspect_text(str(key), depth)
            inspect_value(item, depth)
    elif isinstance(value, list):
        for item in value:
            inspect_value(item, depth)
    elif isinstance(value, str):
        inspect_text(value, depth)
        assert not ("\n" in value and CODE.search(value)), "embedded execution script"

def main():
    root = Path(__file__).resolve().parent
    manifest_path = root / "MANIFEST.json"
    manifest = json.loads(manifest_path.read_bytes())
    assert manifest["schema"] == "public_privacy_projection_membership_v1"
    expected = set(manifest["files"]) | {"MANIFEST.json"}
    actual = set()
    for path in root.rglob("*"):
        mode = path.lstat().st_mode
        assert not stat.S_ISLNK(mode), "symlink"
        if path.is_file():
            assert stat.S_ISREG(mode)
            actual.add(path.relative_to(root).as_posix())
    assert actual == expected, {"missing": sorted(expected-actual), "extra": sorted(actual-expected)}
    total = 0
    for relative, expected_pin in sorted(manifest["files"].items()):
        assert relative == str(Path(relative)) and not Path(relative).is_absolute()
        assert ".." not in Path(relative).parts
        assert relative == "verify.py" or Path(relative).suffix in (".json", ".txt", ".md")
        raw = (root / relative).read_bytes()
        assert fingerprint(raw) == expected_pin, relative
        text = raw.decode("utf-8")
        total += len(raw)
        if relative == "verify.py":
            assert not sensitive(text)
        elif relative.endswith(".json"):
            inspect_value(json.loads(text))
        else:
            inspect_text(text)
    inspect_value(manifest)
    index = json.loads((root / "INDEX.json").read_bytes())
    for logical, record in index["logical_files"].items():
        public = record["public"]
        assert manifest["files"][public["file"]] == {
            k: public[k] for k in ("bytes", "sha256")
        }, logical
        assert record["original"]["sha256"] and "bytes" in record["original"]
    assert manifest["native_tests_executed_by_projection"] is False
    print(json.dumps({
        "status": "PASS_PUBLIC_PROJECTION_INTEGRITY",
        "namespace": manifest["namespace"],
        "physical_files": len(actual),
        "logical_evidence_files": len(index["logical_files"]),
        "manifest": fingerprint(manifest_path.read_bytes()),
        "listed_bytes": total,
        "native_or_oracle_executed": False,
        "original_archive_publicly_restorable": False
    }, sort_keys=True))

if __name__ == "__main__":
    main()
