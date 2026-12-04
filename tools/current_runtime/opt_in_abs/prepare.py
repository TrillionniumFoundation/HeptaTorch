#!/usr/bin/env python3
"""Project native sign-mask abs into the exact scoped #114 unary runtime."""
import argparse
import hashlib
from pathlib import Path
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent
PARENT_SOURCE = "f9141f13db1761f48275632477f31975a33ded7e5266656dfc6081b089616c18"
OLD = b"  branch rounding_rnd rounding_dtype(srnd,ornd,xrnd) square_route(srnd,ornd,xrnd)\n"
NEW = b'''  branch rounding_rnd rounding_dtype(srnd,ornd,xrnd) abs_route(srnd,ornd,xrnd)
block abs_route(sa:mutbuf,oa:u64,xa:u64)
  abs_code:u64 = const() {"value":26}
  is_abs:bool = compare.eq(oa,abs_code)
  branch is_abs rounding_dtype(sa,oa,xa) square_route(sa,oa,xa)
'''


def once(data, before, after):
    if data.count(before) != 1:
        raise ValueError("expected one exact projection site")
    return data.replace(before, after, 1)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--runtime-tools", type=Path, default=HERE.parent)
    parser.add_argument("--parent-source", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--expected-build", type=Path)
    args = parser.parse_args()
    raw = args.parent_source.read_bytes()
    if hashlib.sha256(raw).hexdigest() != PARENT_SOURCE:
        raise ValueError("unexpected exact #114 source")
    raw = once(raw, OLD, NEW)
    for width, bits in ((32, 0x7FFFFFFF), (64, 0x7FFFFFFFFFFFFFFF)):
        name = f"opt_in_round_or_frac_f{width}_word"
        call = f'  value:u64 = call(w,oe) {{"function":"{name}"}}\n'.encode()
        replacement = f'  value:u64 = call(w,oe) {{"function":"opt_in_word_abs_f{width}"}}\n'.encode()
        raw = once(raw, call, replacement)
        raw += f'''fn opt_in_word_abs_f{width}(w:u64,op:u64) -> (u64) effects(read,write,trap) entry(route)
block route(w:u64,op:u64)
  code:u64 = const() {{"value":26}}
  abs:bool = compare.eq(op,code)
  branch abs mask(w) previous(w,op)
block mask(wm:u64)
  signless:u64 = const() {{"value":{bits}}}
  out:u64 = bit.and(wm,signless)
  ret(out)
block previous(wp:u64,opp:u64)
  prior:u64 = call(wp,opp) {{"function":"{name}"}}
  ret(prior)
end
'''.encode()
    with tempfile.TemporaryDirectory(prefix="heptatorch-abs-") as temp:
        path = Path(temp) / "runtime.hepta"
        path.write_bytes(raw)
        command = [sys.executable, "-I", "-B", str(args.runtime_tools.resolve() / "partition.py"),
                   "--runtime", str(path), "--name", "typed-relu775-opt-in-f32-f64-abs",
                   "--prefix", "abs788", "--output", str(args.output)]
        if args.expected_build:
            command += ["--expected-build", str(args.expected_build)]
        subprocess.run(command, check=True)


if __name__ == "__main__":
    main()
