"""Derive a strictly bounded legacy F32 workspace family; no execution claim."""
from pathlib import Path
import hashlib
import json
import re

HERE = Path(__file__).resolve().parent
READER = 'r43_local_getw_alpha_f64_partition_r39_v1'


def pin(b):
    return {'bytes': len(b), 'sha256': hashlib.sha256(b).hexdigest()}


def enc(x):
    return (json.dumps(x, sort_keys=True, indent=2) + '\n').encode()


class Emit:
    def __init__(self, prefix):
        self.prefix = prefix; self.lines = []; self.i = 0

    def line(self, text):
        self.lines.append(text)

    def op(self, typ, text):
        self.i += 1; name = self.prefix + str(self.i)
        self.line('  ' + name + ':' + typ + ' = ' + text)
        return name

    def const(self, value):
        return self.op('bool' if type(value) is bool else 'u64', 'const() ' + json.dumps({'value': value}, separators=(',', ':')))

    def call(self, function, *args):
        return self.op('u64', 'call(' + ','.join(args) + ') ' + json.dumps({'function': function}, separators=(',', ':')))

    def field(self, state, pointer, offset, reader=READER):
        at = self.op('u64', 'int.add.wrap(' + pointer + ',' + self.const(offset) + ')')
        return self.call(reader, state, at)

    def compare(self, relation, a, b):
        return self.op('bool', 'compare.' + relation + '(' + a + ',' + b + ')')

    def all(self, values):
        value = values[0]
        for other in values[1:]:
            value = self.op('bool', 'bool.and(' + value + ',' + other + ')')
        return value

    def text(self):
        return '\n'.join(self.lines) + '\n'


def change(name, pairs, out):
    before = (HERE / 'source' / (name + '.hepta')).read_text()
    value = before; steps = []
    for a, b in pairs:
        assert value.count(a) == 1 and a != b
        new = value.replace(a, b)
        assert new.count(b) == 1 and new.replace(b, a) == value
        steps.append({'input': pin(value.encode()), 'before': a, 'after': b, 'output': pin(new.encode())})
        value = new
    record = {'before': {**pin(before.encode()), 'whole_utf8': before},
              'after': {**pin(value.encode()), 'whole_utf8': value}, 'steps': steps,
              'delta': {'assignments': len(re.findall(r'^  .* = ', value, re.M)) - len(re.findall(r'^  .* = ', before, re.M)),
                        'blocks': len(re.findall(r'^block ', value, re.M)) - len(re.findall(r'^block ', before, re.M))}}
    (out / (name + '.hepta')).write_text(value)
    (out / (name + '.inverse.json')).write_bytes(enc(record))
    return record


