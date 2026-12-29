"""Exact HIA edits for the R53 gradient lifecycle candidate.

The active scanad3845_leaf/body/chain validators are not modified.  A separate
strict structural state predicate permits an existing gradient to remain bound
when a high-rank leaf's requires-grad flag is false.
"""
import re


def replace_once(source, old, new, label):
    if source.count(old) != 1:
        raise ValueError("exact unique edit required: " + label)
    return source.replace(old, new, 1)


def complex_clear_gate(source):
    old = "  branch cx90_selected complex_leaf_query_validate(vr,vo,vs,vc,va,vop,vm,vp,vn) original_view_selection(vr,vo,vs,vc,va,vop,vm,vp,vn,cvsel)\n"
    new = """  r53_clear_opcode:u64 = const() {"value":92}
  r53_clear_is_opcode:bool = compare.eq(vop,r53_clear_opcode)
  r53_clear_gradient_offset:u64 = const() {"value":16}
  r53_clear_gradient_at:u64 = int.add.wrap(vc,r53_clear_gradient_offset)
  r53_clear_gradient:u64 = call(vr,r53_clear_gradient_at) {"function":"getr"}
  r53_clear_zero:u64 = const() {"value":0}
  r53_clear_absent:bool = compare.eq(r53_clear_gradient,r53_clear_zero)
  r53_clear_selected:bool = bool.and(r53_clear_is_opcode,r53_clear_absent)
  r53_clear_or_requires:bool = bool.or(cx90_selected,r53_clear_selected)
  branch r53_clear_or_requires complex_leaf_query_validate(vr,vo,vs,vc,va,vop,vm,vp,vn) original_view_selection(vr,vo,vs,vc,va,vop,vm,vp,vn,cvsel)
"""
    return replace_once(source, old, new, "complex opcode 92 with a null gradient")


def structural_leaf_helper(original_leaf_body):
    source = replace_once(original_leaf_body,
                          "fn scanad3845_leaf_body(",
                          "fn gradient_leaf_state_r53_v1(",
                          "new structural helper name")
    source = replace_once(source,
                          "  v48:bool = compare.eq(v46,v47)\n",
                          "  v48:bool = compare.le(v46,v47)\n",
                          "requires-grad must be Boolean")
    source = replace_once(source,
                          "  branch v3 state(start_s,start_node) no()\n",
                          """  branch v3 r53_rank(start_s,start_node) no()
block r53_rank(r53_rank_s:mutbuf,r53_rank_node:u64)
  r53_rank_pointer:u64 = call(r53_rank_s,r53_rank_node) {"function":"dptr"}
  r53_rank_value:u64 = call(r53_rank_s,r53_rank_pointer) {"function":"r43_local_getw_alpha_f64_partition_r39_v1"}
  r53_rank_four:u64 = const() {"value":4}
  r53_rank_maximum:u64 = const() {"value":64}
  r53_rank_extended:bool = compare.gt(r53_rank_value,r53_rank_four)
  r53_rank_bounded:bool = compare.le(r53_rank_value,r53_rank_maximum)
  r53_rank_allowed:bool = bool.and(r53_rank_extended,r53_rank_bounded)
  branch r53_rank_allowed state(r53_rank_s,r53_rank_node) no()
""", "strict high-rank scope")
    source = replace_once(source,
                          "  v56:bool = bool.and(v43,v48)\n  v57:bool = bool.and(v56,v55)\n",
                          """  r53_view_epoch_offset:u64 = const() {"value":176}
  r53_view_epoch_at:u64 = int.add.wrap(v4,r53_view_epoch_offset)
  r53_view_epoch:u64 = call(state_s,r53_view_epoch_at) {"function":"r43_local_getw_alpha_f64_partition_r39_v1"}
  r53_retained_offset:u64 = const() {"value":296}
  r53_retained_at:u64 = int.add.wrap(v4,r53_retained_offset)
  r53_retained:u64 = call(state_s,r53_retained_at) {"function":"r43_local_getw_alpha_f64_partition_r39_v1"}
  r53_strict_fields:u64 = bit.or(r53_view_epoch,r53_retained)
  r53_strict:bool = compare.eq(r53_strict_fields,v5)
  v56:bool = bool.and(v43,v48)
  r53_leaf_fields:bool = bool.and(v56,r53_strict)
  v57:bool = bool.and(r53_leaf_fields,v55)
""", "preserve strict leaf epoch and retained fields")
    return source


