"""Execute an unchanged original F64 or original35 coordinator on actual E48."""
import argparse, hashlib, json, os, re, stat, sys, traceback, types
from pathlib import Path
HERE = Path(__file__).resolve().parent
SOURCE = 'e48c4e1a0b19e42a98ac541ee863c3770221a0101f3f802d7306eddc5113a24d'
PYTHON = 'ffa91f4fb142089dcfe1b2b874ce8641ef1a6f55c2505b8a81ca687ed7b8e796'
PINS = {
 'profile.py': '6f29b2e1b1764748808d56d115bdda10782aff5040343f006468ae23f8d1cc55',
 'current_runtime_process.py': '36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523',
 'run_f64.py': '36ac8b582f9f361060e2506c15fa643538b37de70d2722625a9b7da8612dc4c5',
 'run_original35_python312.py': 'f72814fa7887521bcf0567d14cd2c0a862a6f38e11bc63766206720088956bb1'}
FIELDS = ('st_dev','st_ino','st_mode','st_nlink','st_size','st_mtime_ns','st_ctime_ns')
def need(ok,message):
    if not ok: raise ValueError('complete E48 original numerical execution: '+message)
def sha(raw): return hashlib.sha256(raw).hexdigest()
def encoded(value): return (json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def parse(raw):
    def pairs(values):
        result={}
        for key,value in values:
            need(key not in result,'unique complete JSON keys'); result[key]=value
        return result
    def constant(value): raise ValueError('non-finite JSON: '+value)
    return json.loads(raw,object_pairs_hook=pairs,parse_constant=constant)
def physical(info): return {name:getattr(info,name) for name in FIELDS}
def read(path,expected=None):
    path=Path(path); before=path.lstat()
    need(path.is_absolute() and path.resolve(strict=True)==path and stat.S_ISREG(before.st_mode)
         and before.st_nlink==1,'canonical ordinary physical file: '+str(path))
    with path.open('rb') as stream:
        need(physical(os.fstat(stream.fileno()))==physical(before),'same opened original')
        raw=stream.read()
        need(physical(os.fstat(stream.fileno()))==physical(before),'stable complete opened original')
    need(physical(path.lstat())==physical(before) and len(raw)==before.st_size,'stable whole original')
    need(expected is None or sha(raw)==expected,'whole explicit digest: '+str(path))
    return raw,dict(path=str(path),bytes=len(raw),sha256=sha(raw),mode=stat.S_IMODE(before.st_mode),physical_identity=physical(before))
def save(path,value):
    raw=encoded(value)
    with path.open('xb') as stream: stream.write(raw); stream.flush(); os.fsync(stream.fileno())
    need(read(path)[0]==raw,'complete saved record')
def load(path,raw,role):
    module=types.ModuleType(role); module.__file__=str(path); sys.modules[role]=module
    exec(compile(raw,str(path),'exec',dont_inherit=True,optimize=0),module.__dict__)
    return module
def clean(r):
    return (type(r) is dict and r.get('started') is True and type(r.get('exit_code')) is int
        and r['exit_code']==0 and r.get('stdout_EOF') is True and r.get('stderr_EOF') is True
        and r.get('stderr_bytes')==0 and not r.get('timed_out') and not r.get('forced_cleanup')
        and not r.get('execution_error') and r.get('cleanup_errors')==[]
        and r.get('running_descendants_after_cleanup')==[] and r.get('terminated_process_groups')==[])
def original_command(args,output):
    filename='run_f64.py' if args.mode=='f64' else 'run_original35_python312.py'
    command=[sys.executable,'-I','-S','-B',str(HERE/'basis'/filename),
        '--prepared',str(args.prepared),'--source-gate',str(args.source_gate),
        '--expected-source-gate-sha256',args.expected_source_gate_sha256,
        '--torch-python',str(args.torch_python),'--oracle-lock',str(args.oracle_lock),'--output',str(output)]
    if args.mode=='original35':
        command+=['--f64-execution-report',str(args.f64_execution_report),
            '--expected-f64-execution-sha256',args.expected_f64_execution_sha256,
            '--tool-build',str(args.tool_build),'--expected-tool-build-sha256',args.expected_tool_build_sha256,
            '--stack-build',str(args.stack_build)]
    return command,8100 if args.mode=='f64' else 45300

def execute(args,output):
    inputs={}
    def bind(path,expected=None):
        raw,row=read(path,expected); key=str(Path(path))
        need(key not in inputs or inputs[key]==row,'unchanged initially bound input: '+key)
        inputs[key]=row; return raw
    lock=parse(bind(HERE/'inputs.json',args.expected_consumer_lock_sha256))
    need(lock['schema']=='heptatorch.noalias3485.original-numerical-consumer.v1'
         and lock['source_sha256']==SOURCE and lock['basis_commit']=='0eed51343a919fdf15775ef25a3b4135dfda0519',
         'complete explicit original numerical consumer')
    required={'execute.py','preserve.py','basis-inputs.json','basis/profile_preserve.py',
              'archive-derivation.json',*('basis/'+name for name in PINS)}
    need(set(lock['files'])==required,'exact complete executable consumer membership')
    for name,row in lock['files'].items():
        need(len(bind(HERE/name,row['sha256']))==row['bytes'],'complete consumer member')
    basis=parse(bind(HERE/'basis-inputs.json'))
    need(set(basis['files'])==set(PINS) and basis['commit']==lock['basis_commit'],'all four original files')
    originals={}
    for name,expected in PINS.items():
        raw=bind(HERE/'basis'/name,expected); row=basis['files'][name]
        need(len(raw)==row['bytes'] and sha(raw)==row['sha256']
             and hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()==row['git_blob_sha1'],
             'complete original source and Git blob: '+name)
        originals[name]=raw
    need(len(bind(Path(sys.executable),PYTHON))==13363368,'whole fixed original CPython 3.12.16')
    need(len(bind(args.torch_python,PYTHON))==13363368,'whole pinned reference interpreter')
    preparation=parse(bind(args.prepared/'preparation.json',args.expected_preparation_sha256))
    profile=parse(bind(args.prepared/'profile.json',preparation['profile_sha256']))
    need(preparation['status']=='PREPARED_ALL206_SOURCE_INVERSES_ONLY'
         and preparation['source_sha256']==profile['source_sha256']==SOURCE
         and preparation['native_sha256']==profile['native_sha256']
         and preparation['functions']==profile['functions']==3485 and preparation['units']==profile['units']==30
         and preparation['original_groups']==35 and preparation['original_cases']==16365
         and preparation['additional_f64_cases']==1124 and preparation['additional_f64_sessions']==1175
         and preparation['whole_file_inverse_files']==preparation['original_files']==206
         and preparation['numerical_qualification_transferred'] is False,'complete actual preparation')
    gate=parse(bind(args.source_gate,args.expected_source_gate_sha256))
    need(gate['status']=='PASS_SOURCE_ADMISSION_ONLY' and len(gate['stages'])==33 and gate['failures']==[]
         and gate['source_sha256']==SOURCE and gate['native_sha256']==profile['native_sha256']
         and gate['original_group_count']==35 and gate['original_case_count']==16365
         and gate['mandatory_f64_cases']==1124 and gate['mandatory_f64_sessions']==1175,
         'all actual original33 source gates on this image')
    reference=parse(bind(args.reference_custody_report,args.expected_reference_custody_sha256))
    need(reference['status']=='PREPARED_ALL_FIXED_REFERENCE_INPUTS_ONLY'
         and reference['candidate']==str(args.prepared/'candidate')
         and reference['custody_sha256']=='fa91a644b8743493ed6ed8f29da966494983cf5eed7300faa715ee4e08c7212e'
         and reference['original_prepare_installed']['installed_members']==12567
         and reference['original_prepare_installed']['installed_bytes']==751277549
         and reference['Torch_executed'] is False and reference['native_executed'] is False
         and reference['numerical_qualification_transferred'] is False,'original custody for this candidate')
    # The unchanged coordinators independently read the actual build, source,
    # live strict reference, numerical results and complete physical evidence.
    if args.mode=='original35':
        f64=parse(bind(args.f64_execution_report,args.expected_f64_execution_sha256))
        need(f64['status']=='PASS_ACTUAL_ORIGINAL_F64_VIEW_AND_COMPLETE_PHYSICAL_REPLAY'
             and f64['source_sha256']==SOURCE and f64['native_sha256']==profile['native_sha256']
             and f64['build_sha256']==profile['build_sha256'] and f64['cases']==1124
             and f64['native_sessions']==1175 and f64['source_gate_sha256']==args.expected_source_gate_sha256,
             'fresh original F64 execution before original35')
        bind(args.tool_build/'build.json',args.expected_tool_build_sha256)
        for name in ('stack-module-compiler','stack-linker-runtime','stack-linker-session'):
            bind(args.stack_build/'native'/name)
    bind(args.prepared/'candidate/tests/current_runtime_process.py',PINS['current_runtime_process.py'])
    supervisor=load(HERE/'basis/current_runtime_process.py',originals['current_runtime_process.py'],
                    'E48_unchanged_original_numerical_process')
    command,timeout=original_command(args,output/'original')
    plan=dict(schema='heptatorch.noalias3485.original-numerical-command.v1',mode=args.mode,
        command=command,cwd=str(args.prepared/'candidate'),timeout_seconds=timeout,
        original_inner_deadlines=([600,3600,3600] if args.mode=='f64' else [600,600,600,43200]),
        original_per_group_deadlines_unchanged=True,source_sha256=SOURCE,
        native_sha256=profile['native_sha256'],build_sha256=profile['build_sha256'],complete_inputs=inputs,
        original_coordinator_bytes_modified=False,original_numerical_or_physical_predicates_modified=False)
    save(output/'execution-plan.json',plan)
    process=output/'process'; process.mkdir()
    terminal=supervisor.execute(command,process,timeout,cwd=args.prepared/'candidate',mirror_stderr=False)
    recorded,process_record=read(process/'runner.json')
    need(parse(recorded)==terminal,'complete original terminal record')
    for channel in ('stdout','stderr'):
        raw,_=read(process/('runner.'+channel))
        need(len(raw)==terminal[channel+'_bytes'] and sha(raw)==terminal[channel+'_sha256']
             and terminal[channel+'_EOF'] is True,'whole original stream: '+channel)
    need(clean(terminal),'actual original coordinator terminated cleanly')
    result_raw,result_record=read(output/'original/report.json'); result=parse(result_raw)
    need(result['source_sha256']==SOURCE and result['native_sha256']==profile['native_sha256']
         and result['build_sha256']==profile['build_sha256']
         and result['source_gate_sha256']==args.expected_source_gate_sha256
         and result['historical_numerical_qualification_transferred'] is False
         and result['full_pytorch_rewrite_complete'] is False,'original actual-source and build identity')
    if args.mode=='f64':
        need(result['status']=='PASS_ACTUAL_ORIGINAL_F64_VIEW_AND_COMPLETE_PHYSICAL_REPLAY'
             and result['cases']==1124 and result['native_sessions']==1175
             and [r['name'] for r in result['stages']]==['strict-two-control-reference','native-process','physical-readback']
             and all(clean(r['receipt']) for r in result['stages']),'complete original F64 processes and population')
    else:
        need(result['status']=='PASS_ACTUAL_ORIGINAL35_COMPLETE_PHYSICAL_QUALIFICATION'
             and result['original_groups']==35 and result['original_cases']==16365
             and result['census']==dict(groups=35,cases=16365,mandatory_F64_cases=1124,mandatory_F64_sessions=1175)
             and [r['name'] for r in result['stages']]==['strict-two-sqrt-control-reference',
                 'strict-sixteen-semantic-reference','strict-ten-typed-control-reference','complete-original35']
             and all(clean(r['receipt']) for r in result['stages']),'complete original35 processes and census')
    after={name:read(Path(name),row['sha256'])[1] for name,row in inputs.items()}
    need(after==inputs,'all whole original inputs and physical identities unchanged')
    return dict(schema='heptatorch.noalias3485.actual-original-numerical-execution.v1',
        status='PASS_ACTUAL_E48_ORIGINAL_'+args.mode.upper(),mode=args.mode,source_sha256=SOURCE,
        native_sha256=profile['native_sha256'],build_sha256=profile['build_sha256'],original_report=result_record,
        original_process=terminal,original_process_record=process_record,complete_inputs_before=inputs,
        complete_inputs_after=after,all_wrapper_inputs_unchanged=True,original_coordinator_bytes_modified=False,
        original_deadlines_unchanged=True,original_numerical_or_physical_predicates_modified=False,
        historical_numerical_qualification_transferred=False,full_pytorch_rewrite_complete=False)

def main():
    parser=argparse.ArgumentParser(description=__doc__,allow_abbrev=False)
    parser.add_argument('--mode',choices=('f64','original35'),required=True)
    for name in ('prepared','source-gate','reference-custody-report','torch-python','oracle-lock','output'):
        parser.add_argument('--'+name,type=Path,required=True)
    for name in ('expected-consumer-lock-sha256','expected-preparation-sha256',
                 'expected-source-gate-sha256','expected-reference-custody-sha256'):
        parser.add_argument('--'+name,required=True)
    for name in ('f64-execution-report','tool-build','stack-build'):
        parser.add_argument('--'+name,type=Path)
    for name in ('expected-f64-execution-sha256','expected-tool-build-sha256'):
        parser.add_argument('--'+name)
    args=parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
         and sys.implementation.name=='cpython' and sys.version_info[:3]==(3,12,16),
         'asserted isolated fixed CPython 3.12.16')
    extras=('f64_execution_report','tool_build','stack_build','expected_f64_execution_sha256',
            'expected_tool_build_sha256')
    need(all((getattr(args,n) is not None)==(args.mode=='original35') for n in extras),
         'all original35 prerequisites and no unused F64 arguments')
    for name,value in vars(args).items():
        if name.startswith('expected_') and value is not None:
            need(re.fullmatch('[0-9a-f]{64}',value) is not None,'explicit whole digest: '+name)
        if isinstance(value,Path) and name not in ('output','oracle_lock'):
            need(value.is_absolute() and value.resolve(strict=True)==value,'canonical absolute argument: '+name)
    output=args.output
    need(output.is_absolute() and output.parent.resolve(strict=True)==output.parent and not output.exists()
         and not output.is_relative_to(args.prepared) and not output.is_relative_to(HERE),'new independent output')
    need(args.oracle_lock.is_absolute() and args.oracle_lock.parent.resolve(strict=True)==args.oracle_lock.parent
         and (not args.oracle_lock.exists() or args.oracle_lock.resolve(strict=True)==args.oracle_lock),
         'explicit original reference lock')
    os.umask(0o022); output.mkdir(mode=0o755); failed=False
    try: report=execute(args,output)
    except BaseException:
        failed=True
        report=dict(schema='heptatorch.noalias3485.actual-original-numerical-execution.v1',
            status='FAIL_ACTUAL_E48_ORIGINAL_NUMERICAL_EXECUTION',mode=args.mode,
            complete_traceback=traceback.format_exc(),actual_execution_or_readback_may_be_partial=True,
            historical_numerical_qualification_transferred=False,full_pytorch_rewrite_complete=False)
    save(output/'report.json',report)
    print(json.dumps(dict(status=report['status'],mode=args.mode,report=read(output/'report.json')[1]),sort_keys=True),flush=True)
    return int(failed)
if __name__=='__main__': raise SystemExit(main())
