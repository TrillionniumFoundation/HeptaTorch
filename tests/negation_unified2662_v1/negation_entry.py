"""Bind the exact common2662 image and original shared references for negation."""
import argparse,importlib,json,stat,sys,types
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import negation_source as source
from control_successors import Controls
PARENT=Path('/data/heptatorch-26f138-typedrelu776-unified2662-v2')
def stable(path,pin=None):
    path=Path(path);before=path.lstat();source.need(stat.S_ISREG(before.st_mode) and not path.is_symlink(),'ordinary full input')
    raw=path.read_bytes();after=path.lstat();key=lambda s:(s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns)
    source.need(key(before)==key(after) and len(raw)==before.st_size,'full stable input')
    source.need(pin is None or source.identity(raw)['sha256']==pin,'complete pinned input: '+str(path));return raw
def module(raw,path,name,scope=None):
    value=types.ModuleType(name);value.__file__=str(path);value.__dict__.update(scope or {});sys.modules[name]=value
    exec(compile(raw,str(path),'exec'),value.__dict__);return value
def parent_module():
    path=PARENT/'repository/tests/typedrelu776_unified2662_v1/entry.py'
    sys.path.insert(0,str(path.parent))
    return module(stable(path,'aa78d0e725c46615fde8056e326715e6cb09d783ef44feff61b5d1eac1c801ad'),path,'negation_complete_original_parent_entry')
def install(config_path):
    source.need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'real isolated complete admission')
    config_path=Path(config_path).resolve(strict=True);config_raw=stable(config_path);cfg=json.loads(config_raw);family=cfg['family']
    source.need(cfg['schema']=='heptatorch.negation-unified2662.admission.v1' and family in source.COUNTS
        and cfg['cases']==source.COUNTS[family] and cfg['original_results_reclassified'] is False,'exact explicit successor population')
    for path,pin in cfg['producers'].items():
        source.need(source.identity(stable(path,pin['sha256']))=={k:pin[k] for k in ('bytes','sha256')}
            and stat.S_IMODE(Path(path).stat().st_mode)==pin['mode'],'every complete source producer and mode')
    parent_path=Path(cfg['parent_config']['path'])
    source.need(source.identity(stable(parent_path,cfg['parent_config']['sha256']))=={k:cfg['parent_config'][k] for k in ('bytes','sha256')},'entire original common parent config')
    parent=parent_module();admission,profile,typed_driver,_,numeric=parent.install(parent_path)
    source.need(profile.repository==Path(cfg['repository']) and profile.build_directory==Path(cfg['build_directory']),
        'same full original common2662 source and physical image')
    def bind_all(bind):
        source.need(bind(config_path,source.identity(config_raw)['sha256'])==config_raw,'complete fixed new config')
        for path,pin in cfg['producers'].items():
            raw=bind(path,pin['sha256']);source.need(source.identity(raw)=={k:pin[k] for k in ('bytes','sha256')}
                and stat.S_IMODE(Path(path).stat().st_mode)==pin['mode'],'all new source producers unchanged')
    def admit(build,bind,build_sha=None):
        built=profile.admit_build(build,bind,build_sha);bind_all(bind)
        source.need(built['functions']==2662 and len(built['units'])==51 and built['source_sha256']==admission.SOURCE
            and built['native_sha256']==admission.IMAGE,'exact complete common2662 cold image')
        parent.reference_custody.read(profile,types.SimpleNamespace(bind=bind))
        for rel,pin in profile.config['repository_source_pins'].items():bind(profile.repository/rel,pin['sha256'])
        return built
    admission_inputs=typed_driver.Inputs();admit(profile.build_directory,admission_inputs.bind)
    def reference(role):
        item=cfg['shared_references'][role]
        for kind in ('report','process'):
            pin=item[kind];source.need(source.identity(admission_inputs.bind(pin['path'],pin['sha256']))=={k:pin[k] for k in ('bytes','sha256')},'same full actual shared reference and original process')
        return Path(item['directory']),Path(item['execution'])
    rectification=numeric_module=importlib.import_module('current_runtime_typed_relu_controls')
    rectification=rectification.read_reference(profile.repository,*reference('relu'),admission_inputs)
    unary_path=profile.repository/'tests/triangle_write_views_typedrelu776_unary15_successor_v1/unary_controls.py'
    unary=module(admission_inputs.bind(unary_path,'95f4d7e064b64a076820a19a7115e89c4a5ea008096f2fd75684bad4d1eeb749'),unary_path,'negation_original_shared_unary15')
    unary_reference=unary.read_reference(*reference('unary'),admission_inputs)
    controls=Controls(family,unary,unary_reference,parent.native_controls)
    body,inverse=source.derive(family)
    source.need(body==admission_inputs.bind(cfg['derived_driver']['path'],cfg['derived_driver']['sha256'])
         and source.encoded(inverse)==admission_inputs.bind(cfg['inverse']['path'],cfg['inverse']['sha256']),
         'whole newly executed driver and full inverse remain explicit')
    package=importlib.import_module(family)
    driver=module(body,profile.repository/'tests'/family/'run.py',family+'.run',
        dict(__package__=family,EXACT_QUALIFICATION=types.SimpleNamespace(admit_build=admit),CONTROL_SUCCESSORS=controls))
    package.run=driver
    source.need(len(driver.CASES)==source.COUNTS[family],'entire fixed original case population')
    admission_inputs.recheck()
    return cfg,profile,driver,controls,rectification,parent,admission_inputs
def main():
    parser=argparse.ArgumentParser(add_help=False,allow_abbrev=False);parser.add_argument('--admission-config',type=Path,required=True)
    args,rest=parser.parse_known_args();cfg,profile,driver,controls,rectification,parent,admission_inputs=install(args.admission_config)
    source.need(rest.count('--output')==1,'one exact actual output directory');out=Path(rest[rest.index('--output')+1])
    sys.argv=[str(HERE/'negation_entry.py')]+rest
    result=driver.main()
    if result==0:
        report=json.loads(stable(out/'report.json'));proof=controls.qualify(report,rectification)
        admission_inputs.recheck()
        with (out/'explicit-successor-qualification.json').open('xb') as stream:stream.write(source.encoded(proof))
        print(json.dumps(dict(status='PASS_ALL_ORIGINAL_NEGATION_AND_EXPLICIT_CONTROL_SLOTS',family=cfg['family'],cases=cfg['cases'],unary_slots=proof['explicit_unary_slots'])),flush=True)
    return result
if __name__=='__main__':raise SystemExit(main())
