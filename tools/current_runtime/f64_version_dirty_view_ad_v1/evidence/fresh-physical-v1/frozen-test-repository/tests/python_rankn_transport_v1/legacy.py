"""Original public cases with an explicit successor of the rank-limit control."""
from pathlib import Path
import argparse,ast,hashlib,json,sys,traceback
ROOT=Path(__file__).resolve().parent
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def main():
    p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument('--binary',required=True,type=Path);p.add_argument('--sha256',required=True);p.add_argument('--output',required=True,type=Path)
    p.add_argument('--bindings',type=Path,default=ROOT.parents[1]/'bindings/python')
    p.add_argument('--original-cases',type=Path,default=ROOT.parents[1]/'tests/native_python_tensor3844_v1/run_native.py')
    a=p.parse_args();original=a.original_cases.read_bytes();source=original.decode();edits=[]
    native=pin(a.binary.read_bytes());assert native['sha256']==a.sha256
    native_line=next(line for line in source.splitlines()if line.startswith('NATIVE = '))
    pairs=[(native_line,'NATIVE = '+repr(native)),('sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "bindings/python"))','sys.path.insert(0, '+repr(str(a.bindings.resolve()))+')'),('(ValueError, lambda: session.tensor([[[[[1.]]]]])),','(ValueError, lambda: session.from_bytes(struct.pack("<f", 1.), (1,) * 65)),')]
    for old,new in pairs:
        assert source.count(old)==1;source=source.replace(old,new,1);edits.append(dict(before=old,after=new,count=1))
    restored=source
    for edit in reversed(edits):assert restored.count(edit['after'])==1;restored=restored.replace(edit['after'],edit['before'],1)
    assert restored.encode()==original
    old={n.name:ast.dump(n,include_attributes=False)for n in ast.parse(original).body if isinstance(n,ast.FunctionDef)}
    new={n.name:ast.dump(n,include_attributes=False)for n in ast.parse(source).body if isinstance(n,ast.FunctionDef)}
    assert set(old)==set(new)and[n for n in old if old[n]!=new[n]]==['caller_refusals']
    a.output.mkdir(parents=True,exist_ok=False);(a.output/'original.py').write_bytes(original);(a.output/'successor.py').write_text(source)
    proof=dict(original=pin(original),successor=pin(source.encode()),whole_original_inverse=True,edits=edits,unchanged_functions=sorted(set(old)-{'caller_refusals'}),original_seven_other_caller_controls_unchanged=True,original_main_not_executed=True)
    (a.output/'source-inverse.json').write_text(json.dumps(proof,sort_keys=True,indent=2)+'\n')
    env=dict(__name__='rankn_legacy_case_library',__file__=str(a.output/'successor.py'));exec(compile(source,env['__file__'],'exec'),env)
    ht=env['ht'];assert Path(ht.__file__).resolve()==a.bindings.resolve()/'heptatorch/__init__.py'
    native=pin(a.binary.read_bytes());assert native['sha256']==a.sha256;rows=[]
    for test in env['CASES']:
        row=dict(case=test.__name__,status='FAIL')
        try:
            with ht.TensorSession(a.binary,expected_sha256=a.sha256,trace_directory=a.output/test.__name__,timeout=120)as session:
                test(session);assert session.audit()
            raw=(a.output/test.__name__/'transport.json').read_bytes();terminal=json.loads(raw)
            assert terminal['clean_eof'] and terminal['process_stopped'] and terminal['exit_code']==0 and not terminal['cleanup_errors'] and terminal['binary_before']==terminal['binary_after']==native
            row.update(status='PASS',frames=terminal['completed_frames'],transport=pin(raw))
        except BaseException:row['error']=traceback.format_exc()
        rows.append(row);print(json.dumps(row,sort_keys=True),flush=True)
    report=dict(status='PASS'if all(r['status']=='PASS'for r in rows)else'FAIL',scope='ACTUAL_CLIENT_COMPATIBILITY_CASES_ONLY',cases=rows,total=len(rows),passed=sum(r['status']=='PASS'for r in rows),native=native,source_inverse=pin((a.output/'source-inverse.json').read_bytes()),old_physical_qualification_transferred=False,full_pytorch_frontend_qualified=False)
    (a.output/'report.json').write_text(json.dumps(report,sort_keys=True,indent=2)+'\n');print(json.dumps({k:report[k]for k in('status','total','passed')}))
    return 0 if report['status']=='PASS'else 1
if __name__=='__main__':raise SystemExit(main())
