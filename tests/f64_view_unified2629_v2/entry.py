#!/usr/bin/env python3
"""Execute original view1124 comparisons with explicit unified2629 admission."""
import argparse,fcntl,hashlib,importlib,json,stat,sys,types
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import admission,derive,reference_environment
need,identity,encoded=derive.need,derive.identity,derive.encoded
def stable(path,expected=None):
    p=Path(path);a=p.lstat();need(stat.S_ISREG(a.st_mode) and not p.is_symlink(),'ordinary complete source input')
    raw=p.read_bytes();b=p.stat();physical=lambda s:(s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns)
    need(physical(a)==physical(b) and len(raw)==a.st_size,'whole stable original input')
    need(expected is None or identity(raw)['sha256']==expected,'whole fixed original source identity: '+str(p));return raw
def module(raw,path,name,scope=None):
    result=types.ModuleType(name);result.__file__=str(path);result.__dict__.update(scope or {});sys.modules[name]=result
    exec(compile(raw,str(path),'exec'),result.__dict__);return result
def install(config_path):
    original=stable(HERE/'basis-admission.py');specification=json.loads(stable(HERE/'admission-source-inverse.json'))
    cooked,inverse=derive.apply(original,[(r['before'],r['after'],r['count']) for r in specification['edits']])
    need(inverse==specification and cooked==stable(HERE/'admission.py'),'whole admission source and inverse')
    profile=admission.Profile(config_path);cfg=profile.config;repo=profile.repository
    need(cfg['family']=='f64_view' and cfg['cases']==1124 and cfg['sessions']==1175
        and cfg['original_results_reclassified'] is False,'explicit complete original view population')
    lock=json.loads(stable(HERE/'source-lock.json'))
    for row in lock['original_source_files']:
        need(identity(stable(repo/row['path'],row['sha256']))=={k:row[k] for k in ('bytes','sha256')},'all frozen original source files')
    for rel,pin in cfg['repository_source_pins'].items():
        need(identity(stable(repo/rel,pin['sha256']))=={k:pin[k] for k in ('bytes','sha256')}
            and stat.S_IMODE((repo/rel).stat().st_mode)==pin['mode'],'all original source bytes and modes')
    cooked,proof=derive.derive();custody_source,custody_proof=derive.derive_custody()
    for name,raw in [(role+'.py',raw) for role,raw in cooked.items()]+[
        ('source-inverse.json',encoded(proof)),('custody-reader.py',custody_source),('custody-reader-inverse.json',encoded(custody_proof))]:profile.retain(name,raw)
    sys.path.insert(0,str(repo/'tests'));package=importlib.import_module('f64_view')
    native_path=Path(cfg['executed_derivations']['native.py']['path'])
    native=module(cooked['native'],native_path,'f64_view.native',dict(__package__='f64_view'));package.native=native
    def current(repository,build,build_sha,inputs):
        need(Path(repository).resolve(strict=True)==repo,'exact source repository')
        inputs.bind(Path(sys.executable).resolve(strict=True))
        built=profile.admit_build(build,inputs.bind,build_sha)
        for rel,pin in cfg['repository_source_pins'].items():inputs.bind(repo/rel,pin['sha256'])
        from f64_view import family_native
        return built,dict(complete_current_build=profile.complete,whole_original_gate_inverse=proof,
            physical_observer_source_relations=family_native.source_relations(),
            previous_build_qualification_transferred=False)
    def reference_lease(custody,supervisor,argv,directory,timeout,repository,bind):
        prefix=Path(cfg['private_prefix']).resolve(strict=True)
        need(Path(argv[0]).absolute()==prefix/'bin/python3.12','actual original official NumPy interpreter')
        with (prefix/'strict-oracle.lock').open('rb') as lockfile:
            fcntl.flock(lockfile,fcntl.LOCK_EX)
            before=reference_environment.verify(prefix);before_path=Path(directory).parent/'complete-private-installation-before.json'
            with before_path.open('xb') as stream:stream.write(encoded(before))
            bind(before_path)
            try:return custody.supervise(supervisor,argv,directory,timeout,repository,bind)
            finally:
                after=reference_environment.verify(prefix);after_path=Path(directory).parent/'complete-private-installation-after.json'
                with after_path.open('xb') as stream:stream.write(encoded(after))
                bind(after_path);need(before==after,'all actual installation bytes modes and exact alias unchanged')
    driver=module(cooked['run'],repo/'tests/f64_view/run.py','f64_view.run',dict(__package__='f64_view',
        EXACT_BUILD_PROFILE=current,EXACT_REFERENCE_LEASE=reference_lease,EXACT_SOURCE=admission.SOURCE,EXACT_IMAGE=admission.IMAGE))
    package.run=driver
    def parent_verify(parent,repository,bind):
        need(Path(repository).resolve(strict=True)==repo,'exact actual observer repository')
        path=HERE/'entry.py';raw=bind(path,cfg['producers'][str(path)]['sha256'])
        need(parent['script']==dict(path=str(path),**identity(raw),mode=stat.S_IMODE(path.stat().st_mode)),'complete actual parent source entity')
        need(parent['flags']==dict(isolated=1,no_site=1,no_user_site=1,ignore_environment=1,dont_write_bytecode=1,optimize=0),'all isolated actual parent flags')
        expected=[parent['argv'][0],'-I','-S','-B',str(path),'--admission-config',str(profile.config_path),
            '--build-directory',str(profile.build_directory),'--expected-build-sha256',identity(bind(profile.build_directory/'build.json'))['sha256'],
            '--torch-python',str(Path(cfg['private_prefix'])/'bin/python3.12'),'--output',str(Path(cfg['execution_directory'])/'native')]
        need(parent['argv']==expected and parent['cwd']==str(repo)
            and Path(parent['argv'][0]).resolve(strict=True)==Path(parent['python']['path']).resolve(strict=True),'whole actual parent argv cwd and interpreter')
        return True
    adapted=module(custody_source,repo/'tests/pinned_reference_custody.py','f64_view_exact_parent_custody',
        dict(EXACT_PARENT_PATH=derive.PARENT_PATH,EXACT_REFERENCE_PATH='tests/f64_view/reference.py',EXACT_PARENT_VERIFY=parent_verify))
    original_module=driver.module
    def bound_module(path,name,bind):
        loaded=original_module(path,name,bind)
        if Path(path).resolve(strict=True)==repo/'tests/pinned_reference_custody.py':loaded.read=adapted.read
        return loaded
    driver.module=bound_module;driver.custody.read=adapted.read
    need(driver.COUNTS==dict(original_cases=188,empty_cases=841,wide_cases=20,offset_cases=75,cases=1124,
        native_sessions=1175,alias_chains=3,protocol_controls=19,allocation_families=3,owner_controls=44),
        'all original tensor, alias, error, allocation and lifetime populations')
    return profile,driver,proof
def main():
    parser=argparse.ArgumentParser(add_help=False,allow_abbrev=False);parser.add_argument('--admission-config',type=Path,required=True)
    args,rest=parser.parse_known_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'all isolated predicates enabled')
    _,driver,_=install(args.admission_config);sys.argv=[str(HERE/'entry.py')]+rest;return driver.main()
if __name__=='__main__':raise SystemExit(main())
