"""Read-only admission of this exact combined2393 own43 cold for slice60007; never launches a tool."""
import hashlib,importlib.util,json,os,stat
from pathlib import Path
SOURCE='08133c683273462ef095fa0bbdb82dbd076fa7a50527ba4eb4a9b2dae41dd892'
NATIVE={'bytes':9064448,'sha256':'ca8949051685b9291c1ce5616ceaa5f890afb7c4ebfea286721dd41eaf3a19cb'}
COLD={'bytes':58516,'sha256':'d09a685c71fb6ce2c5e7a1e240a805476f8e51322c844f4a90930bbdbd641382'}
BUILD={'bytes':73530,'sha256':'e4c380ce0b6629ede1632c0ad02410253c6d637471dd32c82e002770b4f88181'}
READER={'bytes':4253,'sha256':'56ad1e38ad9e338fc50c203a86079c12e5a55bd411a5bf665b0ac85e9cfd7db0'}
_repository=_package=None
def need(ok,message):
    if not ok:raise AssertionError(message)
def pin(raw):
    return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),git_blob_sha1=hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest())
def sig(st):
    return (st.st_dev,st.st_ino,st.st_mode,st.st_nlink,st.st_size,st.st_mtime_ns,st.st_ctime_ns)
def read(path,expected):
    path=Path(path).absolute();before=path.lstat()
    need(path.resolve(strict=True)==path and stat.S_ISREG(before.st_mode) and before.st_nlink==1,'canonical ordinary single-link cold input')
    with path.open('rb') as f:
        need(sig(os.fstat(f.fileno()))==sig(before),'cold fd identity')
        raw=f.read();need(sig(os.fstat(f.fileno()))==sig(before),'stable cold fd')
    need(sig(path.lstat())==sig(before) and len(raw)==before.st_size,'complete stable cold body')
    actual=pin(raw);need(all(actual[k]==v for k,v in expected.items()),'exact complete cold body')
    return raw
def activate(repository,source_package):
    global _repository,_package
    _repository=Path(repository).resolve(strict=True);_package=Path(source_package).resolve(strict=True)
def bind_build(build_report,binary):
    need(_repository is not None and _package is not None,'explicit own-cold activation')
    build_report=Path(build_report).resolve(strict=True);binary=Path(binary).resolve(strict=True)
    need(build_report==_package/'own-cold-v1/native/build.json' and binary==build_report.parent/'heptatorch','actual own cold paths')
    report=json.loads(read(_package/'own-cold-v1/report.json',COLD))
    read(build_report,BUILD);read(binary,NATIVE)
    need(report['status']=='PASS_OWN_COMBINED_SCATTER2393_COLD_ONLY'
         and report['source']['sha256']==SOURCE and report['source_functions']==2393
         and report['source_units']==43 and report['tool_processes']==44 and report['complete_artifacts']==135
         and report['all_inputs_unchanged'] and report['compiler_executed'] and report['linker_executed']
         and not report['result_executable_executed'] and not report['torch_executed']
         and not report['qualification_transferred'],'exact own SOURCE/cold boundary')
    need(len(report['inputs'])==90,'all90 original cold inputs')
    captured={}
    for path,fact in report['inputs'].items():
        p=Path(path);need(p.is_relative_to(_package),'all cold inputs within frozen source package')
        captured[p]=read(p,fact)
    for item in report['processes']:
        directory=Path(item['directory']);receipt=item['receipt']
        need(directory.is_relative_to(_package/'own-cold-v1/processes'),'original cold process roots')
        need(json.loads(read(directory/'runner.json',pin((directory/'runner.json').read_bytes())))==receipt,'complete original process body')
        need(receipt['exit_code']==0 and receipt['stdout_EOF'] and receipt['stderr_EOF']
             and not receipt['forced_cleanup'] and not receipt['cleanup_errors']
             and not receipt['running_descendants_after_cleanup'],'complete clean original cold process')
        for stream in ('stdout','stderr'):
            read(directory/('runner.'+stream),dict(bytes=receipt[stream+'_bytes'],sha256=receipt[stream+'_sha256']))
    path=_package/'cold-v1/artifacts43.py';raw=read(path,READER)
    spec=importlib.util.spec_from_file_location('combined2393_slice60007_original43_reader',path)
    module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
    bound=module.module(_repository).bind(build_report.parent,2393,'combined_scatter2393_v1')
    need(bound==report['actual_artifact_binding'] and bound['native_sha256']==NATIVE['sha256']
         and bound['source_sha256']==SOURCE and len(bound['artifacts'])==135,'all135 actual own artifacts and whole original binding')
    for p,body in captured.items():need(read(p,pin(body))==body,'cold inputs unchanged through whole135 reading')
    need(read(path,READER)==raw,'unchanged original43 reader')
    return bound
