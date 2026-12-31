"""Bounded fresh replay of a fixed original failed 3043 prefix.

This is a diagnostic only: original archived frame bodies/responses and all
Owner observations through the selected prefix are compared, without running
new numerical cases or granting any original3043 qualification.
"""
import collections
import hashlib
import importlib.util
import json
import lzma
import os
from pathlib import Path
import resource
import signal
import stat
import struct
import sys
import time
import traceback
import zipfile

BASE = Path('/dev/shm/heptatorch-numeric-v9-archive-recovery-v1')
TARGET = sys.argv[1] if len(sys.argv)==2 else ''
if TARGET not in ('original','candidate'): raise ValueError('fixed original or candidate target only')
OUT = Path('/dev/shm/heptatorch-zero-flags-fixed-'+TARGET+'-recovered-v2')
NATIVE_BYTES = 16777216 if TARGET=='candidate' else 16773120
ZIP = BASE / 'complete.zip'
SHA = '163486394f239d0fa426b62151428ed60fec9afaa5a2257af73a5ddd75865e9e'
NATIVE_SHA = '9f20abbea14c4b73b6aa56362783f3d57f997b953c53529107d7a0a41dc8d020' if TARGET=='candidate' else '7c60440b5b1fb8fba57a57e2da13eba49ed725a7c178dc9f0a7b0693213246fc'
CANDIDATE = Path('/dev/shm/heptatorch-zero-flags-native-recovered-v2/heptatorch') if TARGET=='candidate' else Path('/workspace/heptatorch-root-owner-journal-bulk-io-recovered-v1/restored/native-build/heptatorch')
DECLARED_NATIVE_PATH = '/dev/shm/heptatorch-zero-flags-native-recovered-v2/heptatorch' if TARGET=='candidate' else '/tmp/heptatorch-root-owner-journal-bulk-io-v1/native-build/heptatorch'
BUILD_PIN = {'bytes':268501,'sha256':'423335b859d96d84999f64a9bb51655f06f9fec335c2c20a8448d7895e4c9c74'} if TARGET=='candidate' else {'bytes':248184,'sha256':'05723d2bb0f53a01aa6d8bb72e24b1e2919ef5dc1b66588ff15f59c7146e1c39'}
BUILD_REPORT = CANDIDATE.parent / 'REPORT.json'
PREFIX = 'original3043-matching/result/actual/batches/0000/'
READ_LIMIT = 11800
REPEATS = 128

def need(v, m):
    if not v:
        raise AssertionError(m)

def pin(b):
    return {'bytes': len(b), 'sha256': hashlib.sha256(b).hexdigest()}

def write(name, value):
    b = (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + '\n').encode()
    with (OUT / name).open('xb') as f:
        f.write(b)
    need((OUT / name).read_bytes() == b, 'complete report readback')
    return pin(b)

def load(name, path, size, sha):
    b = path.read_bytes()
    need(pin(b) == {'bytes': size, 'sha256': sha}, 'fixed original Python source')
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    exec(compile(b, str(path), 'exec'), module.__dict__)
    return module

def key(body):
    count = struct.unpack_from('<Q', body, 8)[0]
    result = []
    for i in range(count):
        words = struct.unpack_from('<8Q', body, 32 + i * 64)
        value = str(words[0])
        if words[0] == 96:
            value += '/query' + str(words[2])
            if words[2] == 7:
                value += '/action' + str(words[3])
        result.append(value)
    return '+'.join(result)

def timeout(_signum, _frame):
    raise TimeoutError('bounded diagnostic 90-second wall limit')

