#!/usr/bin/env python3
"""Decode every complete original log record without changing JSON integers."""
import base64, hashlib, json, pathlib, time, zlib

def pin(b):
    return {"bytes": len(b), "sha256": hashlib.sha256(b).hexdigest()}

def main():
    root = pathlib.Path(__file__).absolute().parent
    started = time.monotonic()
    results = []
    for ident in (53080318828, 53076672427):
        folder = root / "failures" / str(ident)
        source = folder / "COMPLETE_27_ORIGINAL_LOG_RECORDS.json"
        raw = source.read_bytes()
        records = json.loads(raw)
        assert len(records) == 27
        names = set()
        rows = []
        for record in records:
            name = record["name"]
            path = pathlib.PurePosixPath(name)
            assert not path.is_absolute() and ".." not in path.parts and str(path) == name and name not in names
            names.add(name)
            zipped = base64.b64decode(record["base64"], validate=True)
            assert pin(zipped) == record["gzip"]
            decoder = zlib.decompressobj(16 + zlib.MAX_WBITS)
            body = decoder.decompress(zipped) + decoder.flush()
            assert decoder.eof and not decoder.unused_data and not decoder.unconsumed_tail
            assert pin(body) == record["file"]
            output = folder / "decoded" / path
            output.parent.mkdir(parents=True, exist_ok=True)
            with output.open("xb") as f:
                f.write(body)
            assert output.read_bytes() == body
            rows.append({"path": name, **pin(body)})
        result = json.loads((folder / "decoded/native/result/REPORT.json").read_bytes())
        assert result["status"] == "FAIL_CI_FRESH_ORIGINAL65_BUILD" and not result["children"]
        assert result["error"]["type"] == "FileNotFoundError" and result["error"]["message"].endswith("CHECK_COMPLETE_ORIGINAL_HEADER.py'")
        results.append({"run_id": ident, "original_records": pin(raw), "decoded_files": rows, "status": result["status"], "original_error": result["error"], "compiler_children_started": len(result["children"]), "elapsed_seconds": result["elapsed_seconds"]})
    report = {"schema": "heptatorch.current4483.original-failed-log-readback.v1", "status": "PASS_COMPLETE_54_ORIGINAL_RECORDS", "runs": results, "elapsed_seconds": time.monotonic() - started, "native_processes_started_during_readback": 0}
    body = (json.dumps(report, sort_keys=True, indent=2) + "\n").encode()
    target = root / "FAILED_LOG_READBACK.json"
    with target.open("xb") as f:
        f.write(body)
    print(json.dumps({"status": report["status"], "report": pin(body), "decoded_files": sum(len(x["decoded_files"]) for x in results), "decoded_bytes": sum(x["bytes"] for r in results for x in r["decoded_files"]), "elapsed_seconds": report["elapsed_seconds"]}, sort_keys=True))

if __name__ == "__main__":
    main()
