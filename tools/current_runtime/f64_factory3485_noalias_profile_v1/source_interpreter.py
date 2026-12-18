"""Select the actual fixed source interpreter from both complete cold plans.

This helper selects a source-reader executable only. The unchanged complete
cold reader must subsequently validate both entire plans and both builds.
"""
import hashlib
from pathlib import Path

PYTHON_BYTES = 13363368
PYTHON_SHA256 = 'ffa91f4fb142089dcfe1b2b874ce8641ef1a6f55c2505b8a81ca687ed7b8e796'

def need(value, message):
    if not value:
        raise ValueError('entry3485 source interpreter: ' + message)

def select(inputs, first, second, *, source, cold_profile, parse):
    """Return the original argv0 after binding every whole plan and ELF record."""
    need(type(source) is dict and set(source) == {'bytes', 'sha256'}
         and type(source['bytes']) is int and source['bytes'] > 0,
         'explicit complete source identity')
    need(type(cold_profile) is str and bool(cold_profile) and callable(parse),
         'fixed cold profile and strict original JSON parser')
    directories = (Path(first), Path(second))
    need(directories[0] != directories[1], 'distinct original cold directories')
    plans, executables, records = [], [], []
    for directory in directories:
        need(directory.is_absolute() and directory.resolve(strict=True) == directory,
             'canonical original cold directory')
        path = directory / 'provenance/plan.json'
        raw = inputs.bind(path)
        plan = parse(raw)
        need(plan['profile'] == cold_profile and plan['source'] == source,
             'the actual fixed source and cold profile')
        argv0, record = plan['python_argv0'], plan['python_executable']
        need(type(argv0) is str and type(record) is dict,
             'explicit original interpreter path and entire record')
        executable = Path(argv0)
        need(executable.is_absolute() and executable.resolve(strict=True) == executable
             and record['path'] == argv0,
             'same original canonical executable spelling and physical path')
        need(type(record['bytes']) is int and record['bytes'] == PYTHON_BYTES
             and record['sha256'] == PYTHON_SHA256,
             'the entire fixed Python 3.12.16 ELF')
        need(type(record.get('mode')) is int and record['mode'] & 0o111
             and type(record.get('physical_identity')) is dict,
             'original executable mode and complete physical identity')
        data = inputs.record(executable, record)
        need(len(data) == PYTHON_BYTES and hashlib.sha256(data).hexdigest() == PYTHON_SHA256,
             'all actual fixed interpreter bytes')
        plans.append(dict(path=str(path), bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest()))
        executables.append(argv0)
        records.append(record)
    need(executables[0] == executables[1] and records[0] == records[1],
         'both source runs used the same actual interpreter and original file identity')
    inputs.recheck()
    return executables[0], dict(schema='heptatorch.entry3485.original-source-interpreter.v1',
        original_argv0=executables[0], original_executable=records[0],
        complete_plan_records=plans, whole_inputs_unchanged=True,
        caller_interpreter_used_as_source_identity=False,
        cold_builds_admitted=False, native_executed=False, Torch_executed=False,
        original35_numerically_qualified=False)
