"""Replay all frozen9672 captured requests and available numerical references.

This performs literal wire serialization and byte/layout copies, never Torch
or native execution.  Live /proc owner snapshots and several legacy-control
reference tensors were not retained by the original observer.  Those on-site
assertions remain explicitly separate from what this reader can recompute.
"""
import itertools
import json
import math
from pathlib import Path
import struct

from common import (need, sha, load, Transport, ReplaySession, response, index_frames,
                    frame_bytes, gather, counts, oracle_claim)
from captures import helpers, warm, geometry, view_alias

QUALIFIER_PIN = 'ffc9d34fe4c5027627905a45f822af0ce82ccd3100fed0d88b669cdeeb2a57ad'
PROBE_PIN = '53728c49bddd456f5db87e58bd6eb8981e3cf6d371f48cfecacdb6dd78b0f8fe'
LAYOUT_PIN = '03261c8e2c44393ef7c294a237f6a6284ce6e23c3abddfd1a828ecd1b8303196'
PATTERN = (
    0, 0x80000000, 1, 0x80000001, 0x007fffff, 0x807fffff,
    0xbf800001, 0xbf800000, 0xbf7fffff, 0x3f7fffff, 0x3f800000, 0x3f800001,
    0x40bfffff, 0x40c00000, 0x40c00001, 0x3f000000, 0xbf000000, 0x40000000,
    0xc0000000, 0x7f7fffff, 0xff7fffff, 0x7f800000, 0xff800000,
    0x7f800001, 0xff800001, 0x7fc00000, 0xffc00000, 0x7fc01234, 0xffc01234,
    0x00800000, 0x80800000, 0x40400000)
NANS = (0x7f800001, 0xff800001, 0x7fc01234, 0xffc01234)


def words(pattern, size, shift=0):
    return struct.pack('<' + 'I' * size, *(pattern[(i + shift) % len(pattern)] for i in range(size)))


def plain(value):
    return json.loads(json.dumps(value))


def declarations(frozen, probe, layout):
    geometries = [row for row in layout.layouts() if row['name'] != 'empty-high-offset']
    geometries += [dict(name='canonical-scalar', backing=(1,), shape=(), strides=(), offset=0),
                   dict(name='canonical-vector', backing=(37,), shape=(37,), strides=(1,), offset=0),
                   dict(name='huge-singleton-gapped', backing=(54,), shape=(1, 2, 17), strides=(1 << 61, 32, 1), offset=1),
                   dict(name='huge-singleton-dense', backing=(40,), shape=(1, 2, 17), strides=(1 << 61, 17, 1), offset=1),
                   dict(name='max-singleton-gapped', backing=(54,), shape=(2, 1, 17), strides=(32, (1 << 63) - 1, 1), offset=1),
                   dict(name='empty-huge-singleton', backing=(54,), shape=(0, 2, 17), strides=(1 << 61, 32, 1), offset=1)]
    need(len(geometries) == 101, 'all101 frozen LeakyReLU geometries')
    for kind in frozen.KINDS:
        for number, geo in enumerate(geometries):
            n, size = math.prod(geo['shape']), math.prod(geo['backing'])
            for requires in (False, True):
                yield dict(action='layout', name=f'kind-{kind:08x}-layout-{number}-grad-{int(requires)}',
                           kind=kind, alpha=frozen.SLOPES[kind], shape=tuple(geo['shape']),
                           geometry=geo, requires=requires, raw=words(PATTERN, size, number),
                           seed=words(frozen.SEEDS, n, number))
    for kind in frozen.KINDS:
        for number, shape in enumerate(frozen.DIRECT_SHAPES):
            n = math.prod(shape)
            for requires in (False, True):
                yield dict(action='direct', name=f'direct-{kind:08x}-{number}-grad-{int(requires)}',
                           kind=kind, alpha=frozen.SLOPES[kind], shape=tuple(shape), geometry=None,
                           requires=requires, raw=words(PATTERN, n, number), seed=words(frozen.SEEDS, n, number))
    scalar_seeds = (0x80000000, 0x3f800000, 0x7f800001, 0xffc01234)
    for kind in frozen.KINDS:
        for number, word in enumerate(PATTERN):
            for seed in scalar_seeds:
                yield dict(action='witness', name=f'scalar-{kind}-{number}-{seed:08x}',
                           family='scalar', kind=kind, alpha=frozen.SLOPES[kind], shape=(),
                           geometry=None, seed_geometry=None, requires=True,
                           raw=struct.pack('<I', word), seed=struct.pack('<I', seed))
        for n, seed in itertools.product((8, 15, 16, 17, 31, 32, 33), scalar_seeds):
            yield dict(action='witness', name=f'nan-lanes-{kind}-{n}-{seed:08x}', family='nan-lanes',
                       kind=kind, alpha=frozen.SLOPES[kind], shape=(n,), geometry=None,
                       seed_geometry=None, requires=True, raw=words(NANS, n), seed=words((seed,), n))
        for shape in ((2, 8), (2, 17)):
            width = shape[1]
            input_strides = ((width, 1), (1, 2), (2 * width, 1), (0, 1))
            seed_strides = (*input_strides, (0, 0))
            for ni, strides in enumerate(input_strides):
                size = 4 + sum((d - 1) * st for d, st in zip(shape, strides))
                for ng, gs in enumerate(seed_strides):
                    gsize = 4 + sum((d - 1) * st for d, st in zip(shape, gs))
                    yield dict(action='witness', name=f'seed-layout-{kind}-{width}-{ni}-{ng}',
                               family='seed-layout', kind=kind, alpha=frozen.SLOPES[kind], shape=shape,
                               geometry=(strides, 1), seed_geometry=(gs, 1), requires=True,
                               raw=words(NANS, size), seed=words(frozen.SEEDS, gsize))
    def slope(label, alpha, shape, family, requires, geo=None):
        size = math.prod(shape) if geo is None else math.prod(geo['backing'])
        suffix = 'direct' if geo is None else geo['name']
        return dict(action='slope', name=f'slope-{label}-{shape}-{family}-{int(requires)}-{suffix}',
                    slope=label, alpha=alpha, shape=tuple(shape), input_family=family, geometry=geo,
                    requires=requires, raw=words(probe.patterns()[family], size),
                    seed=words(frozen.SLOPE_SEEDS, math.prod(shape)))
    for label, alpha in probe.slope_cases():
        for shape in probe.SHAPES:
            for family in probe.patterns():
                if not math.prod(shape) and family != 'mixed':
                    continue
                for requires in (False, True):
                    yield slope(label, alpha, shape, family, requires)
    slope_geometries = [
        dict(name='scalar', backing=(1,), shape=(), strides=(), offset=0),
        dict(name='empty-huge', backing=(54,), shape=(0, 2, 17), strides=(1 << 61, 32, 1), offset=1),
        dict(name='gapped-huge', backing=(54,), shape=(1, 2, 17), strides=(1 << 61, 32, 1), offset=1),
        dict(name='all-singleton', backing=(3,), shape=(1, 1, 1, 1),
             strides=(0, (1 << 63) - 1, 1 << 61, 0), offset=1),
    ]
    for label, alpha in probe.slope_cases():
        for geo, requires in itertools.product(slope_geometries, (False, True)):
            yield slope(label, alpha, geo['shape'], 'mixed', requires, geo)


