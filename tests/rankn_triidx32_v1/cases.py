"""All original constructor recipes plus bounded actual Int32 coordinate-overflow cases."""
import hashlib
import importlib.util
from pathlib import Path
import struct

ROOT = Path(__file__).resolve().parents[2]
ORIGINAL = ROOT / "tests/rankn_triangle_indices_v1/cases.py"
ORIGINAL_SHA = "d60279b1dc38da4eb93a3f1309f1653987bde6301b2fdd536f07be19d283599c"
assert hashlib.sha256(ORIGINAL.read_bytes()).hexdigest() == ORIGINAL_SHA
spec = importlib.util.spec_from_file_location("int32_entire_original_indices_cases", ORIGINAL)
old = importlib.util.module_from_spec(spec)
spec.loader.exec_module(old)
digest = old.digest
MASK32 = (1 << 32) - 1
MASK64 = (1 << 64) - 1


def cases():
    rows = old.cases()
    assert len(rows) == 1318
    extra = []
    for action in (1, 2):
        for edge in ((1 << 31)-1, 1 << 31, (1 << 31)+1, (1 << 32)-1, 1 << 32, (1 << 32)+1):
            for length in (1, 2, 3):
                r, c, k = (edge+length, 2, -edge) if action == 1 else (2, edge+length, edge)
                extra.append(dict(id=f"i32-wrap-a{action}-edge{edge}-length{length}",
                                  action=action, rows=r, columns=c, diagonal=k))
    result = rows + extra
    assert len(extra) == 36 and len(result) == len({r["id"] for r in result}) == 1354
    assert result[:1318] == old.cases()
    return result


def boundaries():
    rows = old.boundaries()
    assert len(rows) == 50
    return rows


def signed32(value):
    value &= MASK32
    return value - (1 << 32) if value & (1 << 31) else value


def signed64(value):
    value &= MASK64
    return value - (1 << 64) if value & (1 << 63) else value


def lower_count(rows, columns, diagonal):
    start = max(0, -diagonal)
    n = max(0, rows-start)
    if not n or not columns:
        return 0
    first = min(columns, start+diagonal+1)
    increasing = min(n, max(0, columns-first))
    return increasing * (2*first+increasing-1)//2 + (n-increasing)*columns


def expected(row):
    r, c, k, action = (row[n] for n in ("rows", "columns", "diagonal", "action"))
    status = row.get("expected_status", 2 if min(r, c) < 0 else 0)
    if status:
        return dict(status=status)
    pairs = lower_count(r,c,k) if action == 1 else r*c-lower_count(r,c,k-1)
    if pairs > 8388608:
        return dict(status=2)
    assert 0 <= pairs <= 8388608
    rr = signed32(max(0,-k)) if action == 1 else 0
    cc = 0 if action == 1 else signed32(max(0,k))
    coordinates = []
    for _ in range(pairs):
        coordinates.append((rr,cc))
        cc = signed32(cc+1)
        end = cc >= c or action == 1 and cc > signed64(rr+k)
        if end:
            rr = signed32(rr+1)
            cc = 0 if action == 1 else signed32(max(0,signed64(rr+k)))
    flat = [p[0] for p in coordinates] + [p[1] for p in coordinates]
    raw = struct.pack("<" + "i"*len(flat), *flat).hex()
    return dict(status=0,result=dict(dtype=7,shape=[2,pairs],strides=[max(1,pairs),1],
                offset=0,numel=2*pairs,width=4,storage_bytes=8*pairs,
                physical_hex=raw,logical_hex=raw,version=0))


def coverage(rows):
    return dict(cases=len(rows),original_cases=1318,actual_bounded_overflow_cases=36,
                actions=[1,2],dtype_ids=[7],
                invalid_dimensions=sum(min(r["rows"],r["columns"])<0 for r in rows),
                empty_dimensions=sum(min(r["rows"],r["columns"])==0 for r in rows))
