#!/usr/bin/env python3
"""Pure admission for the independent fixed48 VJP reference; no Torch imports."""
from pathlib import Path, PurePosixPath
import ast, hashlib, importlib.util, json, os, stat, sys

SCHEMA = 'heptatorch.overlap-vjp167.reference-source-contract.v1'
ACTIVATION = 'heptatorch.overlap-vjp167.reference-activation.v1'
UPSTREAM = '31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457'
SNAPSHOT_KEYS = {'shape','strides','numel','storage_offset','storage_bytes','version',
 'requires_grad','is_leaf','grad_fn','physical_hex','logical_hex','contiguous',
 'channels_last','dtype','element_width','is_view','base_is_none'}

def need(value, message):
    if not value:
        raise ValueError(message)

def encode(value, compact=False):
    options = dict(sort_keys=True, ensure_ascii=True, allow_nan=False)
    options.update(dict(separators=(',', ':')) if compact else dict(indent=2))
    return (json.dumps(value, **options) + '\n').encode('utf-8')

def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest(),
        git_blob_sha1=hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest())

def fields(s):
    return dict(device=s.st_dev,inode=s.st_ino,mode=stat.S_IMODE(s.st_mode),
        bytes=s.st_size,nlink=s.st_nlink,uid=s.st_uid,gid=s.st_gid,
        mtime_ns=s.st_mtime_ns,ctime_ns=s.st_ctime_ns)

def stable(path, expected=None):
    p=Path(path).absolute()
    need(p.resolve(strict=True)==p, 'canonical non-symlink input: '+str(p))
    before=p.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink==1,
         'regular singly linked input: '+str(p))
    raw=p.read_bytes(); after=p.lstat()
    need(fields(before)==fields(after) and len(raw)==before.st_size,
         'whole stable input: '+str(p))
    pin=identity(raw)
    if expected is not None:
        for key in ('bytes','sha256','git_blob_sha1'):
            if expected.get(key) is not None:
                need(pin[key]==expected[key], 'complete '+key+': '+str(p))
        if expected.get('mode') is not None:
            need(stat.S_IMODE(before.st_mode)==expected['mode'], 'input mode: '+str(p))
    return raw, {'path':str(p), **pin, **fields(before)}

def relative(name):
    need(type(name) is str and bool(name), 'nonempty source name')
    p=PurePosixPath(name)
    need(not p.is_absolute() and p.as_posix()==name and
         all(x not in ('','.','..') for x in p.parts), 'exact relative source name')
    return name

def contract(value):
    need(type(value) is dict and value['schema']==SCHEMA, 'source contract schema')
    need(value['upstream_commit']==UPSTREAM, 'fixed upstream source commit')
    need(value['reference_cases']==48 and value['implementation_labels']==
         {'supported':36,'unsupported':12}, 'fixed48 observation domain')
    need(value['actual_reference'] is None and value['actual_candidate_SOURCE'] is None
         and value['actual_candidate_cold'] is None and value['actual_native'] is None,
         'static contract never fabricates actual results')
    local=value['local_inputs']; need(type(local) is dict and local, 'full local sources')
    need('reference-contract.json' not in local, 'contract excludes its own hash')
    for name,row in local.items():
        relative(name)
        need(type(row['bytes']) is int and row['bytes']>=0 and
             len(row['sha256'])==64 and len(row['git_blob_sha1'])==40 and
             row['mode']==0o600, 'complete local source pin')
    need(value['paths']['package'].startswith('/') and
         value['paths']['source_output']!=value['paths']['oracle_output'],
         'separate immutable source and reference output namespaces')
    need(value['future_binding_fields']==['source_report','source_proof','source_manifest',
         'source_controls','source_H','root_SOURCE_review'], 'one explicit acyclic actual-source binding stage')
    need(value['custody']['original_eleven_checks']==11 and
         value['custody']['installed_members_before_after']==12567,
         'unchanged complete original custody denominators')
    return value

def load(path, name, expected):
    raw,meta=stable(path,expected)
    need(name not in sys.modules, 'one unshadowed source module name: '+name)
    spec=importlib.util.spec_from_file_location(name,Path(path))
    module=importlib.util.module_from_spec(spec);sys.modules[name]=module
    exec(compile(raw,str(path),'exec',dont_inherit=True,optimize=0),module.__dict__)
    return module

