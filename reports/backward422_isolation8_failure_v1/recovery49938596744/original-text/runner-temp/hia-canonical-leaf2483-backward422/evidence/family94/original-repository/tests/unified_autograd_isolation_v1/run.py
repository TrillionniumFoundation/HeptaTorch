#!/usr/bin/env python3
"""Actual native tests for transaction-scoped selection of autograd session families."""
import argparse, hashlib, importlib.util, json, math, struct, sys, time, traceback
from pathlib import Path

HERE = Path(__file__).resolve().parent
FAMILY_OFFSET = 4088
FAMILIES = (217, 220)

def need(ok, message):
    if not ok:
        raise AssertionError(message)

def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module

def strides(shape):
    answer, step = [0] * len(shape), 1
    for i in range(len(shape) - 1, -1, -1):
        answer[i] = step
        step *= shape[i]
    return answer

def geometry(dtype, shape, step, offset, extent):
    words = [dtype, len(shape), offset, extent, *shape, *step]
    return struct.pack('<' + 'Q' * len(words), *words)

def raw16(words):
    return struct.pack('<' + 'H' * len(words), *words)

class Isolation:
    """Reuses only the pinned transport and complete Owner reader from branching."""
    def __init__(self, dtype, rank, family, wire, observer, binary, output):
        self.dtype, self.rank, self.family = dtype, rank, family
        self.spec = {'name': 'dtype%d-rank%d-family%d' % (dtype, rank, family)}
        self.wire, self.observer, self.output = wire, observer, output
        output.mkdir()
        self.session = wire.Session(binary, directory=output / 'transport')
        self.tokens, self.calls, self.events, self.owners = {}, [], [], []
        self.refusals = self.rollbacks = self.mode_checks = 0
        self.expected_mode = 0
        self.public_reference_pairs = 0
        self.neutral_no_binding_checks = 0
        self.neutral_allocation_prefix_checks = 0
        self.one = 0x3c00 if dtype == 5 else 0x3f80
        self.seed_words = [0x3800, 0xb400] if dtype == 5 else [0x3f00, 0xbe80]
        self.double_words = [0x3c00, 0xb800] if dtype == 5 else [0x3f80, 0xbf00]
        self.base_shape = [1] * (rank - 1) + [4]
        self.view_shape = [1] * (rank - 1) + [2]
        self.base_step = strides(self.base_shape)
        self.view_step = strides(self.view_shape)
        self.view_step[-1] = 2
        self.seed_step = self.view_step.copy()
        if rank == 64:
            self.view_step[0] = self.seed_step[0] = (1 << 63) - 1
        self.base_data = raw16([self.one] * 4)
        self.seed_data = raw16([0x3210, self.seed_words[0], 0x2222, self.seed_words[1], 0x1111])
        self.base_geo = geometry(dtype, self.base_shape, self.base_step, 0, 4)
        self.seed_geo = geometry(dtype, self.view_shape, self.seed_step, 1, 5)
        self.view_geo = geometry(dtype, self.view_shape, self.view_step, 0, 4)
        self.contiguous_geo = geometry(dtype, self.view_shape, strides(self.view_shape), 1, 4)

    def call(self, commands, label, error=0, readonly=False):
        try:
            records = B.Case.call(self, commands, label, error=error, readonly=readonly)
        except BaseException:
            # Preserve the post-frame Owner when a readonly/rollback assertion
            # fails, so the actual mismatch remains independently inspectable.
            try:
                failed = self.session.owner()
                self.retain_owner(label + '-failed-frame-owner', failed)
                mode = struct.unpack_from('<Q', failed['bytes'], FAMILY_OFFSET)[0] if failed['length'] >= 4096 else None
                self.events.append(dict(label=label, frame_assertion_failed=True, mode=mode,
                    expected_mode=self.expected_mode, owner_sha256=B.sha(failed['bytes'])))
            except BaseException as capture_error:
                self.events.append(dict(label=label, failed_owner_capture_error=str(capture_error)))
            raise
        owner = self.session.owner()
        need(owner['length'] >= 4096, (label, 'materialized complete state header'))
        observed = struct.unpack_from('<Q', owner['bytes'], FAMILY_OFFSET)[0]
        need(observed == self.expected_mode, (label, 'committed mode, no pending bit', observed, self.expected_mode))
        self.mode_checks += 1
        self.retain_owner(label + '-committed-mode', owner)
        self.events.append(dict(label=label, status=error, mode=observed, owner_sha256=B.sha(owner['bytes'])))
        return records

    def constructor(self, geo, data):
        return (147, 1, 1, self.wire.Payload(geo), len(geo), self.wire.Payload(data), len(data), 0)

    def setup(self, label):
        self.tokens = {}
        for name, geo, data in (('base', self.base_geo, self.base_data), ('seed', self.seed_geo, self.seed_data)):
            row, = self.call([self.constructor(geo, data)], label + '-create-' + name)
            need(row['value'] and not row['payload'], 'real distinct neutral Tensor')
            self.tokens[name] = row['value']
        row, = self.call([(202, 1, 1, self.tokens['base'], 0, 0, 0, 0)], label + '-enable-leaf')
        need(row['value'] == self.tokens['base'] and not row['payload'], 'same real leaf')
        row, = self.call([(211, 1, 1, self.tokens['base'], self.wire.Payload(self.view_geo), len(self.view_geo), 0, 0)], label + '-create-old-view')
        need(row['value'] and row['value'] not in self.tokens.values() and not row['payload'], 'real neutral op44 view')
        self.tokens['view'] = row['value']
        self.check_inputs(label + '-original-inputs')

    def backward(self, family):
        return (family, 1, 1, self.tokens['view'], self.tokens['seed'], int(family == 220), 0, 0)

    def view_command(self, family):
        op, action = (218, 1) if family == 217 else (221, 7)
        return (op, 1, action, self.tokens['base'], self.wire.Payload(self.contiguous_geo), len(self.contiguous_geo), 0, 0)

    def bad(self, family):
        return (family, 1, 99, self.tokens['view'], 0, 0, 0, 0)

    def reject(self, commands, label):
        self.call(commands, label, error=7)
        self.rollbacks += 1

    def check_inputs(self, label):
        owner = self.session.owner()
        memory = self.observer.Memory(owner['bytes'])
        for name in ('base', 'view', 'seed'):
            p = B.decode(memory, self.tokens[name], True, self.observer)
            v = p['image']
            shape = self.base_shape if name == 'base' else self.view_shape
            step = self.base_step if name == 'base' else self.view_step if name == 'view' else self.seed_step
            expected = dict(dtype=self.dtype, shape=shape, strides=step, numel=math.prod(shape),
                storage_offset_elements=1 if name == 'seed' else 0, storage_elements=5 if name == 'seed' else 4,
                version=0, requires_grad=int(name != 'seed'), is_view=int(name == 'view'),
                has_base=int(name == 'view'), logical_hex=(raw16(self.seed_words) if name == 'seed' else raw16([self.one] * math.prod(shape))).hex())
            need(v == expected and p['data'] == (self.seed_data if name == 'seed' else self.base_data), (label, name, 'complete input bytes and geometry unchanged'))
        self.retain_owner(label, owner)

    def acquire_release(self, label):
        before = self.session.owner()
        memory = self.observer.Memory(before['bytes'])
        node = memory.row(1, self.tokens['grad'])[6]
        need(memory.node(node)[25] == 1, 'one held gradient wrapper before acquire')
        row, = self.call([(217, 1, 2, self.tokens['base'], 0, 0, 0, 0)], label + '-acquire')
        need(row['value'] == self.tokens['grad'] and not row['payload'], 'same gradient with one additional acquired wrapper')
        after = self.session.owner()
        need(after['length'] == before['length'], 'acquire does not change Owner extent')
        differences = [i for i, (a, b) in enumerate(zip(before['bytes'], after['bytes'])) if a != b]
        need(differences, '217 acquisition is an actual public retain')
        at = differences[0] // 8 * 8
        expected = bytearray(before['bytes'])
        need(struct.unpack_from('<Q', expected, at)[0] == 1, 'old single public wrapper word')
        struct.pack_into('<Q', expected, at, (1 << 32) | 2)
        need(bytes(expected) == after['bytes'], 'only the exact protocol public-count word changes on acquisition')
        need(self.observer.Memory(after['bytes']).node(node)[25] == (1 << 32) | 2, 'acquisition belongs to the actual gradient descriptor')
        self.ack([(147, 1, 5, self.tokens['grad'], 0, 0, 0, 0)], label + '-release-extra-wrapper')
        restored = self.session.owner()
        need(restored['length'] == before['length'] and restored['bytes'] == before['bytes'], 'balanced wrapper acquire/release restores every Owner byte')
        self.public_reference_pairs += 1

    def publish(self, label):
        if self.family == 217 and 'grad' in self.tokens:
            self.acquire_release(label)
            return
        row, = self.call([(self.family, 1, 2, self.tokens['base'], 0, 0, 0, 0)], label,
            readonly=self.family == 220 and 'grad' in self.tokens)
        need(row['value'] and not row['payload'], 'real public gradient')
        if 'grad' in self.tokens:
            need(self.tokens['grad'] == row['value'], 'repeated backward keeps real grad identity')
        else:
            need(row['value'] not in self.tokens.values(), 'independent gradient')
            self.tokens['grad'] = row['value']
        if self.family == 217:
            self.acquire_release(label + '-second-wrapper')
        else:
            again, = self.call([(self.family, 1, 2, self.tokens['base'], 0, 0, 0, 0)], label + '-republish', readonly=True)
            need(row == again, '220 republication is read-only')

    def check_grad(self, times, label):
        op, query, read = (147, 2, 3) if self.family == 217 else (220, 4, 5)
        handle = self.tokens['grad']
        rows = self.call([(op, 1, query, handle, 0, 0, 0, 0), (op, 1, read, handle, 0, 0, 0, 0)], label, readonly=True)
        words = self.seed_words if times == 1 else self.double_words
        expected = raw16([words[0], 0, words[1], 0])
        need(rows[1]['payload'] == expected, (label, 'actual dyadic gradient bytes'))
        memory = self.observer.Memory(self.session.owner()['bytes'])
        grad = B.decode(memory, handle, True, self.observer)
        v, n = grad['image'], grad['descriptor']
        need(grad['data'] == expected and v['logical_hex'] == expected.hex(), 'complete raw16 gradient matches public result')
        need(v == dict(dtype=self.dtype, shape=self.base_shape, strides=self.base_step, numel=4,
            storage_offset_elements=0, storage_elements=4, version=times, requires_grad=0,
            is_view=0, has_base=0, logical_hex=expected.hex()), 'complete gradient geometry, flags and Version')
        metadata = struct.unpack('<' + 'Q' * (len(rows[0]['payload']) // 8), rows[0]['payload'])
        need(metadata == (1, self.dtype, self.rank, 4, 0, 4, n[27], n[28], times, 0, 0, 0, n[13], n[14], *self.base_shape, *self.base_step), 'complete public gradient metadata')
        value = handle if op == 147 else 1
        need(rows[0]['value'] == rows[1]['value'] == value, 'exact public read/query identity')
        if 'base' in self.tokens:
            base = B.decode(memory, self.tokens['base'], True, self.observer)
            need(n[27] != base['descriptor'][27] and n[28] != base['descriptor'][28], 'independent gradient Storage and Version')

    def release_all(self, label):
        for name in ('view', 'base', 'seed', 'grad'):
            if name not in self.tokens:
                continue
            if name in ('base', 'view'):
                op, action = 211, 4
            elif name == 'seed' or self.family == 217:
                op, action = 147, 5
            else:
                op, action = 220, 6
            self.ack([(op, 1, action, self.tokens.pop(name), 0, 0, 0, 0)], label + '-release-' + name)
        owner = self.session.owner()
        memory = self.observer.Memory(owner['bytes'])
        arena = self.observer.arena.inspect(memory, reclaimed=True)
        tables = self.observer.arena.live_tables(memory)
        holds = {page['hold_token'] for page in arena['descriptor_pages']}
        storage = {memory.row(6, h)[2] for h in holds}
        expected = {'1': set(), '2': storage, '3': set(), '4': set(), '5': set(), '6': holds, '7': set(), '8': set()}
        for kind, tokens in expected.items():
            need(set(tables[kind]) == tokens, (label, kind, 'exact final eight-table reclamation'))
        need(struct.unpack_from('<Q', owner['bytes'], FAMILY_OFFSET)[0] == self.family, 'session mode persists across complete Tensor reclamation')
        self.retain_owner(label + '-complete-reclamation', owner)

    def execute(self):
        self.setup('unselected')
        neutral_create = self.constructor(self.base_geo, self.base_data)
        for family in FAMILIES:
            self.reject([self.backward(family), self.bad(family)], 'unselected-backward-late-%d' % family)
            self.reject([neutral_create, self.backward(family), self.bad(family)], 'unselected-allocation-backward-late-%d' % family)
            self.reject([self.view_command(family), self.bad(family)], 'unselected-view-late-%d' % family)
            self.reject([self.bad(family)], 'unselected-failed-first-%d' % family)
        for first, second in ((217, 220), (220, 217)):
            self.reject([self.backward(first), self.backward(second)], 'unselected-mixed-%d-%d' % (first, second))
            self.reject([neutral_create, self.backward(first), self.backward(second)], 'unselected-allocation-mixed-%d-%d' % (first, second))
            self.reject([self.view_command(first), self.view_command(second)], 'unselected-mixed-views-%d-%d' % (first, second))
        need(self.expected_mode == 0, 'failed frames did not select a family')
        # Empty gradient reads/clears are neutral even after a rejected first
        # family frame. They must not turn an observation into a session lock.
        for opcode in (217, 220, 221):
            for action, expected_value in ((2, 0), (3, 1)):
                row, = self.call([(opcode, 1, action, self.tokens['base'], 0, 0, 0, 0)],
                    'unselected-empty-grad-%d-action%d' % (opcode, action), readonly=True)
                need(row['value'] == expected_value and not row['payload'], 'neutral empty gradient query/clear result')
                self.neutral_no_binding_checks += 1
        for opcode in (217, 220, 221):
            rows = self.call([neutral_create, (opcode, 1, 2, self.tokens['base'], 0, 0, 0, 0)],
                'neutral-allocation-plus-empty-grad-%d' % opcode)
            need(rows[0]['value'] and not rows[0]['payload'] and rows[1]['value'] == 0 and not rows[1]['payload'],
                'neutral allocation and empty gradient results')
            self.ack([(147, 1, 5, rows[0]['value'], 0, 0, 0, 0)], 'release-neutral-prefix-allocation-%d' % opcode)
            self.neutral_allocation_prefix_checks += 1
        self.check_inputs('after-unselected-refusals')
        self.expected_mode = self.family
        rows = self.call([(self.family, 1, 2, self.tokens['base'], 0, 0, 0, 0),
            (self.family, 1, 3, self.tokens['base'], 0, 0, 0, 0), self.backward(self.family),
            (self.family, 1, 2, self.tokens['base'], 0, 0, 0, 0)], 'commit-compound-backward-and-publication')
        need([r['value'] for r in rows[:3]] == [0, 1, 1] and all(not r['payload'] for r in rows),
            'successful compound frame executes empty get, empty clear and real backward')
        need(rows[3]['value'] and rows[3]['value'] not in self.tokens.values(), 'same compound frame publishes the actual gradient')
        self.tokens['grad'] = rows[3]['value']
        self.publish('publish-first-gradient')
        self.check_grad(1, 'first-gradient-data')
        self.check_inputs('after-first-gradient')

        foreign = 220 if self.family == 217 else 217
        clear = (self.family, 1, 3, self.tokens['base'], 0, 0, 0, 0)
        self.reject([self.backward(self.family), self.bad(self.family)], 'selected-backward-late')
        self.reject([clear, self.bad(self.family)], 'selected-clear-late')
        self.reject([neutral_create, self.backward(self.family), self.bad(self.family)], 'selected-allocation-backward-late')
        self.reject([self.backward(foreign)], 'selected-foreign-backward')
        self.reject([self.view_command(foreign)], 'selected-foreign-view')
        for first, second in ((self.family, foreign), (foreign, self.family)):
            self.reject([self.backward(first), self.backward(second)], 'selected-mixed-%d-%d' % (first, second))
        self.reject([neutral_create, self.backward(foreign)], 'selected-allocation-foreign')
        self.check_grad(1, 'unchanged-gradient-after-selected-refusals')
        self.check_inputs('unchanged-inputs-after-selected-refusals')

        self.ack([self.backward(self.family)], 'same-family-repeat-backward')
        self.publish('same-gradient-after-repeat')
        self.check_grad(2, 'accumulated-gradient-data')
        self.ack([clear], 'clear-real-binding')
        row, = self.call([(self.family, 1, 2, self.tokens['base'], 0, 0, 0, 0)], 'cleared-grad-is-None', readonly=True)
        need(row['value'] == 0 and not row['payload'], 'real binding cleared')
        self.check_grad(2, 'public-gradient-survives-clear')
        self.reject([(foreign, 1, 2, self.tokens['base'], 0, 0, 0, 0)], 'foreign-grad-query-after-clear')
        self.check_inputs('original-inputs-before-release')
        self.release_all('first-graph')

        # A fresh real neutral graph in the same session removes any dependence
        # of the foreign refusal on the earlier family's gradient layout.
        self.setup('selected-empty-session-reused')
        self.reject([self.backward(foreign)], 'foreign-backward-on-fresh-unbound-leaf')
        self.reject([self.view_command(foreign)], 'foreign-view-on-fresh-unbound-leaf')
        row, = self.call([self.view_command(self.family)], 'same-family-modern-view')
        need(row['value'] and row['value'] not in self.tokens.values() and not row['payload'], 'same-family modern view actually created')
        modern = row['value']
        owner = self.session.owner()
        p = B.decode(self.observer.Memory(owner['bytes']), modern, True, self.observer)
        need(p['image']['shape'] == self.view_shape and p['image']['strides'] == strides(self.view_shape)
            and p['image']['logical_hex'] == raw16([self.one, self.one]).hex()
            and p['image']['is_view'] == p['image']['has_base'] == 1, 'modern view positive control geometry and data')
        query_op, query, read, drop = (211, 2, 3, 4) if self.family == 217 else (221, 8, 9, 10)
        records = self.call([(query_op, 1, query, modern, 0, 0, 0, 0), (query_op, 1, read, modern, 0, 0, 0, 0)], 'modern-view-read', readonly=True)
        need(records[1]['payload'] == raw16([self.one, self.one]), 'actual modern view public data')
        self.ack([(query_op, 1, drop, modern, 0, 0, 0, 0)], 'release-modern-view')
        self.check_inputs('fresh-inputs-survive-foreign-refusals')
        self.release_all('second-graph')
        need(self.refusals == self.rollbacks == 25 and self.mode_checks == len(self.calls), 'complete isolation control denominator')
        need(self.public_reference_pairs == (2 if self.family == 217 else 0), 'family-specific gradient publication contract')
        need(self.neutral_no_binding_checks == 6 and self.neutral_allocation_prefix_checks == 3, 'all neutral empty gradient API checks')
        self.session.finish()
        self.save()
        return dict(name=self.spec['name'], dtype=self.dtype, rank=self.rank, family=self.family,
            status='PASS_NATIVE_AUTOGRAD_SESSION_ISOLATION_CASE', frames=self.session.frames,
            exact_owner_refusals=self.refusals, committed_backwards=2, modern_view_positive_controls=1,
            committed_mode_checks=self.mode_checks, complete_reclamations=2,
            balanced_public_reference_pairs=self.public_reference_pairs,
            neutral_no_binding_checks=self.neutral_no_binding_checks,
            neutral_allocation_prefix_checks=self.neutral_allocation_prefix_checks, successful_compound_selection_frames=1,
            failed_first_family_does_not_lock=True, mixed_frames_checked_in_both_orders=True,
            retained_public_gradient_checked=True, no_pending_selector_committed=True,
            mode_preserved_after_complete_tensor_reclamation=True)

def main():
    global B
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--binary', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--repository', type=Path, default=HERE.parents[1])
    parser.add_argument('--case', action='append', help='Diagnostic case name; a selection never reports complete8.')
    args = parser.parse_args()
    need(__debug__, 'assertions enabled')
    repo, binary = args.repository.resolve(strict=True), args.binary.resolve(strict=True)
    branch = repo / 'tests/typed_backward_branching_v1'
    sys.path.insert(0, str(branch))
    B = load(branch / 'run.py', 'isolation_transport')
    Runner = type('Runner', (Isolation, B.Case), {})
    wire, observer, dependencies = B.dependencies(repo)
    out = args.output.resolve()
    out.mkdir(parents=True, exist_ok=False)
    report = dict(schema='heptatorch.unified-autograd.session-isolation.v1', status='RUNNING',
        binary=B.identity(binary), dependencies=dependencies, actual_native_executed=False,
        actual_torch_executed=False, full_pytorch_rewrite_complete=False,
        family_control_byte_offset=FAMILY_OFFSET, tested_family_opcodes=[217, 218, 220, 221],
        opcode168_positive_control_executed=False, family_interoperation_supported=False, cases=[])
    current = None
    started = time.monotonic()
    try:
        paths = (HERE / 'run.py', branch / 'run.py', branch / 'scenarios.py')
        report['producer_files'] = {str(p): B.identity(p) for p in paths}
        for p in paths:
            target = out / 'producer' / ('branching' if p.parent == branch else 'isolation') / p.name
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(p.read_bytes())
        specs = [(d, r, f) for d in (5, 6) for r in (5, 64) for f in FAMILIES]
        names = {'dtype%d-rank%d-family%d' % s for s in specs}
        need(not args.case or set(args.case) <= names, 'diagnostic cases exist')
        for spec in specs:
            name = 'dtype%d-rank%d-family%d' % spec
            if args.case and name not in args.case:
                continue
            current = Runner(*spec, wire, observer, binary, out / name)
            report['actual_native_executed'] = True
            row = current.execute()
            report['cases'].append(row)
            current = None
            print(json.dumps(row, sort_keys=True), flush=True)
            B.dump(out / 'report.json', report)
        need(B.identity(binary) == report['binary'], 'native executable unchanged')
        for path, expected in report['producer_files'].items():
            need(B.identity(path) == expected, 'producer unchanged')
        for expected in dependencies.values():
            need(B.identity(expected['path']) == expected, 'pinned reader and transport unchanged')
        complete = not bool(args.case)
        need(len(report['cases']) == (len(set(args.case)) if args.case else 8), 'complete declared native population')
        report.update(status='PASS_NATIVE_AUTOGRAD_SESSION_ISOLATION', complete8=complete,
            cases_executed=len(report['cases']), exact_owner_refusals=sum(r['exact_owner_refusals'] for r in report['cases']),
            committed_backwards=sum(r['committed_backwards'] for r in report['cases']),
            modern_view_positive_controls=sum(r['modern_view_positive_controls'] for r in report['cases']),
            neutral_no_binding_checks=sum(r['neutral_no_binding_checks'] for r in report['cases']),
            neutral_allocation_prefix_checks=sum(r['neutral_allocation_prefix_checks'] for r in report['cases']),
            successful_compound_selection_frames=sum(r['successful_compound_selection_frames'] for r in report['cases']),
            complete_reclamations=sum(r['complete_reclamations'] for r in report['cases']),
            frames=sum(r['frames'] for r in report['cases']))
    except BaseException as error:
        report.update(status='FAIL_NATIVE_AUTOGRAD_SESSION_ISOLATION', error_type=type(error).__name__,
            error=str(error), traceback=traceback.format_exc())
        if current is not None:
            current.abort()
        raise
    finally:
        report['elapsed_seconds'] = time.monotonic() - started
        B.dump(out / 'report.json', report)
    print(json.dumps({k: report[k] for k in ('status', 'complete8', 'cases_executed', 'exact_owner_refusals', 'committed_backwards', 'frames')}, sort_keys=True), flush=True)

if __name__ == '__main__':
    main()
