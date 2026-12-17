"""Independent process identities for the seven unchanged resource recipes.

Only Session construction and finish are wrapped. The original transport,
request writers, response parser, numerical and Owner predicates are inherited
unchanged. Birth metadata comes from the original client's own live child,
never from the hardware observation being checked. This is an additional
observation precondition, not a numerical or original35 qualification.
"""
import collections
import hashlib
import json
import marshal
import os
from pathlib import Path
import stat
import struct
import sys
import traceback
import types

CLIENT_SHA = 'dee3e4cb25ee1e5e06513e2f33478fbe274d9510ce2aaab9525815c72312946b'
PROTOCOL_SHA = '7a30d7bca140e3a4cc9d63a3e6930b92d2ffd60ad4503895419d8a63e67c8bd9'
SCHEMA = 'heptatorch.resource7.independent-process-identities.v1'
MIB = 1 << 20


def need(ok, message):
    if not ok:
        raise ValueError('resource process identity: ' + message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def strict_json(raw):
    def pairs(items):
        result = {}
        for key, value in items:
            need(key not in result, 'duplicate JSON key')
            result[key] = value
        return result
    def invalid(value):
        raise ValueError('nonfinite JSON constant ' + value)
    return json.loads(raw, object_pairs_hook=pairs, parse_constant=invalid)


def write(path, raw):
    with Path(path).open('xb') as stream:
        stream.write(raw)
        stream.flush()
        os.fsync(stream.fileno())


def dump(path, value):
    write(path, (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + '\n').encode())


def whole(path, bind=None, pin=None):
    path = Path(path).absolute()
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1, 'unique regular file: ' + str(path))
    raw = path.read_bytes()
    after = path.lstat()
    fields = ('st_dev', 'st_ino', 'st_size', 'st_mtime_ns', 'st_ctime_ns', 'st_mode')
    need(all(getattr(before, key) == getattr(after, key) for key in fields)
         and len(raw) == before.st_size, 'whole unchanged file: ' + str(path))
    digest = sha(raw)
    need(pin is None or digest == pin, 'complete SHA mismatch: ' + str(path))
    if bind is not None:
        need(bind(path, digest) == raw, 'caller custody reads the same complete bytes')
    return raw, dict(path=str(path), bytes=len(raw), sha256=digest, mode=stat.S_IMODE(before.st_mode))


def birth(raw, expected_pid, expected_parent, *, require_live=True):
    need(type(expected_pid) is int and expected_pid > 0 and
         type(expected_parent) is int and expected_parent > 0, 'explicit own child PID and parent')
    first = raw.find(b' ')
    closing = raw.rfind(b')')
    need(first > 0 and raw[first + 1:first + 2] == b'(' and closing > first + 1,
         'complete Linux proc stat comm field')
    need(raw[:first] == str(expected_pid).encode() and raw[closing + 1:closing + 2] == b' ',
         'proc stat belongs to the original child')
    fields = raw[closing + 2:].split()
    need(len(fields) >= 20, 'complete proc stat through field 22')
    need(len(fields[0]) == 1, 'single proc process state')
    state = fields[0].decode('ascii')
    need(state in ('R', 'S', 'D', 'T', 't', 'W', 'I', 'P', 'Z', 'X', 'x'), 'known proc process state')
    need(not require_live or state not in ('Z', 'X', 'x'), 'child identity observed before exit')
    parent = int(fields[1])
    ticks = int(fields[19])
    need(parent == expected_parent and ticks > 0, 'live child parent and positive birth tick')
    return dict(pid=expected_pid, start_ticks=ticks, parent_pid=parent, observed_state=state)


def code_identity(code):
    constants = tuple(code_identity(v) if isinstance(v, types.CodeType) else v for v in code.co_consts)
    return code.replace(co_filename='<whole pinned original source>', co_consts=constants)


def declared_codes(raw, filename):
    module = compile(raw, filename, 'exec', dont_inherit=True, optimize=0)
    return {c.co_name: c for c in module.co_consts if isinstance(c, types.CodeType)}


def pin_loaded_class(cls, expected, namespace):
    code = {c.co_name: c for c in expected.co_consts if isinstance(c, types.CodeType)}
    actual = {name: value for name, value in cls.__dict__.items() if isinstance(value, types.FunctionType)}
    need(set(actual) == set(code), 'whole original class method population: ' + cls.__name__)
    for name, value in actual.items():
        need(value.__globals__ is namespace and
             marshal.dumps(code_identity(value.__code__)) == marshal.dumps(code_identity(code[name])),
             'whole original loaded method unchanged: ' + name)
    return {name: sha(marshal.dumps(code_identity(value.__code__))) for name, value in actual.items()}