class Replay:
    def __init__(self, directory, reader, indexed, wire, prod, old, layout, native):
        self.directory, self.reader, self.indexed = directory, reader, indexed
        self.wire, self.prod, self.old, self.layout, self.native = wire, prod, old, layout, native
        self.covered, self.transports = [], []
        self.unrecorded_control_comparisons = []
        self.numeric_bytes = self.logical_comparisons = self.gradient_comparisons = 0

    def start(self, name, native=None):
        self.transport = Transport(self.directory / name, self.reader, native or self.native)
        self.session = ReplaySession(self.transport, self.wire)
        warm(self.prod, self.wire, self.session)

    def end(self):
        need(self.run([(53,)])[0]['value'] == 1, 'the recorded final native owner audit succeeded')
        self.transports.append(self.transport.finish())

    def run(self, commands):
        return self.session.run(commands)

    def error(self, commands, expected):
        status, rows = response(self.session.exchange(self.wire.packet(commands)))
        need(status == expected and rows == [], 'exact recorded atomic refusal status')

    def create(self, shape, raw, requires=False, dtype=0):
        return self.prod.create(self.wire, self.session, dtype, shape, raw, int(requires))

    def view(self, root, shape, strides, offset):
        value = self.run([self.old.view_packet(self.wire, root, shape, strides, offset)])[0]['value']
        need(value, 'recorded view handle')
        return value

    def meta(self, token):
        return self.prod.meta(self.wire, self.session, token)

    def release(self, *handles):
        self.run([(41, h) for h in handles])

    def read(self, token, size, dtype=0):
        row = self.run([(39 if dtype == 0 else 98, token, 0, size)])[0]
        width = 4 if dtype == 0 else 2
        need(row['value'] == size and len(row['payload']) == size * width,
             'complete captured logical tensor read')
        return row['payload']

    def captured(self, item, name):
        need(item['path'] == 'expected/' + name + '.bin', 'the exact named comparison frame')
        self.covered.append(item)
        return frame_bytes(self.directory, item, self.indexed, self.reader)

    def named(self, name):
        key = 'expected/' + name + '.bin'
        need(key in self.indexed, 'required independent reference capture: ' + name)
        return self.captured(self.indexed[key], name)

    def compare(self, observed, expected, gradient=False):
        need(observed == expected, 'every numerical response byte matches its captured Torch reference')
        self.numeric_bytes += len(expected)
        if gradient:
            self.gradient_comparisons += 1
        else:
            self.logical_comparisons += 1

    def output(self, token, row, parents, name, shape, requires):
        meta = self.meta(token)
        physical = self.captured(row['physical'], name + '-physical')
        logical = self.captured(row['logical'], name + '-logical')
        need(meta['rank'] == len(shape) and meta['shape'][:len(shape)] == list(shape)
             and meta['numel'] == math.prod(shape) and meta['storage_bytes'] == len(physical)
             and meta['storage_offset'] == meta['version'] == 0
             and meta['requires_grad'] == int(requires), 'actual captured output geometry/version')
        self.compare(self.read(token, math.prod(shape)), logical)
        need(meta['storage_offset'] % 4 == 0
             and gather(physical, shape, meta['strides'][:len(shape)], meta['storage_offset'] // 4) == logical,
             'complete physical reference corresponds to the observed logical layout')
        dtype, width, incarnation, leaf = struct.unpack('<4Q', self.run([(96, token, 0)])[0]['payload'])
        need(dtype == 0 and width == 4 and incarnation > 0 and leaf in (0, 1),
             'public captured F32 output descriptor')
        need(all(meta['storage_id'] != parent['storage_id'] and meta['version_id'] != parent['version_id']
                 for parent in parents), 'captured output has fresh storage and version identities')
        return meta

    def retained(self, token, item, name):
        answer = self.run([(91, token), (59, token)])
        handle = answer[0]['value']
        need(handle and answer[1]['value'] == 1, 'explicit retained gradient getter and flag')
        meta = self.meta(handle)
        physical = frame_bytes(self.directory, item['physical'], self.indexed, self.reader)
        logical = frame_bytes(self.directory, item['logical'], self.indexed, self.reader)
        shape, strides = item['shape'], item['strides']
        need(meta['rank'] == len(shape) and meta['shape'][:len(shape)] == shape
             and meta['strides'][:len(shape)] == strides and meta['numel'] == math.prod(shape)
             and meta['storage_bytes'] == len(physical), 'captured retained-gradient geometry')
        self.compare(self.read(handle, math.prod(shape)), logical, True)
        need(meta['storage_offset'] % 4 == 0
             and gather(physical, shape, strides, meta['storage_offset'] // 4) == logical,
             'retained physical/logical reference and actual metadata agree')
        self.release(handle)
        self.captured(item['physical'], name + '-retained-physical')
        self.captured(item['logical'], name + '-retained-logical')

    def root_gradient(self, root, size, item, name, capture=True):
        result = self.run([(11, root)])[0]
        need(result['value'] == size and len(result['payload']) == size * 4,
             'complete captured root gradient')
        expected = (self.captured(item, name + '-gradient') if capture else
                    frame_bytes(self.directory, item, self.indexed, self.reader))
        self.compare(result['payload'], expected, True)

    def case(self, declaration, row):
        d, name = declaration, declaration['name']
        shape, raw, seed, requires = d['shape'], d['raw'], d['seed'], d['requires']
        n, size, geo, action = math.prod(shape), len(raw) // 4, d['geometry'], d['action']
        expected = dict(name=name, requires_grad=requires, elements=n, input_sha256=sha(raw),
                        input_unchanged=True, view=geo is not None)
        if 'kind' in d:
            expected['kind'] = d['kind']
        if action in ('layout', 'slope', 'witness'):
            expected['geometry'] = plain(geo)
        if action != 'layout':
            expected['shape'] = list(shape)
        if action == 'witness':
            expected.update(family=d['family'], seed_sha256=sha(seed), seed_geometry=plain(d['seed_geometry']))
        if action == 'slope':
            expected.update(family='slope-direct' if geo is None else 'slope-view',
                            input_family=d['input_family'], slope=d['slope'],
                            slope_binary64=f"{d['alpha']:016x}", seed_sha256=sha(seed))
        need({k: row[k] for k in expected} == expected, 'the exact original ordered9672 declaration: ' + name)
        overflow = 0x47efffffe0000000 < (d['alpha'] & 0x7fffffffffffffff) < 0x7ff0000000000000
        need(row['forward_status'] == ('REFUSED' if overflow else 'PASS')
             and row['backward_status'] == ('NOT_REACHED' if overflow else 'PASS' if requires else 'NOT_REQUESTED'),
             'the original finite-overflow and backward partition')
        root_shape = (size,) if geo is not None else shape
        x = self.create(root_shape, raw, requires)
        handles = []
        if geo is None:
            v = x
        else:
            strides, offset = (geo['strides'], geo['offset']) if isinstance(geo, dict) else geo
            v = self.view(x, shape, strides, offset)
            if requires:
                need(self.run([(93, v)])[0]['value'] == 1, 'explicit frozen retain-grad setter')
            if action == 'witness':
                handles.append(v)
        before = self.meta(x)
        vm = self.meta(v) if action != 'direct' else before
        geometry(before, root_shape, self.layout.shape_strides(root_shape), int(requires))
        if geo is not None:
            geometry(vm, shape, strides, int(requires), offset)
            view_alias(before, vm)
        command = (3, 65541, v, d['alpha'])
        if overflow:
            need(action == 'slope' and row['oracle_errors'] == {
                'forward_type': 'RuntimeError', 'forward_message': 'value cannot be converted to type float without overflow'},
                'the original Torch conversion error text')
            need(all(row[key] is None for key in ('physical', 'logical', 'gradient', 'retained_gradient')),
                 'a refused case has no invented numerical captures')
            self.error([command], 1)
        else:
            if action == 'slope':
                need(row['oracle_errors'] == {}, 'successful slope has no oracle errors')
            y = self.run([command])[0]['value']
            self.output(y, row, [before, vm], name, shape, requires)
            if requires:
                if action == 'witness':
                    g0 = self.create((len(seed) // 4,), seed)
                    if d['seed_geometry'] is not None:
                        gs, go = d['seed_geometry']
                        g = self.view(g0, shape, gs, go)
                        handles.append(g)
                    elif shape == (len(seed) // 4,):
                        g = g0
                    else:
                        g = self.view(g0, shape, self.layout.shape_strides(shape), 0)
                        handles.append(g)
                else:
                    g = self.create(shape, seed)
                need(self.run([(29, y, g)])[0]['value'] == 1, 'captured seeded backward succeeded')
                if action == 'witness':
                    if geo is not None:
                        self.retained(v, row['retained_gradient'], name)
                    else:
                        need(row['retained_gradient'] is None, 'direct witness has no retained view')
                    self.root_gradient(x, size, row['gradient'], name, capture=False)
                else:
                    self.root_gradient(x, size, row['gradient'], name)
                    if geo is not None:
                        self.retained(v, row['retained_gradient'], name)
                    self.release(g)
            else:
                need(row['gradient'] is None and row.get('retained_gradient') is None,
                     'non-gradient case has no gradient reference')
                if action == 'layout':
                    self.error([command, (3, 65541, 0, d['alpha'])], 1)
            if action == 'slope':
                self.release(y)
        need(self.meta(x) == before, 'captured original root metadata is unchanged')
        if action == 'slope':
            need(self.meta(v) == vm, 'captured input-view metadata is unchanged')
            if v != x:
                self.release(v)
            self.release(x)
        elif action == 'witness':
            self.release(g0, y, *handles, x)
            self.captured(row['gradient'], name + '-gradient')
        else:
            self.release(*((y, v, x) if geo is not None else (y, x)))
        counts(row['terminal_counts'])


def replay_controls(r, frozen, probe, controls):
    at = 0

    def control(name, **fields):
        nonlocal at
        need(at < len(controls), 'every original control is present')
        row = controls[at]
        at += 1
        need(row['name'] == name and all(row.get(k) == plain(v) for k, v in fields.items()),
             'the exact ordered runtime control: ' + name)
        if 'terminal_counts' in row:
            counts(row['terminal_counts'])
        return row

    def command(kind, handle):
        return 3, 65541, handle, frozen.SLOPES[kind]

    def reference(item):
        return frame_bytes(r.directory, item, r.indexed, r.reader)

    def uncaptured_gradient(root, size, label):
        value = r.run([(11, root)])[0]
        need(value['value'] == size and len(value['payload']) == size * 4,
             'the complete gradient response is retained even without its Torch reference')
        r.unrecorded_control_comparisons.append(label)

    def fresh(meta, before, requires):
        need(meta['requires_grad'] == int(requires) and meta['storage_offset'] == meta['version'] == 0
             and meta['storage_id'] != before['storage_id'] and meta['version_id'] != before['version_id'],
             'fresh captured control output storage and version')

    for requires in (False, True):
        control('preserved-leaky-selector65537', requires_grad=requires)
        raw = struct.pack('<37f', *[float(i - 18) * 0.25 for i in range(37)])
        x = r.create((37,), raw, requires)
        before = r.meta(x)
        y = r.run([(3, (0xbe800000 << 32) | 65537, x)])[0]['value']
        fresh(r.meta(y), before, requires)
        r.read(y, 37)
        r.unrecorded_control_comparisons.append(f'preserved65537-output-grad{int(requires)}')
        if requires:
            g = r.create((37,), words(frozen.SEEDS, 37))
            need(r.run([(29, y, g)])[0]['value'] == 1, 'preserved65537 captured backward')
            uncaptured_gradient(x, 37, 'preserved65537-root-gradient')
            r.release(g)
        r.release(y, x)

    for dtype, width, pattern in (
        (0, 4, PATTERN),
        (5, 2, (0, 0x8000, 0x3800, 0xb800, 0x3e00, 0xbe00, 0x7c00, 0xfc00, 0x7c01, 0xfe35, 1, 0x8001)),
        (6, 2, (0, 0x8000, 0x3f00, 0xbf00, 0x3fc0, 0xbfc0, 0x7f80, 0xff80, 0x7f81, 0xffe5, 1, 0x8001)),
    ):
        raw = struct.pack('<' + ('I' if width == 4 else 'H') * 37,
                          *(pattern[i % len(pattern)] for i in range(37)))
        for requires in ((False, True) if dtype == 0 else (False,)):
            row = control('preserved-round-opcode27', dtype=dtype, requires_grad=requires)
            x = r.create((37,), raw, requires, dtype)
            before = r.meta(x)
            y = r.run([(3, 27, x)])[0]['value']
            fresh(r.meta(y), before, requires)
            actual = r.read(y, 37, dtype)
            public = struct.unpack('<4Q', r.run([(96, y, 0)])[0]['payload'])
            need(public[:2] == (dtype, width) and public[2] > 0 and public[3] in (0, 1),
                 'captured round output public dtype and width')
            r.compare(actual, reference(row['output']))
            if requires:
                g = r.create((37,), struct.pack('<37f', *([1.0] * 37)))
                need(r.run([(29, y, g)])[0]['value'] == 1, 'round captured backward')
                uncaptured_gradient(x, 37, 'preserved-round27-root-gradient')
                r.release(g)
            r.release(y, x)
            r.captured(row['output'], f'round27-{dtype}-{int(requires)}')

    for kind, requires in itertools.product((0, 1), (False, True)):
        row = control('preserved-fixed-activations', fixed_kind=kind, requires_grad=requires)
        raw = words(PATTERN, 37)
        x = r.create((37,), raw, requires)
        before = r.meta(x)
        y = r.run([(3, 65538 + kind, x)])[0]['value']
        fresh(r.meta(y), before, requires)
        r.compare(r.read(y, 37), reference(row['output']))
        if requires:
            g = r.create((37,), words(frozen.SEEDS, 37))
            need(r.run([(29, y, g)])[0]['value'] == 1, 'fixed activation captured backward')
            value = r.run([(11, x)])[0]
            need(value['value'] == 37, 'fixed activation root gradient size')
            r.compare(value['payload'], r.named(f'fixed-{kind}-gradient'), True)
            r.release(g)
        need(r.meta(x) == before, 'fixed activation input captured metadata unchanged')
        r.release(y, x)
        r.captured(row['output'], f'fixed-{kind}-{int(requires)}')

    pairs = ((0xbfd8000000000000, 0x4002000000000000), (0x7ff8000000000042, 0x3fe8000000000000))
    for pair, requires in itertools.product(range(2), (False, True)):
        row = control('preserved-parameterized-hardtanh', pair=pair, requires_grad=requires)
        x = r.create((37,), words(PATTERN, 37), requires)
        before = r.meta(x)
        y = r.run([(3, 65540, x, *pairs[pair])])[0]['value']
        fresh(r.meta(y), before, requires)
        r.compare(r.read(y, 37), reference(row['output']))
        if requires:
            g = r.create((37,), words(frozen.SEEDS, 37))
            need(r.run([(29, y, g)])[0]['value'] == 1, 'parameterized Hardtanh captured backward')
            value = r.run([(11, x)])[0]
            need(value['value'] == 37, 'parameterized Hardtanh root gradient size')
            r.compare(value['payload'], r.named(f'parameterized-hardtanh-{pair}-gradient'), True)
            r.release(g)
        need(r.meta(x) == before, 'parameterized Hardtanh input metadata unchanged')
        r.release(y, x)
        r.captured(row['output'], f'parameterized-hardtanh-{pair}-{int(requires)}')

    for requires in (False, True):
        alpha, name = 0xfe000001, f'raw-reference-slope-{int(requires)}'
        control('request-local-slope-word', requires_grad=requires, saved_binary64=f'{alpha:016x}')
        answer = r.run([r.wire.tensor((3,), (-1.0, 0.5, 2.0), requires=int(requires)),
                        (3, 65541, r.wire.reference(1), alpha)])
        x, y = [row['value'] for row in answer]
        before = r.meta(x)
        frames = {part: r.indexed['expected/' + name + '-' + part + '.bin'] for part in ('physical', 'logical')}
        r.output(y, frames, [before], name, (3,), requires)
        if requires:
            g = r.create((3,), struct.pack('<3f', 1.0, 1.0, 1.0))
            need(r.run([(29, y, g)])[0]['value'] == 1, 'request-local slope captured backward')
            uncaptured_gradient(x, 3, 'request-local-slope-root-gradient')
            r.release(g)
        need(r.meta(x) == before, 'request-local input metadata unchanged')
        r.release(y, x)

    overflowing = [(label, alpha) for label, alpha in probe.slope_cases()
                   if 0x47efffffe0000000 < (alpha & 0x7fffffffffffffff) < 0x7ff0000000000000]
    need(len(overflowing) == 6, 'all six exact finite-overflow slope words')
    for label, alpha in overflowing:
        control('forward-error-atomic-rollback', slope=label, status=1, mutation_rolled_back=True)
        x = r.create((3,), struct.pack('<3f', -1.0, 0.5, 2.0))
        before = r.meta(x)
        r.error([(95, x, 0x3f800000), (3, 65541, x, alpha)], 1)
        need(r.meta(x) == before, 'captured metadata after atomic forward error')
        r.release(x)
    for kind in frozen.KINDS:
        control('saved-version', kind=kind, status=6, rollback=True)
        x = r.create((8,), struct.pack('<8f', *[float(i - 3) for i in range(8)]), True)
        v = r.view(x, (2, 3), (1, 2), 1)
        y = r.run([command(kind, v)])[0]['value']
        g = r.create((2, 3), struct.pack('<6f', *([1.0] * 6)))
        r.run([(95, x, 0x3f800000)])
        r.error([(29, y, g)], 6)
        r.release(g, y, v, x)
    for kind in frozen.KINDS:
        row = control('retained-input-and-strided-seeds', kind=kind)
        x = r.create((8,), struct.pack('<8f', *[float(i - 3) * 0.25 for i in range(8)]), True)
        v = r.view(x, (2, 3), (1, 2), 1)
        y = r.run([command(kind, v)])[0]['value']
        r.release(v)
        rounds = (((3, 1), 0, 6), ((1, 2), 1, 8), ((0, 0), 2, 4), ((6, 2), 1, 12))
        need(len(row['rounds']) == len(rounds), 'all four literal independent seed layouts')
        for index, (strides, offset, size) in enumerate(rounds):
            item = row['rounds'][index]
            need(item['seed_strides'] == list(strides) and item['seed_offset'] == offset,
                 'the exact repeated-backward seed geometry')
            raw = struct.pack('<' + 'f' * size, *[float(i - 2) * 0.5 for i in range(size)])
            g0 = r.create((size,), raw)
            g = r.view(g0, (2, 3), strides, offset)
            r.release(g0)
            need(r.run([(29, y, g)])[0]['value'] == 1, 'captured repeated backward')
            value = r.run([(11, x)])[0]
            need(value['value'] == 8, 'complete repeated root gradient size')
            r.compare(value['payload'], r.captured(item['gradient'], f'retained-{kind:08x}-{index}'), True)
            r.release(g)
        r.release(y, x)

    row = control('fanout-owned-contributions')
    x = r.create((6,), struct.pack('<6f', -2, -0.0, 0.0, 0.25, 1, 2), True)
    a, b = [answer['value'] for answer in r.run([command(0, x), command(1, x)])]
    y = r.run([(2, 1, a, b)])[0]['value']
    g = r.create((6,), struct.pack('<6f', *([1.0] * 6)))
    need(r.run([(29, y, g)])[0]['value'] == 1, 'captured fanout backward')
    value = r.run([(11, x)])[0]
    need(value['value'] == 6, 'captured fanout gradient size')
    r.compare(value['payload'], reference(row['gradient']), True)
    for saved in (a, b):
        need(r.meta(saved)['requires_grad'] == 1, 'recorded fanout saved-node metadata')
    r.release(g, y, a, b, x)
    r.captured(row['gradient'], 'fanout-gradient')
    for first, second in ((0, 1), (1, 0)):
        row = control('composed-and-mutated-output', kind=[first, second], output_mutation_allowed=True)
        raw = struct.pack('<37f', *[float(i - 18) * 0.25 for i in range(37)])
        x = r.create((37,), raw, True)
        a = r.run([command(first, x)])[0]['value']
        y = r.run([command(second, a)])[0]['value']
        r.run([(95, y, 0x3f800000)])
        g = r.create((37,), words(frozen.SEEDS, 37))
        need(r.run([(29, y, g)])[0]['value'] == 1, 'captured backward after output mutation')
        value = r.run([(11, x)])[0]
        need(value['value'] == 37, 'complete composed gradient size')
        r.compare(value['payload'], reference(row['gradient']), True)
        r.meta(a)
        r.meta(y)
        r.release(g, y, a, x)
        r.captured(row['gradient'], f'composed-{first:08x}-{second:08x}')
    for dtype, fmt, values in ((1, 'B', [0, 1]), (2, 'q', [-1, 2]), (4, 'd', [-1.0, 2.0]),
                               (5, 'H', [0xbc00, 0x4000]), (6, 'H', [0xbf80, 0x4000])):
        x = r.create((2,), struct.pack('<2' + fmt, *values), dtype=dtype)
        for kind in frozen.KINDS:
            control('unsupported-dtype', dtype=dtype, kind=kind, status=7)
            r.error([command(kind, x)], 7)
        r.release(x)
    x = r.create((2,), struct.pack('<2f', -1, 1))
    for malformed in ((1 << 32) | 65541, (0x7fffffff << 32) | 65541,
                      (0x80000000 << 32) | 65541, (0xffffffff << 32) | 65541):
        control('noncanonical-operation-word', operation=malformed, status=4, rollback=True)
        r.error([(12, x, 0, 0x3f800000), (3, malformed, x)], 4)
    need(r.read(x, 2) == struct.pack('<2f', -1, 1), 'recorded malformed-operation mutation rollback')
    r.release(x)
    for kind in frozen.KINDS:
        control('stale-handle', kind=kind, status=1)
        r.error([command(kind, x)], 1)
    r.end()

    for kind, requires in itertools.product(frozen.KINDS, (False, True)):
        row = control('actual-allocation-refusal', kind=kind, requires_grad=requires, status=3,
                      owner_unchanged=True, identical_request_recovered=True, backward_after_recovery=requires)
        need(type(row['failed_attempt']) is int and 0 <= row['failed_attempt'] < 128
             and type(row['limit_bytes']) is int and row['limit_bytes'] >= 65536,
             'bounded original allocation-refusal receipt')
        r.start(f'resource-{kind}-{int(requires)}')
        shape, strides, offset, size = (64, 128), (256, 1), 3, 16259
        raw = struct.pack('<' + 'f' * size, *[float((i % 31) - 15) * 0.25 for i in range(size)])
        x = r.create((size,), raw, requires)
        v = r.view(x, shape, strides, offset)
        before, vm = r.meta(x), r.meta(v)
        commands = [command(kind, v)]
        packet = r.wire.packet(commands)
        need(sha(packet) == row['request_sha256'], 'the exact original request is retried after allocation refusal')
        allocated = []
        for attempt in range(row['failed_attempt'] + 1):
            status, records = response(r.session.exchange(packet))
            if attempt == row['failed_attempt']:
                need(status == 3 and records == [], 'the complete captured allocation failure')
            else:
                need(status == 0 and len(records) == 1 and records[0]['opcode'] == 3 and records[0]['value'],
                     'all preceding successful captured allocations are accounted for')
                allocated.append(records[0]['value'])
        need(r.meta(x) == before and r.meta(v) == vm, 'captured parent metadata survives allocation refusal')
        y = r.run(commands)[0]['value']
        name = f'resource-{kind}-{int(requires)}-recovered'
        frames = {part: r.indexed['expected/' + name + '-' + part + '.bin'] for part in ('physical', 'logical')}
        r.output(y, frames, [before, vm], name, shape, requires)
        if requires:
            g = r.create(shape, struct.pack('<' + 'f' * math.prod(shape), *([1.0] * math.prod(shape))))
            need(r.run([(29, y, g)])[0]['value'] == 1, 'captured backward after allocation recovery')
            value = r.run([(11, x)])[0]
            need(value['value'] == size, 'complete recovered root gradient size')
            r.compare(value['payload'], r.named(f'resource-{kind}-recovered-gradient'), True)
            r.release(g)
        r.release(x, v)
        name = f'resource-{kind}-{int(requires)}-released-parents'
        frames = {part: r.indexed['expected/' + name + '-' + part + '.bin'] for part in ('physical', 'logical')}
        r.output(y, frames, [before, vm], name, shape, requires)
        r.release(*allocated, y)
        r.end()
    need(len(controls) - at == 9 and controls[-1]['name'] == 'predecessor-terminal',
         'all eight predecessor refusals and the predecessor terminal receipt')
    previous_native = controls[-1]['native_sha256']
    need(previous_native != r.native, 'the captured predecessor is a distinct original image')
    r.start('predecessor-refusal', previous_native)
    for requires in (False, True):
        x = r.create((37,), struct.pack('<37f', *[float(i - 18) for i in range(37)]), requires)
        for kind in frozen.KINDS:
            control('predecessor-refusal', kind=kind, requires_grad=requires, status=4, rollback=True)
            r.error([command(kind, x)], 4)
        r.release(x)
    control('predecessor-terminal', native_sha256=previous_native)
    r.end()
    need(at == len(controls), 'every original control is consumed exactly once')


def verify(repository, directory, reader, source_sha, native_sha):
    repository, directory = Path(repository), Path(directory)
    runtime = repository / 'tools/current_runtime'
    frozen = load(runtime / 'parameterized_leaky_relu_f32/qualify.py', 'readback_original9672', reader, QUALIFIER_PIN)
    probe = load(runtime / 'parameterized_leaky_relu_f32/probe_slope.py', 'readback_original48slopes', reader, PROBE_PIN)
    layout = load(runtime / 'opt_in_round_strided/qualify.py', 'readback_original101layouts', reader, LAYOUT_PIN)
    report = reader.json(directory / 'report.json')
    need(report['schema'] == 'heptatorch.parameterized-leaky-relu-f32-qualification.v1'
         and report['status'] == 'PASS' and report['source_sha256'] == source_sha
         and report['native_sha256'] == native_sha, 'completed exact final9672 qualification')
    need({key: report[key] for key in frozen.EXPECTED_CASES} == frozen.EXPECTED_CASES
         and report['control_counts'] == frozen.EXPECTED_CONTROLS,
         'all original9672 metrics and78 runtime controls remain required')
    need(report['all_inputs_unchanged'] is True and report['canonical_credit'] is False
         and report['full_pytorch_rewrite_complete'] is False, 'explicit source-frozen numerical scope')
    need(report['oracle'] == dict(version='2.15.0+cpu', git='d0f2af8b66b20da4baa50644c0cd3f887a2eae2e',
                                  cpu='AVX2', threads=1), 'the original fixed Torch execution identity')
    need(report['kinds'] == list(frozen.KINDS)
         and report['parameter_groups'] == [f'{word:016x}' for word in frozen.SLOPES],
         'the four exact representative binary64 slopes')
    oracle_claim(report)
    for spelling, digest in report['input_pins'].items():
        reader.digest(spelling, digest)
    cases = reader.json(directory / 'cases.json')
    declared = list(declarations(frozen, probe, layout))
    need(len(cases) == len(declared) == 9672 and len({d['name'] for d in declared}) == 9672,
         'the complete independently reconstructed ordered9672 matrix')
    index, indexed = index_frames(directory, reader)
    reader.digest(directory / 'expected/index.json', report['expected_index_sha256'])
    need(len(index) == len(indexed) == report['expected_frames'] == 23621,
         'all23546 main case frames plus75 control frames are required')
    wire, prod, old = helpers(repository, reader)
    replay = Replay(directory, reader, indexed, wire, prod, old, layout, native_sha)
    replay.start('native')
    for declaration, row in zip(declared, cases):
        replay.case(declaration, row)
    # The control replay below consumes every remaining primary frame and all
    # eight resource sessions plus the separately identified927 predecessor.
    replay_controls(replay, frozen, probe, report['controls'])
    need(replay.covered == index, 'every reference frame belongs to its original ordered comparison')
    need(len(replay.transports) == 10 and replay.unrecorded_control_comparisons == [
        'preserved65537-output-grad0', 'preserved65537-output-grad1',
        'preserved65537-root-gradient', 'preserved-round27-root-gradient',
        'request-local-slope-root-gradient'], 'the exact five missing old-control references are explicit')
    counts(report['terminal_counts'])
    return dict(status='PASS_CAPTURED_LEAKY9672_WIRE_AND_AVAILABLE_REFERENCE_BYTES',
                cases=9672, backward_cases=4730, retained_view_gradient_cases=732,
                forward_refusals=996, reference_frames=len(index),
                logical_comparisons=replay.logical_comparisons,
                gradient_comparisons=replay.gradient_comparisons, numerical_bytes=replay.numeric_bytes,
                transports=replay.transports, native_executed_by_readback=False, Torch_executed_by_readback=False,
                every_captured_request_reconstructed=True, every_captured_response_consumed=True,
                every_captured_reference_frame_hashed=True, host_expected_tensor_arithmetic_performed=False,
                original_eleven_oracle_checks_recorded=True,
                original_eleven_oracle_checks_recomputed_from_complete_raw_custody=False,
                complete_live_owner_predicates_replayed=False,
                original_live_physical_storage_reads_independently_replayed=False,
                original_RLIMIT_AS_application_independently_replayed=False,
                unrecorded_control_reference_comparisons=replay.unrecorded_control_comparisons,
                limitation='Complete wire replay and every retained numerical reference are verified; unrecorded live owner/storage snapshots, kernel node slots and OS limit observations remain original source-pinned on-site assertions.')
