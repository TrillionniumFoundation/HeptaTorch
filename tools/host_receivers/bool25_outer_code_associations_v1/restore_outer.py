#!/usr/bin/env python3
"""Recover one entire fixed historical report; execute none of its archived code."""
import argparse, base64, hashlib, json, os, re, stat, sys, traceback, zlib
from pathlib import Path
CONTRACT = {"bytes":62746,"sha256":"72fb9ad73e3d9f0ec1e2341a5911e4883008ac3cb4faf6091db0b107c847a61e"}
FIELDS = ("st_dev", "st_ino", "st_mode", "st_nlink", "st_size", "st_mtime_ns", "st_ctime_ns")
CHUNK_KEYS = {"status", "original_member", "role", "complete_identity", "compressed_identity",
              "encoding", "chunk_index", "chunk_count", "text_offset", "chunk_text_sha256",
              "complete_zlib_EOF_and_byte_roundtrip", "encoded"}
STAMP = re.compile(r"^\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d(?:\.\d+)?Z ")
def need(ok, reason):
    if not ok:
        raise ValueError("Bool25 whole outer recovery: " + reason)
def identity(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}
def unique(pairs):
    result = {}
    for key, value in pairs:
        need(key not in result, "duplicate JSON key")
        result[key] = value
    return result
def bad_constant(value):
    raise ValueError("non-finite JSON constant " + value)
def parse(raw):
    return json.loads(raw, object_pairs_hook=unique, parse_constant=bad_constant)
def physical(st):
    return {key: getattr(st, key) for key in FIELDS}
def read(path, expected, keep=True):
    before = path.lstat()
    need(path.resolve(strict=True) == path and stat.S_ISREG(before.st_mode)
         and before.st_nlink == 1 and before.st_size == expected["bytes"],
         "ordinary exact-size single-link file " + str(path))
    digest, size, parts = hashlib.sha256(), 0, []
    with path.open("rb") as stream:
        need(physical(os.fstat(stream.fileno())) == physical(before), "opened input identity")
        while True:
            part = stream.read(1048576)
            if not part:
                break
            size += len(part)
            digest.update(part)
            if keep:
                parts.append(part)
        need(physical(os.fstat(stream.fileno())) == physical(before), "input stable through EOF")
    need(physical(path.lstat()) == physical(before), "final input physical identity")
    need({"bytes": size, "sha256": digest.hexdigest()} == expected, "whole input identity " + str(path))
    return b"".join(parts) if keep else None, physical(before)
def decode(encoded):
    need(type(encoded) is str and encoded.isascii(), "ASCII base64")
    raw = base64.b64decode(encoded, validate=True)
    need(base64.b64encode(raw).decode("ascii") == encoded, "canonical entire base64")
    return raw
def write(path, raw):
    with path.open("xb") as stream:
        need(stream.write(raw) == len(raw), "complete output write")
