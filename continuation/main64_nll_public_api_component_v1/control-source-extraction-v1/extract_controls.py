"""Extract four frozen NLL252 control sources from fixed Git source shards.
No restored source, verifier, comparator, native image or Torch is executed.
Historical evidence members are not base64-decoded, reconstructed or written.
Run with Python -I -B -S. All extraction limits are transport-only limits.
"""
import sys
if sys.flags.optimize:
    raise RuntimeError("Python assertions must remain enabled")
import argparse
import base64
import codecs
import hashlib
import json
import lzma
import math
import os
import re
import shutil
import stat
import struct
from pathlib import Path, PurePosixPath

SCHEMA = "heptatorch.nll252.four-control-source-extractor.v1"
PREFIX = "continuation/main64_nll_public_api_component_v1/control-source-extraction-v1/"
INPUT_PATH = PREFIX + "input.json"
NAMESPACE = "tools/current_runtime/ordinary_f32_nllloss_r46_v1/"
FIXED_DONOR = {
    "repository": "TrillionniumFoundation/HeptaTorch",
    "commit": "e0665e245d971ba0679c5ddbdf6fe70c8f0c3801",
    "tree": "2fa02297e562fb2b6d1e9453eda2057abee9a3a7",
    "namespace_tree": "07ad827d6a2a9f8c17c62b49da61056d35a71d67",
    "shard_tree": "e91729af2e2fafc46daa5db69cb201bac505dfa5",
}
FIXED_BUNDLE = {
    "schema": "heptatorch.content-addressed-source-bundle.r46.v1",
    "compressed": {"bytes": 29169368, "sha256": "f9e86e3d592b740f6551058e219aa396468c64a48422534c8604d1af7fd24826"},
    "uncompressed": {"bytes": 358070821, "sha256": "bbf8af084a20c03b89a426b165078ab84667de19a910db58142073e5f10bb1a9"},
    "blob_count": 4319, "file_count": 8182, "restored_bytes": 413844437,
}
ROLES = {
    "plan": "controls/PLAN.json", "worker": "controls/worker.py",
    "comparator": "controls/comparator.py",
    "control_semantic_lock": "controls/CONTROL_SEMANTIC_LOCK.json",
}
LIMITS = {
    "input_bytes": 524288, "authority_bytes": 1048576,
    "encoded_shard_bytes": 699206, "decoded_shard_bytes": 524288,
    "compressed_spool_bytes": 29169368, "decoder_memlimit_bytes": 134217728,
    "stream_chunk_bytes": 65536, "metadata_bytes": 16777216,
    "metadata_nodes": 262144, "metadata_string_bytes": 1048576,
    "json_depth": 64, "json_number_bytes": 128, "path_bytes": 4096,
    "qualification_index_bytes": 1048576,
    "control_member_bytes": 16777216, "control_total_bytes": 33554432,
}
STAT_FIELDS = ("st_dev", "st_ino", "st_mode", "st_nlink", "st_uid", "st_gid",
               "st_size", "st_mtime_ns", "st_ctime_ns")
HEX64 = re.compile(r"[0-9a-f]{64}\Z")
HEX40 = re.compile(r"[0-9a-f]{40}\Z")
NUMBER = re.compile(rb"-?(?:0|[1-9][0-9]*)(?:\.[0-9]+)?(?:[eE][+-]?[0-9]+)?\Z")
SPECIAL_STRING = re.compile(rb'["\\\x00-\x1f]')
NON_SPACE = re.compile(rb"[^ \t\r\n]")
MODES = (0o600, 0o644, 0o700, 0o755)

class ExtractionError(RuntimeError):
    pass

def need(ok, message):
    if not ok:
        raise ExtractionError(message)

def exact_keys(value, keys, label):
    need(type(value) is dict and set(value) == set(keys), label + ": exact fields")

def strict_pairs(pairs):
    result = {}
    for key, value in pairs:
        need(key not in result, "duplicate JSON object key")
        result[key] = value
    return result

def reject_constant(value):
    raise ExtractionError("non-finite JSON constant")

def finite_float(token):
    value = float(token)
    need(math.isfinite(value), "finite small JSON numeric value")
    return value

def parse_small(raw, limit):
    need(type(raw) is bytes and len(raw) <= limit, "bounded small JSON")
    return json.loads(raw.decode("utf-8", "strict"), object_pairs_hook=strict_pairs,
                      parse_constant=reject_constant, parse_float=finite_float)

