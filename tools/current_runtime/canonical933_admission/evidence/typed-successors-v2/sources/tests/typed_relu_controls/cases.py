"""Ten literal original requests; expected bytes come only from real Torch."""
import hashlib
import json
from pathlib import Path

OPERATIONS = ((11, 'sqrt'), (12, 'exp'), (13, 'log'), (14, 'sigmoid'), (15, 'tanh'))
ORIGINAL_UNARY_SLOTS = (0, 1, 2, 3, 4, 7, 11, 12, 13, 14, 15, (1 << 64) - 1)
CASES = [
    dict(name='typed-relu-case%d-unary%d-%s-successor' % (index, operation, name),
         source_case_index=index, native_dtype=dtype, operation=operation, torch_operation=name,
         input=dict(dtype=dtype, offset=0, shape=[2], storage_count=2, strides=None, words=[one, 32768]))
    for index, dtype, one in ((774, 5, 15360), (775, 6, 16256))
    for operation, name in OPERATIONS
]
CASE_SHA256 = hashlib.sha256(json.dumps(CASES, sort_keys=True, separators=(',', ':')).encode()).hexdigest()
LOCATOR = 'build/canonical933-typed-unary-reference.json'
PACKAGE_FILES = ('__init__.py', 'cases.py', 'reference.py', 'reader.py', 'native.py', 'run.py', 'source-contract.json')
PER_SUCCESSOR_CENSUS = dict(frames=10, owner_reads=5, mapping_reads=0)

def producer_files(root, interpreter):
    names = (
        'tests/typed_relu_controls/__init__.py', 'tests/typed_relu_controls/cases.py',
        'tests/typed_relu_controls/reference.py', 'tests/typed_relu/__init__.py',
        'tests/typed_relu/cases.py', 'tests/typed_relu/reference.py',
        'tests/wide_neg/__init__.py', 'tests/wide_neg/cases.py',
        'tests/half_neg/__init__.py', 'tests/half_neg/cases.py',
        'tests/numeric_predicates/__init__.py', 'tests/numeric_predicates/cases.py',
        'tests/numeric_predicates/reference.py', 'tests/pytorch_oracle.py',
        'compatibility/pytorch-oracle-lock.json', 'compatibility/upstream-lock.json',
        'build/pytorch-install.json', 'build/pytorch-reference-support-install.json',
        'tests/pinned_reference_custody.py', 'compatibility/pytorch-reference-requirements.txt')
    return [Path(root) / name for name in names] + [Path(interpreter).resolve(strict=True)]
