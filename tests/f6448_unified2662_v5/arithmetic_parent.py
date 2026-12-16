"""Use the complete modern2541 actual reference in its original parent namespace."""
import hashlib,importlib,json,stat,sys,types
from pathlib import Path
import view_parent,physical_aliases
need,identity,encoded=view_parent.need,view_parent.identity,view_parent.encoded
CONFIG=Path('/data/heptatorch-26f138-f64-arithmetic-u64max2504-v1/preflight/public_f64_arithmetic/admission-config.json')
CONFIG_SHA='47da554f5cb3998ecbe760cfcc33bac7bc1a88dfb0a83dc39f84c42ea602df47'
ENTRY=Path('/data/heptatorch-26f138-f64-arithmetic-u64max2504-v1/source/tests/f64_arithmetic_unknown_successors_v1/entry.py')
ENTRY_SHA='0f4dde48ba03bc6f439a2d7b7ddb7447f9abef25c023d122d8c563792771954c'
REPOSITORY=Path('/data/heptatorch-26f138-public2541-v3/repository')
REFERENCE=CONFIG.parent/'execution-v1/reference'
EXECUTION=CONFIG.parent/'execution-v1/reference-execution'
REFERENCE_SHA='93de3f7c0101a8e3963c9526a144418f831d93e631237dfd8a10b72fbd8805b0'
PRIVATE=Path('/data/heptatorch-1b03-original35/private-v2')
MANIFEST=Path('/data/heptatorch-1b03-original35/private-copy-manifest-v2.json')

def process(directory,argv,inputs):
    request=json.loads(inputs.bind(directory/'request.json'))
    receipt=json.loads(inputs.bind(directory/'process.json'))
    need(request==dict(argv=argv,cwd=str(REPOSITORY),timeout_seconds=1200)
        and receipt==json.loads(inputs.bind(directory/'runner.json')) and receipt['argv']==argv,
        'complete unchanged actual producer request and process receipt')
    need(receipt['started'] and receipt['exit_code']==0 and receipt['stdout_EOF'] and receipt['stderr_EOF']
        and receipt['stderr_bytes']==0 and not receipt['forced_cleanup'] and not receipt.get('timed_out')
        and not receipt.get('error') and not receipt.get('execution_error') and not receipt['cleanup_errors']
        and not receipt['running_descendants_after_cleanup'] and not receipt['terminated_process_groups'],
        'complete actual producer success and both EOF')
    streams={}
    for channel in ('stdout','stderr'):
        raw=inputs.bind(directory/('runner.'+channel),receipt[channel+'_sha256'])
        need(len(raw)==receipt[channel+'_bytes'],'every complete actual producer stream byte');streams[channel]=raw
    return receipt,streams

