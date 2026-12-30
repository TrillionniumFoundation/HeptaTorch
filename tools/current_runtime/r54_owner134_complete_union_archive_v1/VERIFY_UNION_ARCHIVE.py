#!/usr/bin/env python3
"""Verify complete recorded Owner134 union bytes without executing a model."""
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
EXPECTED_COMPRESSED = (3820814, "b1a5dfa84dc4de029950f8d8b0a718b899d04db4ac14608b042f6a75731099f6")
EXPECTED_DECODED = (49728384, "da7c8053fdd7a91d3b6ad4d15969943d54781b8d62c241f703fcdc1167b4baf3")
FIELDS = ("st_dev", "st_ino", "st_mode", "st_nlink", "st_size", "st_mtime_ns", "st_ctime_ns")
resource.setrlimit(resource.RLIMIT_CPU, (30, 30))
resource.setrlimit(resource.RLIMIT_AS, (768 << 20, 768 << 20))
def timeout(*args):
    raise TimeoutError("bounded complete recorded union audit")
signal.signal(signal.SIGALRM, timeout)
signal.alarm(45)

def need(ok, message):
    if not ok:
        raise ValueError(message)

def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())

def pairs(items):
    out = {}
    for key, value in items:
        need(key not in out, "unique JSON object keys")
        out[key] = value
    return out

def parse(raw):
    return json.loads(raw.decode("utf-8", "strict"), object_pairs_hook=pairs,
                      parse_constant=lambda value: need(False, "standard finite JSON"))

def read(name):
    path = ROOT / name
    need(path.resolve(strict=True) == path, "canonical local archive member")
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1, "single-link regular member")
    raw = path.read_bytes()
    after = path.lstat()
    need(all(getattr(before, key) == getattr(after, key) for key in FIELDS), "member stable during whole read")
    return raw

def info(name):
    value = parse(read(name))
    if "content" in value:
        need(not value.get("isError", False), "successful original file information")
        texts = [block["text"] for block in value["content"] if block["type"] == "text"]
        need(len(texts) == 1, "one original returned file-information text")
        value = parse(texts[0].encode())
    return value

started = time.monotonic()
manifest = parse(read("MANIFEST.json"))
need(manifest["schema"] == "heptatorch.root.owner134-union-archive.v1", "declared exact archive")
compressed_pin, decoded_pin = manifest["compressed"], manifest["decoded"]
need((compressed_pin["bytes"], compressed_pin["sha256"]) == EXPECTED_COMPRESSED, "fixed complete compressed identity")
need((decoded_pin["bytes"], decoded_pin["sha256"]) == EXPECTED_DECODED, "fixed complete decoded identity")
before, after = info("FILE_INFO.before.MCP.json"), info("FILE_INFO.after.MCP.json")
need(before == after, "complete original before/after host file information")
need(before["path"] == compressed_pin["path"] and before["version"] == manifest["version"]
     and (before["size"], before["sha256"]) == EXPECTED_COMPRESSED, "fixed original host source")
need(len(manifest["pages"]) == 59, "all59 original bounded pages")
parts, offset = [], 0
for descriptor in manifest["pages"]:
    need(descriptor["offset"] == offset and descriptor["name"] == "pages/%08d.MCP.json" % offset, "exact ordered page path")
    original = read(descriptor["name"])
    need(pin(original) == descriptor["raw"], "entire original MCP text bytes")
    page = parse(original)
    data = base64.b64decode(page["data_base64"], validate=True)
    need(base64.b64encode(data).decode() == page["data_base64"], "canonical complete page base64")
    need(page["path"] == before["path"] and page["version"] == before["version"] and page["size"] == before["size"], "same fixed host file version")
    need(page["offset"] == offset and len(data) == descriptor["length"] == min(65536, before["size"] - offset), "whole page length and offset")
    need(hashlib.sha256(data).hexdigest() == page["chunk_sha256"] == descriptor["chunk_sha256"], "whole page digest")
    offset += len(data)
    need(page["next_offset"] == offset and page["eof"] is (offset == before["size"]), "exact final EOF")
    parts.append(data)
compressed = b"".join(parts)
need(pin(compressed) == dict(bytes=EXPECTED_COMPRESSED[0], sha256=EXPECTED_COMPRESSED[1]), "entire compressed file")
decoder = zlib.decompressobj()
decoded = decoder.decompress(compressed, EXPECTED_DECODED[0] + 1)
need(decoder.eof and not decoder.unconsumed_tail and not decoder.unused_data and decoder.flush() == b"", "exactly one complete bounded zlib stream")
need(pin(decoded) == decoded_pin, "entire decoded original bytes")
need(zlib.adler32(decoded) & 0xffffffff == int.from_bytes(compressed[-4:], "big"), "whole decoded Adler32")
document = parse(decoded)
signal.alarm(0)
report = dict(
    schema="heptatorch.root.owner134-union-archive-readback.v1",
    status="PASS_COMPLETE_ORIGINAL_UNION_BYTES_ONLY",
    compressed=pin(compressed), decoded=pin(decoded),
    original_pages=59, original_version=before["version"],
    full_original_host_file_info_equal=True,
    all_original_page_text_bytes_equal_manifest=True,
    complete_single_zlib_stream=True, strict_UTF8=True, unique_JSON_keys=True,
    decoded_JSON_kind=type(document).__name__,
    decoded_top_level_keys=sorted(document) if isinstance(document, dict) else None,
    original_model_job=manifest["original_process_job"],
    model_executed_by_this_checker=False, source_qualification_transferred=False,
    native_executed=False, full_PyTorch_qualification=False,
    elapsed_seconds=time.monotonic() - started,
    maximum_rss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
print(json.dumps(report, sort_keys=True, indent=2, allow_nan=False))
