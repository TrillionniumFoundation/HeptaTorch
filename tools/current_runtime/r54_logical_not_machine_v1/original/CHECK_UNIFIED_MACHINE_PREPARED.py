"""Check complete machine preparation; never execute H or machine-code decoding.

The production installer is evaluated only before its first directory write.
The actual65 metadata prefix is evaluated on genuine complete raw receipts;
dependency-repinned negative fixtures carry no qualification.
"""
import argparse, ast, base64, copy, hashlib, json, subprocess, sys, zlib
from pathlib import Path


def enc(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + '\n').encode()


def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def git(raw):
    return hashlib.sha1(b'blob ' + str(len(raw)).encode() + b'\0' + raw).hexdigest()


def replay(value):
    old = value['before']['whole_utf8'].encode()
    new = value['after']['whole_utf8'].encode()
    current = old
    assert pin(old) == {k: value['before'][k] for k in ('bytes', 'sha256')}
    assert pin(new) == {k: value['after'][k] for k in ('bytes', 'sha256')}
    for e in value['edits']:
        a, b, at = e['before_utf8'].encode(), e['after_utf8'].encode(), e['offset']
        assert pin(current) == e['input'] and current[at:at + len(a)] == a
        current = current[:at] + b + current[at + len(a):]
        assert pin(current) == e['output']
    assert current == new
    for e in reversed(value['edits']):
        a, b, at = e['before_utf8'].encode(), e['after_utf8'].encode(), e['offset']
        assert pin(current) == e['output'] and current[at:at + len(b)] == b
        current = current[:at] + a + current[at + len(b):]
        assert pin(current) == e['input']
    assert current == old
    return dict(before=pin(old), after=pin(new), edits=len(value['edits']),
                whole_forward=True, whole_reverse=True)


