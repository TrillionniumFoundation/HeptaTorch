import json
import struct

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


