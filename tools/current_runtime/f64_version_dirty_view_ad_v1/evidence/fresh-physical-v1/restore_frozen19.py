"""Restore exact prior C regression source bytes; do not execute a test."""
from pathlib import Path
import hashlib, json

R = Path(__file__).resolve().parent
W = R.parent / 'HeptaTorch-root-recovery-v1'
I = W / 'scan-view-integration-v1'
INDEX = I / 'f64-strided-ad-v1/regressions260-archive-v1/index.json'
FROZEN = W / 'f64-derived-view-ad-v1/frozen-inputs.json'
OUT = R / 'frozen-test-repository'

def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())

def main():
    index_raw = INDEX.read_bytes()
    frozen_raw = FROZEN.read_bytes()
    wanted = {}
    for row in json.loads(index_raw)['members']:
        prefix = 'artifact-0/executed-sources/'
        if row['path'].startswith(prefix):
            wanted[row['path'][len(prefix):]] = {k: row[k] for k in ('bytes', 'sha256')}
    for row in json.loads(frozen_raw)['files']:
        name = row['relative']
        identity = {k: row[k] for k in ('bytes', 'sha256')}
        assert name not in wanted or wanted[name] == identity
        wanted[name] = identity
    assert len(wanted) == 19
    roots = [W / 'f64-derived-view-ad-v1/frozen-test-repository',
             W / 'repository', I / 'integrated-regressions-v1/executed-sources']
    found, missing = {}, []
    for name, identity in wanted.items():
        for root in roots:
            source = root / name
            if source.is_file():
                raw = source.read_bytes()
                if pin(raw) == identity:
                    found[name] = (source, raw)
                    break
        else:
            missing.append(dict(relative=name, **identity))
    assert not missing, missing
    OUT.mkdir(parents=True, exist_ok=False)
    rows = []
    for name in sorted(found):
        source, raw = found[name]
        target = OUT / name
        target.parent.mkdir(parents=True, exist_ok=True)
        with target.open('xb') as stream:
            stream.write(raw)
        target.chmod(0o644)
        assert target.read_bytes() == raw and source.read_bytes() == raw
        rows.append(dict(relative=name, source=str(source), restored=str(target),
                         mode=0o644, **pin(raw)))
    report = dict(schema='heptatorch.frozen-C-regression-sources.recovery.v1',
                  status='PASS_EXACT_PRIOR_19_SOURCES', sources=rows,
                  original_index=dict(path=str(INDEX), **pin(index_raw)),
                  original_frozen_inputs=dict(path=str(FROZEN), **pin(frozen_raw)),
                  restored_count=len(rows), missing=[], native_executed=False,
                  assertions_modified=False, old_physical_qualification_transferred=False)
    target = R / 'frozen19-source-recovery.json'
    with target.open('x') as stream:
        json.dump(report, stream, sort_keys=True, indent=2)
        stream.write('\n')
    print(json.dumps(dict(status=report['status'], restored_count=len(rows),
                          report=pin(target.read_bytes())), sort_keys=True))

if __name__ == '__main__':
    main()