QUERY_HELPER = """fn gradient_query_state_r53_v1(s:mutbuf,node:u64) -> (u64) effects(read,write,trap) entry(start)
block start(s:mutbuf,node:u64)
  leaf:u64 = call(s,node) {"function":"gradient_leaf_state_r53_v1"}
  one:u64 = const() {"value":1}
  accepted:bool = compare.eq(leaf,one)
  branch accepted yes() active(s,node)
block active(active_s:mutbuf,active_node:u64)
  chain:u64 = call(active_s,active_node) {"function":"scanad3845_chain"}
  ret(chain)
block yes()
  result:u64 = const() {"value":1}
  ret(result)
end
"""


def structural_entry(source, expected_function):
    header, rest = source.split("\n", 1)
    if not header.startswith("fn " + expected_function + "("):
        raise ValueError("unexpected entry function")
    match = re.search(r" entry\((\w+)\)$", header)
    if not match or not re.match(r"^fn \w+\(\w+:mutbuf,\w+:u64\)", header):
        raise ValueError("exact two-argument structural entry required")
    original_entry = match.group(1)
    header = header[:match.start()] + " entry(r53_state_entry)"
    header = re.sub(r"^(fn \w+)\([^)]*\)", r"\1(r53_state_s:mutbuf,r53_state_node:u64)", header, count=1)
    body = """block r53_state_entry(r53_state_s:mutbuf,r53_state_node:u64)
  r53_state_value:u64 = call(r53_state_s,r53_state_node) {"function":"gradient_leaf_state_r53_v1"}
  r53_state_one:u64 = const() {"value":1}
  r53_state_valid:bool = compare.eq(r53_state_value,r53_state_one)
  branch r53_state_valid r53_state_done() ORIGINAL(r53_state_s,r53_state_node)
block r53_state_done()
  r53_state_result:u64 = const() {"value":1}
  ret(r53_state_result)
""".replace("ORIGINAL(", original_entry + "(")
    return header + "\n" + body + rest


def lifecycle_query(source, function_name):
    old = '{"function":"scanad3845_chain"}'
    if old not in source or not source.startswith("fn " + function_name + "("):
        raise ValueError("expected lifecycle query call")
    return source.replace(old, '{"function":"gradient_query_state_r53_v1"}')


def lifecycle_binding_census(source):
    old = '  leaf_ok:u64 = call(vs,vi) {"function":"ranknmmad3128_leaf"}\n  valid_leaf:bool = compare.eq(leaf_ok,flag_one)\n'
    new = '''  leaf_ok:u64 = call(vs,vi) {"function":"ranknmmad3128_leaf"}
  r53_active_leaf:bool = compare.eq(leaf_ok,flag_one)
  r53_owner_state:u64 = call(vs,vi) {"function":"gradient_leaf_state_r53_v1"}
  r53_owner_valid:bool = compare.eq(r53_owner_state,flag_one)
  valid_leaf:bool = bool.or(r53_active_leaf,r53_owner_valid)
'''
    return replace_once(source, old, new, "shared-gradient owner census includes strict disabled leaves")


def half_flag_route(source):
    old = "  branch half90_selected half_requires_flag(select_s,select_handle,select_flag,select_node) half_original_complex(select_s,select_handle,select_flag,select_node,cx90_is_complex,a16)\n"
    new = "  branch half90_selected flag(select_s,select_handle,select_flag,select_node) half_original_complex(select_s,select_handle,select_flag,select_node,cx90_is_complex,a16)\n"
    source = replace_once(source, old, new, "high-rank half flags use complete integrated leaf validation")
    pattern = r"^block half_requires_flag\([^\n]*\n.*?(?=^block original_select\()"
    removed = re.findall(pattern, source, re.M | re.S)
    if len(removed) != 1 or len(re.findall(r"^block ", removed[0], re.M)) != 3:
        raise ValueError("exact obsolete half-flag blocks")
    source = source.replace(removed[0], "", 1)
    if any(name + "(" in source for name in ("half_requires_flag", "half_requires_validate", "half_requires_apply")):
        raise ValueError("old half-flag path still referenced")
    return source


def prepend_entry(source, label, blocks):
    header, rest = source.split("\n", 1)
    match = re.search(r" entry\((\w+)\)$", header)
    if not match or label in source:
        raise ValueError("unique complete entry required")
    original = match.group(1)
    header = header[:match.start()] + " entry(" + label + ")"
    entry = re.match(r"block " + re.escape(label) + r"\(([^)]*)\)\n", blocks)
    if not entry:
        raise ValueError("complete new entry declaration required")
    header = re.sub(r"^(fn \w+)\([^)]*\)", lambda match: match[1] + "(" + entry[1] + ")", header, count=1)
    return header + "\n" + blocks.replace("ORIGINAL(", original + "(") + rest


