#!/usr/bin/env python3
"""Emit binary64 transcendental arithmetic as integer-only HIA functions.

ARM exp/log coefficients and range reduction come from retained complete
MIT-licensed primary sources. The bounded expm1/tanh port retains the complete
Sun/OpenLibm primary sources and notices. Source emission is not qualification.
"""
from pathlib import Path
import hashlib
import json
import re
from hia_body import Body, f64

HERE = Path(__file__).resolve().parent
PREFIX = 'trans64_2448_'
MASK = (1 << 64) - 1
ABS = 0x7fffffffffffffff
SIGN = 0x8000000000000000
INF = 0x7ff0000000000000
ONE = 0x3ff0000000000000
HEX = r'[-+]?0x[0-9a-f]+(?:\.[0-9a-f]*)?p[-+]?[0-9]+'
PINS = {
    'arm/math/scalar/ha/exp.c': 'bd0d1be1c19cafb092bcb7abcaa99bd4d02ace320a7c70c0f8a36cb1a90a6fa0',
    'arm/math/scalar/exp_data.c': 'a644991dcfce5cd40ca25b22555630beca8511712b955ca860da211877ebb4a2',
    'arm/math/scalar/ha/log.c': 'ecee36a153d66a36f333e061b3e2b5bf34ba696253fc7ca7cc0809180a3232ec',
    'arm/math/scalar/ha/log_data.c': '17ae4db6254eb055272faa075b40f111b336dee51ed078a1a030593c806cab14',
    'arm/math/math_config.h': '55d844105959e9ac3b12d484659f26719e6cf5768692c933b034d69b4ed0d8cc',
}


class Math(Body):
    def __init__(self, name, params):
        super().__init__(PREFIX + name, params)
    def add(self, a, b): return self.call('add64', a, b)
    def sub(self, a, b): return self.call('sub64', a, b)
    def mul(self, a, b): return self.call('mul64', a, b)
    def div(self, a, b): return self.call('div64', a, b)
    def fma(self, a, b, c): return self.call('native_elu_fma64', a, b, c)
    def neg64(self, x): return self.op('bit.xor', x, self.c(SIGN))
    def mask(self, x, m): return self.op('bit.and', x, self.c(m))
    def shr(self, x, n): return self.op('int.shr.checked', x, self.c(n))
    def shl(self, x, n): return self.op('int.shl.checked', self.mask(x, MASK >> n), self.c(n))
    def iadd(self, a, b): return self.op('int.add.wrap', a, b)
    def isub(self, a, b): return self.op('int.sub.wrap', a, b)
    def local(self, name, *args): return self.call(PREFIX + name, *args)


def strip_comments(text):
    text = re.sub(r'/\*.*?\*/', '', text, flags=re.S)
    return re.sub(r'//[^\n]*', '', text)


def choose(text, start, end):
    if text.count(start) != 1:
        raise ValueError('unique retained primary section: ' + start)
    tail = text.split(start, 1)[1]
    if end not in tail:
        raise ValueError('complete retained primary section: ' + end)
    return strip_comments(tail.split(end, 1)[0])


def constants():
    sources = {}
    for path, expected in PINS.items():
        raw = (HERE / 'upstream' / path).read_bytes()
        if hashlib.sha256(raw).hexdigest() != expected:
            raise ValueError('whole primary source changed: ' + path)
        sources[path] = raw.decode()
    exp = sources['arm/math/scalar/exp_data.c']
    log = sources['arm/math/scalar/ha/log_data.c']
    poly = choose(exp, '#elif N == 128 && EXP_POLY_ORDER == 5 && !EXP_POLY_WIDE\n', '#elif')
    ep = [float.fromhex(x) for x in re.findall(HEX, poly)]
    tab = choose(exp.split('\n.tab = {', 1)[1], '#elif N == 128\n', '#elif')
    et = [int(x, 16) for x in re.findall(r'0x[0-9a-f]+', tab)]
    lp = [float.fromhex(x) for x in re.findall(HEX,
        choose(log, '#elif N == 128 && LOG_POLY_ORDER == 6\n', '#elif'))]
    near = [float.fromhex(x) for x in re.findall(HEX,
        choose(log, '#elif LOG_POLY1_ORDER == 12\n', '#endif'))]
    tab = choose(log.split('\n.tab = {', 1)[1].split('\n.tab2 = {', 1)[0],
                 '#elif N == 128\n', '#endif')
    lt = [float.fromhex(x) for x in re.findall(HEX, tab)]
    if (len(ep), len(et), len(lp), len(near), len(lt)) != (4, 256, 5, 11, 256):
        raise ValueError('complete N128 primary coefficient/table populations')
    return ep, et, lp, near, lt


