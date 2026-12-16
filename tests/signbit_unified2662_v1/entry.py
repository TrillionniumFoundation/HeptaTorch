#!/usr/bin/env python3
"""Run the original signbit reference and comparisons under complete current2662 admission."""
import argparse,fcntl,hashlib,importlib,json,stat,sys,types
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import admission,derive,reference_environment,successor
need,identity,encoded=derive.need,derive.identity,derive.encoded
def stable(path,expected=None):
    p=Path(path);a=p.lstat();need(stat.S_ISREG(a.st_mode) and not p.is_symlink(),'ordinary frozen source')
    raw=p.read_bytes();b=p.stat();fields=lambda x:(x.st_dev,x.st_ino,x.st_mode,x.st_size,x.st_mtime_ns,x.st_ctime_ns)
    need(fields(a)==fields(b),'complete source unchanged while reading')
    need(expected is None or identity(raw)['sha256']==expected,'whole original source identity: '+str(p))
    return raw
def module(raw,path,name,scope=None):
    m=types.ModuleType(name);m.__file__=str(path);m.__dict__.update(scope or {});sys.modules[name]=m
    exec(compile(raw,str(path),'exec'),m.__dict__);return m
def install(config_path):
    successor.verify()
    profile=admission.Profile(config_path);cfg=profile.config;variant=cfg['variant'];repo=profile.repository
    need(variant in derive.VARIANTS and cfg['original_failures_reclassified'] is False,'explicit separate input contract')
    source_pins=json.loads(stable(HERE/'original-signbit-source-pins.json'))
    for f in source_pins['files']:
        raw=stable(repo/f['path'],f['sha256']);need(len(raw)==f['bytes'],'complete original source extent')
    for rel,pin in cfg['repository_source_pins'].items():
        raw=stable(repo/rel,pin['sha256']);need(identity(raw)=={k:pin[k] for k in ('bytes','sha256')}
            and stat.S_IMODE((repo/rel).stat().st_mode)==pin['mode'],'all original repository bytes and modes')
    cooked,proof=derive.derive(variant)
    for name,raw in [('run.py',cooked['run']),('native.py',cooked['native']),('source-inverse.json',encoded(proof))]:
        profile.retain(name,raw)
    need(stable(repo/'tests/signbit/run.py')==stable(HERE/'basis-run.py')
        and stable(repo/'tests/signbit/native.py')==stable(HERE/'basis-native.py'),'original files retained unmodified')
    sys.path.insert(0,str(repo/'tests'))
    package=importlib.import_module('signbit')
    native=module(cooked['native'],repo/'tests/signbit/native.py','signbit.native',dict(__package__='signbit'))
    package.native=native
    def current(build,bind,build_sha=None):
        value=profile.admit_build(build,bind,build_sha)
        need(value['source_sha256']==admission.SOURCE and value['native_sha256']==admission.IMAGE,
            'actual current2662 image, separate from historical800 source')
        for rel,pin in cfg['repository_source_pins'].items():bind(repo/rel,pin['sha256'])
        return value
    def reference_lease(custody,supervisor,argv,directory,timeout,repository,bind):
        prefix=Path(cfg['private_prefix']).resolve(strict=True)
        need(Path(argv[0]).absolute()==prefix/'bin/python3.12','exact fixed independent reference interpreter')
        with (prefix/'strict-oracle.lock').open('rb') as lock:
            fcntl.flock(lock,fcntl.LOCK_EX)
            before=reference_environment.verify(prefix)
            before_path=Path(directory).parent/'complete-private-installation-before.json'
            with before_path.open('xb') as stream:stream.write(encoded(before))
            bind(before_path)
            try:
                return custody.supervise(supervisor,argv,directory,timeout,repository,bind)
            finally:
                after=reference_environment.verify(prefix)
                after_path=Path(directory).parent/'complete-private-installation-after.json'
                with after_path.open('xb') as stream:stream.write(encoded(after))
                bind(after_path)
                need(before==after,'entire actual official-NumPy private installation unchanged')
    driver=module(cooked['run'],repo/'tests/signbit/run.py','signbit.run',dict(__package__='signbit',
        EXACT_QUALIFICATION=types.SimpleNamespace(admit_build=current),EXACT_REFERENCE_LEASE=reference_lease))
    package.run=driver
    custody_raw,custody_proof=derive.derive_custody()
    for name,raw in [('custody-reader.py',custody_raw),('custody-reader-inverse.json',encoded(custody_proof))]:
        profile.retain(name,raw)
    def parent_verify(parent,repository,bind):
        need(Path(repository).resolve(strict=True)==repo,'exact frozen observer repository')
        path=HERE/'entry.py';raw=bind(path,cfg['producers'][str(path)]['sha256'])
        need(parent['script']==dict(path=str(path),**identity(raw),mode=stat.S_IMODE(path.stat().st_mode)),
            'entire real wrapper bytes and mode match the original observed parent entity')
        need(parent['flags']==dict(isolated=1,no_site=1,no_user_site=1,ignore_environment=1,dont_write_bytecode=1,optimize=0),
            'all exact actual parent interpreter flags')
        expected=[parent['argv'][0],'-I','-S','-B',str(path),'--admission-config',str(profile.config_path),
            '--build-directory',str(profile.build_directory),'--expected-build-sha256',identity(bind(profile.build_directory/'build.json'))['sha256'],
            '--torch-python',str(Path(cfg['private_prefix'])/'bin/python3.12'),'--output',str(Path(cfg['execution_directory'])/'native')]
        need(parent['argv']==expected and parent['cwd']==str(repo)
            and Path(parent['argv'][0]).resolve(strict=True)==Path(parent['python']['path']).resolve(strict=True),
            'complete original actual parent argv cwd and interpreter are bound to the frozen profile')
        return True
    custody=module(custody_raw,repo/'tests/pinned_reference_custody.py','signbit97_current_parent_role_custody',
        dict(EXACT_PARENT_PATH=str(HERE/'entry.py'),EXACT_PARENT_VERIFY=parent_verify))
    driver.evidence.custody.read=custody.read
    return profile,driver,native,proof
def main():
    p=argparse.ArgumentParser(add_help=False,allow_abbrev=False);p.add_argument('--admission-config',type=Path,required=True)
    args,rest=p.parse_known_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'full isolated predicates')
    profile,driver,_,_=install(args.admission_config)
    sys.argv=[str(HERE/'entry.py')]+rest
    return driver.main()
if __name__=='__main__':raise SystemExit(main())
