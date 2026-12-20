"""Run the frozen original all131 entry on its admitted current3632 inputs.

Only module search paths are selected here. No original comparison, native
packet, subprocess deadline or independent population predicate is replaced.
The complete candidate population is read before and after the original entry.
"""
import hashlib
import json
import os
from pathlib import Path
import runpy
import stat
import sys
import traceback

ASSEMBLY = Path('/var/tmp/HeptaTorch-original-generator131-current3632-tool-source-v3/assembly-v1')
ROOT = Path('/var/tmp/HeptaTorch-original-generator131-current3632-all131-v3')
DEPENDENCIES = Path('/tmp/HeptaTorch-original35-ai395-original-oracle-prefix-v1/oracle/lib/python3.12/site-packages')
PYTHON = '/tmp/HeptaTorch-original35-ai395-original-oracle-prefix-v1/oracle/bin/python3.12'
PYTHON_SHA = '56806810ad6a207b93255214d1670999f117a6f1f402f1210f728c1093dc3574'
REPORT_SHA = 'e6295d75440d4851ded48d961dd67cce0ebf6d7ff10d294fb21f97501f72e3ed'
COPY_SHA = '374d06d57fbad15517c776ef20183c8cb5e053c500e561cfcd78cadc737221bf'
PACKAGE_SHA = '4ae7debe8e09b7513db7a9ba341ca19280a11199328ee96e6d5ff1d54d32f519'
RUN_SHA = '21c60c55d5e26d80382eaa2136639129eb26a006adb1a15d1d7b6c4a07c17a7f'
SOURCE_COMMIT = 'e3aa74f65edc0c2dc81a2fd898a83c642a54f8f9'
FIELDS = ('st_dev','st_ino','st_mode','st_nlink','st_size','st_mtime_ns','st_ctime_ns')

def need(value, message):
    if not value: raise ValueError(message)

def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())

def save(path, value):
    path.write_text(json.dumps(value, sort_keys=True, indent=2, allow_nan=False)+'\n')

def read(path, expected=None):
    path=Path(path)
    need(path.is_absolute() and path.resolve(strict=True)==path, 'canonical physical input '+str(path))
    before=path.stat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink==1, 'single-link regular input '+str(path))
    raw=path.read_bytes();after=path.stat()
    need(all(getattr(before,k)==getattr(after,k)for k in FIELDS), 'stable complete read '+str(path))
    row=dict(**identity(raw),mode=stat.S_IMODE(after.st_mode))
    need(expected is None or row['sha256']==expected,'fixed full input SHA '+str(path))
    return raw,row,{k:getattr(after,k)for k in FIELDS}

def candidate_population(candidate, rows):
    expected={r['path']:r for r in rows['records']}
    expected.update({r['path']:r for r in rows['installed']})
    need(len(rows['records'])==18842 and len(rows['installed'])==19 and len(expected)==18858,
         'complete original and explicit installed candidate population')
    actual=[];physical={}
    for parent,dirs,files in os.walk(candidate,followlinks=False):
        dirs.sort();files.sort()
        for leaf in dirs:need(not(Path(parent)/leaf).is_symlink(),'no directory aliases')
        for leaf in files:
            p=Path(parent)/leaf;rel=p.relative_to(candidate).as_posix();need(rel in expected,'no unexpected candidate file')
            raw,row,meta=read(p,expected[rel]['sha256'])
            need(row=={k:expected[rel][k]for k in ('bytes','sha256','mode')},'whole candidate file and mode '+rel)
            actual.append(rel);physical[rel]=meta
    need(set(actual)==set(expected) and len(actual)==len(expected),'exact candidate population')
    return dict(files=len(actual),bytes=sum(r['bytes']for r in expected.values()),physical=physical)

