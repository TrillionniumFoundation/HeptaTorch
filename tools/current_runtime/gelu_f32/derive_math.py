#!/usr/bin/env python3
"""Emit integer-only HIA GELU math from the pinned complete primary sources.

This is a source derivation, not a native compiler or numerical qualification.
The complete upstream files in upstream/ retain their respective licenses.
"""
from pathlib import Path
import hashlib
import json
import re
import struct

HERE = Path(__file__).resolve().parent
OUTPUT = HERE / 'math-derivation-replay'
PINS = {
    'glibc-2.41-s_erff.c': '484fd0f06b7c582196cfb1a75e7764aedba96077ab1d1ecbbd0bf5622cff6022',
    'glibc-tanhf.c': 'adb7d85a83a31ef1f481ff76cfba7a87b84a58a6db7b22883103680ab0772c0c',
    'sleef-5a1d179-sleefsimdsp.c': '726d962aaa9cfb0b1696122f4d26765495491c0cbc26c084c899704de46b2f5c',
    'sleef-df.c': 'cd3c7de0e47f3751a15dd62878effabdec9e47a892a03fefd75981c26fdaf097',
    'sleef-avx2.c': '9679ccb4d0b6f4f2063d3eb30462ff11b9ba019bdb02f38028e4f0da7f8c2488',
    'sleef-estrin.c': 'b7b49955fb5fb538096b454792aa0d0566c247ba0ea293f8f05f0c982a4096ed',
    'pytorch-d0f2af8-Gelu.h': '5fbc9b67e5b711f56a961342ee3398502bbf718de0747fc3f92eea011989142a',
    'pytorch-31a77fc-Gelu.h': '5fbc9b67e5b711f56a961342ee3398502bbf718de0747fc3f92eea011989142a',
    'pytorch-d0f2af8-Activation.cpp': '66cca1278103413ab9c566585004f58213a5f870a4daa07c0bc75bd2f30b19b1',
    'pytorch-d0f2af8-vec256_float.h': 'cbb3e06a833ad6cbd6a63b2c8358b9a7b59bc4866278596a9956e65c02634131',
    'pytorch-d0f2af8-Activation-dispatch.cpp': '31420664a58682c659a4fac25a716f9a18f25b122980063c75fe6973fe0e7886',
    'pytorch-31a77fc-Activation-dispatch.cpp': '31420664a58682c659a4fac25a716f9a18f25b122980063c75fe6973fe0e7886',
    'glibc-2.41-e_expf.c': '0201b3749289f914c028c6f124aa2e596510cfe002898ed17ec60e57a2e358d6',
    'glibc-2.41-e_exp2f_data.c': '54713c394c13d7b45a10f773d3ddb7df74585e0b45270e73e7b401c6d7e7391e',
}


def sha(b):
    return hashlib.sha256(b).hexdigest()


def f32(x):
    return struct.unpack('<I', struct.pack('<f', float(x)))[0]


def f64(x):
    return struct.unpack('<Q', struct.pack('<d', float(x)))[0]


class Body:
    def __init__(self, name, params):
        self.name = name
        self.n = 0
        self.lines = [f'fn {name}({",".join(p + ":u64" for p in params)}) -> (u64) effects(read,write,trap) entry(start)',
                      f'block start({",".join(p + ":u64" for p in params)})']

    def fresh(self):
        self.n += 1
        return 'g' + str(self.n)

    def op(self, op, *args, kind='u64', attr=None):
        v = self.fresh()
        suffix = ' ' + json.dumps(attr, separators=(',', ':')) if attr is not None else ''
        self.lines.append(f'  {v}:{kind} = {op}({",".join(args)}){suffix}')
        return v

    def c(self, x):
        assert type(x) is int and 0 <= x < (1 << 64)
        return self.op('const', attr={'value': x})

    def f(self, x):
        return self.c(f32(x))

    def d(self, x):
        return self.c(f64(x))

    def call(self, fn, *args):
        return self.op('call', *args, attr={'function': fn})

    def cmp(self, condition, a, b):
        return self.op('compare.' + condition, a, b, kind='bool')

    def block(self, name, count):
        params = [self.fresh() for _ in range(count)]
        self.lines.append(f'block {name}({",".join(p + ":u64" for p in params)})')
        return params

    def branch(self, condition, yes, yargs, no, nargs):
        self.lines.append(f'  branch {condition} {yes}({",".join(yargs)}) {no}({",".join(nargs)})')

    def jump(self, label, *args):
        self.lines.append(f'  jump {label}({",".join(args)})')

    def ret(self, x):
        self.lines.append(f'  ret({x})')

    def pair(self, hi, lo):
        return self.op('bit.or', self.op('int.shl.checked', hi, self.c(32)), lo)

    def parts(self, p):
        return self.op('int.shr.checked', p, self.c(32)), self.op('bit.and', p, self.c(0xffffffff))

    def neg(self, x):
        return self.op('bit.xor', x, self.c(0x80000000))

    def text(self):
        return '\n'.join(self.lines + ['end', ''])


