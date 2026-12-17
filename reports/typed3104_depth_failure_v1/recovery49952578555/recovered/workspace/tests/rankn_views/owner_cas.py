"""Streaming lossless evidence storage for whole actual native Owner reads."""
import gzip
import hashlib
import json
from pathlib import Path

BLOCK_BYTES = 65536


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


class Writer:
    def __init__(self, root):
        self.root = Path(root)
        self.root.mkdir(parents=True, exist_ok=False)
        (self.root / "blocks").mkdir()
        (self.root / "owners").mkdir()
        self.blocks = set()
        self.owners = set()
        self.observations = self.logical_bytes = self.stored_bytes = 0

    def put(self, raw):
        digest = sha(raw)
        self.observations += 1
        self.logical_bytes += len(raw)
        if digest not in self.owners:
            chunks = []
            for offset in range(0, len(raw), BLOCK_BYTES):
                block = raw[offset:offset + BLOCK_BYTES]
                key = sha(block)
                chunks.append(key)
                if key not in self.blocks:
                    compressed = gzip.compress(block, compresslevel=6, mtime=0)
                    (self.root / "blocks" / (key + ".gz")).write_bytes(compressed)
                    self.stored_bytes += len(compressed)
                    self.blocks.add(key)
            identity = dict(schema="heptatorch.whole-owner-cas.v1", bytes=len(raw), sha256=digest,
                            block_bytes=BLOCK_BYTES, blocks=chunks)
            (self.root / "owners" / (digest + ".json")).write_text(
                json.dumps(identity, sort_keys=True, separators=(",", ":")) + "\n")
            self.owners.add(digest)
        return digest

    def report(self):
        return dict(schema="heptatorch.whole-owner-cas.v1", block_bytes=BLOCK_BYTES,
                    unique_blocks=len(self.blocks), unique_owners=len(self.owners),
                    actual_observations=self.observations, cumulative_raw_bytes=self.logical_bytes,
                    stored_compressed_block_bytes=self.stored_bytes, full_raw_owner_bytes_retained=True)


class Reader:
    def __init__(self, root):
        self.root = Path(root)
        self.cache = {}
        self.used_owners, self.used_blocks = set(), set()

    def get(self, digest, length):
        if digest in self.cache:
            raw = self.cache[digest]
            if len(raw) != length:
                raise AssertionError("cached Owner length mismatch")
            return raw
        row = json.loads((self.root / "owners" / (digest + ".json")).read_text())
        if (row["schema"] != "heptatorch.whole-owner-cas.v1" or row["sha256"] != digest
                or row["bytes"] != length or row["block_bytes"] != BLOCK_BYTES
                or len(row["blocks"]) != (length + BLOCK_BYTES - 1) // BLOCK_BYTES):
            raise AssertionError("complete Owner block manifest identity")
        chunks = []
        for number, key in enumerate(row["blocks"]):
            chunk = gzip.decompress((self.root / "blocks" / (key + ".gz")).read_bytes())
            expected_size = min(BLOCK_BYTES, length - number * BLOCK_BYTES)
            if sha(chunk) != key or len(chunk) != expected_size:
                raise AssertionError("exact raw Owner block digest and extent")
            chunks.append(chunk)
            self.used_blocks.add(key)
        raw = b"".join(chunks)
        if len(raw) != length or sha(raw) != digest:
            raise AssertionError("complete physical Owner digest")
        self.used_owners.add(digest)
        if len(self.cache) >= 8:
            del self.cache[next(iter(self.cache))]
        self.cache[digest] = raw
        return raw
