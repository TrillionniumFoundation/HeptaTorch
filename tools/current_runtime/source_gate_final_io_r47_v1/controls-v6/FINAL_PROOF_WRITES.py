"""Bounded overlap of exact final proof fsync/readback with sequential encoding."""
from collections import deque
from concurrent.futures import Future, ThreadPoolExecutor
import threading
import time

class FinalProofWrites:
    def __init__(self, bindings, encode, maximum_pending_bytes=16777216, workers=2):
        if type(bindings) is not dict or not callable(encode):
            raise TypeError("exact module bindings and encoder required")
        if type(maximum_pending_bytes) is not int or maximum_pending_bytes <= 0:
            raise ValueError("positive pending byte bound")
        if workers != 2:
            raise ValueError("exact two I/O workers")
        self.bindings = bindings
        self.encode = encode
        self.original_write = bindings["put"]
        if not callable(self.original_write):
            raise TypeError("original put callable")
        self.maximum_pending_bytes = maximum_pending_bytes
        self.workers = workers
        self.pending = deque()
        self.pending_bytes = 0
        self.maximum_observed_pending_bytes = 0
        self.total_encoded_payload_bytes = 0
        self.queued_writes = 0
        self.synchronous_oversized_writes = 0
        self.paths = set()
        self.active = False
        self.joined = False
        self.restored = False
        self.facade = self.submit

    def __enter__(self):
        if self.active or self.joined or self.bindings["put"] is not self.original_write:
            raise RuntimeError("independent original put binding required")
        self.owner_thread = threading.get_ident()
        self.started = time.monotonic()
        self.pool = ThreadPoolExecutor(max_workers=self.workers,
                                       thread_name_prefix="source-proof-io")
        self.active = True
        self.bindings["put"] = self.facade
        return self

    def _retire(self):
        size, future = self.pending.popleft()
        try:
            return future.result()
        finally:
            self.pending_bytes -= size
            if self.pending_bytes < 0:
                raise RuntimeError("pending byte accounting")

    def submit(self, path, value):
        if not self.active or threading.get_ident() != self.owner_thread:
            raise RuntimeError("only the sequential SOURCE encoder may submit")
        key = str(path)
        if key in self.paths:
            raise ValueError("each proof output is independent")
        self.paths.add(key)
        raw = value if type(value) is bytes else self.encode(value)
        if type(raw) is not bytes:
            raise TypeError("the original encoder must return complete bytes")
        while self.pending and self.pending[0][1].done():
            self._retire()
        self.total_encoded_payload_bytes += len(raw)
        if len(raw) > self.maximum_pending_bytes:
            while self.pending:
                self._retire()
            result = self.original_write(path, raw)
            future = Future()
            future.set_result(result)
            self.synchronous_oversized_writes += 1
            return future
        while self.pending_bytes + len(raw) > self.maximum_pending_bytes:
            self._retire()
        future = self.pool.submit(self.original_write, path, raw)
        self.pending.append((len(raw), future))
        self.pending_bytes += len(raw)
        self.maximum_observed_pending_bytes = max(
            self.maximum_observed_pending_bytes, self.pending_bytes)
        if self.pending_bytes > self.maximum_pending_bytes:
            raise RuntimeError("pending byte limit")
        self.queued_writes += 1
        return future

    def __exit__(self, kind, error, traceback):
        current = self.bindings.get("put")
        self.bindings["put"] = self.original_write
        self.restored = self.bindings["put"] is self.original_write
        self.active = False
        self.pool.shutdown(wait=True)
        self.joined = True
        self.elapsed_seconds = time.monotonic() - self.started
        if current is not self.facade:
            raise RuntimeError("temporary proof writer binding changed")
        if kind is None:
            while self.pending:
                self._retire()
        return False

    def resolve(self, value):
        if not self.joined or not self.restored:
            raise RuntimeError("all proof writes must join before use")
        if isinstance(value, Future):
            return value.result()
        if type(value) is dict:
            return {key: self.resolve(item) for key, item in value.items()}
        if type(value) is list:
            return [self.resolve(item) for item in value]
        if type(value) is tuple:
            return tuple(self.resolve(item) for item in value)
        return value

    def info(self):
        if not self.joined or not self.restored or self.pending_bytes or self.pending:
            raise RuntimeError("complete proof write collection required")
        return {
            "schema": "r47.source.final-proof-io-overlap.v1",
            "workers": self.workers,
            "maximum_pending_payload_bytes": self.maximum_pending_bytes,
            "maximum_observed_pending_payload_bytes": self.maximum_observed_pending_bytes,
            "total_encoded_payload_bytes": self.total_encoded_payload_bytes,
            "queued_writes": self.queued_writes,
            "synchronous_oversized_writes": self.synchronous_oversized_writes,
            "distinct_outputs": len(self.paths),
            "elapsed_seconds": self.elapsed_seconds,
            "original_put_binding_restored": self.restored,
            "all_writes_joined": self.joined,
            "original_write_fsync_full_readback_called_for_every_output": True,
            "encoding_compression_and_roundtrip_remain_sequential": True,
            "new_processes": 0,
            "payload_bound_is_not_process_memory_measurement": True,
            "full_SOURCE_admission": None,
        }
