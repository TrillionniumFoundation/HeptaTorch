"""Exercise the public default-output logical_not API against one frozen HIA image."""
import ast, fcntl, hashlib, json, os, resource, signal, stat, sys, time, traceback
from pathlib import Path
REQUEST_PIN = {'bytes': 503290, 'sha256': '87bddbaf86d871853defb0747c3ae3929202997f67adc443b2f40c93a2ea0d53'}
ROOT = Path('/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-logical-not-public-api-v2')
WATCH = {}
CHILDREN = []
BUDGET_EXPIRED = False
SESSION_SETUP = False
PIPE_BINDINGS = []

def need(ok, message):
    if not ok: raise ValueError(message)

def pin(raw): return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())
def enc(value): return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False)+'\n').encode()
def unique(rows):
    out={}
    for key,value in rows:
        need(key not in out, 'duplicate JSON key'); out[key]=value
    return out
def parse(raw): return json.loads(raw, object_pairs_hook=unique)
def ordinary(path):
    p=Path(path)
    need(p.is_absolute() and '..' not in p.parts and not any(x.is_symlink() for x in (p,*p.parents)), 'ordinary absolute path')
    return p
def read(row):
    p=ordinary(row['path'])
    with p.open('rb') as stream:
        a=os.fstat(stream.fileno()); need(stat.S_ISREG(a.st_mode) and a.st_nlink==1, 'regular single-link input')
        raw=stream.read(); z=os.fstat(stream.fileno())
    b=p.lstat(); keys=('st_dev','st_ino','st_size','st_mtime_ns','st_ctime_ns')
    version={k:getattr(a,k) for k in keys}
    need(version=={k:getattr(z,k) for k in keys}=={k:getattr(b,k) for k in keys}, 'stable whole input')
    need(pin(raw)=={k:row[k] for k in ('bytes','sha256')}, 'whole frozen input bytes')
    fact=dict(input=row, version=version)
    need(str(p) not in WATCH or WATCH[str(p)]==fact, 'same input version across reads'); WATCH[str(p)]=fact
    return raw
def put(relative, raw):
    p=ordinary(ROOT/relative); need(p.is_relative_to(ROOT), 'new output only')
    p.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
    with p.open('xb') as stream: stream.write(raw); stream.flush(); os.fsync(stream.fileno())
    need(p.read_bytes()==raw, 'whole output readback')
    return dict(path=str(p), **pin(raw))
def alarm(signum, frame):
    global BUDGET_EXPIRED
    BUDGET_EXPIRED = True
    raise TimeoutError('bounded public logical_not probe')
def permitted_session_pipe(fd, mode):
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

def audit(event, args):
    if event=='subprocess.Popen':
        need(args[0]==Q['native']['path'] and list(args[1])==[Q['native']['path']] and args[2] is None and args[3]=={'PATH':''}, 'one frozen native executable, argv and environment')
        need(len(CHILDREN)<113, 'bounded exact native session count')
        CHILDREN.append(dict(executable=args[0],argv=list(args[1]),cwd=args[2],env=args[3]))
    if event in ('os.system','os.fork','os.forkpty') or event.startswith(('os.exec','os.spawn','socket.connect')):
        raise ValueError('unlisted process or network effect')
    if event=='open':
        path,mode,flags=args
        writing=(isinstance(mode,str) and any(x in mode for x in 'wax+')) or (isinstance(flags,int) and flags & (os.O_WRONLY|os.O_RDWR|os.O_CREAT|os.O_TRUNC|os.O_APPEND))
        if writing:
            if isinstance(path, int):
                need(permitted_session_pipe(path, mode), 'only anonymous write pipe during native session construction')
            else:
                need(ordinary(path).is_relative_to(ROOT), 'write only inside fresh probe')
    if event in ('os.mkdir','os.chmod','os.remove','os.rmdir','os.rename','os.link','os.symlink'):
        need(event in ('os.mkdir','os.chmod') and ordinary(args[0]).is_relative_to(ROOT), 'only new probe paths')

