"""Independent read-only accounting for the pinned 672-byte dtype/history owner.

This is a test observer, not a numerical runtime or arbitrary-machine-code
verifier.  It copies the committed owner of its own child, decodes real records,
and derives ownership counts.  The old 355/428/446 observer is neither imported
nor modified by this module.  Unsupported transition shapes fail explicitly.
"""
from collections import Counter
from pathlib import Path
import hashlib
import json
import os
import re
import struct
import time

SCHEMA = "heptatorch.half-generator-current736-owner.v1"
BASE = 139264
DESCRIPTOR = 672
TAG = 1 << 63
MAX_U64 = (1 << 64) - 1
SOURCE = None  # Required actual source02 binding; no parent/source01 substitution.
IMAGE = None  # Required actual source02 binding; no parent/source01 substitution.
PROFILE = "half-generator-current736-UNBOUND-CURRENT736"
TRANSIENTS = (336, 368, 376, 416, 424, 432, 440, *range(448, 576, 8), 616)
HEADER_TRANSIENTS = (0, 48, 56, 80, 88, 96, 104, 112, 3968, 3976, 3984, 3992, 4000, 4008)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()


def need(condition, rule, **facts):
    if not condition:
        raise AssertionError({"observer_rule": rule, **facts})


def w(node, offset):
    return node[offset // 8]


def token(kind, slot, row):
    return (row[0] << 32) | (kind << 24) | slot


def pin_profile(binary, source):
    native, authored = Path(binary).read_bytes(), Path(source).read_bytes()
    need(sha(native) == IMAGE and sha(authored) == SOURCE, "native-profile-pin")
    return {"name": PROFILE, "source_sha256": SOURCE, "native_sha256": IMAGE,
            "state": "HTSINT02", "backing": "HTOSIN02", "descriptor_bytes": DESCRIPTOR}


def _parent_decode_owner(raw, pointer=0):
    """Decode only bytes copied from the actual committed, relative-offset owner."""
    empty = {"next": 1, "incarnation": 0, "epoch": 0, "keep": 0,
             "slots": 0, "pool": 0, "resize_epoch": 0}
    result = {"schema": SCHEMA, "profile": PROFILE, "source_sha256": SOURCE,
              "native_sha256": IMAGE, "pointer": pointer, "length": len(raw),
              "header": empty, "nodes": {}, "tables": {}, "edges": {},
              "pages": [], "free_extents": [], "hold_regions": {},
              "optimizer_blobs": {}, "generator_states": {}, "saved_layouts": {}, "binary_saved_roots": {},
              "full_sha256": sha(raw)}
    if not raw:
        need(pointer == 0, "empty-owner-pointer")
        return result
    need(len(raw) >= BASE + 128, "owner-too-small")
    q = lambda at: struct.unpack_from("<Q", raw, at)[0]
    need(raw[64:72] == b"HTSINT02" and raw[BASE:BASE + 8] == b"HTOSIN02", "owner-tags")
    for field in HEADER_TRANSIENTS:
        need(q(field) == 0, "committed-header-transient", field=field)
    need(q(BASE + 8) == 2 and q(BASE + 48) == 1, "backing-schema")
    slots, pool = q(BASE + 16), q(BASE + 24)
    need(0 < slots <= 65536 and slots & (slots - 1) == 0, "slot-capacity")
    need(0 < pool <= 1 << 30 and pool & (pool - 1) == 0, "pool-capacity")
    start = BASE + 144 + 552 * slots
    need(len(raw) == start + pool, "owner-size-formula")
    need(1 <= q(8) <= 65536 and q(40) < q(8), "node-high-water")
    result["header"] = {"next": q(8), "incarnation": q(120), "epoch": q(32),
                        "keep": q(40), "slots": slots, "pool": pool,
                        "resize_epoch": q(BASE + 40)}
    tables = result["tables"]
    for kind in range(1, 9):
        tables[str(kind)] = [list(struct.unpack_from("<8Q", raw,
            BASE + 128 + ((kind - 1) * slots + i) * 64)) for i in range(slots)]

    def row(kind, handle):
        need(handle >> 24 & 255 == kind and 0 < (handle & 0xffffff) <= slots
             and 0 < handle >> 32 <= 0xffffffff, "decode-typed-record")
        value = tables[str(kind)][(handle & 0xffffff) - 1]
        need(value[1] == 1 and value[0] == handle >> 32, "decode-stale-record")
        return value

    def region(address, size):
        need(address & TAG and 0 <= size <= pool, "decode-relative-address")
        offset = address & (TAG - 1)
        need(offset <= pool and size <= pool - offset, "decode-relative-bound")
        return raw[start + offset:start + offset + size]

    def hold(handle):
        hr = row(6, handle)
        sr = row(2, hr[2])
        need(hr[3] == 1 and sr[5] > 0 and sr[7] == 0, "decode-private-hold")
        return region(TAG + sr[2], sr[3])

    for page in range(256):
        address, handle = q(4096 + page * 8), q(6144 + page * 8)
        if not address:
            need(handle == 0, "page-hold-without-address")
            need((page << 8) >= q(8) or page == 0 and q(8) == 1, "missing-descriptor-page")
            continue
        hr = row(6, handle)
        sr = row(2, hr[2])
        need(hr[3] == 1 and sr[3] == DESCRIPTOR * 256 and address == TAG + sr[2],
             "descriptor-page-extent")
        page_raw = region(address, DESCRIPTOR * 256)
        result["pages"].append({"page": page, "address": address, "hold": handle})
        for index in range(page << 8, (page + 1) << 8):
            if 0 < index < q(8):
                result["nodes"][str(index)] = list(struct.unpack_from("<84Q", page_raw,
                    (index & 255) * DESCRIPTOR))
    for key, node in result["nodes"].items():
        if w(node, 304) == 0:
            continue
        op = w(node, 40)
        if op == 0:
            edges = []
        elif op in (37, 38):
            address = w(node, 184)
            count, = struct.unpack("<Q", region(address, 8))
            need(count <= 16777216 and count * 16 + 8 <= pool, "parent-list-bound")
            edges = [list(v) for v in struct.iter_unpack("<QQ", region(address + 8, count * 16))]
        else:
            edges = [[w(node, 48), w(node, 72)], [w(node, 56), w(node, 80)]]
        result["edges"][key] = edges
        if w(node, 584) > 65535:
            original_tensor_pairs = hold(w(node, 584))
            need(len(original_tensor_pairs) == 32, "decode-binary-Saved-Hold-size")
            result["binary_saved_roots"][key] = list(struct.unpack('<4Q', original_tensor_pairs))
    count = q(BASE + 32)
    need(count <= slots + 1, "free-extent-count")
    result["free_extents"] = [list(struct.unpack_from("<QQ", raw,
        BASE + 128 + slots * 512 + i * 16)) for i in range(count)]
    for i, hr in enumerate(tables["6"], 1):
        if hr[1] and hr[3]:
            value = hold(token(6, i, hr))
            result["hold_regions"][str(token(6, i, hr))] = {
                "storage": hr[2], "bytes": len(value), "sha256": sha(value)}
    for i, sr in enumerate(tables["5"], 1):
        if sr[1] and sr[7]:
            value = hold(sr[7])
            need(len(value) == 128, "saved-layout-size")
            result["saved_layouts"][str(token(5, i, sr))] = list(struct.unpack("<16Q", value))
    for i, gr in enumerate(tables["7"], 1):
        if gr[1]:
            result["generator_states"][str(token(7, i, gr))] = hold(gr[2]).hex()
    for i, op in enumerate(tables["8"], 1):
        if op[1]:
            value = hold(op[2])
            need(len(value) % 8 == 0, "optimizer-blob-alignment")
            result["optimizer_blobs"][str(token(8, i, op))] = list(struct.unpack("<" +
                "Q" * (len(value) // 8), value))
    return result


class OwnerReader:
    """Read-only observation at the frozen wrapper's next 16-byte frame read."""
    def __init__(self, process):
        self.process, self.control = process, None

    def settled_control(self):
        deadline = time.monotonic() + 10
        while True:
            need(self.process.poll() is None, "native-exited-before-observation")
            fields = Path(f"/proc/{self.process.pid}/syscall").read_text().split()
            if fields and fields[0] not in ("running", "-1"):
                values = [int(v, 0) for v in fields]
                if values[0] == 0 and values[1] == 0 and values[3] == 16:
                    control = values[2]
                    if self.control is None:
                        self.control = control
                    need(control == self.control, "wrapper-control-moved")
                    return control
            need(time.monotonic() < deadline, "native-not-at-frame-read")
            time.sleep(.001)

    def snapshot(self):
        control = self.settled_control()
        with open(f"/proc/{self.process.pid}/mem", "rb", buffering=0) as stream:
            def read(at, size):
                need(at >= 0 and size >= 0, "negative-read-range")
                value = os.pread(stream.fileno(), size, at)
                need(len(value) == size, "short-owner-read")
                return value
            area = read(control, 200)
            pointer, length = struct.unpack_from("<QQ", area, 32)
            need(struct.unpack_from("<Q", area, 192)[0] == 1, "wrapper-no-live-owner")
            need(area[128:144] == bytes(16) and area[160:192] == bytes(32), "wrapper-live-call-slots")
            need(bool(pointer) == bool(length), "owner-pointer-pair")
            # Explicit observer resource boundary; never pretend a skipped owner
            # was verified. Production itself has a different, larger pool bound.
            need(length <= 128 << 20, "observer-owner-byte-budget", length=length)
            raw = b"".join(read(pointer + at, min(65536, length - at))
                           for at in range(0, length, 65536))
        self.settled_control()
        snapshot = decode_owner(raw, pointer)
        verify_snapshot(snapshot)
        return snapshot


def _parent_verify_snapshot(snapshot):
    """Pure invariant checker; negative controls use isolated copied JSON only."""
    need(snapshot["schema"] == SCHEMA and snapshot["profile"] == PROFILE
         and snapshot["source_sha256"] == SOURCE and snapshot["native_sha256"] == IMAGE, "snapshot-profile")
    h, tables, nodes = snapshot["header"], snapshot["tables"], snapshot["nodes"]
    if not snapshot["length"]:
        need(h == {"next": 1, "incarnation": 0, "epoch": 0, "keep": 0,
                   "slots": 0, "pool": 0, "resize_epoch": 0}
             and snapshot["pointer"] == 0 and all(not snapshot[k] for k in
                ("nodes", "tables", "edges", "pages", "free_extents", "hold_regions",
                 "optimizer_blobs", "generator_states", "saved_layouts", "binary_saved_roots")), "empty-owner")
        return {"live_nodes": 0, "public_nodes": [], "unrooted_strong_cycles": [], "stats": [0] * 12}
    slots, pool = h["slots"], h["pool"]
    need(0 < slots <= 65536 and slots & (slots - 1) == 0 and 0 < pool <= 1 << 30
         and pool & (pool - 1) == 0, "snapshot-capacity")
    need(snapshot["length"] == BASE + 144 + 552 * slots + pool, "snapshot-size-formula")
    need(1 <= h["next"] <= 65536 and h["keep"] < h["next"] and 0 <= h["incarnation"] <= MAX_U64,
         "snapshot-high-water")
    need(set(nodes) == {str(i) for i in range(1, h["next"])}, "node-index-coverage")
    need(set(tables) == {str(k) for k in range(1, 9)}, "record-kind-coverage")
    for kind in range(1, 9):
        need(len(tables[str(kind)]) == slots, "record-slot-coverage")
        for i, row in enumerate(tables[str(kind)], 1):
            need(len(row) == 8 and all(type(v) is int and 0 <= v <= MAX_U64 for v in row)
                 and row[0] <= 0xffffffff and row[1] in (0, 1), "record-header", kind=kind, slot=i)
            need((row[0] > 0 if row[1] else not any(row[2:])), "record-payload", kind=kind, slot=i)

    def lookup(kind, identity):
        need(type(identity) is int and 0 < identity <= MAX_U64 and identity >> 24 & 255 == kind
             and 0 < (identity & 0xffffff) <= slots and identity >> 32 > 0, "typed-record", kind=kind)
        row = tables[str(kind)][(identity & 0xffffff) - 1]
        need(row[0] == identity >> 32 and row[1] == 1, "stale-record", kind=kind, token=identity)
        return row

    def live_rows(kind):
        return [(token(kind, i, row), row) for i, row in enumerate(tables[str(kind)], 1) if row[1]]

    private_holds = {hid: row for hid, row in live_rows(6) if row[3] == 1}
    need(set(snapshot["hold_regions"]) == {str(hid) for hid in private_holds}, "private-hold-coverage")
    hold_roles = Counter()

    def private_hold(hid, role, size=None):
        hr = lookup(6, hid)
        sr = lookup(2, hr[2])
        need(hr[3] == 1 and hr[4] == 0 and sr[5] > 0 and sr[7] == 0, "private-hold-role", role=role)
        region = snapshot["hold_regions"].get(str(hid))
        need(region is not None and region["storage"] == hr[2] and region["bytes"] == sr[3],
             "private-hold-region", role=role)
        if size is not None:
            need(sr[3] == size, "private-hold-size", role=role, expected=size, observed=sr[3])
        hold_roles[hid] += 1
        return sr

    pages = {}
    for page in snapshot["pages"]:
        i = page["page"]
        need(0 <= i < 256 and i not in pages, "descriptor-page-index")
        sp = private_hold(page["hold"], "descriptor-page", DESCRIPTOR * 256)
        need(page["address"] == TAG + sp[2], "descriptor-page-pointer")
        pages[i] = page
    need(all((i >> 8) in pages for i in range(1, h["next"])), "descriptor-page-coverage")

    live, public, incs = {}, set(), set()
    storage_dtypes = {}
    for key, node in nodes.items():
        i = int(key)
        need(len(node) == 84 and all(type(v) is int and 0 <= v <= MAX_U64 for v in node), "descriptor-width")
        for field in TRANSIENTS:
            need(w(node, field) == 0, "descriptor-transient", node=i, field=field)
        need(all(w(node, f) in (0, 1) for f in (32, 200, 240, 304, 360, 408)), "descriptor-flags", node=i)
        if not w(node, 304):
            need(not any(w(node, f) for f in (200, 208, 240, 88, 312, 384, 392, 400,
                                             584, 592, 600, 608, 624, 632, 640, 648, 656, 664)), "dead-node-roots", node=i)
            continue
        live[i] = node
        incarnation = w(node, 320)
        need(0 < incarnation <= h["incarnation"] and incarnation not in incs, "node-incarnation", node=i)
        incs.add(incarnation)
        need(w(node, 24) == w(node, 248) == 0, "obsolete-gradient-buffer", node=i)
        dtype = w(node, 576)
        need(dtype in (0, 1, 2, 3, 4, 5, 6), "dtype-code", node=i)
        need(dtype == 0 or w(node, 32) == w(node, 384) == w(node, 360) == 0, "nonfloat-gradient-role", node=i)
        if dtype == 3:
            # Private dtype3 remains the original wrapped binary64 scalar.
            # Its disabled graph metadata may outlive its real Tensor row.
            need(w(node,0) == 0 and w(node,8) == 1
                 and not any(w(node,f) for f in (32,40,88,312,360,384,392,400,408,
                                                584,592,608,624,632,640,648,656,664)),
                 "wrapped-Scalar64-role", node=i)
        rank = w(node, 0)
        need(rank <= 4 and not any(node[12 + rank:16]), "tensor-rank-shape", node=i)
        numel = 1
        for dim in node[12:12 + rank]:
            numel *= dim
        need(numel == w(node, 8) and numel <= 16777216, "tensor-numel", node=i)
        need(w(node, 632) <= h["incarnation"], "history-order-future", node=i)
        if w(node, 200):
            public.add(i)
            need(w(node, 240) == 1, "public-without-T-row", node=i)
        if w(node, 240):
            tr = lookup(1, w(node, 192))
            need(tr[6] == i and tr[7] in (0, 1), "T-row-node-mapping", node=i)
            need(tr[2:5] == [w(node, 216), w(node, 224), w(node, 232)], "T-row-storage-version", node=i)
            sp = lookup(2, tr[2]); lookup(3, tr[3])
            storage_dtypes.setdefault(tr[2], set()).add(dtype)
            need(sp[5] > 0 and sp[7] == 0 and w(node, 16) == TAG + sp[2] + tr[4],
                 "Tensor-storage-address", node=i)
            remaining = sp[3] - tr[4] if tr[4] <= sp[3] else 0
            need(tr[5] == remaining, "Tensor-storage-remainder", node=i)
            if dtype == 3:
                need(sp[3] == 8 and sp[4] == 16 and tr[4] == 0 and tr[5] == 8,
                     "wrapped-Scalar64-extent", node=i)
                need(lookup(3,tr[3])[2] == 0, "wrapped-Scalar64-Version", node=i)
            if numel:
                width = (4, 1, 8, 8, 8, 2, 2)[dtype]
                last = tr[4] + sum((node[12 + d] - 1) * node[16 + d] for d in range(rank)) * width
                need(last <= sp[3] and width <= sp[3] - last, "Tensor-layout-storage-bound", node=i)
            if dtype != 0:
                need(tr[7] == 0, "nonfloat-retained-hook", node=i)
        else:
            need(w(node, 200) == w(node, 312) == w(node, 384) == w(node, 392) == w(node, 400) == 0,
                 "rowless-T-role", node=i)
        for field in (256, 264, 272):
            if w(node, field):
                private_hold(w(node, field), f"node{i}:{field}")

    def tensor(index, incarnation, rule):
        need(index in live and w(live[index], 240) == 1 and w(live[index], 320) == incarnation,
             rule, node=index, incarnation=incarnation)
        return live[index]

    graph_refs, leaf_refs, grad_refs, owned_refs, opt_refs = (Counter() for _ in range(5))
    strong_arcs = {i: [] for i in live}
    accumulator_arcs, weak_hooks, masks, integer_views, binary_saved_edges = [], [], [], [], []
    view_infos, disabled_copy_edges = [], []
    need(set(snapshot["binary_saved_roots"]) == {str(i) for i,n in live.items() if w(n,584)>65535},
         "binary-Saved-pair-coverage")
    need(set(snapshot["edges"]) == {str(i) for i in live}, "edge-node-coverage")
    for i, node in live.items():
        pairs = snapshot["edges"][str(i)]
        op = w(node, 40)
        need((not pairs if op == 0 else len(pairs) == 2 if op not in (37, 38) else len(pairs) <= 16777216),
             "edge-arity", node=i)
        if op == 43:
            need(w(node,576) == 0 and w(node,32) == 1
                 and not any(w(node,f) for f in (280,288,296,584,592)),
                 "ToCopy-no-Saved-Tensor", node=i)
            need(len(pairs) == 2 and pairs[0][0] != 0 and pairs[0][1] in (0,1)
                 and pairs[1] == [0,0], "ToCopy-real-parent-edge", node=i)
            if pairs[0][1] == 0:
                disabled_copy_edges.append([i, pairs[0][0]])
        if op == 44:
            need(w(node,576) == 0 and w(node,32) == 1
                 and not any(w(node,f) for f in (280,288,296,584,592)),
                 "AsStrided-no-Saved-Tensor", node=i)
            need(pairs[0][0] != 0 and pairs[1] == [0,0],
                 "AsStrided-real-base-edge", node=i)
        for parent, enabled in pairs:
            need(enabled in (0, 1) and 0 <= parent < h["next"], "graph-edge-index", node=i)
            if parent:
                need(parent in live, "graph-edge-dead", node=i, parent=parent)
                if enabled:
                    before = w(live[parent], 632) or w(live[parent], 320)
                    after = w(node, 632) or w(node, 320)
                    need(before < after, "enabled-history-order", node=i, parent=parent)
                graph_refs[parent] += 1
                if enabled and w(live[parent], 40) == 0:
                    leaf_refs[parent] += 1
                strong_arcs[i].append(parent)
            else:
                need(enabled == 0, "enabled-null-edge", node=i)
        g = w(node, 384)
        if g:
            gn = tensor(g, w(node, 392), "gradient-incarnation")
            need(w(node, 360) == 1 and w(gn, 576) == w(node, 576) == 0 and w(gn, 0) == w(node, 0)
                 and w(gn, 8) == w(node, 8) and gn[12:12 + w(node, 0)] == node[12:12 + w(node, 0)],
                 "gradient-shape-dtype", node=i)
            # Public, aliased and nonleaf user-assigned G are real supported roles.
            # Do not apply the old fixed35-only private/op0 restriction here.
            grad_refs[g] += 1; strong_arcs[i].append(g)
        else:
            need(w(node, 392) == w(node, 360) == 0, "empty-gradient-binding", node=i)
        marker = w(node, 664)
        if marker:
            need(marker in (1, 3), "ViewInfo-marker-bits", node=i)
            need(w(node, 240) == 1 and w(node, 408) == 1, "ViewInfo-live-Tensor-role", node=i)
            need(w(node, 576) == 0 or marker == 1, "ViewInfo-nonfloat-own-requires", node=i)
            base = w(node, 640)
            bn = tensor(base, w(node, 648), "typed-base-incarnation")
            need(w(bn, 664) == w(bn, 408) == 0 and w(bn, 576) == w(node, 576),
                 "typed-ultimate-base-role", node=i, base=base)
            need(w(node, 216) == w(bn, 216) and w(node, 224) == w(bn, 224),
                 "typed-view-storage-version", node=i, base=base)
            need(w(bn, 320) < w(node, 320), "typed-base-order", node=i, base=base)
            version_row = lookup(3, w(node, 224))
            need(w(node, 656) <= version_row[2], "ViewInfo-attr-version-future", node=i)
            requires = int(bool(marker & 2 or op != 0 or w(bn, 32)))
            need(w(node, 32) == requires, "ViewInfo-effective-requires", node=i)
            owned_refs[base] += 1; strong_arcs[i].append(base)
            integer_views.append([i, base])
            view_infos.append({'node': i, 'base': base, 'base_incarnation': w(node, 648),
                'attr_version': w(node, 656), 'shared_version': version_row[2],
                'own_requires': int(bool(marker & 2)), 'effective_requires': requires})
        else:
            need(w(node, 640) == w(node, 648) == w(node, 656) == 0,
                 "ViewInfo-absent-fields", node=i)
            need(not (w(node, 576) == 2 and w(node, 240) == 1 and w(node, 408) == 1),
                 "typed-view-missing-base", node=i)
        mask = w(node, 584)
        if op == 0 and w(node,408) == 1 and w(node,240) == 0:
            need(mask == 0 and w(node,592) == 0, "typed-rowless-view-base-retained", node=i)
        if mask > 65535:
            region = private_hold(mask, f"binary-Saved:{i}", 32)
            need(w(node, 592) == TAG + region[2], "binary-Saved-relative-address", node=i)
            need(w(node, 576) == 0 and w(node, 32) == 1 and op in (3,4)
                 and w(node, 328) == 0, "binary-Saved-owner-role", node=i)
            values = snapshot["binary_saved_roots"][str(i)]
            need(len(values) == 4 and all(type(x) is int and 0 <= x <= MAX_U64 for x in values),
                 "binary-Saved-pair-width", node=i)
            need(sha(struct.pack('<4Q',*values)) == snapshot["hold_regions"][str(mask)]["sha256"],
                 "binary-Saved-Hold-content", node=i)
            populated = 0
            for slot in range(2):
                target, incarnation = values[2*slot:2*slot+2]
                saved = w(node,280+8*slot)
                needed = w(node,80) if slot == 0 else (w(node,72)|w(node,80) if op==4 else w(node,72))
                need(bool(target) == bool(saved) == bool(needed), "binary-Saved-slot-presence", node=i, slot=slot)
                if target:
                    tn = tensor(target,incarnation,"binary-Saved-original-Tensor-incarnation")
                    need(incarnation < w(node,320), "binary-Saved-original-order", node=i, slot=slot)
                    sr = lookup(5,saved)
                    need(sr[2] == w(tn,216) and sr[3] == w(tn,224)
                         and sr[5] == w(tn,232) and sr[7] == 0,
                         "binary-Saved-original-S-V-offset", node=i, slot=slot)
                    if w(tn,576) == 3:
                        need(op == 3 and slot == 1 and pairs[1][1] == 0,
                             "wrapped-Scalar64-Saved-other", node=i, slot=slot)
                    owned_refs[target] += 1; strong_arcs[i].append(target)
                    binary_saved_edges.append([i,slot,target,incarnation,saved,mask])
                    populated += 1
                else:
                    need(incarnation == 0, "binary-Saved-absent-incarnation", node=i, slot=slot)
            need(populated > 0,"binary-Saved-empty-Hold",node=i)
        elif mask:
            mn = tensor(mask, w(node, 592), "Saved-mask-incarnation")
            need(op == 42 and w(node, 288) != 0, "Saved-mask-owner-role", node=i)
            sr = lookup(5, w(node, 288))
            need(sr[2] == w(mn, 216) and sr[3] == w(mn, 224), "Saved-mask-storage-version", node=i)
            need(w(mn, 8) == w(node, 8) and w(mn, 0) == w(node, 0)
                 and mn[12:12 + w(node, 0)] == node[12:12 + w(node, 0)], "Saved-mask-shape", node=i)
            need(w(mn, 576) == (1 if w(node, 8) else 0), "Saved-mask-dtype", node=i)
            owned_refs[mask] += 1; strong_arcs[i].append(mask); masks.append([i, mask])
        else:
            need(w(node, 592) == 0, "empty-Saved-mask-incarnation", node=i)
        role, target_inc = w(node, 608), w(node, 624)
        if w(node, 240):
            need(role >> 16 <= 2 and role & 65536 == 0, "Tensor-history-role-bits", node=i)
            cached = role & 65535
            if cached:
                need(cached in live and w(live[cached], 240) == 0 and w(live[cached], 320) == target_inc
                     and w(live[cached], 608) == i and w(live[cached], 624) == w(node, 320),
                     "cached-Accumulator-backlink", node=i)
            else:
                need(target_inc == 0, "empty-cached-Accumulator-incarnation", node=i)
        elif role >= 65536:
            need(role >> 16 == 1 and role & 65535 and op != 0 and 0 < target_inc <= h["incarnation"],
                 "weak-retained-hook-role", node=i)
            weak_hooks.append([i, role & 65535, target_inc])
            # The target may already be dead/reused. This is a weak-self hook,
            # not an additional owner or a requirement to keep Tensor storage.
        elif role:
            tensor(role, target_inc, "captured-Accumulator-target")
            need(op == 0 and w(node, 200) == w(node, 240) == 0 and w(node, 632) != 0,
                 "captured-Accumulator-role", node=i)
            owned_refs[role] += 1; strong_arcs[i].append(role); accumulator_arcs.append([i, role])
        else:
            need(target_inc == 0, "empty-history-target-incarnation", node=i)

    need(set(snapshot["optimizer_blobs"]) == {str(t) for t, _ in live_rows(8)}, "Optimizer-blob-coverage")
    opt_state_nodes = set()
    for oid, row in live_rows(8):
        algorithm, groups, count = row[7], row[3], row[4]
        need(algorithm in (0, 1, 2) and 0 < groups <= 1024 and count <= 4096,
             "Optimizer-header", optimizer=oid)
        head, gs, es = (64, 64, 48) if algorithm == 0 else (96, 80, 80)
        private_hold(row[2], "Optimizer-blob", head + groups * gs + count * es)
        data = snapshot["optimizer_blobs"][str(oid)]
        need(all(type(v) is int and 0 <= v <= MAX_U64 for v in data)
             and len(data) * 8 == head + groups * gs + count * es and data[:2] == [groups, count],
             "Optimizer-blob-shape", optimizer=oid)
        need(sha(struct.pack("<" + "Q" * len(data), *data))
             == snapshot["hold_regions"][str(row[2])]["sha256"], "Optimizer-region-hash", optimizer=oid)
        if algorithm:
            need(data[2:4] == [algorithm, 0], "Adam-blob-kind", optimizer=oid)
        def entry(index):
            base = (head + groups * gs + index * es) // 8
            return data[base:base + es // 8]
        first, duplicates, unique = 0, 0, set()
        for group in range(groups):
            at = (head + group * gs) // 8
            fields = data[at:at + gs // 8]
            start, amount = fields[-2:]
            need(start == first and amount <= count - first, "Optimizer-group-range", optimizer=oid)
            for index in range(first, first + amount):
                ep = entry(index)
                pn = tensor(ep[0], ep[1], "Optimizer-live-identity")
                need(w(pn, 576) == 0, "Optimizer-parameter-dtype", optimizer=oid)
                # Leaf qualification is required when adding a parameter, not
                # forever after a legal same-Tensor history transformation.
                opt_refs[ep[0]] += 1
                key = ep[2]
                need(first <= key <= index, "Optimizer-key-range", optimizer=oid)
                kp = entry(key)
                need(kp[:3] == [ep[0], ep[1], key], "Optimizer-key-identity", optimizer=oid)
                if key != index:
                    need(not any(ep[3:]), "Optimizer-duplicate-state", optimizer=oid)
                    duplicates += 1
                    continue
                identity_pair = (ep[0], ep[1])
                need(identity_pair not in unique, "Optimizer-duplicate-key", optimizer=oid)
                unique.add(identity_pair)
                present = ep[3]
                if algorithm == 0:
                    need(present in (0, 1), "SGD-state-mask", optimizer=oid)
                    states = [(ep[4], ep[5])] if present else []
                else:
                    need(present in (0, 14), "Adam-state-mask", optimizer=oid)
                    states = [(ep[4 + j * 2], ep[5 + j * 2]) for j in range(3)] if present else []
                if not present:
                    need(not any(ep[4:]), "uninitialized-Optimizer-state", optimizer=oid)
                else:
                    opt_refs[ep[0]] += 1  # actual state-dict key owns its parameter
                need(len({n for n, _ in states}) == len(states), "Optimizer-state-distinct", optimizer=oid)
                for ordinal, (state, incarnation) in enumerate(states):
                    sn = tensor(state, incarnation, "Optimizer-state-identity")
                    need(state != ep[0] and w(sn, 40) == 0 and w(sn, 576) == 0,
                         "Optimizer-state-role", optimizer=oid)
                    if algorithm and ordinal == 0:
                        need(w(sn, 0) == 0 and w(sn, 8) == 1, "Adam-step-shape", optimizer=oid)
                    else:
                        need(w(sn, 0) == w(pn, 0) and sn[12:12 + w(pn, 0)] == pn[12:12 + w(pn, 0)],
                             "Optimizer-state-shape", optimizer=oid)
                    opt_refs[state] += 1; opt_state_nodes.add(state)
            first += amount
        need(first == count and row[6] == duplicates and row[5] == count - duplicates,
             "Optimizer-occurrence-count", optimizer=oid)

    for i, node in live.items():
        need(w(node, 600) == owned_refs[i], "private-strong-Tensor-count", node=i,
             expected=owned_refs[i], observed=w(node, 600))
        need(w(node, 312) == opt_refs[i], "Optimizer-private-reference-count", node=i,
             expected=opt_refs[i], observed=w(node, 312))
        need(w(node, 400) == grad_refs[i], "gradient-reference-count", node=i)
        need(w(node, 88) == leaf_refs[i], "Accumulator-reference-count", node=i)
        expected = graph_refs[i] + opt_refs[i] + grad_refs[i] + owned_refs[i]
        need(w(node, 208) == expected, "node-reference-count", node=i, expected=expected, observed=w(node, 208))
    for tid, row in live_rows(1):
        need(row[6] in live and w(live[row[6]], 240) == 1 and w(live[row[6]], 192) == tid,
             "unmapped-T-row", token=tid)

    # A legitimate captured Accumulator can keep its Tensor in a real strong
    # cycle after public references disappear. Diagnose that exact SCC rather
    # than weakening reachability for every anonymous node.
    roots = public | set(opt_refs)
    reachable = _reach(roots, strong_arcs)
    components = _scc(strong_arcs)
    cycles = []
    for component in components:
        cyclic = len(component) > 1 or any(i in strong_arcs[i] for i in component)
        if cyclic:
            need(any(a in component and b in component for a, b in accumulator_arcs),
                 "unexplained-ownership-cycle", nodes=sorted(component))
            if not component & reachable:
                cycles.append(sorted(component))
    accounted = _reach(reachable | {n for c in cycles for n in c}, strong_arcs)
    need(accounted == set(live), "unrooted-acyclic-node", nodes=sorted(set(live) - accounted))

    strong, weak, version = Counter(), Counter(), Counter()
    for kind in (1, 4, 5, 6):
        for rid, row in live_rows(kind):
            lookup(2, row[2])
            (weak if kind == 4 else strong)[row[2]] += 1
            if kind in (1, 5):
                lookup(3, row[3]); version[row[3]] += 1
            if kind == 4:
                need(row[3] in (0, 1, 2, 3, 4, 5, 6) and not any(row[4:]), "Weak-dtype-fields", token=rid)
                if row[3] == 3:
                    need(lookup(2,row[2])[3] == 8, "wrapped-Scalar64-Weak-extent", token=rid)
            if kind == 6:
                need(row[3] in (0, 1) and row[4] in (0, 1, 2, 3, 4, 5, 6) and not any(row[5:])
                     and (row[3] == 0 or row[4] == 0), "Hold-dtype-fields", token=rid)
                if row[4] == 3:
                    need(row[3] == 0 and lookup(2,row[2])[3] == 8,
                         "wrapped-Scalar64-Hold-extent", token=rid)
    need(set(snapshot["saved_layouts"]) == {str(t) for t, row in live_rows(5) if row[7]}, "Saved-layout-coverage")
    for sid, row in live_rows(5):
        if row[7]:
            private_hold(row[7], "Saved-layout", 128)
            layout = snapshot["saved_layouts"][str(sid)]
            need(len(layout) == 16 and all(type(v) is int and 0 <= v <= MAX_U64 for v in layout)
                 and layout[0] <= 4 and layout[2] in (0, 1, 2)
                 and layout[3] == 0 and not any(layout[12:]), "Saved-layout-fields", token=sid)
            need(sha(struct.pack("<16Q", *layout))
                 == snapshot["hold_regions"][str(row[7])]["sha256"], "Saved-layout-region-hash", token=sid)
            storage_dtypes.setdefault(row[2], set()).add(layout[2])
            count = 1
            for dimension in layout[4:4 + layout[0]]:
                count *= dimension
            need(count == layout[1], "Saved-layout-numel", token=sid)
            if layout[2] == 2:
                sr = lookup(2, row[2])
                need(not any(layout[4 + layout[0]:8]), "I64-Saved-unused-dimensions", token=sid)
                if count:
                    last = row[5] + 8 * sum((layout[4 + d] - 1) * layout[8 + d]
                                           for d in range(layout[0]))
                    need(last <= sr[3] and 8 <= sr[3] - last,
                         "I64-Saved-layout-bound", token=sid)
                # A legitimate empty Saved may retain an out-of-range empty
                # byte offset; it grants no payload access, exactly as HIA.
                need(row[6] == (sr[3] - row[5] if row[5] <= sr[3] else 0),
                     "I64-Saved-remaining-bytes", token=sid)
    for sid, codes in storage_dtypes.items():
        need(len(codes) == 1, "Storage-alias-dtype", token=sid)
    for wid, row in live_rows(4):
        if row[2] in storage_dtypes:
            need(storage_dtypes[row[2]] == {row[3]}, "Weak-Storage-dtype", token=wid)
    for hid, row in live_rows(6):
        if row[3] == 0 and row[2] in storage_dtypes:
            need(storage_dtypes[row[2]] == {row[4]}, "Hold-Storage-dtype", token=hid)
    need(set(snapshot["generator_states"]) == {str(t) for t, _ in live_rows(7)}, "Generator-state-coverage")
    for gid, row in live_rows(7):
        need(not any(row[3:]), "Generator-record-fields", token=gid)
        private_hold(row[2], "Generator-state", 5056)
        state = bytes.fromhex(snapshot["generator_states"][str(gid)])
        _verify_mt_state(state)
        need(sha(state) == snapshot["hold_regions"][str(row[2])]["sha256"], "Generator-region-hash")
    for hid in private_holds:
        need(hold_roles[hid] == 1, "private-hold-role-count", token=hid, count=hold_roles[hid])
    intervals = []
    for sid, row in live_rows(2):
        refs = strong[sid]
        need(row[5] == refs and row[6] == weak[sid] + int(refs > 0), "Storage-reference-count", token=sid)
        need(row[7] == int(refs == 0), "Storage-payload-liveness", token=sid)
        if refs:
            need(row[4] == (row[3] + 15) & ~15 and row[2] % 16 == 0
                 and row[2] <= pool and row[4] <= pool - row[2], "Storage-extent", token=sid)
            if row[4]:
                intervals.append((row[2], row[2] + row[4], "Storage"))
        else:
            # so_storage_release clears offset/rounded/strong but retains
            # requested bytes in a same-generation Weak tombstone.
            need(row[2] == row[4] == 0, "expired-Storage-extent", token=sid)
            need(row[3] <= pool, "expired-Storage-requested-bound", token=sid)
    for vid, row in live_rows(3):
        need(row[3] == version[vid] and row[3] > 0 and not any(row[4:]), "Version-reference-count", token=vid)
    previous_end = -1
    for offset, amount in snapshot["free_extents"]:
        need(amount > 0 and offset % 16 == amount % 16 == 0 and offset > previous_end
             and offset <= pool and amount <= pool - offset, "free-extent-shape")
        previous_end = offset + amount
        intervals.append((offset, previous_end, "free"))
    cursor = 0
    for start, end, role in sorted(intervals):
        need(start == cursor and end > start, "pool-exact-partition", offset=start, expected=cursor, role=role)
        cursor = end
    need(cursor == pool, "pool-exact-partition-end")
    counts = [sum(row[1] for row in tables[str(k)]) for k in range(1, 7)]
    stats = [slots, pool, h["resize_epoch"], snapshot["length"],
             sum(n for _, n in snapshot["free_extents"]), *counts, h["next"] - 1]
    return {"live_nodes": len(live), "public_nodes": sorted(public),
            "gradient_nodes": sorted(grad_refs), "Optimizer_roots": sorted(opt_refs),
            "Optimizer_state_nodes": sorted(opt_state_nodes), "Saved_mask_edges": masks,
            "Accumulator_target_edges": accumulator_arcs, "weak_retained_hooks": weak_hooks,
            "typed_ultimate_base_edges": integer_views, "ViewInfo": view_infos,
            "disabled_ToCopy_metadata_edges": disabled_copy_edges,
            "binary_Saved_original_Tensor_edges": binary_saved_edges,
            "unrooted_strong_cycles": sorted(cycles), "stats": stats}


def _verify_mt_state(raw):
    need(len(raw) == 5056, "Generator-state-size")
    u32 = lambda at: struct.unpack_from("<I", raw, at)[0]
    u64 = lambda at: struct.unpack_from("<Q", raw, at)[0]
    left, index = u32(8), u64(16)
    need(u32(12) == 1 and 1 <= left <= 624 and index <= 624
         and ((left == 1 and index == 0) or index > 0 and left + index == 625), "Generator-position")
    need(u64(5016) == u64(5032) == u32(5044) == 0 and u32(5040) <= 1 and u32(5052) <= 1,
         "Generator-cache-header")
    need((u32(5040) != 0 or u64(5024) == 0) and (u32(5052) != 0 or u32(5048) == 0), "Generator-cache-padding")
    need(all(u64(24 + i * 8) <= 0xffffffff for i in range(624)), "Generator-word-width")


def _reach(roots, edges):
    seen, pending = set(), list(roots)
    while pending:
        i = pending.pop()
        if i in seen:
            continue
        need(i in edges, "root-to-dead-node")
        seen.add(i); pending.extend(edges[i])
    return seen


def _scc(edges):
    """Iterative Kosaraju; no Python recursion bound on the actual node graph."""
    seen, order = set(), []
    for start in edges:
        if start in seen:
            continue
        stack = [(start, False)]
        while stack:
            node, done = stack.pop()
            if done:
                order.append(node)
            elif node not in seen:
                seen.add(node); stack.append((node, True))
                stack.extend((child, False) for child in reversed(edges[node]) if child not in seen)
    reverse = {i: [] for i in edges}
    for node, children in edges.items():
        for child in children:
            reverse[child].append(node)
    seen, result = set(), []
    for start in reversed(order):
        if start in seen:
            continue
        component, pending = set(), [start]
        while pending:
            node = pending.pop()
            if node in seen:
                continue
            seen.add(node); component.add(node); pending.extend(reverse[node])
        result.append(component)
    return result


def semantic(snapshot):
    return canonical({k: v for k, v in snapshot.items() if k not in ("pointer", "full_sha256")})


def verify_isolated_transition(before, after, command, records, status=0):
    """Exact isolated-command node allocation/history ledger, not gap filling.

    Setup snapshots and unhandled multi-command/backward transactions use the
    full structural verifier separately; they are never labelled as having
    passed this stricter, explicitly bounded transition verifier.
    """
    verify_snapshot(before); verify_snapshot(after)
    need(not any(w(n,664) for s in (before,after) for n in s["nodes"].values()),
         "new-view-history-transition-not-qualified")
    for old, new in zip(before["tables"].get("2", []), after["tables"].get("2", [])):
        if old[1] and new[1] and old[0] == new[0]:
            need(old[3] == new[3], "same-generation-Storage-requested-bytes")
            need(not old[7] or new[7] == 1, "same-generation-Storage-payload-resurrection")
    if status:
        need(before["pointer"] == after["pointer"] and before["length"] == after["length"]
             and before["full_sha256"] == after["full_sha256"] and semantic(before) == semantic(after),
             "failed-frame-full-owner-rollback")
        return {"status": "PASS", "ordinary_rollback": True, "created_nodes": 0, "history_refreshes": 0}
    # The pinned wire.parse has already rejected every nonzero record status;
    # it returns opcode/value/payload, not a redundant `status` member.
    need(len(command) == 8 and len(records) == 1 and records[0]["opcode"] == command[0],
         "isolated-command-shape")
    code = command[0]
    bh, ah = before["header"], after["header"]
    need(bh["epoch"] == ah["epoch"] and bh["keep"] == ah["keep"], "unrequested-reset")
    allocated, refreshes, refresh_target = 0, 0, None

    def public_argument(handle):
        slots = bh["slots"]
        need(handle >> 24 & 255 == 1 and 0 < (handle & 0xffffff) <= slots, "command-T-handle")
        row = before["tables"]["1"][(handle & 0xffffff) - 1]
        need(row[0] == handle >> 32 and row[1] == 1, "command-T-generation")
        node = before["nodes"][str(row[6])]
        need(w(node, 200) == 1 and w(node, 304) == 1, "command-public-T")
        return row[6], node

    if code in (1, 2, 6, 17, 18, 19, 38, 55, 56, 69, 97):
        allocated = 1
    elif code in (103, 104):
        _, left = public_argument(command[2])
        _, right = public_argument(command[3])
        ca, cb = w(left, 576), w(right, 576)
        need(ca in (0, 1, 2) and cb in (0, 1, 2) and 2 in (ca, cb)
             and 1 <= command[1] <= 7 and (code == 103 or w(left, 32) == w(right, 32) == 0),
             "I64-operation-domain")
        common = 0 if ca == 0 or cb == 0 or command[1] == 7 else 2
        # integer_promote_operand emits one real descriptor for each input
        # whose dtype differs; integer_binary emits its output only for103.
        allocated = int(ca != common) + int(cb != common) + int(code == 103)
        if code == 104:
            need(ca == common == 2 and records[0]["value"] == command[2],
                 "I64-inplace-result-identity")
    elif code == 105:
        _, node = public_argument(command[1])
        need(w(node, 576) == 2 and command[4] in (0, 1, 2), "I64-dropout-domain")
        payload = records[0]["payload"]
        if isinstance(payload, str):
            payload = bytes.fromhex(payload)
        need(len(payload) == 16, "I64-dropout-result-width")
        error, mask = struct.unpack('<2Q', payload)
        allocated = 2 if w(node, 8) else 1
        if w(node, 8) and command[4] != 0:
            need(error == 12 and mask == records[0]["value"] == 0,
                 "I64-dropout-late-cast-result")
        else:
            need(error == 0 and mask != 0 and records[0]["value"] != 0,
                 "I64-dropout-result-identities")
    elif code == 107:
        _, node = public_argument(command[1])
        need(command[2] in (0,1) and not any(command[3:]), "Saved-accessor-command-shape")
        allocated = 0  # publish_tensor toggles an existing live T, no new descriptor
    elif code == 106:
        _, node = public_argument(command[1])
        need(w(node, 576) == 2 and records[0]["value"] == command[1],
             "I64-scalar-result-identity")
    elif code == 99:
        index, node = public_argument(command[1])
        if w(node, 8):
            allocated = 2  # actual output Tensor plus real bool mask Tensor
        else:
            allocated = 1  # float32 empty mask; output is the same Tensor
            if w(node, 32):
                if w(node, 40) == 0 and w(node, 608) & 65535:
                    refreshes, refresh_target = 1, index
                else:
                    allocated += 1  # real rowless prior-history descriptor
            need(records[0]["value"] == command[1], "empty-dropout-same-T")
    elif code == 101:
        _, node = public_argument(command[1])
        need(w(node, 408) == 0 and records[0]["value"] == command[1], "detach-view-or-identity")
        allocated = int(w(node, 40) != 0)
    elif code in (13, 39, 40, 41, 42, 43, 44, 45, 46, 47, 48, 49, 50, 53, 54,
                  59, 60, 61, 62, 63, 64, 65, 66, 70, 71, 73, 74, 75, 76, 77,
                  78, 79, 90, 91, 92, 93, 94, 95, 96, 98, 100, 102):
        allocated = 0
    else:
        need(False, "observer-transition-scope", opcode=code)
    need(ah["next"] - bh["next"] == allocated, "unexplained-node-allocation",
         opcode=code, expected=allocated, observed=ah["next"] - bh["next"])
    need(ah["incarnation"] - bh["incarnation"] == allocated + refreshes,
         "unexplained-history-counter", opcode=code, expected=allocated + refreshes,
         observed=ah["incarnation"] - bh["incarnation"])
    for i in range(1, bh["next"]):
        need(w(before["nodes"][str(i)], 320) == w(after["nodes"][str(i)], 320), "existing-incarnation-changed")
    increments = set(range(bh["incarnation"] + 1, ah["incarnation"] + 1))
    actual = [w(after["nodes"][str(i)], 320) for i in range(bh["next"], ah["next"])]
    if refresh_target is not None:
        node = after["nodes"][str(refresh_target)]
        # In the pinned empty99 branch the mask allocates first, then the
        # cached Accumulator refresh consumes the final incarnation token.
        need(w(node, 632) == ah["incarnation"] and w(node, 608) & 65535
             == w(before["nodes"][str(refresh_target)], 608) & 65535, "cached-history-refresh")
        actual.append(w(node, 632))
    need(len(actual) == len(set(actual)) and set(actual) == increments, "incarnation-token-attribution")
    return {"status": "PASS", "ordinary_rollback": False, "opcode": code,
            "created_nodes": allocated, "history_refreshes": refreshes,
            "refresh_target": refresh_target, "incarnation_tokens": sorted(actual)}


# BEGIN ADDITIVE SUMDIMS REVISION02 RULES
# The exact inverse retains every original 84Q predicate above. New checks
# describe only actual owner bytes, wire arguments, and publication endpoints.
# They do not compute Tensor values or claim a general allocation transition.

def bind_profile(source_sha256, native_sha256, functions):
    global SOURCE, IMAGE, PROFILE
    need(all(isinstance(x, str) and re.fullmatch("[0-9a-f]{64}", x)
             for x in (source_sha256, native_sha256)), "sum02-actual-pins-required")
    need(type(functions) is int and functions == 2662, "sum02-actual-function-count-required")
    need((SOURCE is None and IMAGE is None) or
         (SOURCE == source_sha256 and IMAGE == native_sha256),
         "sum02-profile-rebinding")
    SOURCE, IMAGE = source_sha256, native_sha256
    PROFILE = "half47-lowrank-common2662-%d-full-owner-v5" % functions


def decode_owner(raw, pointer=0):
    need(SOURCE is not None and IMAGE is not None, "sum02-actual-profile-unbound")
    snapshot = _parent_decode_owner(raw, pointer)
    snapshot["sum_plan_raw_hex"] = raw[2048:2432].hex() if raw else ""
    return snapshot


def _live_node(snapshot, index, rule):
    need(type(index) is int and index > 0 and str(index) in snapshot["nodes"],
         rule, node=index)
    node = snapshot["nodes"][str(index)]
    need(len(node) == 84 and w(node, 304) == 1, rule, node=index)
    return node


def _live_row(snapshot, kind, handle, rule):
    slot = handle & 0xffffff
    need(handle >> 24 & 255 == kind and 0 < slot <= snapshot["header"]["slots"],
         rule, handle=handle)
    row = snapshot["tables"][str(kind)][slot-1]
    need(row[0] == handle >> 32 and row[1] == 1, rule, handle=handle)
    return row


def public_node(snapshot, handle):
    row = _live_row(snapshot, 1, handle, "sum02-public-Trow")
    index = row[6]
    node = _live_node(snapshot, index, "sum02-public-node")
    need(w(node, 192) == handle and w(node, 200) == w(node, 240) == 1,
         "sum02-public-T-identity", node=index)
    return index


def accumulator_target(snapshot, index):
    """Resolve the actual AccumulateGrad role, not a cached-Accumulator backlink."""
    node = _live_node(snapshot, index, "sum02-Accumulator-node")
    need(w(node, 40) == 0, "sum02-Accumulator-op0", node=index)
    if w(node, 240) == 1:
        target = index
    else:
        target, incarnation = w(node, 608), w(node, 624)
        need(0 < target < 65536 and incarnation > 0,
             "sum02-captured-Accumulator-pair", node=index)
        actual = _live_node(snapshot, target, "sum02-captured-Accumulator-target")
        need(w(actual, 240) == 1 and w(actual, 320) == incarnation
             and w(actual, 600) > 0, "sum02-captured-Accumulator-strong-T", node=index)
    actual = _live_node(snapshot, target, "sum02-Accumulator-existing-T")
    row = _live_row(snapshot, 1, w(actual, 192), "sum02-Accumulator-existing-Trow")
    need(w(actual, 240) == 1 and row[6] == target,
         "sum02-Accumulator-no-alias", node=index)
    return target


def _single_edge(snapshot, index, op):
    node = _live_node(snapshot, index, "sum02-live-metadata-node")
    need(w(node, 40) == op and w(node, 32) == 1 and w(node, 576) == 0,
         "sum02-operation-dtype-requires", node=index)
    left = w(node, 48)
    parent = _live_node(snapshot, left, "sum02-immediate-parent")
    need(w(node, 56) == w(node, 80) == 0 and w(node, 72) in (0, 1)
         and snapshot["edges"][str(index)] == [[left, w(node, 72)], [0, 0]],
         "sum02-single-captured-edge", node=index)
    need(w(parent, 576) == 0 and
         not any(w(node, offset) for offset in (280, 288, 296, 584, 592)),
         "sum02-shape-only-no-value-Saved", node=index)
    return node, left, parent


def _signed_byte(value):
    need(type(value) is int and 0 <= value < 256, "sum02-signed-byte-domain")
    return value if value < 128 else value-256


def sum_metadata(snapshot, index):
    node, left, parent = _single_edge(snapshot, index, 47)
    packed, tail = w(node, 176), w(node, 184)
    rank, mask = (packed >> 57) & 7, packed >> 60
    sizes = [(packed >> (19*axis)) & ((1 << 19)-1) for axis in range(3)]
    sizes.append(tail & ((1 << 19)-1))
    keepdim, implicit_all = (tail >> 19) & 1, (tail >> 20) & 1
    count = (tail >> 21) & 7
    raw_axes = [(tail >> (24+8*axis)) & 255 for axis in range(4)]
    need(rank <= 4 and mask < (1 << rank) and tail >> 56 == 0
         and count <= 5, "sum02-packed-rank-mask-tail", node=index)
    need(all(size <= 262144 for size in sizes[:rank]) and not any(sizes[rank:]),
         "sum02-packed-input-dimensions", node=index)
    active = 0 if count == 5 else count
    need(not any(raw_axes[active:]), "sum02-unused-original-axis-bytes", node=index)
    signed_axes = [_signed_byte(value) for value in raw_axes[:active]]
    effective_rank = max(rank, 1)
    normalized = [axis+effective_rank if axis < 0 else axis for axis in signed_axes]
    need(all(0 <= axis < effective_rank for axis in normalized)
         and len(set(normalized)) == len(normalized),
         "sum02-original-axis-domain-uniqueness", node=index)
    expected_implicit = count in (0, 5)
    expected_mask = ((1 << rank)-1 if expected_implicit else
                     sum(1 << axis for axis in normalized) if rank else 0)
    need(implicit_all == int(expected_implicit) and mask == expected_mask,
         "sum02-original-dims-mask-binding", node=index)
    need(w(parent, 0) == rank and parent[12:12+rank] == sizes[:rank],
         "sum02-input-metadata-binding", node=index)
    shape = [1 if (mask >> axis) & 1 else sizes[axis]
             for axis in range(rank) if keepdim or not ((mask >> axis) & 1)]
    need(w(node, 0) == len(shape) and node[12:12+len(shape)] == shape
         and not any(node[12+len(shape):16]),
         "sum02-result-metadata-binding", node=index)
    need(not any(w(node, offset) for offset in (640, 648, 656, 664))
         and w(node, 408) == 0, "sum02-result-not-a-view", node=index)
    # Saved int[] exposes original signed values through their raw uint64
    # spelling. Python integers retain all 64 bits; no floating conversion.
    original_u64 = None if count == 5 else [axis & MAX_U64 for axis in signed_axes]
    return {"node": index, "parent": left, "rank": rank, "sizes": sizes[:rank],
            "mask": mask, "keepdim": bool(keepdim), "implicit_all": bool(implicit_all),
            "original_count_code": count, "original_signed_axes": signed_axes,
            "original_u64_axes": original_u64, "original_dim_list_stored": True,
            "saved_value_roots": [], "raw_words_176_184": [packed, tail]}


def permute_metadata(snapshot, index):
    node, left, parent = _single_edge(snapshot, index, 48)
    first, second = w(node, 176), w(node, 184)
    rank = first & 7
    normalized = [(first >> (8+8*axis)) & 255 for axis in range(4)]
    original = [(second >> (8*axis)) & 255 for axis in range(4)]
    need(rank <= 4 and first & 248 == 0 and first >> 40 == 0
         and second >> 32 == 0 and not any(normalized[rank:])
         and not any(original[rank:]), "permute48-packed-fields", node=index)
    signed_axes = [_signed_byte(value) for value in original[:rank]]
    wrapped = [axis+rank if axis < 0 else axis for axis in signed_axes]
    need(normalized[:rank] == wrapped and sorted(wrapped) == list(range(rank)),
         "permute48-original-and-normalized-permutation", node=index)
    need(w(node, 0) == w(parent, 0) == rank and w(node, 8) == w(parent, 8),
         "permute48-rank-numel", node=index)
    need(node[12:12+rank] == [parent[12+axis] for axis in wrapped]
         and node[16:16+rank] == [parent[16+axis] for axis in wrapped]
         and not any(node[12+rank:16]) and not any(node[16+rank:20]),
         "permute48-real-view-geometry", node=index)
    # history_snapshot copies 216/224/232, but not legacy word64. Preserve the
    # exact observed identity words even for a rowless captured history node;
    # do not dereference historical non-owning Storage/Version identifiers.
    need(all(w(node, field) == w(parent, field) for field in (216, 224, 232)),
         "permute48-shared-storage-version-offset", node=index)
    if w(node, 240):
        need(w(node, 408) == 1 and w(node, 664) in (1, 3),
             "permute48-live-true-ViewInfo", node=index)
        role = "live-Tensor-ViewInfo"
    else:
        need(not any(w(node, field) for field in (640, 648, 656, 664))
             and w(node, 408) in (0, 1),
             "permute48-rowless-no-Tbase-root", node=index)
        role = "rowless-captured-or-released-history"
    return {"node": index, "parent": left, "rank": rank,
            "normalized_axes": wrapped, "original_signed_axes": signed_axes,
            "original_u64_axes": [axis & MAX_U64 for axis in signed_axes],
            "raw_words_176_184": [first, second], "role": role,
            "saved_value_roots": [],
            "ViewInfo_accounted_by_original_600_208_equations": True}


def verify_snapshot(snapshot):
    need(SOURCE is not None and IMAGE is not None, "sum02-actual-profile-unbound")
    old = _parent_verify_snapshot(snapshot)
    plan = snapshot.get("sum_plan_raw_hex")
    need(isinstance(plan, str) and len(plan) == (768 if snapshot["length"] else 0)
         and (not plan or re.fullmatch("[0-9a-f]+", plan) is not None),
         "sum02-plan-byte-observation")
    sums, permutations = [], []
    for name, node in snapshot["nodes"].items():
        if w(node, 304) and w(node, 40) == 47:
            sums.append(sum_metadata(snapshot, int(name)))
        elif w(node, 304) and w(node, 40) == 48:
            permutations.append(permute_metadata(snapshot, int(name)))
    return {**old, "sum_nodes": sums, "permutation_nodes": permutations,
            "all_original_84Q_predicates_retained": True,
            "full_transition_recomputed": False}


def _wire_original_axes(body, count, offset):
    need(0 <= count <= 4, "sum02-wire-axis-count")
    if not count:
        need(offset == 0, "sum02-wire-no-axis-payload")
        return []
    need(offset >= 96 and offset <= len(body) and 8*count <= len(body)-offset,
         "sum02-wire-axis-payload-bound")
    return list(struct.unpack_from("<"+"Q"*count, body, offset))


def _command_metadata(before, after, command, record, body):
    op, input_token = command[:2]
    need(record["opcode"] == op and record["payload"] == b"",
         "sum02-shape-command-record")
    source = public_node(before, input_token)
    result = public_node(after, record["value"])
    sn, rn = before["nodes"][str(source)], after["nodes"][str(result)]
    need(result != source and w(rn, 320) != w(sn, 320), "sum02-new-result-Tensor")
    if op == 115:
        # A nonrequires result has no AD47. The actual32 contract uses requiring
        # inputs, but do not invent Saved metadata for an absent grad_fn.
        if w(rn, 40) == 47:
            meta = sum_metadata(after, result)
            count, offset = command[2:4]
            original = None if count == MAX_U64 else _wire_original_axes(body, count, offset)
            if count == MAX_U64:
                need(offset == 0, "sum02-None-wire-payload")
            need(meta["original_u64_axes"] == original and
                 meta["keepdim"] == bool(command[4]) and meta["sizes"] == sn[12:12+w(sn, 0)],
                 "sum02-metadata-exact-original-command")
            return {"operation": 115, "result": result, "original_axes": original}
        need(w(sn, 32) == w(rn, 32) == w(rn, 40) == 0,
             "sum02-nondifferentiable-result-no-invented-history")
        details = {"operation": 115, "result": result, "metadata_absent_no_grad_fn": True}
        if w(sn, 576) in (1, 2):
            need(command[5] in (2, MAX_U64) and w(rn, 576) == 2,
                 "integral115-actual-I64-result-and-dtype")
            need(all(w(rn, field) == 0 for field in
                     (32, 40, 48, 56, 72, 80, 176, 184, 408, 584, 592, 600,
                      608, 616, 624, 640, 648, 656, 664)),
                 "integral115-no-AD-Saved-view-or-captured-root")
            need(after["nodes"][str(source)] == sn,
                 "integral115-original-source-all84words-unchanged")
            need(w(rn, 216) != w(sn, 216) and w(rn, 224) != w(sn, 224),
                 "integral115-fresh-S-and-V-identities")
            sr = _live_row(after, 2, w(rn, 216), "integral115-output-Storage")
            need(sr[3] == 8*w(rn, 8) and w(rn, 232) == 0,
                 "integral115-real-eight-byte-Storage-not-F32-projection")
            details["integral"] = {"source_dtype": w(sn, 576), "result_dtype": 2,
                                   "requires_grad": False, "autograd_operation": 0,
                                   "output_version_is_observed_not_assumed": True}
        return details
    need(op == 116 and command[2] == w(sn, 0), "permute48-wire-rank")
    original = _wire_original_axes(body, command[2], command[3])
    if w(rn, 40) == 48:
        meta = permute_metadata(after, result)
        need(meta["original_u64_axes"] == original, "permute48-metadata-exact-original-command")
    else:
        need(w(sn, 32) == w(rn, 32) == w(rn, 40) == 0,
             "permute48-nondifferentiable-result-no-invented-history")
    need(w(rn, 664) in (1, 3) and w(rn, 408) == 1 and
         all(w(rn, field) == w(sn, field) for field in (216, 224, 232)),
         "permute48-command-real-view-S-V-offset")
    return {"operation": 116, "result": result, "original_axes": original}


def _publication_hold_projection(before, after, target, old_slot, new_slot,
                                 before_raw, after_raw):
    """Invert only validated publication words in the real complete owner.

    Descriptor pages are private Hold Storage, so their hashes necessarily
    reflect the target's TID/public words. No page is exempted. Its complete
    bytes, every other Hold, and the complete owner must match after reversing
    only the already-validated target publication and Trow changes.
    """
    need(isinstance(before_raw, bytes) and isinstance(after_raw, bytes),
         "Accumulator117-complete-raw-endpoints-required")
    need(len(before_raw) == before["length"] == len(after_raw) == after["length"]
         and sha(before_raw) == before["full_sha256"]
         and sha(after_raw) == after["full_sha256"],
         "Accumulator117-complete-raw-endpoints-bound")
    need(before["pages"] == after["pages"],
         "Accumulator117-all-descriptor-page-identities-unchanged")
    pages = [p for p in before["pages"] if p["page"] == target >> 8]
    need(len(pages) == 1, "Accumulator117-real-target-descriptor-page")
    page = pages[0]
    handle = page["hold"]
    hr = _live_row(before, 6, handle, "Accumulator117-target-page-Hold")
    sr = _live_row(before, 2, hr[2], "Accumulator117-target-page-Storage")
    need(hr == _live_row(after, 6, handle, "Accumulator117-after-page-Hold")
         and sr == _live_row(after, 2, hr[2], "Accumulator117-after-page-Storage")
         and hr[3] == 1 and sr[5] > 0 and sr[7] == 0
         and sr[3] == DESCRIPTOR*256 and page["address"] == TAG+sr[2],
         "Accumulator117-private-descriptor-extent-role")
    need(all(w(node, 216) != hr[2] for node in before["nodes"].values()
             if w(node, 304) and w(node, 240)),
         "Accumulator117-descriptor-Storage-not-Tensor-data")
    pool_start = BASE+144+552*before["header"]["slots"]
    lo, hi = pool_start+sr[2], pool_start+sr[2]+sr[3]
    need(0 <= lo <= hi <= len(before_raw), "Accumulator117-descriptor-byte-bounds")
    descriptor = lo+(target & 255)*DESCRIPTOR
    old, new = before["nodes"][str(target)], after["nodes"][str(target)]
    need(list(struct.unpack_from("<84Q", before_raw, descriptor)) == old
         and list(struct.unpack_from("<84Q", after_raw, descriptor)) == new,
         "Accumulator117-actual-target-descriptor-byte-binding")
    key = str(handle)
    need(set(before["hold_regions"]) == set(after["hold_regions"])
         and key in before["hold_regions"],
         "Accumulator117-complete-Hold-set-unchanged")
    bhold, ahold = before["hold_regions"][key], after["hold_regions"][key]
    need(bhold["storage"] == ahold["storage"] == hr[2]
         and bhold["bytes"] == ahold["bytes"] == sr[3]
         and bhold["sha256"] == sha(before_raw[lo:hi])
         and ahold["sha256"] == sha(after_raw[lo:hi]),
         "Accumulator117-whole-descriptor-Hold-digests-bound")
    normalized_page = bytearray(after_raw[lo:hi])
    relative = descriptor+192-lo
    normalized_page[relative:relative+16] = before_raw[descriptor+192:descriptor+208]
    need(bytes(normalized_page) == before_raw[lo:hi],
         "Accumulator117-entire-descriptor-page-exact-publication-inverse")
    ranges = [[descriptor+192, descriptor+208]]
    for slot in sorted({old_slot, new_slot}):
        at = BASE+128+slot*64
        need(list(struct.unpack_from("<8Q", before_raw, at)) == before["tables"]["1"][slot]
             and list(struct.unpack_from("<8Q", after_raw, at)) == after["tables"]["1"][slot],
             "Accumulator117-actual-publication-Trow-bytes", slot=slot)
        # Same-slot publication changes only its generation. For a true
        # slot move, the preceding original predicates prove the exact
        # retirement and new-row metadata before either whole row is inverted.
        ranges.append([at, at+8] if old_slot == new_slot else [at, at+64])
    normalized_owner = bytearray(after_raw)
    for start, end in ranges:
        normalized_owner[start:end] = before_raw[start:end]
    need(bytes(normalized_owner) == before_raw,
         "Accumulator117-entire-owner-exact-publication-inverse")
    projected_holds = {name: dict(value) for name, value in after["hold_regions"].items()}
    projected_holds[key]["sha256"] = sha(normalized_page)
    need(projected_holds == before["hold_regions"],
         "Accumulator117-all-Hold-bytes-exact-after-publication-inverse")
    return projected_holds, {
        "complete_before_sha256": before["full_sha256"],
        "complete_after_sha256": after["full_sha256"],
        "whole_owner_inverse_sha256": sha(normalized_owner),
        "descriptor_hold": handle, "descriptor_storage": hr[2],
        "descriptor_byte_range": [lo, hi], "publication_byte_ranges": ranges,
        "whole_descriptor_page_compared": True, "whole_owner_compared": True,
        "all_other_Holds_and_Storage_and_RNG_bytes_unchanged": True}


def verify_accumulator_publication(before, after, command, record, *, before_raw=None, after_raw=None):
    need(command[0] == record["opcode"] == 117 and record["payload"] == b"",
         "Accumulator117-wire-record")
    source = public_node(before, command[1])
    sn = before["nodes"][str(source)]
    slot = command[2]
    need(w(sn, 40) != 0 and slot in (0, 1), "Accumulator117-nonleaf-source-slot")
    # The fixed case30 source is a non-view Sum. Stale-view refresh is a
    # different transition and cannot be silently treated as this publication.
    if w(sn, 664):
        vr = _live_row(before, 3, w(sn, 224), "Accumulator117-source-Version")
        need(w(sn, 656) == vr[2], "Accumulator117-stale-view-refresh-not-admitted")
    pairs = before["edges"][str(source)]
    need(slot < len(pairs) and pairs[slot][1] == 1 and pairs[slot][0] > 0,
         "Accumulator117-enabled-immediate-edge")
    edge = pairs[slot][0]
    target = accumulator_target(before, edge)
    old = before["nodes"][str(target)]
    returned = public_node(after, record["value"])
    need(returned == target, "Accumulator117-exact-original-node")
    new = after["nodes"][str(returned)]
    need(w(old, 320) == w(new, 320) and w(new, 200) == 1 and
         all(old[i] == new[i] for i in range(84) if i not in (24, 25)),
         "Accumulator117-existing-T-identity-and-all-other-words")
    old_row = _live_row(before, 1, w(old, 192), "Accumulator117-original-private-row")
    new_row = _live_row(after, 1, w(new, 192), "Accumulator117-published-row")
    need(old_row[2:] == new_row[2:], "Accumulator117-S-V-offset-extent-hooks-unchanged")
    old_slot, new_slot = (w(old, 192) & 0xffffff)-1, (w(new, 192) & 0xffffff)-1
    if w(old, 200):
        need(w(old, 192) == w(new, 192) and old_row == new_row,
             "Accumulator117-already-public-same-token")
    else:
        prior_new_row = before["tables"]["1"][new_slot]
        need(new_row[0] == prior_new_row[0]+1 and w(new, 192) != w(old, 192),
             "Accumulator117-real-publish-generation")
        if old_slot != new_slot:
            need(prior_new_row[1] == 0 and
                 after["tables"]["1"][old_slot] == [old_row[0]]+[0]*7,
                 "Accumulator117-old-private-row-retired")
    need(before["header"] == after["header"] and set(before["nodes"]) == set(after["nodes"]),
         "Accumulator117-no-node-or-backing-allocation")
    need(all(before["nodes"][name] == node for name, node in after["nodes"].items()
             if name != str(target)), "Accumulator117-no-extra-node-mutation")
    need(all(before["tables"][str(kind)] == after["tables"][str(kind)] for kind in range(2, 9)),
         "Accumulator117-no-extra-S-V-Weak-Saved-Hold-Generator-Optimizer-root")
    need(all(before["tables"]["1"][i] == row for i, row in enumerate(after["tables"]["1"])
             if i not in (old_slot, new_slot)), "Accumulator117-only-real-Trow-publication")
    projected_holds, byte_proof = _publication_hold_projection(
        before, after, target, old_slot, new_slot, before_raw, after_raw)
    need(before["free_extents"] == after["free_extents"] and
         before["hold_regions"] == projected_holds and
         before["generator_states"] == after["generator_states"],
         "Accumulator117-no-storage-or-RNG-change")
    return {"source": source, "immediate_edge": edge, "target": target,
            "incarnation": w(new, 320), "old_token": w(old, 192), "public_token": w(new, 192),
            "same_original_Tensor": True, "extra_strong_T_root_created": False,
            "publication_byte_proof": byte_proof}


def verify_frame_boundary(before, after, commands, frame_status, records, body, *,
                          before_raw=None, after_raw=None):
    verify_snapshot(before)
    verify_snapshot(after)
    if frame_status:
        need(not records and before["pointer"] == after["pointer"] and
             before["length"] == after["length"] and before["full_sha256"] == after["full_sha256"]
             and semantic(before) == semantic(after), "sum02-error-full-owner-rollback")
    else:
        need(len(commands) == len(records) and
             [r["opcode"] for r in records] == [c[0] for c in commands],
             "sum02-complete-wire-records")
    new_ops = [c[0] for c in commands if c[0] in (115, 116, 117)]
    # This native32 candidate emits one public operation per frame. A future
    # batched mapping must observe each intermediate state, not infer it here.
    if new_ops:
        need(len(commands) == 1, "sum02-new-command-single-frame-scope")
    details = None
    if not frame_status and new_ops:
        if new_ops[0] in (115, 116):
            need(after["sum_plan_raw_hex"] == "00"*384, "sum02-command-cleared-plan")
            details = _command_metadata(before, after, commands[0], records[0], body)
        else:
            details = verify_accumulator_publication(before, after, commands[0], records[0],
                                                       before_raw=before_raw, after_raw=after_raw)
    preserved, released = [], []
    for name, old in before["nodes"].items():
        new = after["nodes"].get(name)
        if not new or not w(old, 304) or not w(new, 304) or w(old, 320) != w(new, 320):
            continue
        if w(old, 40) in (47, 48) and w(new, 40) == w(old, 40):
            need(old[22:24] == new[22:24], "sum02-live-history-metadata-immutable", node=int(name))
            preserved.append(int(name))
        if w(old, 40) == 48 and w(old, 240) and not w(new, 240):
            need(not any(w(new, field) for field in (640, 648, 656, 664)),
                 "permute48-real-T-release-removes-ultimate-base-root", node=int(name))
            released.append(int(name))
    return {"structural_before_after": True, "full_transition_recomputed": False,
            "ordinary_error_rollback": bool(frame_status), "command_details": details,
            "immutable_history_nodes": preserved, "released_permutation_Tensors": released}
# END ADDITIVE SUMDIMS REVISION02 RULES


# BEGIN EXPLICIT PUBLIC F64 OBSERVATION; numerical expected values live elsewhere.
_f64_original_verify_snapshot = verify_snapshot
_f64_original_verify_frame_boundary = verify_frame_boundary
_f64_original_bind_profile = bind_profile
F64_SOURCE_SHA256 = "7297311e3b25100760c316b68fc5a7d5d0247bb0157f2239eac9ab0885165853"
F64_ZERO_FIELDS = (24,32,40,48,56,72,80,176,184,248,288,360,384,408,
                   584,592,600,608,616,624,632,640,648,656,664)


def bind_profile(source_sha256, native_sha256, functions):
    need(source_sha256 == F64_SOURCE_SHA256 and functions == 2662,
         "f64-source-candidate-profile-required")
    # IMAGE must be an actual separately observed cold-build hash supplied by
    # the eventual native reader. No executable has yet been built or pinned.
    return _f64_original_bind_profile(source_sha256, native_sha256, functions)


def f64_role(snapshot, index):
    node = _live_node(snapshot, index, "f64-live-node")
    need(w(node,576) == 4 and not any(w(node,f) for f in F64_ZERO_FIELDS),
         "f64-public-no-AD-no-Saved-no-ViewInfo", node=index)
    need(w(node,240) == 1, "f64-live-real-Tensor-row", node=index)
    storage = _live_row(snapshot,2,w(node,216),"f64-real-Storage")
    version = _live_row(snapshot,3,w(node,224),"f64-real-Version")
    need(w(node,232) == 0 and storage[3] == 8*w(node,8),
         "f64-eight-byte-storage-exact-extent", node=index)
    return {"node":index, "dtype":4, "width":8,
            "storage":w(node,216), "version":w(node,224),
            "actual_version_value":version[2], "storage_bytes":storage[3],
            "requires_grad":False, "autograd_operation":0,
            "ViewInfo_absent":True, "Saved_absent":True}


def verify_snapshot(snapshot):
    checked = _f64_original_verify_snapshot(snapshot)
    actual = [f64_role(snapshot,int(name)) for name,node in snapshot["nodes"].items()
              if w(node,304) and w(node,576)==4]
    return {**checked, "ordinary_f64_nodes":actual,
            # Three old dtype membership predicates and one width table were
            # extended explicitly. Never describe that as an unchanged old
            # predicate domain; every original 84-word field check still runs.
            "all_original_84Q_predicates_retained":False,
            "all_original_84Q_fields_checked":True,
            "old_dtype_domains_and_private_scalar3_preserved":True,
            "explicit_dtype_domain_extension":[4],
            "full_transition_recomputed":False}


def _f64_source_unchanged(before,after,index):
    need(before["nodes"][str(index)]==after["nodes"][str(index)],
         "f64-input-complete84words-unchanged",node=index)


def _f64_fresh_result(before,after,result,sources):
    node=_live_node(after,result,"f64-new-result")
    need(str(result) not in before["nodes"] or not w(before["nodes"][str(result)],304),
         "f64-new-live-node")
    version=_live_row(after,3,w(node,224),"f64-new-Version")
    storage=_live_row(after,2,w(node,216),"f64-new-Storage")
    need(version[2]==0 and w(node,232)==0 and
         storage[3]==(8 if w(node,576)==4 else 4)*w(node,8),
         "f64-result-fresh-zero-Version-and-complete-storage")
    for source in sources:
        old=before["nodes"][str(source)]
        need(result!=source and w(node,320)!=w(old,320)
             and w(node,216)!=w(old,216) and w(node,224)!=w(old,224),
             "f64-result-distinct-T-S-V",source=source)


def f64_command_metadata(before,after,command,record):
    op=command[0]
    need(record["opcode"]==op,"f64-response-opcode")
    if op==97 and command[1]==4:
        result=public_node(after,record["value"])
        role=f64_role(after,result)
        _f64_fresh_result(before,after,result,[])
        return {"operation":97,"role":role,"explicit_dtype4":True}
    if op==2:
        left=public_node(before,command[2]); right=public_node(before,command[3])
        if w(before["nodes"][str(left)],576)!=4:
            return None
        need(command[1] in (1,2,3,4) and w(before["nodes"][str(right)],576)==4,
             "f64-explicit-binary-pair-no-mixed-promotion")
        result=public_node(after,record["value"])
        role=f64_role(after,result)
        _f64_fresh_result(before,after,result,[left,right])
        _f64_source_unchanged(before,after,left);_f64_source_unchanged(before,after,right)
        return {"operation":2,"binary_operation":command[1],"role":role,
                "input_all84words_unchanged":True}
    if op in (108,109):
        source=public_node(before,command[1]); old=before["nodes"][str(source)]
        source_dtype,target_dtype=w(old,576),command[2]
        if source_dtype!=4 and target_dtype!=4:
            return None
        need(source_dtype in (0,4) and target_dtype in (0,4) and w(old,32)==0,
             "f64-cast-explicit-F32-F64-noAD-pair")
        result=public_node(after,record["value"])
        node=_live_node(after,result,"f64-cast-result")
        need(w(node,576)==target_dtype and not any(w(node,f) for f in F64_ZERO_FIELDS),
             "f64-cast-target-dtype-noAD-Saved-or-view")
        _f64_source_unchanged(before,after,source)
        if result==source:
            need(op==108 and command[3]==0 and target_dtype==source_dtype,
                 "f64-cast-alias-only-explicit-same-dtype-no-copy")
        else:
            _f64_fresh_result(before,after,result,[source])
        return {"operation":op,"source_dtype":source_dtype,"result_dtype":target_dtype,
                "actual_same_Tensor":result==source,"input_all84words_unchanged":True,
                "numerical_conversion_reference_compared_here":False}
    return None


def verify_frame_boundary(before,after,commands,frame_status,records,body,*,
                          before_raw=None,after_raw=None):
    original=_f64_original_verify_frame_boundary(before,after,commands,frame_status,records,body,
                       before_raw=before_raw,after_raw=after_raw)
    details=None
    if not frame_status and any(c[0] in (2,97,108,109) for c in commands):
        # No invented intermediate owners for batched public operations.
        need(len(commands)==1,"f64-new-operation-one-command-per-observation")
        details=f64_command_metadata(before,after,commands[0],records[0])
    return {**original,"f64_command_details":details,
            "numeric_expected_values_computed_here":False,
            "full_transition_recomputed":False}
# END EXPLICIT PUBLIC F64 OBSERVATION


# BEGIN EXPLICIT PUBLIC HALF OBSERVATION; numerical references are external.
_half_original_verify_snapshot = verify_snapshot
_half_original_verify_frame_boundary = verify_frame_boundary
HALF_ZERO_FIELDS = (24,32,40,48,56,72,80,176,184,232,248,288,360,384,408,
                    584,592,600,608,616,624,632,640,648,656,664)
HALF_CAST_PAIRS = ((0,5),(5,0),(0,6),(6,0),(5,5),(6,6))


def _unchanged_ordinary_half_role(snapshot, index):
    node = _live_node(snapshot,index,"half-live-node")
    need(w(node,576) in (5,6) and not any(w(node,f) for f in HALF_ZERO_FIELDS),
         "half-public-noAD-noSaved-noView-offset-zero",node=index)
    need(w(node,240)==1,"half-live-real-Tensor-row",node=index)
    storage = _live_row(snapshot,2,w(node,216),"half-real-Storage")
    version = _live_row(snapshot,3,w(node,224),"half-real-Version")
    need(storage[3]==2*w(node,8),"half-exact-two-byte-storage-extent",node=index)
    # Dense permutations are allowed. Dimensions of size1 do not constrain
    # addressing; empty tensors are checked by the complete original decoder.
    if w(node,8):
        product = 1
        axes = sorted((node[16+d],node[12+d]) for d in range(w(node,0)) if node[12+d]>1)
        for stride,size in axes:
            need(stride==product,"half-owned-dense-permutation-layout",node=index)
            product *= size
        need(product==w(node,8),"half-owned-dense-layout-numel",node=index)
    return {"node":index,"dtype":w(node,576),"width":2,"storage":w(node,216),
            "version":w(node,224),"actual_version_value":version[2],
            "storage_bytes":storage[3],"requires_grad":False,
            "autograd_operation":0,"ViewInfo_absent":True,"Saved_absent":True}


def half_role(snapshot, index):
    return EXACT_LOW_RANK_ROLE(snapshot, index, _unchanged_ordinary_half_role)


def verify_snapshot(snapshot):
    checked = _half_original_verify_snapshot(snapshot)
    actual = [half_role(snapshot,int(name)) for name,node in snapshot["nodes"].items()
              if w(node,304) and w(node,576) in (5,6)]
    return {**checked,"ordinary_half_nodes":actual,
            "all_original_84Q_fields_checked":True,
            "all_original_84Q_predicates_retained":False,
            "old_dtype_domains_and_private_scalar3_preserved":True,
            "prior_public4_structure_checks_preserved":True,
            "explicit_dtype_domain_extension":[4,5,6],
            "new_half_dtype_domain_extension":[5,6],
            "full_transition_recomputed":False}


def _half_fresh_result(before,after,result,sources):
    node = _live_node(after,result,"half-new-result")
    need(str(result) not in before["nodes"] or not w(before["nodes"][str(result)],304),
         "half-new-live-node")
    dtype = w(node,576)
    need(dtype in (0,5,6),"half-new-result-supported-dtype")
    width = 4 if dtype==0 else 2
    storage = _live_row(after,2,w(node,216),"half-new-Storage")
    version = _live_row(after,3,w(node,224),"half-new-Version")
    need(version[2]==0 and w(node,232)==0 and storage[3]==width*w(node,8),
         "half-result-fresh-zero-Version-and-complete-storage")
    for source in sources:
        old = before["nodes"][str(source)]
        need(result!=source and w(node,320)!=w(old,320)
             and w(node,216)!=w(old,216) and w(node,224)!=w(old,224),
             "half-result-distinct-T-S-V",source=source)


def half_command_metadata(before,after,command,record):
    op = command[0]
    need(record["opcode"]==op,"half-response-opcode")
    if op==97 and command[1] in (5,6):
        result = public_node(after,record["value"])
        role = half_role(after,result)
        need(role["dtype"]==command[1],"half-factory-request-dtype")
        _half_fresh_result(before,after,result,[])
        return {"operation":97,"role":role,"explicit_dtype5_or6":True}
    if op in (108,109):
        source = public_node(before,command[1]); old = before["nodes"][str(source)]
        source_dtype,target_dtype = w(old,576),command[2]
        if source_dtype not in (5,6) and target_dtype not in (5,6):
            return None
        need((source_dtype,target_dtype) in HALF_CAST_PAIRS and w(old,32)==0,
             "half-cast-exact-six-pairs-noAD")
        result = public_node(after,record["value"])
        node = _live_node(after,result,"half-cast-result")
        need(w(node,576)==target_dtype and not any(w(node,f) for f in HALF_ZERO_FIELDS),
             "half-cast-target-dtype-noAD-Saved-or-view")
        need(after["nodes"][str(source)]==old,"half-input-complete84words-unchanged")
        if target_dtype in (5,6):
            half_role(after,result)
        if result==source:
            need(op==108 and command[3]==0 and target_dtype==source_dtype,
                 "half-cast-alias-only-explicit-same-dtype-no-copy")
        else:
            _half_fresh_result(before,after,result,[source])
        return {"operation":op,"source_dtype":source_dtype,"result_dtype":target_dtype,
                "actual_same_Tensor":result==source,"input_all84words_unchanged":True,
                "numerical_conversion_reference_compared_here":False}
    return None


def _unchanged_half_frame_boundary(before,after,commands,frame_status,records,body,*,
                          before_raw=None,after_raw=None):
    original = _half_original_verify_frame_boundary(before,after,commands,frame_status,records,body,
                 before_raw=before_raw,after_raw=after_raw)
    details = None
    if not frame_status and any(c[0] in (97,108,109) for c in commands):
        need(len(commands)==1,"half-new-operation-one-command-per-observation")
        details = half_command_metadata(before,after,commands[0],records[0])
    return {**original,"half_command_details":details,
            "numeric_expected_values_computed_here":False,"full_transition_recomputed":False}


def verify_frame_boundary(before,after,commands,frame_status,records,body,*,before_raw=None,after_raw=None):
    if not frame_status and EXACT_LOW_RANK_FE_PREDICATE(commands):
        return EXACT_LOW_RANK_FE_BOUNDARY(before,after,commands,frame_status,records,body,
            before_raw=before_raw,after_raw=after_raw)
    return _unchanged_half_frame_boundary(before,after,commands,frame_status,records,body,
        before_raw=before_raw,after_raw=after_raw)
# END EXPLICIT PUBLIC HALF OBSERVATION
