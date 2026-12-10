#!/usr/bin/env python3
"""Actual canonical refusal construction on the pinned1083 ELF; not whole qualification."""
import fcntl
import hashlib
import importlib.util
import json
from pathlib import Path
import struct
import sys
import traceback

BASE = Path('/home/qq/heptatorch-work/20261210-96be4b2d')
ROOT = BASE / 'HeptaTorch'
IMAGE = BASE / 'integrated-activation1083/attempt-v1/two-cold/native-1/heptatorch'
ELF = '672d7d3bfafa29f4a470e81a9babef62951c59635219ef1f545376c6470d5289'
OUT = BASE / 'refusal-fixture-v2-work/native-probe-v1'
POOL = Path('/home/qq/heptatorch-work/20261209-4aeb/isolated-original35-1009-v1')


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def load(path, name, expected):
    raw = path.read_bytes()
    assert sha(raw) == expected, (path, 'complete source pin')
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    exec(compile(raw, str(path), 'exec', dont_inherit=True, optimize=0), module.__dict__)
    return module


def dump(path, value):
    with path.open('x') as stream:
        stream.write(json.dumps(value, sort_keys=True, indent=2, allow_nan=False)+'\n')


def main():
    assert sys.version_info[:2] == (3, 12) and sys.flags.isolated and sys.flags.no_site
    assert sys.flags.dont_write_bytecode and not sys.flags.optimize and 'torch' not in sys.modules
    assert Path.cwd() == ROOT and sha(IMAGE.read_bytes()) == ELF
    OUT.mkdir(parents=True, exist_ok=False)
    (OUT / 'executed-probe.py').write_bytes(Path(__file__).read_bytes())
    sources = json.loads((BASE/'refusal-fixture-v2-work/deployment-manifest.json').read_bytes())
    pins = {row['path']:row['sha256'] for row in sources['files']}
    modules = {}
    for op in ('glu', 'prelu'):
        rel = 'tools/current_runtime/'+op+'_f32_qualification_fixture_v2/'
        modules[op] = {name:load(ROOT/(rel+name+'.py'), op+'_fixture_probe_'+name, pins[rel+name+'.py'])
                       for name in ('gate', 'cases', 'project')}
    helper = load(ROOT/'tools/current_runtime/empty_saved_view_lifetime/qualify.py', 'fixture_probe_capture',
                  '9f5996a4020a146b441ecdc4340f3c9b88ffca2bb3abca42f421cfed359496e7')
    strict = load(ROOT/'tools/current_runtime/parameterized_elu_layout_f32/qualify.py', 'fixture_probe_strict',
                  '83758dc6f15982d5004419ef7d60ef0c455b703fc1c05a809dbf3d3771fd3539')
    ctx = helper.helpers()
    assert sha((ROOT/'tests/f64_view/native.py').read_bytes()) == '8c2c49b9c12369e4cddfce12feb7ec9a0525208c9a9421174e0be831572ee0cb'
    assert sha((ROOT/'tests/numeric_predicates/native.py').read_bytes()) == 'c0e9d1ba6f0dac5499f091333611a5bea0fb6f4a25e74faa39f35486fd404d2d'
    native = None
    try:
        with (POOL/'strict-oracle.lock').open('a+b') as lock:
            fcntl.flock(lock, fcntl.LOCK_EX)
            owners = helper.Owners(OUT)
            native = helper.capture_session_class(ctx['wire'])(IMAGE, OUT/'native', owners)
            ctx['count'].initialize(ctx['prod'], ctx['wire'], native, ctx['Memory'], ctx['life'])
            baseline = ctx['life'].counts(native.owner(), ctx['Memory'])
            # Reproduce the predecessor's factory failure before any GLU call.
            raw = bytes(16)
            cfg = struct.pack('<8Q',1,0,2,0,0,0,160,len(raw))
            packet = b'HTORCH03'+struct.pack('<3Q',1,160+len(raw),0)+struct.pack('<8Q',97,3,96,0,0,0,0,0)+cfg+raw
            before = native.owner()['bytes']
            status, records = ctx['wire'].parse(native.exchange(packet))
            assert status == 7 and native.owner()['bytes'] == before
            native.phase = 'all55-corrected-glu-refusals'
            module = modules['glu']
            state = dict(ctx=ctx, strict=strict, project=module['project'])
            specs = module['cases'].rejection_cases()
            reference_path = BASE/'activation1083-qualification/glu-native-v1/native/rejection-reference.json'
            expected = json.loads(reference_path.read_bytes())
            assert len(expected) == len(specs) == 55
            for row, spec in zip(expected, specs):
                old = row['spec']
                if old != spec:
                    assert old['dtype'] == spec['dtype'] == 3
                    assert old['shape'] == [2] and spec['shape'] == []
                    assert old['expected_status'] == spec['expected_status'] == 7
                    row['spec'] = spec
            results = module['gate'].execute_rejections(state, native, expected, specs)
            assert len(results) == 55
            fixture_rows = []
            module = modules['prelu']
            state = dict(ctx=ctx, strict=strict, project=module['project'])
            for spec in module['cases'].rejection_cases():
                if 3 not in (spec['input_dtype'], spec['weight_dtype']):
                    continue
                native.phase = 'prelu-private3-fixture-construction-only'
                handles = []
                for field, shape, raw_field in [('input_dtype','shape','input_hex'), ('weight_dtype','weight_shape','weight_hex')]:
                    value, releases = module['gate'].create_refusal_input(state,native,spec[field],spec[shape],bytes.fromhex(spec[raw_field]))
                    handles.extend(releases)
                    if spec[field] == 3:
                        before = native.owner()['bytes']
                        config = struct.pack('<10Q',0,0,0,0,0,0,0,0,0,0)
                        native.error([(111,value,ctx['wire'].Payload(config),80)],7)
                        assert native.owner()['bytes'] == before
                strict.release(native,*dict.fromkeys(handles))
                module['gate'].audit(state,native,'all private3 dependencies released')
                ctx['life'].assert_results(baseline,ctx['life'].counts(native.owner(),ctx['Memory']),0)
                fixture_rows.append(dict(index=spec['index'],created=True,prelu_operator_executed=False))
            assert len(fixture_rows) == 2
            ctx['life'].assert_results(baseline,ctx['life'].counts(native.owner(),ctx['Memory']),0)
            native.finish()
            report = dict(status='PASS_ACTUAL_PRIVATE3_FIXTURE_AND_ALL55_GLU_REFUSALS_ONLY',
                source_sha256='c17b578ffcb56e2895efc4e54c88226499d9a4ce3c2fdc5a525b8240696ff214',
                native_sha256=ELF, original_factory_status=7, glu_rejections=results,
                prelu_private_input_constructions=fixture_rows,
                old_reference_sha256=sha(reference_path.read_bytes()),
                reference_rerun=False,Torch_executed=False,whole_native_qualification=False,
                actual_frames=native.frames,owner_files=owners.records,
                native_terminal_sha256=sha((OUT/'native/native-terminal.json').read_bytes()),
                old_failed_run_reclassified=False)
            dump(OUT/'report.json',report)
            print(json.dumps({k:report[k] for k in ('status','native_sha256','actual_frames','whole_native_qualification')}),flush=True)
    except BaseException:
        failure = traceback.format_exc()
        if native is not None:
            native.finish()
        dump(OUT/'failure.json',dict(status='FAIL_FIXTURE_PROBE',traceback=failure))
        raise


if __name__ == '__main__':
    main()
