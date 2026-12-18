"""Verify the complete historical FE archive without reexecuting its proof."""
import base64
import binascii
import hashlib
import json
from pathlib import Path
import sys
import zlib

HERE = Path(__file__).resolve().parent
GZIP = {"bytes": 2361135, "sha256": "ec8eb185b51c79ceda04d86c876104dd13322dd1a58d0d8588769a1f59270ff9"}
RAW = {"bytes": 59171203, "sha256": "bffd4691a89e488c97c8ed2763ea0f41636d0fb8d1ad86c43faa9170c719ed0e"}
VERSION = "2067:21243350:2361135:1797571723888162331:1797571723888162331"
REMOTE = "/data/heptatorch-original35-fe3335-integrated-r147-v1/unchanged-original-FE99-gate.json.gz"
MAX_OUTPUT = 65536


def need(value, message):
    if not value:
        raise ValueError("historical FE complete archive: " + message)


def pin(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def encoded(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()


def read(name):
    path = HERE / name
    need(path.resolve(strict=True) == path and path.is_file() and not path.is_symlink(),
         "canonical regular input " + name)
    return path.read_bytes()


def main():
    need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and __debug__,
         "isolated interpreter policy")
    request_raw = read("request.json")
    request = json.loads(request_raw)
    need(request["schema"] == "heptatorch.historical-fe3335-archive-reader-request.r152.v1",
         "reader request schema")
    need(request["gzip"] == GZIP and request["raw"] == RAW and request["file_version"] == VERSION,
         "fixed complete archive identity")
    need(len(request["inputs"]) == 39, "37 parts plus manifest and reader")
    before = {name: pin(read(name)) for name in request["inputs"]}
    need(before == request["inputs"], "all whole inputs before transport verification")
    manifest = json.loads(read("manifest.json"))
    need(manifest["schema"] == "heptatorch.historical-fe3335-complete-archive-manifest.r152.v1"
         and manifest["gzip"] == GZIP and manifest["raw"] == RAW
         and manifest["file_version"] == VERSION and manifest["source_proof_file"] == REMOTE
         and manifest["part_count"] == 37 and len(manifest["parts"]) == 37,
         "complete original fixed manifest")

    packed_hash = hashlib.sha256()
    packed_size = 0
    raw_hash = hashlib.sha256()
    raw_size = 0
    crc = 0
    maximum_output_observed = 0
    inflater = zlib.decompressobj(16 + zlib.MAX_WBITS)
    observed = []
    for i, row in enumerate(manifest["parts"]):
        name = "parts/part-%02d.base64" % i
        expected_next = min(GZIP["bytes"], (i + 1) * 65536)
        need(row["index"] == i and row["local_path"] == name
             and row["offset"] == i * 65536 and row["next_offset"] == expected_next
             and row["size"] == GZIP["bytes"] and row["version"] == VERSION
             and row["path"] == REMOTE and row["eof"] is (i == 36)
             and row["whole_POST_GET_equal"] is True,
             "continuous pinned original part metadata %d" % i)
        transport = read(name)
        need(pin(transport) == {"bytes": row["base64_bytes"], "sha256": row["base64_sha256"]},
             "complete transport digest %d" % i)
        need(transport.endswith(b"\n") and transport.count(b"\n") == 1,
             "exact one-line transport %d" % i)
        payload = base64.b64decode(transport[:-1], validate=True)
        need(base64.b64encode(payload) + b"\n" == transport,
             "canonical base64 encoding %d" % i)
        need(len(payload) == expected_next - i * 65536
             and hashlib.sha256(payload).hexdigest() == row["chunk_sha256"],
             "independent raw chunk digest %d" % i)
        blob_hash = hashlib.sha1(b"blob " + str(len(transport)).encode() + b"\0" + transport).hexdigest()
        need(blob_hash == row["git_blob"], "independent complete immutable Git object %d" % i)
        need(not inflater.eof, "no data after the one complete gzip member")
        packed_hash.update(payload)
        packed_size += len(payload)
        pending = payload
        while True:
            pending_before = len(pending)
            block = inflater.decompress(pending, MAX_OUTPUT)
            pending = inflater.unconsumed_tail
            need(not inflater.unused_data, "no trailing bytes or second gzip member")
            need(len(block) <= MAX_OUTPUT, "bounded decompression block")
            maximum_output_observed = max(maximum_output_observed, len(block))
            raw_size += len(block)
            need(raw_size <= RAW["bytes"], "exact declared uncompressed size bound")
            raw_hash.update(block)
            crc = binascii.crc32(block, crc)
            if inflater.eof:
                need(not pending, "no unconsumed bytes at complete gzip EOF")
                break
            if pending:
                need(len(pending) < pending_before or block, "decompression makes progress")
                continue
            if len(block) == MAX_OUTPUT:
                continue
            break
        observed.append({"index": i, "offset": row["offset"], "next_offset": row["next_offset"],
                         "raw_chunk": pin(payload), "transport": pin(transport),
                         "git_blob": blob_hash, "eof": row["eof"]})

    need(inflater.eof and not inflater.unused_data and not inflater.unconsumed_tail,
         "complete single gzip member, CRC and ISIZE trailer accepted")
    need({"bytes": packed_size, "sha256": packed_hash.hexdigest()} == GZIP,
         "complete compressed archive identity")
    need({"bytes": raw_size, "sha256": raw_hash.hexdigest()} == RAW,
         "complete historical raw FE report identity")
    after = {name: pin(read(name)) for name in request["inputs"]}
    need(after == before and read("request.json") == request_raw, "all whole inputs unchanged")
    report = {"schema": "heptatorch.historical-fe3335-complete-archive-readback.r152.v1",
              "status": "PASS_COMPLETE_HISTORICAL_FE_ARCHIVE_BYTES",
              "gzip": GZIP, "raw": RAW, "part_count": 37, "parts": observed,
              "gzip_members": 1, "complete_gzip_crc_and_size_trailer_verified": True,
              "raw_crc32": "%08x" % (crc & 0xffffffff),
              "no_trailing_data": True, "maximum_uncompressed_block": maximum_output_observed,
              "all_whole_inputs_before": before, "all_whole_inputs_after": after,
              "all_inputs_unchanged": True, "raw_JSON_reserialized": False,
              "raw_JSON_parsed": False, "historical_proof_reexecuted": False,
              "new_source_qualification": False, "native_executed": False, "Torch_executed": False}
    out = HERE / "readback"
    out.mkdir(exist_ok=False)
    (out / "complete-readback.json").write_bytes(encoded(report))
    print(json.dumps({key: report[key] for key in ("status", "part_count", "gzip", "raw")},
                     sort_keys=True), flush=True)


if __name__ == "__main__":
    main()
