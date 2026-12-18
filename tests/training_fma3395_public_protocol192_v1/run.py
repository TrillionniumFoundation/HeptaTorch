#!/usr/bin/env python3
"""Independent ordinary-public-protocol replay of all 192 original F64 recipes."""
import argparse
import hashlib
import json
import math
from pathlib import Path
import shutil
import struct
import sys
import time
import traceback

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import common
from transport import Live, Replay

PUBLIC_FIELDS = frozenset(('dtype', 'shape', 'strides', 'numel', 'element_size', 'storage_bytes',
                           'storage_offset', 'version', 'requires_grad', 'is_leaf', 'logical_bytes_hex'))
REFERENCE_FIELDS = PUBLIC_FIELDS | {'is_view', 'grad_fn'}
SCOPE = dict(numerical_cases=192, unchanged_literal_recipes=64,
             operations=['any', 'all', 'sum_bool'], public_tensor_fields=sorted(PUBLIC_FIELDS),
             unobserved_reference_fields=['grad_fn', 'is_view'], public_stdio_only=True,
             original_Owner_qualification=False, original_allocation_controls_qualified=False,
             original_packet_controls_qualified=False, original_boundary_controls_qualified=False,
             original_generator131_qualification=False, original35_qualification=False,
             original_F64_view1124_qualification=False, family_capture_qualification=False,
             fresh_Torch_capture=False, historical_numerical_qualification_transferred=False)


class Observer:
    def __init__(self, session, wire, cases, expected_status):
        self.session, self.wire, self.cases, self.expected_status = session, wire, cases, expected_status
        self.checks = 0

    def check(self, name, actual, expected):
        self.checks += 1
        if actual != expected:
            raise AssertionError(dict(rule=name, actual=actual, expected=expected))

    def exchange(self, commands):
        return self.wire.parse(self.session.exchange(self.wire.packet(commands)))

    def one(self, *command):
        status, records = self.exchange([command])
        self.check('public command acceptance', status, 0)
        self.check('one matching public response', [r['opcode'] for r in records], [command[0]])
        return records[0]

    def create(self, spec):
        shape = spec['shape']
        raw = self.cases.raw_input(spec)
        common.need(spec['native_dtype'] == 4 and spec['requires_grad'] is False
                    and len(shape) <= 4 and len(raw) == 8 * math.prod(shape), 'whole literal public F64 factory input')
        cfg = struct.pack('<8Q', len(shape), 0, *shape, *([0]*(4-len(shape))), 160, len(raw))
        packet = b'HTORCH03' + struct.pack('<3Q', 1, 160+len(raw), 0)
        packet += struct.pack('<8Q', 97, 4, 96, 0, 0, 0, 0, 0) + cfg + raw
        status, records = self.wire.parse(self.session.exchange(packet))
        self.check('ordinary public typed factory status', status, 0)
        self.check('ordinary public typed factory response', [r['opcode'] for r in records], [97])
        return records[0]['value']

    def tensor(self, token):
        meta = self.wire.meta(self.one(13, token))
        typed = self.one(96, token, 0)
        self.check('complete public dtype metadata width', len(typed['payload']), 32)
        dtype, width, incarnation, leaf = struct.unpack('<4Q', typed['payload'])
        common.need(dtype in (0, 1, 2, 3, 4) and width == {0: 4, 1: 1, 2: 8, 3: 8, 4: 8}[dtype]
                    and leaf in (0, 1) and 0 <= meta['rank'] <= 4 and meta['requires_grad'] in (0, 1),
                    'bounded complete public tensor metadata')
        record = self.one(98, token, 0, meta['numel'])
        self.check('complete public element count', record['value'], meta['numel'])
        self.check('complete public logical byte count', len(record['payload']), meta['numel']*width)
        self.check('public shape and count', math.prod(meta['shape'][:meta['rank']]), meta['numel'])
        self.check('public storage offset alignment', meta['storage_offset'] % width, 0)
        common.need(meta['storage_id'] > 0 and meta['version_id'] > 0, 'public storage/version handles')
        public = dict(dtype={0:'torch.float32', 1:'torch.bool', 2:'torch.int64', 3:'torch.float64', 4:'torch.float64'}[dtype],
                      shape=meta['shape'][:meta['rank']], strides=meta['strides'][:meta['rank']],
                      numel=meta['numel'], element_size=width, storage_bytes=meta['storage_bytes'],
                      storage_offset=meta['storage_offset']//width, version=meta['version'],
                      requires_grad=bool(meta['requires_grad']), is_leaf=bool(leaf),
                      logical_bytes_hex=record['payload'].hex())
        identities = dict(tensor=token, storage=meta['storage_id'], version=meta['version_id'], incarnation=incarnation)
        return public, identities

    def expected(self, row):
        self.check('complete fixed reference field census', set(row), REFERENCE_FIELDS)
        return {name: row[name] for name in PUBLIC_FIELDS}

    def case(self, row):
        spec = row['spec']
        self.check('same original literal recipe', spec, self.cases.CASES[row['index']])
        generator = self.one(60, 1729)['value']
        rng = self.one(63, generator)['payload']
        self.check('whole public RNG state', len(rng), 5056)
        source = self.create(spec)
        before, source_identity = self.tensor(source)
        self.check('all exposed source metadata and raw bytes', before, self.expected(row['input']))
        axes = spec['axes']
        payload = 0 if not axes else self.wire.Payload(struct.pack('<'+'q'*len(axes), *axes))
        command = (self.cases.OPERATIONS[spec['operation']], source,
                   self.cases.MASK if axes is None else len(axes), payload, int(spec['keepdim']), 1, 0, 0)
        status, records = self.exchange([command])
        self.check('unchanged original Torch error mapping', status, self.expected_status(row))
        self.check('entire publicly exposed source unchanged', self.tensor(source), (before, source_identity))
        observed = dict(index=row['index'], name=spec['name'], accepted=status == 0,
                        reference_error_status=self.expected_status(row), input=before)
        if status == 0:
            self.check('one original logical operation result', [r['opcode'] for r in records], [command[0]])
            result = records[0]['value']
            actual, result_identity = self.tensor(result)
            self.check('all exposed Torch result metadata and exact bytes', actual, self.expected(row['result']))
            self.check('fresh public Tensor/Storage/Version handles',
                       [result_identity[name] != source_identity[name] for name in ('tensor', 'storage', 'version')], [True]*3)
            self.one(41, source)
            self.check('entire public result survives input release', self.tensor(result), (actual, result_identity))
            self.one(41, result)
            observed['result'] = actual
            observed['fresh_public_identities'] = True
            observed['public_result_survived_input_release'] = True
        else:
            self.check('original rejection returns no result records', records, [])
            self.one(41, source)
            observed['result'] = None
            observed['reference_error'] = row['error']
        self.check('complete public RNG bytes unchanged', self.one(63, generator)['payload'], rng)
        self.one(66, generator)
        return observed


