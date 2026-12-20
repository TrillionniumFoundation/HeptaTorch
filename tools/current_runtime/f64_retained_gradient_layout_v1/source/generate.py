"""One complete-body inverse: retained nonleaf gradients use the existing retain helper."""
import argparse, hashlib, json, re
from pathlib import Path

BASIS = 'fe23dd90085c92bdc170290c978b6c5b6a85de5eef4e3719843a3668d0507141'
NAME = 'f64clonejoin_previous_backward'
OLD = '  v56:u64 = call(retained_accumulate_s,retained_accumulate_node,retained_accumulate_gradient) {"function":"f64ad_accumulate"}\n'
NEW = '  v56:u64 = call(retained_accumulate_s,retained_accumulate_node,retained_accumulate_gradient) {"function":"f64binaryad_retain"}\n'


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def encoded(value):
    return (json.dumps(value, indent=2, sort_keys=True) + '\n').encode()


def derive(raw):
    assert sha(raw) == BASIS
    start = re.search(rb'^fn ' + NAME.encode() + rb'\(', raw, re.M).start()
    end = raw.index(b'\nend\n', start) + 5
    old = raw[start:end]
    assert old.count(OLD.encode()) == 1 and NEW.encode() not in old
    new = old.replace(OLD.encode(), NEW.encode())
    assert raw.count(old) == 1
    result = raw.replace(old, new)
    assert result.count(new) == 1 and result.replace(new, old) == raw
    return old, new, result


def main():
    p = argparse.ArgumentParser(allow_abbrev=False)
    p.add_argument('--source', type=Path, required=True)
    p.add_argument('--output', type=Path, required=True)
    a = p.parse_args()
    raw = a.source.read_bytes()
    old, new, result = derive(raw)
    a.output.mkdir(parents=True, exist_ok=False)
    for directory, body in [('before', old), ('after', new)]:
        path = a.output / directory / (NAME + '.hepta')
        path.parent.mkdir()
        path.write_bytes(body)
        assert path.read_bytes() == body
    report = dict(schema='heptatorch.f64-retained-gradient-layout.source-change.v1',
        basis_source_sha256=BASIS, result_source_sha256=sha(result),
        changes=[dict(function=NAME,
            before=dict(path='before/' + NAME + '.hepta', bytes=len(old), sha256=sha(old)),
            after=dict(path='after/' + NAME + '.hepta', bytes=len(new), sha256=sha(new)))],
        additions=[], added_functions=0, complete_source_inverse=True,
        exact_call_substitution=dict(old=OLD, new=NEW), native_executed=False,
        source33_qualified=False, original35_qualified=False, default_qualified=False)
    assert a.source.read_bytes() == raw
    (a.output / 'source-change.json').write_bytes(encoded(report))
    print(json.dumps(report, sort_keys=True))


if __name__ == '__main__':
    main()