resource.setrlimit(resource.RLIMIT_CPU,(90,90)); resource.setrlimit(resource.RLIMIT_AS,(536870912,536870912))
signal.signal(signal.SIGALRM,alarm); signal.alarm(120)
need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize,'isolated assertion-enabled execution')
RAW=sys.stdin.buffer.read(1048577); need(pin(RAW)==REQUEST_PIN,'complete frozen request'); Q=parse(RAW)
need(Q['schema']=='heptatorch.logical-not-public-api.request.v1' and Q['output']==str(ROOT),'fixed diagnostic output')
need(not os.path.lexists(ROOT),'fresh output without replacement')
index=parse(read(Q['source_index'])); build=parse(read(Q['build_report']))
need(index['client14']==Q['base_clients'] and len(Q['base_clients'])==14,'whole original14 member population')
need(build['native']==Q['native'] and build['source_index']==Q['source_index'] and build['error'] is None,'actual current native source binding')
need(build['status']=='PASS_FRESH_ORIGINAL65_DIAGNOSTIC_BUILD','actual new65 build endpoint')
read(Q['native']); clients={n:read(row) for n,row in Q['base_clients'].items()}
for change in Q['patches']:
    name=change['path']; before=change['before']['whole_utf8'].encode(); after=change['after']['whole_utf8'].encode()
    need(clients[name]==before and pin(before)=={k:change['before'][k] for k in ('bytes','sha256')},'entire original client preimage')
    need(pin(after)=={k:change['after'][k] for k in ('bytes','sha256')},'entire new client endpoint')
    value=before
    for step in change['steps']:
        a,b=step['before'].encode(),step['after'].encode(); at=step['offset']
        need(pin(value)==step['input'] and value[at:at+len(a)]==a,'whole insertion preimage')
        value=value[:at]+b+value[at+len(a):]; need(pin(value)==step['output'],'whole insertion result')
    need(value==after,'entire forward client relation')
    for step in reversed(change['steps']):
        a,b=step['before'].encode(),step['after'].encode(); at=step['offset']
        need(value[at:at+len(b)]==b,'exact reverse client bytes'); value=value[:at]+a+value[at+len(b):]
    need(value==before,'entire original client restored'); clients[name]=after
need(len(Q['patches'])==3 and len(Q['cases'])==112,'complete planned patch and case populations')
for name,raw in clients.items():
    need(pin(raw)==Q['expected_clients'][name],'whole expected14 client output'); ast.parse(raw,filename=name); compile(raw,name,'exec',dont_inherit=True,optimize=0)
