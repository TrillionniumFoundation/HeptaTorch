"""Optional reviewer replay of already completed components.

This script is supplied for root review. Its presence does not assert that
the final combined snapshot has already been independently replayed.
"""
from pathlib import Path
import argparse
import hashlib
import json
import sys

def need(ok, message):
    if not ok:
        raise ValueError(message)

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    root = Path(__file__).resolve().parent
    need(not args.output.exists(), 'reviewer output must be a fresh directory')
    args.output.mkdir(parents=True)
    sys.path.insert(0, str(root / 'source'))
    import allocator_conditions as A
    import allocator_loop_derivation as L
    import allocator_integer_induction as I
    bodies = {p.name.removesuffix('-current.hepta'): p.read_bytes()
              for p in (root / 'inputs').glob('*-current.hepta')}
    previous = {p.name.removesuffix('-previous.hepta'): p.read_bytes()
                for p in (root / 'inputs').glob('*-previous.hepta')}
    inverse = A.source_inverse(bodies, previous)
    tasks = [
        ('core.json', 'actual/development-v1/core.json', lambda: L.payload(A.run_core(bodies))),
        ('integers.json', 'actual/development-v3/integers.json', lambda: I.prove(A)),
        ('caller-lookup.json', 'actual/development-v4/caller-lookup.json', lambda: L.payload({
            'lookup': A.run_slot_lookup(bodies), 'caller': A.run_alloc_callsite(bodies),
            'capacity_full_u64': A.run_capacity(bodies)}))]
    rows = []
    for name, reference, operation in tasks:
        raw = (json.dumps(operation(), sort_keys=True, indent=2) + '\n').encode()
        (args.output / name).write_bytes(raw)
        original = (root / reference).read_bytes()
        need(raw == original, 'complete component replay equality: ' + name)
        rows.append({'path': name, 'bytes': len(raw), 'sha256': hashlib.sha256(raw).hexdigest(),
                     'reference': reference, 'whole_byte_equal': True})
    report = {'status': 'PASS_COMPLETE_EXISTING_COMPONENT_REPLAY_ONLY', 'components': rows,
              'whole_source_inverse': inverse, 'full_source33_admission': 'HOLD',
              'whole_owner_kind_induction': 'HOLD', 'native_executed': False,
              'earlier_bounded_capacity_diagnostic_replaced': False}
    (args.output / 'report.json').write_text(json.dumps(report, sort_keys=True, indent=2) + '\n')
    print(json.dumps({'status': report['status'], 'component_count': len(rows),
                      'full_source33_admission': 'HOLD'}))

if __name__ == '__main__':
    main()
