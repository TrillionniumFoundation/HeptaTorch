"""Cache a descriptor directory word for the duration of its 256-row page."""
import re

NAME = "native_f32_graph_external_owner_r46_v1"
BLOCKS = ("life_owner_loop", "life_owner_scan", "life_owner_lease", "life_owner_count", "life_owner_next")


def transform(body):
    assert body.startswith("fn " + NAME + "(")
    original = body
    # Each loop edge explicitly carries the word from the last directory read.
    # The initial zero is ignored: index 1 always takes the first-page refill.
    blocks = list(re.finditer(r"^block (\w+)\(([^\n]*)\)\n", body, re.M))
    parts = [body[:blocks[0].start()]]
    for index, match in enumerate(blocks):
        end = blocks[index + 1].start() if index + 1 < len(blocks) else len(body)
        text = body[match.start():end]
        name = match[1]
        if name in BLOCKS:
            text = text.replace(match[0], match[0][:-2] + "," + name + "_page:u64)\n", 1)
        def add_argument(edge):
            target, args = edge.groups()
            if target not in BLOCKS:
                return edge[0]
            if name == "life_owner_target":
                cache = "life_owner_target_x30"
            else:
                assert name in BLOCKS, (name, target)
                cache = name + "_page"
            return target + "(" + args + "," + cache + ")"
        # Declarations were edited separately; only rewrite terminator lines.
        lines = text.splitlines(keepends=True)
        for i, line in enumerate(lines):
            if line.startswith("  branch ") or line.startswith("  jump "):
                lines[i] = re.sub(r"(life_owner_\w+)\(([^)]*)\)", add_argument, line)
        parts.append("".join(lines))
    body = "".join(parts)
    start = body.index("block life_owner_scan(")
    stop = body.index("block life_owner_lease(", start)
    old_scan = body[start:stop]
    remainder = old_scan[old_scan.index("  query96_dptr_v10:"):]
    remainder = remainder.replace("life_owner_scan_l_", "life_owner_read_l_")
    remainder = remainder.replace("life_owner_scan_page", "life_owner_read_page")
    remainder = remainder.replace("query96_dptr_v7", "life_owner_read_page")
    remainder = remainder.replace("query96_dptr_v9", "life_owner_read_low")
    suffix = ("s:mutbuf", "n:u64", "p:u64", "limit:u64", "i:u64", "raw:u64", "enabled:u64")
    def params(prefix):
        return ",".join(prefix + "_l_" + x for x in suffix) + "," + prefix + "_page:u64"
    def values(prefix):
        return [prefix + "_l_" + x.split(":")[0] for x in suffix] + [prefix + "_page"]
    s = values("life_owner_scan")
    f = values("life_owner_refill")
    new_scan = (
        "block life_owner_scan(" + params("life_owner_scan") + ")\n"
        "  query96_cache_mask:u64 = const() {\"value\":255}\n"
        "  query96_cache_low:u64 = bit.and(life_owner_scan_l_i,query96_cache_mask)\n"
        "  query96_cache_zero:u64 = const() {\"value\":0}\n"
        "  query96_cache_one:u64 = const() {\"value\":1}\n"
        "  query96_cache_boundary:bool = compare.eq(query96_cache_low,query96_cache_zero)\n"
        "  query96_cache_first:bool = compare.eq(life_owner_scan_l_i,query96_cache_one)\n"
        "  query96_cache_refresh:bool = bool.or(query96_cache_boundary,query96_cache_first)\n"
        "  branch query96_cache_refresh life_owner_refill(" + ",".join(s + ["query96_cache_low"]) + ") life_owner_read(" + ",".join(s + ["query96_cache_low"]) + ")\n"
        "block life_owner_refill(" + params("life_owner_refill") + ",life_owner_refill_low:u64)\n"
        "  query96_dptr_v2:u64 = const() {\"value\":4096}\n"
        "  query96_dptr_v3:u64 = const() {\"value\":8}\n"
        "  query96_dptr_v4:u64 = int.shr.checked(life_owner_refill_l_i,query96_dptr_v3)\n"
        "  query96_dptr_v5:u64 = int.mul.wrap(query96_dptr_v4,query96_dptr_v3)\n"
        "  query96_dptr_v6:u64 = int.add.wrap(query96_dptr_v2,query96_dptr_v5)\n"
        "  query96_dptr_v7:u64 = call(life_owner_refill_l_s,query96_dptr_v6) {\"function\":\"r43_local_getw_scan3920v1_27\"}\n"
        "  jump life_owner_read(" + ",".join(f[:-1] + ["query96_dptr_v7", "life_owner_refill_low"]) + ")\n"
        "block life_owner_read(" + params("life_owner_read") + ",life_owner_read_low:u64)\n"
        + remainder
    )
    body = body[:start] + new_scan + body[stop:]
    assert body != original
    assert re.findall(r'^fn ', body, re.M) == ['fn ']
    return body
