"""Execute every unchanged 720+96 finite regression with complete raw readback."""
import argparse,hashlib,json,sys,types
from pathlib import Path

HERE=Path(__file__).resolve().parent
def pin(path):
    raw=Path(path).read_bytes();return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def need(value,message):
    if not value:raise AssertionError(message)
def load(path,name,expected):
    raw=path.read_bytes();need(pin(path)==expected,'entire original helper identity')
    module=types.ModuleType(name);module.__file__=str(path)
    exec(compile(raw,str(path),'exec',dont_inherit=True,optimize=0),module.__dict__)
    need(path.read_bytes()==raw,'whole imported helper unchanged');return module
def save(path,value):
    with path.open('x')as f:json.dump(value,f,sort_keys=True,indent=2);f.write('\n')
def main():
    p=argparse.ArgumentParser(allow_abbrev=False)
    p.add_argument('--build',type=Path,required=True);p.add_argument('--output',type=Path,required=True)
    a=p.parse_args();need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
        'isolated execution with original assertions')
    output=a.output.absolute();output.mkdir(exist_ok=False)
    manifest=json.loads((HERE/'population-manifest.json').read_bytes());need(manifest['cases']==816,'all eight original populations')
    process=load(HERE/'current_runtime_process.py','original_complete_process_supervisor',manifest['process'])
    owners=load(HERE/'read-all-owners.py','original_complete_owner_reader',manifest['owner_reader'])
    rows=[];readbacks=[]
    for row in manifest['populations']:
        group=output/row['name'];group.mkdir();directory=group/'process';directory.mkdir()
        command=[sys.executable,'-I','-S','-B',str(HERE/'run-population-once.py'),
            '--population',row['name'],'--build',str(a.build.resolve(strict=True)),
            '--output',str(group/'result')]
        save(directory/'request.json',dict(argv=command,cwd=str(HERE),timeout_seconds=1500,
            original_population_supervisor=row['supervisor'],original_reference=row['reference']))
        print(json.dumps(dict(stage='starting',population=row['name'],cases=row['cases'])),flush=True)
        terminal=process.execute(command,directory,1500,cwd=HERE)
        save(directory/'terminal.json',terminal)
        clean=(terminal['started']and terminal['exit_code']==0 and terminal['stdout_EOF']and terminal['stderr_EOF']
            and terminal['stderr_bytes']==0 and not terminal.get('timed_out')and not terminal.get('forced_cleanup')
            and not terminal.get('cleanup_errors')and not terminal.get('running_descendants_after_cleanup'))
        if not clean:
            save(output/'failure.json',dict(population=row['name'],terminal=terminal,
                previous_complete_populations=rows,numerical_qualification_granted=False))
            raise RuntimeError('original regression process failed: '+row['name'])
        actual=group/'result/native-v1/actual'
        readback=owners.check(actual);readback['population']=row['name'];readbacks.append(readback)
        save(group/'complete-owner-readback.json',readback)
        summary=json.loads((group/'result/summary.json').read_bytes());rows.append(summary)
        print(json.dumps(dict(stage='complete',population=row['name'],cases=summary['cases'],
            frames=summary['frames'],whole_owner_readback=readback)),flush=True)
    need(len(rows)==8 and sum(r['cases']for r in rows)==816,'complete original 720 plus multiplezero96')
    summary=dict(status='PASS_ACTUAL2894_ALL816_UNCHANGED_NATIVE_REGRESSIONS',cases=816,populations=rows,
        source_sha256=manifest['source_sha256'],native_sha256=manifest['native_sha256'],
        frames=sum(r['frames']for r in rows),owner_snapshots=sum(r['owner_snapshots']for r in rows),
        owner_logical_bytes=sum(r['owner_logical_bytes']for r in rows),
        all_original_numerical_and_owner_predicates_unchanged=True,
        complete_original_and2894_artifact_binding_before_after=True,
        actual_native_executed=True,prior_native_PASS_transferred=False,
        complete_owner_readback=readbacks,full_pytorch_rewrite_complete=False)
    save(output/'summary.json',summary);print(json.dumps(summary),flush=True)
if __name__=='__main__':main()
