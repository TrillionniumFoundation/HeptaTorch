"""Use the complete public descriptor validator at the external seed entry.

The internal gradient validator and ownership census remain unchanged. Only
the explicit external seed entry changes; non-F64 dispatch is unchanged.
"""
import hashlib
from pathlib import Path


def transform(definitions):
    name = "r41_rankn_external_seed_valid"
    before = definitions[name]
    expected = "0cc0d804f79cb73215e636a8ee5a911847c2c8fbaccfe6d1006ebca33c1c2cf3"
    if hashlib.sha256(before.encode("ascii")).hexdigest() != expected:
        raise ValueError("exact original v13b external seed validator required")
    after = Path(__file__).with_name("external-seed-alias.hepta").read_text("ascii")
    if not after.startswith("fn " + name + "(") or after.count("\nend\n") != 1:
        raise ValueError("one complete replacement external seed function")
    out = dict(definitions)
    out[name] = after
    capture = "stridedretain60025_capture"
    needle = '''block incoming(incoming_s:mutbuf,incoming_view:u64,incoming_incoming:u64)
  v7:u64 = call(incoming_s,incoming_incoming) {"function":"strided60015_gradient_structure"}
  v8:u64 = call(incoming_s,incoming_view,incoming_incoming) {"function":"strided60015_shape_equal"}'''
    replacement = '''block incoming(r41_capture_s:mutbuf,r41_capture_view:u64,r41_capture_incoming:u64)
  r41_internal:u64 = call(r41_capture_s,r41_capture_incoming) {"function":"strided60015_gradient_structure"}
  r41_one:u64 = const() {"value":1}
  r41_internal_ok:bool = compare.eq(r41_internal,r41_one)
  branch r41_internal_ok incoming_shape(r41_capture_s,r41_capture_view,r41_capture_incoming,r41_internal) incoming_external(r41_capture_s,r41_capture_view,r41_capture_incoming)
block incoming_external(es:mutbuf,ev:u64,ei:u64)
  ez:u64 = const() {"value":0}
  ec:u64 = call(es,ei,ez) {"function":"r41_rankn_external_seed_valid"}
  jump incoming_shape(es,ev,ei,ec)
block incoming_shape(incoming_s:mutbuf,incoming_view:u64,incoming_incoming:u64,v7:u64)
  v8:u64 = call(incoming_s,incoming_view,incoming_incoming) {"function":"strided60015_shape_equal"}'''
    if out[capture].count(needle) != 1:
        raise ValueError("one complete original capture admission block")
    out[capture] = out[capture].replace(needle, replacement)
    if out[capture].replace(replacement, needle) != definitions[capture]:
        raise ValueError("complete capture function inverse")
    if set(out) != set(definitions):
        raise ValueError("external seed patch cannot add or remove functions")
    return out
