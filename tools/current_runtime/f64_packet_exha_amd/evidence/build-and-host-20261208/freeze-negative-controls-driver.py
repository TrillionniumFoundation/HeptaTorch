#!/usr/bin/env python3
"""Three isolated freeze-custody refusal controls; original evidence stays read-only."""
import hashlib
import json
from pathlib import Path
import runpy
import shutil
import tempfile

BASE = Path("/home/qq/heptatorch-cbbf7222-20261208")
REPOSITORY = BASE / "development"
READER = REPOSITORY / "tools/current_runtime/f64_packet_exha_amd/validation/read_frozen.py"
SOURCE = BASE / "f64-packet-exha-strict55-v2"
OUTPUT = BASE / "f64-packet-exha-freeze-validation-v1"
READER_SHA = "8a28cd43e6e76ea485173d59cad91b8ad7a762c9e50a83b0c5cc6d0dc1a778b8"
MANIFEST_SHA = "f452638a8ca0b226750fa271da4e9a1d04295bac1f6e5eaa479beb98b14b7a16"
PREFLIGHT_SHA = "d2333c4fa57f8e8a19f85271d530866d9be2e0065d4ae6254196ee92f2d0ec67"

assert hashlib.sha256(READER.read_bytes()).hexdigest() == READER_SHA
# Only the new data validator is loaded. No frozen or historical source is loaded.
reader = runpy.run_path(str(READER), run_name="freeze_data_validator_under_test")
qualify, read_regular = reader["qualify"], reader["read_regular"]
baseline = qualify(SOURCE, REPOSITORY, MANIFEST_SHA, PREFLIGHT_SHA)
assert baseline["status"] == "PASS_FROZEN_SOURCE_INTEGRITY_ONLY"
relatives = ["implementation-manifest.json", "preflight.json"]
relatives += ["implementation/" + role + ".snapshot" for role in baseline["role_names"]]
original_entities = {relative: read_regular(SOURCE / relative)[1:] for relative in relatives}
cases = []
with tempfile.TemporaryDirectory(prefix="isolated-freeze-controls-", dir=OUTPUT) as temporary:
    temporary = Path(temporary)
    positive = temporary / "positive"
    (positive / "implementation").mkdir(parents=True)
    for relative in relatives:
        raw, identity, _ = read_regular(SOURCE / relative)
        assert identity == original_entities[relative][0]
        target = positive / relative
        with target.open("xb") as stream:
            stream.write(raw)
        target.chmod(identity["mode"])
    positive_result = qualify(positive, REPOSITORY)
    assert positive_result["status"] == "PASS_FROZEN_SOURCE_INTEGRITY_ONLY"
    assert positive_result["total_roles"] == 10
    for name, expected_error in (
        ("missing_snapshot", "complete physical snapshot inventory"),
        ("modified_snapshot_bytes", "externally bound SHA256"),
        ("modified_manifest_roles", "complete exact seven- or ten-role freeze manifest"),
    ):
        case = temporary / name
        shutil.copytree(positive, case)
        assert case.is_relative_to(temporary) and not case.is_relative_to(SOURCE)
        snapshot = case / "implementation/ci.py.snapshot"
        if name == "missing_snapshot":
            snapshot.unlink()
        elif name == "modified_snapshot_bytes":
            raw = bytearray(snapshot.read_bytes())
            raw[0] ^= 1
            snapshot.chmod(0o600)
            snapshot.write_bytes(raw)
            snapshot.chmod(0o444)
        else:
            manifest_path = case / "implementation-manifest.json"
            manifest = json.loads(manifest_path.read_bytes())
            del manifest["files"]["ci.py"]
            manifest_path.write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n")
        try:
            qualify(case, REPOSITORY)
        except ValueError as error:
            assert expected_error in str(error), (name, str(error))
            cases.append(dict(case=name, status="REJECTED_AS_REQUIRED",
                              error_type=type(error).__name__, error=str(error)))
        else:
            raise AssertionError("altered isolated freeze fixture was accepted: " + name)

assert len(cases) == 3
assert all(read_regular(SOURCE / relative)[1:] == entity
           for relative, entity in original_entities.items())
result = dict(schema="heptatorch.f64-packet-exha-freeze-negative-controls.v1",
    status="PASS", reader=str(READER), reader_sha256=READER_SHA,
    actual_source_directory=str(SOURCE), actual_source_manifest_sha256=MANIFEST_SHA,
    actual_source_preflight_sha256=PREFLIGHT_SHA,
    actual_positive_control_status=baseline["status"],
    isolated_copy_positive_control_status=positive_result["status"],
    cases=cases, rejected_cases=3, expected_cases=3,
    original_frozen_files_unchanged=True, original_directories_modified=False,
    temporary_negative_fixtures_removed=True, frozen_or_historical_source_executed=False,
    Torch_imported=False, native_or_compiler_executed=False,
    oracle_lock_acquired_or_changed=False, numeric_qualification=False)
raw = (json.dumps(result, indent=2, sort_keys=True, allow_nan=False) + "\n").encode()
destination = OUTPUT / "negative-controls.json"
with destination.open("xb") as stream:
    stream.write(raw)
print(json.dumps(dict(status=result["status"], rejected_cases=len(cases),
    output=str(destination), bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest()), sort_keys=True))
