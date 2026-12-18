"""Bind every unchanged original resource request to full Owner domain evidence."""
import gzip
import hashlib
import inspect
import json
import os
from pathlib import Path
import stat
import struct
import sys
import types

HERE = Path(__file__).resolve().parent
SOURCE = 'a38b5f15071959f8b092a04730012ce0266d1ab084c535908c036c7749305569'
IMAGE = '37a0ae3f3efbc56c7343628eefe16fc4e7feaa8ba4e0c40f97f25c65c7bd95b3'
OWNERS = 'deec48fdf3ae615e3b923fd5040f429d5d1272c90167f911510c3f9f894efd67'
PROTOCOL = '7a30d7bca140e3a4cc9d63a3e6930b92d2ffd60ad4503895419d8a63e67c8bd9'
CLIENT = 'dee3e4cb25ee1e5e06513e2f33478fbe274d9510ce2aaab9525815c72312946b'
CASES = {
    'r4': ['entry_guards_and_relative_tokens', 'saved_scalar_and_temporary_lifetime', 'result_allocation_oom_recovery'],
    'backward': ['backward_private_preserve_allocation_oom_recovery'],
    'r3': ['tail_release_reuse', 'preserve_capacity_oom_recovery', 'tail_then_saved_error_prefix'],
}
STAT_FIELDS = ('st_dev', 'st_ino', 'st_mode', 'st_nlink', 'st_size', 'st_mtime_ns', 'st_ctime_ns')


def need(value, message):
    if not value:
        raise ValueError('original resource frame domain: ' + message)


def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def encoded(value):
    return (json.dumps(value, sort_keys=True, separators=(',', ':'), allow_nan=False) + '\n').encode()


def stable(path, bind, expected=None):
    path = Path(path)
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1, 'unique regular file: ' + str(path))
    raw = bind(path)
    after = path.lstat()
    need(tuple(getattr(before, n) for n in STAT_FIELDS) == tuple(getattr(after, n) for n in STAT_FIELDS)
         and len(raw) == after.st_size, 'whole stable file: ' + str(path))
    if expected is not None:
        need(pin(raw) == expected, 'complete file identity: ' + str(path))
    return raw


def save(path, raw):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('xb') as stream:
        stream.write(raw)
        stream.flush()
        os.fsync(stream.fileno())
    need(path.read_bytes() == raw, 'complete write readback: ' + str(path))


def module(path, bind, name):
    raw = stable(path, bind)
    value = types.ModuleType(name)
    value.__file__ = str(path)
    sys.modules[name] = value
    exec(compile(raw, str(path), 'exec', dont_inherit=True, optimize=0), value.__dict__)
    need(stable(path, bind) == raw, 'whole reader unchanged during import')
    return value, pin(raw)


def source_contract(repository, build, bind):
    producer, identity = module(HERE / 'family_source.py', bind, 'original_resource_family_source')
    report = producer.verify(Path(repository), Path(build), bind)
    need(report['status'] == 'PASS_ORIGINAL_RESOURCE_FAMILY_STATE_SOURCE'
         and report['source_sha256'] == SOURCE and report['owners_sha256'] == OWNERS
         and report['fresh_owner_family_zero'] is True
         and report['every_entry_state_minimum_4096'] is True
         and report['clone_and_resize_preserve_family'] is True
         and report['original_opcode_domain'] == [0, 119]
         and report['no_intermediate_new_family_for_original_frames'] is True,
         'complete initialization, cloning, resizing and frame-interior family source proof')
    return dict(producer=identity, report=report)


