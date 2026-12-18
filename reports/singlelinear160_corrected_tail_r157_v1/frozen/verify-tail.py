#!/usr/bin/env python3
"""Read only frozen corrected160 archive suffix records; never run the runtime."""
import argparse
import base64
import hashlib
import json
from pathlib import Path
import stat

def need(condition, message):
    if not condition:
        raise AssertionError(message)

def pin(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}

def pairs(items):
    out = {}
    for key, value in items:
        need(key not in out, "duplicate JSON key")
        out[key] = value
    return out

def parse(raw):
    return json.loads(raw, object_pairs_hook=pairs,
                      parse_constant=lambda value: (_ for _ in ()).throw(ValueError(value)))

def read(path):
    path = Path(path)
    info = path.lstat()
    need(stat.S_ISREG(info.st_mode), "regular complete input: " + str(path))
    raw = path.read_bytes()
    after = path.lstat()
    need((info.st_dev, info.st_ino, info.st_size, info.st_mtime_ns, info.st_ctime_ns) ==
         (after.st_dev, after.st_ino, after.st_size, after.st_mtime_ns, after.st_ctime_ns),
         "unchanged input while reading")
    need(len(raw) == info.st_size, "complete input bytes")
    return raw

def unbox(response):
    need(response.get("isError") is not True, "successful tool response required")
    value = response.get("structuredContent")
    if value is not None:
        need(isinstance(value, dict), "structured data object")
        return value
    texts = [item["text"] for item in response["content"] if item.get("type") == "text"]
    need(len(texts) == 1, "exactly one complete original JSON text")
    return parse(texts[0])

def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--request", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    request_raw = read(args.request)
    request = parse(request_raw)
    need(request["schema"] == "heptatorch.corrected160.tail-data-readback-request.r157.v1", "request schema")
    need(pin(read(__file__)) == request["reader"], "complete reader source bound")
    index_raw = read(request["index"]["path"])
    need(pin(index_raw) == request["index"]["pin"], "complete frozen index")
    index = parse(index_raw)
    need(index["schema"] == "heptatorch.corrected160.original-tar-tail-checkpoint.r157.v1", "index schema")
    need(index["complete_requested_tail"] is True and index["completed_parts"] == 175 and
         index["requested_parts"] == 175 and index["complete_archive"] is False and
         index["native_or_Torch_or_observer_reexecuted"] is False, "exact limited data scope")
    plan = index["plan"]
    expected = {"host": "desktop",
                "path": "/data/heptatorch-ng6-singlelinear160-v4-complete-transport-r156-v1/complete-runtime.tar.gz",
                "size": 22916056,
                "version": "2067:3670744:22916056:1797622982783816616:1797622982783816616",
                "first_part": 175, "last_part": 349, "parts": 175, "chunk_bytes": 65536}
    for key, value in expected.items():
        need(plan[key] == value, "fixed plan " + key)
    root = Path(plan["local_root"])
    rows = index["rows"]
    errors = index["errors"]
    need(len(rows) == 175 and [r["part"] for r in rows] == list(range(175, 350)), "all175 ordered suffix parts")
    args.output.mkdir(parents=True, exist_ok=False)
    paths = set()
    inputs = []
    facts = []
    total = 0
    digest = hashlib.sha256()
    suffix_path = args.output / "complete-suffix.bin"
    with suffix_path.open("xb") as suffix:
        for row in rows:
            part = row["part"]
            offset = part * 65536
            size = min(65536, 22916056 - offset)
            ref = row["response"]
            name = "part-%04d-attempt-%03d.json" % (part, row["attempt"])
            path = root / "responses" / name
            need(str(path) == ref["path"] and str(path) not in paths, "unique exact response path")
            paths.add(str(path))
            raw = read(path)
            need(pin(raw) == {k: ref[k] for k in ("bytes", "sha256")}, "whole original response")
            inputs.append((path, pin(raw)))
            reply = unbox(parse(raw))
            chunk = base64.b64decode(reply["data_base64"], validate=True)
            need(base64.b64encode(chunk).decode("ascii") == reply["data_base64"], "canonical complete base64")
            need(reply["path"] == plan["path"] and reply["size"] == plan["size"] and
                 reply["version"] == plan["version"], "physical file identity")
            need(reply["offset"] == row["offset"] == offset and
                 reply["next_offset"] == row["next_offset"] == offset + size,
                 "contiguous exact range")
            need(reply["eof"] is (offset + size == 22916056) and row["eof"] is reply["eof"],
                 "EOF only on actual final whole-file fragment")
            need(len(chunk) == row["bytes"] == size and row["version"] == plan["version"],
                 "complete requested chunk")
            need(hashlib.sha256(chunk).hexdigest() == row["chunk_sha256"] == reply["chunk_sha256"],
                 "independent chunk SHA256")
            suffix.write(chunk)
            digest.update(chunk)
            total += len(chunk)
            facts.append({"part": part, "offset": offset, "bytes": size,
                          "chunk_sha256": row["chunk_sha256"], "response": ref})
    failures = []
    for row in errors:
        part, attempt = row["part"], row["attempt"]
        need(175 <= part <= 349 and type(attempt) is int and attempt >= 0, "failed read remains in assigned scope")
        need(row["offset"] == part * 65536, "failed read offset")
        need(row["request"] == {"host": "desktop", "path": plan["path"],
                               "offset": part * 65536, "limit": 65536,
                               "expected_version": plan["version"]}, "original failed request")
        ref = row["response"]
        path = root / "responses" / ("part-%04d-attempt-%03d.json" % (part, attempt))
        need(str(path) == ref["path"] and str(path) not in paths, "unique failed response")
        paths.add(str(path))
        raw = read(path)
        need(pin(raw) == {k: ref[k] for k in ("bytes", "sha256")}, "whole original failed response")
        inputs.append((path, pin(raw)))
        original = parse(raw)
        failures.append({"part": part, "attempt": attempt, "response": ref,
                         "original_isError": original.get("isError"),
                         "retained_reader_error": row["error"]})
    need(paths == {str(p) for p in (root / "responses").glob("*.json")}, "all saved original responses enumerated")
    need(total == 11447256 == 22916056 - 175 * 65536, "complete exact suffix size")
    suffix_pin = {"bytes": total, "sha256": digest.hexdigest()}
    need(pin(read(suffix_path)) == suffix_pin, "complete suffix physical readback")
    for path, expected_pin in inputs:
        need(pin(read(path)) == expected_pin, "all original response inputs unchanged")
    need(read(request["index"]["path"]) == index_raw and read(args.request) == request_raw,
         "complete request and index unchanged")
    report = {"schema": "heptatorch.corrected160.tail-data-readback.r157.v1",
              "status": "PASS_COMPLETE_ASSIGNED_SUFFIX_DATA",
              "request": pin(request_raw), "index": pin(index_raw),
              "parts": facts, "preserved_failed_reads": failures,
              "first_offset": 11468800, "end_offset": 22916056,
              "complete_suffix": suffix_pin, "all_response_inputs_rechecked": len(inputs),
              "full_archive_reconstructed": False,
              "full_gzip_CRC_or_TAR_or_runtime_results_validated": False,
              "native_or_Torch_or_observer_executed": False}
    report_raw = (json.dumps(report, ensure_ascii=True, sort_keys=True, indent=2) + "\n").encode()
    (args.output / "report.json").write_bytes(report_raw)
    print(json.dumps({"status": report["status"], "parts": len(facts),
                      "preserved_failed_reads": len(failures),
                      "suffix": suffix_pin, "report": pin(report_raw)}, sort_keys=True))

if __name__ == "__main__":
    main()
