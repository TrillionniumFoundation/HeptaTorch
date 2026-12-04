"""Explicit legacy bias126-to133 wire mapping for pinned spatial qualifiers.

This adapter is installed only around frozen legacy spatial tests. New signbit
tests use an empty mapped-image set and therefore keep physical opcode126.
Every captured record contains the actual request and response bytes.
"""

import gzip
import hashlib
import json
from pathlib import Path
import re
import struct
import time


ADAPTIVE_WIRE_SHA256 = "983fd3358ba36ba4e556c6393a5d8dc394907ed1eccc27e016a9a93daeb0777c"
INTEGER_WIRE_SHA256 = "7a30d7bca140e3a4cc9d63a3e6930b92d2ffd60ad4503895419d8a63e67c8bd9"


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def need(ok, message):
    if not ok:
        raise ValueError(message)


def request(raw, enabled):
    """Change only selected command opcode words in a complete legacy packet."""
    if not enabled:
        return raw, ()
    need(len(raw) >= 32 and raw[:8] == b"HTORCH03", "invalid legacy request header")
    count, length, reserved = struct.unpack_from("<3Q", raw, 8)
    need(length == len(raw) and reserved == 0 and 32 + 64 * count <= len(raw),
         "invalid legacy request extent")
    changed = bytearray(raw)
    mapped = []
    for index in range(count):
        at = 32 + 64 * index
        if struct.unpack_from("<Q", raw, at)[0] == 126:
            struct.pack_into("<Q", changed, at, 133)
            mapped.append(index)
    physical = bytes(changed)
    inverse = bytearray(physical)
    for index in mapped:
        struct.pack_into("<Q", inverse, 32 + 64 * index, 126)
    need(bytes(inverse) == raw, "request mapping changed another byte")
    return physical, tuple(mapped)


def response(raw, mapped):
    """Return logical legacy opcodes after retaining the actual response."""
    if not mapped:
        return raw
    need(len(raw) >= 32 and raw[:8] == b"HTORSP03", "invalid mapped response header")
    version, count, status = struct.unpack_from("<3Q", raw, 8)
    need(version == 3, "wrong mapped response version")
    if status:
        need(count == 0 and len(raw) == 32, "invalid mapped refusal extent")
        return raw
    need(count > max(mapped), "mapped result record missing")
    logical = bytearray(raw)
    positions = []
    at = 32
    for index in range(count):
        need(at + 32 <= len(raw), "truncated mapped result record")
        opcode, error, value, size = struct.unpack_from("<4Q", raw, at)
        need(error == 0 and at + 32 + size <= len(raw), "invalid mapped result")
        if index in mapped:
            need(opcode == 133, "physical bias-first response is not 133")
            struct.pack_into("<Q", logical, at, 126)
            positions.append(at)
        at += 32 + size
    need(at == len(raw), "trailing mapped response bytes")
    inverse = bytearray(logical)
    for at in positions:
        struct.pack_into("<Q", inverse, at, 133)
    need(bytes(inverse) == raw, "response mapping changed another byte")
    return bytes(logical)


