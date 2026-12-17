"""Use the untouched original405 reader in its actual producer namespace."""
import importlib,json,stat,sys,types
from pathlib import Path
import view_parent
need,identity,encoded=view_parent.need,view_parent.identity,view_parent.encoded
REPOSITORY=Path('/data/heptatorch-26f138-typedrelu776-unified2662-v2/repository')
RUN=REPOSITORY/'tests/wide_neg/run.py'
RUN_SHA='2ea0b003bdc371446da8efee479fb1b501808410fe9e48de8232babcbd4ad35f'
REFERENCE=Path('/data/heptatorch-26f138-negation-unified2662-v1/preflight/wide_neg/execution-v1/reference')
EXECUTION=REFERENCE.parent/'processes/actual-negation-reference'
REFERENCE_SHA='6d343434a4ced70bc4bc41455e08d3721b9ecb789b874908b50ef765d2f894fd'
PROCESS_SHA='f1b43795c625bdc3178fe2da4fb7e861fb01d9a6874865276ba942d047dd0a7d'
REQUEST_SHA='d6ad86ab255bda1ffe083ecd02702010d32b09537e6658e6574ce638500748fc'
PYTHON='/data/heptatorch-1b03-f64-reference-official-numpy-v1/private/bin/python3.12'
def read(reference,execution,inputs):
    reference,execution=Path(reference).resolve(strict=True),Path(execution).resolve(strict=True)
    need(reference==REFERENCE and execution==EXECUTION,'same fresh405 actual reference as current wide_neg')
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'all original isolated reader predicates enabled')
    source=inputs.bind(RUN,RUN_SHA)
    before=dict(sys.modules);old_path=sys.path[:];old_meta=sys.meta_path[:];old_cache=dict(sys.path_importer_cache)
    try:
        for name,value in tuple(sys.modules.items()):
            if view_parent.project_module(value):sys.modules.pop(name)
        sys.path[:]=[str(REPOSITORY/'tests')]+[p for p in old_path if not view_parent.hepta_path(p)]
        sys.meta_path[:]=[finder for finder in old_meta if not view_parent.project_module(before.get(type(finder).__module__))]
        driver=importlib.import_module('wide_neg.run')
        need(Path(driver.__file__).resolve()==RUN and driver.ROOT==REPOSITORY,'complete original actual producer reader and ROOT')
        parent_inputs=driver.Inputs();parent_inputs.bind(RUN,RUN_SHA);parent_inputs.bind(Path(sys.executable).resolve(strict=True))
        imported={}
        for name,value in tuple(sys.modules.items()):
            path=getattr(value,'__file__',None)
            if path and view_parent.hepta_path(path):
                path=Path(path).resolve(strict=True);need(path.is_relative_to(REPOSITORY),'only actual producer project modules')
                imported[str(path)]=identity(parent_inputs.bind(path))
        observed=driver.read_reference(reference,execution,parent_inputs)
        need(observed['report_sha256']==REFERENCE_SHA and observed['report']['cases']==len(observed['report']['rows'])==405,'all405 complete original observations and blobs')
        request=json.loads(parent_inputs.bind(execution/'request.json',REQUEST_SHA));receipt=json.loads(parent_inputs.bind(execution/'process.json',PROCESS_SHA))
        argv=[PYTHON,'-B',str(REPOSITORY/'tests/wide_neg/reference.py'),'--output',str(reference)]
        need(request==dict(argv=argv,cwd=str(REPOSITORY),timeout_seconds=1200) and receipt==json.loads(parent_inputs.bind(execution/'runner.json'))
            and receipt['argv']==argv and receipt['pid']==4174368 and observed['report']['actual_process']['pid']==4174368,'exact actual405 request, PID, argv and complete supervisor receipt')
        need(parent_inputs.recheck() in (None,[]),'all original actual405 inputs unchanged');records={p:dict(v) for p,v in parent_inputs.records.items()}
        result=dict(report=observed['report'],report_sha256=observed['report_sha256'])
        proof=dict(schema='heptatorch.f6448.same-fresh405.actual-parent-context.v1',reference_directory=str(reference),reference_execution=str(execution),reference_sha256=REFERENCE_SHA,
            actual_reference_pid=4174368,actual_parent_repository=str(REPOSITORY),original_reader=identity(source),actual_reference_process=receipt,actual_reference_request=request,
            original_imported_sources=imported,complete_bound_inputs=len(records),complete_input_inventory=identity(encoded(records)),original_strict405_reader_reexecuted=True,
            original_eleven_provenance_predicates_preserved=True,actual_reference_recomputed_or_copied=False,native_executed=False,Torch_executed=False,processes_executed=False)
    finally:
        sys.modules.clear();sys.modules.update(before);sys.path[:]=old_path;sys.meta_path[:]=old_meta
        sys.path_importer_cache.clear();sys.path_importer_cache.update(old_cache)
        need(len(sys.modules)==len(before) and all(sys.modules.get(name) is value for name,value in before.items())
            and sys.path==old_path and sys.meta_path==old_meta and sys.path_importer_cache==old_cache,'every prior module object and import state restored')
    for path,pin in records.items():
        raw=inputs.bind(path,pin['sha256']);need(len(raw)==pin['bytes'] and stat.S_IMODE(Path(path).stat().st_mode)==pin['mode'],'every actual405 source and reference byte rebound')
    def blob(item):
        need(set(item)=={'path','bytes','sha256'} and item['path']=='blobs/'+item['sha256']+'.bin','canonical complete405 blob')
        raw=inputs.bind(reference/item['path'],item['sha256']);need(len(raw)==item['bytes'],'complete actual405 blob bytes');return raw
    result['blob']=blob;proof['all_prior_module_objects_restored']=True;return result,proof

