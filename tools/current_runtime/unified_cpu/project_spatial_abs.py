#!/usr/bin/env python3
"""Compose the exact scoped #118 abs word kernels into the #121 spatial image."""
import argparse
import hashlib
from pathlib import Path
import re

PARENT = "ae87d68f5696a718032bdbca28e040bd27fea155f2d14db68ccdbb1bfdd50eb5"
OLD = b"  branch uc_rounds unified_round_dtype(uc_sr,uc_orr,uc_xr,uc_is32r) unified_f32_only(uc_sr,uc_orr,uc_xr,uc_is32r)\n"
NEW = b'''  unified_abs_code:u64 = const() {"value":26}
  unified_abs_selected:bool = compare.eq(uc_orr,unified_abs_code)
  unified_round_or_abs:bool = bool.or(uc_rounds,unified_abs_selected)
  branch unified_round_or_abs unified_round_dtype(uc_sr,uc_orr,uc_xr,uc_is32r) unified_f32_only(uc_sr,uc_orr,uc_xr,uc_is32r)
'''
QUIET = b"  q:u64 = bit.or(wq,quiet_mask)\n  ret(q)\n"
PRESERVE = b'''  q:u64 = bit.or(wq,quiet_mask)
  trunc_op:u64 = const() {"value":19}
  preserve:bool = compare.eq(oq,trunc_op)
  nan_result:u64 = select(preserve,wq,q)
  ret(nan_result)
'''


def replace_once(data, before, after):
    if data.count(before) != 1:
        raise ValueError("expected one exact native edit site")
    return data.replace(before, after, 1)


def body(data, name):
    hits = list(re.finditer(rb"^fn " + name.encode() + rb"\(", data, re.M))
    if len(hits) != 1:
        raise ValueError("expected one exact native function: " + name)
    start = hits[0].start()
    return data[start:data.index(b"\nend\n", start) + 5]


def project(raw, profile, add_abs):
    if hashlib.sha256(raw).hexdigest() != PARENT:
        raise ValueError("wrong exact #121 spatial + axis source")
    if profile == "preserve":
        old_word = body(raw, "opt_in_round_f64_word")
        raw = replace_once(raw, old_word, replace_once(old_word, QUIET, PRESERVE))
    elif profile != "quiet":
        raise ValueError("requires an explicit F64 trunc sNaN profile")
    if not add_abs:
        return raw
    entry = body(raw, "unary")
    raw = replace_once(raw, entry, replace_once(entry, OLD, NEW))
    for width, mask in ((32, 0x7fffffff), (64, 0x7fffffffffffffff)):
        old = f"opt_in_round_or_frac_f{width}_word"
        name = f"opt_in_word_abs_f{width}"
        caller = body(raw, f"opt_in_round_f{width}")
        at = f'  value:u64 = call(w,oe) {{"function":"{old}"}}\n'.encode()
        to = f'  value:u64 = call(w,oe) {{"function":"{name}"}}\n'.encode()
        raw = replace_once(raw, caller, replace_once(caller, at, to))
        raw += f'''fn {name}(w:u64,op:u64) -> (u64) effects(read,write,trap) entry(route)
block route(w:u64,op:u64)
  code:u64 = const() {{"value":26}}
  abs:bool = compare.eq(op,code)
  branch abs mask(w) previous(w,op)
block mask(wm:u64)
  signless:u64 = const() {{"value":{mask}}}
  out:u64 = bit.and(wm,signless)
  ret(out)
block previous(wp:u64,opp:u64)
  prior:u64 = call(wp,opp) {{"function":"{old}"}}
  ret(prior)
end
'''.encode()
    return raw


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--source", type=Path, required=True)
    p.add_argument("--output", type=Path, required=True)
    p.add_argument("--f64-trunc-snan", choices=("quiet", "preserve"), required=True)
    p.add_argument("--no-abs", action="store_true")
    a = p.parse_args()
    result = project(a.source.read_bytes(), a.f64_trunc_snan, not a.no_abs)
    with a.output.open("xb") as out:
        out.write(result)
    print(hashlib.sha256(result).hexdigest())


if __name__ == "__main__":
    main()