def packet_domain(raw):
    """Exact complete frame_valid envelope, then the proved opcode domain."""
    need(type(raw) is bytes, 'original immutable request bytes')
    valid = 32 <= len(raw) <= 1048576
    if valid:
        magic, count, size, reserved = struct.unpack_from('<8s3Q', raw)
        valid = (magic == b'HTORCH03' and size == len(raw) and reserved == 0
                 and count <= (len(raw) - 32) // 64)
    if not valid:
        return dict(valid_tensor_frame=False, expected_envelope_status=100, opcodes=[])
    opcodes = [struct.unpack_from('<Q', raw, 32 + 64 * index)[0] for index in range(count)]
    need(all(0 <= opcode <= 119 for opcode in opcodes), 'every full64 opcode is in the proved original interval')
    need(not set(opcodes).intersection((3, 115, 116, 117, 118, 119)), 'both original resource opcode exclusions')
    return dict(valid_tensor_frame=True, records=count, opcodes=opcodes,
                complete_table_bytes=64 * count, payload_bytes=len(raw) - 32 - 64 * count)


def owner_domain(raw, pointer, owner, audit):
    need(type(raw) is bytes and type(pointer) is int and 0 <= pointer < 1 << 64, 'whole child Owner and unsigned pointer')
    snapshot = owner.decode_owner(raw, pointer)
    before = encoded(snapshot)
    verification = owner.verify_snapshot(snapshot)
    extra = audit.certify_owner_domain(snapshot)
    need(encoded(snapshot) == before and snapshot['length'] == len(raw)
         and snapshot['full_sha256'] == pin(raw)['sha256'], 'original and additional Owner checks preserve the subject')
    if raw:
        need(len(raw) >= 4096, 'actual committed state contains the complete family word')
        family = struct.unpack_from('<Q', raw, 4088)[0]
        need(family in (0, 217, 220), 'complete64 family word belongs to the proved domain')
    else:
        need(pointer == 0, 'empty original Owner pointer')
        family = 0
    return dict(raw=pin(raw), pointer=pointer, family=family,
                empty_owner_uses_proved_zero_initialization=not bool(raw),
                decoded=pin(before), original_verification=pin(encoded(verification)),
                additional_owner_domain=pin(encoded(extra)))


def original_readers(repository, evidence, proof, bind):
    path = Path(repository) / 'tools/current_runtime/original35_a38_dispatch_r151_v1/resource_owner_binding.py'
    loader, loader_pin = module(path, bind, 'original_resource_complete_owner_loader')
    owner, owner_pin = loader.owner_reader(Path(evidence), proof, bind)
    audit, audit_pin = loader.source_domain(bind)
    need(owner.SOURCE == SOURCE and owner.IMAGE == IMAGE, 'complete original Owner reader for this new image')
    return owner, audit, dict(loader=loader_pin, owner=owner_pin, audit=audit_pin)


class Capture:
    def __init__(self, repository, build, evidence, group, owner_proof, route, bind):
        need(__debug__ and group in CASES, 'asserted original resource suite')
        self.repository = Path(repository).resolve(strict=True)
        self.build = Path(build).resolve(strict=True)
        self.evidence, self.group, self.bind = Path(evidence), group, bind
        need(HERE == self.repository / 'tools/current_runtime/resource_frame_domain_r151_v1',
             'source-bound isolated frame reader directory')
        self.root = self.evidence / 'actual-frame-domains'
        self.root.mkdir(exist_ok=False)
        self.owner, self.audit, readers = original_readers(self.repository, self.evidence, owner_proof, bind)
        contract = source_contract(self.repository, self.build, bind)
        need(route['domain'] == 'resource7' and route['source_sha256'] == SOURCE
             and route['conditional_source_verified'] is True
             and route['all_declared_guards_and_delegations_verified'] is False
             and route['family_trace_required'] is True,
             'explicit conditional source result before runtime observation')
        self.header = dict(schema='heptatorch.original-resource-frame-capture.r151.v1',
            repository=str(self.repository), build=str(self.build), group=group,
            source_sha256=SOURCE, native_sha256=IMAGE, original_owner_derivation=owner_proof,
            complete_source_contract=contract, original_readers=readers,
            route_source_proof=pin(encoded(route)), observer=pin(stable(Path(__file__), bind)),
            original_requests_responses_and_recipe_bodies_unchanged=True,
            conditional_source_gate_preserved=True, runtime_trace_completed=False)
        save(self.root / 'source.json', encoded(self.header))
        self.rows, self.blobs, self.sessions, self.protocols, self.drivers = [], {}, {}, [], []

    def admit(self, route):
        need(pin(encoded(route)) == self.header['route_source_proof'], 'same complete conditional command source proof')
        return True

    def blob(self, raw, suffix):
        identity = pin(raw)
        relative = 'raw/' + identity['sha256'] + '.' + suffix + '.gz'
        if relative not in self.blobs:
            compressed = gzip.compress(raw, compresslevel=1, mtime=0)
            need(gzip.decompress(compressed) == raw, 'complete lossless saved original bytes')
            save(self.root / relative, compressed)
            self.blobs[relative] = dict(path=relative, raw=identity, gzip=pin(compressed))
        return self.blobs[relative]

    def install_driver(self, driver):
        original = driver.load_inputs
        need(isinstance(original, types.FunctionType), 'one complete original source-derived input loader')
        path = Path(original.__code__.co_filename).resolve(strict=True)
        need(path.parent == self.evidence.resolve(strict=True), 'the complete source-derived original resource driver')
        record = dict(path=str(path), file=pin(stable(path, self.bind)), function=original.__name__)
        self.drivers.append(record)
        capture = self

        def with_domain(*args, **kwargs):
            result = original(*args, **kwargs)
            need(type(result) is tuple and len(result) == 5, 'complete unchanged original input-loader result')
            capture.wire(result[0])
            need(pin(stable(path, capture.bind)) == record['file'], 'whole original derived driver unchanged')
            return result

        driver.load_inputs = with_domain
        return driver

    def wire(self, wire):
        protocol = Path(wire.__file__).resolve(strict=True)
        client = protocol.with_name('owner_client.py')
        need(pin(stable(protocol, self.bind))['sha256'] == PROTOCOL
             and pin(stable(client, self.bind))['sha256'] == CLIENT,
             'complete unmodified original protocol and transport')
        reference, _ = module(protocol, self.bind, 'original_resource_independent_wire')
        original = wire.Session
        need(original.__bases__ == (wire.transport.OwnerSession,), 'complete original Session ancestry')
        for cls, expected in ((original, reference.Session), (wire.transport.OwnerSession, reference.transport.OwnerSession)):
            for name, value in expected.__dict__.items():
                if isinstance(value, types.FunctionType):
                    need(name in cls.__dict__ and cls.__dict__[name].__code__ == value.__code__,
                         'complete original transport method: ' + name)
        capture = self

        class ObservedSession(original):
            def __init__(self, *args, **kwargs):
                supplied = inspect.signature(original.__init__).bind(self, *args, **kwargs)
                supplied.apply_defaults()
                options = supplied.arguments
                need(options['directory'] is not None and options['probe'] is False
                     and options['stdin_directory'] is None,
                     'ordinary original child invocation before process creation')
                directory = Path(options['directory']).resolve()
                case = directory.parent.name
                expected = capture.evidence.parent / 'actual' / case / 'transport'
                need(case in CASES[capture.group] and directory == expected.resolve()
                     and case not in capture.sessions and not directory.exists(),
                     'one fresh original case directory before process creation')
                need(pin(stable(Path(options['executable']).resolve(strict=True), capture.bind))['sha256'] == IMAGE,
                     'complete actual binary before original process creation')
                original.__init__(self, *args, **kwargs)
                need(self.binary_sha256 == IMAGE and self.directory is not None
                     and not self.probe and kwargs.get('stdin_directory') is None,
                     'one actual original native transport and output directory')
                case = self.directory.parent.name
                expected = capture.evidence.parent / 'actual' / case / 'transport'
                need(case in CASES[capture.group] and self.directory.resolve() == expected.resolve()
                     and case not in capture.sessions, 'one exact original native child per recipe')
                self._frame_domain_case = case
                self._frame_domain_active = False
                self._frame_domain_previous = None
                capture.sessions[case] = dict(case=case, pid=self.pid, directory=str(self.directory.resolve()),
                    binary_sha256=self.binary_sha256, frames=[], finished=False)

            def send(self, raw):
                need(self._frame_domain_active, 'every request passes through the observed original exchange')
                need(raw == self._frame_domain_expected_send, 'original transport sends the unmodified request')
                return original.send(self, raw)

            def receive(self):
                need(self._frame_domain_active, 'every response belongs to the observed original exchange')
                return original.receive(self)

            def exchange(self, body):
                need(not self._frame_domain_active, 'no nested or unobserved request')
                domain = packet_domain(body)
                before = self.owner()
                need(before['length'] == len(before['bytes']), 'whole pre-frame Owner')
                before_domain = owner_domain(before['bytes'], before['pointer'], capture.owner, capture.audit)
                if self._frame_domain_previous is not None:
                    need(before_domain == self._frame_domain_previous, 'complete Owner continuity before every next frame')
                frame = self.frames + 1
                self._frame_domain_expected_send = b'HTOWNR01' + struct.pack('<Q', len(body)) + body
                self._frame_domain_active = True
                try:
                    response = original.exchange(self, body)
                finally:
                    self._frame_domain_active = False
                need(self.frames == frame, 'exactly one original transport frame')
                after = self.owner()
                need(after['length'] == len(after['bytes']), 'whole post-frame Owner')
                after_domain = owner_domain(after['bytes'], after['pointer'], capture.owner, capture.audit)
                need(before_domain['family'] == after_domain['family'], 'frame preserves its complete family word')
                status, _ = reference.parse(response)
                if not domain['valid_tensor_frame']:
                    need(status == 100 and before == after, 'invalid envelope refuses without changing any Owner byte')
                row = dict(case=self._frame_domain_case, pid=self.pid, frame=frame,
                    request=capture.blob(body, 'request'), response=capture.blob(response, 'response'),
                    before=capture.blob(before['bytes'], 'owner'), after=capture.blob(after['bytes'], 'owner'),
                    before_domain=before_domain, after_domain=after_domain, request_domain=domain,
                    response_status=status, original_frame_row=dict(self.rows[-1]))
                capture.rows.append(row)
                capture.sessions[self._frame_domain_case]['frames'].append(len(capture.rows))
                self._frame_domain_previous = after_domain
                return response

            def finish(self, *args, **kwargs):
                need(not self._frame_domain_active, 'complete last frame before original EOF handling')
                value = original.finish(self, *args, **kwargs)
                row = capture.sessions[self._frame_domain_case]
                need(self.exit_code == 0 and len(row['frames']) == self.frames,
                     'complete original exit, EOF assertions and observed frame denominator')
                row.update(finished=True, frames_before_EOF=self.frames, exit_code=self.exit_code)
                return value

        wire.Session = ObservedSession
        self.protocols.append(dict(path=str(protocol), protocol=pin(stable(protocol, self.bind)),
                                   client=pin(stable(client, self.bind))))
        return wire

    def finish(self):
        manifest = dict(self.header, protocols=self.protocols, sessions=list(self.sessions.values()),
                        observations=self.rows, blobs=list(self.blobs.values()), drivers=self.drivers)
        save(self.root / 'manifest.json', encoded(manifest))
        return readback(self.root, self.bind, require_observations=False)


def framed(raw, magic):
    records, at = [], 0
    while at < len(raw):
        need(at + 16 <= len(raw) and raw[at:at + 8] == magic, 'complete original transport header')
        size = struct.unpack_from('<Q', raw, at + 8)[0]
        need(size <= 1048576 and at + 16 + size <= len(raw), 'whole bounded transport frame')
        records.append(raw[at + 16:at + 16 + size])
        at += 16 + size
    need(at == len(raw), 'transport consumed through exact EOF')
    return records


def readback(directory, bind, require_observations=True):
    need(__debug__, 'original assertions enabled')
    directory = Path(directory).resolve(strict=True)
    raw_manifest = stable(directory / 'manifest.json', bind)
    manifest = json.loads(raw_manifest)
    source = json.loads(stable(directory / 'source.json', bind))
    need(manifest['schema'] == 'heptatorch.original-resource-frame-capture.r151.v1'
         and manifest['source_sha256'] == SOURCE and manifest['native_sha256'] == IMAGE
         and manifest['group'] in CASES and manifest['conditional_source_gate_preserved'] is True
         and manifest['runtime_trace_completed'] is False
         and {key: manifest[key] for key in source} == source
         and set(manifest) == set(source) | {'protocols', 'sessions', 'observations', 'blobs', 'drivers'},
         'complete frozen pre-execution source header and exact manifest structure')
    need(manifest['observer'] == pin(stable(Path(__file__), bind)), 'same complete capture and independent reader')
    repository, build = Path(manifest['repository']), Path(manifest['build'])
    need(source_contract(repository, build, bind) == manifest['complete_source_contract'],
         'independent complete initialization, cloning and frame-interior source proof')
    owner, audit, readers = original_readers(repository, directory.parent,
                                            manifest['original_owner_derivation'], bind)
    need(readers == manifest['original_readers'], 'whole original and additional Owner readers')
    need(len(manifest['drivers']) == 1, 'one complete original source-derived driver')
    for driver in manifest['drivers']:
        path = Path(driver['path']).resolve(strict=True)
        need(path.parent == directory.parent and driver['function'] == 'load_inputs'
             and pin(stable(path, bind)) == driver['file'], 'whole unchanged original driver input loader')
    protocols = manifest['protocols']
    need(len(protocols) == 1, 'one original protocol module per complete original resource suite')
    protocol = Path(protocols[0]['path'])
    need(pin(stable(protocol, bind)) == protocols[0]['protocol']
         and protocols[0]['protocol']['sha256'] == PROTOCOL
         and pin(stable(protocol.with_name('owner_client.py'), bind)) == protocols[0]['client']
         and protocols[0]['client']['sha256'] == CLIENT, 'whole original wire and own-child transport')
    wire, _ = module(protocol, bind, 'original_resource_wire_readback')
    blobs = {row['path']: row for row in manifest['blobs']}
    need(len(blobs) == len(manifest['blobs']), 'unique raw-byte inventory')
    used = set()

    def raw(row, suffix):
        relative = 'raw/' + row['raw']['sha256'] + '.' + suffix + '.gz'
        need(row['path'] == relative and blobs[relative] == row, 'one confined original byte subject')
        compressed = stable(directory / relative, bind, row['gzip'])
        decoded = gzip.decompress(compressed)
        need(pin(decoded) == row['raw'], 'whole gzip and decompressed original bytes')
        used.add(relative)
        return decoded

    sessions = manifest['sessions']
    need([row['case'] for row in sessions] == (CASES[manifest['group']] if sessions else []),
         'all original resource cases in original order')
    need(bool(sessions) or not require_observations, 'actual native frames are mandatory')
    indexes, counts, observations = [], {}, manifest['observations']
    for session in sessions:
        case = session['case']
        transport = directory.parent.parent / 'actual' / case / 'transport'
        need(str(transport) == session['directory'] and session['finished'] is True
             and session['exit_code'] == 0 and session['binary_sha256'] == IMAGE,
             'one completed original child and both original EOF assertions')
        ledger = json.loads(stable(transport / 'transport.json', bind))
        requests = framed(stable(transport / 'requests.frames.bin', bind), b'HTOWNR01')
        responses = framed(stable(transport / 'responses.frames.bin', bind), b'HTOWNS01')
        need(ledger['pid'] == session['pid'] and ledger['executable_sha256'] == IMAGE
             and ledger['exit_code'] == 0 and ledger['responses_before_stdin_eof'] is True
             and ledger['frames'] == session['frames_before_EOF'] == len(session['frames'])
             == len(requests) == len(responses) == len(ledger['rows']) and len(requests) > 0,
             'every original request, response, live-input row and frame count')
        previous = None
        for frame, index in enumerate(session['frames'], 1):
            need(type(index) is int and 1 <= index <= len(observations), 'complete observed frame index')
            row = observations[index - 1]
            need(row['case'] == case and row['pid'] == session['pid'] and row['frame'] == frame,
                 'original native case, PID and exact frame order')
            request, response = raw(row['request'], 'request'), raw(row['response'], 'response')
            need(request == requests[frame - 1] and response == responses[frame - 1],
                 'whole observations equal the original transport byte streams')
            domain = packet_domain(request)
            need(domain == row['request_domain'], 'all full64 opcodes recomputed from original bytes')
            before_raw, after_raw = raw(row['before'], 'owner'), raw(row['after'], 'owner')
            before = owner_domain(before_raw, row['before_domain']['pointer'], owner, audit)
            after = owner_domain(after_raw, row['after_domain']['pointer'], owner, audit)
            need(before == row['before_domain'] and after == row['after_domain']
                 and before['family'] == after['family'], 'both original Owner verifiers and full family words reproduce')
            if previous is not None:
                need(before == previous, 'whole Owner continuity between every pair of frames')
            previous = after
            status, _ = wire.parse(response)
            need(status == row['response_status'], 'complete original response parser')
            if not domain['valid_tensor_frame']:
                need(status == 100 and before_raw == after_raw and before['pointer'] == after['pointer'],
                     'malformed envelope refusals preserve every Owner byte')
            expected_row = dict(frame=frame, pid=session['pid'], response_bytes=len(response), stdin_open=True)
            need(row['original_frame_row'] == ledger['rows'][frame - 1] == expected_row,
                 'exact original live-input transport record')
            indexes.append(index)
        counts[case] = len(requests)
    need(indexes == list(range(1, len(observations) + 1)) and used == set(blobs),
         'no missing, repeated, reordered or unreferenced observations')
    expected_files = {'source.json', 'manifest.json', *blobs}
    need({str(path.relative_to(directory)) for path in directory.rglob('*') if path.is_file()} == expected_files
         and stable(directory / 'manifest.json', bind) == raw_manifest,
         'complete evidence inventory and final manifest reread')
    return dict(schema='heptatorch.original-resource-frame-readback.r151.v1',
        status='PASS_ALL_ORIGINAL_RESOURCE_FRAME_DOMAINS' if sessions else 'PREPARED_NO_FRAME_OBSERVATIONS',
        source_sha256=SOURCE, native_sha256=IMAGE, group=manifest['group'], manifest=pin(raw_manifest),
        sessions=len(sessions), frames=len(observations), cases=counts,
        every_original_request_and_response_byte_recomputed=True,
        every_pre_and_post_frame_complete_owner_redecoded_and_verified=True,
        full64_family_word_and_every_opcode_recomputed=True,
        original_transport_and_numeric_resource_assertions_modified=False,
        source_condition_discharged_by_complete_source_proof_and_observed_trace=bool(sessions),
        native_or_Torch_executed_by_readback=False)
