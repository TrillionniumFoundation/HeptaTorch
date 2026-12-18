"""Bounded process-local match records for two fixed, single-threaded parsers.

The key contains the complete parser tag and the entire immutable input bytes.
Only the exact generated call sites with their unchanged regex globals may use
this cache. It is not a generic memoizer for arbitrary scanner callbacks.
Values/order are preserved; bytes object identity and resource-failure timing
are outside this normal-domain claim. No filesystem reads or hashes are skipped.
"""
from collections import OrderedDict

JOIN_TAG = "join3470.functions:40e7b532da0be47b7bf9cb9c6f675b6e7e82c3cde37a69a389e02341701539b3"
GUARD_TAG = "guard_relations.funcs:e8c6a97435f1e6734dff346c0256850081eca34c87a9957b22d4baccf5ab73bf"
TAGS = (JOIN_TAG, GUARD_TAG)
DEFAULT_MAX_PAYLOAD_BYTES = 64 * (1 << 20)
DEFAULT_MAX_ENTRIES = 8
DEFAULT_MAX_RECORDS = 32768

def need(value, message):
    if not value:
        raise ValueError("fixed pure parse cache: " + message)

class MatchCache:
    """Payload, entry and record caps bound retained data, not process RSS."""
    def __init__(self, max_payload_bytes=DEFAULT_MAX_PAYLOAD_BYTES,
                 max_entries=DEFAULT_MAX_ENTRIES, max_records=DEFAULT_MAX_RECORDS):
        for name, value in (("max_payload_bytes", max_payload_bytes),
                            ("max_entries", max_entries), ("max_records", max_records)):
            need(type(value) is int and value >= 0, "nonnegative exact integer " + name)
        self.max_payload_bytes = max_payload_bytes
        self.max_entries = max_entries
        self.max_records = max_records
        self._entries = OrderedDict()
        self._payload_bytes = 0
        self._records = 0
        self._counts = {tag: dict(calls=0, hits=0, misses=0, bypasses=0,
                                 scans=0, scan_exceptions=0, evictions=0) for tag in TAGS}

    def _scan(self, tag, scan):
        self._counts[tag]["scans"] += 1
        try:
            return tuple(scan())
        except BaseException:
            self._counts[tag]["scan_exceptions"] += 1
            raise

    def matches(self, tag, raw, scan):
        need(type(tag) is str and tag in TAGS, "one of the two fixed complete parser identities")
        need(callable(scan), "fixed scanner callback")
        count = self._counts[tag]
        count["calls"] += 1
        if (type(raw) is not bytes or self.max_entries == 0 or self.max_records == 0
                or len(raw) > self.max_payload_bytes):
            count["bypasses"] += 1
            return list(self._scan(tag, scan))
        key = (tag, raw)
        if key in self._entries:
            records, charge = self._entries[key]
            self._entries.move_to_end(key)
            count["hits"] += 1
            return list(records)
        count["misses"] += 1
        records = self._scan(tag, scan)
        need(all(type(row) is tuple and len(row) == 2
                 and type(row[0]) is bytes and type(row[1]) is bytes for row in records),
             "fixed scanner returns immutable whole-match/name byte pairs")
        charge = len(raw) + sum(len(body) + len(name) for body, name in records)
        if charge > self.max_payload_bytes or len(records) > self.max_records:
            count["bypasses"] += 1
            return list(records)
        while self._entries and (len(self._entries) >= self.max_entries
                or self._payload_bytes + charge > self.max_payload_bytes
                or self._records + len(records) > self.max_records):
            (old_tag, _), (old_records, old_charge) = self._entries.popitem(last=False)
            self._payload_bytes -= old_charge
            self._records -= len(old_records)
            self._counts[old_tag]["evictions"] += 1
        self._entries[key] = (records, charge)
        self._payload_bytes += charge
        self._records += len(records)
        return list(records)

    def clear(self):
        self._entries.clear()
        self._payload_bytes = 0
        self._records = 0

    def statistics(self):
        return dict(
            schema="heptatorch.noalias3485.pure-match-cache-statistics.v1",
            limits=dict(max_payload_bytes=self.max_payload_bytes,
                        max_entries=self.max_entries, max_records=self.max_records),
            retained=dict(entries=len(self._entries), payload_bytes=self._payload_bytes,
                          records=self._records),
            parsers={tag: dict(value) for tag, value in self._counts.items()},
            entire_input_bytes_in_key=True,
            whole_process_memory_bound_claimed=False,
            physical_reads_skipped=False, filesystem_or_network_cache=False)