sys.addaudithook(audit); ROOT.mkdir(mode=0o700)
put('REQUEST.json',RAW)
argv=Path('/proc/self/cmdline').read_bytes().split(b'\0')
need(argv[-1]==b'' and len(argv)==7 and argv[1:5]==[b'-I',b'-S',b'-B',b'-c'],'actual frozen invocation')
put('CONTROLLER.py',argv[5]); put('CLIENT_PATCH.json',enc(Q['patches']))
for name,raw in clients.items(): put('client14/'+name,raw)
sys.path.insert(0,str(ROOT/'client14'))
import heptatorch as H
started=time.monotonic(); results=[]; fatal=None
try:
    for case in Q['cases']:
        observed=dict(case=case,outputs=[]); owned=[]; release_errors=[]
        trace=ROOT/'traces'/case['id']
        try:
            SESSION_SETUP = True
            try:
                session = H.TensorSession(Q['native']['path'],expected_sha256=Q['native']['sha256'],timeout=5,trace_directory=str(trace))
            finally:
                SESSION_SETUP = False
            with session:
                try:
                    dtype=getattr(H,case['dtype']); raw=bytes.fromhex(case['input_hex'])
                    base=session.from_bytes(raw,case['shape'],dtype=dtype,requires_grad=case['requires_grad']); owned.append(base); source=base
                    if case['transpose']:
                        source=base.transpose(0,1); owned.append(source)
                    expected=bytes.fromhex(case['expected_hex'])
                    for entry in ('method','function'):
                        output=source.logical_not() if entry=='method' else H.logical_not(source,out=None)
                        owned.append(output); meta=output.metadata(); values=output.to_bytes()
                        fact=dict(entry=entry,values_hex=values.hex(),shape=list(meta.shape),dtype=meta.dtype.name,requires_grad=meta.requires_grad,is_leaf=meta.is_leaf)
                        observed['outputs'].append(fact)
                        need(output is not source and values==expected and list(meta.shape)==case['expected_shape'] and meta.dtype is H.bool and not meta.requires_grad and meta.is_leaf,'default logical_not values, shape, bool dtype and gradient metadata')
                        inverse=output.logical_not(); owned.append(inverse)
                        need(inverse.to_bytes()==bytes(1-x for x in expected),'native bool result can be consumed again')
                        need(base.to_bytes()==raw,'input storage remains unchanged')
                    observed['status']='PASS_DEFAULT_OUTPUT_CASE'
                except BaseException as error:
                    observed.update(status='FAIL_DEFAULT_OUTPUT_CASE',error=dict(type=type(error).__name__,message=str(error),traceback=traceback.format_exc()))
                finally:
                    for tensor in reversed(owned):
                        if not tensor._released and not session.closed:
                            try: tensor.release()
                            except BaseException as error: release_errors.append(dict(type=type(error).__name__,message=str(error)))
                    if release_errors: observed.update(status='FAIL_RELEASE',release_errors=release_errors)
            transport=parse((trace/'transport.json').read_bytes()); observed['transport']=transport
            need(transport['clean_eof'] and transport['exit_code']==0 and transport['process_stopped'] and not transport['cleanup_errors'] and transport['error'] is None,'actual clean native process and EOF')
        except BaseException as error:
            observed.update(status='FAIL_NATIVE_SESSION',session_error=dict(type=type(error).__name__,message=str(error),traceback=traceback.format_exc()))
        results.append(observed)
        put('cases/'+case['id']+'.json',enc(observed))
        if BUDGET_EXPIRED: raise TimeoutError('public API probe deadline expired')
    for name,raw in clients.items(): need((ROOT/'client14'/name).read_bytes()==raw,'all14 client outputs unchanged')
    for fact in list(WATCH.values()): read(fact['input'])
except BaseException as error: fatal=dict(type=type(error).__name__,message=str(error),traceback=traceback.format_exc())
signal.alarm(0)
passed=sum(x['status']=='PASS_DEFAULT_OUTPUT_CASE' for x in results)
report=dict(schema='heptatorch.logical-not-public-api.actual.v1',status='PASS_112_DEFAULT_OUTPUT_API_CASES' if passed==112 and fatal is None else 'FAIL_DEFAULT_OUTPUT_API_CASES',native=Q['native'],source_index=Q['source_index'],source_client_members=14,changed_client_members=3,cases=results,passed=passed,planned_cases=112,actual_children=CHILDREN,anonymous_session_pipes=PIPE_BINDINGS,fatal=fatal,watched_inputs=WATCH,elapsed_seconds=time.monotonic()-started,original_copy112_execution=False,original731_execution=False,full_SOURCE_admission=None,out_storage_qualified=False,full_api_qualified=False,scope='Actual public default-output logical_not finite regression; no non-None out or in-place API qualification.')
files={}
for path in sorted(ROOT.rglob('*')):
    if path.is_file(): files[path.relative_to(ROOT).as_posix()]=pin(path.read_bytes())
report['complete_output_inventory']=files
rp=put('REPORT.json',enc(report)); summary=dict(status=report['status'],report=rp,passed=passed,planned=112,children=len(CHILDREN),fatal=fatal)
put('HANDOFF.json',enc(summary)); print(json.dumps(summary,sort_keys=True),flush=True)
raise SystemExit(0 if report['status']=='PASS_112_DEFAULT_OUTPUT_API_CASES' else 1)
