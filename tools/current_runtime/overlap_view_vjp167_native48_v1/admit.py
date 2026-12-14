#!/usr/bin/env python3
"""Fixed1565 producer sources remain immutable; all actual qualification binds externally."""
import hashlib,json,os,stat,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
ADMISSION_BOUND=False
CANDIDATE={'bytes':5119652,'sha256':'7fcb99d05c0a9349a0208e5c8b83741a1347e23d0f39644b8e138cf55bf76d2d','functions':1565}
ACTUAL={key:None for key in ('candidate_SOURCE','candidate_owncold','producer_SOURCE',
    'reference','reference_custody','binary','object_files','native_result','pure_replay')}
REFERENCE_ROOTS={'semantic':None,'custody':None}

def need(ok, message):
    if not ok:
        raise AssertionError(message)

def sha(raw):
    return hashlib.sha256(raw).hexdigest()

def identity(info):
    return (info.st_dev, info.st_ino, info.st_mode, info.st_nlink, info.st_size,
            info.st_mtime_ns, info.st_ctime_ns)

def whole_file(row, *, body=False):
    need(isinstance(row, dict) and set(row) == {"path", "bytes", "sha256", "mode"},
         "complete explicitly bound physical identity")
    path = Path(row["path"])
    first = path.lstat()
    need(path.is_absolute() and stat.S_ISREG(first.st_mode) and first.st_nlink == 1,
         ("real single-link regular file", str(path)))
    need(stat.S_IMODE(first.st_mode) == row["mode"], ("exact frozen mode", str(path)))
    digest = hashlib.sha256()
    parts = [] if body else None
    size = 0
    descriptor = os.open(path, os.O_RDONLY | os.O_NOFOLLOW)
    with os.fdopen(descriptor, "rb") as stream:
        need(identity(os.fstat(stream.fileno())) == identity(first), "path/open identity")
        while True:
            piece = stream.read(1 << 20)
            if not piece:
                break
            digest.update(piece)
            size += len(piece)
            if body:
                parts.append(piece)
        need(identity(os.fstat(stream.fileno())) == identity(first), "whole physical read stability")
    need(identity(path.lstat()) == identity(first), "post-read path remains the same inode/version")
    need(size == row["bytes"] == first.st_size and digest.hexdigest() == row["sha256"],
         ("full bytes and SHA256", str(path)))
    return b"".join(parts) if body else dict(path=str(path), bytes=size,
        sha256=digest.hexdigest(), mode=stat.S_IMODE(first.st_mode),
        dev=first.st_dev, ino=first.st_ino, nlink=first.st_nlink,
        mtime_ns=first.st_mtime_ns, ctime_ns=first.st_ctime_ns)

def contract_files(contract):
    need(contract['schema']=='overlap-vjp167-fixed48-source-contract-v1' and
         contract['candidate']==CANDIDATE and contract['indices']==list(range(48)),
         'this exact image and all48 fixed observations')
    need(contract['runtime_admission_bound'] is False and
         all(value is None for value in contract['actual'].values()),
         'static installed contract never fabricates mutable actual qualification')
    rows=contract['files']
    need(type(rows) is dict and rows and 'source-contract.json' not in rows,
         'complete nonrecursive installed source/reference manifest')
    actual=set()
    for path in HERE.rglob('*'):
        need(not path.is_symlink(),'no installed symlink')
        if path.is_file():actual.add(str(path.relative_to(HERE)))
    need(actual==set(rows)|{'source-contract.json'},'entire installed source file census')
    for name,pin in rows.items():
        path=Path(name)
        need(name and not path.is_absolute() and '..' not in path.parts and
             str(path)==name and '\\' not in name,'normalized complete local source name')
        whole_file(dict(path=str(HERE/name),**pin))
    return rows

def require_runtime(expected_source_authority_sha256):
    need(ADMISSION_BOUND is False and all(value is None for value in ACTUAL.values()) and
         all(value is None for value in REFERENCE_ROOTS.values()),
         'the installed source template was not mutated to bind later results')
    import cases
    import source_binding
    bound=source_binding.bind(expected_source_authority_sha256,whole_file,contract_files,CANDIDATE)
    request=bound['native_request_template']
    expected_args=['-I','-S','-B',str(HERE/'qualify.py'),'--output',str(source_binding.NATIVE_OUTPUT),
                   '--source-authority-sha256',None]
    need(set(request)=={'host','executable','args','cwd','env','idempotency_key',
                       'timeout_seconds','cpu_quota_percent','memory_max_bytes'} and
         request['host']=='ai395' and
         request['executable']==str(source_binding.B/'native-activation-oracle-v1/python-base/bin/python3.12') and
         request['cwd']==str(source_binding.B) and request['args']==expected_args and request['env']=={} and
         request['timeout_seconds']==7200 and request['cpu_quota_percent']==100 and
         request['memory_max_bytes']==8*(1<<30) and
         request['idempotency_key']=='scope-overlap-view-vjp1565-fixed48-native-v1',
         'unchanged finite resource envelope and one explicit native request template')
    actual_args=list(sys.orig_argv)
    need(actual_args==[request['executable'],*expected_args[:-1],expected_source_authority_sha256]
         and str(Path.cwd().resolve())==request['cwd'],'exact actual Python flags, arguments and cwd')
    rows=cases.source(bound['reference_directory'],bound['reference_files'])
    plan=cases.plan(rows)
    need(bound['source_contract']['plan']==plan,'whole current fixed48 source plan')
    need([whole_file(pin) for pin in bound['current_input_pins']]==bound['external_inputs'],
         'all complete source/cold/reference dependencies retain their actual metadata immediately before native')
    need({pin['path']:whole_file(pin) for pin in bound['auxiliary_pins']}==bound['auxiliary_identities'],
         'all external original H, reports and root reviews remain identical')
    need(whole_file(source_binding.physical(bound['source']))==bound['source'] and
         whole_file(source_binding.physical(bound['binary_identity']))==bound['binary_identity'] and
         [whole_file(source_binding.physical(row)) for row in bound['objects']]==bound['objects'],
         'complete current aggregate, own objects and ELF remain fixed')
    return dict(**bound,rows=rows,plan=plan)
