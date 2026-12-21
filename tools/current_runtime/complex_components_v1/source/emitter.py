import json

class Function:
    def __init__(self, name):
        self.name, self.lines, self.index = name, [], 0
    def block(self, label, **params):
        names = {k: (k if label == 'start' else label + '_' + k) for k in params}
        sig = ','.join(names[k] + ':' + params[k] for k in params)
        if label == 'start':
            self.lines.append(f'fn {self.name}({sig}) -> (u64) effects(read,write,trap) entry(start)')
        self.lines.append(f'block {label}({sig})')
        return tuple(names.values())
    def op(self, typ, opcode, *args, attrs=None):
        self.index += 1
        name = 'x' + str(self.index)
        extra = '' if attrs is None else ' ' + json.dumps(attrs, separators=(',', ':'))
        self.lines.append(f'  {name}:{typ} = {opcode}(' + ','.join(args) + ')' + extra)
        return name
    def c(self, value):
        return self.op('u64', 'const', attrs={'value': value})
    def call(self, name, *args):
        return self.op('u64', 'call', *args, attrs={'function': name})
    def get(self, s, p, offset, slot=False):
        at = p if offset == 0 else self.op('u64', 'int.add.wrap', p, self.c(offset))
        return self.call('so_uget' if slot else 'getw', s, at)
    def put(self, s, p, offset, value, slot=False):
        at = p if offset == 0 else self.op('u64', 'int.add.wrap', p, self.c(offset))
        return self.call('so_uput' if slot else 'putw', s, at, value)
    def cmp(self, name, a, b):
        return self.op('bool', 'compare.' + name, a, b)
    def all(self, *conditions):
        result = conditions[0]
        for item in conditions[1:]:
            result = self.op('bool', 'bool.and', result, item)
        return result
    def jump(self, name, *args):
        self.lines.append('  jump ' + name + '(' + ','.join(args) + ')')
    def branch(self, condition, yes, yargs, no, nargs):
        self.lines.append('  branch ' + condition + ' ' + yes + '(' + ','.join(yargs) + ') ' + no + '(' + ','.join(nargs) + ')')
    def ret(self, result):
        self.lines.append('  ret(' + result + ')')
    def failures(self):
        self.block('failed'); self.ret(self.c(0))
        for label, status in [('domain_error', 5), ('state_error', 9)]:
            (s,) = self.block(label, s='mutbuf')
            self.ret(self.call('terror', s, self.c(status)))
    def raw(self):
        return ('\n'.join(self.lines) + '\nend\n').encode()
