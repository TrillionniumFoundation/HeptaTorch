"""Two explicit native wire111 successors; the original F64 tensor plan is unchanged."""
from f64_view.native import Memory, indexed_node, live_rows, view_packet

def half_view_successor(n, source, dtype):
    n.check('only the two historical Half/BF16 protocol inputs enter this successor', dtype in (5, 6), True)
    before_tensor, _ = n.tensor(source)
    expected_tensor = dict(dtype={5:'torch.float16',6:'torch.bfloat16'}[dtype], element_size=2,
        shape=[1], strides=[1], numel=1, storage_bytes=2, storage_offset=0, version=0,
        requires_grad=False, is_leaf=True, is_view=False, history_present=False,
        retains_grad=False, logical=b'\0\0', storage=b'\0\0')
    n.check('the complete original literal Half/BF16 input', before_tensor, expected_tensor)
    before = Memory(n.s.owner()['bytes'])
    base = before.node(source)
    base_index = before.row(1, source)[6]
    storage, version = base[27:29]
    storage_row, version_row = before.row(2,storage), before.row(3,version)
    counter, next_index = before.q(120), before.q(8)
    expected_base = [0]*84
    expected_base[0:3] = [1,1,(1<<63)+storage_row[2]]
    expected_base[8] = base_index
    expected_base[12] = expected_base[16] = 1
    expected_base[24:31] = [source,1,0,storage,version,0,1]
    expected_base[38], expected_base[40], expected_base[72] = 1,base[40],dtype
    n.check('all84 original dense source words', list(base), expected_base)
    n.check('exact original two-byte Storage geometry and counts', list(storage_row[3:]), [2,16,1,1,0])
    n.check('exact original Version and counts', list(version_row[2:]), [0,1,0,0,0,0])
    n.check('actual next descriptor belongs to an existing page', next_index//256, base_index//256)
    tables = {kind:live_rows(before,kind) for kind in range(1,9)}
    unrelated = {index:indexed_node(before,index) for index in range(1,next_index)
                 if index != base_index and indexed_node(before,index)[38]}
    status, records, _, _ = n.issue(view_packet(n.wire,source,dict(shape=[1],strides=[1],offset=0)))
    n.check('same original wire111 request now succeeds', status, 0)
    n.check('exact single wire111 capability record', [(x['opcode'],x['payload']) for x in records], [(111,b'')])
    child = records[0]['value']
    n.check('view is a distinct public capability', child != source, True)
    state = Memory(n.s.owner()['bytes'])
    child_index = state.row(1,child)[6]
    n.check('one next descriptor and one new incarnation', [child_index,state.q(8),state.q(120)],
            [next_index,next_index+1,counter+1])
    expected_child = expected_base.copy()
    expected_child[24:31] = [child,1,0,storage,version,0,1]
    expected_child[40] = counter+1
    expected_child[51] = 1
    expected_child[80:84] = [base_index,base[40],0,1]
    expected_base[26] = expected_base[75] = 1
    expected_tables = {kind:dict(rows) for kind,rows in tables.items()}
    expected_tables[1][child] = (child>>32,1,storage,version,0,2,child_index,0)
    expected_tables[2][storage] = (*storage_row[:5],2,*storage_row[6:])
    expected_tables[3][version] = (*version_row[:3],2,*version_row[4:])

    def inspect(public_source):
        n.check('actual audit before any metadata read', n.one(53)['value'], 1)
        if public_source:
            n.check('source complete bytes and15 fields unchanged by alias creation', n.tensor(source)[0], before_tensor)
        n.check('view complete bytes and15 fields preserve the source', n.tensor(child)[0],
                dict(before_tensor,is_view=True))
        current = Memory(n.s.owner()['bytes'])
        n.check('all84 retained root words including its public flag', list(indexed_node(current,base_index)), expected_base)
        n.check('all84 view words including true-root incarnation and Version', list(indexed_node(current,child_index)), expected_child)
        n.check('no hidden extra descriptor or incarnation', [current.q(8),current.q(120)], [next_index+1,counter+1])
        for index, words in unrelated.items():
            n.check('every unrelated live descriptor remains exact', indexed_node(current,index), words)
        for kind in range(1,9):
            n.check('entire live owner table of the alias successor '+str(kind),live_rows(current,kind),expected_tables[kind])
    inspect(True)
    n.one(41,source)
    expected_base[25] = 0
    inspect(False)
    n.one(41,child)
    final = Memory(n.s.owner()['bytes'])
    for kind in range(1,9):
        expected = dict(tables[kind])
        if kind == 1: expected.pop(source)
        if kind == 2: expected.pop(storage)
        if kind == 3: expected.pop(version)
        n.check('final entire owner table releases only the declared alias family '+str(kind),live_rows(final,kind),expected)
    n.check('both descriptors are dead after the last view release',
            [indexed_node(final,base_index)[38],indexed_node(final,child_index)[38],indexed_node(final,base_index)[75]], [0,0,0])
    for index, words in unrelated.items():
        n.check('all unrelated descriptor words survive complete family release', indexed_node(final,index), words)
    return dict(dtype=dtype, original_request_unchanged=True, historical_status=7,
        actual_status=0, complete_metadata_fields=15, all84_live_descriptor_words_checked=True,
        all8_live_owner_tables_checked=True, fresh_Tensor_shared_Storage_shared_Version=True,
        original_root_retained_after_public_release=True, last_view_releases_original_family=True,
        no_new_Torch_case_claimed=True)
