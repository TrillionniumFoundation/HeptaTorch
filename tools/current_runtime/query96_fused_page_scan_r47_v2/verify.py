"""Execute both exact scan regions and their complete read-only HIA callees."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import time

from transform import NAME, transform

ROOT = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("original_vm", ROOT / "SOURCE_MODEL.py")
vm_module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(vm_module)
MASK = (1 << 64) - 1


def pin(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


class Bytes(bytearray):
    def __init__(self, raw):
        super().__init__(raw)
        self.trace = []

    def __getitem__(self, key):
        value = super().__getitem__(key)
        if isinstance(key, int):
            self.trace.append((key, value))
        return value


class VM(vm_module.VM):
    def __init__(self, functions, raw):
        self.functions = functions
        self.memory = Bytes(raw)
        self.cache = {}
        self.steps = 0
        self.calls = {}
        self.reads = 0


def renamed(functions):
    names = {name: "pagecache_" + name for name in functions}
    out = {}
    for name, body in functions.items():
        body = body.replace("fn " + name + "(", "fn " + names[name] + "(", 1)
        body = re.sub(r'"function":"([^"]+)"',
                      lambda m: '"function":"' + names[m[1]] + '"', body)
        out[names[name]] = body
    return out


def cut(body):
    start = body.index("block life_owner_loop(")
    stop = body.index("block life_owner_total(", start)
    region = body[start:stop]
    params = re.match(r"block life_owner_loop\(([^)]*)\)", region)[1]
    # These are the two existing continuation boundaries, not replacements for
    # numerical kernels or lease helpers. Their complete incoming values match.
    return ("fn cut(" + params + ") -> (u64,u64,u64) effects(read,write,trap) entry(life_owner_loop)\n"
            + region
            + "block life_owner_total(loz_s:mutbuf,loz_p:u64,loz_raw:u64,loz_enabled:u64)\n"
            + '  done:u64 = const() {"value":0}\n  ret(loz_raw,loz_enabled,done)\n'
            + "block life_owner_bad(lob_s:mutbuf)\n"
            + '  bad:u64 = const() {"value":9}\n  zero:u64 = const() {"value":0}\n  ret(zero,zero,bad)\nend\n')


def fixture(limit, pooled=False, invalid=False, last_lease=True, ordinary_boundary=False):
    slots = 64
    pool = 139264 + 552 * slots + 144
    pages = max(1, (limit + 255) // 256)
    stride = 256 * 672 + 128
    raw = bytearray(pool + 4096 + pages * stride)
    def word(at, value):
        raw[at:at + 8] = (value & MASK).to_bytes(8, "little")
    word(8, limit)
    word(139264 + 16, slots)
    for page in range(pages):
        physical = pool + 4096 + page * stride
        pointer = ((1 << 63) + physical - pool) if pooled else physical
        word(4096 + page * 8, pointer)
    leases = set(i for i in (1, 2, 17, 254, 255, 256, 257, 258, 511, 512, 513, limit - 1)
                 if 0 < i < limit)
    if not last_lease:
        leases.discard(limit - 1)
    if ordinary_boundary:
        leases = {i for i in leases if i % 256 != 255}
    expected = [0, 0, 0]
    for i in range(1, limit):
        p = pool + 4096 + (i // 256) * stride + (i % 256) * 672
        lease = i in leases
        alive = 1 if lease else (2 if i % 3 == 0 else 0)
        kind = 63325 if lease or i % 5 == 0 else (37 if i % 2 else 38)
        parent = 17 if i % 3 else 18
        enabled = i % 2
        if invalid and i == 257:
            alive, kind, parent, enabled = 1, 63325, 17, 2
        word(p + 304, alive)
        word(p + 40, kind)
        word(p + 48, parent)
        word(p + 72, enabled)
        if alive == 1 and kind == 63325 and parent == 17:
            if enabled > 1:
                expected = [0, 0, 9]
                break
            expected[0] += 1
            expected[1] += enabled
    return bytes(raw), tuple(expected), pool, stride


def execute(closure, body, raw, limit):
    functions = dict(closure)
    functions["cut"] = cut(body)
    functions = renamed(functions)
    vm = VM(functions, raw)
    args = [1, 17, 0, limit, 1, 0, 0]
    if "life_owner_loop_page:u64" in body:
        args.append(0)
    started = time.monotonic()
    try:
        outcome = {"return": vm.call("pagecache_cut", args)}
    except AssertionError as error:
        outcome = {"error": str(error)}
    assert bytes(vm.memory) == raw, "scan must leave the complete memory unchanged"
    return {"outcome": outcome, "calls": vm.calls, "steps": vm.steps,
            "read_count": vm.reads, "trace": vm.memory.trace,
            "elapsed_seconds": time.monotonic() - started}


def subsequence(short, long):
    cursor = iter(long)
    return all(any(x == y for y in cursor) for x in short)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--quick", action="store_true")
    args = parser.parse_args()
    inputs = json.loads((ROOT / "CLOSURE.json").read_text())
    before = inputs["function"]
    after = transform(before)
    assert (ROOT / "PAGE_FUSED_OWNER.hepta").read_text() == after, "published HIA function differs from the exact transform"
    closure = inputs["read_closure"]
    assert not any("buffer.store" in body or "buffer.fill" in body for body in closure.values())
    assert set(re.findall(r'"function":"([^"]+)"', "".join(closure.values()))) <= set(closure)
    records = []
    cases = []
    limits = [0, 1, 2, 3, 17, 255, 256, 257, 258, 511, 512, 513, 2916]
    if args.quick:
        limits = [2, 257]
    for pooled in (False, True):
        for limit in limits:
            raw, expected, pool, stride = fixture(limit, pooled)
            cases.append(("plain" if not pooled else "pooled", limit, raw, expected))
        for limit in ([17, 258] if args.quick else [2, 3, 17, 255, 256, 257, 258, 2916]):
            raw, expected, _, _ = fixture(limit, pooled, last_lease=False, ordinary_boundary=True)
            cases.append(("ordinary_tail_pooled" if pooled else "ordinary_tail_plain", limit, raw, expected))
    raw, expected, _, _ = fixture(258, True, invalid=True)
    cases.append(("invalid_enabled", 258, raw, expected))
    # Truncated payloads and bad directory targets exercise exact trap behavior.
    raw, _, pool, stride = fixture(258, True)
    for delta in (0, 1, 7):
        at = pool + 4096 + stride + 672 + 304 + delta
        cases.append(("truncated_payload_" + str(delta), 258, raw[:at], None))
    for pointer in (MASK, (1 << 63) - 304, (1 << 63) - 40, (1 << 63), 0):
        raw, _, _, _ = fixture(3, True)
        raw = bytearray(raw)
        raw[4096:4104] = pointer.to_bytes(8, "little")
        cases.append(("directory_pointer_" + str(pointer), 3, bytes(raw), None))
    for label, limit, raw, expected in cases:
        baseline = execute(closure, before, raw, limit)
        current = execute(closure, after, raw, limit)
        assert baseline["outcome"] == current["outcome"], (label, limit, baseline["outcome"], current["outcome"])
        if expected is not None:
            assert baseline["outcome"] == {"return": expected}, (label, limit, baseline["outcome"], expected)
        assert subsequence(current["trace"], baseline["trace"]), (label, limit, "retained read order")
        if label in ("plain", "pooled", "ordinary_tail_plain", "ordinary_tail_pooled") and limit >= 2:
            pages = (limit - 1) // 256 + 1
            reader = "pagecache_r43_local_getw_scan3920v1_27"
            assert baseline["calls"][reader] - current["calls"][reader] == limit - 1 - pages
            assert baseline["read_count"] - current["read_count"] == 8 * (limit - 1 - pages)
        row = {"label": label, "limit": limit, "input": pin(raw), "expected": expected}
        for key, result in (("before", baseline), ("after", current)):
            trace = json.dumps(result.pop("trace"), separators=(",", ":")).encode()
            row[key] = dict(result, ordered_trace=pin(trace))
        records.append(row)
        print(label, limit, current["outcome"], flush=True)
    mutations = [
        ("first refill omitted", "bool.or(query96_cache_boundary,query96_cache_first)",
         "bool.and(query96_cache_boundary,query96_cache_first)", 3, False),
        ("page boundary refill omitted", "bool.or(query96_cache_boundary,query96_cache_first)",
         "bool.or(query96_cache_first,query96_cache_first)", 258, False),
        ("wrong page mask", 'query96_cache_mask:u64 = const() {"value":255}',
         'query96_cache_mask:u64 = const() {"value":127}', 258, False),
        ("wrong directory stride", "int.mul.wrap(query96_dptr_v4,query96_dptr_v3)",
         "int.add.wrap(query96_dptr_v4,query96_dptr_v3)", 258, False),
        ("cached word lost after lease", "life_owner_count_x65,life_owner_count_x66,life_owner_count_page)",
         "life_owner_count_x65,life_owner_count_x66,life_owner_count_x61)", 3, False),
        ("wrong row stride", 'query96_dptr_v10:u64 = const() {"value":672}',
         'query96_dptr_v10:u64 = const() {"value":664}', 3, False),
        ("wrong live-field offset", 'life_owner_scan_x47:u64 = const() {"value":304}',
         'life_owner_scan_x47:u64 = const() {"value":296}', 3, False),
        ("invalid lease enabled accepted", "compare.le(life_owner_count_x62,life_owner_count_x63)",
         "compare.le(life_owner_count_x63,life_owner_count_x63)", 258, True),
        ("fast boundary not diverted", "bool.or(query96_fused_lease_or_end,query96_fused_boundary)",
         "bool.or(query96_fused_lease_or_end,query96_fused_lease_or_end)", 258, False, False, True),
        ("fast end guard off by one", "compare.ge(query96_scan_next_index,life_owner_read_l_limit)",
         "compare.gt(query96_scan_next_index,life_owner_read_l_limit)", 17, False, True),
        ("fast active lease not diverted", "bool.or(life_owner_scan_x57,query96_fused_end)",
         "bool.or(query96_fused_end,query96_fused_end)", 3, False),
        ("fast next low index stale", "bit.and(query96_scan_next_index,query96_fused_mask)",
         "bit.and(life_owner_read_l_i,query96_fused_mask)", 258, False),
    ]
    mutation_records = []
    for label, old, new, limit, invalid, *options in mutations:
        assert after.count(old) == 1, label
        mutated = after.replace(old, new, 1)
        raw, expected, _, _ = fixture(limit, True, invalid=invalid,
                                     last_lease=not (options and options[0]),
                                     ordinary_boundary=len(options) > 1 and options[1])
        observation = execute(closure, mutated, raw, limit)
        baseline = execute(closure, before, raw, limit)
        reasons = []
        if observation["outcome"] != baseline["outcome"]:
            reasons.append("value_or_trap")
        if not subsequence(observation["trace"], baseline["trace"]):
            reasons.append("retained_read_order")
        assert reasons, (label, "mutation survived")
        mutation_records.append({"label": label, "source": pin(mutated.encode()),
                                 "input": pin(raw), "expected": expected,
                                 "observed": observation["outcome"], "rejected_by": reasons})
        print("rejected mutation", label, flush=True)
    report = {"schema": "heptatorch.query96-fused-page-scan.component.v2", "status": "PASS",
              "runtime_sha256": inputs["runtime_sha256"], "before": pin(before.encode()),
              "after": pin(after.encode()), "closure": {name: pin(body.encode()) for name, body in closure.items()},
              "closed_loop_callees_read_only": True, "original_vm": pin((ROOT / "SOURCE_MODEL.py").read_bytes()),
              "verifier": pin(Path(__file__).read_bytes()), "transform": pin((ROOT / "transform.py").read_bytes()),
              "page_cache_v1": pin((ROOT / "page_cache_v1.py").read_bytes()),
              "scope": "Exact HIA scan-region continuation, full read closure, values/traps/ordered read subsequence; native build and full original populations are separate.",
              "cases": records, "count": len(records), "mutations": mutation_records}
    args.output.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")


if __name__ == "__main__":
    main()
