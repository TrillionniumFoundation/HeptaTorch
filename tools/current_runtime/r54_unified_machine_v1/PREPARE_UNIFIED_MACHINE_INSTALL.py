"""Prepare an exact create-only installer for genuinely bound unified machine inputs.

The original seven I/O helpers, closed twelve-file population and installer
15 CPU / 30 alarm / 35 outer / 256 MiB remain unchanged. No execution occurs.
"""
import argparse, ast, base64, hashlib, json, runpy, zlib
from pathlib import Path

W = Path(__file__).resolve().parent
O = W / 'original'
G = runpy.run_path(str(W / 'PREPARE_UNIFIED_MACHINE.py'))
CONTROL = G['CONTROL']
pin, enc = G['pin'], G['enc']


def git(raw):
    return hashlib.sha1(b'blob ' + str(len(raw)).encode() + b'\0' + raw).hexdigest()


def prepare(path):
    P = Path(path)
    F = G['helper']()
    prepared = F.parse((P / 'PREPARATION.json').read_bytes())
    names = sorted(list(prepared['outputs']) + ['PREPARATION.json'])
    assert len(names) == 12
    files = {n: (P / n).read_bytes() for n in names}
    request = F.parse(files['REQUEST.ready.json'])
    assert prepared['current_target_edits'] == 24 and prepared['cumulative_original_machine_edits'] == 102
    rows = [dict(name=n, path=CONTROL + '/' + n, **pin(b), git_blob=git(b), whole_utf8=b.decode())
            for n, b in files.items()]
    bundle = enc(dict(schema='r54.unified-page-stack.machine-readback.installation-bundle.v1',
                      file_count=len(rows), total_bytes=sum(map(len, files.values())),
                      machine_executed=False, files=rows))
    packed = zlib.compress(bundle, 9)
    transport = enc(dict(schema='r54.unified-page-stack.machine-installation.exact-zlib-transport.v1',
                         compressed=pin(packed), decoded=pin(bundle),
                         base64=base64.b64encode(packed).decode()))
    assert len(transport) < 1048576 and zlib.decompress(packed) == bundle
    fixed = dict(root=CONTROL, bundle=pin(bundle),
                 files={n: dict(**pin(b), git_blob=git(b)) for n, b in files.items()},
                 native=request['native'], source_index=request['source_index'], limits=request['limits'],
                 machine_request=pin(files['REQUEST.ready.json']), machine_launch=pin(files['LAUNCH.ready.json']),
                 python_count=2, transport=pin(transport), compressed=pin(packed))
    before = (O / 'INSTALL.py').read_bytes()
    assert pin(before) == dict(bytes=12940, sha256='007e2e4be11b17e4270fc06034f9d53486a9b3f17b3ac6c88076eccb3316c110')
    current, edits = before, []

    def change(a, b, label):
        nonlocal current
        a = a.encode() if isinstance(a, str) else a
        b = b.encode() if isinstance(b, str) else b
        current, e = F.replacement(current, a, b, label)
        edits.append(e)

    change('Install12 complete frozen page-stack machine controls',
           'Install12 complete frozen unified-page-stack machine controls',
           'new actual unified110 original65 controller scope')
    lines = [s for s in current.splitlines(keepends=True) if s.startswith(b'FIXED=')]
    assert len(lines) == 1
    change(lines[0], ('FIXED=json.loads(' + repr(json.dumps(fixed, separators=(',', ':'))) + ')\n').encode(),
           'entire exact12 controls and genuine unified65 receipt/native identities')
    change('r54.page-stack.machine-installation.exact-zlib-transport.v1',
           'r54.unified-page-stack.machine-installation.exact-zlib-transport.v1', 'current complete transport schema')
    change('r54.page-stack.machine-readback.installation-bundle.v1',
           'r54.unified-page-stack.machine-readback.installation-bundle.v1', 'current complete bundle schema')
    change('len(adaptation["replacements"])==78,"entire original78 machine adaptation chain"',
           'len(adaptation["replacements"])==102,"entire original102 machine adaptation chain"',
           'retain78 original plus24 exact current machine edits')
    change('("WHOLE_TARGET_INVERSE.json","CURRENT_MACHINE_READBACK.py",17)',
           '("WHOLE_TARGET_INVERSE.json","CURRENT_MACHINE_READBACK.py",24)',
           'entire24 new target edits and all inherited checks')
    change('r54.page-stack.machine-control-materialization.v1',
           'r54.unified-page-stack.machine-control-materialization.v1', 'current actual installation report scope')
    assert len(edits) == 7
    ast.parse(current)
    compile(current, 'INSTALL.py', 'exec', dont_inherit=True, optimize=0)
    inverse = F.source_inverse(before, current, edits,
                               'r54.unified-page-stack.machine-installer.direct-whole-inverse.v1')
    previous = F.parse((O / 'ORIGINAL_INSTALLER_WHOLE_INVERSE.json').read_bytes())
    original = previous['before']['whole_utf8'].encode()
    assert previous['after']['whole_utf8'].encode() == before and len(previous['edits']) == 18
    cumulative = F.source_inverse(original, current, previous['edits'] + edits,
                                  'r54.unified-page-stack.machine-installer.original-whole-inverse.v1')
    old_functions = {x.name: ast.get_source_segment(before.decode(), x)
                     for x in ast.parse(before).body if isinstance(x, ast.FunctionDef)}
    new_functions = {x.name: ast.get_source_segment(current.decode(), x)
                     for x in ast.parse(current).body if isinstance(x, ast.FunctionDef)}
    assert old_functions == new_functions and len(old_functions) == 7
    launch_before = (O / 'INSTALL_LAUNCH.json').read_bytes()
    launch = F.parse(launch_before)
    assert launch['args'][:4] == ['-I', '-S', '-B', '-c'] and launch['timeout_seconds'] == 35
    assert launch['memory_max_bytes'] == 268435456 and launch['nice'] == 19 and 'cpu_quota_percent' not in launch
    launch['args'][-1] = current.decode()
    launch['stdin'] = transport.decode()
    launch['idempotency_key'] = 'r54-unified-page-stack-machine-controls-install-v1'
    launch_raw = enc(launch)
    launch_inverse = F.metadata_inverse(launch_before, launch_raw,
                                        'r54.unified-page-stack.machine-installer-launch.whole-inverse.v1')
    outputs = {'INSTALL.py': current, 'BUNDLE.json': bundle, 'TRANSPORT.json': transport,
               'INSTALL_LAUNCH.json': launch_raw, 'INSTALLER_WHOLE_INVERSE.json': enc(inverse),
               'ORIGINAL_INSTALLER_WHOLE_INVERSE.json': enc(cumulative),
               'INSTALL_LAUNCH_WHOLE_INVERSE.json': enc(launch_inverse)}
    for n, b in outputs.items():
        with (P / n).open('xb') as f:
            f.write(b)
        assert (P / n).read_bytes() == b
    report = dict(schema='r54.unified-page-stack.machine-installation.prepared.v1',
                  status='PREPARED_NOT_INSTALLED', file_count=12,
                  file_total_bytes=sum(map(len, files.values())), python_AST_and_compile=2,
                  installer_direct_edits=7, installer_cumulative_edits=25,
                  original_helper_functions_unchanged=sorted(old_functions),
                  machine_cumulative_edits=102, machine_current_edits=24,
                  whole_original_computational_blocks=4,
                  resources=dict(install=dict(cpu=15, alarm=30, outer=35, memory=268435456, nice=19),
                                 machine=dict(cpu=600, outer=600, memory=4294967296, nice=19)),
                  output={n: pin(b) for n, b in outputs.items()},
                  H_execution=None, machine_execution=None, numerical_qualification=None,
                  SOURCE_qualification=None, original32_qualification=None, full3043_qualification=None)
    with (P / 'INSTALL_PREPARATION.json').open('xb') as f:
        f.write(enc(report))
    return report


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--prepared', required=True)
    print(json.dumps(prepare(parser.parse_args().prepared), sort_keys=True))
