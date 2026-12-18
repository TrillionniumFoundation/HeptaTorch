"""One complete binding with explicit whole-source nested and dense cache derivations."""
import argparse,hashlib,json,os,re,stat,sys,time,traceback,types
from pathlib import Path
HERE=Path(__file__).resolve().parent
FILES={'README.md','adapter.py','basis-binding.py','basis-custody.py','basis-nested-reader/inputs.json','basis-nested-reader/optimized_bind.py','basis-nested/compose3476.py','basis-nested/e891-common.py','basis-nested/e891-source.py','basis-nested/factory-common.py','basis-nested/factory-consumer-source.py','basis-nested/final-common.py','basis-nested/final-source.py','basis-nested/parent-common.py','basis-nested/parent-compose.py','basis-nested/parent-custody.py','basis-nested/parent-source-binding.py','basis-optimized/adapter.py','basis-optimized/basis-binding.py','basis-optimized/basis-custody.py','basis-optimized/basis-source.py','basis-optimized/custody_read_once.py','basis-optimized/inputs.json','basis-optimized/optimized_bind.py','basis-optimized/retained_graphs.py','basis-source.py','complete-consumer-inverse.json','complete_context.py','complete_integration.py','composition_controls.py','consumer-inverse.json','custody_read_once.py','dense/README.md','dense/basis/cold-custody.py','dense/basis/dense-parser.py','dense/basis/dense-partition.py','dense/basis/parent-common.py','dense/basis/parent-custody.py','dense/basis/support-e891.py','dense/basis/support-factory.py','dense/basis/support-noalias.py','dense/basis/support-original.py','dense/capability.py','dense/controls.py','dense/dense-cache/cache.py','dense/dense-cache/controls.py','dense/dense-cache/derive.py','dense/dense-cache/fixtures.py','dense/derive.py','dense/fixed-provenance.json','dense/inputs.json','dense/loader-rules.json','dense/prior/cold-custody-read-once.py','dense/prior/cold-pin.py','dense/prior/parent-custody-read-once.py','dense/prior/parent-pin.py','dense/provenance/capsule-manifest.json','dense/provenance/nested-context-95f6053.py','dense/provenance/original-dense-parser.py','dense/provenance/original-partition.py','dense/provenance/partition-inverse.json','dense/provenance/support-e891-producer.py','dense/provenance/support-factory-producer.py','dense/provenance/support-literal-inverses.json','dense/provenance/support-noalias-producer.py','dense/source.py','dense_readback.py','integration.py','nested-loader-rules.json','nested_context.py','nested_derivation.py','optimized_bind.py','parent-pin/README.md','parent-pin/basis-original-custody.py','parent-pin/basis-original-derive.py','parent-pin/basis-parent-custody.py','parent-pin/controls.py','parent-pin/derive.py','parent-pin/inputs.json','parent-pin/prepare.py','parser/README.md','parser/basis/guard_relations.py','parser/basis/join3470.py','parser/cache.py','parser/controls.py','parser/derive.py','parser/inputs.json','parser/source.py','retained_graphs.py'}
FIELDS=('st_dev','st_ino','st_mode','st_size','st_nlink','st_mtime_ns','st_ctime_ns')
BINDING={'bytes':25830,'sha256':'0c9e4175bd008f1f5d41e951856cae0cb62e13931773378b2e2bfb03ce8bf39a'}
CUSTODY={'bytes':10024,'sha256':'de22210b15363e479b65242bcc471a7c73915b6e341a4d40b2b076db373f7e45'}
def need(ok,message):
    if not ok:raise AssertionError('explicit optimized full bind: '+message)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def identity(path):
    need(path.is_absolute() and path.resolve(strict=True)==path,'canonical original or explicit source path')
    value=path.lstat();need(stat.S_ISREG(value.st_mode) and value.st_nlink==1,'ordinary independent file')
    return {name:getattr(value,name) for name in FIELDS}
def read(path,expected=None):
    before=identity(path);need(stat.S_IMODE(before['st_mode'])==0o644,'exact source/report mode')
    with path.open('rb') as stream:
        need({name:getattr(os.fstat(stream.fileno()),name) for name in FIELDS}==before,'opened original identity')
        raw=stream.read()
        need({name:getattr(os.fstat(stream.fileno()),name) for name in FIELDS}==before,'whole opened file unchanged')
    need(identity(path)==before and len(raw)==before['st_size'],'whole original file stable')
    record=dict(path=str(path),**pin(raw),mode=0o644,physical_identity=before)
    if expected is not None:need({n:record[n] for n in ('bytes','sha256')}=={n:expected[n] for n in ('bytes','sha256')},'complete fixed source bytes')
    return raw,record