def poly8():
    b = Body('native_gelu_poly8_f64', ['x'] + ['c' + str(i) for i in range(8)])
    x2 = b.call('mul64', 'x', 'x')
    x4 = b.call('mul64', x2, x2)
    pairs = [b.call('native_elu_fma64', 'x', 'c' + str(i + 1), 'c' + str(i)) for i in range(0, 8, 2)]
    lo = b.call('native_elu_fma64', x2, pairs[1], pairs[0])
    hi = b.call('native_elu_fma64', x2, pairs[3], pairs[2])
    b.ret(b.call('native_elu_fma64', x4, hi, lo))
    return b.text()


HEX = r'[-+]?0x[0-9a-f]+(?:\.[0-9a-f]*)?p[-+]?[0-9]+'


def scalar_erf(primary):
    table_text = primary.split('static const double C[56][8] = {', 1)[1].split('\n  };', 1)[0]
    entries = re.findall(HEX, table_text)
    assert len(entries) == 448
    table = [[float.fromhex(v) for v in entries[i:i+8]] for i in range(0, 448, 8)]
    small_text = primary.split('static const double c[] =', 1)[1].split('};', 1)[0]
    small = [float.fromhex(v) for v in re.findall(HEX, small_text)]
    assert len(small) == 8
    b = Body('native_gelu_erf_table_f64', ['index', 'z'])
    b.jump('rows_7_63', 'index', 'z')

    def row(lo, hi):
        idx, z = b.block(f'rows_{lo}_{hi}', 2)
        if hi - lo == 1:
            b.ret(b.call('native_gelu_poly8_f64', z, *(b.d(v) for v in table[lo-7])))
            return
        mid = (lo + hi) // 2
        b.branch(b.cmp('lt', idx, b.c(mid)), f'rows_{lo}_{mid}', [idx, z], f'rows_{mid}_{hi}', [idx, z])
        row(lo, mid)
        row(mid, hi)

    row(7, 63)
    lookup = b.text()
    b = Body('native_gelu_scalar_erf', ['x'])
    a = b.op('bit.and', 'x', b.c(0x7fffffff))
    b.branch(b.cmp('gt', a, b.c(0x407ad444)), 'large', ['x', a], 'finite', ['x', a])
    x, a = b.block('large', 2)
    b.branch(b.cmp('gt', a, b.c(0x7f800000)), 'nan', [x], 'saturated', [x])
    x, = b.block('nan', 1)
    b.ret(b.op('bit.or', x, b.c(0x00400000)))
    x, = b.block('saturated', 1)
    b.ret(b.op('bit.or', b.op('bit.and', x, b.c(0x80000000)), b.f(1)))
    x, a = b.block('finite', 2)
    b.branch(b.cmp('lt', a, b.c(0x3ee00000)), 'small', [x], 'table', [x, a])
    x, = b.block('small', 1)
    wide = b.call('widen32', x)
    z2 = b.call('mul64', wide, wide)
    p = b.call('native_gelu_poly8_f64', z2, *(b.d(v) for v in small))
    b.ret(b.call('narrow64', b.call('mul64', wide, p)))
    x, a = b.block('table', 2)
    index = b.call('round_magnitude', b.call('mulf', a, b.f(16)))
    iv = b.call('integer_i64_to_f64', index)
    z = b.call('sub64', b.call('widen32', a), b.d(0.03125))
    z = b.call('sub64', z, b.call('mul64', b.d(0.0625), iv))
    y = b.call('native_gelu_erf_table_f64', index, z)
    word = b.call('narrow64', y)
    b.ret(b.op('bit.or', b.op('bit.and', word, b.c(0x7fffffff)), b.op('bit.and', x, b.c(0x80000000))))
    return lookup + b.text(), {'erf_table_hex': entries, 'erf_small_hex': [v.hex() for v in small]}


