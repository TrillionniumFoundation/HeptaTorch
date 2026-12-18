"""Compare complete canonical JSON bytes with bounded aggregate case decoding."""
from itertools import zip_longest
import exact_json
import stream_report


def chunks(value, pretty=False):
    pending = bytearray()
    for fragment in exact_json.iterencode(value, pretty=pretty):
        offset = 0
        while offset < len(fragment):
            take = min(65536 - len(pending), len(fragment) - offset)
            pending.extend(fragment[offset:offset + take])
            offset += take
            if len(pending) == 65536:
                yield bytes(pending)
                pending.clear()
    if pending:
        yield bytes(pending)


def same(left, right):
    sentinel = object()
    for a, b in zip_longest(chunks(left), chunks(right), fillvalue=sentinel):
        if a != b:
            return False
    return True


def parse_complete(raw):
    value = stream_report.parse_report(raw, exact_json)
    offset = 0
    for part in chunks(value, pretty=True):
        if raw[offset:offset + len(part)] != part:
            raise ValueError("complete original aggregate canonical byte roundtrip")
        offset += len(part)
    if raw[offset:] != b"\n":
        raise ValueError("complete original aggregate final LF and EOF")
    return value
