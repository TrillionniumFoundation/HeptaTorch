"""Bounded immutable regex match data for two fixed single-threaded parsers.

Only values, order and the four consumed Match operations are covered.
Charged payload is a retention budget, not an RSS claim.
"""
from collections import OrderedDict

TAGS = frozenset((
    "factory.functions:ac4447db267f64cb21a5469fc259089477e075413b696941d96a34bd35c04956",
    "entry.functions:60ff2cee53811b0c9a6d38f0bf8be87ea38da32fb2d7b8d5fc9e4a69f8e8025d",
))

def need(ok, message):
    if not ok:
        raise ValueError("fixed span match cache: " + message)

class MatchView:
    __slots__ = ("_record",)
    def __init__(self, record):
        self._record = record
    def __getitem__(self, index):
        if index == 0:
            return self._record[2]
        if index == 1:
            return self._record[3]
        raise IndexError("no such group")
    def start(self):
        return self._record[0]
    def end(self):
        return self._record[1]

class SpanMatchCache:
    def __init__(self, max_payload=64*1024*1024, max_entries=16, max_records=65536):
        for name, value in (("max_payload",max_payload),("max_entries",max_entries),
                            ("max_records",max_records)):
            need(type(value) is int and value >= 0, "nonnegative exact integer " + name)
        self.max_payload, self.max_entries, self.max_records = max_payload, max_entries, max_records
        self._entries = OrderedDict()
        self._payload = 0
        self._records = 0
        self._counts = {tag:{key:0 for key in
            ("calls","hits","misses","scans","bypass","stored","evictions","incomplete_scans")}
                       for tag in TAGS}

    def _scan(self, tag, scan):
        self._counts[tag]["scans"] += 1
        return scan()

    def _store(self, key, rows, charge):
        tag = key[0]
        while self._entries and (len(self._entries) >= self.max_entries
                or self._payload + charge > self.max_payload
                or self._records + len(rows) > self.max_records):
            old_key, (old_rows, old_charge) = self._entries.popitem(last=False)
            self._payload -= old_charge
            self._records -= len(old_rows)
            self._counts[old_key[0]]["evictions"] += 1
        need(key not in self._entries, "single-threaded non-reentrant fixed scanner")
        self._entries[key] = (tuple(rows), charge)
        self._payload += charge
        self._records += len(rows)
        self._counts[tag]["stored"] += 1

    def _capture(self, key, scan):
        tag, raw = key
        rows = []
        charge = len(raw)
        retain = True
        exhausted = False
        try:
            for match in self._scan(tag, scan):
                first,last,whole,name = match.start(),match.end(),match[0],match[1]
                need(type(first) is int and type(last) is int and 0 <= first <= last <= len(raw)
                     and type(whole) is bytes and type(name) is bytes,
                     "immutable exact fixed-regex span and groups")
                row = (first,last,whole,name)
                if retain:
                    charge += 16 + len(whole) + len(name)
                    if charge > self.max_payload or len(rows) + 1 > self.max_records:
                        retain = False
                        rows.clear()
                    else:
                        rows.append(row)
                yield MatchView(row)
            exhausted = True
            if retain:
                self._store(key, rows, charge)
        finally:
            if not exhausted:
                self._counts[tag]["incomplete_scans"] += 1

    def finditer(self, tag, raw, scan):
        need(type(tag) is str and tag in TAGS, "one fixed parser tag")
        need(callable(scan), "explicit original scanner")
        counts = self._counts[tag]
        counts["calls"] += 1
        if (type(raw) is not bytes or not self.max_entries or not self.max_records
                or len(raw) > self.max_payload):
            counts["bypass"] += 1
            return self._scan(tag, scan)
        key = (tag,raw)
        if key in self._entries:
            counts["hits"] += 1
            rows, _ = self._entries[key]
            self._entries.move_to_end(key)
            return (MatchView(row) for row in rows)
        counts["misses"] += 1
        return self._capture(key, scan)

    def clear(self):
        self._entries.clear()
        self._payload = self._records = 0

    def statistics(self):
        return dict(entries=len(self._entries), charged_payload_bytes=self._payload,
                    retained_records=self._records,
                    limits=dict(payload_bytes=self.max_payload,entries=self.max_entries,records=self.max_records),
                    counts={tag:dict(values) for tag,values in self._counts.items()},
                    payload_is_not_RSS=True, exact_match_object_identity_claimed=False)