def dependency_population():
    rows={};physical={}
    need(DEPENDENCIES.resolve(strict=True)==DEPENDENCIES,'exact original oracle dependency root')
    for parent,dirs,files in os.walk(DEPENDENCIES,followlinks=False):
        dirs.sort();files.sort()
        for leaf in dirs:need(not(Path(parent)/leaf).is_symlink(),'no implicit dependency directory aliases')
        for leaf in files:
            p=Path(parent)/leaf;rel=p.relative_to(DEPENDENCIES).as_posix()
            _,pin,meta=read(p);rows[rel]=pin;physical[rel]=meta
    need(rows.get('typing_extensions.py')==dict(bytes=165012,sha256='4040ca1a1ecbee00d1385c12a93084d1c5bd46f0b774f07e5ae7e91c4f55e696',mode=420),
         'complete original missing dependency file fixed before new execution')
    need(rows,'complete explicitly selected original oracle dependency population')
    expected={
        'torch/__init__.py':dict(bytes=133486,sha256='7ed81103f3d256de131b886e67be458b3205784e3b4af9c495041282391e19db',mode=420),
        'torch/_C.cpython-312-x86_64-linux-gnu.so':dict(bytes=10721,sha256='b09d26e7781dffdf26001f7f89d85fc1e7866c9d241cde7ecc5277e11950d6e0',mode=493),
        'torch-2.15.0+cpu.dist-info/direct_url.json':dict(bytes=298,sha256='438ccf416e13e4878c2a13534052969b6ddd2570c6a74010dadd6ed667af2d4f',mode=420)}
    for name,pin in expected.items():need(rows.get(name)==pin,'entire actual installed Torch material '+name)
    return dict(root=str(DEPENDENCIES),files=rows,file_count=len(rows),physical=physical,
                bytes=sum(r['bytes']for r in rows.values()),pth_files_executed=False)

