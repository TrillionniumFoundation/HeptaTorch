#!/usr/bin/env python3
"""Emit an independent higher-precision tanh for ordinary F64 AD only.

All runtime arithmetic executes in HIA. Python computes only immutable rational
polynomial coefficients while emitting the source. This is not a MKL replica.
The previous noAD kernels and the corrected software-FMA VJP are unchanged.
Double-double arithmetic follows the error-free transform family also used by
SLEEF; its preserved Boost license and fixed source identities accompany this
package. The exponential polynomial here is an authored degree-24 Taylor
polynomial, with double-double rational coefficients, not SLEEF's minimax table.
"""
from fractions import Fraction
import hashlib
import json
import math
import re
import struct

PARENT_SHA256 = '6a808b80548cac9b6fe25c21934eaf4d1d412bf4d46dc0acc760d6d7e96de61f'
PARENT_BYTES = 7843422
PARENT_FUNCTIONS = 2474
FUNCTION = 'f64ad_precise_tanh_word'
PATTERN = rb'^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\n[\s\S]*?^end\n'

BEFORE = '''block element(se:mutbuf,xe:u64,ye:u64,ne:u64,ie:u64,oe:u64)
  w:u64 = call(se,xe,ie) {"function":"tget"}
  value:u64 = call(w,oe) {"function":"trans64_2448_word"}
  address:u64 = call(se,ye,ie) {"function":"taddr"}
  size:u64 = const() {"value":8}
  stored:u64 = call(se,address,size,value) {"function":"typed_store"}
  onee:u64 = const() {"value":1}
  next:u64 = int.add.wrap(ie,onee)
  jump loop(se,xe,ye,ne,next,oe)
'''

AFTER = '''block element(se:mutbuf,xe:u64,ye:u64,ne:u64,ie:u64,oe:u64)
  w:u64 = call(se,xe,ie) {"function":"tget"}
  tanh_op:u64 = const() {"value":15}
  use_precise_tanh:bool = compare.eq(oe,tanh_op)
  branch use_precise_tanh precise_element(se,xe,ye,ne,ie,oe,w) legacy_element(se,xe,ye,ne,ie,oe,w)
block precise_element(hp_sp:mutbuf,hp_xp:u64,hp_yp:u64,hp_np:u64,hp_ip:u64,hp_op:u64,hp_wp:u64)
  precise_value:u64 = call(hp_wp) {"function":"f64ad_precise_tanh_word"}
  jump store_element(hp_sp,hp_xp,hp_yp,hp_np,hp_ip,hp_op,precise_value)
block legacy_element(hp_sv:mutbuf,hp_xv:u64,hp_yv:u64,hp_nv:u64,hp_iv:u64,hp_ov:u64,hp_wv:u64)
  legacy_value:u64 = call(hp_wv,hp_ov) {"function":"trans64_2448_word"}
  jump store_element(hp_sv,hp_xv,hp_yv,hp_nv,hp_iv,hp_ov,legacy_value)
block store_element(hp_st:mutbuf,hp_xt:u64,hp_yt:u64,hp_nt:u64,hp_it:u64,hp_ot:u64,value:u64)
  address:u64 = call(hp_st,hp_yt,hp_it) {"function":"taddr"}
  size:u64 = const() {"value":8}
  stored:u64 = call(hp_st,address,size,value) {"function":"typed_store"}
  onee:u64 = const() {"value":1}
  next:u64 = int.add.wrap(hp_it,onee)
  jump loop(hp_st,hp_xt,hp_yt,hp_nt,next,hp_ot)
'''


def need(condition, message):
    if not condition:
        raise ValueError(message)


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def bits(value):
    return struct.unpack('<Q', struct.pack('<d', value))[0]