def clear_entry(source):
    return prepend_entry(source, "r53_clear_entry", """block r53_clear_entry(r53_s:mutbuf,r53_node:u64,r53_gradient:u64)
  r53_zero:u64 = const() {"value":0}
  r53_absent:bool = compare.eq(r53_gradient,r53_zero)
  branch r53_absent r53_clear_state(r53_s,r53_node,r53_gradient) ORIGINAL(r53_s,r53_node,r53_gradient)
block r53_clear_state(r53_cs:mutbuf,r53_cn:u64,r53_cg:u64)
  r53_valid:u64 = call(r53_cs,r53_cn) {"function":"gradient_leaf_state_r53_v1"}
  r53_one:u64 = const() {"value":1}
  r53_accepted:bool = compare.eq(r53_valid,r53_one)
  branch r53_accepted r53_clear_unbind(r53_cs,r53_cn) ORIGINAL(r53_cs,r53_cn,r53_cg)
block r53_clear_unbind(r53_us:mutbuf,r53_un:u64)
  r53_unbound:u64 = call(r53_us,r53_un) {"function":"scanad3845_unbind"}
  r53_uone:u64 = const() {"value":1}
  r53_uokay:bool = compare.eq(r53_unbound,r53_uone)
  branch r53_uokay r53_clear_collect(r53_us) r53_clear_failed()
block r53_clear_collect(r53_gs:mutbuf)
  r53_collected:u64 = call(r53_gs) {"function":"graph_collect"}
  ret(r53_collected)
block r53_clear_failed()
  r53_failed:u64 = const() {"value":0}
  ret(r53_failed)
""")


def public_entry(source):
    return prepend_entry(source, "r53_public_entry", """block r53_public_entry(r53_s:mutbuf,r53_handle:u64)
  r53_node:u64 = call(r53_s,r53_handle) {"function":"rankn_previous_public_node"}
  r53_zero:u64 = const() {"value":0}
  r53_live:bool = compare.ne(r53_node,r53_zero)
  branch r53_live r53_public_state(r53_s,r53_handle,r53_node) r53_public_missing()
block r53_public_state(r53_ps:mutbuf,r53_ph:u64,r53_pn:u64)
  r53_state:u64 = call(r53_ps,r53_pn) {"function":"gradient_leaf_state_r53_v1"}
  r53_one:u64 = const() {"value":1}
  r53_accepted:bool = compare.eq(r53_state,r53_one)
  branch r53_accepted r53_public_result(r53_pn) ORIGINAL(r53_ps,r53_ph)
block r53_public_result(r53_result:u64)
  ret(r53_result)
block r53_public_missing()
  r53_missing:u64 = const() {"value":0}
  ret(r53_missing)
""")


def release_entry(source):
    revised = prepend_entry(source, "r53_release_entry", """block r53_release_entry(r53_s:mutbuf,r53_node:u64)
  r53_state:u64 = call(r53_s,r53_node) {"function":"gradient_leaf_state_r53_v1"}
  r53_one:u64 = const() {"value":1}
  r53_accepted:bool = compare.eq(r53_state,r53_one)
  branch r53_accepted r53_release_owners(r53_s,r53_node) ORIGINAL(r53_s,r53_node)
block r53_release_owners(r53_os:mutbuf,r53_on:u64)
  r53_pointer:u64 = call(r53_os,r53_on) {"function":"dptr"}
  r53_public_offset:u64 = const() {"value":200}
  r53_public_at:u64 = int.add.wrap(r53_pointer,r53_public_offset)
  r53_public:u64 = call(r53_os,r53_public_at) {"function":"getw"}
  r53_incoming_offset:u64 = const() {"value":208}
  r53_incoming_at:u64 = int.add.wrap(r53_pointer,r53_incoming_offset)
  r53_incoming:u64 = call(r53_os,r53_incoming_at) {"function":"getw"}
  r53_owners:u64 = bit.or(r53_public,r53_incoming)
  r53_zero:u64 = const() {"value":0}
  r53_unowned:bool = compare.eq(r53_owners,r53_zero)
  branch r53_unowned r53_release_ordered(r53_os,r53_on) ORIGINAL(r53_os,r53_on)
block r53_release_ordered(r53_rs:mutbuf,r53_rn:u64)
  r53_released:u64 = call(r53_rs,r53_rn) {"function":"tb221_graph_node_release_ordered"}
  ret(r53_released)
""")
    return revised.replace('{"function":"getw"}',
                           '{"function":"r43_local_getw_scan3920v1_04"}')


