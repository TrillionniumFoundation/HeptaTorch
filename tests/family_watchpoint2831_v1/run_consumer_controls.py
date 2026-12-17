"""Execute two real control images and reject independent observation defects."""
from pathlib import Path
import copy
import hashlib
import importlib.util
import json
import shutil
import struct
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location('family_observation_controlled', ROOT / 'family_observation.py')
consumer = importlib.util.module_from_spec(spec); spec.loader.exec_module(consumer)


def run(argv, stem):
    start = time.monotonic()
    p = subprocess.run(argv, capture_output=True, timeout=60)
    (ROOT / (stem + '.stdout')).write_bytes(p.stdout)
    (ROOT / (stem + '.stderr')).write_bytes(p.stderr)
    result = dict(argv=argv, exit_code=p.returncode, stdout_bytes=len(p.stdout), stderr_bytes=len(p.stderr),
        stdout_sha256=hashlib.sha256(p.stdout).hexdigest(), stderr_sha256=hashlib.sha256(p.stderr).hexdigest(),
        elapsed_seconds=time.monotonic() - start, stdout_EOF=True, stderr_EOF=True)
    (ROOT / (stem + '.terminal.json')).write_text(json.dumps(result, indent=2, sort_keys=True) + '\n')
    assert p.returncode == 0 and not p.stderr, (stem, p.stderr)
    return p.stdout


def write(path, value):
    path.write_text(json.dumps(value, indent=2, sort_keys=True) + '\n')


