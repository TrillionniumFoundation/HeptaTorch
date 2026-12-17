"""Derive complete typed mutation bodies while retaining every original check."""
import hashlib
from pathlib import Path
import re

HERE = Path(__file__).resolve().parent
ORIGINAL_KERNEL_SHA = "209c9c29fcbf30998b89c5ab36f8ba20badeb9e932fcf77e918811953e9987d6"
ORIGINAL = HERE.parent / "rankn_inplace_not_v1/kernel.hepta"
FUNCTION = re.compile(rb"^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\n[\s\S]*?^end\n", re.M)


def need(value, message):
    if not value:
        raise ValueError(message)


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def functions(raw):
    rows = list(FUNCTION.finditer(raw))
    result = {row[1].decode(): row[0] for row in rows}
    need(len(rows) == len(result) == len(re.findall(rb"^fn ", raw, re.M)), "complete unique function bodies")
    return result


def specialize(raw, edits):
    effective = raw
    for before, after, count in edits:
        a, b = before.encode(), after.encode()
        need(effective.count(a) == count and b not in effective, "one complete explicit native specialization")
        effective = effective.replace(a, b)
    inverse = effective
    for before, after, count in reversed(edits):
        a, b = before.encode(), after.encode()
        need(inverse.count(b) == count, "exact whole native inverse cardinality")
        inverse = inverse.replace(b, a)
    need(inverse == raw, "every original native body byte restored")
    return effective, dict(original=identity(raw), effective=identity(effective),
        complete_original_inverse=True, edits=[dict(before=a, after=b, occurrences=n) for a, b, n in edits])


def generate(parent):
    original = ORIGINAL.read_bytes()
    need(identity(original)["sha256"] == ORIGINAL_KERNEL_SHA, "complete original Bool/I64 source")
    old, actual = functions(original), functions(parent)
    for name in ("rankn_inplace_not_visit", "rankn_inplace_not_tensor"):
        need(actual.get(name) == old[name], "actual parent contains the entire original mutation body")
    old_value = '''  zero_word:u64 = const() {"value":0}
  one_word:u64 = const() {"value":1}
  two:u64 = const() {"value":2}
  all_bits:u64 = const() {"value":18446744073709551615}
  is_zero:bool = compare.eq(word,zero_word)
  logical:u64 = select(is_zero,one_word,zero_word)
  bitwise:u64 = bit.xor(word,all_bits)
  integer:bool = compare.eq(ld_dtype,two)
  bitwise_action:bool = compare.eq(ld_action,two)
  integral_bitwise:bool = bool.and(integer,bitwise_action)
  result:u64 = select(integral_bitwise,bitwise,logical)
'''
    new_value = '''  zero_word:u64 = const() {"value":0}
  result:u64 = call(word,ld_dtype) {"function":"rankn_inplace_logical_float_value"}
'''
    visit, visit_inverse = specialize(old["rankn_inplace_not_visit"], (
        ("fn rankn_inplace_not_visit(", "fn rankn_inplace_logical_float_visit(", 1),
        (old_value, new_value, 1),
    ))
    old_admit = '''  one:u64 = const() {"value":1}
  two:u64 = const() {"value":2}
  bool_dtype:bool = compare.eq(dtype,one)
  i64_dtype:bool = compare.eq(dtype,two)
  admitted:bool = bool.or(bool_dtype,i64_dtype)
'''
    new_admit = '''  zero_dtype:u64 = const() {"value":0}
  four:u64 = const() {"value":4}
  five:u64 = const() {"value":5}
  six:u64 = const() {"value":6}
  one_action:u64 = const() {"value":1}
  f32_dtype:bool = compare.eq(dtype,zero_dtype)
  f64_dtype:bool = compare.eq(dtype,four)
  f16_dtype:bool = compare.eq(dtype,five)
  bf16_dtype:bool = compare.eq(dtype,six)
  wide_dtype:bool = bool.or(f32_dtype,f64_dtype)
  half_dtype:bool = bool.or(f16_dtype,bf16_dtype)
  float_dtype:bool = bool.or(wide_dtype,half_dtype)
  logical_action:bool = compare.eq(action,one_action)
  admitted:bool = bool.and(float_dtype,logical_action)
'''
    tensor, tensor_inverse = specialize(old["rankn_inplace_not_tensor"], (
        ("fn rankn_inplace_not_tensor(", "fn rankn_inplace_logical_float_tensor(", 1),
        (old_admit, new_admit, 1),
        ('{"function":"rankn_inplace_not_visit"}', '{"function":"rankn_inplace_logical_float_visit"}', 2),
    ))
    algorithm = (HERE / "algorithms.hepta").read_bytes()
    need(set(functions(algorithm)) == {"rankn_inplace_logical_float_value"}, "one whole floating truth kernel")
    generated = {**functions(algorithm), **functions(visit), **functions(tensor)}
    need(len(generated) == 3 and set(generated).isdisjoint(actual), "three distinct complete native functions")
    need(ORIGINAL.read_bytes() == original, "entire original mutation source unchanged")
    return generated, dict(original_kernel=identity(original), complete_original_visit_inverse=visit_inverse,
        complete_original_tensor_inverse=tensor_inverse, original_address_preflight_unchanged=True,
        original_version_overlap_noad_and_transaction_checks_unchanged=True,
        dtype_codes=[0, 4, 5, 6], admitted_action=1, native_executed=False)