def read(reference,execution,inputs):
    reference,execution=Path(reference).resolve(strict=True),Path(execution).resolve(strict=True)
    need(reference==REFERENCE and execution==EXECUTION,'the same actual2541 reference as common public2541')
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'all original isolated parent predicates enabled')
    config_raw=inputs.bind(CONFIG,CONFIG_SHA);cfg=json.loads(config_raw);entry_raw=inputs.bind(ENTRY,ENTRY_SHA)
    need(cfg['repository']==str(REPOSITORY) and cfg['arithmetic_family']=='public_f64_arithmetic'
        and cfg['reference_directory']==str(REFERENCE) and cfg['reference_execution']==str(EXECUTION)
        and cfg['private_prefix']==str(PRIVATE) and cfg['copied_manifest']==str(MANIFEST),
        'exact original actual producer source, private installation and reference paths')
    before=dict(sys.modules);old_path=sys.path[:];old_meta=sys.meta_path[:];old_cache=dict(sys.path_importer_cache)
    try:
        for name,value in tuple(sys.modules.items()):
            if view_parent.project_module(value):sys.modules.pop(name)
        sys.path[:]=[str(ENTRY.parent),str(REPOSITORY/'tests')]+[p for p in old_path if not view_parent.hepta_path(p)]
        sys.meta_path[:]=[finder for finder in old_meta if not view_parent.project_module(before.get(type(finder).__module__))]
        selected=types.ModuleType('f6448_modern2541_actual_parent');selected.__file__=str(ENTRY);sys.modules[selected.__name__]=selected
        exec(compile(entry_raw,str(ENTRY),'exec',dont_inherit=True,optimize=0),selected.__dict__)
        profile,driver,package,native=selected.install(CONFIG,'public_f64_arithmetic')
        need(profile.repository==REPOSITORY and profile.config_raw==config_raw and driver.ROOT==REPOSITORY,'unchanged actual parent ROOT and complete configuration')
        parent_inputs=driver.Inputs();profile.bind_producers(parent_inputs.bind)
        parent_inputs.bind(Path(sys.executable).resolve(strict=True))
        observed=driver.read_reference(reference,execution,parent_inputs)
        need(observed['report_sha256']==REFERENCE_SHA and observed['report']['cases']==len(observed['report']['rows'])==2541,
            'all2541 complete actual reference cases and blobs')
        python=str(PRIVATE/'bin/python3.12');script=REPOSITORY/'tests/public_f64_arithmetic/reference.py'
        reference_receipt,_=process(EXECUTION,[python,'-B',str(script),'--output',str(REFERENCE)],parent_inputs)
        need(reference_receipt['pid']==1454151 and observed['report']['actual_process']['pid']==1454151,'the actual original shared2541 process identity')
        custodian_path=REPOSITORY/'tests/rankn_float_copysign_v1/reference_environment.py'
        custodian_raw=parent_inputs.bind(custodian_path,'04e5f8c06065128f8900708a37ad68c7b027632e937e6ed9b3a1b83541c9d5c1')
        custodian=physical_aliases.private_alias_adapter()
        private=custodian.verify(PRIVATE,PRIVATE/'pytorch-reference-wheel.whl',MANIFEST,custodian_path)
        need(private['status']=='PASS_COMPLETE_PRIVATE_REFERENCE_INSTALLATION' and private['wheel_members']==12567
            and private['installation_files']==17482 and private['complete_wheel_member_bytes_and_modes_verified'],
            'entire original private installation and independent wheel anchor')
        parent_inputs.bind(MANIFEST);private_processes={};historical_raw=[]
        for alias in custodian.ALIASES:parent_inputs.bind(alias,custodian.WHEEL_SHA)
        for name,pin in physical_aliases.ALIAS4_FILES.items():parent_inputs.bind(physical_aliases.ALIAS4/name,pin['sha256'])
        for phase in ('before','after'):
            target=CONFIG.parent/'execution-v1'/('private-'+phase+'.json')
            old_raw=parent_inputs.bind(target);historical_raw.append(old_raw);historical=json.loads(old_raw)
            need(custodian.historical_equal(historical,private),'every original private custody result retained with the explicit current four-alias fact')
            argv=[python,'-I','-B',str(custodian_path),'--prefix',str(PRIVATE),'--wheel',str(PRIVATE/'pytorch-reference-wheel.whl'),
                '--copied-manifest',str(MANIFEST),'--output',str(target)]
            receipt,streams=process(CONFIG.parent/'execution-v1/processes'/('private-'+phase),argv,parent_inputs)
            need(json.loads(streams['stdout'])==historical,'complete actual private custodian stdout equals its unchanged historical result');private_processes[phase]=receipt
        need(historical_raw[0]==historical_raw[1],'whole actual private before/after reports remain byte-identical')
        installed={}
        for path in sorted(PRIVATE.rglob('*')):
            if path.is_dir():continue
            raw=parent_inputs.bind(path);installed[path.relative_to(PRIVATE).as_posix()]=dict(**identity(raw),mode=stat.S_IMODE(path.stat().st_mode))
        need(len(installed)==17482,'all17482 complete private input bytes bound')
        need(parent_inputs.recheck() in (None,[]),'all complete actual2541 parent inputs unchanged');records={path:dict(pin) for path,pin in parent_inputs.records.items()}
        result=dict(report=observed['report'],report_sha256=observed['report_sha256'])
        proof=dict(schema='heptatorch.f6448.modern2541.actual-parent-context.v1',reference_directory=str(reference),reference_execution=str(execution),
            reference_sha256=REFERENCE_SHA,actual_reference_pid=1454151,actual_parent_config=identity(config_raw),actual_parent_entry=identity(entry_raw),
            actual_producer_repository=str(REPOSITORY),complete_bound_inputs=len(records),complete_input_inventory=identity(encoded(records)),
            original_strict2541_reader_reexecuted=True,original_eleven_provenance_predicates_preserved=True,
            complete_private_installation=private,complete_private_input_inventory=identity(encoded(installed)),
            historical_complete_private_report=identity(historical_raw[0]),historical_single_link_truth_not_reclassified=True,
            actual_private_before_after_processes=private_processes,actual_reference_process=reference_receipt,
            shared_actual2541_reference_is_not_recomputed_or_copied=True,native_executed=False,Torch_executed=False,processes_executed=False)
    finally:
        sys.modules.clear();sys.modules.update(before);sys.path[:]=old_path;sys.meta_path[:]=old_meta
        sys.path_importer_cache.clear();sys.path_importer_cache.update(old_cache)
        need(len(sys.modules)==len(before) and all(sys.modules.get(name) is value for name,value in before.items())
            and sys.path==old_path and sys.meta_path==old_meta and sys.path_importer_cache==old_cache,'every previous module object and complete import state restored')
    for path,pin in records.items():
        raw=inputs.bind(path,pin['sha256']);need(len(raw)==pin['bytes'] and stat.S_IMODE(Path(path).stat().st_mode)==pin['mode'],'complete original2541 and private bytes bound in original48 inputs')
    def blob(item):
        need(set(item)=={'path','bytes','sha256'} and item['path']=='blobs/'+item['sha256']+'.bin','complete canonical original2541 blob')
        raw=inputs.bind(reference/item['path'],item['sha256']);need(len(raw)==item['bytes'],'entire actual2541 value');return raw
    result['blob']=blob;proof['all_prior_module_objects_restored']=True
    return result,proof

