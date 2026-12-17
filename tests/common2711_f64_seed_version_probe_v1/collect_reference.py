#!/usr/bin/env python3
"""Unchanged whole original isolated actual-reference process supervisor."""
import hashlib
from pathlib import Path
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
ORIGINAL = ROOT / 'tests/unified_retained_unary_coexistence_v1/collect_reference.py'
raw = ORIGINAL.read_bytes()
if hashlib.sha256(raw).hexdigest() != '65b7936231464bc1027aeebba36e51db9421fc69c2bade53a21a8aaf3380435e':
    raise ValueError('complete original actual reference supervisor')
scope = dict(__name__='f64_seed_boundary_process_supervisor', __file__=str(Path(__file__).resolve()))
exec(compile(raw, str(ORIGINAL), 'exec'), scope)
main = scope['main']
if __name__ == '__main__':
    main()