def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--inputs", required=True)
    parser.add_argument("--output", required=True)
    args = parser.parse_args()
    root, output = Path(args.inputs).resolve(strict=True), Path(args.output).absolute()
    output.mkdir(parents=True, exist_ok=False)
    need(output.resolve(strict=True) == output, "ordinary output directory")
    result = {"schema": "heptatorch.bool25.whole-outer-report-recovery-result.v1", "status": "STARTED",
              "complete_log_part_reads": [], "complete_original_part_checks": [],
              "native_executed": False, "Torch_executed": False, "archived_code_executed": False,
              "original_failure_reclassified": False, "full_original_qualification": False}
    try:
        need(__debug__ and sys.implementation.name == "cpython" and tuple(sys.version_info[:3]) == (3, 12, 3)
             and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
             and not sys.flags.optimize, "exact isolated CPython 3.12.3")
        contract_raw, contract_physical = read(root / "contract.json", CONTRACT)
        contract = parse(contract_raw)
        need(contract["schema"] == "heptatorch.bool25.whole-outer-code-report-recovery.v1", "fixed contract")
        result["workflow_context"] = {key: os.environ[key] for key in
                                     ("GITHUB_REPOSITORY", "GITHUB_SHA", "GITHUB_RUN_ID",
                                      "GITHUB_RUN_ATTEMPT", "GITHUB_WORKFLOW_REF")}
        result["actual_interpreter"] = {"full_version": sys.version, "implementation": sys.implementation.name,
                                        "executable": str(Path(sys.executable).resolve(strict=True))}
        result["contract"] = CONTRACT
        inv_spec, outer, log_spec = contract["original_inventory"], contract["outer"], contract["original_log"]
        inv_raw, inv_physical = read(root / "original-inventory.json", inv_spec["identity"])
        need(len(log_spec["parts"]) == 39 and outer["ordinal"] == 199
             and outer["part_count"] == len(outer["parts"]) == 77
             and outer["identity"]["bytes"] == 68518546, "exact original inventories")
        log_path, position = output / "original-window1-job.log", 0
        with log_path.open("xb") as stream:
            for index, part in enumerate(log_spec["parts"]):
                need(part["index"] == index and part["start"] == position
                     and part["end"] == position + part["identity"]["bytes"], "contiguous original log ranges")
                need(part["stored"]["path"] == "log-parts/%04d.base64" % index, "fixed stored range path")
                wanted = {key: part["stored"][key] for key in ("bytes", "sha256")}
                encoded, observed = read(root / part["stored"]["path"], wanted)
                raw = decode(encoded.decode("ascii"))
                need(identity(raw) == part["identity"], "entire decoded original log range")
                need(stream.write(raw) == len(raw), "whole original log range write")
                position += len(raw)
                result["complete_log_part_reads"].append(
                    {"index": index, "start": part["start"], "end": part["end"], "stored": part["stored"],
                     "identity": identity(raw), "current_physical": observed})
        need(position == log_spec["identity"]["bytes"], "whole original log extent")
        _, log_physical = read(log_path, log_spec["identity"], False)
        result["whole_original_log"] = log_spec["identity"]
        targets = [inv_spec["member"]] + [part["member"] for part in outer["parts"]]
        need(len(set(targets)) == 78, "all selected streams unique")
        target_set, target_index, current, selected_chunks, footer, outer_position = set(targets), 0, None, 0, None, 0
        outer_path = output / "outer-report.json"
        with log_path.open("r", encoding="utf-8", errors="strict", newline="") as log, outer_path.open("xb") as restored:
            need(physical(os.fstat(log.fileno())) == log_physical, "log scan opened identity")
            for line_number, line in enumerate(log, 1):
                if line.startswith("\ufeff"):
                    need(STAMP.match(line[1:]) is not None, "BOM only before original log timestamp")
                    result.setdefault("original_log_BOM_boundaries", []).append(line_number)
                    line = line[1:]
                matched = STAMP.match(line)
                if not matched:
                    continue
                text = line[matched.end():].rstrip("\r\n")
                if not text.startswith("{") or not text.endswith("}"):
                    continue
                row = parse(text)
                if row.get("status") == "PASS_COMPLETE_ORIGINAL_BOOL25_WINDOW_BYTES_ONLY":
                    need(footer is None, "one original terminal window receipt")
                    footer = row
                if row.get("status") != "COMPLETE_ORIGINAL_BINARY_ZLIB_CHUNK":
                    continue
                member = row.get("original_member")
                if member not in target_set:
                    continue
                need(set(row) == CHUNK_KEYS and row["encoding"] == "base64-zlib"
                     and row["complete_zlib_EOF_and_byte_roundtrip"] is True, "original twelve-field chunk schema")
                need(target_index < len(targets) and member == targets[target_index],
                     "selected streams occur once in original order")
                if current is None:
                    current = {"member": member, "role": row["role"], "complete": row["complete_identity"],
                               "compressed": row["compressed_identity"], "count": row["chunk_count"],
                               "chunks": [], "characters": 0, "first_line": line_number}
                    need(type(current["role"]) is str and type(current["count"]) is int
                         and 1 <= current["count"] <= 512, "bounded original stream")
                need(row["role"] == current["role"] and row["complete_identity"] == current["complete"]
                     and row["compressed_identity"] == current["compressed"]
                     and row["chunk_count"] == current["count"], "consistent entire stream header")
                encoded = row["encoded"]
                need(type(row["chunk_index"]) is int and type(row["text_offset"]) is int
                     and row["chunk_index"] == len(current["chunks"])
                     and row["text_offset"] == current["characters"] and type(encoded) is str
                     and encoded.isascii() and 0 < len(encoded) <= 16384
                     and identity(encoded.encode("ascii"))["sha256"] == row["chunk_text_sha256"],
                     "ordered complete original chunk and digest")
                current["chunks"].append(encoded)
                current["characters"] += len(encoded)
                selected_chunks += 1
                need(len(current["chunks"]) <= current["count"], "no excess chunks")
                if len(current["chunks"]) != current["count"]:
                    continue
                expected = inv_spec["identity"] if target_index == 0 else outer["parts"][target_index - 1]["identity"]
                need(current["complete"] == expected, "complete uncompressed identity")
                compressed = decode("".join(current["chunks"]))
                need(identity(compressed) == current["compressed"], "entire compressed identity")
                decoder = zlib.decompressobj()
                raw = decoder.decompress(compressed, expected["bytes"] + 1)
                need(decoder.eof and not decoder.unused_data and not decoder.unconsumed_tail
                     and decoder.flush() == b"" and identity(raw) == expected, "exact zlib EOF and whole plaintext")
                if target_index == 0:
                    need(raw == inv_raw, "entire recovered inventory equals original bytes")
                    inventory = parse(raw)
                    rows = [item for item in inventory["files"] if item["ordinal"] == 199]
                    need(rows == [outer] and inventory["original_head"] == contract["original_application"]["head"]
                         and inventory["original_run"] == contract["original_application"]["run"]
                         and inventory["original_job"] == contract["original_application"]["job"]
                         and inventory["original_global_failure_reclassified"] is False
                         and inventory["qualification"] == "HOLD", "whole inventory original provenance")
                    write(output / "original-inventory.json", raw)
                else:
                    part = outer["parts"][target_index - 1]
                    need(part["index"] == target_index - 1 and part["start"] == outer_position
                         and part["end"] == outer_position + len(raw)
                         and part["compressed_identity"] == current["compressed"]
                         and part["chunk_count"] == current["count"]
                         and part["encoded_characters"] == current["characters"], "entire original report range")
                    need(restored.write(raw) == len(raw), "entire original range write")
                    outer_position += len(raw)
                result["complete_original_part_checks"].append(
                    {"member": member, "role": current["role"], "identity": expected,
                     "compressed_identity": current["compressed"], "chunks": current["count"],
                     "encoded_characters": current["characters"], "original_log_first_line": current["first_line"],
                     "original_log_last_line": line_number, "complete_zlib_EOF": True})
                current, target_index = None, target_index + 1
            need(physical(os.fstat(log.fileno())) == log_physical, "log scan EOF physical identity")
        need(current is None and target_index == 78 and outer_position == outer["identity"]["bytes"],
             "every complete original selected stream and report byte")
        need(footer is not None and footer["original_head"] == contract["original_application"]["head"]
             and footer["original_run"] == contract["original_application"]["run"]
             and footer["original_job"] == contract["original_application"]["job"]
             and footer["complete_export"]["inventory"] == inv_spec["identity"]
             and footer["original_failure_reclassified"] is False
             and footer["original_global_failure_reclassified"] is False
             and footer["qualification"] == "HOLD", "original terminal receipt and failure retained")
        _, outer_physical = read(outer_path, outer["identity"], False)
        need(read(log_path, log_spec["identity"], False)[1] == log_physical, "whole original log final readback")
        for row in result["complete_log_part_reads"]:
            wanted = {key: row["stored"][key] for key in ("bytes", "sha256")}
            need(read(root / row["stored"]["path"], wanted, False)[1] == row["current_physical"],
                 "whole original stored log parts final readback")
        need(read(root / "contract.json", CONTRACT) == (contract_raw, contract_physical)
             and read(root / "original-inventory.json", inv_spec["identity"]) == (inv_raw, inv_physical),
             "entire fixed contract and inventory final readback")
        result["whole_original_outer_report"] = outer["identity"]
        result["outer_current_physical"] = outer_physical
        result["whole_original_inventory"] = inv_spec["identity"]
        result["complete_original_terminal_receipt"] = footer
        result["selected_streams"], result["selected_chunks"] = 78, selected_chunks
        result["status"] = "PASS_WHOLE_ORIGINAL_OUTER_REPORT_BYTES_ONLY"
        result["remaining_qualification"] = "HOLD_OUTER_OWNER_PRIVATE_WHEEL_RAW_SNAPSHOTS_AND_FULL_OUTER_JOIN"
    except BaseException as error:
        result["status"] = "FAIL_WHOLE_ORIGINAL_OUTER_REPORT_RECOVERY"
        result["error"] = {"type": type(error).__name__, "message": str(error), "traceback": traceback.format_exc()}
        raise
    finally:
        raw = (json.dumps(result, sort_keys=True, indent=2, ensure_ascii=True, allow_nan=False) + "\n").encode("ascii")
        need(len(raw) <= 1048576, "entire recovery receipt maximum")
        write(output / "result.json", raw)
        print(json.dumps({"status": result["status"], "complete_result": identity(raw),
                          "full_original_qualification": False}, sort_keys=True))
if __name__ == "__main__":
    main()
