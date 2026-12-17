"""Complete native unary specializations with byte-for-byte parent inverses."""
import re

PREFIX = "rankn_logical_not_"


def need(condition, message):
    if not condition:
        raise ValueError(message)


def tokens(raw, mapping):
    return re.sub(rb"\b[A-Za-z_][A-Za-z0-9_]*\b", lambda match: mapping.get(match[0].decode(), match[0].decode()).encode(), raw)


def rewrite(original, mapping, changes=()):
    need(len(set(mapping.values())) == len(mapping), "bijective native token substitution")
    current = tokens(original, mapping)
    for before, after in changes:
        need(current.count(before) == 1, "one complete native substitution site")
        current = current.replace(before, after, 1)
    inverse = current
    for before, after in reversed(changes):
        need(inverse.count(after) == 1, "one complete native inverse site")
        inverse = inverse.replace(after, before, 1)
    inverse = tokens(inverse, {value: key for key, value in mapping.items()})
    need(inverse == original, "every byte of the complete native template restores")
    return current


RIGHT_LOOKUP = b'''  branch left_found right_lookup(ll_r,ll_o,ll_s,ll_rec,ll_at,ll_action,startnode,left) failed(ll_s,ll_o,ll_at)
block right_lookup(rl_r:readbuf,rl_o:mutbuf,rl_s:mutbuf,rl_rec:u64,rl_at:u64,rl_action:u64,rl_startnode:u64,rl_left:u64)
  right_field:u64 = const() {"value":32}
  right_at:u64 = int.add.wrap(rl_rec,right_field)
  right_handle:u64 = call(rl_r,right_at) {"function":"getr"}
  right:u64 = call(rl_s,right_handle) {"function":"rankn_lookup"}
  rl_zero:u64 = const() {"value":0}
  right_found:bool = compare.ne(right,rl_zero)
  branch right_found binary(rl_o,rl_s,rl_at,rl_action,rl_startnode,rl_left,right) failed(rl_s,rl_o,rl_at)
'''
UNARY_LOOKUP = b'''  branch left_found binary(ll_o,ll_s,ll_at,ll_action,startnode,left,left) failed(ll_s,ll_o,ll_at)
'''
RESERVED32 = b'''  field32:u64 = const() {"value":32}
  at32:u64 = int.add.wrap(re_rec,field32)
  reserved32:u64 = call(re_r,at32) {"function":"getr"}
  field40:u64 = const() {"value":40}'''


def recipes():
    return [
        ("rankn_logical_binary_common_tensor", PREFIX + "common_tensor",
         {"rankn_logical_binary_fill": PREFIX + "fill"}, []),
        ("rankn_logical_binary_fill", PREFIX + "fill", {"rankn_logical_binary_value": PREFIX + "value"}, []),
        ("rankn_logical_binary_emit_response", PREFIX + "emit_response", {},
         [(b'{"value":60024}', b'{"value":60026}')]),
        ("rankn_logical_binary_command", PREFIX + "command",
         {"rankn_logical_binary_tensor": PREFIX + "common_tensor",
          "rankn_logical_binary_emit_response": PREFIX + "emit_response", "ac_three": "ac_ceiling"},
         [(b'ac_ceiling:u64 = const() {"value":3}', b'ac_ceiling:u64 = const() {"value":1}'),
          (b'  field40:u64 = const() {"value":40}', RESERVED32),
          (b'  all_reserved:u64 = bit.or(lower,reserved56)',
           b'  high_reserved:u64 = bit.or(lower,reserved56)\n  all_reserved:u64 = bit.or(reserved32,high_reserved)'),
          (RIGHT_LOOKUP, UNARY_LOOKUP)]),
    ]


def specialize(functions):
    return {new: rewrite(functions[old], {old: new, **mapping}, changes)
            for old, new, mapping, changes in recipes()}


def wrapper(previous):
    return rewrite(previous, {
        "rankn_logical_binary_command": PREFIX + "command",
        "rankn_logical_binary_previous_command": PREFIX + "previous_command",
    }, [(b'{"value":60024}', b'{"value":60026}')])
