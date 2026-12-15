"""Reconstruct every complete Owner observation from a successful expand run."""
import argparse, gzip, hashlib, importlib.util, json, re, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
def need(ok, message):
    if not ok: raise ValueError(message)
def sha(raw): return hashlib.sha256(raw).hexdigest()
def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--directory", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode, "use Python -I -S -B")
    root = args.directory.resolve(strict=True)
    report_raw = (root / "report.json").read_bytes()
    report = json.loads(report_raw)
    need(report["status"] == "PASS_NATIVE_EXPAND_SCOPED_TESTS" and report["exit_code"] == 0, "completed native run")
    witness_raw = (root / "owner-witnesses.jsonl").read_bytes()
    kind = report.get("owner_storage", {}).get("kind", "whole-owner-gzip")
    need(kind in ("whole-owner-cas", "whole-owner-gzip"), "declared lossless encoding")
    reader = None
    if kind == "whole-owner-cas":
        path = ROOT / "tests/rankn_views/owner_cas.py"
        raw = path.read_bytes()
        need(dict(bytes=len(raw), sha256=sha(raw)) == report["owner_storage"]["writer"], "exact CAS producer/reader")
        spec = importlib.util.spec_from_file_location("expand_owner_readback", path)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        reader = module.Reader(root / "owner-cas")
    count = logical = 0
    observed = set()
    for line in witness_raw.splitlines():
        row = json.loads(line)
        digest, length = row["sha256"], row["length"]
        need(re.fullmatch("[0-9a-f]{64}", digest) and isinstance(length, int) and length >= 0, "complete identity")
        raw = reader.get(digest, length) if reader else gzip.decompress((root / "owner-bytes" / (digest + ".bin.gz")).read_bytes())
        need(len(raw) == length and sha(raw) == digest, "entire Owner extent and hash")
        need(isinstance(row["frame"], int) and 0 <= row["frame"] <= report["frames"], "recorded native frame")
        count += 1
        logical += length
        observed.add(digest)
    need(count == report["owner_observations"], "every Owner observation reconstructed")
    if reader:
        need(len(observed) == report["owner_storage"]["unique_owners"] and len(reader.used_blocks) == report["owner_storage"]["unique_blocks"], "all Owners and blocks consumed")
    need((root / "report.json").read_bytes() == report_raw and (root / "owner-witnesses.jsonl").read_bytes() == witness_raw, "original records unchanged")
    result = dict(schema="heptatorch.expand-owner-storage-readback.v1", status="PASS_COMPLETE_OWNER_STORAGE_READBACK",
        encoding=kind, observations=count, unique_owners=len(observed), reconstructed_raw_bytes=logical,
        complete_native_report_sha256=sha(report_raw), complete_witnesses_sha256=sha(witness_raw),
        native_sha256=report["native_sha256"], owner_bytes_sampled=False, numerical_assertions_rerun=False,
        native_executable_reexecuted=False, full_pytorch_rewrite_complete=False)
    need(not args.output.exists(), "new readback result")
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, sort_keys=True, indent=2) + "\n")
    print(json.dumps(result, sort_keys=True))
if __name__ == "__main__": main()
