"""Bind the whole independently copied CPython core and its actual H dependencies."""
import hashlib,json,stat
from pathlib import Path,PurePosixPath
PREFIX=Path('/tmp/HeptaTorch-cpython31216-full35-runtime-v1/runtime')
REPORT=PREFIX.parent/'report.json'
EXE_PIN=(13363368,'ffa91f4fb142089dcfe1b2b874ce8641ef1a6f55c2505b8a81ca687ed7b8e796')
ARCHIVE_PIN=(20137412,'181cfdc58179ceca36cef4f67024b634a3b384b322435c67da9aea157600b194')
MANIFEST_PIN=(981554,'daf98909d663f62ece7c428903bf8400a0b9829d9ce6f4a1b12725b5d7557d2a')
def need(v,m):
    if not v:raise ValueError('entire original-3.12.16 runtime admission: '+m)
def pin(raw):return len(raw),hashlib.sha256(raw).hexdigest()
def physical(path,row,bind):
    need(path.is_absolute() and path.resolve(strict=True)==path,'literal physical member path')
    raw=bind(path,{k:row[k]for k in ('bytes','sha256','mode')})
    need(type(raw)is bytes and pin(raw)==(row['bytes'],row['sha256']),'complete ordinary immutable member bytes')
    s=path.lstat();need(stat.S_ISREG(s.st_mode)and s.st_nlink==1 and all(getattr(s,k)==v for k,v in row['physical'].items()),'complete captured physical identity')
    return raw
def admit(executable,report_pin,bind):
    need(Path(executable)==PREFIX/'bin/python3.12','exact independent copied executable')
    need(set(report_pin)=={'bytes','sha256','mode'} and report_pin['mode']==0o644,'complete actual restore report identity')
    raw=bind(REPORT,report_pin);need(type(raw)is bytes,'immutable report bytes');r=json.loads(raw)
    need(r['schema']=='heptatorch.complete-cpython31216-independent-runtime.v1' and r['status']=='PASS_COMPLETE_RUNTIME_COPY_AND_ACTUAL_VERSION_ONLY','actual complete restore succeeded')
    need(r['prefix']==str(PREFIX) and r['executable']==str(executable),'actual unchanged independent prefix')
    need(r['actual_runtime']['version_info'][:3]==[3,12,16] and r['actual_runtime']['implementation']=='cpython' and r['actual_runtime']['platform']=='linux' and r['actual_runtime']['machine']=='x86_64' and r['actual_runtime']['AVX2']is True,'exact real runtime platform/version')
    need(r['smoke_process']['exit_code']==0 and r['smoke_process']['stdout_EOF']is True and r['smoke_process']['stderr_EOF']is True and r['smoke_process']['timed_out']is False and r['smoke_process']['stderr']['bytes']==0,'complete actual smoke process')
    need(r['original_system_and_fixed215_files_modified']is False and r['original_reference_qualification_transferred']is False and r['application_native_executed']is False and r['Torch_executed']is False,'runtime-only copy scope')
    need(len(r['files'])==1012 and len(r['directories'])==68 and len(r['symlinks'])==3,'entire original runtime census')
    for name,row in r['files'].items():
        q=PurePosixPath(name);need(str(q)==name and not q.is_absolute() and '..'not in q.parts,'normalized core member')
        physical(PREFIX/name,row,bind)
    need(pin(bind(executable))==EXE_PIN,'complete copied executable identity')
    for name,mode in r['directories'].items():
        p=PREFIX/name;s=p.lstat();need(p.resolve(strict=True)==p and stat.S_ISDIR(s.st_mode)and stat.S_IMODE(s.st_mode)==mode,'every original directory mode')
    for name,row in r['symlinks'].items():
        p=PREFIX/name;s=p.lstat();need(stat.S_ISLNK(s.st_mode)and stat.S_IMODE(s.st_mode)==row['mode'] and str(p.readlink())==row['target'] and p.resolve(strict=True).is_relative_to(PREFIX),'every exact internal symbolic link')
    for path,row in r['actual_H_system_dependencies'].items():physical(Path(path),row,bind)
    for path,row in r['actual_loaded_runtime_elf_files'].items():
        need(Path(path).is_relative_to(PREFIX),'loaded runtime object inside independent prefix');physical(Path(path),row,bind)
    manifest=bind(PREFIX.parent/'original-primary-manifest.json');need(pin(manifest)==MANIFEST_PIN,'whole original source manifest')
    need(pin(physical(Path('/tmp/HeptaTorch-cpython31216-core-transfer-v1.tar.xz'),r['archive'],bind))==ARCHIVE_PIN,'complete original transported archive')
    return dict(schema='heptatorch.original-six-tools.complete-runtime-admission.v1',status='PASS_COMPLETE_ACTUAL_RUNTIME_ONLY',report=dict(report_pin),complete_regular_files=1012,complete_directories=68,complete_internal_symlinks=3,actual_system_dependencies=len(r['actual_H_system_dependencies']),actual_version=r['actual_runtime']['version'],original_resource_predicates_unchanged=True,reference_qualification_transferred=False)