def scalar_tanh(primary):
    coeffs = {}
    for name in ('cn', 'cd'):
        body = primary.split(f'static const double {name}[] =', 1)[1].split('};', 1)[0]
        coeffs[name] = [float.fromhex(v) for v in re.findall(HEX, body)]
        assert len(coeffs[name]) == 8
    b = Body('native_gelu_scalar_tanh', ['x'])
    a = b.op('bit.and', 'x', b.c(0x7fffffff))
    b.branch(b.cmp('gt', a, b.c(0x7f800000)), 'nan', ['x'], 'classify', ['x', a])
    x, = b.block('nan', 1)
    b.ret(b.op('bit.or', x, b.c(0x00400000)))
    x, a = b.block('classify', 2)
    b.branch(b.cmp('gt', a, b.c(0x41102cb3)), 'saturated', [x], 'size', [x, a])
    x, = b.block('saturated', 1)
    b.ret(b.op('bit.or', b.op('bit.and', x, b.c(0x80000000)), b.f(1)))
    x, a = b.block('size', 2)
    b.branch(b.cmp('lt', a, b.c(115 << 23)), 'small', [x, a], 'rational', [x])
    x, a = b.block('small', 2)
    b.branch(b.cmp('lt', a, b.c(102 << 23)), 'tiny', [x, a], 'cubic', [x])
    x, a = b.block('tiny', 2)
    b.branch(b.cmp('eq', a, b.c(0)), 'zero', [x], 'nonzero_tiny', [x, a])
    x, = b.block('zero', 1)
    b.ret(x)
    x, a = b.block('nonzero_tiny', 2)
    b.ret(b.call('fmaf', b.neg(x), a, x))
    x, = b.block('cubic', 1)
    correction = b.call('mulf', b.c(f32(float.fromhex('-0x1.555556p-2'))), b.call('mulf', x, x))
    b.ret(b.call('fmaf', x, correction, x))
    x, = b.block('rational', 1)
    wide = b.call('widen32', x)
    z2 = b.call('mul64', wide, wide)
    n = b.call('native_gelu_poly8_f64', z2, *(b.d(v) for v in coeffs['cn']))
    d = b.call('native_gelu_poly8_f64', z2, *(b.d(v) for v in coeffs['cd']))
    r = b.call('div64', b.call('mul64', wide, n), d)
    b.ret(b.call('narrow64', r))
    return b.text(), {k: [v.hex() for v in vv] for k, vv in coeffs.items()}