def main():
    need(not OUT.exists(), 'fresh diagnostic output')
    # Exact archived source and the separately built diagnostic image are checked.
    need(ZIP.stat().st_size == 239660211, 'fixed archive size')
    with ZIP.open('rb') as f:
        need(hashlib.file_digest(f, 'sha256').hexdigest() == SHA, 'whole artifact SHA')
    OUT.mkdir()
    (OUT / 'actual-owners').mkdir()
    resource.setrlimit(resource.RLIMIT_CPU, (60, 60))
    resource.setrlimit(resource.RLIMIT_AS, (4 << 30, 4 << 30))
    resource.setrlimit(resource.RLIMIT_CORE, (0, 0))
    signal.signal(signal.SIGALRM, timeout)
    signal.alarm(90)
    os.nice(19)
    start = time.monotonic()
    child_cpu_before = resource.getrusage(resource.RUSAGE_CHILDREN)
    result = {'schema': 'heptatorch.original3043.fixed-prefix-performance-diagnostic.v1',
              'original_full3043_qualification': None, 'numerical_qualification': None,
              'resources': {'CPU_seconds': 60, 'wall_alarm_seconds': 90,
                            'address_space_bytes': 4 << 30, 'nice': os.getpriority(os.PRIO_PROCESS, 0),
                            'native_session_timeout_seconds': 10, 'maximum_native_children': 1},
              'archive': {'bytes': 239660211, 'sha256': SHA},
              'native': {'bytes':NATIVE_BYTES, 'sha256': NATIVE_SHA},
              'original_native': {'bytes':16777216,'sha256':'411f6f2d1f23c995081d0d4c2b46d90620786bb4a9c892dd3613644f98f73493'}}
    native = None
    try:
        L = load('original3043_profile_native', Path('/workspace/heptatorch-getw-fixed8-v1/profile-inputs/_native.py'),
                 18709, '4dec04918159b07a2cb0c4e75932ce176c7db3e023d751be793c7a5d9afbd026')
        OWNER = load('original3043_profile_owner', Path('/workspace/heptatorch-getw-fixed8-v1/profile-inputs/owner_observer.py'),
                     14175, '663d83cf9c11ff50c51da6dd9e193427188d017203e56a3ee4b68b9f8bdba318')
        BOUNDARIES=load('original3043_complete_boundary_control',Path('/workspace/heptatorch-numeric-query-journal-recovery-v2/history/CHECK_QUERY_JOURNAL_BOUNDARIES.py'),6183,'7f3ebc519ceab9142dabe8a3148ac7e02d4f3c3b623bb07bc371d5b2f4aa345c')
        with zipfile.ZipFile(ZIP) as z:
            raw_native = z.read('native/result/cold/heptatorch')
            need(pin(raw_native) == result['original_native'], 'entire original executable')
            build_raw=BUILD_REPORT.read_bytes()
            need(pin(build_raw)==BUILD_PIN,'actual complete bounded candidate build')
            build=json.loads(build_raw)
            need(build['status']=='PASS_DIAGNOSTIC_BUILD_ONLY' and build['native']=={'path':DECLARED_NATIVE_PATH,'bytes':NATIVE_BYTES,'sha256':NATIVE_SHA},'exact actual candidate output')
            raw_native=CANDIDATE.read_bytes()
            need(pin(raw_native)==result['native'],'whole candidate executable')
            result['candidate_build_report']=pin(build_raw)
            executable = OUT / 'diagnostic-native'
            executable.write_bytes(raw_native)
            executable.chmod(0o500)
            del raw_native
            owners = json.loads(z.read(PREFIX + 'native/owners/index.json'))
            stop = next(r['frame'] for r in owners if r['frame'] >= READ_LIMIT)
            need(READ_LIMIT <= stop < READ_LIMIT + 2048, 'bounded original Owner checkpoint')
            owners_by_frame = collections.defaultdict(list)
            for row in owners:
                if row['frame'] <= stop:
                    owners_by_frame[row['frame']].append(row)
            expected_events = z.open(PREFIX + 'native/frames.jsonl')
            current_expected = [None]
            events = []
            class Profile(L.NativeSession):
                def _event(self, event):
                    if current_expected[0] is not None:
                        need(event == current_expected[0], 'every original request/response/status event')
                    super()._event(event)
                    events.append(event)
            created = []
            def guard(event, args):
                if event == 'subprocess.Popen':
                    exe, argv, cwd, env = args
                    need(str(exe) == str(executable) and argv == [str(executable)]
                         and cwd is None and env == {'PATH': ''} and not created,
                         'sole exact original native child')
                    created.append({'executable': str(executable), 'argv': argv, 'cwd': cwd, 'env': env})
                elif event in ('os.system', 'os.exec', 'os.posix_spawn') or event.startswith('socket.'):
                    raise RuntimeError('no other process or network in diagnostic')
            sys.addaudithook(guard)
            native = Profile(executable, timeout=10, expected_sha256=NATIVE_SHA,
                             trace_directory=OUT / 'trace')
            source = OWNER.proxy(native)
            timings = collections.defaultdict(list)
            seen_bodies = {}
            owner_results = []
            with z.open(PREFIX + 'native/requests.frames.bin') as stream:
                for frame in range(1, stop + 1):
                    h = stream.read(16)
                    need(len(h) == 16, 'original complete prefix envelope')
                    magic, length = struct.unpack('<8sQ', h)
                    need(magic == b'HTOWNR01' and 32 <= length <= 1 << 20, 'original request bounds')
                    body = stream.read(length)
                    need(len(body) == length, 'whole original body')
                    event = json.loads(expected_events.readline())
                    need(event['frame'] == frame and event['request'] == pin(h + body), 'original event/body binding')
                    current_expected[0] = event
                    t = time.perf_counter_ns()
                    try:
                        native.exchange(body)
                    except L.NativeError:
                        pass
                    timings[key(body)].append(time.perf_counter_ns() - t)
                    if event['status'] == 0 and length == 96:
                        words = struct.unpack_from('<8Q', body, 32)
                        if words[0] == 96 and words[2] in (6, 7):
                            seen_bodies[(words[1], words[2], words[3])] = body
                    for row in owners_by_frame.get(frame, []):
                        packed = z.read(PREFIX + 'native/owners/' + row['raw'])
                        d = lzma.LZMADecompressor()
                        expected = d.decompress(packed)
                        need(d.eof and not d.unused_data and pin(expected) == {'bytes': row['length'], 'sha256': row['sha256']}, 'full original Owner extent')
                        actual = source.owner()
                        need(actual['bytes'] == expected and actual['length'] == row['length'] and actual['live'] == row['live'], 'complete original Owner matches prefix replay')
                        owner_image=lzma.compress(actual['bytes'],preset=1)
                        owner_decoder=lzma.LZMADecompressor()
                        need(owner_decoder.decompress(owner_image)==actual['bytes'] and owner_decoder.eof and not owner_decoder.unused_data,'complete actual Owner snapshot inverse')
                        owner_name='actual-owners/%04d.owner.xz'%len(owner_results)
                        (OUT/owner_name).write_bytes(owner_image)
                        owner_results.append({'frame': frame, 'label': row['label'], **pin(expected),'complete_actual_snapshot':{'path':owner_name,**pin(owner_image)}})
            current_expected[0] = None
            baseline = source.owner()['bytes']
            mem = OWNER.Memory(baseline)
            live = OWNER.live_rows(mem, 1)
            controls = []
            for query, action in ((7, 2), (6, 0), (7, 3)):
                selected = next(((h, b) for (h, q, a), b in reversed(list(seen_bodies.items()))
                                 if h in live and (q, a) == (query, action)), None)
                if selected is None:
                    controls.append({'query': query, 'action': action, 'present_in_original_prefix_and_live': False})
                    continue
                handle, body = selected
                before = source.owner()['bytes']
                measurements = []
                previous = len(events)
                for _ in range(REPEATS):
                    t = time.perf_counter_ns()
                    try:
                        native.exchange(body)
                    except L.NativeError:
                        pass
                    measurements.append(time.perf_counter_ns() - t)
                after = source.owner()['bytes']
                need(all(e['status'] == 0 for e in events[previous:]), 'successful original read-only diagnostic request')
                controls.append({'query': query, 'action': action, 'handle': handle,
                    'present_in_original_prefix_and_live': True, 'request': pin(body),
                    'repeats': REPEATS, 'nanoseconds': measurements, 'owner_before': pin(before),
                    'owner_after': pin(after), 'whole_owner_unchanged': before == after,
                    'live_nodes': mem.q(8) - 1, 'slots': mem.slots})
                if before != after:
                    for label, raw in (('before', before), ('after', after)):
                        (OUT / ('query-' + str(query) + '-' + str(action) + '-' + label + '.owner.xz')).write_bytes(lzma.compress(raw, preset=1))
            result['native_boundary_controls']=BOUNDARIES.run(native,source,OWNER,L.NativeError,baseline,seen_bodies,events,OUT)
            need(BUILD_REPORT.read_bytes()==build_raw,'final whole candidate build report reread')
            need(pin(CANDIDATE.read_bytes())==result['native'],'final whole physical executable reread')
            native.close()
            terminal = json.loads((OUT / 'trace/transport.json').read_bytes())
            need(terminal['exit_code'] == 0 and terminal['clean_eof'] is True and terminal['process_stopped'] is True
                 and terminal['error'] is None and terminal['cleanup_errors'] == []
                 and terminal['stderr']['bytes'] == terminal['stdout_after_responses']['bytes'] == 0,
                 'complete actual native diagnostic terminal')
            result.update(status='PASS_DIAGNOSTIC_ONLY', original_prefix_frames=stop,
                          original_owner_observations=owner_results, actual_child=created,
                          repeat_controls=controls, terminal=terminal,
                          timed_groups={k: {'count': len(v), 'sum_ns': sum(v), 'min_ns': min(v), 'max_ns': max(v),
                                            'median_ns': sorted(v)[len(v)//2]} for k, v in timings.items()})
    except BaseException as error:
        result.update(status='FAIL', error=repr(error), traceback=traceback.format_exc())
        if native is not None:
            try:
                native.close()
            except BaseException as cleanup:
                result['cleanup_error'] = repr(cleanup)
    finally:
        signal.alarm(0)
        usage = resource.getrusage(resource.RUSAGE_CHILDREN)
        result['elapsed_seconds'] = time.monotonic() - start
        result['child_user_seconds'] = usage.ru_utime - child_cpu_before.ru_utime
        result['child_system_seconds'] = usage.ru_stime - child_cpu_before.ru_stime
        report = write('REPORT.json', result)
        durable=Path(__file__).resolve().parent/('FIXED_'+TARGET.upper()+'_REPORT.json')
        with durable.open('xb')as f:f.write((OUT/'REPORT.json').read_bytes())
        print(json.dumps({'status': result['status'], 'report': report,
                          'elapsed_seconds': result['elapsed_seconds']}, sort_keys=True))
    return 0 if result['status'] == 'PASS_DIAGNOSTIC_ONLY' else 1

if __name__ == '__main__':
    sys.exit(main())