def check(path):
    P = Path(path)
    source = (P / 'INSTALL.py').read_bytes()
    marker = b'root=ordinary(FIXED["root"]);need(not os.path.lexists(root)'
    assert source.count(marker) == 1
    prefix = source[:source.index(marker)]
    suffix = (b'\nsignal.alarm(0)\nprint(json.dumps({"verified_files":len(files),'
              b'"complete_AST":len(syntax),"machine_edits":len(adaptation["replacements"]),'
              b'"H_executed":False,"installed":False},sort_keys=True))\n')
    tree = ast.parse(source)
    fnode = next(x for x in tree.body if isinstance(x, ast.Assign)
                 and any(isinstance(t, ast.Name) and t.id == 'FIXED' for t in x.targets))
    fixed = json.loads(ast.literal_eval(fnode.value.args[0]))
    fixed_line = source.splitlines(keepends=True)[fnode.lineno - 1]
    assert fixed['root'].endswith('/r54-unified-page-stack-machine-readback-controls-v1')
    assert not Path(fixed['root']).exists()
    original_bundle = json.loads((P / 'BUNDLE.json').read_bytes())
    original_transport = (P / 'TRANSPORT.json').read_bytes()
    results = []

    def run(name, code, payload, accept, reason):
        proc = subprocess.run([sys.executable, '-I', '-S', '-B', '-c', (code + suffix).decode()],
                              input=payload, stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=35)
        assert (proc.returncode == 0) is accept, (name, proc.returncode, proc.stderr.decode())
        if reason is not None:
            assert reason.encode() in proc.stderr, (name, proc.stderr)
        results.append(dict(name=name, exit_code=proc.returncode, expected_accept=accept,
                            stdout=proc.stdout.decode(), stderr=proc.stderr.decode(),
                            complete_code=pin(code + suffix), complete_input=pin(payload)))

    run('entire_exact12_and102_machine_adaptations', prefix, original_transport, True, None)

    def mutant(name, edit, reason, trailing=b''):
        q = copy.deepcopy(original_bundle)
        edit(q)
        files = {r['name']: r['whole_utf8'].encode() for r in q['files']}
        for r in q['files']:
            b = files[r['name']]
            r.update(pin(b))
            r['git_blob'] = git(b)
        q['total_bytes'] = sum(map(len, files.values()))
        raw = enc(q)
        packed = zlib.compress(raw, 9) + trailing
        transport = enc(dict(schema='r54.unified-page-stack.machine-installation.exact-zlib-transport.v1',
                             compressed=pin(packed), decoded=pin(raw),
                             base64=base64.b64encode(packed).decode()))
        f = copy.deepcopy(fixed)
        f.update(bundle=pin(raw), compressed=pin(packed), transport=pin(transport),
                 files={n: dict(**pin(b), git_blob=git(b)) for n, b in files.items()})
        for key, n in [('machine_request', 'REQUEST.ready.json'), ('machine_launch', 'LAUNCH.ready.json')]:
            if n in files:
                f[key] = pin(files[n])
        line = ('FIXED=json.loads(' + repr(json.dumps(f, separators=(',', ':'))) + ')\n').encode()
        run(name, prefix.replace(fixed_line, line, 1), transport, False, reason)

    def update(q, name, fn):
        row = next(r for r in q['files'] if r['name'] == name)
        value = json.loads(row['whole_utf8'])
        fn(value)
        row['whole_utf8'] = enc(value).decode()

    def request_and_launch(q, fn):
        update(q, 'REQUEST.ready.json', fn)
        raw = next(r['whole_utf8'] for r in q['files'] if r['name'] == 'REQUEST.ready.json')
        update(q, 'LAUNCH.ready.json', lambda value: value.update(stdin=raw))

    mutant('missing_whole_member', lambda q: q['files'].pop(), 'all12 exact unexecuted controls')
    mutant('duplicate_member', lambda q: q['files'].__setitem__(1, copy.deepcopy(q['files'][0])), 'exact unique file')
    mutant('old_native_path_cannot_inherit_new_execution',
           lambda q: request_and_launch(q, lambda v: v['native'].update(
               path=v['native']['path'].replace('/r54-unified-page-stack-', '/r54-page-stack-'))),
           'all14 original bounds and genuine source/native endpoint')
    mutant('old_numeric_source_index_rejected',
           lambda q: request_and_launch(q, lambda v: v['source_index'].update(
               sha256='7fc1f38b964238bdfdf67ee0037d7f1a57afa6825303fc7050dbbf1259924c9f')),
           'all14 original bounds and genuine source/native endpoint')
    mutant('unbound_request_rejected', lambda q: request_and_launch(q, lambda v: v.update(ready=False)),
           'all14 original bounds and genuine source/native endpoint')
    mutant('original600second_budget_not_reduced',
           lambda q: update(q, 'LAUNCH.ready.json', lambda v: v.update(timeout_seconds=599)),
           'unchanged600s4GiB machine launch')
    mutant('quota_not_added', lambda q: update(q, 'LAUNCH.ready.json', lambda v: v.update(cpu_quota_percent=100)),
           'unchanged600s4GiB machine launch')
    mutant('trailing_zlib_rejected', lambda q: None, 'one bounded complete zlib stream', b'trailing')
    mutant('whole_inverse_offset_changed',
           lambda q: update(q, 'WHOLE_TARGET_INVERSE.json',
                            lambda v: v['edits'][0].update(offset=v['edits'][0]['offset'] + 1)),
           'complete inverse forward input')
    inverses = {n: replay(json.loads((P / n).read_bytes())) for n in (
        'WHOLE_TARGET_INVERSE.json', 'REQUEST_WHOLE_INVERSE.json', 'LAUNCH_WHOLE_INVERSE.json',
        'INSTALLER_WHOLE_INVERSE.json', 'ORIGINAL_INSTALLER_WHOLE_INVERSE.json',
        'INSTALL_LAUNCH_WHOLE_INVERSE.json')}
    assert not Path(fixed['root']).exists()
    report = dict(schema='r54.unified-page-stack.machine-preparation.local-complete-checks.v1',
                  status='PASS_LOCAL_PREPARATION_ONLY', complete_positive=1, bounded_rejections=9,
                  installer_prefix=pin(prefix), installer_first_write_not_executed=True,
                  tests=results, whole_inverses=inverses,
                  actual65_metadata_fact=json.loads((P / 'PREPARATION.json').read_bytes())['actual65_metadata_fact'],
                  four_original_machine_blocks_unchanged=True,
                  H_execution=None, full_machine_readback=None, native_execution=None,
                  SOURCE_qualification=None, original32_qualification=None, full3043_qualification=None)
    with (P / 'LOCAL_CHECKS.json').open('xb') as f:
        f.write(enc(report))
    return report


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('--prepared', required=True)
    result = check(p.parse_args().prepared)
    print(json.dumps(dict(status=result['status'], positive=result['complete_positive'],
                         negative=result['bounded_rejections'], report=pin(enc(result))), sort_keys=True))
