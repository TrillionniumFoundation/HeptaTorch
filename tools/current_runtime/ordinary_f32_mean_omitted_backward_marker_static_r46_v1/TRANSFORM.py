"""One functional repair: validate only the legitimate omitted-Mean metadata marker.
The common original-dimension validator and every stored descriptor word are unchanged.
"""
import hashlib
TARGET="sd_validate_metadata"
OWNER="scan3920v1_02"
BEFORE_PIN={"bytes":9073,"sha256":"a2d5df5c35dee6baba22f55eb9a8c1efdd3805214a5965b02dc92b6e2861df16"}
AFTER_PIN={"bytes":10948,"sha256":"9167c25018bb5d889ca70d2a861e37d00f3c3171b22b1c2351a938d93a2055a0"}
BEFORE_BLOCK="block b4(v35:mutbuf,v36:u64,v37:u64,v38:u64,v39:u64,v40:u64,v41:u64)\n  v44:u64 = const() {\"value\":184}\n  v45:u64 = int.add.wrap(v37,v44)\n  v46:u64 = call(v35,v45) {\"function\":\"r43_local_getw_scan3920v1_02\"}\n  v47:u64 = call(v35,v38,v46,v39,v41) {\"function\":\"sd_validate_original_dimensions\"}\n  v48:u64 = const() {\"value\":0}\n  v49:bool = compare.eq(v47,v48)\n  branch v49 b5() b6(v35,v36,v37,v38,v39,v40,v41)"
AFTER_BLOCK="block b4(v35:mutbuf,v36:u64,v37:u64,v38:u64,v39:u64,v40:u64,v41:u64)\n  v44:u64 = const() {\"value\":184}\n  v45:u64 = int.add.wrap(v37,v44)\n  v46:u64 = call(v35,v45) {\"function\":\"r43_local_getw_scan3920v1_02\"}\n  r46_mean_marker_bit:u64 = const() {\"value\":72057594037927936}\n  r46_mean_marker_value:u64 = bit.and(v46,r46_mean_marker_bit)\n  r46_mean_marker_zero:u64 = const() {\"value\":0}\n  r46_mean_marker_present:bool = compare.ne(r46_mean_marker_value,r46_mean_marker_zero)\n  branch r46_mean_marker_present r46_mean_marker_validate(v35,v36,v37,v38,v39,v40,v41,v46) r46_original_dimensions_validate(v35,v36,v37,v38,v39,v40,v41,v46)\nblock r46_mean_marker_validate(r46_mm_s:mutbuf,r46_mm_node:u64,r46_mm_ptr:u64,r46_mm_rank:u64,r46_mm_mask:u64,r46_mm_keep:u64,r46_mm_implicit:u64,r46_mm_word:u64)\n  r46_mm_kind_offset:u64 = const() {\"value\":40}\n  r46_mm_kind_address:u64 = int.add.wrap(r46_mm_ptr,r46_mm_kind_offset)\n  r46_mm_kind:u64 = call(r46_mm_s,r46_mm_kind_address) {\"function\":\"r43_local_getw_scan3920v1_02\"}\n  r46_mm_mean_kind:u64 = const() {\"value\":63324}\n  r46_mm_is_mean:bool = compare.eq(r46_mm_kind,r46_mm_mean_kind)\n  r46_mm_prefix_mask:u64 = const() {\"value\":18446744073709027328}\n  r46_mm_prefix:u64 = bit.and(r46_mm_word,r46_mm_prefix_mask)\n  r46_mm_legal_prefix:u64 = const() {\"value\":72057594049462272}\n  r46_mm_is_omitted:bool = compare.eq(r46_mm_prefix,r46_mm_legal_prefix)\n  r46_mm_allowed:bool = bool.and(r46_mm_is_mean,r46_mm_is_omitted)\n  r46_mm_clear_marker:u64 = const() {\"value\":18374686479671623679}\n  r46_mm_unmarked:u64 = bit.and(r46_mm_word,r46_mm_clear_marker)\n  r46_mm_validate_word:u64 = select(r46_mm_allowed,r46_mm_unmarked,r46_mm_word)\n  jump r46_original_dimensions_validate(r46_mm_s,r46_mm_node,r46_mm_ptr,r46_mm_rank,r46_mm_mask,r46_mm_keep,r46_mm_implicit,r46_mm_validate_word)\nblock r46_original_dimensions_validate(r46_dv_s:mutbuf,r46_dv_node:u64,r46_dv_ptr:u64,r46_dv_rank:u64,r46_dv_mask:u64,r46_dv_keep:u64,r46_dv_implicit:u64,r46_dv_word:u64)\n  v47:u64 = call(r46_dv_s,r46_dv_rank,r46_dv_word,r46_dv_mask,r46_dv_implicit) {\"function\":\"sd_validate_original_dimensions\"}\n  v48:u64 = const() {\"value\":0}\n  v49:bool = compare.eq(v47,v48)\n  branch v49 b5() b6(r46_dv_s,r46_dv_node,r46_dv_ptr,r46_dv_rank,r46_dv_mask,r46_dv_keep,r46_dv_implicit)"
def pin(raw):return {"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest()}
def transform(raw):
 assert pin(raw)==BEFORE_PIN
 b=BEFORE_BLOCK.encode();a=AFTER_BLOCK.encode()
 assert raw.count(b)==1
 out=raw.replace(b,a)
 assert pin(out)==AFTER_PIN and out.count(a)==1
 assert out.replace(a,b)==raw
 return out
def inverse(raw):
 assert pin(raw)==AFTER_PIN
 b=BEFORE_BLOCK.encode();a=AFTER_BLOCK.encode()
 assert raw.count(a)==1
 out=raw.replace(a,b)
 assert pin(out)==BEFORE_PIN and transform(out)==raw
 return out
