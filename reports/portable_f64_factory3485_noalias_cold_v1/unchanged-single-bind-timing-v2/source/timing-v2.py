"""Measure one unchanged complete binding without compiling or running HIA."""
import argparse,cProfile,hashlib,json,os,stat,sys,time,traceback,types
from pathlib import Path
PROGRAM='heptatorch.noalias3485.unchanged-single-bind-timing.v2'
BINDER=Path('/tmp/heptatorch-final3485-noalias-python31216-cold-inputs-c10d-v1/repository/tools/current_runtime/portable_f64_factory3485_noalias_cold_v1/binding.py')
BINDER_SHA='0c9e4175bd008f1f5d41e951856cae0cb62e13931773378b2e2bfb03ce8bf39a'
FIRST=Path('/tmp/heptatorch-final3485-noalias-python31216-cold-A-c10d-v1')
SOURCE_PACKAGE=Path('/tmp/heptatorch-final3485-desktop-source-inputs-c10d-v1/repository/tools/current_runtime/portable_training3478_source_v1')
PARENT='d2207be11ff762f627fe87b9d3bc4eaa3939abd85d303479c871f3db0ab94e64'
SUCCESSOR='3e4a46ededd9b43ceab2f25e400983d6e336a7e6ba7dd0208240f775f0992533'
LOCK='2b335d98d95f941f818564f40373d84446117ea3000250d2ffd61d431ae95fe5'
ORIGINAL_RESULT=Path('/tmp/heptatorch-final3485-noalias-python31216-cold-A-independent-bind-c10d-v2.json')
RESULT_SHA='f36f28051197c3d6db23def5f7c5228325af23fdda760d58c734abd75b819fda'
RESULT_BYTES=288169229
PYTHON='ffa91f4fb142089dcfe1b2b874ce8641ef1a6f55c2505b8a81ca687ed7b8e796'
FIELDS=('st_dev','st_ino','st_mode','st_nlink','st_size','st_mtime_ns','st_ctime_ns')
def need(ok,message):
    if not ok:raise ValueError('unchanged complete bind timing: '+message)
def physical(s):return {k:getattr(s,k) for k in FIELDS}
def read(path,digest=None,size=None):
    path=Path(path);before=path.lstat()
    need(path.is_absolute() and path.resolve(strict=True)==path and stat.S_ISREG(before.st_mode)
         and before.st_nlink==1,'whole ordinary canonical input')
    with path.open('rb') as stream:
        need(physical(os.fstat(stream.fileno()))==physical(before),'same opened input')
        raw=stream.read()
        need(physical(os.fstat(stream.fileno()))==physical(before),'unchanged whole opened input')
    need(physical(path.lstat())==physical(before) and len(raw)==before.st_size,'stable whole input')
    sha=hashlib.sha256(raw).hexdigest()
    need(digest is None or sha==digest,'whole input digest')
    need(size is None or len(raw)==size,'whole input size')
    return raw,dict(path=str(path),bytes=len(raw),sha256=sha,mode=stat.S_IMODE(before.st_mode),
                    physical_identity=physical(before))
def stream_record(path):
    path=Path(path);before=path.lstat()
    need(path.is_absolute() and path.resolve(strict=True)==path and stat.S_ISREG(before.st_mode)
         and before.st_nlink==1,'ordinary complete result')
    h=hashlib.sha256();count=0
    with path.open('rb') as f:
        need(physical(os.fstat(f.fileno()))==physical(before),'same complete result descriptor')
        while chunk:=f.read(1<<20):h.update(chunk);count+=len(chunk)
        need(physical(os.fstat(f.fileno()))==physical(before),'same complete result at EOF')
    need(physical(path.lstat())==physical(before) and count==before.st_size,'complete result physical stability')
    return dict(path=str(path),bytes=count,sha256=h.hexdigest(),mode=stat.S_IMODE(before.st_mode),
                physical_identity=physical(before))
