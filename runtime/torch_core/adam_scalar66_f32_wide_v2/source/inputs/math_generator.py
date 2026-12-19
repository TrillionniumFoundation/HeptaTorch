#!/usr/bin/env python3
"""Generate an integer-only HIA enclosure for binary64 beta**u32_step."""
import argparse, hashlib, json
from pathlib import Path
TOP = 1 << 63
ONE = 0x3ff0000000000000
REQUEST = int.from_bytes(b'HTPOW192', 'little')
RESPONSE = int.from_bytes(b'HTPW192R', 'little')

class Fn:
    def __init__(self, name, types, results=('u64',), effects='read,write,trap'):
        self.name, self.i, self.lines = name, 0, []
        self.start = [self.var() for _ in types]
        params = ','.join(v + ':' + t for v, t in zip(self.start, types))
        self.lines += [f'fn {name}({params}) -> ({",".join(results)}) effects({effects}) entry(start)', f'block start({params})']
    def var(self):
        v = 'p' + str(self.i); self.i += 1; return v
    def block(self, name, types=()):
        values = [self.var() for _ in types]
        self.lines.append(f'block {name}({",".join(v+":"+t for v,t in zip(values,types))})'); return values
    def op(self, operation, args=(), ty='u64', attrs=None):
        v = self.var(); line = f'  {v}:{ty} = {operation}({",".join(args)})'
        if attrs is not None: line += ' ' + json.dumps(attrs, separators=(',', ':'))
        self.lines.append(line); return v
    def const(self, n, ty='u64'): return self.op('const', ty=ty, attrs={'value': n})
    def call(self, name, *args, ty='u64'): return self.op('call', args, ty, {'function': name})
    def cast(self, v, ty): return self.op('int.cast', [v], ty, {'mode': 'wrap'})
    def bin(self, op, a, b, ty='u64'): return self.op(op, [a, self.const(b) if type(b) is int else b], ty)
    def cmp(self, op, a, b): return self.bin('compare.' + op, a, b, 'bool')
    def add(self, a, b): return self.bin('int.add.wrap', a, b)
    def sub(self, a, b): return self.bin('int.sub.wrap', a, b)
    def shl(self, a, b): return self.bin('int.shl.checked', a, b)
    def shr(self, a, b): return self.bin('int.shr.checked', a, b)
    def bit(self, op, a, b): return self.bin('bit.' + op, a, b)
    def sel(self, c, a, b): return self.op('select', [c, a, b])
    def jump(self, name, *args): self.lines.append(f'  jump {name}({",".join(args)})')
    def branch(self, c, yes, ya, no, na): self.lines.append(f'  branch {c} {yes}({",".join(ya)}) {no}({",".join(na)})')
    def ret(self, *args): self.lines.append('  ret(' + ','.join(args) + ')')
    def get(self, s, at, read=False): return self.call('pow192_getr' if read else 'pow192_get', s, self.const(at) if type(at) is int else at)
    def put(self, s, at, value): return self.call('pow192_put', s, self.const(at) if type(at) is int else at, value)
    def text(self): return '\n'.join(self.lines + ['end']) + '\n'

def word_reader(name, kind):
    f = Fn(name, [kind, 'u64']); s, at = f.start; value = f.const(0)
    for i in range(8):
        offset = f.cast(f.add(at, i), 'usize'); byte = f.op('buffer.load', [s, offset], 'u8')
        value = f.bit('or', value, f.shl(f.cast(byte, 'u64'), i * 8))
    f.ret(value); return f

def word_writer():
    f = Fn('pow192_put', ['mutbuf', 'u64', 'u64']); s, at, value = f.start
    for i in range(8):
        offset = f.cast(f.add(at, i), 'usize'); byte = f.cast(f.shr(value, i * 8), 'u8')
        f.lines.append(f'  _ = buffer.store({s},{offset},{byte})')
    f.ret(value); return f

