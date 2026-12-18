"""Bounded immutable findall results for three fixed dense-parser expressions.

Only the fixed single-threaded parser with unchanged regex globals is admitted.
No complete parse_source result, file read, input hash, or gate result is cached.
"""
from collections import OrderedDict
SOURCE = "46cd0f9365409c04cec2d79c4154183febd50e386aa47b72d9db607050d1bb71"
HEADERS = "dense.block_headers:" + SOURCE
TARGETS = "dense.call_targets:" + SOURCE
CENSUS = "dense.block_census:" + SOURCE
TAGS = (HEADERS, TARGETS, CENSUS)

def need(value, message):
    if not value:
        raise ValueError("fixed dense regex cache: " + message)

class FindallCache:
    def __init__(self, max_payload_bytes=64*(1<<20), max_entries=16384, max_records=131072):
        for name, value in (("max_payload_bytes",max_payload_bytes),("max_entries",max_entries),
                            ("max_records",max_records)):
            need(type(value) is int and value >= 0, "nonnegative exact integer " + name)
        self.max_payload_bytes=max_payload_bytes
        self.max_entries=max_entries
        self.max_records=max_records
        self._entries=OrderedDict()
        self._payload_bytes=0
        self._records=0
        self._counts={tag:dict(calls=0,hits=0,misses=0,bypasses=0,scans=0,
                              scan_exceptions=0,evictions=0) for tag in TAGS}

    def _scan(self, tag, scan):
        self._counts[tag]["scans"]+=1
        try:
            return tuple(scan())
        except BaseException:
            self._counts[tag]["scan_exceptions"]+=1
            raise

    def findall(self, tag, raw, scan):
        need(type(tag) is str and tag in TAGS, "one fixed original regex identity")
        need(callable(scan), "fixed scanner callback")
        count=self._counts[tag]
        count["calls"]+=1
        if (type(raw) is not bytes or self.max_entries==0 or self.max_records==0
                or len(raw)>self.max_payload_bytes):
            count["bypasses"]+=1
            return list(self._scan(tag,scan))
        key=(tag,raw)
        if key in self._entries:
            values,charge=self._entries[key]
            self._entries.move_to_end(key)
            count["hits"]+=1
            return list(values)
        count["misses"]+=1
        values=self._scan(tag,scan)
        need(all(type(value) is bytes for value in values), "only immutable original regex byte results")
        charge=len(raw)+sum(map(len,values))
        if charge>self.max_payload_bytes or len(values)>self.max_records:
            count["bypasses"]+=1
            return list(values)
        while self._entries and (len(self._entries)>=self.max_entries
                or self._payload_bytes+charge>self.max_payload_bytes
                or self._records+len(values)>self.max_records):
            (old_tag,_),(old_values,old_charge)=self._entries.popitem(last=False)
            self._payload_bytes-=old_charge
            self._records-=len(old_values)
            self._counts[old_tag]["evictions"]+=1
        self._entries[key]=(values,charge)
        self._payload_bytes+=charge
        self._records+=len(values)
        return list(values)

    def clear(self):
        self._entries.clear()
        self._payload_bytes=0
        self._records=0

    def statistics(self):
        return dict(limits=dict(max_payload_bytes=self.max_payload_bytes,max_entries=self.max_entries,
                                max_records=self.max_records),
                    retained=dict(entries=len(self._entries),payload_bytes=self._payload_bytes,
                                  records=self._records),
                    expressions={tag:dict(value) for tag,value in self._counts.items()},
                    entire_immutable_input_bytes_in_key=True,
                    whole_parse_graph_cached=False,physical_reads_skipped=False,
                    process_RSS_bound_claimed=False)