class Function:
    def __init__(self):
        self.lines = []
        self.labels = {}
        self.edges = []
        self.counter = 0

    def block(self, label, names):
        need(label not in self.labels, 'unique native block')
        self.labels[label] = len(names)
        args = [label + '_' + name for name in names]
        self.lines.append('block ' + label + '(' + ','.join(x + ':u64' for x in args) + ')')
        return args

    def emit(self, operation, values=(), attrs=None, kind='u64'):
        self.counter += 1
        name = 'hp' + str(self.counter)
        text = '  ' + name + ':' + kind + ' = ' + operation + '(' + ','.join(values) + ')'
        if attrs is not None:
            text += ' ' + json.dumps(attrs, separators=(',', ':'))
        self.lines.append(text)
        return name

    def const(self, value):
        return self.emit('const', attrs={'value': value})

    def call(self, name, *args):
        return self.emit('call', args, {'function': name})

    def op(self, name, *args):
        return self.emit(name, args, kind='bool' if name.startswith('compare.') else 'u64')

    def branch(self, condition, left, lv, right, rv):
        self.edges += [(left, len(lv)), (right, len(rv))]
        self.lines.append('  branch ' + condition + ' ' + left + '(' + ','.join(lv) + ') '
                          + right + '(' + ','.join(rv) + ')')

    def ret(self, value):
        self.lines.append('  ret(' + value + ')')

    def done(self):
        need(all(self.labels.get(name) == count for name, count in self.edges), 'whole branch arity')
        return ('fn ' + FUNCTION + '(start_x:u64) -> (u64) effects(read,write,trap) entry(start)\n'
                + '\n'.join(self.lines) + '\nend\n').encode()


def kernel():
    f = Function()
    x, = f.block('start', ['x'])
    magnitude = f.op('bit.and', x, f.const(0x7fffffffffffffff))
    nan = f.op('compare.gt', magnitude, f.const(0x7ff0000000000000))
    f.branch(nan, 'nan', [x], 'large_test', [x, magnitude])
    x, = f.block('nan', ['x'])
    f.ret(f.call('add64', x, x))
    x, a = f.block('large_test', ['x', 'magnitude'])
    large = f.op('compare.ge', a, f.const(bits(20.0)))
    f.branch(large, 'saturated', [x], 'small_test', [x, a])
    x, = f.block('saturated', ['x'])
    sign = f.op('bit.and', x, f.const(0x8000000000000000))
    f.ret(f.op('bit.or', sign, f.const(bits(1.0))))
    x, a = f.block('small_test', ['x', 'magnitude'])
    small = f.op('compare.lt', a, f.const(bits(2.0 ** -28)))
    f.branch(small, 'tiny', [x], 'evaluate', [x, a])
    x, = f.block('tiny', ['x'])
    f.ret(x)
    x, a = f.block('evaluate', ['x', 'magnitude'])
    sign = f.op('bit.and', x, f.const(0x8000000000000000))
    signmask = f.const(0x8000000000000000)
    zero = f.const(0)
    one = f.const(bits(1.0))

    def add(a, b): return f.call('add64', a, b)
    def sub(a, b): return f.call('sub64', a, b)
    def mul(a, b): return f.call('mul64', a, b)
    def div(a, b): return f.call('div64', a, b)
    def neg(a): return f.op('bit.xor', a, signmask)
    def fma(a, b, c): return f.call('native_elu_fma64', a, b, c)

    def ddadd(a, b):
        s = add(a[0], b[0])
        v = sub(s, a[0])
        error = add(sub(a[0], sub(s, v)), sub(b[0], v))
        return s, add(error, add(a[1], b[1]))

    def ddmul(a, b):
        product = mul(a[0], b[0])
        error = fma(a[0], b[0], neg(product))
        error = fma(a[1], b[0], error)
        error = fma(a[0], b[1], error)
        return product, error

    def ddmul_word(a, b):
        product = mul(a[0], b)
        return product, fma(a[1], b, fma(a[0], b, neg(product)))

    def dddiv(a, b):
        reciprocal = div(one, b[0])
        quotient = mul(a[0], reciprocal)
        product_error = fma(reciprocal, a[0], neg(quotient))
        reciprocal_error = fma(neg(b[1]), reciprocal, fma(neg(b[0]), reciprocal, one))
        correction = fma(quotient, reciprocal_error, fma(a[1], reciprocal, product_error))
        return quotient, correction

    # x2 is exactly twice |x|. Its reduced argument is bounded by 0.35.
    x2 = mul(a, f.const(bits(2.0)))
    qword = f.call('opt_in_round_rne_word', mul(x2, f.const(0x3ff71547652b82fe)), f.const(4))
    qzero = f.op('compare.eq', qword, zero)
    exponent = f.op('int.shr.checked', qword, f.const(52))
    shift = f.op('int.sub.wrap', f.const(1075), exponent)
    shift = f.emit('select', (qzero, zero, shift))
    mantissa = f.op('bit.or', f.op('bit.and', qword, f.const((1 << 52) - 1)), f.const(1 << 52))
    q = f.emit('select', (qzero, zero, f.op('int.shr.checked', mantissa, shift)))
    # Nearest binary64 ln(2) and its independently rounded residual.
    negative_ln2 = (f.const(0xbfe62e42fefa39ef), f.const(0xbc7abc9e3b39803f))
    reduced = ddadd((x2, zero), ddmul_word(negative_ln2, qword))
    coefficients = []
    for n in range(25):
        exact = Fraction(1, math.factorial(n))
        high = float(exact)
        low = float(exact - Fraction.from_float(high))
        coefficients.append((bits(high), bits(low)))
    polynomial = tuple(f.const(word) for word in coefficients[-1])
    for coefficient in reversed(coefficients[:-1]):
        polynomial = ddadd(ddmul(polynomial, reduced), tuple(f.const(word) for word in coefficient))
    half_q = f.op('int.shr.checked', q, f.const(1))
    rest_q = f.op('int.sub.wrap', q, half_q)
    def power(k):
        return f.op('int.shl.checked', f.op('int.add.wrap', k, f.const(1023)), f.const(52))
    scale1, scale2 = power(half_q), power(rest_q)
    exponential = tuple(mul(mul(word, scale1), scale2) for word in polynomial)
    numerator = ddadd(exponential, (neg(one), zero))
    denominator = ddadd(exponential, (one, zero))
    quotient = dddiv(numerator, denominator)
    result = add(*quotient)
    f.ret(f.op('bit.xor', result, sign))
    return f.done(), coefficients


