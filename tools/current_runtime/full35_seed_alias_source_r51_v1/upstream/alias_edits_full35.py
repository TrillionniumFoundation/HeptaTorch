"""Explicit internal copy modes preserve single-element complex seed storage."""
from pathlib import Path
COPY_FUNCTION = Path(__file__).with_name('alias_copy.hepta').read_bytes()
EDITS = [
('normalization_cast_seed_r46_v1',
 b'''block g30(v30:mutbuf,v31:u64,v32:u64)
  v33:u64 = const() {"value":0}
''', b'''block g30(v30:mutbuf,v31:u64,v32:u64)
  v33:u64 = const() {"value":2}
'''),
('normalization_cast_step_r46_v1',
 b'''  v67:u64 = select(v64,v65,v66)
  v68:u64 = call(v58,v61,v60,v67) {"function":"normalization_cast_copy_r46_v1"}
''', b'''  alias_cast_kind:u64 = const() {"value":64162}
  alias_cast_selected:bool = compare.eq(v62,alias_cast_kind)
  alias_component_mode:u64 = const() {"value":3}
  alias_previous_neg:u64 = select(v64,v65,v66)
  v67:u64 = select(alias_cast_selected,alias_component_mode,alias_previous_neg)
  v68:u64 = call(v58,v61,v60,v67) {"function":"normalization_cast_copy_r46_v1"}
'''),
('normalization_cast_capture_r46_v1',
 b'''block first(v19:mutbuf,v20:u64,v21:u64,v22:u64,v23:u64)
  v25:u64 = const() {"value":0}
  v26:u64 = call(v19,v20,v21,v25) {"function":"normalization_cast_copy_r46_v1"}
  v28:bool = compare.ne(v26,v25)
  branch v28 g29(v19,v20,v22,v23,v26) zero()
''', b'''block first(v19:mutbuf,v20:u64,v21:u64,v22:u64,v23:u64)
  adopt_zero:u64 = const() {"value":0}
  adopt_leaf:bool = compare.eq(v23,adopt_zero)
  adopt_layout:bool = compare.eq(v22,adopt_zero)
  adopt_leaf_layout:bool = bool.and(adopt_leaf,adopt_layout)
  adopt_pointer:u64 = call(v19,v21) {"function":"dptr"}
  adopt_public_offset:u64 = const() {"value":200}
  adopt_public_at:u64 = int.add.wrap(adopt_pointer,adopt_public_offset)
  adopt_public:u64 = call(v19,adopt_public_at) {"function":"getw"}
  adopt_private:bool = compare.eq(adopt_public,adopt_zero)
  adopt_selected:bool = bool.and(adopt_leaf_layout,adopt_private)
  branch adopt_selected g29(v19,v20,v22,v23,v21) first_copy(v19,v20,v21,v22,v23)
block first_copy(fc_s:mutbuf,fc_node:u64,fc_gradient:u64,fc_layout:u64,fc_kind:u64)
  v25:u64 = const() {"value":0}
  v26:u64 = call(fc_s,fc_node,fc_gradient,v25) {"function":"normalization_cast_copy_r46_v1"}
  v28:bool = compare.ne(v26,v25)
  branch v28 g29(fc_s,fc_node,fc_layout,fc_kind,v26) zero()
'''),
]