def scalar_exp_negative(primary):
    """glibc expf on the nonpositive argument used by GELU's Gaussian PDF.

    This uses the complete original 32-entry binary64 table and the original
    cubic. All floating point operations below are calls to integer HIA bodies.
    """
    table_text = primary.split('.tab = {', 1)[1].split('}', 1)[0]
    table = [int(v, 16) for v in re.findall(r'0x[0-9a-f]+', table_text)]
    assert len(table) == 32
    poly_text = primary.split('.poly_scaled = {', 1)[1].split('}', 1)[0]
    numerators = [float.fromhex(v) for v in re.findall(HEX, poly_text)]
    assert len(numerators) == 3
    coefficients = [v / 32**(3-i) for i, v in enumerate(numerators)]
    b = Body('native_gelu_exp_table_f64', ['index'])
    b.jump('rows_0_32', 'index')

    def row(lo, hi):
        idx, = b.block(f'rows_{lo}_{hi}', 1)
        if hi-lo == 1:
            b.ret(b.c(table[lo]))
            return
        mid = (lo+hi)//2
        b.branch(b.cmp('lt', idx, b.c(mid)), f'rows_{lo}_{mid}', [idx], f'rows_{mid}_{hi}', [idx])
        row(lo, mid); row(mid, hi)

    row(0, 32)
    table_source = b.text()
    b = Body('native_gelu_scalar_exp_negative', ['x'])
    a = b.op('bit.and', 'x', b.c(0x7fffffff))
    b.branch(b.cmp('gt', a, b.c(0x7f800000)), 'nan', ['x'], 'finite', ['x', a])
    x, = b.block('nan', 1)
    b.ret(b.op('bit.or', x, b.c(0x00400000)))
    x, a = b.block('finite', 2)
    b.branch(b.cmp('gt', a, b.c(f32(float.fromhex('0x1.9fe368p6')))), 'underflow', [], 'calculate', [x])
    b.block('underflow', 0); b.ret(b.c(0))
    x, = b.block('calculate', 1)
    z = b.call('mul64', b.d(float.fromhex('0x1.71547652b82fep+0') * 32), b.call('widen32', x))
    shift = b.d(float.fromhex('0x1.8p+52'))
    rounded_bits = b.call('add64', z, shift)
    kd = b.call('sub64', rounded_bits, shift)
    r = b.call('sub64', z, kd)
    index = b.op('bit.and', rounded_bits, b.c(31))
    exponent = b.op('int.shl.checked', b.op('bit.and', rounded_bits, b.c((1 << 17)-1)), b.c(47))
    scale = b.op('int.add.wrap', b.call('native_gelu_exp_table_f64', index), exponent)
    p = b.call('native_elu_fma64', b.d(coefficients[0]), r, b.d(coefficients[1]))
    r2 = b.call('mul64', r, r)
    y = b.call('native_elu_fma64', b.d(coefficients[2]), r, b.d(1))
    y = b.call('native_elu_fma64', p, r2, y)
    b.ret(b.call('narrow64', b.call('mul64', y, scale)))
    return table_source + b.text(), {'table_u64': table, 'polynomial_f64_hex': [v.hex() for v in coefficients],
                                   'domain': 'nonpositive binary32; Gaussian exponent only'}


def vector_helpers():
    out = []
    b = Body('native_gelu_df_add_ordered', ['a', 'b'])
    ah, al = b.parts('a'); bh, bl = b.parts('b')
    s = b.call('addf', ah, bh)
    lo = b.call('addf', b.call('addf', b.call('addf', b.call('subf', ah, s), bh), al), bl)
    b.ret(b.pair(s, lo)); out.append(b.text())
    b = Body('native_gelu_df_reciprocal', ['a'])
    hi, lo = b.parts('a'); s = b.call('divf', b.f(1), hi)
    tail = b.call('fmaf', b.neg(lo), s, b.call('fmaf', b.neg(hi), s, b.f(1)))
    b.ret(b.pair(s, b.call('mulf', s, tail))); out.append(b.text())
    b = Body('native_gelu_df_divide', ['n', 'd'])
    nh, nl = b.parts('n'); dh, dl = b.parts('d')
    t = b.call('divf', b.f(1), dh); s = b.call('mulf', nh, t)
    u = b.call('fmaf', t, nh, b.neg(s))
    v = b.call('fmaf', b.neg(dl), t, b.call('fmaf', b.neg(dh), t, b.f(1)))
    tail = b.call('fmaf', s, v, b.call('fmaf', nl, t, u))
    b.ret(b.pair(s, tail)); out.append(b.text())
    b = Body('native_gelu_scale_positive', ['word', 'power'])
    lower = b.op('int.shr.checked', 'power', b.c(1))
    upper = b.op('int.sub.wrap', 'power', lower)
    a = b.op('int.shl.checked', b.op('int.add.wrap', b.c(127), lower), b.c(23))
    c = b.op('int.shl.checked', b.op('int.add.wrap', b.c(127), upper), b.c(23))
    b.ret(b.call('mulf', b.call('mulf', 'word', a), c)); out.append(b.text())
    return ''.join(out)


