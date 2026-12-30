"""Verify original immutable Owner captures without running native code."""
import base64
import hashlib
import json
import lzma
import struct
from pathlib import Path

ROOT = Path(__file__).resolve().parent
EXPECTED = {
    "018": (528, "bd5d401c", "06bf18ca2026b254fffba812beb932336c1f0a5f550d54dfbdec51ae8d83d518", "after-public-copy", 64),
    "050": (412, "9ee85a17", "10135503d7bf0ab112ef9fc17a5b5c44295a0d5d1944933264ad9b3420721233", "root-created", 4),
    "058": (404, "efae29b8", "fccc24e106ad4987bf036454f7f777c4d81fb6b6b8d9781c64dd497041add6a4", "root-created", 4),
}


def main():
    result = []
    for case, (size, compressed_prefix, sha, label, frame) in EXPECTED.items():
        root = ROOT / "actual-snapshots" / case
        mcp = json.loads((root / "OWNER_XZ_MCP.raw.json").read_bytes())
        packed = base64.b64decode(mcp["data_base64"], validate=True)
        actual = hashlib.sha256(packed).hexdigest()
        assert len(packed) == size == mcp["size"] == mcp["next_offset"]
        assert mcp["offset"] == 0 and mcp["eof"] is True and mcp["version"]
        assert actual == mcp["chunk_sha256"] and actual.startswith(compressed_prefix)
        decoder = lzma.LZMADecompressor(format=lzma.FORMAT_XZ, memlimit=64 << 20)
        raw = decoder.decompress(packed, max_length=436881)
        assert decoder.eof and not decoder.unused_data
        assert len(raw) == 436880 and hashlib.sha256(raw).hexdigest() == sha
        index = json.loads((root / "INDEX.raw.json").read_bytes())
        records = index if isinstance(index,list) else index.get("checkpoints", index.get("records"))
        assert records is not None
        chosen = [r for r in records if r["label"] == label and r["frame"] == frame]
        assert len(chosen) == 1 and chosen[0]["sha256"] == sha and chosen[0]["length"] == len(raw)
        census = json.loads((root / "CENSUS.raw.json").read_bytes())
        assert census["frame"] == frame and census["label"] == label
        # The descriptor-address relation itself is checked by the production
        # dptr/Owner routines in the following source interpreter run.
        (root / "owner.raw").write_bytes(raw)
        result.append({"case":case,"source_mcp_path":mcp["path"],"version":mcp["version"],
                       "compressed_bytes":size,"compressed_sha256":actual,
                       "raw_bytes":len(raw),"raw_sha256":sha,"label":label,"frame":frame,
                       "next_node":census["next_node"],"census_descriptors":census["all_live_descriptors84"]})
    out={"schema":"r54.copy112.actual-snapshot-full-custody.v1","snapshots":result,
         "native_executed":False,"new_snapshots_synthesized":False}
    (ROOT / "ACTUAL_SNAPSHOT_CUSTODY.json").write_text(json.dumps(out,sort_keys=True,indent=2)+"\n")
    print(json.dumps({"status":"PASS_THREE_ORIGINAL_SNAPSHOTS","bytes":sum(x['raw_bytes'] for x in result)}))


if __name__ == "__main__":
    main()