def encode(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode("utf-8")

def same(left, right):
    if type(left) is not type(right):
        return False
    if type(left) is dict:
        return set(left) == set(right) and all(same(left[k], right[k]) for k in left)
    if type(left) is list:
        return len(left) == len(right) and all(same(a, b) for a, b in zip(left, right))
    if type(left) is float:
        return math.isfinite(left) and math.isfinite(right) and struct.pack(">d", left) == struct.pack(">d", right)
    return left == right

def identity(raw):
    need(type(raw) is bytes, "raw bytes identity")
    return {
        "blob_sha": hashlib.sha1(b"blob " + str(len(raw)).encode("ascii") + b"\0" + raw).hexdigest(),
        "bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest(),
    }

def pair_identity(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}

def safe_name(name, label="relative path"):
    need(type(name) is str and name and "\0" not in name and "\\" not in name, label)
    need(len(name.encode("utf-8", "strict")) <= LIMITS["path_bytes"], label + ": bounded")
    path = PurePosixPath(name)
    need(not path.is_absolute() and path.as_posix() == name, label + ": canonical")
    need(all(p not in ("", ".", "..") for p in path.parts), label + ": components")
    return path

def valid_pin(pin, label):
    need(type(pin) is dict, label + ": descriptor")
    need(type(pin.get("bytes")) is int and pin["bytes"] >= 0, label + ": byte count")
    need(type(pin.get("sha256")) is str and HEX64.fullmatch(pin["sha256"]) is not None, label + ": SHA256")
    need(type(pin.get("blob_sha")) is str and HEX40.fullmatch(pin["blob_sha"]) is not None, label + ": Git blob")
    safe_name(pin.get("path"), label + ": path")
    need(type(pin.get("mode")) is int and pin["mode"] in MODES, label + ": mode")

def require_identity(raw, pin, label):
    got = identity(raw)
    need(all(got[k] == pin[k] for k in ("blob_sha", "bytes", "sha256")), label + ": complete identity")
    return got

def direct_path(path):
    path = Path(path)
    need(path.is_absolute(), "absolute physical path")
    for member in (path, *path.parents):
        need(not member.is_symlink(), "no symlink in physical path")
    return path

def stat_value(st):
    return {field: getattr(st, field) for field in STAT_FIELDS}

def regular_stat(st, mode, limit):
    need(stat.S_ISREG(st.st_mode) and st.st_nlink == 1, "single regular file")
    need(stat.S_IMODE(st.st_mode) == mode, "exact file mode")
    need(0 <= st.st_size <= limit, "file size limit")

def read_regular(path, mode, limit):
    path = direct_path(path)
    with os.fdopen(os.open(path, os.O_RDONLY | os.O_NOFOLLOW), "rb") as stream:
        before = os.fstat(stream.fileno())
        regular_stat(before, mode, limit)
        fact = stat_value(before)
        raw = stream.read(limit + 1)
        need(len(raw) <= limit, "bounded complete read")
        need(fact == stat_value(os.fstat(stream.fileno())), "stable open file")
    direct_path(path)
    need(fact == stat_value(path.stat()), "stable named file")
    need(len(raw) == before.st_size, "complete regular file length")
    return raw, fact

def read_pinned(repository, pin, limit, watched, domain="donor"):
    valid_pin(pin, "fixed source")
    path = repository.joinpath(*safe_name(pin["path"]).parts)
    raw, physical = read_regular(path, pin["mode"], limit)
    require_identity(raw, pin, "fixed source")
    need(domain in ("package", "donor"), "explicit physical source root")
    key = domain + ":" + pin["path"]
    previous = watched.get(key)
    need(previous is None or previous == physical, "fixed source physical identity retained")
    watched[key] = physical
    return raw

def fsync_directory(path):
    fd = os.open(path, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
    try:
        os.fsync(fd)
    finally:
        os.close(fd)

def write_new(path, raw, mode=0o600):
    need(type(raw) is bytes, "write exact bytes")
    direct_path(path.parent)
    need(not path.exists() and not path.is_symlink(), "fresh output member")
    with os.fdopen(os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, mode), "wb") as stream:
        os.fchmod(stream.fileno(), mode)
        stream.write(raw)
        stream.flush()
        os.fsync(stream.fileno())
    got, _ = read_regular(path, mode, len(raw))
    need(got == raw, "complete output readback")
    return identity(raw)

class MetadataBudget:
    """Bounds retained metadata representation, not process RSS."""
    def __init__(self):
        self.bytes = self.nodes = 0
    def add(self, count=0, nodes=0):
        need(type(count) is int and count >= 0, "metadata byte charge")
        self.bytes += count
        self.nodes += nodes
        need(self.bytes <= LIMITS["metadata_bytes"], "retained metadata bytes")
        need(self.nodes <= LIMITS["metadata_nodes"], "retained metadata nodes")
    def string_limit(self):
        return min(LIMITS["metadata_string_bytes"], LIMITS["metadata_bytes"] - self.bytes)


class XZStream:
    """One authenticated pass; the complete decoded document is never retained."""
    def __init__(self, path):
        self.path, self.fact = path, None
    def chunks(self):
        direct_path(self.path)
        compressed_hash, raw_hash = hashlib.sha256(), hashlib.sha256()
        compressed_count = raw_count = 0
        decompressor = lzma.LZMADecompressor(
            format=lzma.FORMAT_XZ, memlimit=LIMITS["decoder_memlimit_bytes"])
        with os.fdopen(os.open(self.path, os.O_RDONLY | os.O_NOFOLLOW), "rb") as stream:
            before = os.fstat(stream.fileno())
            regular_stat(before, 0o600, LIMITS["compressed_spool_bytes"])
            physical = stat_value(before)
            need(before.st_size == FIXED_BUNDLE["compressed"]["bytes"], "exact compressed spool length")
            while not decompressor.eof:
                if decompressor.needs_input:
                    data = stream.read(LIMITS["stream_chunk_bytes"])
                    need(data, "complete XZ stream before compressed EOF")
                    compressed_count += len(data)
                    need(compressed_count <= FIXED_BUNDLE["compressed"]["bytes"], "compressed stream bound")
                    compressed_hash.update(data)
                else:
                    data = b""
                raw = decompressor.decompress(data, max_length=LIMITS["stream_chunk_bytes"])
                need(not decompressor.unused_data, "no trailing or concatenated XZ data")
                if raw:
                    raw_count += len(raw)
                    need(raw_count <= FIXED_BUNDLE["uncompressed"]["bytes"], "decoded stream bound")
                    raw_hash.update(raw)
                    yield raw
                else:
                    need(decompressor.eof or decompressor.needs_input, "XZ forward progress")
            need(stream.read(1) == b"", "compressed file exhausted at one XZ EOF")
            need(physical == stat_value(os.fstat(stream.fileno())), "stable open compressed spool")
        direct_path(self.path)
        need(physical == stat_value(self.path.stat()), "stable compressed spool path")
        compressed = {"bytes": compressed_count, "sha256": compressed_hash.hexdigest()}
        uncompressed = {"bytes": raw_count, "sha256": raw_hash.hexdigest()}
        need(compressed == FIXED_BUNDLE["compressed"], "complete compressed stream identity")
        need(uncompressed == FIXED_BUNDLE["uncompressed"], "complete decompressed stream identity")
        self.fact = {"compressed": compressed, "uncompressed": uncompressed,
                     "single_XZ_stream": True, "output_chunk_bytes": LIMITS["stream_chunk_bytes"]}


class JSONStream:
    """Strict JSON grammar. Large data strings are delivered or skipped by chunk."""
    def __init__(self, chunks):
        self.chunks = iter(chunks)
        self.buffer, self.offset, self.ended = b"", 0, False
    def ready(self):
        while self.offset == len(self.buffer) and not self.ended:
            try:
                self.buffer, self.offset = next(self.chunks), 0
                need(type(self.buffer) is bytes and 0 < len(self.buffer) <= LIMITS["stream_chunk_bytes"],
                     "bounded JSON input chunk")
            except StopIteration:
                self.buffer, self.offset, self.ended = b"", 0, True
        return not self.ended
    def peek(self):
        return self.buffer[self.offset] if self.ready() else None
    def take(self):
        need(self.ready(), "unexpected JSON EOF")
        value = self.buffer[self.offset]
        self.offset += 1
        return value
    def whitespace(self):
        while self.ready():
            found = NON_SPACE.search(self.buffer, self.offset)
            if found is not None:
                self.offset = found.start()
                return
            self.offset = len(self.buffer)
    def expect(self, value):
        self.whitespace()
        need(self.take() == value, "JSON punctuation")
    def hex4(self):
        raw = bytes(self.take() for _ in range(4))
        need(re.fullmatch(rb"[0-9a-fA-F]{4}", raw) is not None, "JSON Unicode escape")
        return int(raw, 16)

    def string(self, consumer=None, limit=None):
        self.whitespace()
        need(self.take() == 34, "JSON string")
        decoder = codecs.getincrementaldecoder("utf-8")("strict")
        parts = [] if consumer is None and limit is not None else None
        byte_count = character_count = 0
        def emit(text):
            nonlocal byte_count, character_count
            if not text:
                return
            character_count += len(text)
            if parts is not None:
                byte_count += len(text.encode("utf-8", "strict"))
                need(byte_count <= limit, "bounded retained JSON string")
                parts.append(text)
            if consumer is not None:
                consumer(text)
        while True:
            need(self.ready(), "unterminated JSON string")
            found = SPECIAL_STRING.search(self.buffer, self.offset)
            stop = found.start() if found is not None else len(self.buffer)
            if stop > self.offset:
                emit(decoder.decode(self.buffer[self.offset:stop], final=False))
                self.offset = stop
            if found is None:
                continue
            special = self.take()
            need(special >= 32, "unescaped JSON control character")
            emit(decoder.decode(b"", final=True))
            decoder = codecs.getincrementaldecoder("utf-8")("strict")
            if special == 34:
                break
            need(special == 92, "JSON string delimiter")
            escaped = self.take()
            simple = {34: '"', 92: "\\", 47: "/", 98: "\b", 102: "\f",
                      110: "\n", 114: "\r", 116: "\t"}
            if escaped in simple:
                emit(simple[escaped])
                continue
            need(escaped == 117, "JSON escape")
            point = self.hex4()
            if 0xD800 <= point <= 0xDBFF:
                need(self.take() == 92 and self.take() == 117, "paired JSON high surrogate")
                low = self.hex4()
                need(0xDC00 <= low <= 0xDFFF, "JSON low surrogate")
                point = 0x10000 + ((point - 0xD800) << 10) + (low - 0xDC00)
            else:
                need(not 0xDC00 <= point <= 0xDFFF, "unpaired JSON low surrogate")
            emit(chr(point))
        return ("".join(parts) if parts is not None else None), character_count, byte_count

    def key(self, budget):
        value, _, byte_count = self.string(limit=min(LIMITS["path_bytes"], budget.string_limit()))
        budget.add(byte_count, 1)
        return value

    def object_items(self, budget):
        self.expect(123)
        budget.add(2, 1)
        self.whitespace()
        if self.peek() == 125:
            self.take()
            return
        seen = set()
        while True:
            key = self.key(budget)
            need(key not in seen, "duplicate JSON object key")
            seen.add(key)
            self.expect(58)
            yield key
            self.whitespace()
            punctuation = self.take()
            if punctuation == 125:
                return
            need(punctuation == 44, "JSON object separator")
            budget.add(1)
            self.whitespace()

    def value(self, budget, depth=0):
        need(depth <= LIMITS["json_depth"], "JSON metadata nesting bound")
        self.whitespace()
        first = self.peek()
        need(first is not None, "JSON metadata value")
        if first == 34:
            value, _, count = self.string(limit=budget.string_limit())
            budget.add(count, 1)
            return value
        if first == 123:
            result = {}
            for key in self.object_items(budget):
                result[key] = self.value(budget, depth + 1)
            return result
        if first == 91:
            self.take()
            budget.add(2, 1)
            result = []
            self.whitespace()
            if self.peek() == 93:
                self.take()
                return result
            while True:
                result.append(self.value(budget, depth + 1))
                self.whitespace()
                punctuation = self.take()
                if punctuation == 93:
                    return result
                need(punctuation == 44, "JSON array separator")
                budget.add(1)
        if first in (116, 102, 110):
            token, value = {116: (b"true", True), 102: (b"false", False), 110: (b"null", None)}[first]
            need(bytes(self.take() for _ in token) == token, "JSON literal")
            budget.add(len(token), 1)
            return value
        token = bytearray()
        while self.peek() is not None and self.peek() in b"-+0123456789.eE":
            token.append(self.take())
            need(len(token) <= LIMITS["json_number_bytes"], "JSON number bound")
        need(token and NUMBER.fullmatch(bytes(token)) is not None, "JSON finite numeric token")
        budget.add(len(token), 1)
        value = float(token) if any(c in token for c in b".eE") else int(token)
        need(type(value) is int or math.isfinite(value), "finite JSON numeric value")
        return value

    def finish(self):
        self.whitespace()
        need(self.peek() is None, "exact JSON document with no trailing bytes")


class Base64Member:
    """Only an explicitly selected source member can reach this decoder."""
    def __init__(self, path, expected):
        self.path, self.expected = path, expected
        self.pending, self.padded = b"", False
        self.count = self.characters = 0
        self.sha256 = hashlib.sha256()
        self.blob = hashlib.sha1(b"blob " + str(expected["bytes"]).encode("ascii") + b"\0")
        self.stream = os.fdopen(os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o600), "wb")
        os.fchmod(self.stream.fileno(), 0o600)
        self.complete = None
    def feed(self, text):
        raw = text.encode("ascii", "strict")
        need(not self.padded or not raw, "selected base64 ends after padding")
        self.characters += len(raw)
        need(self.characters <= 4 * ((self.expected["bytes"] + 2) // 3), "selected encoded member bound")
        data = self.pending + raw
        whole = len(data) - len(data) % 4
        part, self.pending = data[:whole], data[whole:]
        if not part:
            return
        if b"=" in part:
            need(not self.pending, "selected base64 padding only in final quartet")
            self.padded = True
        decoded = base64.b64decode(part, validate=True)
        self.count += len(decoded)
        need(self.count <= self.expected["bytes"], "selected decoded member bound")
        self.sha256.update(decoded)
        self.blob.update(decoded)
        self.stream.write(decoded)
    def finish(self):
        need(not self.pending, "complete selected base64 quartets")
        need(self.count == self.expected["bytes"], "selected member exact byte count")
        need(self.sha256.hexdigest() == self.expected["sha256"], "selected member complete SHA256")
        self.stream.flush()
        os.fsync(self.stream.fileno())
        self.stream.close()
        self.complete = {"blob_sha": self.blob.hexdigest(), "bytes": self.count,
                         "sha256": self.sha256.hexdigest()}
        raw, _ = read_regular(self.path, 0o600, self.expected["bytes"])
        need(identity(raw) == self.complete, "selected member complete readback")
        return self.complete
    def close(self):
        if not self.stream.closed:
            self.stream.close()

FIXED_AUTHORITIES = json.loads(r'''{
  "namespace": {
    "path": "tools/current_runtime/ordinary_f32_nllloss_r46_v1/NAMESPACE.json",
    "blob_sha": "e6a09dda4484fd238b58bfc26508292dbb962f2b",
    "bytes": 13383,
    "sha256": "d5e07da22161e2b6a364fa80d2bad1aff25032d5ee5dafa32fcfe8f0433bff81",
    "mode": 420
  },
  "bundle": {
    "path": "tools/current_runtime/ordinary_f32_nllloss_r46_v1/SOURCE_BUNDLE.json",
    "blob_sha": "ff858e104121b93e82792b9ce0b46ed0d70d096a",
    "bytes": 9658,
    "sha256": "e847840e0bd02cc935357c85214949fb165a2b5274cf3f95d9aea17f6666b2fa",
    "mode": 420
  },
  "restorer": {
    "path": "tools/current_runtime/ordinary_f32_nllloss_r46_v1/restore_source.py",
    "blob_sha": "28b0f097968ce383d29c25f876b9b56b624d7808",
    "bytes": 3944,
    "sha256": "56b4b1fbb069d6016545ca697dd79db7c545b44947b1cac954deeaf77eded3e8",
    "mode": 420
  },
  "qualification_verifier": {
    "path": "tools/current_runtime/ordinary_f32_nllloss_r46_v1/verify_qualifications.py",
    "blob_sha": "330eac94f1d0492971bb234e496d45baeb709caf",
    "bytes": 6137,
    "sha256": "3266dc7a325e4a2f5d43a1bc5807080e826e04f88346f27320cd3fe7f08b40fd",
    "mode": 420
  }
}''')

def check_file_descriptor(value, label):
    need(type(value) is dict and {"bytes", "sha256", "mode"} <= set(value), label + ": fields")
    need(type(value["bytes"]) is int and 0 <= value["bytes"] <= FIXED_BUNDLE["restored_bytes"], label + ": size")
    need(type(value["sha256"]) is str and HEX64.fullmatch(value["sha256"]) is not None, label + ": digest")
    need(type(value["mode"]) is int and value["mode"] in MODES, label + ": mode")


def scan_container(spool, selected, directory):
    """A pass retains metadata and only the explicitly selected raw members."""
    budget = MetadataBudget()
    stream = XZStream(spool)
    scanner = JSONStream(stream.chunks())
    files, blobs, extras, opened, recovered = {}, {}, {}, {}, {}
    root_fields = set()
    try:
        for field in scanner.object_items(budget):
            root_fields.add(field)
            if field == "files":
                for name in scanner.object_items(budget):
                    safe_name(name, "container member")
                    need(len(files) < FIXED_BUNDLE["file_count"], "container file count bound")
                    descriptor = scanner.value(budget)
                    check_file_descriptor(descriptor, "container member")
                    files[name] = descriptor
            elif field == "blobs":
                for digest in scanner.object_items(budget):
                    need(HEX64.fullmatch(digest) is not None, "container blob digest")
                    need(len(blobs) < FIXED_BUNDLE["blob_count"], "container blob count bound")
                    fields, data_seen, characters = {}, False, None
                    sink = None
                    for key in scanner.object_items(budget):
                        if key == "data":
                            data_seen = True
                            if digest in selected:
                                sink = Base64Member(directory / (digest + ".raw"), selected[digest])
                                opened[digest] = sink
                                _, characters, _ = scanner.string(consumer=sink.feed)
                            else:
                                # No base64 decoder, file writer or evidence parser is called.
                                _, characters, _ = scanner.string()
                        else:
                            fields[key] = scanner.value(budget)
                    need(data_seen and type(fields.get("bytes")) is int, "blob data and declared bytes")
                    need(0 <= fields["bytes"] <= FIXED_BUNDLE["restored_bytes"], "declared blob byte bound")
                    need(characters == 4 * ((fields["bytes"] + 2) // 3), "blob encoded character count")
                    blobs[digest] = {"fields": fields, "encoded_data_characters": characters}
                    if sink is not None:
                        need(fields["bytes"] == selected[digest]["bytes"], "selected blob descriptor size")
                        recovered[digest] = {"identity": sink.finish(), "path": sink.path}
            else:
                extras[field] = scanner.value(budget)
        scanner.finish()
        need(stream.fact is not None, "full authenticated XZ pass reached EOF")
        need({"files", "blobs"} <= root_fields, "container files and blobs fields")
        need(len(files) == FIXED_BUNDLE["file_count"], "exact container file count")
        need(len(blobs) == FIXED_BUNDLE["blob_count"], "exact container blob count")
        need({v["sha256"] for v in files.values()} == set(blobs), "complete file-to-blob membership")
        for descriptor in files.values():
            need(descriptor["bytes"] == blobs[descriptor["sha256"]]["fields"]["bytes"], "file and blob size equality")
        need(sum(v["bytes"] for v in files.values()) == FIXED_BUNDLE["restored_bytes"], "complete restored descriptor byte total")
        need(set(recovered) == set(selected), "every and only selected digest recovered")
        metadata = {"files": files, "blob_metadata_without_data": blobs, "root_metadata": extras}
        encoded = encode(metadata)
        need(len(encoded) <= LIMITS["metadata_bytes"], "bounded encoded complete source metadata")
        return {
            "metadata": metadata, "metadata_identity": identity(encoded), "recovered": recovered,
            "stream": stream.fact, "metadata_budget": {"bytes": budget.bytes, "nodes": budget.nodes},
            "decoded_selected_members": len(recovered),
            "decoded_selected_bytes": sum(v["identity"]["bytes"] for v in recovered.values()),
            "skipped_blob_data_tokens": len(blobs) - len(recovered),
        }
    finally:
        for sink in opened.values():
            sink.close()


def read_config(repository, input_relative, input_sha256, watched):
    need(input_relative == INPUT_PATH, "fixed extractor input path")
    need(HEX64.fullmatch(input_sha256) is not None, "externally fixed input SHA256")
    raw, physical = read_regular(repository / input_relative, 0o644, LIMITS["input_bytes"])
    need(hashlib.sha256(raw).hexdigest() == input_sha256, "complete external input commitment")
    value = parse_small(raw, LIMITS["input_bytes"])
    exact_keys(value, (
        "schema", "donor", "program", "authorities", "namespace_scope", "namespace_member_count",
        "source_bundle", "shards", "controls", "limits", "design_reference", "execution_scope",
    ), "extractor input")
    need(value["schema"] == SCHEMA, "extractor input schema")
    need(same(value["donor"], FIXED_DONOR), "fixed donor commit and trees")
    need(same(value["authorities"], FIXED_AUTHORITIES), "fixed complete source authority descriptors")
    need(value["namespace_scope"] == NAMESPACE[:-1] and type(value["namespace_member_count"]) is int and value["namespace_member_count"] == 78, "fixed namespace")
    need(same(value["source_bundle"], FIXED_BUNDLE), "fixed source bundle identity and counts")
    need(same(value["controls"], ROLES), "only four control roles and fixed output names")
    need(same(value["limits"], LIMITS), "unchanged finite extraction bounds")
    need(same(value["execution_scope"], {
        "source_only": True, "native_or_Torch_execution": False, "old_entry_execution": False,
        "historical_evidence_member_decoding": False, "network_access": False,
    }), "source-only extraction scope")
    valid_pin(value["program"], "extractor program")
    need(value["program"]["path"] == PREFIX + "extract_controls.py", "fixed program path")
    need(Path(os.path.abspath(__file__)) == repository / value["program"]["path"], "actual program physical location")
    read_pinned(repository, value["program"], LIMITS["authority_bytes"], watched, domain="package")
    need(type(value["shards"]) is list and len(value["shards"]) == 56, "exact fixed shard population")
    for ordinal, pin in enumerate(value["shards"]):
        valid_pin(pin, "source shard")
        need(pin["path"] == NAMESPACE + "source-shards/part-%04d.json" % ordinal, "complete ordered shard path")
        need(pin["mode"] == 0o644 and 0 < pin["bytes"] <= LIMITS["encoded_shard_bytes"], "shard file bounds")
    watched["package:" + input_relative] = physical
    return value, identity(raw)


def admit_authorities(repository, config, watched):
    bodies = {}
    for role, pin in config["authorities"].items():
        bodies[role] = read_pinned(repository, pin, LIMITS["authority_bytes"], watched)
    namespace = parse_small(bodies["namespace"], LIMITS["authority_bytes"])
    exact_keys(namespace, ("excluded_self", "files", "schema", "scope"), "original namespace")
    need(namespace["schema"] == "heptatorch.exact-source-namespace.r46.v1", "original namespace schema")
    need(namespace["scope"] == NAMESPACE[:-1] and namespace["excluded_self"] == "NAMESPACE.json", "original namespace location")
    need(type(namespace["files"]) is dict and len(namespace["files"]) + 1 == 78, "complete original namespace member table")
    for name, descriptor in namespace["files"].items():
        safe_name(name, "namespace member")
        check_file_descriptor(descriptor, "namespace descriptor")
    bundle = parse_small(bodies["bundle"], LIMITS["authority_bytes"])
    exact_keys(bundle, (*FIXED_BUNDLE, "shards"), "original bundle")
    need(same({k: bundle[k] for k in FIXED_BUNDLE}, FIXED_BUNDLE), "original bundle full commitments")
    need(type(bundle["shards"]) is list and len(bundle["shards"]) == 56, "original bundle shard count")
    for ordinal, (actual, fixed) in enumerate(zip(bundle["shards"], config["shards"])):
        exact_keys(actual, ("bytes", "name", "sha256"), "original shard descriptor")
        need(actual["name"] == "source-shards/part-%04d.json" % ordinal, "original shard ordinal name")
        expected = namespace["files"][actual["name"]]
        need(same(expected, {"bytes": fixed["bytes"], "mode": fixed["mode"], "sha256": fixed["sha256"]}), "shard namespace and Git input descriptor")
        need(actual["bytes"] == fixed["bytes"] and actual["sha256"] == fixed["sha256"], "shard bundle descriptor")
    for role, pin in config["authorities"].items():
        if role != "namespace":
            relative = pin["path"][len(NAMESPACE):]
            need(same(namespace["files"][relative], {"bytes": pin["bytes"], "mode": pin["mode"], "sha256": pin["sha256"]}), "original plain authority namespace commitment")
    actual = set()
    base = repository / NAMESPACE
    direct_path(base)
    for directory, directories, filenames in os.walk(base, followlinks=False):
        direct_path(Path(directory))
        need(all(not (Path(directory) / name).is_symlink() for name in directories), "direct namespace directories")
        for name in filenames:
            path = Path(directory) / name
            direct_path(path)
            relative = path.relative_to(base).as_posix()
            need(relative not in actual and len(actual) < 78, "namespace membership bound")
            actual.add(relative)
    need(actual == set(namespace["files"]) | {"NAMESPACE.json"}, "exact namespace filesystem member names")
    return namespace, bundle


def admit_compressed_spool(repository, config, spool, watched):
    digest, count, receipts = hashlib.sha256(), 0, []
    with os.fdopen(os.open(spool, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o600), "wb") as stream:
        os.fchmod(stream.fileno(), 0o600)
        for ordinal, pin in enumerate(config["shards"]):
            raw = read_pinned(repository, pin, LIMITS["encoded_shard_bytes"], watched)
            item = parse_small(raw, LIMITS["encoded_shard_bytes"])
            exact_keys(item, ("data", "decoded", "index"), "source shard JSON")
            need(type(item["index"]) is int and item["index"] == ordinal, "source shard ordinal")
            exact_keys(item["decoded"], ("bytes", "sha256"), "source shard decoded descriptor")
            need(type(item["decoded"]["bytes"]) is int and 0 < item["decoded"]["bytes"] <= LIMITS["decoded_shard_bytes"], "compressed chunk bound")
            need(type(item["decoded"]["sha256"]) is str and HEX64.fullmatch(item["decoded"]["sha256"]) is not None, "compressed chunk digest")
            need(type(item["data"]) is str, "compressed chunk base64 text")
            chunk = base64.b64decode(item["data"], validate=True)
            need(pair_identity(chunk) == item["decoded"], "complete compressed chunk identity")
            count += len(chunk)
            need(count <= LIMITS["compressed_spool_bytes"], "complete compressed spool bound")
            digest.update(chunk)
            stream.write(chunk)
            receipts.append({"ordinal": ordinal, "physical": pin, "decoded": item["decoded"]})
        stream.flush()
        os.fsync(stream.fileno())
    need({"bytes": count, "sha256": digest.hexdigest()} == FIXED_BUNDLE["compressed"], "whole ordered compressed source")
    return receipts


def require_same_metadata(first, later):
    need(first["metadata_identity"] == later["metadata_identity"], "all pass metadata encodings identical")
    need(same(first["metadata"], later["metadata"]), "all pass complete metadata equal")
    del later["metadata"]


def index_roles(index, files):
    need(type(index) is dict and set(ROLES) <= set(index), "original four index roles")
    controls = index.get("original_controls")
    need(type(controls) is dict and {"worker", "comparator"} <= set(controls), "original control commitments")
    resolved, selected = {}, {}
    total = 0
    for role in ROLES:
        entry = index[role]
        need(type(entry) is dict and {"path", "bytes", "sha256"} <= set(entry), "complete original control descriptor")
        name = entry["path"]
        safe_name(name, "original control member")
        need(name in files, "original control member in admitted source table")
        original = files[name]
        need(type(entry["bytes"]) is int and type(entry["sha256"]) is str, "original control descriptor types")
        need(entry["bytes"] == original["bytes"] and entry["sha256"] == original["sha256"], "index and complete source descriptor agree")
        need(0 < original["bytes"] <= LIMITS["control_member_bytes"], "bounded pure control member")
        total += original["bytes"]
        need(total <= LIMITS["control_total_bytes"], "bounded four control byte total")
        if role in ("worker", "comparator"):
            exact_keys(controls[role], ("bytes", "sha256"), "original control identity")
            need(same(controls[role], {"bytes": original["bytes"], "sha256": original["sha256"]}), "exact original worker/comparator commitment")
        resolved[role] = {"index_descriptor": entry, "file_descriptor": original, "original_path": name}
        pair = {"bytes": original["bytes"], "sha256": original["sha256"]}
        old = selected.get(pair["sha256"])
        need(old is None or same(old, pair), "consistent selected digest metadata")
        selected[pair["sha256"]] = pair
    return resolved, selected


def pass_record(value):
    return {
        "stream": value["stream"], "complete_metadata": value["metadata_identity"],
        "metadata_budget": value["metadata_budget"],
        "decoded_selected_members": value["decoded_selected_members"],
        "decoded_selected_bytes": value["decoded_selected_bytes"],
        "skipped_blob_data_tokens": value["skipped_blob_data_tokens"],
    }


def publish_selected(output, relative, recovered, expected, mode):
    safe_name(relative, "fixed selected output")
    path = output / relative
    raw, _ = read_regular(recovered["path"], 0o600, expected["bytes"])
    need(identity(raw) == recovered["identity"], "selected source unchanged before publication")
    need(pair_identity(raw) == {"bytes": expected["bytes"], "sha256": expected["sha256"]}, "selected source original identity")
    got = write_new(path, raw, mode)
    need(got == recovered["identity"], "selected output whole identity")
    return {"path": relative, **got, "mode": mode}


def verify_current_inputs(repository, source_repository, config, input_identity, watched):
    pins = [{"root": "package", "pin": config["program"]}]
    pins += [{"root": "donor", "pin": pin}
             for pin in [*config["authorities"].values(), *config["shards"]]]
    pins.append({"root": "package", "pin": {"path": INPUT_PATH, **input_identity, "mode": 0o644}})
    need(len({(row["root"], row["pin"]["path"]) for row in pins}) == len(pins), "runtime source locations unique")
    for row in pins:
        pin = row["pin"]
        root = repository if row["root"] == "package" else source_repository
        limit = LIMITS["encoded_shard_bytes"] if pin["path"].startswith(NAMESPACE + "source-shards/") else LIMITS["authority_bytes"]
        read_pinned(root, pin, limit, watched, domain=row["root"])
    return pins

def extract(repository, source_repository, config, input_identity, output, watched):
    namespace, bundle = admit_authorities(source_repository, config, watched)
    need(not output.exists() and not output.is_symlink(), "fresh independent extraction output")
    direct_path(output.parent)
    need(all(root not in output.parents and output not in root.parents and output != root
             for root in (repository, source_repository)), "extraction output outside both source checkouts")
    output.mkdir(mode=0o700)
    work = output / ".work"
    work.mkdir(mode=0o700)
    spool = work / "source.xz"
    outputs = {}
    try:
        shard_receipts = admit_compressed_spool(source_repository, config, spool, watched)
        directories = {}
        for phase in ("metadata", "index", "controls"):
            directories[phase] = work / phase
            directories[phase].mkdir(mode=0o700)

        first = scan_container(spool, {}, directories["metadata"])
        files = first["metadata"]["files"]
        need("QUALIFICATION_INDEX.json" in files, "original qualification index member")
        index_descriptor = files["QUALIFICATION_INDEX.json"]
        need(0 < index_descriptor["bytes"] <= LIMITS["qualification_index_bytes"], "bounded original qualification index")
        index_pair = {"bytes": index_descriptor["bytes"], "sha256": index_descriptor["sha256"]}

        second = scan_container(spool, {index_pair["sha256"]: index_pair}, directories["index"])
        require_same_metadata(first, second)
        original_index = second["recovered"][index_pair["sha256"]]
        index_raw, _ = read_regular(original_index["path"], 0o600, LIMITS["qualification_index_bytes"])
        need(identity(index_raw) == original_index["identity"], "complete qualification index physical readback")
        index = parse_small(index_raw, LIMITS["qualification_index_bytes"])
        resolved, selected = index_roles(index, files)

        third = scan_container(spool, selected, directories["controls"])
        require_same_metadata(first, third)
        # Selected controls remain original bytes. Their numerical lexemes and
        # semantic policy are not parsed, rewritten or interpreted by this extractor.

        runtime_pins = verify_current_inputs(repository, source_repository, config, input_identity, watched)
        # Recheck namespace membership after all streaming passes; other plain files
        # have descriptor/membership checks, not a false whole-body verification claim.
        admit_authorities(source_repository, config, watched)
        (output / "controls").mkdir(mode=0o700)
        outputs["qualification_index"] = publish_selected(
            output, "QUALIFICATION_INDEX.json", original_index, index_descriptor, index_descriptor["mode"])
        for role, relative in ROLES.items():
            original = resolved[role]["file_descriptor"]
            outputs[role] = publish_selected(
                output, relative, third["recovered"][original["sha256"]], original, original["mode"])
        metadata_raw = encode(first["metadata"])
        need(identity(metadata_raw) == first["metadata_identity"], "complete metadata unchanged before publication")
        outputs["source_metadata"] = {"path": "SOURCE_METADATA.json",
            **write_new(output / "SOURCE_METADATA.json", metadata_raw), "mode": 0o600}
        del metadata_raw
        report = {
            "schema": SCHEMA,
            "status": "PASS_SOURCE_ONLY_FOUR_CONTROL_EXTRACTION",
            "donor": FIXED_DONOR, "input": {"path": INPUT_PATH, **input_identity},
            "program": config["program"], "authorities": config["authorities"],
            "source_namespace_members": 78, "source_namespace": NAMESPACE[:-1],
            "source_bundle": FIXED_BUNDLE, "shards": shard_receipts,
            "passes": [pass_record(first), pass_record(second), pass_record(third)],
            "complete_runtime_input_pins": runtime_pins,
            "complete_runtime_input_physical_facts": watched,
            "resolved_original_controls": resolved, "outputs": outputs,
            "expected_original_case_count": 252,
            "control_semantics_interpreted_or_qualified": False,
            "limits": LIMITS,
            "qualification_scope": {
                "source_controls_only": True, "native_or_Torch_executed": False,
                "worker_or_comparator_or_old_entry_executed": False,
                "historical_evidence_members_decoded_or_written": False,
                "historical_evidence_per_member_hashes_reverified": False,
                "old_252_qualification_replayed_or_transferred": False,
                "new_case_population": False, "full_PyTorch_rewrite_complete": False,
                "new_native_image_and_complete_new_SOURCE_required": True,
                "decoder_memory_limit_is_not_measured_RSS": True,
            },
        }
    finally:
        # This is a newly created private work tree with no caller-owned files.
        if work.exists():
            direct_path(work)
            shutil.rmtree(work)
        fsync_directory(output)

    expected = {row["path"] for row in outputs.values()}
    actual = {p.relative_to(output).as_posix() for p in output.rglob("*") if p.is_file()}
    need(actual == expected and len(actual) == 6, "only metadata/index/four controls are published")
    body = encode(report)
    receipt = {"path": "EXTRACTION.json", **write_new(output / "EXTRACTION.json", body), "mode": 0o600}
    fsync_directory(output / "controls")
    fsync_directory(output)
    return {"status": report["status"], "receipt": receipt, "control_members": 4,
            "expected_original_case_count": 252, "native_or_Torch_executed": False}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repository", required=True, help="checkout containing this extractor and frozen input")
    parser.add_argument("--source-repository", required=True, help="checkout containing the exact fixed donor source namespace")
    parser.add_argument("--input", required=True, help="exact repository-relative frozen input path")
    parser.add_argument("--input-sha256", required=True, help="external complete input SHA256")
    parser.add_argument("--output", required=True, help="fresh directory outside the repository")
    args = parser.parse_args()
    need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,
         "actual isolated no-site no-bytecode Python invocation")
    repository = direct_path(Path(os.path.abspath(args.repository)))
    need(repository.is_dir(), "extractor repository directory")
    source_repository = direct_path(Path(os.path.abspath(args.source_repository)))
    need(source_repository.is_dir(), "fixed donor source repository directory")
    output = Path(os.path.abspath(args.output))
    watched = {}
    config, input_identity = read_config(repository, args.input, args.input_sha256, watched)
    result = extract(repository, source_repository, config, input_identity, output, watched)
    print(json.dumps(result, sort_keys=True, allow_nan=False), flush=True)
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception as error:
        # No PASS receipt is fabricated on incomplete extraction or an exhausted bound.
        print(json.dumps({"status": "FAIL_SOURCE_CONTROL_EXTRACTION",
                          "error_type": type(error).__name__, "error": str(error)[:2000],
                          "native_or_Torch_executed": False}, sort_keys=True), file=sys.stderr, flush=True)
        raise SystemExit(1)