def pin_wire(wire, bind):
    need(not sys.flags.optimize, 'all original assertions remain enabled')
    protocol_raw, protocol = whole(wire.__file__, bind, PROTOCOL_SHA)
    client_raw, client = whole(wire.transport.__file__, bind, CLIENT_SHA)
    need(Path(wire.CLIENT).resolve() == Path(client['path']).resolve(), 'original protocol loads the fixed sibling client')
    need(wire.MIB == wire.transport.MIB == MIB and
         wire.transport.REQUEST_MAGIC == b'HTOWNR01' and wire.transport.RESPONSE_MAGIC == b'HTOWNS01',
         'original wire framing constants')
    owner = wire.transport.OwnerSession
    need(wire.Session.__bases__ == (owner,), 'original Session directly extends original OwnerSession')
    pcode = declared_codes(protocol_raw, protocol['path'])
    ccode = declared_codes(client_raw, client['path'])
    methods = dict(OwnerSession=pin_loaded_class(owner, ccode['OwnerSession'], wire.transport.__dict__),
                   Session=pin_loaded_class(wire.Session, pcode['Session'], wire.__dict__),
                   Payload=pin_loaded_class(wire.Payload, pcode['Payload'], wire.__dict__))
    for module, expected in ((wire, pcode), (wire.transport, ccode)):
        for name, code in expected.items():
            value = getattr(module, name)
            if isinstance(value, types.FunctionType):
                need(value.__globals__ is module.__dict__ and
                     marshal.dumps(code_identity(value.__code__)) == marshal.dumps(code_identity(code)),
                     'whole original loaded wire helper unchanged: ' + name)
    return dict(protocol=protocol, client=client, original_loaded_method_codes=methods)


def source_code_manifest(protocol_raw, client_raw, protocol_path, client_path):
    pcode = declared_codes(protocol_raw, protocol_path)
    ccode = declared_codes(client_raw, client_path)
    methods = {}
    for name, code in (('OwnerSession', ccode['OwnerSession']),
                       ('Session', pcode['Session']), ('Payload', pcode['Payload'])):
        methods[name] = {child.co_name: sha(marshal.dumps(code_identity(child)))
                         for child in code.co_consts if isinstance(child, types.CodeType)}
    return methods


def frames(raw, magic, *, response=False):
    result = []
    at = 0
    while at < len(raw):
        start = at
        need(at + 16 <= len(raw), 'complete frame header through EOF')
        actual, size = struct.unpack_from('<8sQ', raw, at)
        need(actual == magic and size <= MIB and (not response or size >= 32), 'original whole frame magic/length')
        at += 16
        need(at + size <= len(raw), 'complete original frame body')
        body = raw[at:at + size]
        at += size
        result.append(dict(frame=len(result) + 1, stream_offset=start, framed_bytes=16 + size,
                           body_bytes=size, body_sha256=sha(body), framed_sha256=sha(raw[start:at])))
    need(at == len(raw), 'all original frame bytes consumed')
    return result


def session_proof(directory, launch, terminal, *, bind=None):
    need(launch['schema'] == SCHEMA and terminal['schema'] == SCHEMA,
         'whole launch and terminal schemas')
    need(terminal['status'] == 'PASS_ORIGINAL_FINISH_AND_COMPLETE_TRANSPORT' and
         terminal['original_finish_completed'] is True and terminal['original_finish_calls'] == 1,
         'one original successful finish, no failed attempt promoted')
    raw_birth, birth_file = whole(directory / 'birth.proc-stat.bin', bind)
    identity = birth(raw_birth, launch['pid'], launch['parent_pid'])
    need(identity == launch['birth'] and birth_file == launch['birth_file'], 'whole independently captured live birth')
    transport_root = Path(launch['transport_directory'])
    need(transport_root.is_absolute() and not transport_root.is_symlink() and transport_root.is_dir(),
         'actual original transport directory')
    raw, tfile = whole(transport_root / 'transport.json', bind)
    transport = strict_json(raw)
    need(set(transport) == {'pid', 'frames', 'executable_sha256', 'rows', 'exit_code', 'responses_before_stdin_eof'},
         'complete unchanged original transport schema')
    need(all(type(transport[k]) is int for k in ('pid', 'frames', 'exit_code')) and
         all(type(terminal[k]) is int for k in ('frames', 'exit_code', 'expected_exit_code')) and
         transport['frames'] > 0, 'strict integer process/frame/terminal fields')
    need(transport['pid'] == identity['pid'] and transport['executable_sha256'] == launch['image']['sha256']
         and transport['exit_code'] == terminal['exit_code'] == terminal['expected_exit_code']
         and transport['responses_before_stdin_eof'] is True, 'original process, image, terminal and stdin lifetime')
    image, image_file = whole(launch['image']['path'], bind, launch['expected_image_sha256'])
    need(image_file == launch['image'] and image, 'same complete image before and after original process')
    request_raw, request_file = whole(transport_root / 'requests.frames.bin', bind)
    response_raw, response_file = whole(transport_root / 'responses.frames.bin', bind)
    requests = frames(request_raw, b'HTOWNR01')
    responses = frames(response_raw, b'HTOWNS01', response=True)
    need(requests and len(requests) == len(responses) == transport['frames'] == terminal['frames'],
         'complete original request/response population')
    rows = [dict(frame=i + 1, pid=identity['pid'], response_bytes=response['body_bytes'], stdin_open=True)
            for i, response in enumerate(responses)]
    for row in transport['rows'] + terminal['rows']:
        need(type(row) is dict and set(row) == {'frame', 'pid', 'response_bytes', 'stdin_open'} and
             all(type(row[k]) is int for k in ('frame', 'pid', 'response_bytes')) and
             row['stdin_open'] is True, 'strict original receive-row schema and integer fields')
    need(rows == transport['rows'] == terminal['rows'], 'all original receive rows exactly reconstructed')
    counts = dict(sorted(collections.Counter(row['body_sha256'] for row in requests).items()))
    expected = dict(pid=identity['pid'], start_ticks=identity['start_ticks'],
                    image_sha256=image_file['sha256'], exit_code=transport['exit_code'],
                    minimum_entry_calls=len(requests), wire_sha256_counts=counts)
    return dict(identity=identity, expected_native_process=expected,
                launch=launch, terminal=terminal, transport=transport,
                files=dict(birth=birth_file, image=image_file, transport=tfile,
                           requests=request_file, responses=response_file),
                complete_request_frames=requests, complete_response_frames=responses,
                original_finish_assertions_preserved=True, original_transport_sources_modified=False,
                expected_identity_obtained_from_hardware_trace=False)