def row_release_entry(source):
    revised = release_entry(source)
    return replace_once(revised,
                        '{"function":"tb221_graph_node_release_ordered"}',
                        '{"function":"scanad3845_row_release"}',
                        "strict unowned leaf storage release")


def scalar_disabled_seed(source):
    old = "  branch h50_oplain untracked_shape(h50_os,h50_oh,h50_osh,h50_or,h50_on,h50_oseed) previous(h50_os,h50_oh,h50_osh,h50_or)\n"
    new = """  branch h50_oplain untracked_shape(h50_os,h50_oh,h50_osh,h50_or,h50_on,h50_oseed) r53_scalar_seed(h50_os,h50_oh,h50_osh,h50_or,h50_on,h50_oseed)
block r53_scalar_seed(r53_ss:mutbuf,r53_sh:u64,r53_ssh:u64,r53_sr:u64,r53_sn:u64,r53_sseed:u64)
  r53_seed_pointer:u64 = call(r53_ss,r53_sseed) {"function":"dptr"}
  r53_seed_rank:u64 = call(r53_ss,r53_seed_pointer) {"function":"r43_local_getw_scan3920v1_21"}
  r53_seed_zero:u64 = const() {"value":0}
  r53_seed_scalar:bool = compare.eq(r53_seed_rank,r53_seed_zero)
  branch r53_seed_scalar r53_scalar_validate(r53_ss,r53_sh,r53_ssh,r53_sr,r53_sn,r53_sseed) previous(r53_ss,r53_sh,r53_ssh,r53_sr)
block r53_scalar_validate(r53_vs:mutbuf,r53_vh:u64,r53_vsh:u64,r53_vr:u64,r53_vn:u64,r53_vseed:u64)
  r53_seed_valid:u64 = call(r53_vs,r53_vseed) {"function":"rankn_descriptor_valid"}
  r53_seed_one:u64 = const() {"value":1}
  r53_seed_accepted:bool = compare.eq(r53_seed_valid,r53_seed_one)
  branch r53_seed_accepted untracked_shape(r53_vs,r53_vh,r53_vsh,r53_vr,r53_vn,r53_vseed) previous(r53_vs,r53_vh,r53_vsh,r53_vr)
"""
    return replace_once(source, old, new, "validated scalar seed retains disabled-backward error 12")


def inline_straightline(source, callee, replacements=None):
    """Inline an exact one-block original callee, preserving its complete body."""
    match = re.fullmatch(r'fn (\w+)\(([^\n]*)\) -> \((\w+)\) effects\([^\n]*\) entry\((\w+)\)\nblock \4\(([^\n]*)\)\n((?:  \w+:\w+ = [^\n]+\n)+)  ret\((\w+)\)\nend\n', callee)
    if not match or match[2] != match[5]:
        raise ValueError("exact straight-line HIA callee required")
    name, parameters, result_type, _, _, body, result = match.groups()
    parameters = [item.split(":")[0] for item in parameters.split(",") if item]
    declarations = re.findall(r'^  (\w+):\w+ = ', body, re.M)
    if declarations[-1] != result:
        raise ValueError("single final SSA return required")
    for old, new in (replacements or {}).items():
        body = body.replace('{"function":"' + old + '"}', '{"function":"' + new + '"}')
    pattern = r'^  (\w+):' + result_type + r' = call\(([^\n()]*)\) \{"function":"' + name + r'"\}\n'
    calls = list(re.finditer(pattern, source, re.M))
    if not calls:
        raise ValueError("expected exact inline call")
    for number, call in reversed(list(enumerate(calls))):
        arguments = call[2].split(",") if call[2] else []
        if len(arguments) != len(parameters):
            raise ValueError("inline argument arity")
        prefix = "r53_inline_" + name + "_" + str(number) + "_"
        if prefix in source:
            raise ValueError("unique inline SSA namespace")
        rename = dict(zip(parameters, arguments))
        rename.update({value: prefix + value for value in declarations})
        rename[result] = call[1]
        expanded = re.sub(r'\b\w+\b', lambda token: rename.get(token[0], token[0]), body)
        source = source[:call.start()] + expanded + source[call.end():]
    return source, len(calls)

