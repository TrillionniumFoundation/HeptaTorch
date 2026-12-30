#!/usr/bin/env python3
"""Verify the entire retained machine-proof stream without executing native code."""
import base64
import hashlib
import json
import resource
import signal
import stat
import time
import zlib
from pathlib import Path

ROOT = Path(__file__).resolve().parent
COMPRESSED = (397558, "6048e932f3c9210d9a720b43a6dfc903bb093966b10c2372d4ecaae9d0474cac")
DECODED = (3910758, "496adf9f8820222d52fa9c51205b5fc3d7a6b2340a23666e9ab470b924242f79")
NATIVE = (16773120, "da4398c12638f56a623281585abf013936be246b71ede9f756c9043ccace264d")
FIELDS = ("st_dev", "st_ino", "st_size", "st_mtime_ns", "st_ctime_ns")
resource.setrlimit(resource.RLIMIT_CPU, (15, 15))
resource.setrlimit(resource.RLIMIT_AS, (256 << 20, 256 << 20))
signal.alarm(30)
started = time.monotonic()

def need(ok, message):
    if not ok:
        raise ValueError(message)

def pin(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}

def unique(items):
    result = {}
    for key, value in items:
        need(key not in result, "unique JSON keys")
        result[key] = value
    return result

def parse(raw):
    text = raw.decode("utf-8", errors="strict")
    need(text.encode("utf-8") == raw, "whole strict UTF-8")
    return json.loads(text, object_pairs_hook=unique,
                      parse_constant=lambda value: (_ for _ in ()).throw(ValueError(value)))

def read(name):
    relative = Path(name)
    need(not relative.is_absolute() and ".." not in relative.parts, "archive relative path")
    path = ROOT / relative
    need(not any(item.is_symlink() for item in (path, *path.parents)), "ordinary archive file")
    before = path.stat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1, "regular single-link file")
    raw = path.read_bytes()
    after = path.stat()
    need(all(getattr(before, key) == getattr(after, key) for key in FIELDS), "stable whole local file")
    return raw

manifest = parse(read("MANIFEST.json"))
need(manifest["schema"] == "heptatorch.root.page-stack-machine-complete-proof-archive.v1", "archive schema")
cp, dp = manifest["compressed"], manifest["decoded"]
need((cp["bytes"], cp["sha256"]) == COMPRESSED and (dp["bytes"], dp["sha256"]) == DECODED,
     "exact complete compressed and decoded identities")
final = parse(read("FILE_INFO.final.MCP.json"))
need(final["path"] == cp["path"] and (final["size"], final["sha256"]) == COMPRESSED
     and final["version"] == manifest["version"], "complete final original host identity")
need(len(manifest["pages"]) == 7, "all seven original pages")
parts, offset = [], 0
for descriptor in manifest["pages"]:
    need(descriptor["offset"] == offset and descriptor["name"] == "pages/%08d.MCP.json" % offset,
         "contiguous exact original page names")
    original = read(descriptor["name"])
    need(pin(original) == descriptor["raw"], "whole original returned text")
    page = parse(original)
    need(page["path"] == cp["path"] and page["version"] == manifest["version"]
         and page["size"] == cp["bytes"] and page["offset"] == offset, "fixed full page identity")
    chunk = base64.b64decode(page["data_base64"], validate=True)
    need(base64.b64encode(chunk).decode("ascii") == page["data_base64"], "canonical full page base64")
    need(len(chunk) == descriptor["length"] == min(65536, cp["bytes"] - offset)
         and pin(chunk)["sha256"] == page["chunk_sha256"] == descriptor["chunk_sha256"],
         "exact complete original page bytes")
    offset += len(chunk)
    need(page["next_offset"] == offset and page["eof"] is (offset == cp["bytes"]), "exact page extent and EOF")
    parts.append(chunk)
compressed = b"".join(parts)
need(offset == cp["bytes"] and pin(compressed) == {"bytes": cp["bytes"], "sha256": cp["sha256"]},
     "complete compressed original proof")
decoder = zlib.decompressobj()
decoded = decoder.decompress(compressed, dp["bytes"] + 1)
need(decoder.eof and not decoder.unused_data and not decoder.unconsumed_tail, "one complete zlib stream")
decoded += decoder.flush()
need(pin(decoded) == dp, "every decoded original proof byte")
proof = parse(decoded)
need(proof["schema"] == "r54.page-stack.h-original65-complete64-decoded-machine-stack.v1", "whole proof schema")
need(len(proof["units"]) == 64 and len(proof["original_processes"]) == 65, "complete original64/65 populations")
need((proof["native"]["bytes"], proof["native"]["sha256"]) == NATIVE, "actual new image identity")
need(proof["all64_call_matrices_recomputed"] is True and proof["all64_machine_frames_decoded"] is True,
     "retained complete actual decoder facts")
need(proof["complete_stack"]["maximum_path_bytes"] == 464224
     and proof["complete_stack"]["required_stack_bytes"] == 468320, "exact original stack proof")
need(len(proof["original_limits"]) == 14 and proof["original_limits"]["image_bytes"] == 16777216
     and proof["original_limits"]["stack_bytes"] == 8388608, "original complete limits")
for process in proof["original_processes"]:
    need(process["started"] is True and type(process["exit_code"]) is int and process["exit_code"] == 0
         and process["stdout_EOF"] is True and process["stderr_EOF"] is True
         and process["stderr_bytes"] == 0 and not process.get("timed_out", False), "every original child termination")
image = proof["page_stack_authority"]["whole_image"]
need([item["offset"] for item in image["changes"]] == [248, 305, 317, 353]
     and image["whole_forward_equal"] is True and image["whole_inverse_equal"] is True
     and image["all_other_image_bytes_identical"] is True and image["reserved_usable_bytes"] == 471040
     and image["stack_mapping_bytes"] == 479232, "complete retained four-field image relation")
need(proof["native_executed"] is False and proof["full_SOURCE_admission"] is None, "original proof scope")
signal.alarm(0)
print(json.dumps({
    "schema": "heptatorch.root.page-stack-proof-full-archive-review.v1",
    "status": "PASS_COMPLETE_ORIGINAL_MACHINE_PROOF_BYTES",
    "original_machine_job": manifest["original_machine_job"],
    "original_pages": 7, "compressed": pin(compressed), "decoded": pin(decoded),
    "fixed_version": manifest["version"], "complete_single_zlib_stream": True,
    "all_original_page_text_bytes_equal_manifest": True, "strict_UTF8": True, "unique_JSON_keys": True,
    "retained_units": 64, "retained_original_processes": 65,
    "native_executed_by_this_checker": False, "machine_algorithms_reexecuted_by_this_checker": False,
    "source_qualification_transferred": False, "full_PyTorch_qualification": False,
    "elapsed_seconds": time.monotonic() - started, "maximum_rss_kib": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
}, sort_keys=True, indent=2))