def main():
    evidence=ROOT/'launch-evidence';need(not evidence.exists(),'fresh launch evidence');evidence.mkdir()
    result=dict(schema='heptatorch.generator131.current3632.original-entry-launch.v1',status='FAIL',
        source_commit=SOURCE_COMMIT,original_cases_and_deadlines_changed=False,
        historical_runtime_PASS_transferred=False,whole35_qualified=False,full_pytorch_rewrite_complete=False,
        original_entry_exit_code=None,error=None)
    code=1;before_population=None;copied=None;candidate=None;dependencies_before=None
    try:
        need(not sys.flags.optimize and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,
             'isolated unoptimized source invocation with no bytecode writes')
        need(sys.executable==PYTHON,'explicit original oracle Python executable path')
        raw,python_pin,python_physical=read(Path(PYTHON),PYTHON_SHA)
        actual=Path('/proc/self/exe').read_bytes();need(actual==raw,'whole actual kernel-selected Python executable')
        (evidence/'python.actual-proc-exe.bin').write_bytes(actual)
        (evidence/'python.birth.proc-stat.bin').write_bytes(Path('/proc/self/stat').read_bytes())
        result['python']=dict(path=PYTHON,identity=python_pin,physical=python_physical,actual_proc_exe=identity(actual))
        raw,report_pin,_=read(ASSEMBLY/'report.json',REPORT_SHA);assembly=json.loads(raw)
        need(assembly['status']=='PASS_COMPLETE_SOURCE_ASSEMBLY_HISTORICAL_AND_SEPARATE_TOOL_ADMISSION_ONLY'
             and assembly['all_bound_inputs_unchanged'] is True and assembly['changed_inputs']==[], 'whole actual source admission')
        raw,copy_pin,_=read(ASSEMBLY/'copy-index.json',COPY_SHA);copied=json.loads(raw)
        result.update(source_admission=report_pin,complete_copy_index=copy_pin)
        candidate=Path(assembly['candidate']);package=Path(assembly['qualifier131'])
        raw,package_pin,_=read(package/'package-manifest.json',PACKAGE_SHA);manifest=json.loads(raw)
        need(len(manifest['files'])==136,'all137 generated qualifier files')
        actual_source={p.relative_to(package).as_posix():p for p in package.rglob('*') if p.is_file()}
        need(set(actual_source)==set(manifest['files'])|{'package-manifest.json'},'whole original qualifier population')
        for rel,pin in manifest['files'].items():
            _,got,_=read(actual_source[rel],pin['sha256']);need(got==pin,'complete qualifier bytes and modes '+rel)
        read(package/'run.py',RUN_SHA)
        before_population=candidate_population(candidate,copied)
        save(evidence/'candidate-before.json',before_population)
        torch_root=DEPENDENCIES
        need(torch_root.is_dir(),'complete original pip-installed pinned Torch reference')
        dependencies_before=dependency_population()
        save(evidence/'dependencies-before.json',dependencies_before)
        sys.path[:0]=[str(package),str(DEPENDENCIES)]
        result.update(qualifier_manifest=package_pin,explicit_import_roots=[str(package),str(DEPENDENCIES)],
                      inherited_pythonpath_used=False,initial_sys_path=list(sys.path))
        argv=[str(package/'run.py'),'--repository',str(candidate),
            '--candidate',assembly['candidate712'],'--build-directory',assembly['build'],
            '--tool-build','/var/tmp/HeptaTorch-original-generator131-current3632-separate-tools-v1/build-v1',
            '--stack-build','/var/tmp/HeptaTorch-original-generator131-current3632-separate-tools-v1/build-v1/stack-build',
            '--original-package-root',assembly['original26'],
            '--expected-native-sha256','b689e489a4c3aae20161effccabfa24cea4a04051c8ef4806aba22d37489b057',
            '--expected-build-sha256','54803e9359ef508c343e77841e0c671f0a7f0b7e08306749add730cad8cb9f8e',
            '--expected-tool-build-sha256','0aa76551646122a3a9cdf46e8cc66cf794a24e0fa3f0f093b54299c1dabb699b',
            '--group','all','--output',str(ROOT/'actual-v1')]
        result['original_entry_argv']=argv;save(evidence/'launch.json',result)
        print(json.dumps(dict(state='STARTING_ORIGINAL_ALL131',source_commit=SOURCE_COMMIT,argv=argv)),flush=True)
        sys.argv=argv
        try:
            runpy.run_path(str(package/'run.py'),run_name='__main__')
            code=0
        except SystemExit as exc:
            need(type(exc.code)is int,'integer original exit');code=exc.code
        result['original_entry_exit_code']=code
        need(code==0,'original all131 entry and complete independent population must pass')
        torch_module=sys.modules['torch'];torch_c=sys.modules['torch._C']
        need(Path(torch_module.__file__).resolve(strict=True)==torch_root/'torch/__init__.py'
             and Path(torch_c.__file__).resolve(strict=True)==torch_root/'torch/_C.cpython-312-x86_64-linux-gnu.so',
             'actual Torch and native extension both loaded from the complete original pip installation')
        result['actual_torch_origins']=dict(torch=torch_module.__file__,native_extension=torch_c.__file__)
        result['status']='PASS_ORIGINAL_ALL131_AND_INDEPENDENT_POPULATION_RAW_READBACK'
    except BaseException:
        result['error']=traceback.format_exc();code=1
    finally:
        try:
            if before_population is not None:
                after=candidate_population(candidate,copied);save(evidence/'candidate-after.json',after)
                need(after==before_population,'all18858 candidate bytes, modes and physical identity unchanged')
                result['complete_candidate_unchanged']=True
            if dependencies_before is not None:
                dependencies_after=dependency_population();save(evidence/'dependencies-after.json',dependencies_after)
                need(dependencies_after==dependencies_before,'every original dependency byte, mode and physical identity unchanged')
                result['complete_dependencies_unchanged']=True
            if 'python' in result:
                _,pin,physical=read(Path(PYTHON),PYTHON_SHA)
                need(pin==result['python']['identity'] and physical==result['python']['physical'],'whole original Python remains unchanged')
                result['python_unchanged']=True
        except BaseException:
            result['input_recheck_error']=traceback.format_exc();result['status']='FAIL';code=1
        save(evidence/'report.json',result)
        print(json.dumps({k:result.get(k)for k in ('status','original_entry_exit_code','complete_candidate_unchanged','error','input_recheck_error')}),flush=True)
    return code

if __name__=='__main__':
    raise SystemExit(main())