def vector_exp():
    # expk2f is only used on positive |tanh input| <= 8.664339742.
    b = Body('native_gelu_exp_positive_pair', ['d'])
    dh, dl = b.parts('d')
    qword = b.call('opt_in_round_rne_word', b.call('mulf', b.call('addf', dh, dl), b.c(1069066811)), b.c(0))
    magnitude = b.call('round_magnitude', qword)
    q = b.call('fromu', magnitude)
    s = b.call('native_elu_df_add_scalar', 'd', b.call('mulf', q, b.c(3207688704)))
    s = b.call('native_elu_df_add_scalar', s, b.call('mulf', q, b.c(3049242254)))
    hi, _ = b.parts(s)
    coeff = [0.1980960224e-3, 0.1394256484e-2, 0.8333456703e-2, 0.4166637361e-1]
    u = b.f(coeff[0])
    for c in coeff[1:]: u = b.call('fmaf', u, hi, b.f(c))
    t = b.call('native_elu_df_add_scalar', b.call('native_elu_df_mul_scalar', s, u), b.f(0.166666659414234244790680580464))
    t = b.call('native_elu_df_add_scalar', b.call('native_elu_df_mul', s, t), b.f(0.5))
    t = b.call('native_elu_df_add', s, b.call('native_elu_df_mul', b.call('native_elu_df_square', s), t))
    t = b.call('native_elu_df_add_fast', b.f(1), t)
    hi, lo = b.parts(t)
    b.ret(b.pair(b.call('native_gelu_scale_positive', hi, magnitude), b.call('native_gelu_scale_positive', lo, magnitude)))
    return b.text()


def vector_tanh():
    b = Body('native_gelu_vector_tanh', ['x'])
    a = b.op('bit.and', 'x', b.c(0x7fffffff))
    b.branch(b.cmp('gt', a, b.c(0x7f800000)), 'nan', [], 'classify', ['x', a])
    b.block('nan', 0); b.ret(b.c(0xffffffff))
    x, a = b.block('classify', 2)
    b.branch(b.cmp('gt', a, b.f(8.664339742)), 'saturated', [x], 'calculate', [x, a])
    x, = b.block('saturated', 1)
    b.ret(b.op('bit.or', b.op('bit.and', x, b.c(0x80000000)), b.f(1)))
    x, a = b.block('calculate', 2)
    d = b.call('native_gelu_exp_positive_pair', b.pair(a, b.c(0)))
    e = b.call('native_gelu_df_reciprocal', d)
    minus_e = b.op('bit.xor', e, b.c(0x8000000080000000))
    numerator = b.call('native_gelu_df_add_ordered', d, minus_e)
    denominator = b.call('native_gelu_df_add_ordered', d, e)
    pair = b.call('native_gelu_df_divide', numerator, denominator)
    hi, lo = b.parts(pair); y = b.call('addf', hi, lo)
    b.ret(b.op('bit.xor', y, b.op('bit.and', x, b.c(0x80000000))))
    return b.text()


def vector_erf():
    # ATen Vec256<float>::erf, not Sleef_erff8_u10 or MKL VML erf.
    b = Body('native_gelu_vector_erf', ['x'])
    a = b.op('bit.and', 'x', b.c(0x7fffffff))
    b.branch(b.cmp('gt', a, b.c(0x7f800000)), 'nan', ['x'], 'calculate', ['x', a])
    x, = b.block('nan', 1)
    b.ret(b.op('bit.or', x, b.c(0x00400000)))
    x, a = b.block('calculate', 2)
    t = b.call('divf', b.f(1), b.call('fmaf', b.f(0.3275911), a, b.f(1)))
    r = b.call('fmaf', b.f(1.061405429), t, b.f(-1.453152027))
    for coefficient in (1.421413741, -0.284496736, 0.254829592):
        r = b.call('fmaf', r, t, b.f(coefficient))
    exponent = b.neg(b.call('mulf', x, x))
    e = b.call('native_elu_vector_exp_negative', exponent)
    z = b.call('fmaf', b.call('mulf', b.neg(e), t), r, b.f(1))
    b.ret(b.op('bit.xor', z, b.op('bit.and', x, b.c(0x80000000))))
    return b.text()


