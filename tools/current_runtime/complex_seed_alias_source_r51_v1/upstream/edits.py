"""Exact native forward, clearing, layout and client edits for the R50 increment."""
CLIENT_BEFORE = b"            cast_ad = metadata.requires_grad and metadata.dtype in (float32, float64)\n"
CLIENT_AFTER = b'''            cast_ad = (metadata.requires_grad and metadata.dtype in (float32, float64)
                       and (self._rankn or target not in (complex64, complex128)))
'''
NATIVE_EDITS = [
('cast_public_to_copy_r48_v1', 'normalization_cast_forward_r46_v1.hepta',
 b'  pair:bool = bool.or(original_pair,half_pair)\n',
 b'''  legacy_pair:bool = bool.or(original_pair,half_pair)
  retained_complex_first:u64 = const() {"value":7}
  retained_complex_last:u64 = const() {"value":8}
  retained_source_low:bool = compare.ge(sd,retained_complex_first)
  retained_source_high:bool = compare.le(sd,retained_complex_last)
  retained_source_complex:bool = bool.and(retained_source_low,retained_source_high)
  retained_target_low:bool = compare.ge(st,retained_complex_first)
  retained_target_high:bool = compare.le(st,retained_complex_last)
  retained_target_complex:bool = bool.and(retained_target_low,retained_target_high)
  retained_source:bool = bool.or(source_pair,retained_source_complex)
  retained_pair:bool = bool.and(retained_source,retained_target_complex)
  pair:bool = bool.or(legacy_pair,retained_pair)
'''),
('normalization_cast_real_gradient_layout_r47_v1', 'normalization_cast_high_r46_v1.hepta',
 b'  parent_type_real_parent:bool = bool.or(parent_type_half,parent_type_brain)\n',
 b'''  parent_type_half_parent:bool = bool.or(parent_type_half,parent_type_brain)
  parent_type_zero:u64 = const() {"value":0}
  parent_type_four:u64 = const() {"value":4}
  parent_type_float:bool = compare.eq(parent_type_parent_dtype,parent_type_zero)
  parent_type_double:bool = compare.eq(parent_type_parent_dtype,parent_type_four)
  parent_type_wide_parent:bool = bool.or(parent_type_float,parent_type_double)
  parent_type_real_parent:bool = bool.or(parent_type_half_parent,parent_type_wide_parent)
'''),
]
NATIVE_EDITS.append(('complex_command_refusal_v1', 'scan3920v1_28.hepta',
 b'''  branch cx90_view_allowed view_source(cx90_view_r,cx90_view_o,cx90_view_s,cx90_view_rec,cx90_view_at,cx90_view_op,cx90_view_mask,cx90_view_position,cx90_view_node) reject(cx90_view_o,cx90_view_s,cx90_view_at,cx90_view_op)
''', b'''  retained_clear_opcode:u64 = const() {"value":92}
  retained_clear_operation:bool = compare.eq(cx90_view_op,retained_clear_opcode)
  retained_clear_offset:u64 = const() {"value":16}
  retained_clear_at:u64 = int.add.wrap(cx90_view_rec,retained_clear_offset)
  retained_clear_gradient:u64 = call(cx90_view_r,retained_clear_at) {"function":"getr"}
  retained_clear_zero:u64 = const() {"value":0}
  retained_clear_absent:bool = compare.eq(retained_clear_gradient,retained_clear_zero)
  retained_clear_selected:bool = bool.and(retained_clear_operation,retained_clear_absent)
  branch retained_clear_selected cast_query_bound(cx90_view_r,cx90_view_o,cx90_view_s,cx90_view_rec,cx90_view_at,cx90_view_op,cx90_view_mask,cx90_view_position,cx90_view_node) retained_clear_previous(cx90_view_r,cx90_view_o,cx90_view_s,cx90_view_rec,cx90_view_at,cx90_view_op,cx90_view_mask,cx90_view_position,cx90_view_node,cx90_view_allowed)
block retained_clear_previous(rc_r:readbuf,rc_o:mutbuf,rc_s:mutbuf,rc_rec:u64,rc_at:u64,rc_op:u64,rc_mask:u64,rc_position:u64,rc_node:u64,rc_allowed:bool)
  branch rc_allowed view_source(rc_r,rc_o,rc_s,rc_rec,rc_at,rc_op,rc_mask,rc_position,rc_node) reject(rc_o,rc_s,rc_at,rc_op)
'''))
