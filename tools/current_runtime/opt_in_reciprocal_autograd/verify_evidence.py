#!/usr/bin/env python3
"""Verify every retained byte and cross-check native, Torch and source identities."""
import argparse
import hashlib
import io
import json
from pathlib import Path
import struct
import sys
import tarfile


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def frames(raw, magic):
    count, at = 0, 0
    while at < len(raw):
        assert at + 16 <= len(raw) and raw[at:at + 8] == magic
        size, = struct.unpack_from("<Q", raw, at + 8)
        assert size >= 32 and at + 16 + size <= len(raw)
        at += 16 + size
        count += 1
    assert at == len(raw)
    return count


def archive_bytes(directory, manifest):
    parts = manifest.get("archive_parts")
    if parts is None:
        raw = (directory / "evidence.tar.xz").read_bytes()
    else:
        assert isinstance(parts, list) and parts
        values = []
        for index, part in enumerate(parts, 1):
            assert part["path"] == "evidence.tar.xz.part%02d" % index
            path = directory / part["path"]
            assert path.is_file() and not path.is_symlink()
            value = path.read_bytes()
            assert len(value) == part["bytes"] and sha(value) == part["sha256"]
            values.append(value)
        raw = b"".join(values)
    assert len(raw) == manifest["archive_bytes"] and sha(raw) == manifest["archive_sha256"]
    return raw


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    args = parser.parse_args()
    if sys.flags.optimize:
        raise ValueError("assertions must remain enabled")
    manifest = json.loads((args.directory / "archive.json").read_bytes())
    archive = archive_bytes(args.directory, manifest)
    expected = {row["path"]: row for row in manifest["members"]}
    assert len(expected) == len(manifest["members"]) == manifest["member_count"]
    records, frame_counts = {}, {}
    with tarfile.open(fileobj=io.BytesIO(archive), mode="r:xz") as source:
        observed = set()
        for member in source:
            assert member.isfile() and member.name in expected and member.name not in observed
            observed.add(member.name)
            raw = source.extractfile(member).read()
            assert len(raw) == member.size == expected[member.name]["bytes"]
            assert sha(raw) == expected[member.name]["sha256"]
            if member.name.startswith("run/"):
                if member.name.endswith(".json"):
                    records[member.name] = json.loads(raw)
                if member.name.endswith("requests.frames.bin"):
                    frame_counts[member.name] = frames(raw, b"HTOWNR01")
                if member.name.endswith("responses.frames.bin"):
                    frame_counts[member.name] = frames(raw, b"HTOWNS01")
        assert observed == expected.keys()
    report = records["run/ci.json"]
    first, second = (records["run/" + name + "/native/build.json"] for name in ("first", "second"))
    assert first["status"] == second["status"] == "PASS_NATIVE_BUILD_ONLY"
    assert first["source_sha256"] == second["source_sha256"] == report["source_sha256"] == manifest["source_sha256"]
    assert first["native_sha256"] == second["native_sha256"] == report["native_sha256"] == manifest["native_sha256"]
    assert first["functions"] == second["functions"] == report["functions"] == manifest["native_functions"]
    assert [(u["name"], u["object_sha256"]) for u in first["units"]] == [
        (u["name"], u["object_sha256"]) for u in second["units"]]
    for name, build in (("first", first), ("second", second)):
        prefix = "run/" + name + "/native/"
        assert expected[prefix + "heptatorch"]["sha256"] == build["native_sha256"]
        assert expected[prefix + "runtime.hepta"]["sha256"] == build["source_sha256"]
        for unit in build["units"]:
            matches = [row for path, row in expected.items()
                       if path.startswith(prefix) and path.endswith("/" + unit["name"] + ".o")]
            assert len(matches) == 1 and matches[0]["sha256"] == unit["object_sha256"]
    reports = {name: records["run/" + name + "/" + filename] for name, filename in
               (("autograd", "qualification.json"), ("strided", "report.json"), ("seed-layouts", "qualification.json"))}
    for name, result in reports.items():
        assert result["status"] in ("PASS", "SCOPED_PASS")
        assert result["native_executed"] and result["pytorch_executed"] and all(result["oracle_checks"].values())
        assert result["source_sha256"] == first["source_sha256"] and result["native_sha256"] == first["native_sha256"]
        assert expected["run/" + name + "/torch-expected.frames.bin"]["sha256"] == result["torch_expected_stream_sha256"]
    assert reports["autograd"]["autograd_cases"] == 390
    assert reports["autograd"]["seeded_backward_rounds"] == 906
    assert reports["autograd"]["special_scalar_pairs"] == 324
    assert reports["autograd"]["graph_compositions"] == 30
    assert reports["strided"]["cases"] == 194 and reports["strided"]["view_backward_cases"] == 97
    assert reports["seed-layouts"]["cases"] == 16 and reports["seed-layouts"]["seeded_backward_rounds"] == 48
    transport_frames = 0
    parent_native = reports["autograd"]["parent_native_sha256"]
    assert reports["strided"]["parent_native_sha256"] == parent_native
    for name, receipt in records.items():
        if not name.endswith("/transport.json"):
            continue
        prefix = name.removesuffix("transport.json")
        assert receipt["exit_code"] == 0 and receipt["responses_before_stdin_eof"]
        assert receipt["executable_sha256"] == (parent_native if "/parent-controls/" in name else first["native_sha256"])
        assert frame_counts[prefix + "requests.frames.bin"] == frame_counts[prefix + "responses.frames.bin"] == receipt["frames"]
        transport_frames += receipt["frames"]
    for family in ("autograd", "strided"):
        for receipt in reports[family]["transports"]:
            name = "run/" + family + "/" + receipt["name"] + "/transport.json"
            assert expected[name]["sha256"] == receipt["receipt_sha256"]
    assert expected["run/seed-layouts/native/transport.json"]["sha256"] == reports["seed-layouts"]["transport_sha256"]
    assert transport_frames == sum(result["frames"] for result in reports.values())
    assert sha((args.directory / "summary.json").read_bytes()) == manifest["summary_sha256"] == expected["run/ci.json"]["sha256"]
    result = {"schema": "heptatorch.reciprocal-f32-autograd-archive-readback.v1",
              "status": "PASS_RETAINED_EVIDENCE", "archive_sha256": manifest["archive_sha256"],
              "member_count": len(expected), "transport_frames": transport_frames,
              "native_sha256": first["native_sha256"], "two_cold_build_objects_match": True,
              "new_native_execution": False, "canonical_credit": False}
    (args.directory / "verification.json").write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
    print(json.dumps(result, sort_keys=True))


if __name__ == "__main__":
    main()