def element_words():
    out = []
    for name in ('erf', 'tanh', 'exp_negative'):
        b = Body('native_gelu_phase_' + name, ['x', 'phase'])
        b.branch(b.cmp('eq', 'phase', b.c(0)), 'scalar', ['x'], 'vector', ['x'])
        x, = b.block('scalar', 1); b.ret(b.call('native_gelu_scalar_' + name, x))
        x, = b.block('vector', 1)
        vector_name = 'native_elu_vector_exp_negative' if name == 'exp_negative' else 'native_gelu_vector_' + name
        b.ret(b.call(vector_name, x))
        out.append(b.text())
    b = Body('native_gelu_gradient_product', ['derivative', 'dy'])
    da = b.op('bit.and', 'derivative', b.c(0x7fffffff))
    b.branch(b.cmp('gt', da, b.c(0x7f800000)), 'invalid', [], 'seed', ['derivative', 'dy'])
    b.block('invalid', 0); b.ret(b.c(0xffc00000))
    derivative, dy = b.block('seed', 2)
    ga = b.op('bit.and', dy, b.c(0x7fffffff))
    b.branch(b.cmp('gt', ga, b.c(0x7f800000)), 'seed_nan', [dy], 'multiply', [derivative, dy])
    dy, = b.block('seed_nan', 1); b.ret(b.op('bit.or', dy, b.c(0x00400000)))
    derivative, dy = b.block('multiply', 2)
    value = b.call('mulf', derivative, dy)
    va = b.op('bit.and', value, b.c(0x7fffffff))
    b.ret(b.op('select', b.cmp('gt', va, b.c(0x7f800000)), b.c(0xffc00000), value))
    out.append(b.text())
    # These double constants are the complete literals from the pinned math.h
    # definitions used by the pinned Gelu.h. Cast to F32 after the double products.
    sqrt2 = float.fromhex('0x1.6a09e667f3bcdp+0')
    sqrt_half = float.fromhex('0x1.6a09e667f3bcdp-1')
    two_sqrtpi = float.fromhex('0x1.20dd750429b6dp+0')
    beta_tanh = sqrt2 * two_sqrtpi * 0.5
    beta_erf = two_sqrtpi * sqrt_half * 0.5
    b = Body('native_gelu_forward_word', ['x', 'approximate', 'phase'])
    a = b.op('bit.and', 'x', b.c(0x7fffffff))
    b.branch(b.cmp('gt', a, b.c(0x7f800000)), 'nan', ['x'], 'not_nan', ['x', 'approximate', 'phase'])
    x, = b.block('nan', 1); b.ret(b.op('bit.or', x, b.c(0x00400000)))
    x, mode, phase = b.block('not_nan', 3)
    b.branch(b.cmp('eq', x, b.c(0xff800000)), 'negative_infinity', [], 'mode', [x, mode, phase])
    b.block('negative_infinity', 0); b.ret(b.c(0xffc00000))
    x, mode, phase = b.block('mode', 3)
    b.branch(b.cmp('eq', mode, b.c(0)), 'erf', [x, phase], 'tanh', [x, phase])
    x, phase = b.block('erf', 2)
    e = b.call('native_gelu_phase_erf', b.call('mulf', x, b.f(sqrt_half)), phase)
    b.ret(b.call('mulf', b.call('mulf', x, b.f(0.5)), b.call('addf', b.f(1), e)))
    x, phase = b.block('tanh', 2)
    square = b.call('mulf', x, x); cube = b.call('mulf', square, x)
    inner = b.call('mulf', b.f(beta_tanh), b.call('fmaf', b.f(0.044715), cube, x))
    t = b.call('native_gelu_phase_tanh', inner, phase)
    b.ret(b.call('mulf', b.call('mulf', b.f(0.5), x), b.call('addf', b.f(1), t)))
    out.append(b.text())
    b = Body('native_gelu_backward_word', ['x', 'dy', 'approximate', 'phase'])
    a = b.op('bit.and', 'x', b.c(0x7fffffff))
    b.branch(b.cmp('gt', a, b.c(0x7f800000)), 'nan', ['x', 'approximate', 'phase'], 'not_nan', ['x', 'dy', 'approximate', 'phase', a])
    x, mode, phase = b.block('nan', 3)
    vector_tanh_nan = b.op('bit.and', mode, b.op('select', b.cmp('ne', phase, b.c(0)), b.c(1), b.c(0)))
    b.ret(b.op('select', b.cmp('ne', vector_tanh_nan, b.c(0)), b.c(0xffffffff), b.op('bit.or', x, b.c(0x00400000))))
    x, dy, mode, phase, a = b.block('not_nan', 5)
    b.branch(b.cmp('eq', a, b.c(0x7f800000)), 'infinity', [], 'mode', [x, dy, mode, phase])
    b.block('infinity', 0); b.ret(b.c(0xffc00000))
    x, dy, mode, phase = b.block('mode', 4)
    b.branch(b.cmp('eq', mode, b.c(0)), 'erf', [x, dy, phase], 'tanh', [x, dy, phase])
    x, dy, phase = b.block('erf', 3)
    e = b.call('native_gelu_phase_erf', b.call('mulf', x, b.f(sqrt_half)), phase)
    one_plus_erf = b.call('addf', b.f(1), e)
    exponent = b.call('mulf', b.call('mulf', x, x), b.f(-0.5))
    pdf = b.call('mulf', b.f(beta_erf), b.call('native_gelu_phase_exp_negative', exponent, phase))
    b.branch(b.cmp('eq', phase, b.c(0)), 'erf_scalar_sum', [x, dy, one_plus_erf, pdf], 'erf_vector_sum', [x, dy, one_plus_erf, pdf])
    x, dy, one_plus_erf, pdf = b.block('erf_scalar_sum', 4)
    derivative = b.call('fmaf', b.f(0.5), one_plus_erf, b.call('mulf', x, pdf))
    b.ret(b.call('native_gelu_gradient_product', derivative, dy))
    x, dy, one_plus_erf, pdf = b.block('erf_vector_sum', 4)
    derivative = b.call('fmaf', x, pdf, b.call('mulf', b.f(0.5), one_plus_erf))
    b.ret(b.call('native_gelu_gradient_product', derivative, dy))
    x, dy, phase = b.block('tanh', 3)
    square = b.call('mulf', x, x); cube = b.call('mulf', square, x)
    inner = b.call('mulf', b.f(beta_tanh), b.call('fmaf', b.f(0.044715), cube, x))
    t = b.call('native_gelu_phase_tanh', inner, phase)
    left = b.call('mulf', b.f(0.5), x); right = b.call('addf', b.f(1), t)
    tanh_d = b.call('fmaf', b.neg(t), t, b.f(1))
    kappa = struct.unpack('<f', struct.pack('<I', f32(0.044715)))[0]
    three_kappa = b.f(3 * kappa)
    inner_d = b.call('mulf', b.f(beta_tanh), b.call('fmaf', three_kappa, square, b.f(1)))
    right_d = b.call('mulf', b.call('mulf', left, tanh_d), inner_d)
    derivative = b.call('fmaf', b.f(0.5), right, right_d)
    b.ret(b.call('native_gelu_gradient_product', derivative, dy))
    out.append(b.text())
    return ''.join(out)