def resources(where, *, initial):
    disk = shutil.disk_usage(where).free
    memory = [int(line.split()[1])*1024 for line in Path('/proc/meminfo').read_text().splitlines()
              if line.startswith('MemAvailable:')]
    common.need(len(memory) == 1, 'actual MemAvailable resource source')
    floor_disk = 22*(1 << 30) if initial else 2*(1 << 30)
    floor_memory = (3 if initial else 2)*(1 << 30)
    common.need(disk >= floor_disk and memory[0] >= floor_memory, 'unmodified full35 startup/final resource reserves')
    return dict(disk_free=disk, memory_available=memory[0], disk_floor=floor_disk, memory_floor=floor_memory)


def execute_case(index, row, folder, binary, wire, cases, expected_status, inputs, deadline, replay):
    result = dict(index=index, status='FAIL')
    session = observer = None
    try:
        session = Replay(folder, inputs) if replay else Live(binary, folder, inputs, deadline)
        observer = Observer(session, wire, cases, expected_status)
        result['observation'] = observer.case(row)
        result['status'] = 'PASS'
    except BaseException:
        result['error'] = traceback.format_exc()
    finally:
        if session is not None:
            try:
                result['process'] = session.finish()
            except BaseException:
                result.update(status='FAIL', finish_error=traceback.format_exc())
        elif (folder/'transport.json').is_file():
            result['process'] = json.loads(inputs.bind(folder/'transport.json'))
        result['checks'] = observer.checks if observer else 0
        result['frames'] = session.frames if session else result.get('process', {}).get('frames', 0)
    if not replay and folder.exists():
        common.save(folder / 'result.json', result)
    return result


