"""Execute complete current HIA control flow with explicitly declared callees cut.

This is a control-flow boundary check, not a full native execution or proof of
public reachability of synthetic queue states. Current getw/putw/dptr/terror
and the named complete queue/sync functions execute from their exact source.
"""
from pathlib import Path
import hashlib
import json
import re
import struct

BASE = Path('/workspace/scratch/d5c0a953b5f8/sgd-original3043-performance-audit-v1')
OUT = Path(__file__).resolve().parent
MASK = (1 << 64) - 1


def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


class VM:
    def __init__(self, source, locators):
        self.source, self.locators = source, locators
        self.parsed, self.used, self.cuts = {}, set(), {}
        self.events, self.steps = [], 0

    def function(self, name):
        if name not in self.parsed:
            q = self.locators[name]
            text = self.source[q['start']:q['end']].decode()
            lines = text.splitlines()
            header = re.fullmatch(r'fn ([A-Za-z0-9_]+)\((.*)\) -> \(([^)]*)\) effects\([^)]*\) entry\(([^)]*)\)', lines[0])
            assert header and header[1] == name
            blocks, current = {}, None
            for line in lines[1:]:
                if line.startswith('block '):
                    m = re.fullmatch(r'block ([A-Za-z0-9_]+)\((.*)\)', line)
                    assert m and m[1] not in blocks
                    args = [a.split(':')[0] for a in m[2].split(',')] if m[2] else []
                    current = dict(args=args, lines=[])
                    blocks[m[1]] = current
                elif line.strip() and line != 'end':
                    assert current is not None
                    current['lines'].append(line.strip())
            self.parsed[name] = (header[4], blocks, text)
        self.used.add(name)
        return self.parsed[name]

    def call(self, name, args):
        if name in self.cuts:
            self.events.append(dict(kind='explicit_callee_cut', function=name, arguments=[x if not isinstance(x, bytearray) else 'OWNER' for x in args]))
            return self.cuts[name](*args)
        block, blocks, text = self.function(name)
        values = tuple(args)
        env = {}
        while True:
            self.steps += 1
            assert self.steps < 1000000, 'bounded exact HIA control flow'
            b = blocks[block]
            assert len(values) == len(b['args']), (name, block)
            env.update(zip(b['args'], values))
            for line in b['lines']:
                self.steps += 1
                assert self.steps < 1000000
                if line.startswith('ret('):
                    keys = line[4:-1].split(',') if line[4:-1] else []
                    assert len(keys) == 1
                    return env[keys[0]]
                if line.startswith('jump ') or line.startswith('branch '):
                    edges = re.findall(r'([A-Za-z0-9_]+)\(([^)]*)\)', line)
                    if line.startswith('jump '):
                        assert len(edges) == 1
                        target = edges[0]
                    else:
                        assert len(edges) == 2
                        condition = line.split()[1]
                        target = edges[0 if env[condition] else 1]
                    block = target[0]
                    values = tuple(env[k] for k in target[1].split(',')) if target[1] else ()
                    break
                m = re.fullmatch(r'([A-Za-z0-9_]+)(?::([A-Za-z0-9_]+))? = ([A-Za-z0-9_.]+)\(([^)]*)\)(?: (\{.*\}))?', line)
                assert m, (name, line)
                dest, typ, op = m[1], m[2], m[3]
                xs = [env[k] for k in m[4].split(',')] if m[4] else []
                attr = json.loads(m[5]) if m[5] else {}
                if op == 'const': result = attr['value']
                elif op == 'call': result = self.call(attr['function'], xs)
                elif op == 'int.add.wrap': result = (xs[0] + xs[1]) & MASK
                elif op == 'int.sub.wrap': result = (xs[0] - xs[1]) & MASK
                elif op == 'int.mul.wrap': result = (xs[0] * xs[1]) & MASK
                elif op == 'int.cast': result = xs[0] & ((1 << (8 if typ == 'u8' else 32 if typ == 'u32' else 64)) - 1)
                elif op in ('int.shl.checked', 'int.shr.checked'):
                    assert 0 <= xs[1] < 64
                    result = ((xs[0] << xs[1]) & MASK) if op == 'int.shl.checked' else xs[0] >> xs[1]
                elif op == 'bit.and': result = xs[0] & xs[1]
                elif op == 'bit.or': result = xs[0] | xs[1]
                elif op == 'bool.and': result = bool(xs[0] and xs[1])
                elif op == 'bool.or': result = bool(xs[0] or xs[1])
                elif op == 'bool.not': result = not xs[0]
                elif op == 'compare.eq': result = xs[0] == xs[1]
                elif op == 'compare.ne': result = xs[0] != xs[1]
                elif op == 'compare.ge': result = xs[0] >= xs[1]
                elif op == 'compare.gt': result = xs[0] > xs[1]
                elif op == 'compare.le': result = xs[0] <= xs[1]
                elif op == 'compare.lt': result = xs[0] < xs[1]
                elif op == 'select': result = xs[1] if xs[0] else xs[2]
                elif op == 'buffer.len': result = len(xs[0])
                elif op == 'buffer.load': result = xs[0][xs[1]]
                elif op == 'buffer.store':
                    assert 0 <= xs[1] < len(xs[0]) and 0 <= xs[2] < 256
                    self.events.append(dict(kind='byte_store', function=name, offset=xs[1], before=xs[0][xs[1]], after=xs[2]))
                    xs[0][xs[1]] = xs[2]
                    result = None
                else: raise AssertionError(('unsupported original operation', name, op))
                if dest != '_': env[dest] = result
            else:
                raise AssertionError(('missing terminator', name, block))