def generate(parent):
    raw = parent if isinstance(parent, bytes) else parent.encode()
    need(identity(raw) == dict(bytes=PARENT_BYTES, sha256=PARENT_SHA256), 'exact entire FMA candidate parent')
    functions = {m[1].decode(): m[0] for m in re.finditer(PATTERN, raw, re.M)}
    need(len(functions) == PARENT_FUNCTIONS and FUNCTION not in functions, 'fixed full parent function census')
    old = functions['f64ad_compute']
    need(old.count(BEFORE.encode()) == 1 and AFTER.encode() not in raw, 'unique complete forward dispatch replacement')
    changed = old.replace(BEFORE.encode(), AFTER.encode())
    need(changed.replace(AFTER.encode(), BEFORE.encode()) == old, 'entire original forward function inverse')
    authored, coefficients = kernel()
    source = raw.replace(old, changed) + authored
    need(source.endswith(authored) and source[:-len(authored)].replace(changed, old) == raw,
         'entire original 2474-function source inverse')
    after = {m[1].decode(): m[0] for m in re.finditer(PATTERN, source, re.M)}
    need(len(after) == PARENT_FUNCTIONS + 1 and set(after) == set(functions) | {FUNCTION}, 'exact successor population')
    changed_names = [name for name in functions if functions[name] != after[name]]
    need(changed_names == ['f64ad_compute'], 'only AD forward dispatch modified')
    proof = dict(status='PASS_COMPLETE_SOURCE_INVERSE', complete_parent_inverse=True,
        parent=identity(raw), source=identity(source), parent_functions=PARENT_FUNCTIONS, functions=len(after),
        changed_functions=changed_names, added_functions=[FUNCTION], original_compute=identity(old),
        changed_compute=identity(changed), authored_kernel=identity(authored),
        all_other_functions_byte_identical=True, noAD_forward_kernels_byte_identical=True,
        corrected_fma_backward_byte_identical=True, mathematical_contract_changed=False,
        native_numerical_qualification_transferred=False, original_strict_parity_status='FAIL',
        edits=[dict(before=BEFORE, after=AFTER, occurrences=1)],
        algorithm='DD exp(2*abs(x)) via degree24 Taylor; DD (exp-1)/(exp+1); native software FMA',
        polynomial_coefficients=[dict(n=n, high_word=f'{h:016x}', low_word=f'{l:016x}')
                                 for n, (h, l) in enumerate(coefficients)],
        high_precision_not_correct_rounding_theorem=True, MKL_implementation_reproduced=False)
    return source, changed + authored, proof