def backward_seed_storage(raw):
    """Carry the original public seed storage identity through the VJP loop."""
    import re
    text = raw.decode()
    headers = list(re.finditer(r'^block (\w+)\(([^\n]*)\)\n', text, re.M))
    threaded = {'loop', 'g36', 'interop_capture', 'g53', 'nonleaf', 'saved', 'g109', 'g124',
                'propagate', 'complex_layout_step', 'cast_ad_retire_step', 'g147',
                'release_select', 'release', 'g187', 'next'}
    chunks = [text[:headers[0].start()]]
    for i, match in enumerate(headers):
        name, parameters = match.group(1), match.group(2)
        body = text[match.end():headers[i + 1].start() if i + 1 < len(headers) else len(text)]
        origin = 'seed_storage_' + name
        if name in threaded:
            parameters += ',' + origin + ':u64'
            pattern = r'\b(' + '|'.join(sorted(threaded, key=len, reverse=True)) + r')\(([^()]*)\)'
            body = re.sub(pattern, lambda m: m.group(1) + '(' + m.group(2) + ',' + origin + ')', body)
        if name == 'g11':
            assert body.count('g19(v11,v12,v14,v15,v16)') == 1
            body = body.replace('g19(v11,v12,v14,v15,v16)', 'g19(v11,v12,v14,v15,v16,v13)')
        if name == 'g19':
            parameters += ',origin_seed:u64'
            old = '  jump loop(v19,v20,v21,v22,v23,v25,hhi_layout)\n'
            assert body.count(old) == 1
            body = body.replace(old, SEED_LOOKUP)
        if name == 'interop_capture':
            old = '  v50:u64 = call(ics,icn,icgrad,icview) {"function":"normalization_cast_capture_r46_v1"}\n'
            assert body.count(old) == 1
            body = body.replace(old, CAPTURE_STORAGE)
        chunks.append('block ' + name + '(' + parameters + ')\n' + body)
    return ''.join(chunks).encode()

SEED_LOOKUP = '''  origin_present:bool = compare.ne(origin_seed,v26)
  branch origin_present seed_storage_lookup(v19,v20,v21,v22,v23,v25,hhi_layout,origin_seed) loop(v19,v20,v21,v22,v23,v25,hhi_layout,v26)
block seed_storage_lookup(os_s:mutbuf,os_node:u64,os_retain:u64,os_report:u64,os_gradient:u64,os_budget:u64,os_layout:u64,os_seed:u64)
  os_pointer:u64 = call(os_s,os_seed) {"function":"dptr"}
  os_storage_offset:u64 = const() {"value":216}
  os_storage_at:u64 = int.add.wrap(os_pointer,os_storage_offset)
  os_storage:u64 = call(os_s,os_storage_at) {"function":"getw"}
  os_public_offset:u64 = const() {"value":200}
  os_public_at:u64 = int.add.wrap(os_pointer,os_public_offset)
  os_public:u64 = call(os_s,os_public_at) {"function":"getw"}
  os_zero:u64 = const() {"value":0}
  os_external:bool = compare.ne(os_public,os_zero)
  os_identity:u64 = select(os_external,os_storage,os_zero)
  jump loop(os_s,os_node,os_retain,os_report,os_gradient,os_budget,os_layout,os_identity)
'''
CAPTURE_STORAGE = '''  capture_dtype:u64 = call(ics,icn) {"function":"tensor_dtype"}
  capture_seven:u64 = const() {"value":7}
  capture_eight:u64 = const() {"value":8}
  capture_c64:bool = compare.eq(capture_dtype,capture_seven)
  capture_c128:bool = compare.eq(capture_dtype,capture_eight)
  capture_complex:bool = bool.or(capture_c64,capture_c128)
  capture_zero:u64 = const() {"value":0}
  capture_leaf:bool = compare.eq(ickind,capture_zero)
  capture_complex_leaf:bool = bool.and(capture_complex,capture_leaf)
  capture_pointer:u64 = call(ics,icgrad) {"function":"dptr"}
  capture_storage_offset:u64 = const() {"value":216}
  capture_storage_at:u64 = int.add.wrap(capture_pointer,capture_storage_offset)
  capture_storage:u64 = call(ics,capture_storage_at) {"function":"getw"}
  capture_external:bool = compare.eq(capture_storage,seed_storage_interop_capture)
  capture_copy:bool = bool.and(capture_complex_leaf,capture_external)
  capture_one:u64 = const() {"value":1}
  capture_layout:u64 = select(capture_copy,capture_one,icview)
  v50:u64 = call(ics,icn,icgrad,capture_layout) {"function":"normalization_cast_capture_r46_v1"}
'''
