#!/usr/bin/env python3
"""Create a full immutable copy of the original six-tool sources; no compiler execution."""
import hashlib,json,os,platform,shutil,sys,time,traceback,types,urllib.request
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE/'repository'
OLD=Path('/tmp/HeptaTorch-joint3395-full35-complete-inputs-v1/repository')
def need(v,m):
    if not v:raise ValueError('complete original tool source cache: '+m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def encode(v):return (json.dumps(v,indent=2,sort_keys=True,allow_nan=False)+'\n').encode()
def main():
    payload=json.loads((HERE/'inputs.json').read_bytes())
    basis=(HERE/'basis-original-controller.py').read_bytes()
    need(pin(basis)==dict(bytes=35320,sha256='24c467afd77445a816c7fd3f25569103f86d233737540dfe4146c904c96f85b4'),'whole original controller')
    original=types.ModuleType('original_source_custody_only')
    original.__file__=str(HERE/'basis-original-controller.py')
    exec(compile(basis,original.__file__,'exec',dont_inherit=True,optimize=0),original.__dict__)
    inputs=original.Inputs()
    inputs.bind(Path(__file__).resolve());inputs.bind(HERE/'inputs.json');inputs.bind(HERE/'basis-original-controller.py')
    mem=[line.split()for line in Path('/proc/meminfo').read_text().splitlines()if line.startswith('MemAvailable:')]
    need(len(mem)==1 and mem[0][2]=='kB'and int(mem[0][1])*1024>=3<<30,'three-GiB memory floor')
    free=shutil.disk_usage(HERE).free
    need(free>=(20+2)<<30,'twenty-GiB floor and separate two-GiB reserve')
    report=dict(schema='heptatorch.original-six-tools.complete-source-cache.v1',status='RUNNING',repository=str(ROOT),original_repository=str(OLD),source_count=15,resource_before=dict(available_memory_bytes=int(mem[0][1])*1024,available_disk_bytes=free),system_python=dict(executable=sys.executable,version=sys.version,platform=sys.platform,machine=platform.machine()),compiler_executed=False,application_executed=False,Torch_executed=False,reference_qualification_transferred=False,sources={},inputs={})
    start=time.monotonic();failed=False
    try:
        need(len(payload['sources'])==15,'fourteen original tool files plus unchanged original9586 supervisor')
        ROOT.mkdir()
        for name,expected in sorted(payload['sources'].items()):
            rel=Path(name);need(str(rel)==name and not rel.is_absolute()and '..'not in rel.parts,'canonical source name')
            old=OLD/rel
            if old.exists():
                raw=inputs.bind(old,expected['sha256']if name=='tests/current_runtime_process.py'else {k:expected[k]for k in ('bytes','sha256','mode')})
                origin=dict(kind='complete_original_file_copy',path=str(old),physical=inputs.records[str(old)])
            else:
                url='https://raw.githubusercontent.com/TrillionniumFoundation/HeptaTorch/'+expected['ref']+'/'+name
                with urllib.request.urlopen(url,timeout=90)as response:
                    need(response.status==200,'verified HTTPS immutable source response')
                    raw=response.read(expected['bytes']+1)
                    need(response.read(1)==b'','whole source EOF')
                origin=dict(kind='complete_immutable_public_Git_source',url=url,immutable_ref=expected['ref'],TLS_verification_disabled=False)
            need(pin(raw)=={k:expected[k]for k in ('bytes','sha256')},'whole original source bytes and SHA')
            blob=hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()
            if 'git_sha1'in expected:need(blob==expected['git_sha1'],'whole original Git blob')
            path=ROOT/rel;original.write(path,raw,expected['mode']);inputs.bind(path,expected)
            report['sources'][name]=dict(expected=expected,actual_git_blob=blob,actual_origin=origin,copy=inputs.records[str(path)])
        inputs.recheck();report['status']='PASS_COMPLETE_ORIGINAL_FIFTEEN_SOURCE_COPY_ONLY'
        report['all_inputs_unchanged']=True
    except BaseException:
        failed=True;report.update(status='FAIL_COMPLETE_SOURCE_COPY_RETAINED',error=traceback.format_exc());print(report['error'],file=sys.stderr,flush=True)
    finally:
        report.update(inputs=inputs.records,elapsed_seconds=time.monotonic()-start)
        (HERE/'report.json').write_bytes(encode(report))
        print(json.dumps({k:report[k]for k in ('status','source_count','compiler_executed','application_executed','Torch_executed')},sort_keys=True),flush=True)
    return int(failed)
if __name__=='__main__':raise SystemExit(main())