def parse(raw):
    def pairs(items):
        result={}
        for key,value in items:need(key not in result,'no duplicate JSON keys');result[key]=value
        return result
    def constant(value):raise AssertionError('nonfinite JSON constant: '+value)
    return json.loads(raw,object_pairs_hook=pairs,parse_constant=constant)
def canonical(value):return json.dumps(value,sort_keys=True,separators=(',',':'),allow_nan=False)
def save(path,value):
    raw=value if type(value) is bytes else (json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
    need(not path.exists() and not path.is_symlink(),'fresh independent evidence output')
    with path.open('xb') as stream:stream.write(raw)
    path.chmod(0o644)
    actual,row=read(path,pin(raw));need(actual==raw,'whole evidence output bytes');return row
def load(raw,path,name):
    module=types.ModuleType(name);module.__file__=str(path)
    exec(compile(raw,str(path),'exec',dont_inherit=True,optimize=0),module.__dict__)
    return module
def whole_inverse(candidate,original,proof,label):
    need(pin(candidate)==proof['candidate'] and pin(original)==proof['basis'],'complete source endpoints: '+label)
    current=candidate
    for edit in reversed(proof['edits']):
        offset=edit['offset'];before=edit['before'].encode();after=edit['after'].encode()
        need(type(offset) is int and offset>=0 and current[offset:offset+len(after)]==after,
             'whole current inverse span: '+label)
        current=current[:offset]+before+current[offset+len(after):]
    need(current==original,'every original source byte restored: '+label)

def closed_population(names):
    population=list(HERE.rglob('*'))
    wanted_dirs={str(p) for name in names for p in Path(name).parents if str(p)!='.'}
    need(all(not p.is_symlink() and (stat.S_ISREG(p.lstat().st_mode) or stat.S_ISDIR(p.lstat().st_mode))
             for p in population),'every declared source population member is an ordinary file or directory')
    need({p.relative_to(HERE).as_posix() for p in population if p.is_file()}==set(names)
         and {p.relative_to(HERE).as_posix() for p in population if p.is_dir()}==wanted_dirs,
         'exact complete file and directory population')

def retained_sources(sources):
    old=sources['basis-nested-reader/inputs.json']
    need(pin(old)['sha256']=='40e664b9930f570a3871be4d413f50e4fc3f02aea18b4f88df908293a6e80c56',
         'complete immutable earlier48 source lock')
    previous=parse(old)
    need(len(previous['files'])==47,'all prior48 source members')
    for name,row in previous['files'].items():
        mapped='basis-nested-reader/optimized_bind.py' if name=='optimized_bind.py' else name
        need(pin(sources[mapped])=={key:row[key] for key in ('bytes','sha256')}
             and type(row['mode']) is int and row['mode']==0o644,'whole retained previous source: '+name)
    proof=parse(sources['complete-consumer-inverse.json'])
    need(proof['schema']=='heptatorch.noalias3485.complete-cache-consumer-inverse.v1',
         'explicit complete new reader source derivation')
    whole_inverse(sources['optimized_bind.py'],sources['basis-nested-reader/optimized_bind.py'],proof['entry'],'entry')
    whole_inverse(sources['complete_integration.py'],sources['integration.py'],proof['integration'],'integration')
    return proof

def bootstrap(expected):
    raw,row=read(HERE/'inputs.json');need(pin(raw)['sha256']==expected,'caller-fixed complete optimization lock')
    lock=parse(raw);need(lock['schema']=='heptatorch.noalias3485.complete-cache-full-bind-inputs.v1' and set(lock['files'])==FILES,'complete separate source-owned optimization package')
    closed_population(FILES|{'inputs.json'})
    rows={'inputs.json':row};sources={}
    for name,want in lock['files'].items():sources[name],rows[name]=read(HERE/name,want)
    need(pin(sources['basis-binding.py'])==BINDING and pin(sources['basis-custody.py'])==CUSTODY,'whole original fixed reader bases')
    retained_sources(sources)
    return sources,rows

def stream_reference(path,expected_sha):
    before=identity(path)
    need(stat.S_IMODE(before['st_mode'])==0o644,'exact pre-existing reference mode')
    digest=hashlib.sha256();size=0
    with path.open('rb') as stream:
        need({n:getattr(os.fstat(stream.fileno()),n) for n in FIELDS}==before,'opened pre-existing original reference')
        while True:
            chunk=stream.read(1<<20)
            if not chunk:break
            digest.update(chunk);size+=len(chunk)
        need({n:getattr(os.fstat(stream.fileno()),n) for n in FIELDS}==before,'whole pre-existing reference stable')
    need(identity(path)==before and size==before['st_size'] and digest.hexdigest()==expected_sha,'full caller-pinned pre-existing reference')
    return dict(path=str(path),bytes=size,sha256=digest.hexdigest(),mode=0o644,physical_identity=before)

def reference_role(output,reference,expected_sha):
    if reference is None:
        need(expected_sha is None,'no unused reference digest');return None
    need(expected_sha is not None and reference!=output and not output.exists() and not output.is_symlink(),
         'reference exists independently before the new output is created')
    return stream_reference(reference,expected_sha)

def compare_reference(path,reference,expected_record):
    left,right=identity(path),identity(reference)
    need(str(reference)==expected_record['path'] and right==expected_record['physical_identity'],
         'same complete pre-existing reference identity')
    need((left['st_dev'],left['st_ino'])!=(right['st_dev'],right['st_ino']) and path!=reference,
         'new result and original reference are separate actual files')
    h1,h2=hashlib.sha256(),hashlib.sha256();count=0
    with path.open('rb') as a,reference.open('rb') as b:
        need({n:getattr(os.fstat(a.fileno()),n) for n in FIELDS}==left and {n:getattr(os.fstat(b.fileno()),n) for n in FIELDS}==right,'opened complete comparison originals')
        while True:
            x,y=a.read(1<<20),b.read(1<<20)
            need(x==y,'all original result bytes unchanged')
            if not x:break
            h1.update(x);h2.update(y);count+=len(x)
        need({n:getattr(os.fstat(a.fileno()),n) for n in FIELDS}==left and {n:getattr(os.fstat(b.fileno()),n) for n in FIELDS}==right,'whole comparison originals stable')
    need(identity(path)==left and identity(reference)==right and count==left['st_size']==right['st_size'],'complete final file identities')
    need(count==expected_record['bytes'] and h1.hexdigest()==h2.hexdigest()==expected_record['sha256'],'complete caller-pinned original result')
    return dict(bytes=count,sha256=h1.hexdigest(),reference_path=str(reference),reference_physical_identity=right,actual_physical_identity=left,all_bytes_equal=True)

def arguments():
    parser=argparse.ArgumentParser(description=__doc__,allow_abbrev=False)
    for name in ('original-package','build','source-package','output'):parser.add_argument('--'+name,type=Path,required=True)
    for name in ('expected-optimization-lock-sha256','expected-lock-sha256','expected-source-report-sha256','expected-successor-report-sha256'):
        parser.add_argument('--'+name,required=True)
    parser.add_argument('--original-result-reference',type=Path)
    parser.add_argument('--expected-original-result-sha256')
    return parser.parse_args()

def main():
    started=time.monotonic();args=arguments()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
         and sys.implementation.name=='cpython' and sys.version_info[:3]==(3,12,16),'exact original isolated CPython 3.12.16')
    for name,value in vars(args).items():
        if name.startswith('expected_') and value is not None:need(type(value) is str and re.fullmatch('[0-9a-f]{64}',value) is not None,'complete caller digest')
    for path in (args.original_package,args.build,args.source_package):
        need(path.is_absolute() and path.resolve(strict=True)==path and path.is_dir(),'canonical immutable original role')
    need((args.original_result_reference is None)==(args.expected_original_result_sha256 is None),'both original-reference roles or neither')
    sources,consumer_before=bootstrap(args.expected_optimization_lock_sha256)
    raw,binding_record=read(args.original_package/'binding.py',BINDING)
    custody_raw,custody_record=read(args.original_package/'custody.py',CUSTODY)
    need(raw==sources['basis-binding.py'] and custody_raw==sources['basis-custody.py'],'whole original on-disk source equals complete declared bases')
    K=load(custody_raw,args.original_package/'custody.py','unchanged_original_custody_admission')
    _,original_consumer_before=K.bootstrap(args.original_package,args.expected_lock_sha256)
    P=load(sources['custody_read_once.py'],HERE/'custody_read_once.py','explicit_pin_reuse_deriver')
    G=load(sources['retained_graphs.py'],HERE/'retained_graphs.py','explicit_local_graph_deriver')
    A=load(sources['adapter.py'],HERE/'adapter.py','explicit_complete_read_adapter')
    I=load(sources['complete_integration.py'],HERE/'complete_integration.py','explicit_complete_loader_integration')
    adapter,context,nested_before=I.prepare(sources,HERE,args,A,P,G,read,parse,load,need,pin)
    subject,executed,proof=adapter.binding_module(raw,args.original_package/'binding.py')
    source_derived,source_proof=context.candidates['final-source'],context.proofs['final-source']
    custody_derived=context.dense.candidates['cold-custody']
    custody_proof=context.dense.proofs['cold-custody']
    output=args.output;directory=output.with_name(output.name+'.optimization')
    need(output.is_absolute() and output.parent.resolve(strict=True)==output.parent
         and not output.exists() and not output.is_symlink() and not directory.exists() and not directory.is_symlink()
         and all(not output.is_relative_to(p) and not directory.is_relative_to(p) for p in (HERE,args.original_package,args.build,args.source_package)),
         'fresh explicit output outside every immutable original input')
    reference_before=reference_role(output,args.original_result_reference,args.expected_original_result_sha256)
    old_mask=os.umask(0o022);directory.mkdir(mode=0o755)
    original_argv=[str(args.original_package/'binding.py'),'--build',str(args.build),'--source-package',str(args.source_package),
                   '--expected-source-report-sha256',args.expected_source_report_sha256,
                   '--expected-successor-report-sha256',args.expected_successor_report_sha256,
                   '--expected-lock-sha256',args.expected_lock_sha256,'--output',str(output)]
    evidence=dict(schema='heptatorch.noalias3485.complete-cache-single-bind.v1',
        status='SOURCE_ADMISSION_ONLY_FULL_BIND_NOT_COMPLETED',consumer_inputs_before=consumer_before,
        original_consumer_inputs_before=original_consumer_before,original_binding_input=binding_record,
        original_custody_input=custody_record,original_argv=original_argv,
        whole_binding_derivation=proof,whole_source_verify_derivation=source_proof,whole_custody_derivation=custody_proof,
        original_nested_inputs_before=nested_before,initial_nested_derivations=context.report(),
        original_package_modified=False,complete_original_bind_body_executed=False,
        derived_reader_main_attempted=False,derived_reader_main_returned_normally=False,
        original_result_reference_before=reference_before,audit_hooks_removed=False,physical_reads_skipped=False,
        original_result_fields_changed=False,compiler_executed=False,native_executed=False,Torch_executed=False,
        pair_executed=False,runtime_qualified=False)
    save(directory/'request.json',dict(arguments={k:str(v) if isinstance(v,Path) else v for k,v in vars(args).items()},original_argv=original_argv))
    for name,value in [('executed-binding.py',executed),('executed-source.py',source_derived),('executed-custody.py',custody_derived),('source-admission.json',evidence)]:save(directory/name,value)
    for role,value in context.candidates.items():save(directory/('executed-nested-'+role+'.py'),value)
    for role,value in context.dense.candidates.items():save(directory/('executed-dense-'+role+'.py'),value)
    old_argv=sys.argv
    try:
        sys.argv=original_argv
        evidence['derived_reader_main_attempted']=True
        subject.main()
        evidence['derived_reader_main_returned_normally']=True
        need(len(adapter.source_proofs)==1 and adapter.custody_proofs,'all declared derivative execution paths observed')
        nested_after=I.recheck(nested_before,read,canonical,need)
        nested_actual=context.report(require_complete=True)
        if args.original_result_reference is not None:
            evidence['whole_original_result_comparison']=compare_reference(output,args.original_result_reference,reference_before)
        else:
            evidence['whole_original_result_comparison']=None
        _,consumer_after=bootstrap(args.expected_optimization_lock_sha256)
        _,original_consumer_after=K.bootstrap(args.original_package,args.expected_lock_sha256)
        need(canonical(consumer_before)==canonical(consumer_after) and canonical(original_consumer_before)==canonical(original_consumer_after),
             'every new source and all original consumer bytes/modes/physical identities unchanged')
        evidence.update(status='PASS_EXPLICIT_COMPLETE_CACHE_FULL_SINGLE_BIND_ONLY',consumer_inputs_after=consumer_after,
            original_nested_inputs_after=nested_after,actual_nested_source_execution=nested_actual,
            original_consumer_inputs_after=original_consumer_after,actual_source_derivations=adapter.source_proofs,
            actual_custody_derivations=adapter.custody_proofs,elapsed_seconds=time.monotonic()-started,
            complete_output=read(output)[1])
        save(directory/'report.json',evidence)
    except BaseException:
        evidence.update(status='FAIL_EXPLICIT_COMPLETE_CACHE_SINGLE_BIND',elapsed_seconds=time.monotonic()-started,complete_traceback=traceback.format_exc(),actual_nested_source_execution=context.report())
        if not (directory/'report.json').exists():save(directory/'report.json',evidence)
        raise
    finally:
        sys.argv=old_argv;os.umask(old_mask)
    return 0

if __name__=='__main__':raise SystemExit(main())