def multiply():
    f = Fn('pow192_mul', ['mutbuf', 'u64', 'u64', 'u64', 'u64']); s, a, b, out, upward = f.start
    aw = [f.get(s, f.add(a, i * 8)) for i in range(4)]; bw = [f.get(s, f.add(b, i * 8)) for i in range(4)]
    aa = [f.bit('and', w, 0xffffffff) if j == 0 else f.shr(w, 32) for w in aw[:3] for j in (0, 1)]
    bb = [f.bit('and', w, 0xffffffff) if j == 0 else f.shr(w, 32) for w in bw[:3] for j in (0, 1)]
    p = [f.const(0) for _ in range(12)]
    for i in range(6):
        carry = f.const(0)
        for j in range(6):
            product = f.bin('int.mul.wrap', aa[i], bb[j]); total = f.add(f.add(product, p[i + j]), carry)
            p[i + j] = f.bit('and', total, 0xffffffff); carry = f.shr(total, 32)
        p[i + 6] = carry
    w = [f.bit('or', p[i], f.shl(p[i + 1], 32)) for i in range(0, 12, 2)]
    high = f.cmp('ne', f.bit('and', w[5], TOP), 0)
    down = [f.bit('or', f.shr(w[j], 63), f.shl(w[j + 1], 1)) for j in (2, 3, 4)]
    m = [f.sel(high, w[j + 3], down[j]) for j in range(3)]
    remainder_low = f.bit('or', w[0], w[1]); remainder_last = f.sel(high, w[2], f.bit('and', w[2], TOP - 1))
    has_remainder = f.cmp('ne', f.bit('or', remainder_low, remainder_last), 0)
    rounding = f.op('bool.and', [has_remainder, f.cmp('ne', upward, 0)], 'bool'); c = f.sel(rounding, f.const(1), f.const(0))
    m0 = f.add(m[0], c); carry0 = f.cmp('lt', m0, m[0])
    m1 = f.add(m[1], f.sel(carry0, f.const(1), f.const(0))); carry1 = f.cmp('lt', m1, m[1])
    m2 = f.add(m[2], f.sel(carry1, f.const(1), f.const(0))); overflow = f.cmp('lt', m2, m[2])
    exponent = f.sub(f.add(aw[3], bw[3]), 4096); exponent = f.add(exponent, f.sel(high, f.const(1), f.const(0)))
    exponent = f.add(exponent, f.sel(overflow, f.const(1), f.const(0)))
    result = [f.sel(overflow, f.const(0), m0), f.sel(overflow, f.const(0), m1), f.sel(overflow, f.const(TOP), m2), exponent]
    for i, value in enumerate(result): f.put(s, f.add(out, i * 8), value)
    f.ret(f.const(1)); return f

def rounded():
    f = Fn('pow192_round', ['mutbuf', 'u64']); s, at = f.start; words = [f.get(s, f.add(at, i * 8)) for i in range(4)]
    f.branch(f.cmp('lt', words[3], 3021), 'zero', [], 'range', words)
    f.block('zero'); f.ret(f.const(0))
    lo, mid, hi, exponent = f.block('range', ['u64'] * 4)
    f.branch(f.cmp('eq', exponent, 3021), 'half', [lo, mid, hi], 'shift', [lo, mid, hi, exponent])
    lo, mid, hi = f.block('half', ['u64'] * 3); extra = f.bit('or', f.bit('or', lo, mid), f.bit('and', hi, TOP - 1))
    f.ret(f.sel(f.cmp('ne', extra, 0), f.const(1), f.const(0)))
    lo, mid, hi, exponent = f.block('shift', ['u64'] * 4); normal = f.cmp('ge', exponent, 3074)
    shift = f.sel(normal, f.const(11), f.sub(f.const(3085), exponent))
    leading = f.shr(hi, shift); half = f.shl(f.const(1), f.sub(shift, 1))
    tail = f.bit('and', hi, f.sub(f.shl(f.const(1), shift), 1))
    greater = f.cmp('gt', tail, half); equal = f.cmp('eq', tail, half)
    lower_or_odd = f.bit('or', f.bit('or', lo, mid), f.bit('and', leading, 1))
    ties_up = f.op('bool.and', [equal, f.cmp('ne', lower_or_odd, 0)], 'bool'); increment = f.op('bool.or', [greater, ties_up], 'bool')
    result = f.add(leading, f.sel(increment, f.const(1), f.const(0)))
    prefix = f.sel(normal, f.shl(f.sub(exponent, 3074), 52), f.const(0)); f.ret(f.add(prefix, result)); return f

