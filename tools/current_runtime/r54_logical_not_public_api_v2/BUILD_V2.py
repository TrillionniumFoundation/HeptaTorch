"""Repair the observed pipe audit failure without changing numerical test cases."""
import ast
import fcntl
import hashlib
import json
import os
from pathlib import Path
import stat

HERE = Path(__file__).resolve().parent
OLD = HERE / 'root-logical-not-api-v1'
NEW = HERE / 'root-logical-not-api-v2'

def need(ok, message):
    if not ok:
        raise ValueError(message)

def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())

def enc(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + '\n').encode()

def put(name, raw):
    target = NEW / name
    target.parent.mkdir(parents=True, exist_ok=True)
    with target.open('xb') as output:
        output.write(raw)
    need(target.read_bytes() == raw, 'whole new file')

def edit(before, changes):
    value = before
    steps = []
    for old, new in changes:
        a, b = old.encode(), new.encode()
        need(value.count(a) == 1, 'unique complete edit preimage')
        offset = value.index(a)
        out = value[:offset] + b + value[offset + len(a):]
        steps.append(dict(offset=offset, before=old, after=new,
                          input=pin(value), output=pin(out)))
        value = out
    inverse = value
    for step in reversed(steps):
        a, b = step['before'].encode(), step['after'].encode()
        offset = step['offset']
        need(inverse[offset:offset + len(b)] == b, 'complete inverse preimage')
        inverse = inverse[:offset] + a + inverse[offset + len(b):]
    need(inverse == before, 'whole original restored')
    return value, dict(before=dict(**pin(before), whole_utf8=before.decode()),
                       after=dict(**pin(value), whole_utf8=value.decode()), steps=steps)

PIPE_HELPER = '''def permitted_session_pipe(fd, mode):
    if not SESSION_SETUP or type(fd) is not int or fd <= 2 or mode not in ('w', 'wb'):
        return False
    try:
        info = os.fstat(fd)
        target = os.readlink('/proc/self/fd/' + str(fd))
        writable = fcntl.fcntl(fd, fcntl.F_GETFL) & os.O_ACCMODE
    except OSError:
        return False
    valid = (stat.S_ISFIFO(info.st_mode) and target.startswith('pipe:[')
             and target.endswith(']') and target[6:-1].isdigit()
             and writable == os.O_WRONLY)
    if valid:
        PIPE_BINDINGS.append(dict(fd=fd, mode=mode, target=target,
                                  device=info.st_dev, inode=info.st_ino))
    return valid

'''

need(not NEW.exists(), 'fresh v2 preparation')
NEW.mkdir(mode=0o700)
for name in ('PATCH.json', 'SOURCE_INDEX.json', 'BUILD_BINDING.json'):
    put(name, (OLD / name).read_bytes())
template = (OLD / 'RUN_PUBLIC_API.template.py').read_bytes()
changes = [
    ('import ast, hashlib, json, os, resource, signal, stat, sys, time, traceback',
     'import ast, fcntl, hashlib, json, os, resource, signal, stat, sys, time, traceback'),
    ("r54-logical-not-public-api-v1')", "r54-logical-not-public-api-v2')"),
    ('BUDGET_EXPIRED = False\n', 'BUDGET_EXPIRED = False\nSESSION_SETUP = False\nPIPE_BINDINGS = []\n'),
    ('def audit(event, args):\n', PIPE_HELPER + 'def audit(event, args):\n'),
    ("        if writing: need(not isinstance(path,int) and ordinary(path).is_relative_to(ROOT), 'write only inside fresh probe')\n",
     "        if writing:\n            if isinstance(path, int):\n                need(permitted_session_pipe(path, mode), 'only anonymous write pipe during native session construction')\n            else:\n                need(ordinary(path).is_relative_to(ROOT), 'write only inside fresh probe')\n"),
    ("            with H.TensorSession(Q['native']['path'],expected_sha256=Q['native']['sha256'],timeout=5,trace_directory=str(trace)) as session:\n",
     "            SESSION_SETUP = True\n            try:\n                session = H.TensorSession(Q['native']['path'],expected_sha256=Q['native']['sha256'],timeout=5,trace_directory=str(trace))\n            finally:\n                SESSION_SETUP = False\n            with session:\n"),
    ('actual_children=CHILDREN,fatal=fatal,', 'actual_children=CHILDREN,anonymous_session_pipes=PIPE_BINDINGS,fatal=fatal,')
]
after, inverse = edit(template, changes)
ast.parse(after.replace(b'__REQUEST_PIN__', b'{}'))
put('RUN_PUBLIC_API.template.py', after)
put('CONTROLLER_TEMPLATE_WHOLE_INVERSE.json', enc(inverse))
prepare = (OLD / 'PREPARE_PROBE.py').read_bytes()
new_prepare, inverse = edit(prepare, [
    ("r54-logical-not-public-api-v1',**binding", "r54-logical-not-public-api-v2',**binding"),
    ("r54-logical-not-public-api112-v1-complete-default-output'", "r54-logical-not-public-api112-v2-anonymous-session-pipe'")
])
ast.parse(new_prepare)
put('PREPARE_PROBE.py', new_prepare)
put('PREPARATION_WHOLE_INVERSE.json', enc(inverse))

# Real descriptor checks address the actual audit failure, without executing tensor code.
context = dict(os=os, stat=stat, fcntl=fcntl, SESSION_SETUP=True, PIPE_BINDINGS=[])
exec(compile(PIPE_HELPER, '<exact-v2-pipe-helper>', 'exec'), context)
check = context['permitted_session_pipe']
read_end, write_end = os.pipe()
records = []
def observe(name, actual, expected):
    need(actual is expected, name)
    records.append(dict(name=name, actual=actual, expected=expected))
try:
    observe('anonymous_write_end_during_session', check(write_end, 'w'), True)
    context['SESSION_SETUP'] = False
    observe('session_setup_off', check(write_end, 'w'), False)
    context['SESSION_SETUP'] = True
    observe('read_end', check(read_end, 'w'), False)
    observe('read_mode', check(write_end, 'r'), False)
    observe('standard_output_descriptor', check(1, 'w'), False)
    with (NEW / 'PIPE_DESCRIPTOR_CONTROL.tmp').open('xb') as regular:
        observe('regular_file_descriptor', check(regular.fileno(), 'w'), False)
    os.close(write_end)
    observe('closed_descriptor', check(write_end, 'w'), False)
    write_end = None
finally:
    os.close(read_end)
    if write_end is not None:
        os.close(write_end)
put('REAL_PIPE_AUDIT_CHECKS.json', enc(dict(status='PASS_EXACT_REAL_DESCRIPTOR_CHECKS',
    checks=records, bindings=context['PIPE_BINDINGS'], numerical_execution=False)))
print(json.dumps(dict(status='PASS_V2_PIPE_REPAIR_PREPARATION', files=8,
                     exact_descriptor_controls=len(records), native_executed=False), sort_keys=True))