def bind_session(wire, *, capture_directory, expected_image_sha256, bind):
    """Install once on one freshly loaded original protocol module, before use."""
    need(type(expected_image_sha256) is str and len(expected_image_sha256) == 64 and
         all(c in '0123456789abcdef' for c in expected_image_sha256), 'explicit actual image SHA')
    sources = pin_wire(wire, bind)
    _, producer = whole(__file__, bind)
    target = Path(capture_directory).absolute()
    target.mkdir(parents=True, exist_ok=False)
    (target / 'sessions').mkdir()
    original = wire.Session
    state = dict(next_index=0)
    dump(target / 'installation.json', dict(schema=SCHEMA, producer=producer, sources=sources,
         expected_image_sha256=expected_image_sha256, original_class_name=original.__qualname__,
         overridden_methods=['__init__', 'finish'], all_other_methods_inherited_exactly=True,
         original_transport_source_bytes_modified=False, hardware_trace_used_for_identity=False))

    class IndependentIdentitySession(original):
        def __init__(self, *args, **kwargs):
            index = state['next_index']
            state['next_index'] += 1
            directory = target / 'sessions' / ('%06d' % index)
            directory.mkdir(exist_ok=False)
            self._resource_identity_directory = directory
            self._resource_original_finish_calls = 0
            completed = False
            try:
                original.__init__(self, *args, **kwargs)
                completed = True
                need(self.directory is not None and self.exit_code is None, 'original live recorded session')
                pid, parent = self.pid, os.getpid()
                raw = Path('/proc/%d/stat' % pid).read_bytes()
                identity = birth(raw, pid, parent)
                write(directory / 'birth.proc-stat.bin', raw)
                _, birth_file = whole(directory / 'birth.proc-stat.bin')
                _, image = whole(self.executable, bind, expected_image_sha256)
                need(image['sha256'] == self.binary_sha256, 'original client independently hashes identical executable')
                launch = dict(schema=SCHEMA, status='CAPTURED_OWN_LIVE_CHILD', index=index,
                              pid=pid, parent_pid=parent, birth=identity, birth_file=birth_file,
                              image=image, expected_image_sha256=expected_image_sha256,
                              transport_directory=str(self.directory.absolute()),
                              original_constructor_completed=True, original_constructor_calls=1)
                dump(directory / 'launch.json', launch)
            except BaseException as error:
                failure = dict(schema=SCHEMA, status='FAIL', error=repr(error),
                               traceback=traceback.format_exc(), pid=getattr(self, 'pid', None),
                               original_constructor_completed=completed)
                # The extra observer may fail after the original constructor
                # returned. Its caller cannot yet own self; finish this same
                # own child once using the original cleanup, retaining failure.
                if completed:
                    try:
                        original.finish(self)
                        failure['original_cleanup_completed'] = True
                    except BaseException as cleanup:
                        failure['original_cleanup_error'] = repr(cleanup)
                dump(directory / 'constructor-failure.json', failure)
                raise

        def finish(self, expected=0, release_probe=True):
            directory = self._resource_identity_directory
            self._resource_original_finish_calls += 1
            try:
                need(self._resource_original_finish_calls == 1, 'one original finish call per own child')
                result = original.finish(self, expected=expected, release_probe=release_probe)
                terminal = dict(schema=SCHEMA, status='PASS_ORIGINAL_FINISH_AND_COMPLETE_TRANSPORT',
                     original_finish_completed=True, original_finish_calls=1,
                     expected_exit_code=expected, exit_code=self.exit_code,
                     frames=self.frames, rows=self.rows)
                dump(directory / 'terminal.json', terminal)
                launch = strict_json(whole(directory / 'launch.json')[0])
                proof = session_proof(directory, launch, terminal, bind=bind)
                dump(directory / 'proof.json', proof)
                return result
            except BaseException as error:
                path = directory / ('finish-failure-%06d.json' % self._resource_original_finish_calls)
                dump(path, dict(schema=SCHEMA, status='FAIL', original_finish_calls=self._resource_original_finish_calls,
                     error=repr(error), traceback=traceback.format_exc(), exit_code=self.exit_code))
                raise

    wire.Session = IndependentIdentitySession
    need(set(IndependentIdentitySession.__dict__) - {'__module__', '__doc__', '__qualname__'} == {'__init__', 'finish'},
         'only original construction/finish are wrapped')
    return wire


