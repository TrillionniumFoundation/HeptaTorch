#!/usr/bin/env python3
"""Explicit synthetic controls for source weaving; no HIA execution."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path


def main():
    p = argparse.ArgumentParser(allow_abbrev=False)
    p.add_argument('--producer', type=Path, required=True)
    p.add_argument('--output', type=Path, required=True)
    a = p.parse_args()
    raw = a.producer.read_bytes()
    assert len(raw) == 20757 and hashlib.sha256(raw).hexdigest() == '40e7b532da0be47b7bf9cb9c6f675b6e7e82c3cde37a69a389e02341701539b3'
    spec = importlib.util.spec_from_file_location('fixed_source_weaver', a.producer)
    m = importlib.util.module_from_spec(spec)
    exec(compile(raw, str(a.producer), 'exec'), m.__dict__)
    rows = []

    def fn(name, value):
        return ('fn ' + name + '() -> (u64) effects(read) entry(start)\n'
                'block start()\n  v:u64 = const() {"value":' + str(value) + '}\n'
                '  ret(v)\nend\n').encode()

    def rejected(name, action):
        try:
            action()
        except (AssertionError, ValueError, KeyError) as exc:
            rows.append(dict(name=name, rejected=True, error=str(exc)))
        else:
            raise AssertionError('mutation accepted: ' + name)

    a0, a1, b0, b1 = fn('a', 0), fn('a', 1), fn('b', 0), fn('b', 1)
    x, y, z = fn('left', 1), fn('right', 2), fn('tail', 3)
    # Literal bytes stand for uninterpreted top-level material. They are not
    # submitted to the HIA parser and confer no native/source-language validity.
    base = b'PREFIX\n' + a0 + b'GAP-A\nGAP-B\n' + b0 + b'SUFFIX\n'
    left = b'PREFIX\n' + x + a1 + b'GAP-A\nGAP-B\n' + b0 + b'SUFFIX\n' + z
    right = b'PREFIX\n' + a0 + b'GAP-A\n' + y + b'GAP-B\n' + b1 + b'SUFFIX\n'
    joined, proof = m.join_sources(left, right, base)
    assert proof['left_inverse']['complete_byte_inverse'] is True
    assert proof['right_inverse']['complete_byte_inverse'] is True
    assert m.rewrite_whole(joined, {'right'}, {'b': b0}) == left
    assert m.rewrite_whole(joined, {'left', 'tail'}, {'a': a0}) == right
    rows.append(dict(name='different-top-level-offsets-two-ordered-parents', passed=True))
    joined2, _ = m.join_sources(right, left, base)
    m.complete_inverse(joined2, left, 'independent reversed parent order')
    m.complete_inverse(joined2, right, 'independent reversed parent order')
    rows.append(dict(name='reversed-parent-order-retains-both-complete-inverses', passed=True))
    rejected('same-common-function-changed-by-both', lambda: m.join_sources(left, right.replace(a0, a1), base))
    rejected('added-name-collision-different-body', lambda: m.join_sources(left, right + fn('left', 9), base))
    rejected('added-name-collision-identical-body', lambda: m.join_sources(left, right + x, base))
    rejected('missing-common-function', lambda: m.join_sources(left, right.replace(b1, b''), base))
    rejected('shared-function-order-reversal', lambda: m.join_sources(left, b1 + a0, base))
    rejected('one-top-level-byte-mutated', lambda: m.join_sources(left, right.replace(b'GAP-A', b'GAP-X'), base))
    rejected('duplicate-function', lambda: m.join_sources(left + x, right, base))
    rejected('deleted-complete-output-body', lambda: m.complete_inverse(joined.replace(a1, b''), left, 'deletion'))
    rejected('same-population-wrong-order', lambda: m.complete_inverse(joined.replace(a1, b'') + a1, left, 'order'))
    rejected('extra-top-level-byte', lambda: m.complete_inverse(joined + b' ', left, 'top-level'))
    one = b'fn one(a:u64) -> (u64) effects(read) entry(start)\nblock start(a:u64)\n  ret(a)\nend\n'
    bad_call = b'fn caller() -> (u64) effects(read) entry(start)\nblock start()\n  v:u64 = call() {"function":"one"}\n  ret(v)\nend\n'
    rejected('complete-call-arity-mismatch', lambda: m.calls_and_arity(m.functions(one + bad_call)))
    cycle = b'fn cycle() -> (u64) effects(read) entry(start)\nblock start()\n  v:u64 = call() {"function":"cycle"}\n  ret(v)\nend\n'
    rejected('recursive-call-graph', lambda: m.calls_and_arity(m.functions(cycle)))
    assert a.producer.read_bytes() == raw
    report = dict(status='PASS_SOURCE_WEAVE_SYNTHETIC_CONTROLS_ONLY', positive=2, rejected=12,
                  producer=dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest()),
                  controls=rows, native_executed=False, Torch_executed=False,
                  actual3470_source_qualification_added=False)
    a.output.mkdir(parents=True, exist_ok=False)
    (a.output / 'report.json').write_text(json.dumps(report, sort_keys=True, indent=2) + '\n')
    print(json.dumps({k: report[k] for k in ('status', 'positive', 'rejected')}))


if __name__ == '__main__':
    main()
