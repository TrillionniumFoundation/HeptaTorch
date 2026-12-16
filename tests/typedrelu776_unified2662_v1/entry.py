"""Run complete original776 ReLU and explicit15 unary on the exact shared2662 image."""
import argparse,hashlib,importlib,importlib.util,json,os,stat,sys,tempfile,types
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import admission,derive,native_controls,reference_custody
need,identity,encoded=derive.need,derive.identity,derive.encoded
base=types.SimpleNamespace(need=need,identity=identity,sha=lambda raw:hashlib.sha256(raw).hexdigest())
image=types.SimpleNamespace(SOURCE=admission.SOURCE,IMAGE=admission.IMAGE,json_bytes=encoded)
def stable(path,pin=None):
    p=Path(path);before=p.lstat();need(stat.S_ISREG(before.st_mode) and not p.is_symlink(),'ordinary full source input')
    raw=p.read_bytes();after=p.stat();fields=lambda s:(s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns)
    need(fields(before)==fields(after) and len(raw)==before.st_size,'stable complete source input')
    need(pin is None or identity(raw)['sha256']==pin,'complete fixed source SHA: '+str(p));return raw
def module(raw,path,name,scope=None):
    value=types.ModuleType(name);value.__file__=str(path);value.__dict__.update(scope or {});sys.modules[name]=value
    exec(compile(raw,str(path),'exec'),value.__dict__);return value
def admission_inverse():
    raw=stable(HERE/'admission.py');proof=json.loads(stable(HERE/'admission-source-inverse.json'))
    need(identity(raw)['sha256']==proof['derived'],'complete new admission identity');text=raw.decode()
    for item in reversed(proof['edits']):
        need(text.count(item['after'])==item['count'],'every admission inverse replacement');text=text.replace(item['after'],item['before'])
    need(text.encode()==stable(HERE/'basis-admission.py',proof['original']),'whole original paired2629 admission recovered')
    return proof
def configure_scratch(cfg):
    root=Path(cfg['repository']).resolve(strict=True).parent;path=Path(cfg['scratch_directory']).resolve(strict=True)
    need(path==root/'scratch-source-replay' and str(path).startswith('/data/') and path.is_dir() and not path.is_symlink(),
        'explicit ordinary private data-volume source replay scratch')
    space=os.statvfs(path);need(space.f_bavail*space.f_frsize>=2*(1<<30) and space.f_favail>=10000,'actual data-volume capacity and inodes for complete source replay')
    tempfile.tempdir=str(path);os.environ['TMPDIR']=str(path)
def reader_inverse():
    raw=stable(HERE/'read.py');proof=json.loads(stable(HERE/'read-source-inverse.json'));text=raw.decode()
    need(identity(raw)==proof['derived'],'complete new pure reader identity')
    for item in reversed(proof['edits']):
        need(text.count(item['after'])==item['count'],'whole original pure-reader replacement cardinality');text=text.replace(item['after'],item['before'])
    need(text.encode()==stable(HERE/'basis-read.py',proof['original']['sha256']),'whole original pure reader byte inverse')
def install(config_path):
    configure_scratch(json.loads(stable(config_path)));admission_inverse();reader_inverse()
    profile=admission.Profile(config_path);repo=profile.repository;cfg=profile.config
    need(cfg['family']=='typed_relu' and cfg['cases']==776 and cfg['original_results_reclassified'] is False,'explicit unchanged original typed776 scope')
    pins,_,_=derive.original_contract()
    for rel,pin in pins.items():stable(repo/rel,pin)
    for rel,pin in cfg['repository_source_pins'].items():
        need(identity(stable(repo/rel,pin['sha256']))=={k:pin[k] for k in ('bytes','sha256')}
            and stat.S_IMODE((repo/rel).stat().st_mode)==pin['mode'],'whole original source bytes and modes')
    body,proof=derive.derive();profile.retain('run.py',body);profile.retain('source-inverse.json',encoded(proof))
    sys.path.insert(0,str(repo/'tests'))
    package=importlib.import_module('typed_relu');numeric=importlib.import_module('numeric_predicates.native')
    unary_path=repo/'tests/triangle_write_views_typedrelu776_unary15_successor_v1/unary_controls.py'
    unary=module(stable(unary_path,'95f4d7e064b64a076820a19a7115e89c4a5ea008096f2fd75684bad4d1eeb749'),unary_path,'typedrelu_unified2662_original_unary_controls')
    def admit(build,bind,build_sha=None):
        result=profile.admit_build(build,bind,build_sha)
        need(result['functions']==2662 and len(result['units'])==51 and result['source_sha256']==admission.SOURCE
             and result['native_sha256']==admission.IMAGE,'whole new paired2662 native product admission')
        for rel,pin in cfg['repository_source_pins'].items():bind(repo/rel,pin['sha256'])
        proxy=types.SimpleNamespace(bind=bind)
        reference_custody.read(profile,proxy)
        return result
    driver=module(body,repo/'tests/typed_relu/run.py','typed_relu.run',dict(__package__='typed_relu',
        EXACT_QUALIFICATION=types.SimpleNamespace(admit_build=admit),unary_controls=unary,native_controls=native_controls))
    package.run=driver
    need(len(driver.CASES)==776 and [i for i,c in enumerate(driver.CASES) if c.get('controls')]==[403,404,774,775],'all literal original cases and control positions')
    return admission,profile,driver,package,numeric
def main():
    p=argparse.ArgumentParser(add_help=False,allow_abbrev=False);p.add_argument('--admission-config',type=Path,required=True)
    a,rest=p.parse_known_args();need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'original predicates under isolated host imports')
    _,profile,driver,_,_=install(a.admission_config);sys.argv=[str(HERE/'entry.py')]+rest;return driver.main()
if __name__=='__main__':raise SystemExit(main())