def readback(capture_directory, bind=None):
    """Fully reread all own-client records; no trace/report supplies identities."""
    target = Path(capture_directory).absolute()
    need(target.is_dir() and not target.is_symlink(), 'original capture directory')
    need({p.name for p in target.iterdir()} == {'installation.json', 'sessions'}, 'complete capture member population')
    installation = strict_json(whole(target / 'installation.json', bind)[0])
    need(installation['schema'] == SCHEMA and installation['overridden_methods'] == ['__init__', 'finish']
         and installation['all_other_methods_inherited_exactly'] is True
         and installation['original_transport_source_bytes_modified'] is False
         and installation['hardware_trace_used_for_identity'] is False, 'exact independent wrapper scope')
    _, producer = whole(__file__, bind)
    need(installation['producer'] == producer, 'same full identity producer')
    source_raw = {}
    for name, pin in (('protocol', PROTOCOL_SHA), ('client', CLIENT_SHA)):
        row = installation['sources'][name]
        source_raw[name], actual = whole(row['path'], bind, pin)
        need(actual == row, 'whole original transport source remains unchanged')
    need(installation['sources']['original_loaded_method_codes'] == source_code_manifest(
         source_raw['protocol'], source_raw['client'], installation['sources']['protocol']['path'],
         installation['sources']['client']['path']), 'every captured original method fingerprint independently recomputed')
    entries = sorted((target / 'sessions').iterdir())
    need(entries and [p.name for p in entries] == ['%06d' % i for i in range(len(entries))],
         'all constructor attempts contiguous and nonempty')
    proofs, expected, seen = [], [], set()
    for index, directory in enumerate(entries):
        need(directory.is_dir() and not directory.is_symlink() and
             {p.name for p in directory.iterdir()} == {'birth.proc-stat.bin', 'launch.json', 'terminal.json', 'proof.json'},
             'each original attempt has exactly one complete successful capture, failures cannot be omitted')
        launch = strict_json(whole(directory / 'launch.json', bind)[0])
        terminal = strict_json(whole(directory / 'terminal.json', bind)[0])
        need(type(launch['index']) is int and launch['index'] == index and launch['original_constructor_completed'] is True
             and launch['original_constructor_calls'] == 1
             and launch['expected_image_sha256'] == installation['expected_image_sha256'], 'one original constructor and expected image')
        actual = session_proof(directory, launch, terminal, bind=bind)
        need(actual == strict_json(whole(directory / 'proof.json', bind)[0]), 'every full independently recomputed session field')
        row = actual['expected_native_process']
        key = (row['pid'], row['start_ticks'])
        need(key not in seen, 'no duplicate own native process identity')
        seen.add(key)
        expected.append(row)
        proofs.append(actual)
    return dict(schema=SCHEMA, status='PASS_COMPLETE_INDEPENDENT_ORIGINAL_PROCESS_IDENTITIES',
                installation=installation, sessions=proofs, expected_native_processes=expected,
                complete_native_processes=len(expected),
                complete_original_wire_occurrences=sum(row['minimum_entry_calls'] for row in expected),
                wire_multiplicity_preserved=True, request_and_response_bytes_complete=True,
                identity_from_original_live_client=True, identity_from_hardware_trace=False,
                numerical_qualification_transferred=False, original35_qualified=False,
                full_pytorch_rewrite_complete=False)