def bind_constructor(adapted):
    original=adapted.Successor.__init__
    def actual(repository,directory,execution,inputs):
        observed,proof=read(directory,execution,inputs)
        log=getattr(inputs,'_f6448_modern2541_context',None)
        need(log is None or log==proof,'the same complete actual2541 source context')
        inputs._f6448_modern2541_context=proof
        return observed
    current=types.FunctionType(original.__code__,dict(original.__globals__,_actual_arithmetic_reference=actual),original.__name__,original.__defaults__,original.__closure__)
    current.__kwdefaults__=original.__kwdefaults__
    need(current.__code__ is original.__code__ and current.__closure__==original.__closure__,'entire original2541 constructor code and closure preserved')
    selected=types.ModuleType('f6448_modern2541_constructor_binding');selected.__dict__.update(adapted.__dict__)
    selected.Successor=type('ActualModern2541Constructor',(adapted.Successor,),{'__init__':current})
    return selected

def replay_predecessor(here):
    here=Path(here);manifest=json.loads(view_parent.stable(here/'v2-source-inverse.json'));old=here/'predecessor-v2'
    need({p.relative_to(old).as_posix() for p in old.rglob('*') if p.is_file()}==set(manifest['files'])
        and len(manifest['files'])==66,'all66 complete v2 source files retained')
    for relative,row in manifest['files'].items():
        original=view_parent.stable(old/relative);current=view_parent.stable(here/relative)
        need(identity(original)==row['original'] and identity(current)==row['derived'],'whole source identities across explicit join adapter')
        text=original.decode()
        for edit in row['edits']:
            need(text.count(edit['before'])==edit['count'] and edit['after'] not in text,'one complete predecessor transition');text=text.replace(edit['before'],edit['after'])
        need(text.encode()==current,'complete current source derived from retained original')
        for edit in reversed(row['edits']):
            need(text.count(edit['after'])==edit['count'],'complete inverse source population');text=text.replace(edit['after'],edit['before'])
        need(text.encode()==original,'every v2 source byte recovered')
    for relative,pin in manifest['additions'].items():need(identity(view_parent.stable(here/relative))==pin,'entire new explicit source module')
    return dict(schema='heptatorch.f6448.common2662.shared-reference-source-recovery.v3',
        original_v2_files=66,every_original_v2_source_byte_recovered=True,source_inverse=identity(view_parent.stable(here/'v2-source-inverse.json')),
        original_constructor_code_and_numerical_Owner_resource_predicates_preserved=True,previous_run_PASS_transferred=False)