def main():
    old = json.loads((ROOT / 'controls-report.json').read_bytes())
    assert old['status'] == 'PASS_COMPLETE_MACHINE_CONTROLS' and old['cases'] == 20
    second = ROOT / 'probe-aligned'
    run(['/usr/bin/cc', '-std=gnu11', '-O0', '-g0', '-fno-pie', '-no-pie', '-falign-functions=64',
         '-Wall', '-Wextra', '-Werror', str(ROOT / 'probe.c'), '-o', str(second)], 'compile-aligned')
    symbols = run(['/usr/bin/nm', '-S', str(second)], 'symbols-aligned').decode()
    symbols = [r.split() for r in symbols.splitlines() if r.endswith(' hia_probe_entry')]
    assert len(symbols) == 1
    entry = int(symbols[0][0], 16); raw = second.read_bytes()
    phoff = struct.unpack_from('<Q', raw, 32)[0]
    phsize, phcount = struct.unpack_from('<HH', raw, 54)
    offsets = []
    for index in range(phcount):
        kind, flags, off, addr, physical, size, memory, align = struct.unpack_from('<IIQQQQQQ', raw, phoff + index * phsize)
        if kind == 1 and flags & 1 and addr <= entry < addr + size:
            offsets.append(off + entry - addr)
    assert len(offsets) == 1
    first = json.loads((ROOT / 'probe-profile.json').read_bytes())
    other = dict(first, native_sha256=hashlib.sha256(raw).hexdigest(), native_bytes=len(raw),
                 entry_address=entry, entry_prefix_hex=raw[offsets[0]:offsets[0] + 64].hex())
    assert first['native_sha256'] != other['native_sha256'] and first['entry_address'] != other['entry_address']
    bundle = dict(schema='heptatorch.family-watchpoint.profile-bundle.v1', profiles=[first, other])
    bundle_path = ROOT / 'bundle-profile.json'; write(bundle_path, bundle)
    config = ROOT / 'independent-config.json'
    write(config, dict(commands=[[str(ROOT / 'probe'), '0', '0'], [str(second), '0', '217']]))
    original = ROOT / 'independent-original'
    original_argv = [sys.executable, '-I', '-S', '-B', str(ROOT / 'launch_controls.py'), str(config), str(original)]
    traced = ROOT / 'independent-two-images'
    run([sys.executable, '-I', '-S', '-B', str(ROOT / 'watchpoint.py'), '--profile', str(bundle_path),
         '--output', str(traced), '--cwd', str(ROOT), '--', *original_argv], 'independent-two-images')
    native = json.loads((original / 'native-processes.json').read_bytes())
    expected = dict(profile_path=bundle_path, observer_source_path=ROOT / 'watchpoint.py',
                    expected_root_argv=original_argv, expected_root_cwd=str(ROOT), expected_native_processes=native)
    positive = consumer.verify_trace(traced, **expected)
    assert positive['complete_native_processes'] == 2 and positive['complete_frames'] == 4
    assert positive['complete_hardware_write_events'] == 36 and positive['original_required_wire_occurrences'] == 4
    write(ROOT / 'consumer-positive.json', positive)
    result = []

    def rejection(label, mutate, expect):
        target = ROOT / ('negative-' + label)
        shutil.copytree(traced, target)
        opts = copy.deepcopy(expected)
        report = json.loads((target / 'report.json').read_bytes())
        events = [json.loads(line) for line in (target / 'events.jsonl').read_bytes().splitlines()]
        mutate(target, opts, report, events)
        # Refresh the outer journal and report hashes to reach semantic checks.
        raw_events = b''.join((json.dumps(e, sort_keys=True) + '\n').encode() for e in events)
        (target / 'events.jsonl').write_bytes(raw_events)
        report['event_stream_sha256'] = hashlib.sha256(raw_events).hexdigest()
        report['complete_event_count'] = len(events)
        write(target / 'report.json', report)
        try:
            consumer.verify_trace(target, **opts)
        except (ValueError, KeyError, OSError) as error:
            assert expect in str(error), (label, str(error), expect)
            result.append(dict(case=label, rejected=True, reached=expect, error=str(error),
                refreshed_outer_journal_hash=True,
                report_sha256=hashlib.sha256((target / 'report.json').read_bytes()).hexdigest(),
                event_stream_sha256=hashlib.sha256(raw_events).hexdigest()))
        else:
            raise AssertionError('accepted negative ' + label)

    def bad_middle(path, opts, report, events):
        e = next(e for e in events if e['kind'] == 'family-write')
        e['value'] = 1; e['unchanged'] = True
    rejection('intermediate-restored-word', bad_middle, 'family word never changes')
    def bad_sequence(path, opts, report, events):
        events[3]['sequence'] += 1
    rejection('missing-journal-sequence', bad_sequence, 'strict contiguous event sequence')
    def bad_birth(path, opts, report, events):
        opts['expected_native_processes'][0]['start_ticks'] += 1
    rejection('wrong-original-birth', bad_birth, 'exact independent original native population')
    def omitted_native(path, opts, report, events):
        opts['expected_native_processes'].pop()
    rejection('omitted-original-process', omitted_native, 'exact independent original native population')
    def bad_image(path, opts, report, events):
        opts['expected_native_processes'][0]['image_sha256'] = opts['expected_native_processes'][1]['image_sha256']
    rejection('wrong-original-image', bad_image, 'exact independent original native population')
    def bad_exit(path, opts, report, events):
        opts['expected_native_processes'][0]['exit_code'] = 7
    rejection('wrong-original-terminal', bad_exit, 'exact independent original native population')
    def bad_wire(path, opts, report, events):
        capsule = next((path / 'wire').iterdir())
        raw = bytearray(capsule.read_bytes()); raw[-1] ^= 1; capsule.write_bytes(raw)
    rejection('changed-whole-wire', bad_wire, 'every complete original request')
    def bad_return(path, opts, report, events):
        next(e for e in events if e['kind'] == 'frame-return')['final_family'] = 221
    rejection('wrong-return-word', bad_return, 'original return preserves the family domain')
    def bad_registers(path, opts, report, events):
        next(e for e in events if e['kind'] == 'frame-enter')['registers'][1] += 8
    rejection('adjacent-hardware-word', bad_registers, 'complete eight-byte write watchpoint')
    def bad_exec_check(path, opts, report, events):
        next(e for e in events if e['kind'] == 'matched-image')['executable_loads_verified_at_exec'] = False
    rejection('unchecked-executable-load', bad_exec_check, 'every complete executable LOAD verified at exec')
    def bad_exit_check(path, opts, report, events):
        next(e for e in events if e['kind'] == 'exit-stop' and e['matched'])['executable_loads_verified_at_exit'] = False
    rejection('unchecked-executable-exit', bad_exit_check, 'every admitted full executable LOAD')
    def bad_profile(path, opts, report, events):
        new = copy.deepcopy(bundle); new['profiles'][0]['entry_address'] += 1
        p = path / 'different-profile.json'; write(p, new); write(path / 'profile.json', new)
        opts['profile_path'] = p; report['profile'] = new
    rejection('wrong-linked-entry-profile', bad_profile, 'whole actual image, entry and original identity')
    def missing_return(path, opts, report, events):
        events[:] = [e for e in events if not (e['kind'] == 'frame-return' and e['pid'] == native[0]['pid'] and e['frame'] == 2)]
        for i, event in enumerate(events, 1): event['sequence'] = i
    rejection('abandoned-second-entry', missing_return, 'all entries returned before')
    def delete_frame(path, opts, report, events):
        pid = native[0]['pid']
        events[:] = [e for e in events if not (e['pid'] == pid and e.get('frame') == 2)]
        for i, event in enumerate(events, 1): event['sequence'] = i
        report['frames'] = [f for f in report['frames'] if not (f['pid'] == pid and f['frame'] == 2)]
        report['complete_frames'] -= 1; report['complete_hardware_write_events'] -= 9
        for row in report['processes']:
            if row['pid'] == pid:
                row['frame_count'] -= 1; row['write_count'] -= 9
    rejection('deduplicated-identical-request', delete_frame, 'all original required entries')
    def too_few_wires(path, opts, report, events):
        item = opts['expected_native_processes'][0]
        item['wire_sha256_counts'][next(iter(item['wire_sha256_counts']))] += 1
    rejection('missing-original-wire-occurrence', too_few_wires, 'every original complete wire occurrence')
    def wrong_source(path, opts, report, events):
        p = path / 'producer.py'; p.write_bytes(p.read_bytes() + b'\n')
    rejection('changed-observer-source', wrong_source, 'whole independently supplied observer source')
    summary = dict(status='PASS_INDEPENDENT_TWO_IMAGE_AND_SEMANTIC_CONTROLS',
        original_machine_control_cases=20, two_distinct_native_images=2, complete_frames=4,
        complete_hardware_write_events=36, negative_cases=len(result), negatives=result,
        independent_original_process_receipts=True, complete_consumer=positive,
        production_hia_executed=False, original35_qualification=False)
    write(ROOT / 'consumer-controls-report.json', summary)
    print(json.dumps({k: v for k, v in summary.items() if k not in ('negatives', 'complete_consumer')}), flush=True)


if __name__ == '__main__':
    main()
