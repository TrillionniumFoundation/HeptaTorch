"""Cold-compile a prepared 31-unit candidate and inspect every emitted object."""
from pathlib import Path
import argparse, concurrent.futures, hashlib, importlib.util, json, os, signal
import stat, struct, subprocess, sys, threading, time, traceback

COMPILER='b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f'
LINKER='63ccc847f9e0ae61f2642922d8023e3e75d71ae5a37d66d7a994ee009947fc68'
PARSER='ce3a497d236630c1d819158bba6bf8831afe14c84460ae5b31382018cbc0d21a'
INSPECTOR='71b72260014417db72ffcebd80c86543e257c80d76cdd6c878b41feaa117cf92'
CONTRACT='9ecd0ab8b26dd5d7f7910bf1bd9bf5a470f7974eed946eb118f9e3b0a11c0b95'

def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def stamp(s):return(s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns)
def write(path,value):
    raw=value if isinstance(value,bytes)else(json.dumps(value,sort_keys=True,indent=2)+'\n').encode()
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('xb')as out:out.write(raw)
    assert path.read_bytes()==raw

def main():
    assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
    p=argparse.ArgumentParser(allow_abbrev=False)
    p.add_argument('--source',required=True,type=Path)
    p.add_argument('--source-report-sha256',required=True)
    p.add_argument('--basis',required=True,type=Path)
    p.add_argument('--tool-repository',required=True,type=Path)
    p.add_argument('--output',required=True,type=Path)
    p.add_argument('--workers',type=int,default=4,choices=(1,2,3,4))
    a=p.parse_args();a.output.mkdir(parents=True,exist_ok=False)
    started=time.monotonic();deadline=started+1200;inputs={};input_lock=threading.Lock()
    def read(path,want=None):
        path=Path(path).absolute();before=path.lstat()
        assert stat.S_ISREG(before.st_mode)and not path.is_symlink()and before.st_nlink==1
        raw=path.read_bytes();assert stamp(before)==stamp(path.lstat())
        if isinstance(want,str):assert pin(raw)['sha256']==want,str(path)
        elif want is not None:assert pin(raw)==want,str(path)
        with input_lock:
            row=dict(**pin(raw),physical=list(stamp(before)))
            assert str(path)not in inputs or inputs[str(path)]==row
            inputs[str(path)]=row
        return raw
    def module(path,want,name):
        raw=read(path,want)
        m=importlib.util.module_from_spec(importlib.util.spec_from_file_location(name,path))
        exec(compile(raw,str(path),'exec'),m.__dict__);return m
    P=module(a.tool_repository/'tools/current_runtime/linker_input32_v1/portable.py',PARSER,'original_source_parser')
    I=module(a.tool_repository/'tools/stack_budget/inspect_stack.py',INSPECTOR,'original_stack_inspector')
    contract_raw=read(a.tool_repository/'tools/current_runtime/f64_detach_owner_v1/baseline-contract.json',CONTRACT)
    contract=json.loads(contract_raw);limits=contract['limits']
    write(a.output/'build.executed.py',read(Path(__file__)))
    write(a.output/'baseline-contract.json',contract_raw)
    source_report_raw=read(a.source/'source-report.json',a.source_report_sha256)
    source_report=json.loads(source_report_raw)
    assert source_report['status']=='PASS_COMPLETE_SOURCE_INVERSES_AND_31_UNIT_ADMISSION'
    assert source_report['limits']==limits and source_report['current_unit_count']==31
    derivation=source_report['parser_derivation']
    original_parser=read(a.tool_repository/'tools/current_runtime/linker_input32_v1/portable.py',PARSER)
    current_parser=read(a.source/'sources/current-support-parser.py',derivation['after'])
    old_owner=derivation['old_owner_sha256'].encode();current_owner=derivation['current_owner_sha256'].encode()
    assert old_owner==b'eaa78a22dd04e10a534c02257a8f196e3bc6f721b86e6cd41fbea1f09f0bee1e'
    assert current_owner==b'7270186475f7cabcf7ebd35d70b7a17f47e1d7335cc50fb9e5d72da04ece3806'
    assert original_parser.count(old_owner)==1 and original_parser.replace(old_owner,current_owner,1)==current_parser
    assert current_parser.replace(current_owner,old_owner,1)==original_parser
    P=module(a.source/'sources/current-support-parser.py',derivation['after'],'current_support_source_parser')
    manifest_raw=read(a.source/'manifest.json');manifest=json.loads(manifest_raw)
    runtime,units,source_summary=P.check_sources(manifest,a.source,read)
    assert len(units)==31 and pin(runtime)==source_report['source']
    read(a.source/'full-aggregate.hepta',source_report['full_source'])
    write(a.output/'source-report.json',source_report_raw);write(a.output/'manifest.json',manifest_raw)
    source_before={p:r for p,r in inputs.items()}
    source_rows={entry['name']:(entry,raw,parsed)for entry,raw,parsed in units}
    old_units={r['name']:r for r in contract['units']}
    assert set(source_rows)==set(old_units)
    for name,row in old_units.items():read(a.basis/(name+'.hepta'),row['source']);read(a.basis/(name+'.o'),row['object'])
    for name,sha in(('stack-module-compiler',COMPILER),('stack-linker-session',LINKER)):
        raw=read(a.basis/'toolchain'/name,sha);assert pin(raw)==contract['toolchain'][name]
        write(a.output/'toolchain'/name,raw);(a.output/'toolchain'/name).chmod(0o500)
    external_calls=sum(sum(t.decode()in parsed['imports']for t in P.CALL.findall(raw))for entry,raw,parsed in units)
    assert external_calls==source_report['external_calls']and external_calls<=32768
    control=dict(schema='heptatorch.scan3940.cold-build-request.v1',argv=sys.argv,workers=a.workers,
                 phase_timeout_seconds=1200,per_tool_timeout_seconds=120,python=sys.version,
                 source=pin(runtime),source_report=pin(source_report_raw),manifest=pin(manifest_raw),
                 compiler=contract['toolchain']['stack-module-compiler'],linker=contract['toolchain']['stack-linker-session'],
                 limits=limits,object_reuse=False,command_order=[entry['name']for entry,raw,parsed in units]+['heptatorch'])
    write(a.output/'request.json',control)
    native_records={};records_lock=threading.Lock();processes={};process_lock=threading.Lock()
    stop=threading.Event()
    def run(label,tool,raw,output_path,input_path):
        if stop.is_set():raise RuntimeError('build canceled before '+label)
        remaining=min(120,deadline-time.monotonic());assert remaining>0,'phase timeout'
        process_dir=a.output/'processes'/label;process_dir.mkdir(parents=True,exist_ok=False)
        request=dict(argv=[str(tool)],cwd=str(a.output),environment={'PATH':''},input_path=str(input_path),
                     input=pin(raw),timeout_seconds=remaining,tool=pin(read(tool)))
        write(process_dir/'request.json',request);start=time.monotonic()
        process=subprocess.Popen([str(tool)],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE,
                                 cwd=a.output,env={'PATH':''},start_new_session=True)
        with process_lock:processes[label]=process
        write(process_dir/'started.json',dict(pid=process.pid))
        timeout=False
        try:
            stdout,stderr=process.communicate(input=raw,timeout=remaining)
        except subprocess.TimeoutExpired:
            timeout=True;os.killpg(process.pid,signal.SIGKILL);stdout,stderr=process.communicate()
        finally:
            with process_lock:processes.pop(label,None)
        write(output_path,stdout);write(process_dir/'stderr',stderr)
        record=dict(name=label,pid=process.pid,input=pin(raw),stdout=pin(stdout),stderr=pin(stderr),
                    exit_code=process.returncode,elapsed_seconds=time.monotonic()-start,timed_out=timeout,
                    stdout_eof=True,stderr_eof=True,process_stopped=process.poll()is not None,
                    output_path=str(output_path),input_path=str(input_path))
        write(process_dir/'terminal.json',record)
        with records_lock:native_records[label]=record
        assert not timeout and process.returncode==0 and not stderr,record
        assert stdout[:6]==b'\x7fELF\x02\x01'
        return stdout
    def compile_unit(entry,raw,parsed):
        name=entry['name'];out=a.output/'objects'/(name+'.o')
        obj=run(name,a.output/'toolchain/stack-module-compiler',raw,out,a.source/entry['path'])
        assert len(obj)<=limits['object_bytes']and struct.unpack_from('<H',obj,16)[0]==1
        unchanged=pin(raw)==old_units[name]['source']
        if unchanged:assert pin(obj)==old_units[name]['object'],('unchanged unit object differs',name)
        inspected=I.inspect(raw,obj)
        print(json.dumps(dict(unit=name,status='PASS_NATIVE_COMPILE',unchanged_source=unchanged)),flush=True)
        return obj,inspected,unchanged
    completed={}
    try:
        with concurrent.futures.ThreadPoolExecutor(max_workers=a.workers)as pool:
            futures={pool.submit(compile_unit,*unit):unit[0]['name']for unit in units}
            try:
                for future in concurrent.futures.as_completed(futures,timeout=max(1,deadline-time.monotonic())):
                    completed[futures[future]]=future.result()
            except BaseException:
                stop.set()
                with process_lock:
                    for process in processes.values():
                        if process.poll()is None:os.killpg(process.pid,signal.SIGKILL)
                for future in futures:future.cancel()
                raise
        assert len(completed)==31
        objects=[completed[entry['name']][0]for entry,raw,parsed in units]
        stack=I.longest([completed[entry['name']][1]for entry,raw,parsed in units])
        assert stack['maximum_path_bytes']<=limits['stack_path_bytes']
        assert stack['reserved_helper_and_startup_bytes']==limits['stack_reserve_bytes']
        assert stack['required_stack_bytes']<=limits['stack_bytes']
        request=b'HIACGS01'+struct.pack('<3Q',len(objects),4,0)+b'step'
        request+=b''.join(struct.pack('<Q',len(obj))+obj for obj in objects)
        assert len(objects)<=limits['objects']and len(request)<=limits['link_bytes']
        write(a.output/'link.request.bin',request)
        image=run('heptatorch',a.output/'toolchain/stack-linker-session',request,a.output/'heptatorch',a.output/'link.request.bin')
        assert len(image)<=limits['image_bytes']and struct.unpack_from('<H',image,16)[0]==2
        (a.output/'heptatorch').chmod(0o500)
        for path,row in inputs.items():
            p=Path(path);assert list(stamp(p.lstat()))==row['physical']and pin(p.read_bytes())=={k:row[k]for k in('bytes','sha256')}
        elapsed=time.monotonic()-started;assert elapsed<1200
        records=[native_records[entry['name']]for entry,raw,parsed in units]+[native_records['heptatorch']]
        assert len(records)==32 and all(r['exit_code']==0 and not r['timed_out']for r in records)
        report=dict(schema='heptatorch.scan3940.native-cold-build.v1',status='PASS_NATIVE_COLD_BUILD_ONLY',
                    source=pin(runtime),full_source=source_report['full_source'],native=pin(image),
                    units=31,tool_processes=32,workers=a.workers,object_reuse=False,
                    unchanged_objects=sum(int(x[2])for x in completed.values()),external_calls=external_calls,
                    elapsed_seconds=elapsed,phase_timeout_seconds=1200,per_tool_timeout_seconds=120,
                    limits=limits,source_admission=source_summary,
                    stack={k:v for k,v in stack.items()if k!='per_function_path_bytes'},
                    processes=records,inputs=inputs,all_inputs_unchanged=True,
                    numerical_qualification=False,old_physical_qualification_transferred=False,
                    full_pytorch_rewrite_complete=False)
        write(a.output/'report.json',report)
        print(json.dumps({k:v for k,v in report.items()if k not in('inputs','processes','source_admission')},sort_keys=True),flush=True)
    except BaseException:
        write(a.output/'failure.json',dict(status='FAIL',traceback=traceback.format_exc(),elapsed_seconds=time.monotonic()-started,
                                         completed_units=sorted(completed),processes=native_records,
                                         native_qualification=False,numerical_qualification=False))
        raise

if __name__=='__main__':main()
