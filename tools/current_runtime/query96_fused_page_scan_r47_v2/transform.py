"""Fuse ordinary descriptor-row backedges within the cached directory page."""
from page_cache_v1 import NAME, transform as page_cache


def transform(body):
    body = page_cache(body)
    old = (
        "  branch life_owner_scan_x57 life_owner_lease(life_owner_read_l_s,life_owner_read_l_n,life_owner_read_l_p,life_owner_read_l_limit,life_owner_read_l_i,life_owner_read_l_raw,life_owner_read_l_enabled,life_owner_read_page) life_owner_loop(life_owner_read_l_s,life_owner_read_l_n,life_owner_read_l_p,life_owner_read_l_limit,query96_scan_next_index,life_owner_read_l_raw,life_owner_read_l_enabled,life_owner_read_page)\n"
    )
    assert body.count(old) == 1
    new = (
        '  query96_fused_mask:u64 = const() {"value":255}\n'
        "  query96_fused_next_low:u64 = bit.and(query96_scan_next_index,query96_fused_mask)\n"
        '  query96_fused_zero:u64 = const() {"value":0}\n'
        "  query96_fused_boundary:bool = compare.eq(query96_fused_next_low,query96_fused_zero)\n"
        "  query96_fused_end:bool = compare.ge(query96_scan_next_index,life_owner_read_l_limit)\n"
        "  query96_fused_lease_or_end:bool = bool.or(life_owner_scan_x57,query96_fused_end)\n"
        "  query96_fused_slow:bool = bool.or(query96_fused_lease_or_end,query96_fused_boundary)\n"
        "  branch query96_fused_slow life_owner_dispatch(life_owner_read_l_s,life_owner_read_l_n,life_owner_read_l_p,life_owner_read_l_limit,life_owner_read_l_i,life_owner_read_l_raw,life_owner_read_l_enabled,life_owner_read_page,life_owner_scan_x57) life_owner_read(life_owner_read_l_s,life_owner_read_l_n,life_owner_read_l_p,life_owner_read_l_limit,query96_scan_next_index,life_owner_read_l_raw,life_owner_read_l_enabled,life_owner_read_page,query96_fused_next_low)\n"
        "block life_owner_dispatch(life_owner_dispatch_l_s:mutbuf,life_owner_dispatch_l_n:u64,life_owner_dispatch_l_p:u64,life_owner_dispatch_l_limit:u64,life_owner_dispatch_l_i:u64,life_owner_dispatch_l_raw:u64,life_owner_dispatch_l_enabled:u64,life_owner_dispatch_page:u64,life_owner_dispatch_lease:bool)\n"
        '  query96_dispatch_one:u64 = const() {"value":1}\n'
        "  query96_dispatch_next:u64 = int.add.wrap(life_owner_dispatch_l_i,query96_dispatch_one)\n"
        "  branch life_owner_dispatch_lease life_owner_lease(life_owner_dispatch_l_s,life_owner_dispatch_l_n,life_owner_dispatch_l_p,life_owner_dispatch_l_limit,life_owner_dispatch_l_i,life_owner_dispatch_l_raw,life_owner_dispatch_l_enabled,life_owner_dispatch_page) life_owner_loop(life_owner_dispatch_l_s,life_owner_dispatch_l_n,life_owner_dispatch_l_p,life_owner_dispatch_l_limit,query96_dispatch_next,life_owner_dispatch_l_raw,life_owner_dispatch_l_enabled,life_owner_dispatch_page)\n"
    )
    return body.replace(old, new, 1)