def underflow():
    f = Fn('pow192_underflow', ['mutbuf', 'u64']); s, at = f.start
    e = f.get(s, f.add(at, 24)); low = f.cmp('lt', e, 3021); equal = f.cmp('eq', e, 3021)
    a = f.get(s, at); b = f.get(s, f.add(at, 8)); c = f.get(s, f.add(at, 16))
    extra = f.bit('or', f.bit('or', a, b), f.bit('and', c, TOP - 1)); is_half = f.op('bool.and', [equal, f.cmp('eq', extra, 0)], 'bool')
    yes = f.op('bool.or', [low, is_half], 'bool'); f.ret(f.sel(yes, f.const(1), f.const(0))); return f

def power():
    f = Fn('pow192_power', ['mutbuf', 'u64', 'u64']); s, beta, n = f.start
    for i in range(16): f.put(s, i * 8, f.const(0))
    magnitude = f.bit('and', beta, TOP - 1)
    sign_bad = f.op('bool.and', [f.cmp('ne', f.bit('and', beta, TOP), 0), f.cmp('ne', magnitude, 0)], 'bool')
    domain_bad = f.op('bool.or', [sign_bad, f.cmp('gt', magnitude, ONE)], 'bool')
    bad = f.op('bool.or', [domain_bad, f.cmp('gt', n, 0xffffffff)], 'bool')
    f.branch(bad, 'invalid', [], 'valid', [s, magnitude, n])
    f.block('invalid'); f.ret(f.const(2))
    s, beta, n = f.block('valid', ['mutbuf', 'u64', 'u64'])
    f.branch(f.cmp('eq', n, 0), 'one', [s], 'nonzero_exponent', [s, beta, n])
    s, = f.block('one', ['mutbuf'])
    for offset in (0, 32): f.put(s, offset + 16, f.const(TOP)); f.put(s, offset + 24, f.const(4096))
    f.ret(f.const(0))
    s, beta, n = f.block('nonzero_exponent', ['mutbuf', 'u64', 'u64'])
    f.branch(f.cmp('eq', beta, 0), 'zero', [], 'decode', [s, beta, n])
    f.block('zero'); f.ret(f.const(0))
    s, beta, n = f.block('decode', ['mutbuf', 'u64', 'u64'])
    for offset in (0, 32): f.put(s, offset + 16, f.const(TOP)); f.put(s, offset + 24, f.const(4096))
    raw_e = f.shr(beta, 52); fraction = f.bit('and', beta, (1 << 52) - 1); normal = f.cmp('ne', raw_e, 0)
    mantissa = f.sel(normal, f.bit('or', fraction, 1 << 52), fraction); e = f.add(f.sel(normal, raw_e, f.const(1)), 3073)
    f.jump('normalize', s, n, mantissa, e)
    s, n, m, e = f.block('normalize', ['mutbuf', 'u64', 'u64', 'u64'])
    f.branch(f.cmp('lt', m, 1 << 52), 'left', [s, n, m, e], 'seed', [s, n, m, e])
    s, n, m, e = f.block('left', ['mutbuf', 'u64', 'u64', 'u64']); f.jump('normalize', s, n, f.shl(m, 1), f.sub(e, 1))
    s, n, m, e = f.block('seed', ['mutbuf', 'u64', 'u64', 'u64'])
    for offset in (64, 96): f.put(s, offset + 16, f.shl(m, 11)); f.put(s, offset + 24, e)
    f.jump('loop', s, n)
    s, n = f.block('loop', ['mutbuf', 'u64']); f.branch(f.cmp('eq', n, 0), 'finish', [s], 'base_check', [s, n])
    s, n = f.block('base_check', ['mutbuf', 'u64']); small = f.call('pow192_underflow', s, f.const(96))
    f.branch(f.cmp('ne', small, 0), 'underflow', [s], 'bit', [s, n])
    s, n = f.block('bit', ['mutbuf', 'u64']); f.branch(f.cmp('ne', f.bit('and', n, 1), 0), 'accumulate', [s, n], 'advance', [s, n])
    s, n = f.block('accumulate', ['mutbuf', 'u64'])
    f.call('pow192_mul', s, f.const(0), f.const(64), f.const(0), f.const(0))
    f.call('pow192_mul', s, f.const(32), f.const(96), f.const(32), f.const(1))
    small = f.call('pow192_underflow', s, f.const(32)); f.branch(f.cmp('ne', small, 0), 'underflow', [s], 'advance', [s, n])
    s, n = f.block('advance', ['mutbuf', 'u64']); next_n = f.shr(n, 1)
    f.branch(f.cmp('eq', next_n, 0), 'finish', [s], 'square', [s, next_n])
    s, n = f.block('square', ['mutbuf', 'u64'])
    f.call('pow192_mul', s, f.const(64), f.const(64), f.const(64), f.const(0))
    f.call('pow192_mul', s, f.const(96), f.const(96), f.const(96), f.const(1)); f.jump('loop', s, n)
    s, = f.block('underflow', ['mutbuf'])
    for i in range(8): f.put(s, i * 8, f.const(0))
    f.put(s, 48, f.const(TOP)); f.put(s, 56, f.const(3021)); f.ret(f.const(0))
    s, = f.block('finish', ['mutbuf'])
    lower = f.call('pow192_round', s, f.const(0)); upper = f.call('pow192_round', s, f.const(32))
    f.ret(f.sel(f.cmp('eq', lower, upper), f.const(0), f.const(3))); return f

