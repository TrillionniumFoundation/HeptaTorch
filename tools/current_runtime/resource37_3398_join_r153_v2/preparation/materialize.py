"""Materialize only the whole pinned source-proof inputs; execute no HIA or observer."""
import base64
import gzip
import hashlib
import json
from pathlib import Path
import sys


def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def need(value, message):
    if not value:
        raise ValueError("original37 input materialization: " + message)


def main():
    need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode, "isolated preparation")
    plan_path = Path(sys.argv[1]).absolute()
    raw_plan = plan_path.read_bytes()
    plan = json.loads(raw_plan)
    need(plan["schema"] == "heptatorch.original37-3398-materialization.r153.v1"
         and plan["proof_execution"] is False, "source-only fixed preparation request")
    root = Path(plan["output"])
    need(root.is_absolute() and root.parent.resolve(strict=True) == root.parent and not root.exists(),
         "new independent regular output directory")
    names = [row["path"] for row in plan["files"]]
    need(len(names) == len(set(names)) and len(names) == 236, "all unique complete input paths")
    root.mkdir()
    rows = []
    for row in plan["files"]:
        rel = Path(row["path"])
        source = Path(row["source"])
        need(not rel.is_absolute() and ".." not in rel.parts, "relative complete input")
        need(source.resolve(strict=True) == source and source.is_file() and not source.is_symlink(),
             "canonical complete source input")
        raw = source.read_bytes()
        need(pin(raw) == row["pin"], "exact complete source bytes: " + row["path"])
        destination = root / rel
        destination.parent.mkdir(parents=True, exist_ok=True)
        need(not destination.exists(), "each destination written once")
        destination.write_bytes(raw)
        need(destination.read_bytes() == raw and source.read_bytes() == raw,
             "whole destination readback and unchanged predecessor")
        rows.append(dict(path=row["path"], source=row["source"], pin=pin(raw),
                         whole_readback=True, original_unchanged=True))
    census = root / "repository/tools/current_runtime/original35_a38_dispatch_r151_v1/resource-audit-pins.json.gz"
    archive = census.read_bytes()
    transport = (root / "census/resource-audit-pins.json.gz.base64").read_bytes()
    need(transport.endswith(b"\n") and base64.b64decode(transport[:-1], validate=True) == archive,
         "entire verified Git transport equals the actual complete new archive")
    need(gzip.decompress(archive) == (root / "census/resource-audit-pins.json").read_bytes(),
         "complete new archive CRC and uncompressed manifest identity")
    object_id = hashlib.sha1(b"blob " + str(len(archive)).encode() + b"\0" + archive).hexdigest()
    need(object_id == plan["new_census_raw_gzip_Git_object"],
         "raw immutable Git object identity independently matches the complete bytes")
    need(plan_path.read_bytes() == raw_plan, "complete plan unchanged")
    result = dict(schema="heptatorch.original37-3398-materialization-result.r153.v1",
                  status="PASS_COMPLETE_PINNED_INPUT_MATERIALIZATION", files=rows,
                  plan=pin(raw_plan), actual_source_proof_executed=False,
                  canonical_inverse_still_pending=False, new_census_raw_gzip_Git_object=object_id,
                  complete_Git_base64_transport_matches_archive=True,
                  native_executed=False, Torch_executed=False)
    encoded = (json.dumps(result, indent=2, sort_keys=True, allow_nan=False) + "\n").encode()
    (root / "materialization.json").write_bytes(encoded)
    print(json.dumps(dict(status=result["status"], files=len(rows), report=pin(encoded)), sort_keys=True), flush=True)


if __name__ == "__main__":
    main()
