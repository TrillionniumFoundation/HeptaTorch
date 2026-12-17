#!/usr/bin/env python3
"""One direct dense F64 seed-copy version wrapper; preserve the old seed whole."""
import hashlib
import re

PARENT = 'd4f5fc7d5729fd8928d3ebf955eae970a51a0ebc7a8037ac1ddc8792ff47ed53'
ORIGINAL = 'f64ad_seed'
ALIAS = 'f64seedversion_original_seed'

WRAPPER = '''fn f64ad_seed(start_s:mutbuf,start_target:u64,start_seed:u64) -> (u64) effects(read,write,trap) entry(start)
block start(start_s:mutbuf,start_target:u64,start_seed:u64)
  v1:u64 = call(start_s,start_target,start_seed) {"function":"f64seedversion_original_seed"}
  v2:u64 = const() {"value":0}
  v3:bool = compare.ne(v1,v2)
  branch v3 kind(start_s,start_target,v1) zero()
block kind(kind_s:mutbuf,kind_target:u64,kind_result:u64)
  v4:u64 = call(kind_s,kind_target) {"function":"dptr"}
  v5:u64 = const() {"value":40}
  v6:u64 = int.add.wrap(v4,v5)
  v7:u64 = call(kind_s,v6) {"function":"getw"}
  v8:u64 = const() {"value":0}
  v9:bool = compare.eq(v7,v8)
  branch v9 layout(kind_s,kind_target,kind_result) done(kind_result)
block layout(layout_s:mutbuf,layout_target:u64,layout_result:u64)
  v10:u64 = call(layout_s,layout_target) {"function":"is_dense"}
  v11:u64 = const() {"value":1}
  v12:bool = compare.eq(v10,v11)
  branch v12 bump(layout_s,layout_result) done(layout_result)
block bump(bump_s:mutbuf,bump_result:u64)
  v13:u64 = call(bump_s,bump_result) {"function":"bump_version"}
  v14:u64 = const() {"value":1}
  v15:bool = compare.eq(v13,v14)
  branch v15 done(bump_result) zero()
block done(done_result:u64)
  ret(done_result)
block zero()
  v16:u64 = const() {"value":0}
  ret(v16)
end
'''


def need(ok, message):
    if not ok:
        raise ValueError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def functions(raw):
    found = list(re.finditer(rb'^fn ([A-Za-z_][A-Za-z_0-9]*)\([^\n]*\n[\s\S]*?^end\n', raw, re.M))
    result = {match[1].decode():match[0] for match in found}
    need(len(result) == len(found) == len(re.findall(rb'^fn ', raw, re.M)), 'complete unique HIA function census')
    return result


def rename(body, old, new):
    a, b = ('fn '+old+'(').encode(), ('fn '+new+'(').encode()
    need(body.count(a) == 1 and b not in body, 'one declaration-only full-body alias inverse')
    return body.replace(a, b, 1)


def generate(parent):
    need(sha(parent) == PARENT, 'fixed actual common2711 source')
    old = functions(parent)
    need(len(old) == 2711 and ALIAS not in old, 'complete parent and new private alias')
    original = old[ORIGINAL]
    alias = rename(original, ORIGINAL, ALIAS)
    need(rename(alias, ALIAS, ORIGINAL) == original, 'every original seed byte retained')
    wrapper = WRAPPER.encode()
    kernels = wrapper + alias
    need(set(functions(kernels)) == {ORIGINAL, ALIAS}, 'one replacement and one whole alias')
    return kernels, dict(schema='heptatorch.f64-leaf-seed-version.emission.v1',
        parent_sha256=PARENT, functions=2712, replaced_function=ORIGINAL, added_alias=ALIAS,
        old_body_sha256=sha(original), alias_body_sha256=sha(alias), wrapper_sha256=sha(wrapper),
        kernels_sha256=sha(kernels), whole_original_seed_declaration_inverse=True,
        operation_discriminator_offset=40, direct_leaf_operation=0,
        non_overlapping_dense_classifier='is_dense', mutation='bump_version',
        explicit_and_implicit_direct_seed_paths_covered=True,
        nondense_and_nonleaf_seed_versions_preserved=True,
        geometry_dtype_admission_and_existing_accumulation_bodies_unchanged=True,
        new_public_opcode=False, native_executed=False, numerical_qualification_granted=False)
