"""Exercise the private FE guard's unsigned boundaries and rejected domains."""
import hashlib
import importlib.util
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location('_fe_domain_arithmetic_review', HERE / 'fe_domain.py')
domain = importlib.util.module_from_spec(spec)
spec.loader.exec_module(domain)
partition = domain.load('_fe_partition_review', domain.PARTITION, 'fe_partition.py')
g = domain.owner_geometry_guard(partition)
records = []
for operation in ('int.div.checked', 'int.rem.checked'):
    body = ('fn check(a:u64,b:u64) -> (u64) effects(read,write,trap) entry(start)\n'
            'block start(a:u64,b:u64)\n  result:u64 = ' + operation + '(a,b)\n  ret(result)\nend\n').encode()
    for a, b in ((0, 1), (1, 2), (7, 2), (8, 4), (1 << 63, 2),
                 ((1 << 64) - 1, 1), ((1 << 64) - 1, (1 << 63) + 1),
                 ((1 << 64) - 1, (1 << 64) - 1)):
        vm = g.GuardVM({'check': body}, inline={'check'})
        result = vm.run('check', (a, b))
        quotient = result if operation == 'int.div.checked' else a // b
        remainder = result if operation == 'int.rem.checked' else a - quotient * b
        assert quotient * b + remainder == a and 0 <= remainder < b
        assert type(result) is int and 0 <= result <= g.U64_MAX
        records.append(dict(operation=operation, arguments=[a, b], returned=result,
                            Euclidean_identity=True, evidence=vm.evidence()))
    for label, arguments in (
        ('zero-denominator', (1, 0)), ('negative', (-1, 1)),
        ('above-u64', (1 << 64, 1)), ('boolean-is-not-u64', (True, 1)),
        ('opaque-dividend', (g.Symbol('original'), 1)),
        ('opaque-divisor', (1, g.Symbol('original')))):
        try:
            g.GuardVM({'check': body}, inline={'check'}).run('check', arguments)
        except ValueError as error:
            assert str(error) == 'bounded source guard: defined checked unsigned division or remainder'
            records.append(dict(operation=operation, rejected=label, reason=str(error)))
        else:
            raise AssertionError(label)
assert len(records) == 28
output = Path(sys.argv[1])
with output.open('x') as stream:
    json.dump(dict(status='PASS_PRIVATE_GUARD_UNSIGNED_BOUNDARIES', cases=records,
        original_guard_sha256=hashlib.sha256((HERE / 'bounded_guard.py').read_bytes()).hexdigest(),
        extension=g.private_extension, tensor_or_native_execution=False), stream, sort_keys=True, indent=2)
    stream.write('\n')
print(json.dumps(dict(status='PASS_PRIVATE_GUARD_UNSIGNED_BOUNDARIES', positive=16,
                      rejected=12, output=str(output)), sort_keys=True))
