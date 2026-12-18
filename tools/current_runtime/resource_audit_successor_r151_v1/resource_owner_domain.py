"""Additional complete Owner domain certificate; the original verifier remains required."""
import hashlib
import re
import struct

U64_MAX = (1 << 64) - 1


def need(value, message):
    if not value:
        raise ValueError("original resource audit domain: " + message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def certify_owner_domain(snapshot):
    """Additional source-domain witness, called after the entire old verifier.

    This is not an Owner verifier replacement. The caller retains its original
    raw bytes, complete verify_snapshot result and exact physical stream join.
    No decoded row is omitted from the domain census, including dead slots.
    """
    need(type(snapshot) is dict and type(snapshot.get("length")) is int
         and snapshot["length"] >= 0, "complete decoded Owner input")
    digest = snapshot.get("full_sha256")
    need(type(digest) is str and re.fullmatch(r"[0-9a-f]{64}", digest), "whole original raw Owner SHA")
    header, tables, nodes = snapshot["header"], snapshot["tables"], snapshot["nodes"]
    base = dict(schema="heptatorch.successor2831.resource-audit-owner-domain.v1",
        status="PASS_COMPLETE_OBSERVED_ORIGINAL_RESOURCE_AUDIT_DOMAIN",
        original_owner_full_sha256=digest, original_owner_bytes=snapshot["length"],
        source_sha256=snapshot.get("source_sha256"), native_sha256=snapshot.get("native_sha256"),
        original_complete_owner_verification_separately_required=True,
        original_owner_assertions_modified=False, native_qualification_transferred=False)
    if snapshot["length"] == 0:
        need(not tables and not nodes and header["next"] == 1 and header["slots"] == 0
             and header["pool"] == 0 and snapshot["pointer"] == 0
             and digest == sha(b""), "complete original empty Owner")
        return dict(base, empty=True, descriptors_examined=0, live_descriptors=[],
                    tables_examined=0, rows_examined=0, tensor_saved_census={},
                    observed_graph81=False, observed_dtype_domain=[], observed_rank_domain=[],
                    observed_public_domain=[], maximum_relative_byte_offset=0)
    slots, pool, high = header["slots"], header["pool"], header["next"]
    need(type(slots) is int and 0 < slots <= 65536 and slots & (slots - 1) == 0,
         "entire original slot capacity")
    need(type(pool) is int and 0 < pool <= 1 << 30 and pool & (pool - 1) == 0,
         "original physical byte pool; never an opaque logical address bound")
    need(type(high) is int and 1 <= high <= 65536
         and set(nodes) == {str(i) for i in range(1, high)}, "entire descriptor population")
    need(set(tables) == {str(k) for k in range(1, 9)}, "all eight Owner tables")
    live_nodes, node_hash = [], hashlib.sha256()
    for index in range(1, high):
        words = nodes[str(index)]
        need(type(words) is list and len(words) == 84
             and all(type(x) is int and 0 <= x <= U64_MAX for x in words), "all 84 original descriptor words")
        node_hash.update(struct.pack("<84Q", *words))
        if words[38]:
            need(words[38] == 1 and words[0] <= 4 and words[72] in (0, 1, 2, 3)
                 and words[25] in (0, 1), "every live original rank/dtype/public row")
            need(words[5] != 81, "new RReLU graph domain is absent from every original live descriptor")
            live_nodes.append(dict(node=index, rank=words[0], dtype=words[72], public=words[25],
                graph_operation=words[5], owned=words[30], elements=words[1]))
    census, all_table_hashes, maximum = {}, {}, 0
    for kind in range(1, 9):
        rows = tables[str(kind)]
        need(type(rows) is list and len(rows) == slots, "every slot of original table " + str(kind))
        table_hash = hashlib.sha256()
        live, dead, offsets = [], 0, []
        for slot, row in enumerate(rows, 1):
            need(type(row) is list and len(row) == 8 and all(type(x) is int and 0 <= x <= U64_MAX for x in row)
                 and row[0] <= 0xffffffff and row[1] in (0, 1), "complete unsigned original table row")
            table_hash.update(struct.pack("<8Q", *row))
            if not row[1]:
                dead += 1
                continue
            if kind not in (1, 5):
                continue
            offset, span = (row[4], row[5]) if kind == 1 else (row[5], row[6])
            need(offset <= 1 << 30, "observed ordinary byte offset, including zero-span rows")
            offsets.append(offset)
            maximum = max(maximum, offset)
            live.append(dict(slot=slot, token=(row[0] << 32) | (kind << 24) | slot,
                             words=list(row), relative_byte_offset=offset, span=span,
                             empty_span=span == 0))
        all_table_hashes[str(kind)] = table_hash.hexdigest()
        if kind in (1, 5):
            census[str(kind)] = dict(rows_examined=slots, slot_interval=[1, slots],
                complete_64_byte_rows_sha256=table_hash.hexdigest(), live_rows=live,
                live_count=len(live), dead_count=dead,
                minimum_offset=min(offsets, default=0), maximum_offset=max(offsets, default=0),
                empty_span_count=sum(row["empty_span"] for row in live),
                large_or_high_bit_encoded_offset_count=0)
    return dict(base, empty=False, descriptors_examined=high - 1,
        complete_672_byte_descriptor_rows_sha256=node_hash.hexdigest(), live_descriptors=live_nodes,
        tables_examined=8, rows_examined=8 * slots, all_complete_table_sha256=all_table_hashes,
        tensor_saved_census=census, observed_graph81=False,
        observed_dtype_domain=sorted({row["dtype"] for row in live_nodes}),
        observed_rank_domain=sorted({row["rank"] for row in live_nodes}),
        observed_public_domain=sorted({row["public"] for row in live_nodes}),
        maximum_relative_byte_offset=maximum, physical_pool_bytes=pool,
        empty_offsets_checked_explicitly=True, opaque_pointer_domain_restricted=False)