def word(state, offset, value=None):
    if value is None:
        return struct.unpack_from('<Q', state, offset)[0]
    struct.pack_into('<Q', state, offset, value)


def descriptor(node):
    return 16384 + 672 * node


def make_state(end=5):
    s = bytearray(32768)
    word(s, 8, end)
    word(s, 4096, 16384)
    return s


def set_node(s, n, **fields):
    for k, v in fields.items():
        word(s, descriptor(n) + int(k[1:]), v)


def main():
    source = (BASE / 'runtime.hepta').read_bytes()
    assert pin(source) == dict(bytes=15712633, sha256='8dda68d14ba883b73ff82eb8d046def26385d5cf98b7e0b8fd6cbbbceb949395')
    loc = json.loads((BASE / 'HIA_FUNCTION_LOCATORS.json').read_bytes())
    results, used = [], set()

    def save(name, vm, before, after, value, **extra):
        used.update(vm.used)
        results.append(dict(case=name, before=pin(before), after=pin(after), result=value, steps=vm.steps, events=vm.events, executed_complete_functions=sorted(vm.used), **extra))

    vm, s = VM(source, loc), make_state()
    before = bytes(s)
    value = vm.call('finish_command', (s, word(s, 8)))
    assert value == 1 and s == before and not vm.cuts
    save('quiescent_finish_with_floor_equal_end_is_byte_unchanged', vm, before, s, value, explicit_cuts=[])

    vm, s = VM(source, loc), make_state(4)
    for n in (1, 2, 3): set_node(s, n, f304=1, f200=0, f208=0)
    word(s, 3968, 1); word(s, 3976, 2)
    set_node(s, 1, f424=2, f432=1); set_node(s, 2, f432=1)

    def release_graph(state, node):
        word(state, descriptor(node) + 304, 0)
        if node == 1:
            assert vm.call('retained_gc_enqueue_original', (state, 3)) == 1
        return 1

    vm.cuts['graph_node_release'] = release_graph
    before = bytes(s); value = vm.call('graph_collect_since', (s, 4))
    assert value == 1 and word(s, 8) == 4 and word(s, 3968) == word(s, 3976) == 0
    assert all(word(s, descriptor(n) + 304) == 0 for n in (1, 2, 3))
    save('queue_loop_drains_new_enqueues_at_fixed_end', vm, before, s, value, explicit_cuts=['graph_node_release'], cut_scope='release clears its node and the first release calls the complete original enqueue on node3; no node allocation')

    vm, s = VM(source, loc), make_state(4)
    set_node(s, 1, f304=1, f432=1)
    set_node(s, 2, f304=1, f208=1)
    set_node(s, 3, f304=1, f208=1, f600=1, f576=4, f40=17, f32=1)
    word(s, 3968, 1); word(s, 3976, 1)

    def graph_release(state, node):
        word(state, descriptor(node) + 304, 0)
        return 1

    def tensor_release(state, node):
        assert node == 3
        word(state, descriptor(node) + 304, 0)
        return vm.call('node_release', (state, 2))

    vm.cuts.update(graph_node_release=graph_release, tensor_row_release=tensor_release,
                   gradient_gc_enqueue=lambda state, node: vm.call('retained_gc_enqueue_original', (state, node)))
    before = bytes(s); value = vm.call('finish_command', (s, 3))
    assert value == 1 and word(s, 3968) == word(s, 3976) == 2 and word(s, descriptor(2) + 304) == 1
    save('post_release_can_enqueue_after_first_queue_loop', vm, before, s, value, explicit_cuts=sorted(vm.cuts), cut_scope='post-release clears clone3 and calls complete node_release(parent2); enqueue uses complete original retained enqueue; synthetic state is not a native reachability claim')
    first_return = bytes(s)
    vm.events = []; vm.steps = 0
    value = vm.call('graph_collect_since', (s, word(s, 8)))
    assert value == 1 and word(s, 8) == 4 and word(s, 3968) == word(s, 3976) == 0 and word(s, descriptor(2) + 304) == 0
    save('public_success_tail_floor_equal_end_drains_post_release_queue', vm, first_return, s, value, explicit_cuts=sorted(vm.cuts))

    vm, s = VM(source, loc), make_state(3)
    for n in (1, 2): set_node(s, n, f304=1, f432=1)
    set_node(s, 1, f424=2)
    word(s, 3968, 1); word(s, 3976, 2)
    vm.cuts['graph_node_release'] = lambda state, node: vm.call('terror', (state, 9))
    before = bytes(s); value = vm.call('graph_collect_since', (s, 3))
    assert value == 0 and word(s, 0) == 9 and word(s, 3968) == 2
    save('failed_release_does_not_prove_quiescence', vm, before, s, value, explicit_cuts=['graph_node_release'], negative_boundary=True, cut_scope='deliberately failing release; does not establish public reachability from a valid Owner state')

    for base_requires in (0, 1):
        vm, s = VM(source, loc), make_state(5)
        set_node(s, 1, f304=1, f32=base_requires, f600=3, f320=1, f576=4, f216=1, f224=1)
        for n in (2, 3, 4):
            set_node(s, n, f304=1, f32=1-base_requires, f240=1, f640=1, f648=1, f320=n, f576=4, f216=1, f224=1, f664=3 if n==3 else 1, f40=17 if n==4 else 0)
        vm.cuts['rankn_adview_common_private_base'] = lambda state, node, generation: vm.call('dptr', (state, node))
        before = bytes(s); value = vm.call('to_view_sync_requires', (s,))
        assert value == 1 and word(s, descriptor(2)+32)==base_requires
        assert word(s, descriptor(3)+32)==word(s, descriptor(4)+32)==1
        first = bytes(s); again = vm.call('to_view_sync_requires', (s,))
        assert again == 1 and bytes(s) == first
        changed = [i for i,(a,b) in enumerate(zip(before,s)) if a!=b]
        assert set(changed) <= {descriptor(n)+32 for n in (2,3,4)}
        save('view_sync_idempotent_nonview_root_requires_%d'%base_requires, vm, before, s, value, explicit_cuts=['rankn_adview_common_private_base'], repeated_complete_call_equal=True, cut_scope='private-base validator returns the fixed root descriptor; complete to_view_base_node still checks root non-view fields, age, storage pair and dtype')

    for invalid_offset in (664, 408):
        vm, s = VM(source, loc), make_state(3)
        set_node(s,1,f304=1,f600=1,f320=1,f576=4,f216=1,f224=1)
        set_node(s,2,f304=1,f240=1,f640=1,f648=1,f320=2,f576=4,f216=1,f224=1,f664=1)
        word(s,descriptor(1)+invalid_offset,1)
        vm.cuts['rankn_adview_common_private_base'] = lambda state,node,generation:vm.call('dptr',(state,node))
        before=bytes(s);value=vm.call('to_view_base_node',(s,2))
        assert value==0 and word(s,0)==9 and word(s,descriptor(2)+32)==0
        save('nonplain_base_%d_is_rejected_before_sync_write'%invalid_offset,vm,before,s,value,explicit_cuts=['rankn_adview_common_private_base'],negative_boundary=True)

    exact=[]
    for n in sorted(used):
        q=loc[n];raw=source[q['start']:q['end']]
        exact.append(dict(name=n,offset=q['start'],**pin(raw),whole_utf8=raw.decode()))
    data=dict(schema='r54.inspection.independent-HIA-boundary-cuts.v1',status='PASS_EXACT_CONTROL_FLOW_WITH_EXPLICIT_CUTS_ONLY',runtime=pin(source),checks=len(results),results=results,all_actual_executed_function_bodies=exact,native_executed=False,full_HIA_closure_executed=False,public_reachability_of_synthetic_states_proven=False,original3043_qualification=None,full_SOURCE_qualification=None)
    raw=(json.dumps(data,sort_keys=True,indent=2)+'\n').encode()
    (OUT/'INDEPENDENT_HIA_QUEUE_ACTUAL.json').write_bytes(raw)
    print(json.dumps(dict(status=data['status'],checks=len(results),complete_function_bodies=len(exact),output=pin(raw))))


if __name__=='__main__':main()
