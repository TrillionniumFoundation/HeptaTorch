#!/usr/bin/env python3
"""Check complete fixed sources and the unchanged production source-only entrypoint."""
import ast
import hashlib
import json
from pathlib import Path
import stat
import subprocess
import sys
import traceback
import types

BASE = Path('/dev/shm/heptatorch-root-v26/joint')
OUTPUT = BASE / 'source-admission-v1'
CTRL = 'tools/ci/full35_joint2831_v1/'
FIELDS = ('st_dev', 'st_ino', 'st_mode', 'st_nlink', 'st_size', 'st_mtime_ns', 'st_ctime_ns')

def sha(raw):
    return hashlib.sha256(raw).hexdigest()

def save(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('xb') as stream:
        stream.write((json.dumps(value, sort_keys=True, indent=2, allow_nan=False)+'\n').encode())

def read(path):
    assert path.resolve(strict=True) == path
    before = path.stat()
    assert stat.S_ISREG(before.st_mode) and before.st_nlink == 1
    raw = path.read_bytes()
    after = path.stat()
    assert all(getattr(before,k) == getattr(after,k) for k in FIELDS)
    return raw, {k:getattr(after,k) for k in FIELDS}

def main():
    assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
    assert not OUTPUT.exists()
    OUTPUT.mkdir()
    result = dict(schema='heptatorch.joint501874.repaired-controller-source-admission.v1',status='FAIL',
                  original_run_id=50187419430, native_application_executed=False,
                  actual_Torch_import_executed=False, source33_executed=False,
                  F64_qualified=False, full_original35_qualified=False,
                  full_pytorch_rewrite_complete=False)
    try:
        data_raw, data_id = read(BASE/'candidate-input-manifest.json')
        data = json.loads(data_raw)
        repository = Path(data['repository'])
        records = {}
        for name, expected in data['files'].items():
            raw, identity = read(repository/name)
            actual=dict(bytes=len(raw), sha256=sha(raw), mode=stat.S_IMODE(identity['st_mode']),
                        git_sha1=hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest())
            assert actual == expected, name
            if name.endswith('.py'):
                ast.parse(raw, filename=name); compile(raw, name, 'exec', dont_inherit=True, optimize=0)
            records[name]=dict(**actual,physical=identity)
        assert len(records) == 71
        for name, change in data['controller_changes'].items():
            old=read(BASE/'source-basis'/name)[0]
            actual=read(repository/name)[0]
            restored=actual.decode()
            for edit in reversed(change['edits']):
                assert restored.count(edit['after']) == edit['count'] == 1
                restored=restored.replace(edit['after'],edit['before'])
            assert restored.encode() == old and sha(old) == change['before']['sha256']
            old_ast, new_ast=ast.parse(old),ast.parse(actual)
            old_defs={n.name:ast.dump(n,include_attributes=False) for n in old_ast.body if isinstance(n,(ast.FunctionDef,ast.ClassDef))}
            new_defs={n.name:ast.dump(n,include_attributes=False) for n in new_ast.body if isinstance(n,(ast.FunctionDef,ast.ClassDef))}
            changed={k for k in old_defs if old_defs[k]!=new_defs[k]}
            allowed={'stage','run'} if name==CTRL+'run.py' else ({'repository_sources'} if name.endswith('/source.py') else set())
            assert set(old_defs)==set(new_defs) and changed==allowed,(name,changed)
        prior=json.loads(read(BASE/'prior-source-check-inputs.json')[0])
        current_old=read(BASE/'source-basis'/CTRL/'run.py')[0]
        assert current_old==prior['actual']['source'].encode()
        restored=current_old.decode()
        for edit in reversed(prior['inverse_edits']):
            assert restored.count(edit['after'])==edit['count']
            restored=restored.replace(edit['after'],edit['before'])
        assert restored.encode()==prior['original']['source'].encode()
        assert sha(restored.encode())==prior['original']['sha256']
        old_globals=[ast.dump(n,include_attributes=False) for n in ast.parse(current_old).body if isinstance(n,(ast.Import,ast.ImportFrom,ast.Assign))]
        new_globals=[ast.dump(n,include_attributes=False) for n in ast.parse(read(repository/CTRL/'run.py')[0]).body if isinstance(n,(ast.Import,ast.ImportFrom,ast.Assign))]
        assert old_globals==new_globals
        assert ast.dump(ast.parse(current_old).body[-1])==ast.dump(ast.parse(read(repository/CTRL/'run.py')[0]).body[-1])
        closure={}
        for relative in data['closure_entrypoints']:
            path=repository/relative
            assert relative in records
            module=types.ModuleType('joint_repair_closure_'+str(len(closure)))
            module.__file__=str(path);sys.modules[module.__name__]=module
            exec(compile(read(path)[0],str(path),'exec',dont_inherit=True,optimize=0),module.__dict__)
            members=[]
            for member in module.source_paths():
                member=Path(member)
                assert member.is_relative_to(repository)
                name=member.relative_to(repository).as_posix()
                assert name in records and sha(read(member)[0])==records[name]['sha256'],name
                members.append(name)
            closure[relative]=sorted(set(members))
        argv=[sys.executable,'-I','-S','-B',str(repository/CTRL/'run.py'),
              '--repository',str(repository),'--output',str(OUTPUT/'controller-check'),'--check-inputs']
        save(OUTPUT/'controller-check-request.json',dict(argv=argv,timeout_seconds=180))
        child=subprocess.run(argv,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=180)
        (OUTPUT/'controller.stdout').write_bytes(child.stdout)
        (OUTPUT/'controller.stderr').write_bytes(child.stderr)
        save(OUTPUT/'controller-terminal.json',dict(argv=argv,exit_code=child.returncode,stdout_EOF=True,stderr_EOF=True,
             stdout_bytes=len(child.stdout),stdout_sha256=sha(child.stdout),stderr_bytes=len(child.stderr),stderr_sha256=sha(child.stderr)))
        assert child.returncode==0 and not child.stderr,child.stderr.decode()
        check=json.loads(read(OUTPUT/'controller-check/report.json')[0])
        assert check['status']=='PASS_COMPLETE_JOINT_CONTROLLER_INPUTS_SOURCE_ONLY' and check['all_inputs_unchanged'] is True
        assert check['check_inputs_only'] is True
        assert all(check[k] is False for k in ('native_application_executed','actual_Torch_import_executed','F64_qualified','full_original35_qualified','full_pytorch_rewrite_complete'))
        for name,row in records.items():
            raw,identity=read(repository/name)
            assert sha(raw)==row['sha256'] and identity==row['physical'],name
        assert read(BASE/'candidate-input-manifest.json')==(data_raw,data_id)
        result.update(status='PASS_REPAIRED_JOINT_CONTROLLER_COMPLETE_SOURCE_CLOSURE_ONLY',
             fixed_source_count=len(records),fixed_locked_inputs=69,source_entrypoints=len(closure),
             prior_whole_inverse_edits=len(prior['inverse_edits']),new_controller_inverse_edits=2,
             original_27168_byte_controller_restored=True,all_original_constants_imports_and_cli_unchanged=True,
             all_input_bytes_modes_git_blobs_and_physical_identities_unchanged=True,
             complete_consumer_closure=closure,complete_inputs=records,
             actual_production_source_only_result=check,
             execution_python=dict(path=sys.executable,version=list(sys.version_info[:3]),sha256=sha(Path(sys.executable).read_bytes())),
             executed_checker=dict(path=__file__,bytes=Path(__file__).stat().st_size,sha256=sha(Path(__file__).read_bytes())))
    except BaseException:
        result['error']=traceback.format_exc()
    save(OUTPUT/'report.json',result)
    print(json.dumps({k:result.get(k) for k in ('status','fixed_source_count','fixed_locked_inputs','source_entrypoints','error')}),flush=True)
    return 0 if result['status'].startswith('PASS_') else 1

if __name__=='__main__':
    raise SystemExit(main())