def source_manifest(root, value):
    root=Path(root).absolute(); c=contract(value)
    actual=sorted(str(p.relative_to(root)) for p in root.rglob('*') if p.is_file())
    need(actual==sorted([*c['local_inputs'],'reference-contract.json']),
         'the whole source file set is exactly the static contract')
    need(all(not p.is_symlink() for p in root.rglob('*')), 'no package symlink')
    result={}
    for name,pin in c['local_inputs'].items():
        raw,row=stable(root/relative(name),pin);result[str(root/name)]=row
        if name.endswith('.py'):
            ast.parse(raw,filename=name)
    raw,row=stable(root/'reference-contract.json',{'mode':0o600})
    need(json.loads(raw)==c,'complete contract body');result[str(root/'reference-contract.json')]=row
    for spelling,pin in c['external_sources'].items():
        raw,row=stable(spelling,pin);result[spelling]=row
    return result

def recheck(manifest):
    for path,expected in manifest.items():
        _,actual=stable(path,expected)
        need(actual==expected,'all original source metadata and bytes unchanged: '+path)

def write(path, raw, mode=0o600):
    p=Path(path);p.parent.mkdir(parents=True,exist_ok=True)
    fd=os.open(p,os.O_WRONLY|os.O_CREAT|os.O_EXCL,mode)
    with os.fdopen(fd,'wb') as f:
        f.write(raw);f.flush();os.fsync(f.fileno())
    os.chmod(p,mode)
    got,row=stable(p,dict(identity(raw),mode=mode))
    need(got==raw,'complete new output readback')
    return row

def inverse(before, after, proof):
    need(identity(before)==proof['before'] and identity(after)==proof['after'],
         'whole module before and after identities')
    current=before.decode('utf-8')
    for edit in proof['edits']:
        need(edit['count']==1 and current.count(edit['before'])==1,
             'one complete forward edit')
        current=current.replace(edit['before'],edit['after'],1)
    need(current.encode()==after,'whole forward module equality')
    for edit in reversed(proof['edits']):
        need(current.count(edit['after'])==1,'one complete inverse edit')
        current=current.replace(edit['after'],edit['before'],1)
    need(current.encode()==before,'whole original module restored')

def function_bodies(raw):
    text=raw.decode('utf-8');lines=text.splitlines(keepends=True)
    return {n.name:''.join(lines[n.lineno-1:n.end_lineno]).encode()
            for n in ast.parse(text).body if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef))}

def activation(value, source_contract_pin):
    need(type(value) is dict and value.get('schema')==ACTIVATION and
         value.get('status')=='BOUND_ACTUAL_SOURCE_ROOT_REVIEWED',
         'actual SOURCE activation remains fail-closed until separately bound')
    need(value['source_contract']==source_contract_pin and value['source_pass_verified_by_root'] is True,
         'actual SOURCE review belongs to this exact static contract')
    for name in ('source_report','source_proof','source_manifest','source_controls','source_H','root_SOURCE_review'):
        row=value[name]
        need(type(row) is dict and row.get('path','').startswith('/') and
             type(row.get('bytes')) is int and row['bytes']>0 and
             type(row.get('sha256')) is str and len(row['sha256'])==64 and
             type(row.get('git_blob_sha1')) is str and len(row['git_blob_sha1'])==40,
             'complete real binding: '+name)
    need(value['native_qualification'] is None and value['reference_result'] is None,
         'source activation does not assert future numeric results')
    return value