class MappingScope:
    def __init__(self, path, mapped_images):
        self.path = Path(path)
        self.mapped_images = frozenset(mapped_images)
        need(all(re.fullmatch(r"[0-9a-f]{64}", value) for value in self.mapped_images),
             "invalid native image identity")
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self._raw = self.path.open("xb")
        self._journal = gzip.GzipFile(filename="", fileobj=self._raw, mode="wb", mtime=0)
        self._restores = []
        self._images = {}
        self._cache = {}
        self.frames = 0
        self.mapped_frames = 0
        self.mapped_records = 0
        self.closed = False

    def __enter__(self):
        return self

    def __exit__(self, typ, value, traceback):
        self.close()

    def image(self, executable):
        path = Path(executable).resolve(strict=True)
        st = path.stat()
        key = (str(path), st.st_dev, st.st_ino, st.st_size, st.st_mtime_ns)
        if key not in self._cache:
            self._cache[key] = sha(path.read_bytes())
        return self._cache[key]

    def record(self, image, logical_request, physical_request, physical_response,
               logical_response, mapped, transport):
        self.frames += 1
        self.mapped_frames += bool(mapped)
        self.mapped_records += len(mapped)
        self._images[image] = self._images.get(image, 0) + 1
        row = {
            "frame": self.frames,
            "native_sha256": image,
            "transport": transport,
            "mapped_command_indexes": list(mapped),
            "logical_request_sha256": sha(logical_request),
            "physical_request_hex": physical_request.hex(),
            "physical_response_hex": physical_response.hex(),
            "logical_response_sha256": sha(logical_response),
        }
        self._journal.write((json.dumps(row, sort_keys=True, separators=(",", ":")) + "\n").encode())

    def install_adaptive(self, module):
        need(sha(Path(module.__file__).read_bytes()) == ADAPTIVE_WIRE_SHA256,
             "adaptive wire source changed")
        previous = module.Session
        scope = self

        class BoundSession(previous):
            def __init__(self, executable):
                self._mapping_image = scope.image(executable)
                super().__init__(executable)

            def exchange(self, body, opcode):
                original = body
                body, mapped = request(body, self._mapping_image in scope.mapped_images)
                # Preserve the pinned exchange framing, extent checks, read/write
                # methods, frame accounting, parser, and process cleanup.
                end = time.monotonic() + module.TIMEOUT
                self._write(b"HTOWNR01" + struct.pack("<Q", len(body)) + body, end)
                magic, size = struct.unpack("<8sQ", self._read(16, end))
                module.need(magic == b"HTOWNS01" and 32 <= size <= module.FRAME_CAP,
                            "invalid native frame extent")
                actual = self._read(size, end)
                self.frames += 1
                logical = response(actual, mapped)
                scope.record(self._mapping_image, original, body, actual, logical,
                             mapped, "adaptive")
                return module.parse(logical, opcode)

        module.Session = BoundSession
        self._restores.append(lambda: setattr(module, "Session", previous))
        return module

    def install_integer(self, module):
        need(sha(Path(module.__file__).read_bytes()) == INTEGER_WIRE_SHA256,
             "integer owner wire source changed")
        previous = module.Session
        scope = self

        class BoundSession(previous):
            def __init__(self, executable, *args, **kwargs):
                self._mapping_image = scope.image(executable)
                super().__init__(executable, *args, **kwargs)

            def exchange(self, body):
                original = body
                physical, mapped = request(body, self._mapping_image in scope.mapped_images)
                actual = super().exchange(physical)
                logical = response(actual, mapped)
                scope.record(self._mapping_image, original, physical, actual,
                             logical, mapped, "integer-owner")
                return logical

        module.Session = BoundSession
        self._restores.append(lambda: setattr(module, "Session", previous))
        return module

    def install_loader(self, namespace):
        previous = namespace["load"]
        scope = self

        def load(name, path):
            module = previous(name, path)
            if Path(path).name == "protocol.py":
                scope.install_integer(module)
            return module

        namespace["load"] = load
        self._restores.append(lambda: namespace.__setitem__("load", previous))

    def close(self):
        if self.closed:
            return
        for restore in reversed(self._restores):
            restore()
        self._journal.close()
        self._raw.close()
        self.closed = True

    def summary(self):
        need(self.closed, "mapping journal must be closed before binding")
        return {
            "schema": "heptatorch.explicit-legacy-bias-wire-mapping.v1",
            "mapped_images": sorted(self.mapped_images),
            "frames": self.frames,
            "mapped_frames": self.mapped_frames,
            "mapped_records": self.mapped_records,
            "native_frame_counts": self._images,
            "physical_request_response_journal_sha256": sha(self.path.read_bytes()),
            "physical_request_response_journal_bytes": self.path.stat().st_size,
            "logical_bias_first_opcode": 126,
            "physical_bias_first_opcode": 133,
            "all_other_request_response_bytes_preserved": True,
            "new_signbit_qualification_transferred": False,
        }
