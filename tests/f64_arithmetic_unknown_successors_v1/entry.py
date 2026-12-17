#!/usr/bin/env python3
"""Execute new unknown-opcode successors without changing any arithmetic expectation."""
import argparse,hashlib,json,stat,sys,types
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import admission,derive
def need(value,message):
    if not value:raise ValueError(message)
def identity(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def encoded(value):return (json.dumps(value,sort_keys=True,indent=2)+'\n').encode()
def read(path,expected=None):
    path=Path(path);before=path.stat();raw=path.read_bytes();after=path.stat()
    need((before.st_dev,before.st_ino,before.st_size,before.st_mtime_ns,before.st_ctime_ns)==
         (after.st_dev,after.st_ino,after.st_size,after.st_mtime_ns,after.st_ctime_ns),'whole stable original producer')
    need(not path.is_symlink() and path.is_file() and len(raw)==before.st_size,'whole ordinary original file')
    if expected is not None:need(identity(raw)['sha256']==expected,'exact entire original producer: '+str(path))
    return raw
def module(raw,path,name,scope=None):
    result=types.ModuleType(name);result.__file__=str(path)
    result.__dict__.update(scope or {});sys.modules[name]=result
    exec(compile(raw,str(path),'exec'),result.__dict__)
    return result
def install(config_path,family):
    need(family in derive.PINS,'explicit frozen arithmetic family')
    profile=admission.Profile(config_path);config=profile.config
    need(config['arithmetic_family']==family and config['historical_failure_reclassified'] is False
        and config['unknown_suffix_opcode']==(1<<64)-1,'separate original failures and successor input contract')
    pins=json.loads(read(HERE/'original-source-pins.json'))[family]
    for relative,pin in pins.items():
        path=profile.repository/relative;read(path,pin)
        need(stat.S_IMODE(path.stat().st_mode)==config['original_source_identity_and_modes'][relative]['mode'],
             'original complete producer mode preserved')
    folder=profile.repository/'tests'/family
    original=read(folder/'run.py',derive.PINS[family])
    need(original==read(HERE/('basis-'+family+'.py')),'whole original arithmetic driver identity')
    derived,proof=derive.derive(family)
    profile.retain(family+'-driver.py',derived)
    profile.retain(family+'-source-inverse.json',encoded(proof))
    sys.path.insert(0,str(profile.repository/'tests'))
    numeric_folder=profile.repository/'tests/numeric_predicates'
    numeric=module(read(numeric_folder/'__init__.py',pins['tests/numeric_predicates/__init__.py']),
        numeric_folder/'__init__.py','numeric_predicates',dict(__path__=[str(numeric_folder)],__package__='numeric_predicates'))
    for name in ('cases','evidence','native','run'):
        component=module(read(numeric_folder/(name+'.py'),pins['tests/numeric_predicates/'+name+'.py']),
            numeric_folder/(name+'.py'),'numeric_predicates.'+name,dict(__package__='numeric_predicates'))
        setattr(numeric,name,component)
    package=module(read(folder/'__init__.py',pins['tests/'+family+'/__init__.py']),
        folder/'__init__.py',family,dict(__path__=[str(folder)],__package__=family))
    package.cases=module(read(folder/'cases.py',pins['tests/'+family+'/cases.py']),
        folder/'cases.py',family+'.cases',dict(__package__=family))
    historical_driver=module(original,folder/'run.py',family+'_unchanged_historical_source_admission',dict(__package__=family))
    def admit(build,bind,build_sha=None):
        result=profile.admit_build(build,bind,build_sha)
        need(result['source_sha256']==admission.SOURCE and result['native_sha256']==admission.IMAGE
            and result['functions']==2504 and len(result['units'])==46,'exact complete current2504 image')
        for relative,pin in pins.items():bind(profile.repository/relative,pin)
        profile.bind_producers(bind)
        return result
    def source_inverse(built,inputs):
        need(built['source_sha256']==admission.SOURCE and built['native_sha256']==admission.IMAGE,
            'complete source admission belongs to actual2504 image')
        current=inputs.bind(profile.build_directory/'runtime.hepta',admission.SOURCE)
        need(len(current)==7919156,'entire current HIA source')
        complete=admission.recheck(profile.paired,profile.source_package)
        need(complete==profile.complete,'both complete current cold builds and source inverses unchanged')
        historical_path=profile.repository/'tools/current_runtime/source/runtime.hepta'
        historical=inputs.bind(historical_path,pins['tools/current_runtime/source/runtime.hepta'])
        old_built=dict(built,source_sha256=identity(historical)['sha256'])
        old=historical_driver.source_inverse(old_built,inputs)
        need(old['source_sha256']==identity(historical)['sha256'] and old['functions']==800
            and old['whole_source_inverse_exact'] is True and old['whole_round_trip_exact'] is True,
            'complete unchanged historical800 source admission remains separately checked')
        return dict(schema='heptatorch.exact2504.'+family+'.separate-complete-source-admission.v1',
            source_sha256=admission.SOURCE,native_sha256=admission.IMAGE,functions=2504,
            current_paired_build_and_parent_donor_inverse=complete,
            historical800_source_sha256=identity(historical)['sha256'],
            historical800_is_current_image=False,untouched_original800_predecessor_admission=old,
            all_original_arithmetic_expected_bytes_and_metadata_unchanged=True,
            old_suffix_opcode=125,new_suffix_opcode=(1<<64)-1,unknown_status_assertion=4,
            original_failure_reclassified=False,runtime_qualification_transferred=False)
    driver=module(derived,folder/'run.py',family+'.run',
        dict(EXACT_QUALIFICATION=types.SimpleNamespace(admit_build=admit),
             EXACT_SOURCE_INVERSE=source_inverse,__package__=family))
    package.run=driver
    return profile,driver,package,numeric.native
def main():
    parser=argparse.ArgumentParser(add_help=False,allow_abbrev=False)
    parser.add_argument('--admission-config',type=Path,required=True)
    parser.add_argument('--family',choices=tuple(derive.PINS),required=True)
    args,rest=parser.parse_known_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
        'complete original predicates and isolated imports')
    profile,driver,package,native=install(args.admission_config,args.family)
    inputs=driver.Inputs();profile.admit_build(profile.build_directory,inputs.bind)
    sys.argv=[str(driver.__file__)]+rest
    result=driver.main();inputs.recheck();return result
if __name__=='__main__':raise SystemExit(main())
