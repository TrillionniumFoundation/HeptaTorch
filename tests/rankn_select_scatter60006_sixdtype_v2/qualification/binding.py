"""Read-only admission of this exact60006 own43 cold; never launches a tool."""
import hashlib,importlib.util,json,os,stat
from pathlib import Path
SOURCE='a3db78b30af433974d357309e38810144ea5c16c607f892eff353436f8073df0'
NATIVE={'bytes':9043968,'sha256':'75cfdf30f245e32f7883f95d1b59597b16bf1345e4f3f81b319c60f75943f492'}
COLD={'bytes':56486,'sha256':'836ef3cd88f2e637877aa4c0995337879cf0bf0fbebbc662fee88d216520f723'}
BUILD={'bytes':78868,'sha256':'bedbd4be05c30c79bf0dd5a0248f3f3e6d7a3e630b794102b220ba5deba8fcf9'}
READER={'bytes':4278,'sha256':'7438a3a79319110bb6a3ca91edaade83aca60837a8fbdf269d3955c08890c634'}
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
    need(report['status']=='PASS_OWN_SELECT_SCATTER60006_SIXDTYPE_COLD_ONLY'
         and report['source']['sha256']==SOURCE and report['source_functions']==2387
         and report['source_units']==43 and report['tool_processes']==44 and report['complete_artifacts']==135
         and report['all_inputs_unchanged'] and report['compiler_executed'] and report['linker_executed']
         and not report['result_executable_executed'] and not report['torch_executed']
         and not report['qualification_transferred'],'exact own SOURCE/cold boundary')
    need(len(report['inputs'])==78,'all78 original cold inputs')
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
    spec=importlib.util.spec_from_file_location('select_scatter60006_original43_reader',path)
    module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
    bound=module.bind(build_report.parent,2387,'select_scatter60006_sixdtype_v2',_repository)
    need(bound==report['actual_artifact_binding'] and bound['native_sha256']==NATIVE['sha256']
         and bound['source_sha256']==SOURCE and len(bound['artifacts'])==135,'all135 actual own artifacts and whole original binding')
    for p,body in captured.items():need(read(p,pin(body))==body,'cold inputs unchanged through whole135 reading')
    need(read(path,READER)==raw,'unchanged original43 reader')
    return bound