def table(name, words):
    b = Math(name, ['index'])
    b.jump('row_0_128', 'index')
    def rows(lo, hi):
        index, = b.block('row_%d_%d' % (lo, hi), 1)
        if hi - lo == 1:
            b.ret(b.c(words[lo])); return
        mid = (lo + hi) // 2
        b.branch(b.cmp('lt', index, b.c(mid)), 'row_%d_%d' % (lo, mid), [index],
                 'row_%d_%d' % (mid, hi), [index])
        rows(lo, mid); rows(mid, hi)
    rows(0, 128)
    return b.text()


def exponential(poly):
    b = Math('exp', ['x'])
    a = b.mask('x', ABS)
    b.branch(b.cmp('ge', a, b.c(INF)), 'nonfinite', ['x', a], 'tiny_test', ['x', a])
    x, a = b.block('nonfinite', 2)
    b.branch(b.cmp('gt', a, b.c(INF)), 'nan', [x], 'infinity', [x])
    x, = b.block('nan', 1); b.ret(b.add(x, x))
    x, = b.block('infinity', 1)
    b.ret(b.op('select', b.cmp('eq', x, b.c(INF)), b.c(INF), b.c(0)))
    x, a = b.block('tiny_test', 2)
    b.branch(b.cmp('lt', a, b.d(2.0**-54)), 'tiny', [x], 'large_test', [x, a])
    x, = b.block('tiny', 1); b.ret(b.add(b.d(1), x))
    x, a = b.block('large_test', 2)
    b.branch(b.cmp('ge', a, b.d(1024)), 'extreme', [x], 'reduce', [x, a])
    x, = b.block('extreme', 1)
    b.ret(b.op('select', b.cmp('eq', b.mask(x, SIGN), b.c(0)), b.c(INF), b.c(0)))
    x, a = b.block('reduce', 2)
    z = b.mul(b.d(float.fromhex('0x1.71547652b82fep0') * 128), x)
    ki = b.add(z, b.d(float.fromhex('0x1.8p52')))
    kd = b.sub(ki, b.d(float.fromhex('0x1.8p52')))
    r = b.fma(kd, b.d(float.fromhex('-0x1.62e42fefa0000p-8')), x)
    r = b.fma(kd, b.d(float.fromhex('-0x1.cf79abc9e3b3ap-47')), r)
    idx = b.mask(ki, 127)
    tail = b.local('exp_tail', idx)
    sbits = b.iadd(b.local('exp_scale', idx), b.shl(ki, 45))
    r2 = b.mul(r, r)
    p = b.fma(r, b.d(poly[1]), b.d(poly[0]))
    q = b.fma(r, b.d(poly[3]), b.d(poly[2]))
    tmp = b.fma(b.mul(r2, r2), q, b.fma(r2, p, b.add(tail, r)))
    b.branch(b.cmp('ge', a, b.d(512)), 'special', [x, tmp, sbits], 'ordinary', [tmp, sbits])
    t, scale = b.block('ordinary', 2); b.ret(b.fma(scale, t, scale))
    x, t, bits = b.block('special', 3)
    b.branch(b.cmp('eq', b.mask(x, SIGN), b.c(0)), 'overflow_scale', [t, bits], 'underflow_scale', [t, bits])
    t, bits = b.block('overflow_scale', 2)
    scale = b.isub(bits, b.c(1009 << 52))
    b.ret(b.mul(b.d(2.0**1009), b.fma(scale, t, scale)))
    t, bits = b.block('underflow_scale', 2)
    scale = b.iadd(bits, b.c(1022 << 52))
    y = b.fma(scale, t, scale)
    b.branch(b.cmp('lt', y, b.d(1)), 'subnormal_round', [scale, t, y], 'rescale', [y])
    scale, t, y = b.block('subnormal_round', 3)
    lo = b.fma(scale, t, b.sub(scale, y))
    hi = b.add(b.d(1), y)
    lo = b.add(b.add(b.sub(b.d(1), hi), y), lo)
    rounded = b.sub(b.add(hi, lo), b.d(1))
    b.jump('rescale', rounded)
    y, = b.block('rescale', 1)
    b.ret(b.mul(b.d(2.0**-1022), y))
    return b.text()

