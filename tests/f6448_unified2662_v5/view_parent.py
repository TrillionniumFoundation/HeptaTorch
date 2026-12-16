"""Read the complete fresh188 reference in its unchanged actual-parent namespace.

The original full reader executes in process, including all custody checks.
Every pre-existing module object, import path, finder, and importer cache entry
is restored before the original48 native or physical reader continues.
"""
import hashlib,importlib,json,stat,sys,types
from pathlib import Path
import view_saved_replay

PARENT_CONFIG=Path('/data/heptatorch-26f138-f64-view-unified2662-v1/preflight/f64_view/admission-config.json')
PARENT_CONFIG_SHA='365ee25749ae9396f21e99d98a8dacdd3789b5f16846b6b1ec5d39045bb520f2'
PARENT_REPOSITORY=Path('/data/heptatorch-26f138-f64-view-unified2662-v1/repository')
PARENT_PACKAGE=PARENT_REPOSITORY/'tests/f64_view_unified2662_v1'
REFERENCE=PARENT_CONFIG.parent/'execution-v1/native/reference'
EXECUTION=PARENT_CONFIG.parent/'execution-v1/native/reference-execution'

def need(ok,message):
    if not ok:raise ValueError(message)
def identity(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def encoded(value):return (json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def stable(path,pin=None):
    path=Path(path);a=path.lstat()
    need(stat.S_ISREG(a.st_mode) and not path.is_symlink() and a.st_nlink==1,'complete unique ordinary parent source')
    raw=path.read_bytes();z=path.lstat()
    need(all(getattr(a,k)==getattr(z,k) for k in ('st_dev','st_ino','st_mode','st_nlink','st_size','st_mtime_ns','st_ctime_ns')) and len(raw)==a.st_size,'whole parent source unchanged during read')
    need(pin is None or identity(raw)['sha256']==pin,'complete fixed parent identity: '+str(path));return raw

def replay_source(here):
    here=Path(here);manifest=json.loads(stable(here/'v1-source-inverse.json'))
    old=here/'predecessor-v1';actual={p.relative_to(old).as_posix() for p in old.rglob('*') if p.is_file()}
    need(actual==set(manifest['files']) and len(actual)==32,'all32 complete predecessor source files retained')
    for relative,row in manifest['files'].items():
        before=stable(old/relative);after=stable(here/relative)
        need(identity(before)==row['original'] and identity(after)==row['derived'],'whole old and current source identity')
        text=before.decode()
        for edit in row['edits']:
            a,b,n=edit['before'],edit['after'],edit['count']
            need(a!=b and text.count(a)==n and b not in text,'exact explicitly reviewed whole-source replacement')
            text=text.replace(a,b)
        need(text.encode()==after,'all current bytes derived from exact predecessor')
        for edit in reversed(row['edits']):
            need(text.count(edit['after'])==edit['count'],'complete reverse source edit census')
            text=text.replace(edit['after'],edit['before'])
        need(text.encode()==before,'every original v1 byte recovered')
    return dict(schema='heptatorch.f6448.unified2662.fresh188-source-inverse.v2',
        complete_original_source_files=32,complete_original_bytes_recovered=True,
        inverse_manifest=identity(stable(here/'v1-source-inverse.json')),
        original_numeric_Owner_resource_predicates_modified=False,
        previous_failed_run_reclassified=False)

def hepta_path(value):
    value=str(value)
    return value.startswith(('/data/heptatorch','/home/qian-qi/heptatorch','/home/agent/heptatorch'))
def project_module(value):
    if hepta_path(getattr(value,'__file__','')):return True
    return any(hepta_path(p) for p in getattr(value,'__path__',()))

def read(reference,execution,inputs,current_package):
    reference,execution=Path(reference).resolve(strict=True),Path(execution).resolve(strict=True)
    need(reference==REFERENCE and execution==EXECUTION,'only explicitly selected complete fresh188 actual reference')
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'all original parent predicates enabled')
    config_raw=inputs.bind(PARENT_CONFIG,PARENT_CONFIG_SHA);cfg=json.loads(config_raw)
    need(cfg['repository']==str(PARENT_REPOSITORY) and cfg['schema']=='heptatorch.f64-view-unified2662.admission.v1','actual common2662 parent has its own unchanged repository and admission schema')
    entry_path=PARENT_PACKAGE/'entry.py';entry_raw=inputs.bind(entry_path,cfg['producers'][str(entry_path)]['sha256'])
    before=dict(sys.modules);old_path=sys.path[:];old_meta=sys.meta_path[:];old_cache=dict(sys.path_importer_cache)
    restored=False
    try:
        for name,value in tuple(sys.modules.items()):
            if project_module(value):sys.modules.pop(name)
        sys.path[:]=[str(PARENT_PACKAGE),str(PARENT_REPOSITORY/'tests')]+[p for p in old_path if not hepta_path(p)]
        sys.meta_path[:]=[finder for finder in old_meta if not project_module(before.get(type(finder).__module__))]
        selected=types.ModuleType('f6448_fresh188_actual_parent_entry');selected.__file__=str(entry_path)
        sys.modules[selected.__name__]=selected
        exec(compile(entry_raw,str(entry_path),'exec',dont_inherit=True,optimize=0),selected.__dict__)
        profile,driver,source_inverse=selected.install(PARENT_CONFIG)
        need(profile.repository==PARENT_REPOSITORY and profile.config_raw==config_raw,'whole exact actual parent source/configuration')
        parent_inputs=driver.Inputs();profile.bind_producers(parent_inputs.bind)
        parent_inputs.bind(Path(sys.executable).resolve(strict=True))
        evidence=importlib.import_module('f64_view.evidence')
        need(evidence.ROOT==PARENT_REPOSITORY and Path(evidence.__file__).resolve()==PARENT_REPOSITORY/'tests/f64_view/evidence.py','the unchanged original strict188 reader has its actual producer ROOT')
        native_root=Path(cfg['execution_directory'])/'native'
        native_raw=parent_inputs.bind(native_root/'report.json','22905160b741116ee2b999ec5aac11f23ec307c8e0e57295e4ed0df7163e97d2')
        native_report=json.loads(native_raw);build_sha=identity(parent_inputs.bind(profile.build_directory/'build.json'))['sha256']
        mandatory=driver.qualify(native_report,profile.repository,profile.build_directory,build_sha,native_root,parent_inputs)
        saved=view_saved_replay.read(profile,parent_inputs,native_raw,mandatory)
        need(mandatory==json.loads(saved)['physical'] and mandatory['status']=='PASS_PHYSICAL_F64_VIEW'
            and mandatory['source_sha256']=='7297311e3b25100760c316b68fc5a7d5d0247bb0157f2239eac9ab0885165853'
            and mandatory['native_sha256']=='631187656ed6e9cc1e592199cb1d3bfbb1020912a57a74de3919b4b92809d5de'
            and mandatory['actual_build_sha256']==build_sha and mandatory['cases']==1124 and mandatory['native_sessions']==1175
            and mandatory['original_cases']==188 and mandatory['strict_reference_qualified']
            and mandatory['original_eleven_provenance_checks_recomputed'],'complete same-build1124 mandatory original35 view binding')
        observed=evidence.read_reference(reference,execution,parent_inputs)
        need(observed['report_sha256']=='ced4dc968118032c03bc241bf48f36a1ec7cb303df4a1a89909b1b38d5e21b58'
            and observed['report_sha256']==mandatory['reference_sha256'],'the same actual188 reference from the full common1124 gate')
        need(observed['strict_reference_qualified'] is True and observed['report']['cases']==len(observed['report']['rows'])==188,'all original188 cases and full strict custody accepted')
        need(parent_inputs.recheck() in (None,[]),'all complete actual parent and1124 inputs unchanged');records={path:dict(pin) for path,pin in parent_inputs.records.items()}
        result={key:observed[key] for key in ('report','report_sha256','strict_reference_qualified','custody','root','execution')}
        proof=dict(schema='heptatorch.f6448.fresh188-actual-parent-context.v2',
            actual_reference_repository=str(PARENT_REPOSITORY),actual_parent_config=str(PARENT_CONFIG),
            actual_parent_config_identity=identity(config_raw),actual_parent_entry=identity(entry_raw),
            complete_parent_source_inverse=source_inverse,complete_parent_bound_inputs=len(records),
            complete_parent_input_inventory=identity(encoded(records)),
            complete_original188_strict_reader_reexecuted=True,all_original_eleven_custody_checks_preserved=True,
            native_executed=False,Torch_executed=False,subprocess_executed=False,
            reference_is_current2662_same_run_view_actual_reference=True,
            mandatory_same_build1124_reexecuted=True,mandatory_view_qualification=mandatory,
            mandatory_native_report=identity(native_raw),mandatory_saved_physical_qualification=identity(saved))
    finally:
        sys.modules.clear();sys.modules.update(before)
        sys.path[:]=old_path;sys.meta_path[:]=old_meta
        sys.path_importer_cache.clear();sys.path_importer_cache.update(old_cache)
        need(len(sys.modules)==len(before) and all(sys.modules.get(name) is value for name,value in before.items())
            and sys.path==old_path and sys.meta_path==old_meta
            and sys.path_importer_cache==old_cache,'all pre-existing module objects and complete import state restored')
        restored=True
    need(restored,'actual parent namespace restoration completed')
    for path,pin in records.items():
        raw=inputs.bind(path,pin['sha256'])
        need(len(raw)==pin['bytes'] and stat.S_IMODE(Path(path).stat().st_mode)==pin['mode'],'all complete actual parent physical inputs bound in original48 inventory')
    def blob(item):
        need(set(item)=={'path','bytes','sha256'} and item['path']=='blobs/'+item['sha256']+'.bin','canonical complete original188 blob')
        raw=inputs.bind(reference/item['path'],item['sha256'])
        need(len(raw)==item['bytes'],'all original188 value bytes');return raw
    result['blob']=blob
    proof.update(all_scoped_module_objects_restored=True,all_prior_module_objects_restored=True,
        original_native_and_pure_input_census_requirement_preserved=True,
        current_package_whole_predecessor_inverse=replay_source(current_package))
    return result,proof