def frame():
    f = Fn('pow192_frame', ['readbuf']); r, = f.start; size = f.cast(f.op('buffer.len', [r], 'usize'), 'u64')
    f.branch(f.cmp('lt', size, 32), 'bad', [], 'header', [r, size])
    r, size = f.block('header', ['readbuf', 'u64']); magic, version, count, length = [f.get(r, i * 8, True) for i in range(4)]
    bad = f.cmp('ne', magic, REQUEST)
    for condition in [f.cmp('ne', version, 1), f.cmp('ne', length, size), f.cmp('gt', count, 4096),
                      f.cmp('ne', size, f.add(f.bin('int.mul.wrap', count, 16), 32))]: bad = f.op('bool.or', [bad, condition], 'bool')
    f.branch(bad, 'bad', [], 'ok', [count]); count, = f.block('ok', ['u64']); f.ret(count)
    f.block('bad'); f.ret(f.const(0xffffffffffffffff)); return f

def header():
    f = Fn('pow192_header', ['mutbuf', 'u64', 'u64']); out, status, count = f.start; size = f.add(f.bin('int.mul.wrap', count, 112), 40)
    for offset, value in enumerate([f.const(RESPONSE), f.const(1), status, count, size]): f.put(out, offset * 8, value)
    f.ret(size); return f

def run():
    f = Fn('pow192_run', ['readbuf', 'mutbuf', 'mutbuf']); r, out, scratch = f.start; count = f.call('pow192_frame', r)
    f.branch(f.cmp('eq', count, 0xffffffffffffffff), 'bad', [out], 'capacity', [r, out, scratch, count])
    out, = f.block('bad', ['mutbuf']); f.ret(f.call('pow192_header', out, f.const(100), f.const(0)))
    r, out, scratch, count = f.block('capacity', ['readbuf', 'mutbuf', 'mutbuf', 'u64'])
    needed = f.add(f.bin('int.mul.wrap', count, 112), 40); available = f.cast(f.op('buffer.len', [out], 'usize'), 'u64')
    f.branch(f.cmp('gt', needed, available), 'small', [out], 'begin', [r, out, scratch, count])
    out, = f.block('small', ['mutbuf']); f.ret(f.call('pow192_header', out, f.const(3), f.const(0)))
    r, out, scratch, count = f.block('begin', ['readbuf', 'mutbuf', 'mutbuf', 'u64'])
    size = f.call('pow192_header', out, f.const(0), count); f.jump('loop', r, out, scratch, count, size, f.const(0))
    r, out, scratch, count, size, i = f.block('loop', ['readbuf', 'mutbuf', 'mutbuf', 'u64', 'u64', 'u64'])
    f.branch(f.cmp('lt', i, count), 'case', [r, out, scratch, count, size, i], 'done', [size])
    r, out, scratch, count, size, i = f.block('case', ['readbuf', 'mutbuf', 'mutbuf', 'u64', 'u64', 'u64'])
    at = f.add(f.bin('int.mul.wrap', i, 16), 32); beta = f.get(r, at, True); n = f.get(r, f.add(at, 8), True)
    status = f.call('pow192_power', scratch, beta, n); lower = f.call('pow192_round', scratch, f.const(0)); upper = f.call('pow192_round', scratch, f.const(32))
    result = f.sel(f.cmp('eq', status, 0), lower, f.const(0)); words = [beta, n, status, result, lower, upper] + [f.get(scratch, j * 8) for j in range(8)]
    dest = f.add(f.bin('int.mul.wrap', i, 112), 40)
    for j, value in enumerate(words): f.put(out, f.add(dest, j * 8), value)
    f.jump('loop', r, out, scratch, count, size, f.add(i, 1)); size, = f.block('done', ['u64']); f.ret(size); return f