def main():
    ap = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    ap.add_argument('--phase', choices=('source', 'native', 'pure'), required=True)
    ap.add_argument('--repository', type=Path, required=True)
    ap.add_argument('--source-lock-sha256', required=True)
    ap.add_argument('--reference-root', type=Path)
    ap.add_argument('--native-directory', type=Path)
    ap.add_argument('--output', type=Path, required=True)
    args = ap.parse_args()
    common.need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
                and sys.version_info[:3] == (3, 12, 16), 'real isolated original CPython 3.12.16')
    common.need(args.phase == 'source' or args.reference_root is not None, 'complete archived reference root')
    common.need(args.phase != 'pure' or args.native_directory is not None, 'whole native raw directory for pure replay')
    output = args.output.absolute()
    common.need(output.resolve() == output and not output.exists(), 'new independent qualification output')
    initial = resources(output.parent, initial=True)
    output.mkdir(parents=True)
    inputs = common.Inputs()
    report = dict(schema='heptatorch.public-protocol192.independent.v1', phase=args.phase, status='FAIL',
                  scope=SCOPE, startup_resources=initial, cases=[], source_sha256=common.SOURCE,
                  native_sha256=common.NATIVE, Torch_executed=False, native_executed=False)
    code = 1
    try:
        sources, lock = common.source_admission(inputs, args.source_lock_sha256)
        runtime = common.module(HERE/'runtime_admission.py', sources['runtime_admission.py'], 'public192_complete_cpython')
        runtime_pin = dict(bytes=496942, sha256='800402d71472e7343dcb4c3e0e85e52f26302fb4dc4f34db0cd999b7979b075b', mode=0o644)
        report['runtime_before'] = runtime.admit(sys.executable, runtime_pin, inputs.bind)
        binary, admitted = common.candidate_admission(args.repository, inputs)
        report['candidate_before'] = common.save(output/'complete-candidate-before.json', admitted)
        reference_root = output/'reference' if args.phase == 'source' else args.reference_root.resolve(strict=True)
        reference, cases, expected_status, reference_proof = common.reference_admission(
            args.repository, reference_root, sources, inputs, create=args.phase == 'source')
        report.update(reference_root=str(reference_root), reference_admission=reference_proof)
        wire, wire_proof = common.load_wire(sources)
        report['complete_original_public_wire_functions'] = wire_proof
        if args.phase == 'source':
            common.need(len(cases.CASES) == 192 and len(reference['rows']) == 192, 'complete source-only population')
            report['status'] = 'PASS_SOURCE_AND_COMPLETE_ARCHIVED_REFERENCE_ONLY'
        else:
            deadline = time.monotonic()+1200
            root = args.native_directory.resolve(strict=True) if args.phase == 'pure' else output
            for index, row in enumerate(reference['rows']):
                common.need(time.monotonic() < deadline, 'original 1200-second public group deadline')
                observed = execute_case(index, row, root/('case-%03d'%index), binary, wire, cases,
                                        expected_status, inputs, deadline, args.phase == 'pure')
                if args.phase == 'pure':
                    saved = json.loads(inputs.bind(root/('case-%03d'%index)/'result.json'))
                    common.need(observed == saved, 'whole original case result from exact raw public replay')
                report['cases'].append(observed)
                if args.phase == 'native':
                    report['native_executed'] = report['native_executed'] or bool(observed.get('process', {}).get('started'))
            common.need(len(report['cases']) == 192 and all(row['status'] == 'PASS' for row in report['cases']),
                        'all 192 actual public results and original error outcomes')
            report.update(status='PASS_PUBLIC_PROTOCOL192_NATIVE' if args.phase == 'native' else 'PASS_PUBLIC_PROTOCOL192_PURE',
                          accepted=sum(row['observation']['accepted'] for row in report['cases']),
                          expected_errors=sum(not row['observation']['accepted'] for row in report['cases']),
                          frames=sum(row['frames'] for row in report['cases']),
                          checks=sum(row['checks'] for row in report['cases']))
            if args.phase == 'pure':
                native = json.loads(inputs.bind(root/'report.json'))
                common.need(native['status'] == 'PASS_PUBLIC_PROTOCOL192_NATIVE'
                            and native['cases'] == report['cases'] and native['scope'] == SCOPE
                            and native['source_sha256'] == common.SOURCE and native['native_sha256'] == common.NATIVE,
                            'whole native population and unchanged exact qualification scope')
        _, after = common.candidate_admission(args.repository, inputs)
        common.need(after == admitted, 'all cold/source admission predicates before and after')
        report['candidate_after'] = common.save(output/'complete-candidate-after.json', after)
        report['runtime_after'] = runtime.admit(sys.executable, runtime_pin, inputs.bind)
        common.need(report['runtime_after'] == report['runtime_before'], 'entire original runtime unchanged')
        report['full_input_recheck'] = inputs.recheck()
        report['final_resources'] = resources(output, initial=False)
        code = 0
    except BaseException:
        report.update(status='FAIL_PUBLIC_PROTOCOL192', error=traceback.format_exc())
    finally:
        report['inputs'] = inputs.records
        common.save(output/'report.json', report)
        print(json.dumps(dict(status=report['status'], phase=args.phase, cases=len(report['cases']),
                              frames=report.get('frames'), checks=report.get('checks'),
                              original35_qualification=False, error=report.get('error')), sort_keys=True), flush=True)
    return code


if __name__ == '__main__':
    raise SystemExit(main())