def bind_constructor(adapted):
    original=adapted.Successor.__init__
    def actual(repository,directory,execution,inputs):
        observed,proof=read(directory,execution,inputs)
        log=getattr(inputs,'_f6448_fresh405_context',None)
        need(log is None or log==proof,'the same complete actual405 source context')
        inputs._f6448_fresh405_context=proof
        return observed
    current=types.FunctionType(original.__code__,dict(original.__globals__,_actual_wide_reference=actual),original.__name__,original.__defaults__,original.__closure__)
    current.__kwdefaults__=original.__kwdefaults__
    need(current.__code__ is original.__code__ and current.__closure__==original.__closure__,'entire original405 constructor code and closure preserved')
    selected=types.ModuleType('f6448_fresh405_constructor_binding');selected.__dict__.update(adapted.__dict__)
    selected.Successor=type('ActualFresh405Constructor',(adapted.Successor,),{'__init__':current})
    return selected


def replay_predecessor(here):
    here=Path(here);manifest=json.loads(view_parent.stable(here/'v3-source-inverse.json'));old=here/'predecessor-v3'
    need({p.relative_to(old).as_posix() for p in old.rglob('*') if p.is_file()}==set(manifest['files'])
        and len(manifest['files'])==137,'all137 complete v3 source files retained')
    for relative,row in manifest['files'].items():
        original=view_parent.stable(old/relative);current=view_parent.stable(here/relative)
        need(identity(original)==row['original'] and identity(current)==row['derived'],'whole source identities across explicit join adapter')
        text=original.decode()
        for edit in row['edits']:
            need(text.count(edit['before'])==edit['count'] and edit['after'] not in text,'one complete predecessor transition');text=text.replace(edit['before'],edit['after'])
        need(text.encode()==current,'complete current source derived from retained original')
        for edit in reversed(row['edits']):
            need(text.count(edit['after'])==edit['count'],'complete inverse source population');text=text.replace(edit['after'],edit['before'])
        need(text.encode()==original,'every v3 source byte recovered')
    for relative,pin in manifest['additions'].items():need(identity(view_parent.stable(here/relative))==pin,'entire new explicit source module')
    return dict(schema='heptatorch.f6448.common2662.shared-reference-source-recovery.v4',
        original_v3_files=137,every_original_v3_source_byte_recovered=True,source_inverse=identity(view_parent.stable(here/'v3-source-inverse.json')),
        original_constructor_code_and_numerical_Owner_resource_predicates_preserved=True,previous_run_PASS_transferred=False)