def step():
    f = Fn('step', ['readbuf', 'mutbuf', 'buffer', 'readbuf'], ['buffer', 'u32'], 'alloc,read,write,trap'); r, out, state, extra = f.start
    output_size = f.op('buffer.len', [out], 'usize'); enough = f.op('compare.ge', [output_size, f.const(40, 'usize')], 'bool')
    f.branch(enough, 'state', [r, out, state], 'no_output', [state]); state, = f.block('no_output', ['buffer']); f.ret(state, f.const(0, 'u32'))
    r, out, state = f.block('state', ['readbuf', 'mutbuf', 'buffer']); size = f.op('buffer.len', [state], 'usize')
    good = f.op('compare.ge', [size, f.const(128, 'usize')], 'bool'); f.branch(good, 'execute', [r, out, state], 'allocate', [r, out, state])
    r, out, old = f.block('allocate', ['readbuf', 'mutbuf', 'buffer']); f.lines.append(f'  _ = owner.drop({old})')
    amount = f.const(128, 'usize'); state, ok = f.var(), f.var(); f.lines.append(f'  {state}:buffer,{ok}:bool = buffer.try_new({amount})')
    f.branch(ok, 'execute', [r, out, state], 'allocation_failed', [out, state])
    out, state = f.block('allocation_failed', ['mutbuf', 'buffer']); size = f.call('pow192_header', out, f.const(3), f.const(0)); f.ret(state, f.cast(size, 'u32'))
    r, out, state = f.block('execute', ['readbuf', 'mutbuf', 'buffer']); scratch = f.op('borrow.mut', [state], 'mutbuf'); size = f.call('pow192_run', r, out, scratch)
    f.lines.append(f'  _ = loan.end({scratch})'); f.ret(state, f.cast(size, 'u32')); return f

def main():
    parser = argparse.ArgumentParser(allow_abbrev=False); parser.add_argument('--output', type=Path, required=True); args = parser.parse_args()
    args.output.mkdir(exist_ok=False, parents=True)
    functions = [word_reader('pow192_getr', 'readbuf'), word_reader('pow192_get', 'mutbuf'), word_writer(), multiply(), rounded(), underflow(), power(), frame(), header(), run(), step()]
    close = Fn('close', ['buffer'], [], 'alloc,trap'); close.lines.append(f'  _ = owner.drop({close.start[0]})'); close.ret(); functions.append(close)
    source = ('hia-asm.v1 hepta.hia.program.v8 heptatorch_pow192_v1\nexports(step,close)\n' + ''.join(f.text() for f in functions)).encode()
    (args.output / 'pow192.hepta').write_bytes(source)
    for f in functions: (args.output / (f.name + '.hepta')).write_text(f.text())
    report = dict(schema='heptatorch.pow192.generated.v1', bytes=len(source), sha256=hashlib.sha256(source).hexdigest(), functions=len(functions),
                  blocks=source.count(b'\nblock '), instructions=source.count(b' = '), integer_only=True, significand_bits=192,
                  beta_domain='finite 0 <= beta <= 1, signed zero accepted', exponent_domain=[0, 4294967295], ambiguous_rounding_status=3,
                  invalid_domain_status=2, optimizer_step_connected=False)
    (args.output / 'report.json').write_text(json.dumps(report, indent=2, sort_keys=True) + '\n'); print(json.dumps(report, sort_keys=True))

if __name__ == '__main__': main()