def main():
    upstream = {}
    for name, expected in PINS.items():
        raw = (HERE / 'upstream' / name).read_bytes()
        assert sha(raw) == expected, name
        upstream[name] = raw.decode()
    erf, erf_proof = scalar_erf(upstream['glibc-2.41-s_erff.c'])
    tanh, tanh_proof = scalar_tanh(upstream['glibc-tanhf.c'])
    exp, exp_proof = scalar_exp_negative(upstream['glibc-2.41-e_exp2f_data.c'])
    files = {'scalar_math.hepta': poly8() + erf + tanh + exp,
             'vector_math.hepta': vector_helpers() + vector_exp() + vector_tanh() + vector_erf(),
             'element.hepta': element_words()}
    OUTPUT.mkdir(exist_ok=False)
    manifest = []
    for name, source in files.items():
        raw = source.encode()
        (OUTPUT / name).write_bytes(raw)
        manifest.append({'name': name, 'bytes': len(raw), 'sha256': sha(raw)})
    proof = {'schema': 'heptatorch.gelu.math-source-derivation.v2',
             'status': 'SOURCE_ONLY_NOT_MODEL_OR_NATIVE_QUALIFIED',
             'native_executed': False, 'compiler_executed': False,
             'complete_primary_source_sha256': PINS, 'files': manifest,
             'erf': erf_proof, 'tanh': tanh_proof, 'negative_exp': exp_proof,
             'oneDNN_dense_gelu_erf_implemented': False,
             'standalone_MKL_VML_erf_tanh_implemented': False,
             'scalar_polynomial_arithmetic': 'FMA64 at polynomial additions; final multiply/divide separately rounded'}
    (OUTPUT / 'derivation.json').write_text(json.dumps(proof, sort_keys=True, indent=2) + '\n')
    print(json.dumps({'files': manifest, 'native_executed': False}, sort_keys=True))


if __name__ == '__main__':
    main()
