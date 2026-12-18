"""Four unchanged full binding CLIs, isolated under one original pair budget."""
import argparse,gc,hashlib,json,math,os,re,resource,signal,stat,subprocess,sys,time,traceback,types
from pathlib import Path
HERE=Path(__file__).resolve().parent
OLD_BINDING=dict(bytes=25830,sha256='0c9e4175bd008f1f5d41e951856cae0cb62e13931773378b2e2bfb03ce8bf39a')
OLD_CUSTODY=dict(bytes=10024,sha256='de22210b15363e479b65242bcc471a7c73915b6e341a4d40b2b076db373f7e45')
OLD_LOCK='2b335d98d95f941f818564f40373d84446117ea3000250d2ffd61d431ae95fe5'
PYTHON=dict(bytes=13363368,sha256='ffa91f4fb142089dcfe1b2b874ce8641ef1a6f55c2505b8a81ca687ed7b8e796')
SOURCE=dict(bytes=11598882,sha256='e48c4e1a0b19e42a98ac541ee863c3770221a0101f3f802d7306eddc5113a24d')
TOTAL_SECONDS=1200
TOTAL_ADDRESS_BYTES=4*(1<<30)
CLEANUP_SECONDS=15
FIELDS=('st_dev','st_ino','st_mode','st_nlink','st_size','st_mtime_ns','st_ctime_ns')
OWN_FILES={'read_pair.py','isolation.py','basis-binding.py','basis-custody.py','reader-inverse.json'}
def need(ok,message):
    if not ok:raise ValueError('complete isolated E48 pair: '+message)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def encoded(value):return (json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def same(left,right):return encoded(left)==encoded(right)
def parse(raw):
    def pairs(rows):
        result={}
        for key,value in rows:
            need(key not in result,'duplicate JSON key');result[key]=value
        return result
    def constant(value):raise ValueError('nonfinite JSON '+value)
    return json.loads(raw,object_pairs_hook=pairs,parse_constant=constant)
def physical(s):return {name:getattr(s,name) for name in FIELDS}
def read(path,expected=None,mode=0o644):
    path=Path(path);before=path.lstat()
    need(path.is_absolute() and path.resolve(strict=True)==path and stat.S_ISREG(before.st_mode)
         and before.st_nlink==1,'ordinary canonical single-link input')
    need(mode is None or stat.S_IMODE(before.st_mode)==mode,'exact ordinary file mode')
    with path.open('rb') as stream:
        need(physical(os.fstat(stream.fileno()))==physical(before),'same opened input')
        raw=stream.read()
        need(physical(os.fstat(stream.fileno()))==physical(before),'same whole opened input')
    need(physical(path.lstat())==physical(before) and len(raw)==before.st_size,'stable complete input')
    row=dict(path=str(path),bytes=len(raw),sha256=sha(raw),mode=stat.S_IMODE(before.st_mode),physical_identity=physical(before))
    if expected is not None:
        need(type(expected['bytes']) is int and expected['bytes']==len(raw)
             and type(expected['sha256']) is str and expected['sha256']==row['sha256'],'entire pinned input')
    return raw,row
def save(path,value):
    path=Path(path);raw=value if type(value) is bytes else encoded(value)
    need(path.parent.resolve(strict=True)==path.parent and not path.exists() and not path.is_symlink(),'fresh output')
    with path.open('xb') as stream:stream.write(raw)
    path.chmod(0o644)
    actual,row=read(path);need(actual==raw,'complete output readback');return row
def stream_record(path):
    path=Path(path);before=path.lstat()
    need(path.is_absolute() and path.resolve(strict=True)==path and stat.S_ISREG(before.st_mode)
         and before.st_nlink==1 and stat.S_IMODE(before.st_mode)==0o644,'ordinary complete result file')
    h=hashlib.sha256();count=0
    with path.open('rb') as stream:
        need(physical(os.fstat(stream.fileno()))==physical(before),'same complete result descriptor')
        while raw:=stream.read(1<<20):h.update(raw);count+=len(raw)
        need(physical(os.fstat(stream.fileno()))==physical(before),'same complete result through EOF')
    need(physical(path.lstat())==physical(before) and count==before.st_size,'complete unchanged result')
    return dict(path=str(path),bytes=count,sha256=h.hexdigest(),mode=0o644,physical_identity=physical(before))
def complete_equal(left,right):
    a,b=stream_record(left),stream_record(right)
    need((a['physical_identity']['st_dev'],a['physical_identity']['st_ino'])!=
         (b['physical_identity']['st_dev'],b['physical_identity']['st_ino']),'independent original reader outputs')
    count=0;equal=True
    with Path(left).open('rb') as x,Path(right).open('rb') as y:
        need(physical(os.fstat(x.fileno()))==a['physical_identity'] and
             physical(os.fstat(y.fileno()))==b['physical_identity'],'both original opened output identities')
        while True:
            xx,yy=x.read(1<<20),y.read(1<<20)
            if xx!=yy:equal=False
            count+=len(xx)
            if not xx and not yy:break
        need(physical(os.fstat(x.fileno()))==a['physical_identity'] and
             physical(os.fstat(y.fileno()))==b['physical_identity'],'both complete original output descriptors')
    need(stream_record(left)==a and stream_record(right)==b,'both complete outputs unchanged after comparison')
    need(equal and count==a['bytes']==b['bytes'],'every canonical original result byte equal, through both EOFs')
    return dict(first=a,second=b,compared_complete_bytes=count,actual_bytes_compared=True,
                separate_reader_output_inodes=True,all_output_identity_bytes_and_modes_unchanged=True)

class OriginalJSON:
    """A whole unchanged original K.save result, never a replacement summary."""
    def __init__(self,row):self.row=row

def original_summary(row):
    """Read all original bytes and its exact top-level scalar result fields."""
    path=Path(row['path']);actual=stream_record(path)
    need(same(actual,row),'complete original result identity before scalar extraction')
    wanted={'schema','status','native_sha256'};found={};count=0;h=hashlib.sha256()
    with path.open('rb') as stream:
        need(physical(os.fstat(stream.fileno()))==actual['physical_identity'],'same original scalar-reader descriptor')
        first=stream.readline();need(first==b'{\n','original K.save top-level dictionary')
        h.update(first);count+=len(first);last=first
        for line in stream:
            h.update(line);count+=len(line);last=line
            for key in wanted:
                prefix=('  '+json.dumps(key)+': ').encode()
                if line.startswith(prefix):
                    need(key not in found,'one original top-level scalar field')
                    value=line[len(prefix):].rstrip(b'\n');value=value[:-1] if value.endswith(b',') else value
                    found[key]=parse(value)
        need(last==b'}\n' and physical(os.fstat(stream.fileno()))==actual['physical_identity'],
             'original whole dictionary ending and stable opened descriptor')
    need(count==actual['bytes'] and h.hexdigest()==actual['sha256'] and same(stream_record(path),actual),
         'all original result bytes through EOF during scalar extraction')
    need(set(found)==wanted and found['schema']=='heptatorch.noalias3485.full-cold-binding.v1'
         and found['status']=='PASS_COMPLETE_SOURCE_DERIVED_NOALIAS3485_COLD_BINDING'
         and type(found['native_sha256']) is str and re.fullmatch('[0-9a-f]{64}',found['native_sha256']),
         'unchanged original result schema, success and complete image digest')
    return found

def original_chunks(row):
    """Yield every K.save byte except its one trailing LF, with stable custody."""
    path=Path(row['path']);need(same(stream_record(path),row),'whole original canonical value before embedding')
    with path.open('rb') as stream:
        need(physical(os.fstat(stream.fileno()))==row['physical_identity'],'same complete embedded JSON descriptor')
        left=row['bytes']-1;need(left>=2,'complete original nonempty dictionary value')
        while left:
            raw=stream.read(min(left,1<<20));need(bool(raw),'entire original JSON value available')
            left-=len(raw);yield raw
        need(stream.read(1)==b'\n' and stream.read(1)==b''
             and physical(os.fstat(stream.fileno()))==row['physical_identity'],
             'one original K.save terminal newline and actual EOF')
    need(same(stream_record(path),row),'whole embedded original value unchanged')

def canonical_pair_chunks(values):
    """Exact K.json_bytes formatting; original full child dictionaries are embedded."""
    need(type(values) is dict and all(type(k) is str for k in values),'the complete original pair mapping')
    keys=sorted(values);yield b'{\n'
    for index,key in enumerate(keys):
        yield ('  '+json.dumps(key)+': ').encode();value=values[key]
        chunks=original_chunks(value.row) if isinstance(value,OriginalJSON) else (encoded(value)[:-1],)
        for raw in chunks:yield raw.replace(b'\n',b'\n  ')
        yield b',\n' if index<len(keys)-1 else b'\n'
    yield b'}\n'

def complete_render_equal(path,values):
    before=stream_record(path);count=0
    with Path(path).open('rb') as stream:
        need(physical(os.fstat(stream.fileno()))==before['physical_identity'],'same complete main result descriptor')
        for expected in canonical_pair_chunks(values):
            actual=stream.read(len(expected));need(actual==expected,'every main pair field and complete embedded original report byte')
            count+=len(actual)
        need(stream.read(1)==b'' and count==before['bytes']
             and physical(os.fstat(stream.fileno()))==before['physical_identity'],
             'complete expected main result through actual EOF')
    need(same(stream_record(path),before),'complete main result unchanged after full rendering comparison')
    return before

def save_pair(path,values):
    path=Path(path);need(path.parent.resolve(strict=True)==path.parent and not path.exists()
                        and not path.is_symlink(),'fresh complete canonical pair output')
    with path.open('xb') as stream:
        for raw in canonical_pair_chunks(values):stream.write(raw)
    path.chmod(0o644)
    return complete_render_equal(path,values)
def bootstrap(expected):
    raw,lock_record=read(HERE/'inputs.json');need(sha(raw)==expected,'fixed complete new reader lock')
    lock=parse(raw)
    need(lock['schema']=='heptatorch.noalias3485.isolated-pair-reader-inputs.v2'
         and set(lock['files'])==OWN_FILES and lock['original_consumer_lock_sha256']==OLD_LOCK
         and same(lock['source'],SOURCE),'complete independent reader source closure')
    records={str(HERE/'inputs.json'):lock_record};payload={}
    for name,row in lock['files'].items():
        body,actual=read(HERE/name,row);records[str(HERE/name)]=actual;payload[name]=body
    need(payload['basis-binding.py']==read(HERE/'basis-binding.py',OLD_BINDING)[0]
         and payload['basis-custody.py']==read(HERE/'basis-custody.py',OLD_CUSTODY)[0],'both complete original readers retained')
    proof=parse(payload['reader-inverse.json']);current=payload['read_pair.py']
    need(same(proof['original'],OLD_BINDING) and same(proof['derived'],dict(bytes=len(current),sha256=sha(current))),
         'whole original and explicit derived reader endpoints')
    for edit in reversed(proof['edits']):
        offset=edit['offset'];old=edit['before'].encode();new=edit['after'].encode()
        need(type(offset) is int and offset>=0 and current[offset:offset+len(new)]==new,'exact complete inverse span')
        current=current[:offset]+old+current[offset+len(new):]
    need(current==payload['basis-binding.py'] and proof['all_original_functions_unchanged'] is True,
         'entire original binding source restored, every original function retained')
    return records,proof
def original_module(first,second,expected_lock):
    need(expected_lock==OLD_LOCK,'unchanged original cold consumer lock')
    roots=[parse(read(root/'build.json')[0]) for root in (first,second)]
    package=Path(roots[0]['consumer_package'])
    need(package.is_absolute() and package.resolve(strict=True)==package
         and roots[1]['consumer_package']==str(package),'same exact original physical consumer for both cold builds')
    for row in roots:need(row['consumer_lock_sha256']==OLD_LOCK,'original actual receipt consumer identity')
    raw,_=read(package/'binding.py',OLD_BINDING)
    need(raw==read(HERE/'basis-binding.py',OLD_BINDING)[0]
         and read(package/'custody.py',OLD_CUSTODY)[0]==read(HERE/'basis-custody.py',OLD_CUSTODY)[0],
         'actual original complete helpers equal both fixed retained originals')
    module=types.ModuleType('_noalias3485_unmodified_actual_cold_binding_helpers')
    module.__file__=str(package/'binding.py');sys.modules[module.__name__]=module
    exec(compile(raw,str(package/'binding.py'),'exec',dont_inherit=True,optimize=0),module.__dict__)
    K=module.custody();_,original_inputs=K.bootstrap(package,expected_lock)
    need(read(package/'binding.py',OLD_BINDING)[0]==raw,'whole loaded original helper unchanged')
    return module,K,package,original_inputs
def remaining(deadline,reserve=0):
    value=deadline-time.monotonic()-reserve
    need(value>0,'the unchanged aggregate1200-second budget is exhausted')
    return value
def shared_address_partition():
    page=os.sysconf('SC_PAGE_SIZE');current=int(Path('/proc/self/statm').read_text().split()[0])*page
    quantum=64*(1<<20);parent=((current+quantum+quantum-1)//quantum)*quantum
    need(parent<TOTAL_ADDRESS_BYTES-quantum and current<=parent,'ordinary parent fits within the one shared4GiB address budget')
    return dict(total_address_space_bytes=TOTAL_ADDRESS_BYTES,parent_observed_virtual_bytes=current,
                parent_temporary_address_space_bytes=parent,child_address_space_bytes=TOTAL_ADDRESS_BYTES-parent)
def fold_prefix(previous,latest):
    latest=b'' if latest is None else latest
    need(type(previous) is bytes and type(latest) is bytes,'actual binary captured prefixes')
    need(latest.startswith(previous) or previous.startswith(latest),'monotone original captured output prefix')
    return latest if len(latest)>=len(previous) else previous
def run_one(M,K,package,args,which,label,directory,deadline):
    target=args.build if which==0 else args.second
    parent=args.expected_source_report_sha256 if which==0 else args.expected_second_source_report_sha256
    successor=args.expected_successor_report_sha256 if which==0 else args.expected_second_successor_report_sha256
    out=directory/label;out.mkdir(mode=0o755)
    output=out/'binding.json';python=Path(sys.executable)
    _,python_before=read(python.resolve(strict=True),PYTHON,0o755)
    argv=[str(python),'-I','-S','-B',str(package/'binding.py'),'--build',str(target),
          '--source-package',str(args.source_package),'--expected-source-report-sha256',parent,
          '--expected-successor-report-sha256',successor,'--expected-lock-sha256',OLD_LOCK,'--output',str(output)]
    partition=shared_address_partition();prior_limits=resource.getrlimit(resource.RLIMIT_AS)
    need(prior_limits==(TOTAL_ADDRESS_BYTES,TOTAL_ADDRESS_BYTES),'exact bounded parent address space before each child')
    timeout=remaining(deadline,CLEANUP_SECONDS);started=time.monotonic()
    request=dict(argv=argv,cwd=str(package),aggregate_timeout_seconds=TOTAL_SECONDS,
        remaining_seconds_at_launch=timeout,cleanup_reserve_seconds=CLEANUP_SECONDS,
        shared_address_space_partition=partition,original_single_bind_cli_unchanged=True,
        original_source_consumer_lock_sha256=OLD_LOCK,actual_python=python_before,
        child_inherits_parent_process_group=True,original_total_cpu_count=1)
    save(out/'request.json',request)
    process=None;stdout=b'';stderr=b'';timed_out=False;complete=False;signals=[];failure=None
    def child_limits():
        resource.setrlimit(resource.RLIMIT_AS,(partition['child_address_space_bytes'],)*2)
        os.sched_setaffinity(0,{min(os.sched_getaffinity(0))});os.umask(0o022)
    try:
        resource.setrlimit(resource.RLIMIT_AS,(partition['parent_temporary_address_space_bytes'],TOTAL_ADDRESS_BYTES))
        process=subprocess.Popen(argv,cwd=str(package),stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,preexec_fn=child_limits,start_new_session=False)
        need(os.getpgid(process.pid)==os.getpgrp(),'child shares the aggregate supervisor process group')
        try:
            stdout,stderr=process.communicate(timeout=remaining(deadline,CLEANUP_SECONDS));complete=True
        except subprocess.TimeoutExpired as error:
            timed_out=True;stdout=fold_prefix(stdout,error.output);stderr=fold_prefix(stderr,error.stderr)
            cleanup_deadline=min(deadline,time.monotonic()+CLEANUP_SECONDS)
            process.terminate();signals.append('SIGTERM')
            try:
                stdout,stderr=process.communicate(timeout=max(0.001,min(10,cleanup_deadline-time.monotonic())));complete=True
            except subprocess.TimeoutExpired as ending:
                stdout=fold_prefix(stdout,ending.output);stderr=fold_prefix(stderr,ending.stderr)
                process.kill();signals.append('SIGKILL')
                try:
                    stdout,stderr=process.communicate(timeout=max(0.001,cleanup_deadline-time.monotonic()));complete=True
                except subprocess.TimeoutExpired as final:
                    stdout=fold_prefix(stdout,final.output);stderr=fold_prefix(stderr,final.stderr)
    except BaseException:
        failure=traceback.format_exc()
        if process is not None and process.poll() is None:
            process.kill();signals.append('SIGKILL_AFTER_EXCEPTION')
            try:stdout,stderr=process.communicate(timeout=max(0.001,min(CLEANUP_SECONDS,deadline-time.monotonic())));complete=True
            except subprocess.TimeoutExpired as final:
                stdout=fold_prefix(stdout,final.output);stderr=fold_prefix(stderr,final.stderr)
    finally:resource.setrlimit(resource.RLIMIT_AS,prior_limits)
    stdout_record=save(out/'stdout',stdout);stderr_record=save(out/'stderr',stderr)
    terminal=dict(returncode=None if process is None else process.returncode,pid=None if process is None else process.pid,
        timed_out=timed_out,elapsed_seconds=time.monotonic()-started,cleanup_signals=signals,
        stdout_eof=complete,stderr_eof=complete,output_complete=complete,
        original_partial_streams_preserved=not complete,complete_exception=failure,
        stdout=stdout_record,stderr=stderr_record,shared_address_space_partition=partition,
        parent_limits_restored=resource.getrlimit(resource.RLIMIT_AS)==prior_limits,
        remaining_aggregate_seconds=deadline-time.monotonic())
    terminal_record=save(out/'terminal.json',terminal)
    need(complete and not timed_out and failure is None and process is not None and process.returncode==0,
         'complete unchanged original single bind process')
    need(stdout==b'PASS_COMPLETE_SOURCE_DERIVED_NOALIAS3485_COLD_BINDING\n' and stderr==b'',
         'whole original success output and empty complete stderr')
    need(read(python.resolve(strict=True),PYTHON,0o755)[1]==python_before,'whole source interpreter unchanged')
    remaining(deadline)
    return dict(label=label,request=read(out/'request.json')[1],terminal=terminal_record,
                complete_terminal=terminal,original_binding_result=stream_record(output))


def compare_original(M,K,first,second,left,right):
    PROFILE_NAME=M.PROFILE_NAME
    exact_int=M.exact_int
    top = K.parse_json(K.read(first / "build.json")[0])
    prepared = Path(top["prepared_source_root"])
    path = prepared / "source/repository/tools/current_runtime/linker_image16_v1/application_reader.py"
    K.need(K.pin(K.read(path)[0])["sha256"] == "f91c93b10c2456c5d48a1d82a5aaa09617f0da1e92c9a3a4a0bbfd80d4c6b6a2", "whole unchanged original pair derivation reader")
    reader = K.load(path, "e891_original_complete_pair_reader")
    reader.PROFILES[PROFILE_NAME] = dict(functions=3485, units=30, prefix="hiafactory3485noalias", source=K.SOURCE["sha256"], linker=K.LINKER)
    original, inverse = reader.reader(PROFILE_NAME)
    compared = original.check(first / "native", second / "native", 3485, "hiafactory3485noalias")
    exact_int(K, compared["compared_files"], 96, "all original96 complete artifacts")
    K.need(compared["actual_artifacts_compared_byte_for_byte"] is True and compared["shared_artifact_inodes_rejected"] is True, "complete bytes and distinct actual file identities")
    K.need(compared["native_sha256"] == left["native_sha256"] == right["native_sha256"], "both independent actual native images equal")
    return compared,inverse

def original_value(K,row,canonical=False):
    raw,actual=read(Path(row['path']))
    need(same(actual,row),'every complete original reader result and physical identity')
    value=K.parse_json(raw)
    need(type(value) is dict and value['status']=='PASS_COMPLETE_SOURCE_DERIVED_NOALIAS3485_COLD_BINDING',
         'complete original binding result')
    if canonical:need(K.json_bytes(value)==raw,'unchanged K.save canonical JSON bytes, with every field retained')
    return value

def source_arguments(args):
    return {key:str(value) if isinstance(value,Path) else value for key,value in vars(args).items()}

def original_pair_values(K,left,right,inverse,compared):
    return {"schema": "heptatorch.noalias3485.double-cold.v1", "status": "PASS_COMPLETE_SOURCE_DERIVED_NOALIAS3485_DOUBLE_COLD_ONLY", "profile": K.PROFILE, "first": left, "second": right, "whole_original_pair_reader_inverse": inverse, "complete_original_pair_result": compared, "source": K.SOURCE, "native_sha256": compared["native_sha256"], "historical_parent_binding_executed": False, "historical_qualification_transferred": False, "runtime_qualified": False, "original876_35_F64_qualified": False, "full_argument_domain_qualification": False}

def execute(args,directory,started,deadline):
    own_before,inverse_proof=bootstrap(args.expected_reader_lock_sha256)
    first,second=args.build,args.second
    need(first!=second and not first.is_relative_to(second) and not second.is_relative_to(first),
         'two independent original cold roots')
    M,K,package,original_before=original_module(first,second,args.expected_lock_sha256)
    need(K.same(K.SOURCE,SOURCE),'the complete fixed noalias3485 source')
    before_limit=resource.getrlimit(resource.RLIMIT_AS)
    need(before_limit[1]==resource.RLIM_INFINITY or before_limit[1]>=TOTAL_ADDRESS_BYTES,'original4GiB is available')
    resource.setrlimit(resource.RLIMIT_AS,(TOTAL_ADDRESS_BYTES,TOTAL_ADDRESS_BYTES))
    os.sched_setaffinity(0,{min(os.sched_getaffinity(0))})
    plan=dict(schema='heptatorch.noalias3485.four-isolated-original-bindings-plan.v2',
        arguments=source_arguments(args),original_binding_program=read(package/'binding.py',OLD_BINDING)[1],
        original_consumer_package=str(package),original_consumer_lock_sha256=OLD_LOCK,
        original_binding_function_and_all_source_predicates_unchanged=True,
        original_pair_function_executed=False,original_child_cli_calls=4,
        order=['first-before','second-before','original96-comparison','first-after','second-after'],
        aggregate_timeout_seconds=TOTAL_SECONDS,aggregate_address_space_bytes=TOTAL_ADDRESS_BYTES,
        aggregate_cpu_count=1,deadline_includes_consumer_admission=True,
        total_budget_is_not_four_independent_1200_second_budgets=True,
        original_reader_inverse=inverse_proof,reader_inputs_before=own_before,
        complete_original_consumer_inputs_before=original_before)
    save(directory/'plan.json',plan)
    stages=[]
    stages.append(run_one(M,K,package,args,0,'first-before',directory,deadline))
    stages.append(run_one(M,K,package,args,1,'second-before',directory,deadline))
    left=original_summary(stages[0]['original_binding_result'])
    right=original_summary(stages[1]['original_binding_result'])
    remaining(deadline)
    comparison_start=time.monotonic()
    compared,original_inverse=compare_original(M,K,first,second,left,right)
    comparison_seconds=time.monotonic()-comparison_start
    comparison_record=save(directory/'complete-original96-comparison.json',compared)
    original_inverse_record=save(directory/'complete-original96-reader-inverse.json',original_inverse)
    del left,right
    gc.collect()
    remaining(deadline)
    stages.append(run_one(M,K,package,args,0,'first-after',directory,deadline))
    stages.append(run_one(M,K,package,args,1,'second-after',directory,deadline))
    equivalence=[complete_equal(Path(stages[a]['original_binding_result']['path']),
                               Path(stages[b]['original_binding_result']['path'])) for a,b in ((0,2),(1,3))]
    remaining(deadline)
    left=OriginalJSON(stages[0]['original_binding_result'])
    right=OriginalJSON(stages[1]['original_binding_result'])
    # The main result is the complete original return shape. The new source and
    # execution derivation is deliberately stored in the adjacent execution tree.
    result=original_pair_values(K,left,right,original_inverse,compared)
    remaining(deadline)
    pair_record=save_pair(args.output,result)
    del result,left,right
    gc.collect()
    remaining(deadline)
    _,original_after=K.bootstrap(package,OLD_LOCK)
    own_after,ending_inverse=bootstrap(args.expected_reader_lock_sha256)
    need(K.same(original_before,original_after) and same(own_before,own_after)
         and same(inverse_proof,ending_inverse),'all complete original and new reader inputs unchanged')
    for stage in stages:
        need(same(stream_record(Path(stage['original_binding_result']['path'])),stage['original_binding_result']),
             'each complete canonical original report unchanged after the full comparison')
    elapsed=time.monotonic()-started
    need(elapsed<=TOTAL_SECONDS,'the one original1200-second deadline, including complete serialization')
    execution=dict(schema='heptatorch.noalias3485.four-isolated-original-bindings-execution.v2',
        status='PASS_FOUR_UNCHANGED_ISOLATED_BINDINGS_AND_ORIGINAL96_COMPARISON_ONLY',
        plan=read(directory/'plan.json')[1],arguments=source_arguments(args),
        original_binding_program=plan['original_binding_program'],original_consumer_package=str(package),
        reader_inputs_before=own_before,reader_inputs_after=own_after,
        complete_original_consumer_inputs_before=original_before,complete_original_consumer_inputs_after=original_after,
        original_reader_inverse=inverse_proof,original_single_bind_processes=stages,
        original96_comparison=comparison_record,original96_comparison_seconds=comparison_seconds,
        original96_reader_inverse=original_inverse_record,
        canonical_report_byte_equalities=equivalence,main_pair_result=pair_record,
        aggregate_elapsed_seconds=elapsed,aggregate_timeout_seconds=TOTAL_SECONDS,
        aggregate_address_space_bytes=TOTAL_ADDRESS_BYTES,aggregate_cpu_count=1,
        original_pair_function_executed=False,original_bind_function_called_in_parent=False,
        original_bind_cli_calls=4,original_binding_source_changed=False,
        permanent_audit_hooks_removed=False,source_hooks_confined_to_four_finished_children=True,
        every_original_result_field_retained=True,all_96_actual_artifacts_and_independent_inodes_compared=True,
        compiler_executed=False,native_execution_performed=False,Torch_executed=False,
        numerical_qualification_transferred=False,original35_numerically_qualified=False,
        original_605d_timeout_not_relabelled=True)
    execution_record=save(directory/'report.json',execution)
    completed=time.monotonic()-started
    need(completed<=TOTAL_SECONDS,'complete execution report serialization and readback remain inside the same1200seconds')
    save(directory/'completion.json',dict(schema='heptatorch.noalias3485.isolated-pair-completion.v2',
        complete_execution_report=execution_record,
        measured_after_complete_execution_report_seconds=completed,
        aggregate_timeout_seconds=TOTAL_SECONDS,
        final_success_requires_deadline_after_this_complete_record=True))
    remaining(deadline)
    return pair_record

def checked_stage(stage,expected_label,expected_argv,expected_cwd,deadline_seconds):
    need(stage['label']==expected_label,'all four original reader roles in order')
    request_raw,request_row=read(Path(stage['request']['path']))
    terminal_raw,terminal_row=read(Path(stage['terminal']['path']))
    need(same(request_row,stage['request']) and same(terminal_row,stage['terminal']),
         'complete actual request and terminal physical identities')
    request,terminal=parse(request_raw),parse(terminal_raw)
    need(same(terminal,stage['complete_terminal']) and request['argv']==expected_argv
         and request['cwd']==str(expected_cwd) and request['original_source_consumer_lock_sha256']==OLD_LOCK,
         'complete original child terminal and unmodified original CLI arguments')
    for value in (request['aggregate_timeout_seconds'],request['cleanup_reserve_seconds'],
                  request['original_total_cpu_count']):need(type(value) is int,'strict integer original budgets')
    need(request['aggregate_timeout_seconds']==TOTAL_SECONDS and request['cleanup_reserve_seconds']==CLEANUP_SECONDS
         and request['original_total_cpu_count']==1 and request['original_single_bind_cli_unchanged'] is True
         and request['child_inherits_parent_process_group'] is True,'one unchanged aggregate budget and original CLI')
    need(type(request['remaining_seconds_at_launch']) in (int,float)
         and math.isfinite(request['remaining_seconds_at_launch'])
         and 0<request['remaining_seconds_at_launch']<=deadline_seconds-CLEANUP_SECONDS,
         'every actual child receives only the remaining global time')
    partition=request['shared_address_space_partition']
    need(set(partition)=={'total_address_space_bytes','parent_observed_virtual_bytes',
                         'parent_temporary_address_space_bytes','child_address_space_bytes'}
         and all(type(x) is int and x>0 for x in partition.values()),'complete strict shared memory accounting')
    need(partition['total_address_space_bytes']==TOTAL_ADDRESS_BYTES
         and partition['parent_temporary_address_space_bytes']+partition['child_address_space_bytes']==TOTAL_ADDRESS_BYTES
         and partition['parent_observed_virtual_bytes']<=partition['parent_temporary_address_space_bytes']
         and same(partition,terminal['shared_address_space_partition']),
         'parent and child address-space ceilings together cannot exceed original4GiB')
    need(type(terminal['returncode']) is int and terminal['returncode']==0
         and type(terminal['pid']) is int and terminal['pid']>0
         and terminal['timed_out'] is False and terminal['stdout_eof'] is True
         and terminal['stderr_eof'] is True and terminal['output_complete'] is True
         and terminal['original_partial_streams_preserved'] is False
         and terminal['complete_exception'] is None and terminal['cleanup_signals']==[]
         and terminal['parent_limits_restored'] is True,'complete successful original child, without cleanup inference')
    need(type(terminal['remaining_aggregate_seconds']) in (int,float)
         and math.isfinite(terminal['remaining_aggregate_seconds'])
         and 0<terminal['remaining_aggregate_seconds']<=TOTAL_SECONDS,'child finished within the single global deadline')
    need(type(terminal['elapsed_seconds']) in (int,float) and math.isfinite(terminal['elapsed_seconds'])
         and 0<=terminal['elapsed_seconds']<=TOTAL_SECONDS,'finite actual child elapsed time inside the aggregate budget')
    need(terminal['remaining_aggregate_seconds']<=request['remaining_seconds_at_launch']+CLEANUP_SECONDS
         and terminal['elapsed_seconds']+terminal['remaining_aggregate_seconds']
             <=request['remaining_seconds_at_launch']+CLEANUP_SECONDS,
         'actual child duration and terminal remaining time use the same aggregate clock')
    stdout,stdout_row=read(Path(terminal['stdout']['path']));stderr,stderr_row=read(Path(terminal['stderr']['path']))
    need(same(stdout_row,terminal['stdout']) and same(stderr_row,terminal['stderr'])
         and stdout==b'PASS_COMPLETE_SOURCE_DERIVED_NOALIAS3485_COLD_BINDING\n' and stderr==b'',
         'every complete original raw stdout and stderr byte')
    report=stream_record(Path(stage['original_binding_result']['path']))
    need(same(report,stage['original_binding_result']),'every complete original binding report byte and physical identity')
    return dict(request=request_row,terminal=terminal_row,stdout=stdout_row,stderr=stderr_row,
                complete_original_binding_result=report,pid=terminal['pid'],actual_resource_partition=partition,
                launch_remaining_seconds=request['remaining_seconds_at_launch'],
                finish_remaining_seconds=terminal['remaining_aggregate_seconds'],
                actual_elapsed_seconds=terminal['elapsed_seconds'])

def checked_plan_budgets(plan):
    expected={'aggregate_timeout_seconds':TOTAL_SECONDS,'aggregate_address_space_bytes':TOTAL_ADDRESS_BYTES,
              'aggregate_cpu_count':1}
    for name,value in expected.items():
        need(type(plan[name]) is int and plan[name]==value,'strict unchanged complete plan budget: '+name)
    return expected

def verify_execution(pair_output,expected_reader_lock_sha256,bind=None):
    """Read every saved original byte; never load a full source reader or spawn."""
    pair_output=Path(pair_output);directory=pair_output.with_name(pair_output.name+'.execution')
    records,inverse=bootstrap(expected_reader_lock_sha256)
    report_raw,report_row=read(directory/'report.json');report=parse(report_raw)
    need(report['schema']=='heptatorch.noalias3485.four-isolated-original-bindings-execution.v2'
         and report['status']=='PASS_FOUR_UNCHANGED_ISOLATED_BINDINGS_AND_ORIGINAL96_COMPARISON_ONLY',
         'actual complete new reader execution')
    need(same(records,report['reader_inputs_before']) and same(records,report['reader_inputs_after'])
         and same(inverse,report['original_reader_inverse']),'complete new reader source and original inverse')
    plan_raw,plan_row=read(directory/'plan.json');plan=parse(plan_raw)
    need(same(plan_row,report['plan']) and same(plan['arguments'],report['arguments'])
         and plan['order']==['first-before','second-before','original96-comparison','first-after','second-after'],
         'complete actual execution plan and original evaluation order')
    need(plan['schema']=='heptatorch.noalias3485.four-isolated-original-bindings-plan.v2'
         and plan['original_pair_function_executed'] is False
         and plan['original_binding_function_and_all_source_predicates_unchanged'] is True
         and plan['deadline_includes_consumer_admission'] is True
         and plan['total_budget_is_not_four_independent_1200_second_budgets'] is True
         and type(plan['original_child_cli_calls']) is int and plan['original_child_cli_calls']==4
         and same(plan['reader_inputs_before'],records)
         and same(plan['original_reader_inverse'],inverse),'complete fixed explicit execution plan semantics')
    checked_plan_budgets(plan)
    args=types.SimpleNamespace(**{k:Path(v) if k in ('build','second','source_package','output') else v
                                 for k,v in report['arguments'].items()})
    need(args.output==pair_output and args.expected_reader_lock_sha256==expected_reader_lock_sha256
         and args.expected_lock_sha256==OLD_LOCK,'exact original and new CLI lock roles')
    M,K,package,original=original_module(args.build,args.second,OLD_LOCK)
    need(plan['original_consumer_package']==str(package)==report['original_consumer_package']
         and plan['original_consumer_lock_sha256']==OLD_LOCK
         and same(plan['original_binding_program'],report['original_binding_program'])
         and same(read(package/'binding.py',OLD_BINDING)[1],plan['original_binding_program'])
         and same(plan['complete_original_consumer_inputs_before'],original),
         'complete unchanged original physical source and fixed plan roles')
    need(K.same(original,report['complete_original_consumer_inputs_before'])
         and K.same(original,report['complete_original_consumer_inputs_after']),
         'all complete original66 source files and physical identities unchanged')
    need(report['original_pair_function_executed'] is False and report['original_bind_function_called_in_parent'] is False
         and report['original_binding_source_changed'] is False and report['permanent_audit_hooks_removed'] is False
         and report['source_hooks_confined_to_four_finished_children'] is True
         and report['every_original_result_field_retained'] is True
         and report['all_96_actual_artifacts_and_independent_inodes_compared'] is True,
         'explicit source-owned isolated reading, without changing original predicates or hooks')
    for name in ('compiler_executed','native_execution_performed','Torch_executed',
                 'numerical_qualification_transferred','original35_numerically_qualified'):
        need(report[name] is False,'no numerical or historical transfer')
    need(type(report['original_bind_cli_calls']) is int and report['original_bind_cli_calls']==4
         and type(report['aggregate_timeout_seconds']) is int and report['aggregate_timeout_seconds']==TOTAL_SECONDS
         and type(report['aggregate_address_space_bytes']) is int and report['aggregate_address_space_bytes']==TOTAL_ADDRESS_BYTES
         and type(report['aggregate_cpu_count']) is int and report['aggregate_cpu_count']==1,
         'all four actual processes under one original total budget')
    need(type(report['aggregate_elapsed_seconds']) in (int,float) and math.isfinite(report['aggregate_elapsed_seconds'])
         and 0<=report['aggregate_elapsed_seconds']<=TOTAL_SECONDS,'actual complete aggregate elapsed time')
    need(len(report['original_single_bind_processes'])==4,'exact complete original child population')
    checked=[]
    for i,label in enumerate(('first-before','second-before','first-after','second-after')):
        which=i%2;root=args.build if which==0 else args.second
        parent=args.expected_source_report_sha256 if which==0 else args.expected_second_source_report_sha256
        successor=args.expected_successor_report_sha256 if which==0 else args.expected_second_successor_report_sha256
        stage=report['original_single_bind_processes'][i]
        request=parse(read(Path(stage['request']['path']))[0])
        python=request['argv'][0];_,python_record=read(Path(python).resolve(strict=True),PYTHON,0o755)
        need(same(python_record,request['actual_python']),'actual original source interpreter')
        argv=[python,'-I','-S','-B',str(package/'binding.py'),'--build',str(root),'--source-package',str(args.source_package),
              '--expected-source-report-sha256',parent,'--expected-successor-report-sha256',successor,
              '--expected-lock-sha256',OLD_LOCK,'--output',str(directory/label/'binding.json')]
        need(Path(stage['request']['path'])==directory/label/'request.json'
             and Path(stage['terminal']['path'])==directory/label/'terminal.json'
             and Path(stage['original_binding_result']['path'])==directory/label/'binding.json',
             'every exact original child evidence path')
        terminal=stage['complete_terminal']
        need(Path(terminal['stdout']['path'])==directory/label/'stdout'
             and Path(terminal['stderr']['path'])==directory/label/'stderr','exact whole original stream roles')
        checked.append(checked_stage(stage,label,argv,package,TOTAL_SECONDS))
    need(len({s['pid'] for s in checked})==4,'four distinct actual source-reader processes')
    for before,after in zip(checked,checked[1:]):
        need(after['launch_remaining_seconds']+CLEANUP_SECONDS<=before['finish_remaining_seconds'],
             'strict sequential children consume the same decreasing aggregate deadline')
    need(sum(s['actual_elapsed_seconds'] for s in checked)<=report['aggregate_elapsed_seconds'],
         'all four actual child durations are contained within the aggregate elapsed time')
    equalities=[complete_equal(Path(checked[a]['complete_original_binding_result']['path']),
                               Path(checked[b]['complete_original_binding_result']['path'])) for a,b in ((0,2),(1,3))]
    need(same(equalities,report['canonical_report_byte_equalities']),'both complete actual canonical byte comparisons')
    comparison_raw,comparison_row=read(directory/'complete-original96-comparison.json')
    comparison=parse(comparison_raw)
    need(same(comparison_row,report['original96_comparison']) and type(comparison['compared_files']) is int
         and comparison['compared_files']==96 and comparison['actual_artifacts_compared_byte_for_byte'] is True
         and comparison['shared_artifact_inodes_rejected'] is True,'the complete original96 actual artifact predicate result')
    inverse_raw,inverse_row=read(directory/'complete-original96-reader-inverse.json')
    original_inverse=parse(inverse_raw)
    need(same(inverse_row,report['original96_reader_inverse']),'the complete original96 reader inverse')
    top=K.parse_json(K.read(args.build/'build.json')[0]);prepared=Path(top['prepared_source_root'])
    application=prepared/'source/repository/tools/current_runtime/linker_image16_v1/application_reader.py'
    need(K.pin(K.read(application)[0])['sha256']=='f91c93b10c2456c5d48a1d82a5aaa09617f0da1e92c9a3a4a0bbfd80d4c6b6a2',
         'entire unchanged original application reader source')
    R=K.load(application,'noalias3485_actual_pair_inverse_readback')
    R.PROFILES[M.PROFILE_NAME]=dict(functions=3485,units=30,prefix='hiafactory3485noalias',source=K.SOURCE['sha256'],linker=K.LINKER)
    _,expected_inverse=R.reader(M.PROFILE_NAME)
    need(K.same(original_inverse,expected_inverse),'whole original reader inverse freshly reconstructed without execution')
    summaries=[original_summary(row['complete_original_binding_result']) for row in checked[:2]]
    need(comparison['native_sha256']==summaries[0]['native_sha256']==summaries[1]['native_sha256'],
         'complete original96 comparison and both actual whole binding images agree')
    values=original_pair_values(K,OriginalJSON(checked[0]['complete_original_binding_result']),
        OriginalJSON(checked[1]['complete_original_binding_result']),original_inverse,comparison)
    pair_record=complete_render_equal(pair_output,values)
    need(same(pair_record,report['main_pair_result']),'the complete main original result bytes and physical identity')
    completion_raw,completion_row=read(directory/'completion.json');completion=parse(completion_raw)
    need(set(completion)=={'schema','complete_execution_report','measured_after_complete_execution_report_seconds',
                          'aggregate_timeout_seconds','final_success_requires_deadline_after_this_complete_record'}
         and completion['schema']=='heptatorch.noalias3485.isolated-pair-completion.v2'
         and same(completion['complete_execution_report'],report_row)
         and type(completion['aggregate_timeout_seconds']) is int and completion['aggregate_timeout_seconds']==TOTAL_SECONDS
         and completion['final_success_requires_deadline_after_this_complete_record'] is True,
         'complete actual final execution record with unchanged overall deadline')
    completed=completion['measured_after_complete_execution_report_seconds']
    need(type(completed) in (int,float) and math.isfinite(completed)
         and report['aggregate_elapsed_seconds']<=completed<=TOTAL_SECONDS,
         'entire execution metadata serialization and readback included within the one original deadline')
    small=dict(records);small[str(directory/'report.json')]=report_row;small[str(directory/'plan.json')]=plan_row
    small[str(directory/'complete-original96-comparison.json')]=comparison_row
    small[str(directory/'complete-original96-reader-inverse.json')]=inverse_row
    small[str(directory/'completion.json')]=completion_row
    for row in checked:
        for key in ('request','terminal','stdout','stderr'):small[row[key]['path']]=row[key]
    if bind is not None:
        need(callable(bind),'explicit small-input binding callback')
        for path,row in small.items():
            raw,_=read(Path(path));need(bind(Path(path),row['sha256'])==raw,'complete small source/sidecar input binding')
    ending,_=bootstrap(expected_reader_lock_sha256)
    _,original_ending=K.bootstrap(package,OLD_LOCK)
    need(same(ending,records) and K.same(original_ending,original)
         and read(directory/'report.json')[0]==report_raw,'all complete source and execution metadata unchanged')
    for path,row in small.items():need(same(read(Path(path))[1],row),'every complete small input unchanged after the readback callback')
    for stage in checked:
        row=stage['complete_original_binding_result']
        need(same(stream_record(Path(row['path'])),row),'every complete original report unchanged after readback')
    need(same(stream_record(pair_output),pair_record),'complete main pair unchanged after readback')
    return dict(schema='heptatorch.noalias3485.isolated-pair-execution-readback.v2',
        status='PASS_COMPLETE_FOUR_ISOLATED_ORIGINAL_BINDINGS_READBACK_ONLY',
        main_pair_result=pair_record,complete_execution_report=report_row,complete_completion_record=completion_row,
        complete_original_processes=checked,complete_canonical_byte_comparisons=equalities,
        complete_original96_result=comparison,
        complete_original96_reader_inverse=original_inverse,
        complete_reader_inputs=records,complete_original_consumer_inputs=original,
        complete_small_inputs=small,original_pair_function_executed=False,
        binding_reader_reexecuted=False,subprocess_launched=False,permanent_audit_hook_installed=False,
        compiler_executed=False,native_execution_performed=False,Torch_executed=False)

def arguments():
    parser=argparse.ArgumentParser(description=__doc__,allow_abbrev=False)
    for name in ('build','second','source-package','output'):parser.add_argument('--'+name,type=Path,required=True)
    for name in ('expected-source-report-sha256','expected-successor-report-sha256','expected-lock-sha256',
                 'expected-second-source-report-sha256','expected-second-successor-report-sha256',
                 'expected-reader-lock-sha256'):parser.add_argument('--'+name,required=True)
    return parser.parse_args()

def main():
    started=time.monotonic();deadline=started+TOTAL_SECONDS;args=arguments()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
         and sys.implementation.name=='cpython' and sys.version_info[:3]==(3,12,16),
         'the unchanged exact isolated source interpreter')
    for name,value in vars(args).items():
        if name.startswith('expected_'):need(re.fullmatch('[0-9a-f]{64}',value) is not None,'explicit complete digest')
    for p in (args.build,args.second,args.source_package):
        need(p.is_absolute() and p.resolve(strict=True)==p and p.is_dir(),'canonical original input directory')
    output=args.output;directory=output.with_name(output.name+'.execution')
    need(output.is_absolute() and output.parent.resolve(strict=True)==output.parent
         and not output.exists() and not output.is_symlink() and not directory.exists() and not directory.is_symlink()
         and all(not output.is_relative_to(p) and not directory.is_relative_to(p)
                 for p in (args.build,args.second,args.source_package,HERE)),
         'new independent main result and execution tree')
    os.umask(0o022);directory.mkdir(mode=0o755)
    try:execute(args,directory,started,deadline)
    except BaseException:
        if not (directory/'report.json').exists():
            save(directory/'report.json',dict(schema='heptatorch.noalias3485.four-isolated-original-bindings-execution.v2',
                status='FAIL_FOUR_ISOLATED_ORIGINAL_BINDINGS',complete_traceback=traceback.format_exc(),
                original_pair_function_executed=False,aggregate_timeout_seconds=TOTAL_SECONDS,
                aggregate_address_space_bytes=TOTAL_ADDRESS_BYTES,aggregate_elapsed_seconds=time.monotonic()-started,
                compiler_executed=False,native_execution_performed=False,Torch_executed=False,
                numerical_qualification_transferred=False))
        raise
    print('PASS_COMPLETE_SOURCE_DERIVED_NOALIAS3485_DOUBLE_COLD_ONLY',flush=True)
    return 0