def original_H(raw, request, report):
    h=json.loads(raw)
    need(type(h) is dict and set(h)=={'schema','request','job_id','launch_raw',
         'terminal_raw','output_pages_raw'} and
         h['schema']=='heptatorch.original-H-authority.v1' and h['request']==request,
         'actual original SOURCE request and original six-field authority')
    need(type(h['job_id']) is str and bool(h['job_id']) and
         type(h['launch_raw']) is str and type(h['terminal_raw']) is str and
         type(h['output_pages_raw']) is list and bool(h['output_pages_raw']) and
         all(type(x) is str for x in h['output_pages_raw']),
         'original launch, terminal and ordered pages remain exact JSON strings')
    launch=json.loads(h['launch_raw']);terminal=json.loads(h['terminal_raw'])
    if 'structuredContent' in launch:launch=launch['structuredContent']
    if 'structuredContent' in terminal:terminal=terminal['structuredContent']
    need(launch.get('job',{}).get('id')==h['job_id'] and launch.get('reused') is False,
         'original unique first launch')
    for key in ('host','executable','args','cwd','idempotency_key'):
        need(launch['job'][key]==request[key],'original launch binding: '+key)
    need(sorted(launch['job']['env_keys'])==sorted(request['env']), 'original explicit environment keys')
    need(terminal['job_id']==h['job_id'] and terminal['state']=='succeeded' and
         terminal['exit_code']==0 and terminal['output_complete'] is True,
         'actual SOURCE success with complete output')
    streams={k:bytearray() for k in ('stdout','stderr')};eof={k:False for k in streams}
    texts={k:[] for k in streams};totals={}
    for channel in streams:
        lengths=terminal['log_bytes'][channel]
        need(type(lengths) is dict and set(lengths)=={'seen','stored'} and
             type(lengths['seen']) is int and type(lengths['stored']) is int and
             lengths['seen']==lengths['stored'] and lengths['stored']>=0,
             'complete original terminal stream byte total: '+channel)
        totals[channel]=lengths['stored']
    for encoded in h['output_pages_raw']:
        page=json.loads(encoded)
        if 'structuredContent' in page:page=page['structuredContent']
        need(page['job_id']==h['job_id'],'same original SOURCE stream job')
        for channel in streams:
            row=page[channel]
            need(type(row['bytes_hex']) is str and type(row['text']) is str and
                 type(row['offset']) is int and type(row['next_offset']) is int and
                 type(row['size']) is int and type(row['eof']) is bool,
                 'original page byte, text, offset and EOF types')
            part=bytes.fromhex(row['bytes_hex']);start=len(streams[channel])
            need(row['offset']==start and row['size']==totals[channel] and
                 row['next_offset']==start+len(part) and
                 0<=start<=row['next_offset']<=totals[channel],
                 'ordered original H page offsets and full stream size')
            need(row['eof']==(row['next_offset']==totals[channel]) and
                 (not eof[channel] or not part),
                 'exact original EOF and no bytes after completed channel')
            need(row['text']==part.decode('utf-8',errors='replace'),
                 'original page text equals its complete hex bytes')
            streams[channel].extend(part);texts[channel].append(row['text'])
            eof[channel]=row['eof']
    need(all(eof.values()) and not streams['stderr'],'both EOF and complete zero stderr')
    need(terminal.get('timed_out') is False and terminal.get('cancelled') is False
         and terminal.get('automatic_retry') is False and terminal.get('output_durable') is True
         and terminal.get('terminal_publication_confirmed') is True,
         'complete authoritative SOURCE termination without retry')
    for channel,body in streams.items():
        need(len(body)==totals[channel] and
             terminal['log_bytes'][channel]=={'seen':len(body),'stored':len(body)}
             and terminal['log_synced'][channel] is True
             and terminal['log_truncated'][channel] is False
             and terminal['log_errors'][channel] is None, 'whole original durable '+channel)
        need(''.join(texts[channel])==body.decode('utf-8'),
             'complete original stream text and hex are identical: '+channel)
    need(json.loads(streams['stdout'])==report,'physical report equals full original SOURCE stdout')
    return h['job_id']

def bind_actual_source(root, c, contract_raw, activation_raw):
    a=activation(json.loads(activation_raw),identity(contract_raw));bodies={};physical={}
    for name in ('source_report','source_proof','source_manifest','source_controls','source_H','root_SOURCE_review'):
        bodies[name],physical[name]=stable(a[name]['path'],a[name])
    report=json.loads(bodies['source_report']);proof=json.loads(bodies['source_proof'])
    manifest=json.loads(bodies['source_manifest'])
    controls=json.loads(bodies['source_controls'])
    need(report['source_controls']==proof['source_controls']==identity(bodies['source_controls'])
         and controls['status']=='PASS_SOURCE_ADMISSION_ONLY' and
         report['source_rejections']==controls['rejection_count']==9,
         'all complete actual source controls and original refusals')
    need(report['status']=='PASS_REFERENCE_SOURCE_ONLY' and report['source_contract']==identity(contract_raw)
         and proof['source_contract']==identity(contract_raw),'actual source and exact contract')
    need(report['source_proof']==identity(bodies['source_proof']) and
         report['source_manifest']==proof['source_manifest']==identity(bodies['source_manifest']),
         'all complete SOURCE output bodies cross-bind')
    need(report['Torch_executed'] is False and report['native_executed'] is False and
         report['HIA_executed'] is False and report['compiler_executed'] is False,
         'reference SOURCE-only boundary')
    need(report['fixed_cases']==48 and report['recipes']==c['recipes'] and
         proof['all_sources_unchanged'] is True and proof['whole_observer_inverse'] is True,
         'complete original fixed48 and observer provenance')
    for name,pin in c['local_inputs'].items():
        old=manifest[str(Path(root)/name)]
        need(all(old[k]==pin[k] for k in ('bytes','sha256','git_blob_sha1','mode')),
             'every local source was in actual SOURCE')
    for path,pin in c['external_sources'].items():
        old=manifest[path]
        need(all(old[k]==pin[k] for k in ('bytes','sha256','git_blob_sha1')),
             'every external source was in actual SOURCE')
    job=original_H(bodies['source_H'],c['source_request'],report)
    return dict(source_job_id=job,activation=identity(activation_raw),physical=physical)