def save(path,value):
    raw=(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
    with path.open('xb') as stream:stream.write(raw)
    path.chmod(0o644)
    need(read(path)[0]==raw,'complete diagnostic output readback')
    return stream_record(path)
def key(row):return dict(filename=row[0],line=row[1],function=row[2])
def main():
    ap=argparse.ArgumentParser(description=__doc__,allow_abbrev=False)
    ap.add_argument('--output',type=Path,required=True)
    ap.add_argument('--expected-program-sha256',required=True)
    args=ap.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
         and sys.implementation.name=='cpython' and sys.version_info[:3]==(3,12,16),'exact original isolated Python')
    own=Path(__file__).resolve(strict=True);python=Path(sys.executable).resolve(strict=True)
    own_raw,own_record=read(own,args.expected_program_sha256)
    _,python_record=read(python,PYTHON,13363368)
    raw,binder_record=read(BINDER,BINDER_SHA,25830)
    original=stream_record(ORIGINAL_RESULT)
    need(original['bytes']==RESULT_BYTES and original['sha256']==RESULT_SHA and original['mode']==0o644,
         'the whole existing successful independent binding result')
    out=args.output
    need(out.is_absolute() and out.parent.resolve(strict=True)==out.parent and not out.exists()
         and not out.is_symlink() and not out.is_relative_to(FIRST)
         and not out.is_relative_to(BINDER.parent) and not out.is_relative_to(SOURCE_PACKAGE),
         'fresh independent diagnostic output')
    os.umask(0o022);out.mkdir(mode=0o755)
    module=types.ModuleType('_noalias3485_unchanged_complete_binding_timing')
    module.__file__=str(BINDER);sys.modules[module.__name__]=module
    exec(compile(raw,str(BINDER),'exec',dont_inherit=True,optimize=0),module.__dict__)
    need(read(BINDER,BINDER_SHA,25830)[0]==raw,'entire original binding source unchanged after loading')
    profiler=cProfile.Profile();started=time.monotonic();failed=False;value=None
    result=dict(schema=PROGRAM,status='RUNNING',original_pair_job='1a28a5009ab-774e-605d',
        original_pair_timeout_seconds=1200,original_pair_memory_bytes=4294967296,
        compiler_executed=False,native_execution_performed=False,Torch_executed=False,
        pair_qualification_granted=False,numerical_qualification_transferred=False,
        original_reader_source_modified=False,original_single_bind_calls=1)
    profiler.enable()
    try:value=module.bind(FIRST,SOURCE_PACKAGE,PARENT,SUCCESSOR,LOCK)
    except BaseException:
        failed=True;result['complete_traceback']=traceback.format_exc()
    finally:
        profiler.disable();result['measured_binding_elapsed_seconds']=time.monotonic()-started
    def code_record(code):
        if isinstance(code,str):return dict(kind='builtin',description=code)
        return dict(kind='python',filename=code.co_filename,first_line=code.co_firstlineno,
            function=code.co_name,qualified_name=code.co_qualname,actual_code_object_identity=id(code),
            bytecode_sha256=hashlib.sha256(code.co_code).hexdigest())
    entries=[]
    for index,entry in enumerate(profiler.getstats()):
        entries.append(dict(index=index,code=code_record(entry.code),callcount=entry.callcount,
            reccallcount=entry.reccallcount,totaltime=entry.totaltime,inlinetime=entry.inlinetime,
            calls=None if entry.calls is None else [dict(code=code_record(call.code),
                callcount=call.callcount,reccallcount=call.reccallcount,
                totaltime=call.totaltime,inlinetime=call.inlinetime) for call in entry.calls]))
    result['complete_call_timing_report']=save(out/'all-call-timings.json',
        dict(schema=PROGRAM+'.complete-cprofile-raw-entries',entries=entries,entry_count=len(entries),
             repeated_filename_and_line_code_objects_preserved=True,diagnostic_only=True,
             original_reader_result_not_replaced_by_profile=True))
    result['largest_cumulative_calls']=sorted(entries,key=lambda r:r['totaltime'],reverse=True)[:40]
    result['complete_addaudithook_builtin_entries']=[r for r in entries
        if r['code']['kind']=='builtin' and 'addaudithook' in r['code']['description']]
    if not failed:
        try:
            need(value['status']=='PASS_COMPLETE_SOURCE_DERIVED_NOALIAS3485_COLD_BINDING',
                 'unchanged complete original single binding')
            start_save=time.monotonic()
            actual=module.custody().save(out/'original-binding.json',value)
            result['complete_binding_result_save_seconds']=time.monotonic()-start_save
            need(actual['bytes']==RESULT_BYTES and actual['sha256']==RESULT_SHA,
                 'every byte of the original complete binding report reproduced exactly')
            result['complete_reproduced_original_binding']=actual
            need(stream_record(ORIGINAL_RESULT)==original and read(BINDER,BINDER_SHA,25830)[1]==binder_record
                 and read(own,args.expected_program_sha256)[1]==own_record
                 and read(python,PYTHON,13363368)[1]==python_record,'all diagnostic inputs unchanged')
        except BaseException:
            failed=True;result['complete_traceback']=traceback.format_exc()
    result.update(status='FAIL_UNCHANGED_SINGLE_BIND_TIMING_ONLY' if failed else 'PASS_UNCHANGED_SINGLE_BIND_TIMING_ONLY',
                  original_report=original,original_binder=binder_record,actual_program=own_record,
                  actual_python=python_record,total_elapsed_seconds=time.monotonic()-started)
    report=save(out/'report.json',result)
    print(json.dumps(dict(status=result['status'],report=report),sort_keys=True),flush=True)
    return int(failed)
if __name__=='__main__':raise SystemExit(main())
