"""Preserve scan validation while admitting completed generic F32 epochs."""

def replacement(original):
    before = '  v21:u64 = bit.or(v17,v20)\n'
    after = '''  epoch_selected:u64 = call(metadata_s,metadata_node) {"function":"scanad3845_selected"}
  epoch_one:u64 = const() {"value":1}
  epoch_scan:bool = compare.eq(epoch_selected,epoch_one)
  epoch_f32:bool = compare.eq(v8,v9)
  epoch_four:u64 = const() {"value":4}
  epoch_rank:bool = compare.le(v5,epoch_four)
  epoch_req_offset:u64 = const() {"value":32}
  epoch_req_at:u64 = int.add.wrap(v4,epoch_req_offset)
  epoch_req:u64 = call(metadata_s,epoch_req_at) {"function":"getw"}
  epoch_tracked:bool = compare.eq(epoch_req,epoch_one)
  epoch_current:u64 = call(metadata_s,v10) {"function":"getw"}
  epoch_nonzero:bool = compare.gt(v20,v9)
  epoch_not_future:bool = compare.le(v20,epoch_current)
  epoch_work_offset:u64 = const() {"value":3992}
  epoch_work:u64 = call(metadata_s,epoch_work_offset) {"function":"getw"}
  epoch_count_offset:u64 = const() {"value":4000}
  epoch_count:u64 = call(metadata_s,epoch_count_offset) {"function":"getw"}
  epoch_cursor_offset:u64 = const() {"value":4008}
  epoch_cursor:u64 = call(metadata_s,epoch_cursor_offset) {"function":"getw"}
  epoch_pending:u64 = bit.or(epoch_work,epoch_count)
  epoch_pending_all:u64 = bit.or(epoch_pending,epoch_cursor)
  epoch_idle:bool = compare.eq(epoch_pending_all,v9)
  epoch_status:u64 = call(metadata_s,v9) {"function":"getw"}
  epoch_clean:bool = compare.eq(epoch_status,v9)
  epoch_scope0:bool = bool.and(epoch_scan,epoch_f32)
  epoch_scope1:bool = bool.and(epoch_scope0,epoch_rank)
  epoch_scope2:bool = bool.and(epoch_scope1,epoch_tracked)
  epoch_valid0:bool = bool.and(epoch_nonzero,epoch_not_future)
  epoch_valid1:bool = bool.and(epoch_valid0,epoch_idle)
  epoch_valid2:bool = bool.and(epoch_valid1,epoch_clean)
  epoch_allowed:bool = bool.and(epoch_scope2,epoch_valid2)
  epoch_remainder:u64 = select(epoch_allowed,v9,v20)
  v21:u64 = bit.or(v17,epoch_remainder)
'''
    assert original.count(before) == 1
    assert original.startswith('fn scanad3845_basic(')
    for line in (
        '  v4:u64 = call(metadata_s,metadata_node) {"function":"dptr"}\n',
        '  v5:u64 = call(metadata_s,v4) {"function":"getw"}\n',
        '  v8:u64 = call(metadata_s,v7) {"function":"getw"}\n',
        '  v9:u64 = const() {"value":0}\n',
        '  v10:u64 = const() {"value":24}\n',
        '  v18:u64 = const() {"value":168}\n',
        '  v20:u64 = call(metadata_s,v19) {"function":"getw"}\n',
    ):
        assert original.count(line) == 1, line
    candidate = original.replace(before, after, 1)
    assert candidate.count(after) == 1
    assert candidate.replace(after, before, 1) == original
    return candidate, dict(before=before, after=after, count=1)
