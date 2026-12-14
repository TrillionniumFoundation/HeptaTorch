#!/usr/bin/env python3
"""Explicit opcode214 scope: original empty views and aliased seeds only."""
SCOPE="empty_alias214"
OPCODE=214
NEW_INDICES=(9,10,21,22)
FUNCTIONS = 2043
SOURCE_SHA = "d2dcab4179fcd712bcffe687687920227e40cc482f738e9a5e70043dc639518b"
NATIVE_SHA = "0fb77e7ed6e2f275782da4ccffc0aa83522c798171a8069f72bc188527e0b6fd"
BUILD_READER = "tests/typed_backward_combined_v1/build_binding.py"
BUILD_READER_SHA = "e1a415409fe79cf39254e6e8ec4d66ff7933136d7487ebc94603be98f75cfe18"

def project(spec,reference):
 import integer_geometry_v2 as geometry
 need=geometry.need
 need(spec["index"] in NEW_INDICES and spec["implementation_domain"]=="unsupported","only four newly qualified original recipes")
 need(spec["operation"]=="typed_view_seeded_vjp","original explicit seeded VJP")
 base,view,seed=spec["base"],spec["view"],spec["seed"]
 base_raw,base_addresses=geometry.validate_descriptor(base,"additional whole base")
 seed_raw,seed_addresses=geometry.validate_descriptor(seed,"additional whole seed")
 view_addresses=geometry.checked_layout(view["shape"],view["strides"],2*view["storage_offset_elements"],2,len(base_raw),"additional view")
 need(5<=len(base["shape"])<=64 and 5<=len(view["shape"])<=64 and geometry.contiguous(base["shape"],base["strides"]),"bounded original contiguous base")
 need(0<len(base_addresses)<=262144 and len(set(base_addresses))==len(base_addresses),"complete injective base")
 need(base["dtype"]==seed["dtype"] and seed["shape"]==view["shape"] and len(seed_addresses)==len(view_addresses),"exact original dtype and shape")
 need(len(set(view_addresses))==len(view_addresses),"injective or empty new view")
 if spec["kind"]=="empty_view":
  need(spec["index"] in (9,21) and not view_addresses and not seed_addresses and spec["seed_alias"] is False,"both original empty-view recipes")
 elif spec["kind"]=="seed_alias":
  need(spec["index"] in (10,22) and spec["seed_alias"] is True and base_raw==seed_raw and seed_addresses==view_addresses,"both original readonly shared-storage seed recipes")
 else:raise AssertionError("scope214 admits no other new recipe")
 positions={address:i for i,address in enumerate(base_addresses)}
 need(all(address in positions for address in view_addresses),"complete view containment at absolute base byte offsets")
 result=bytearray(2*len(base_addresses));selected=[]
 for address,seed_address in zip(view_addresses,seed_addresses):
  i=positions[address];result[2*i:2*i+2]=seed_raw[seed_address:seed_address+2];selected.append(i)
 selected_set=set(selected)
 return dict(base_logical_addresses_bytes=base_addresses,view_logical_addresses_bytes=view_addresses,seed_logical_addresses_bytes=seed_addresses,base_storage_offset_bytes=2*base["storage_offset_elements"],selected_base_logical_indices=selected,zero_base_logical_indices=[i for i in range(len(base_addresses)) if i not in selected_set],numerical_expected=bytes(result).hex(),expected_dtype=geometry.DTYPE_NAMES[base["dtype"]],expected_shape=base["shape"],normalized_export_strides=geometry.canonical_strides(base["shape"]),scope="opcode214 empty positive-zero result or immutable aliased-seed exact words",floating_point_arithmetic_used=False,original_implementation_label=spec["implementation_domain"])