def main():
    out = HERE / 'low-f32-workspace-candidate-v1'; out.mkdir(exist_ok=False)
    e = Emit('copy54w')
    e.line('block copy54_workspace_scope(c54ws:mutbuf,c54wn:u64)')
    p = e.call('dptr', 'c54ws', 'c54wn')
    rank = e.call(READER, 'c54ws', p)
    dtype = e.field('c54ws', p, 576); kind = e.field('c54ws', p, 40)
    req = e.field('c54ws', p, 32); count = e.field('c54ws', p, 8)
    zero = e.const(0); one = e.const(1)
    status = e.call(READER, 'c54ws', zero)
    scope = e.all([e.compare('le', rank, e.const(4)), e.compare('eq', dtype, zero),
                   e.compare('eq', kind, zero), e.compare('eq', req, one),
                   e.compare('le', count, e.const(256)), e.compare('eq', status, zero)])
    e.line(f'  branch {scope} copy54_workspace_load(c54ws,c54wn,{p},{count}) copy54_workspace_no(c54ws,c54wn)')
    e.line('block copy54_workspace_load(c54ls:mutbuf,c54ln:u64,c54lp:u64,c54lc:u64)')
    work = e.field('c54ls', 'c54lp', 160); hold = e.field('c54ls', 'c54lp', 256)
    row = e.call('so_slot_lookup', 'c54ls', e.const(6), hold)
    present = e.compare('ne', row, e.const(0))
    e.line(f'  branch {present} copy54_workspace_storage(c54ls,c54ln,c54lc,{work},{row}) copy54_workspace_no(c54ls,c54ln)')
    e.line('block copy54_workspace_storage(c54hs:mutbuf,c54hn:u64,c54hc:u64,c54hw:u64,c54hr:u64)')
    refs = e.field('c54hs', 'c54hr', 24, 'so_uget')
    storage = e.field('c54hs', 'c54hr', 16, 'so_uget')
    row = e.call('so_storage_live', 'c54hs', storage)
    ok = e.all([e.compare('eq', refs, e.const(1)), e.compare('ne', row, e.const(0))])
    e.line(f'  branch {ok} copy54_workspace_extent(c54hs,c54hn,c54hc,c54hw,{row}) copy54_workspace_no(c54hs,c54hn)')
    e.line('block copy54_workspace_extent(c54es:mutbuf,c54en:u64,c54ec:u64,c54ew:u64,c54er:u64)')
    data = e.field('c54es', 'c54er', 16, 'so_uget')
    extent = e.field('c54es', 'c54er', 24, 'so_uget')
    refs = e.field('c54es', 'c54er', 40, 'so_uget')
    pointer = e.op('u64', 'int.add.checked(' + e.const(9223372036854775808) + ',' + data + ')')
    length = e.op('u64', 'int.mul.checked(c54ec,' + e.const(4) + ')')
    ok = e.all([e.compare('eq', 'c54ew', pointer), e.compare('eq', extent, length), e.compare('ne', refs, e.const(0))])
    e.line(f'  branch {ok} copy54_workspace_yes(c54es,c54en) copy54_workspace_no(c54es,c54en)')
    e.line('block copy54_workspace_yes(c54ys:mutbuf,c54yn:u64)')
    value = e.const(True); e.line(f'  jump metadata(c54ys,c54yn,{value})')
    e.line('block copy54_workspace_no(c54ns:mutbuf,c54nn:u64)')
    value = e.const(False); e.line(f'  jump metadata(c54ns,c54nn,{value})')
    basic = change('scanad3845_basic', [
        ('  branch v3 metadata(start_s,start_node) no()\n', '  branch v3 copy54_workspace_scope(start_s,start_node) no()\n'),
        ('block metadata(metadata_s:mutbuf,metadata_node:u64)\n', 'block metadata(metadata_s:mutbuf,metadata_node:u64,copy54_workspace_valid:bool)\n'),
        ('  v17:u64 = bit.or(v13,v16)\n', '  copy54_workspace_word:u64 = select(copy54_workspace_valid,v9,v16)\n  v17:u64 = bit.or(v13,copy54_workspace_word)\n'),
        ('  v37:u64 = bit.or(v33,v36)\n', '  copy54_workspace_hold:u64 = select(copy54_workspace_valid,v9,v36)\n  v37:u64 = bit.or(v33,copy54_workspace_hold)\n'),
        ('end\n', e.text() + 'end\n'),
    ], out)
    e = Emit('copy54l')
    e.line('block copy54_f32_select(c54fs:mutbuf,c54fn:u64,c54ft:u64)')
    selected = e.compare('eq', 'c54ft', e.const(0))
    e.line(f'  branch {selected} copy54_f32_rank(c54fs,c54fn) start(c54fs,c54fn)')
    e.line('block copy54_f32_rank(c54rs:mutbuf,c54rn:u64)')
    p = e.call('dptr', 'c54rs', 'c54rn'); rank = e.call(READER, 'c54rs', p)
    work = e.field('c54rs', p, 160)
    selected = e.all([e.compare('le', rank, e.const(4)), e.compare('gt', work, e.const(0))])
    e.line(f'  branch {selected} r41_f64(c54rs,c54rn) start(c54rs,c54rn)')
    leaf = change('retainedlayout_leaf_valid', [
        ('  branch r41_double r41_f64(r41_s,r41_node) start(r41_s,r41_node)\n',
         '  branch r41_double r41_f64(r41_s,r41_node) copy54_f32_select(r41_s,r41_node,r41_dtype)\n'),
        ('end\n', e.text() + 'end\n'),
    ], out)
    record = {'schema': 'r54.copy112.low-f32-owned-workspace-candidate.v1',
              'functions': {'scanad3845_basic': basic, 'retainedlayout_leaf_valid': leaf},
              'scope': {'dtype': 0, 'kind': 0, 'requires_grad': 1, 'max_rank': 4, 'max_numel': 256,
                        'sticky_error': 0, 'complete_owned_workspace': True},
              'workspace_derivation': 'The complete owned branch of normalization_activation_original_workspace_valid_r46_v1: exact slot kind6; hold refs1; live storage; relative data pointer; length4*numel; positive storage references.',
              'preserved': ['Complete geometry and all other basic metadata fields.', 'All416/424/432 conditions.',
                            'Complete UID/storage/version/root census.', 'Original leaf strict, binding, nonoverlap and <=256.'],
              'new_functions': 0, 'native_executed': False, 'full_copy112_executed': False}
    (out / 'COMPLETE_CANDIDATE.json').write_bytes(enc(record))
    print(json.dumps({n: r['delta'] for n, r in record['functions'].items()}, sort_keys=True))


if __name__ == '__main__':
    main()
