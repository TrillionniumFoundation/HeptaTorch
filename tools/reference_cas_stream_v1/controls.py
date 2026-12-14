#!/usr/bin/env python3
"""Exercise full-object/census checks beyond a compressed-file checksum."""
import argparse
import hashlib
import importlib.util
import io
import json
from pathlib import Path
import tarfile
import tempfile

HERE = Path(__file__).resolve().parent


def load():
    spec = importlib.util.spec_from_file_location("cas_stream_reader_controls", HERE / "verify.py")
    result = importlib.util.module_from_spec(spec)
    exec(compile((HERE / "verify.py").read_bytes(), str(HERE / "verify.py"), "exec"), result.__dict__)
    return result


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest(),
                git_blob_sha1=hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest())


def write(path, value):
    raw = (json.dumps(value, sort_keys=True, allow_nan=False) + "\n").encode()
    path.write_bytes(raw)
    return identity(raw)


def fixture(root, mutation):
    root.mkdir()
    payloads = [b"first complete object\n", b"second object\n"]
    rows = [dict(identity(raw), absolute_original="/historical/" + str(i),
                 restore_path="reference/" + str(i), mode="0o600") for i, raw in enumerate(payloads)]
    rows.append(dict(rows[0], restore_path="source/alias", absolute_original="/historical/alias", mode="0o400"))
    objects = [("objects/" + identity(raw)["sha256"], raw, 0o444, tarfile.REGTYPE, {}) for raw in payloads]
    catalog = dict(schema="heptatorch.dimensions1409.complete-source-cold-reference-catalog.v1",
                   members=rows, original_files=3, original_bytes=sum(r["bytes"] for r in rows),
                   unique_objects=2, unique_bytes=sum(map(len, payloads)), source_sha256="0" * 64)
    manifest = dict(schema="heptatorch.dimensions1409.archive-split.v1",
                    **{key: catalog[key] for key in ("original_files", "original_bytes", "unique_objects",
                                                     "unique_bytes", "source_sha256")})
    if mutation == "duplicate-object": objects.append(objects[0])
    if mutation == "missing-object": objects.pop()
    if mutation == "extra-object": objects.append(("objects/" + "f" * 64, b"extra", 0o444, tarfile.REGTYPE, {}))
    if mutation == "changed-object": objects[0] = (objects[0][0], b"X" + payloads[0][1:], *objects[0][2:])
    if mutation == "wrong-object-size": objects[0] = (objects[0][0], payloads[0][:-1], *objects[0][2:])
    if mutation == "writable-object": objects[0] = (*objects[0][:2], 0o644, *objects[0][3:])
    if mutation == "linked-object": objects[0] = (*objects[0][:3], tarfile.SYMTYPE, {})
    if mutation == "unsafe-object-path": objects[0] = ("../outside", *objects[0][1:])
    if mutation == "unexpected-pax": objects[0] = (*objects[0][:4], {"comment": "extra"})
    if mutation == "duplicate-logical-path": rows[2]["restore_path"] = rows[0]["restore_path"]
    if mutation == "unsafe-logical-path": rows[2]["restore_path"] = "../outside"
    if mutation == "contradictory-alias": rows[2]["bytes"] += 1
    if mutation == "invalid-original-mode": rows[2]["mode"] = "0o100644"
    if mutation == "wrong-catalog-count": catalog["original_files"] += 1
    if mutation == "wrong-manifest-count": manifest["original_files"] += 1
    if mutation == "source-mismatch": manifest["source_sha256"] = "1" * 64
    if mutation == "malformed-object-hash": rows[0]["git_blob_sha1"] = "bad"
    archive = root / "archive.tar.xz"
    with tarfile.open(archive, "w:xz", format=tarfile.PAX_FORMAT) as stream:
        for name, raw, mode, kind, pax in objects:
            entry = tarfile.TarInfo(name)
            entry.mode, entry.size, entry.type, entry.pax_headers = mode, len(raw), kind, pax
            if kind == tarfile.SYMTYPE: entry.linkname = "/elsewhere"
            stream.addfile(entry, io.BytesIO(raw) if kind == tarfile.REGTYPE else None)
    if mutation == "truncated-compression": archive.write_bytes(archive.read_bytes()[:25])
    manifest["original_archive"] = identity(archive.read_bytes())
    manifest["catalog"] = write(root / "catalog.json", catalog)
    pin = write(root / "manifest.json", manifest)["sha256"]
    if mutation == "wrong-manifest-pin": pin = "f" * 64
    return archive, root / "catalog.json", root / "manifest.json", pin, payloads


class Consumer:
    def __init__(self, fail=False):
        self.raw = bytearray()
        self.fail = fail

    def feed(self, raw):
        self.raw.extend(raw)

    def finish(self):
        if self.fail:
            raise AssertionError("consumer deliberately refused complete bytes")
        return dict(identity(bytes(self.raw)), whole_object=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    reader = load()
    refusals = []
    cases = ["duplicate-object", "missing-object", "extra-object", "changed-object", "wrong-object-size",
             "writable-object", "linked-object", "unsafe-object-path", "unexpected-pax",
             "duplicate-logical-path", "unsafe-logical-path", "contradictory-alias", "invalid-original-mode",
             "wrong-catalog-count", "wrong-manifest-count", "source-mismatch", "malformed-object-hash",
             "truncated-compression", "wrong-manifest-pin", "unknown-consumer", "failed-consumer"]
    with tempfile.TemporaryDirectory(prefix="heptatorch-cas-controls-") as temporary:
        base = Path(temporary)
        archive, catalog, manifest, pin, payloads = fixture(base / "positive", "positive")
        key = identity(payloads[0])["sha256"]
        observed = reader.verify(archive, catalog, manifest, pin, {key: Consumer()})
        reader.need(observed["counts"]["original_files"] == 3
                    and observed["counts"]["unique_objects"] == 2
                    and observed["consumer_results"][key] == dict(identity(payloads[0]), whole_object=True),
                    "all aliases and complete consumer bytes survive the positive carrier")
        for case in cases:
            archive, catalog, manifest, pin, payloads = fixture(base / case, case)
            consumers = {}
            if case == "unknown-consumer": consumers["f" * 64] = Consumer()
            if case == "failed-consumer": consumers[identity(payloads[0])["sha256"]] = Consumer(True)
            try:
                reader.verify(archive, catalog, manifest, pin, consumers)
            except (AssertionError, tarfile.ReadError, EOFError, ValueError) as error:
                refusals.append(dict(case=case, type=type(error).__name__, message=str(error)))
            else:
                raise AssertionError("invalid carrier admitted: " + case)
        try:
            reader.document(b'{"same":1,"same":2}')
        except AssertionError as error:
            refusals.append(dict(case="duplicate-json-key", type=type(error).__name__, message=str(error)))
        else:
            raise AssertionError("duplicate JSON keys admitted")
    result = dict(schema="heptatorch.original-cas-stream.controls.v1", status="PASS_CARRIER_CONTROLS",
                  positives=1, refusals=len(refusals), cases=refusals,
                  fixture_manifests_rebound_to_test_member_checks=True,
                  native_executed=False, torch_executed=False)
    with args.output.open("x") as stream:
        stream.write(json.dumps(result, indent=2, sort_keys=True) + "\n")
    print(json.dumps({key: result[key] for key in ("status", "positives", "refusals")}, sort_keys=True))


if __name__ == "__main__":
    main()
