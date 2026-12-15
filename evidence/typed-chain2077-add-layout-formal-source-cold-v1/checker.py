#!/usr/bin/env python3
"""Full source/inverse and actual local SOURCE readback, never compile or run ELF."""
import ast
import hashlib
import json
import os
from pathlib import Path
import stat
import subprocess
import sys

def pin(raw):
    return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),
        git_blob_sha1=hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest())

def funcs(source):
    t=ast.parse(source);lines=source.splitlines(keepends=True)
    return {n.name:''.join(lines[n.lineno-1:n.end_lineno])for n in t.body if isinstance(n,ast.FunctionDef)}

def literal(source,name):
    t=ast.parse(source)
    n=next(n for n in t.body if isinstance(n,ast.Assign)and any(isinstance(x,ast.Name)and x.id==name for x in n.targets))
    allowed=(ast.Constant,ast.Dict,ast.List,ast.Tuple,ast.Load,ast.BinOp,ast.Mult,ast.Add,ast.LShift,ast.UnaryOp,ast.USub,ast.Call,ast.Name,ast.keyword)
    for node in ast.walk(n.value):
        assert isinstance(node,allowed),(name,type(node).__name__)
        if isinstance(node,ast.Name):assert node.id=='dict'
        if isinstance(node,ast.Call):assert isinstance(node.func,ast.Name)and node.func.id=='dict'and not node.args
        if isinstance(node,ast.keyword):assert node.arg is not None
    return eval(compile(ast.Expression(n.value),'fixed-constant','eval'),{'__builtins__':{},'dict':dict})

def stable(path):
    p=Path(path);a=p.lstat()
    sig=lambda s:[s.st_dev,s.st_ino,s.st_size,s.st_mode,s.st_mtime_ns,s.st_ctime_ns,s.st_nlink]
    assert p.is_absolute()and p.resolve(strict=True)==p and stat.S_ISREG(a.st_mode)and a.st_nlink==1
    with p.open('rb')as f:
        assert sig(os.fstat(f.fileno()))==sig(a)
        raw=f.read();assert sig(os.fstat(f.fileno()))==sig(a)
    assert len(raw)==a.st_size and sig(p.lstat())==sig(a)
    return raw,dict(path=str(p),mode=stat.S_IMODE(a.st_mode),physical=sig(a),**pin(raw))

def main():
    package=Path(sys.argv[1]).resolve(strict=True);actual=Path(sys.argv[2]).resolve(strict=True)
    out=Path(sys.argv[3]);rraw=(package/'complete-review.json').read_bytes();r=json.loads(rraw)
    manifest=json.loads((package/'publication-manifest.json').read_bytes())
    assert len(manifest)==len(r['generated_files'])==12 and len(r['complete_inputs'])==32 and len(r['exact33_input_manifest'])==33
    keys=('bytes','sha256','git_blob_sha1');inputs={}
    for name,row in r['complete_inputs'].items():
        raw=row['text'].encode();expected={k:row[k]for k in keys}
        assert pin(raw)==expected==r['exact33_input_manifest'][name]
        assert (package/'files'/name).read_bytes()==raw
        inputs[name]=expected
    for name,expected in r['binary_inputs'].items():
        assert pin((package/'files'/name).read_bytes())==expected==r['exact33_input_manifest'][name]
        inputs[name]=expected
    py=0
    for name,row in r['generated_files'].items():
        raw=row['text'].encode();expected={k:row[k]for k in keys}
        assert pin(raw)==expected and (package/'files'/name).read_bytes()==raw
        m=next(x for x in manifest if x['path']==name);assert {k:m[k]for k in keys}==expected and m['mode']=='100644'
        if name.endswith('.py'):compile(raw,name,'exec',dont_inherit=True,optimize=0);py+=1
    inverses=[]
    for row in r['full_module_inverses']:
        before=row['before']['text'];after=row['after']['text']
        assert pin(before.encode())=={k:row['before'][k]for k in keys}
        assert pin(after.encode())=={k:row['after'][k]for k in keys}
        f=before.splitlines(keepends=True);b=after.splitlines(keepends=True)
        for e in reversed(row['edits']):
            i,j=e['old_lines'];assert ''.join(f[i:j])==e['before'];f[i:j]=e['after'].splitlines(keepends=True)
            i,j=e['new_lines'];assert ''.join(b[i:j])==e['after'];b[i:j]=e['before'].splitlines(keepends=True)
        assert ''.join(f)==after and ''.join(b)==before
        if row['path'].endswith('.py'):
            a,z=funcs(before),funcs(after);assert a.keys()==z.keys()
            same=[k for k in a if a[k]==z[k]]
            basename=Path(row['path']).name
            expected={'build.py':r['preserved_build_functions'],'source.py':r['preserved_source_pair_helpers']['source.py'],
              'pair.py':r['preserved_source_pair_helpers']['pair.py'],'artifacts38.py':r['preserved_reader_functions']}[basename]
            assert same==expected
            if basename=='build.py':
                assert literal(before,'PROCESS_LIMITS')==literal(after,'PROCESS_LIMITS')==r['original_process_limits']
                assert literal(before,'BACKEND_LIMITS')==literal(after,'BACKEND_LIMITS')==r['original_backend_limits']
                for k in ('TOOL_PINS','ARCHIVE','ARCHIVE_PIN','EXTERNALS'):assert literal(before,k)==literal(after,k)
        inverses.append(dict(path=row['path'],whole_edits=len(row['edits'])))
    assert len(r['full_module_inverses'])==11 and len(r['complete_added_files'])==1
    added=r['complete_added_files'][0]
    assert added['path']=='tools/ci/typed_chain2077_add_layout_cold_v1/lineage/final2075-v2-to-add2077.json'
    assert added['text']==r['generated_files'][added['path']]['text']
    assert pin(added['text'].encode())=={k:added[k]for k in keys}
    build_text=r['generated_files']['tools/ci/typed_chain2077_add_layout_cold_v1/build.py']['text']
    assert len(literal(build_text,'FIXED'))==24
    assert literal(build_text,'CANDIDATE')=='tools/current_runtime/typed_view_chain218_v1/add_layout2077_v1/generated/aggregate.hepta'
    assert literal(r['generated_files']['tools/ci/typed_chain2077_add_layout_cold_v1/artifacts38.py']['text'],'FUNCTIONS')==2077
    wf=next(row['text']for name,row in r['generated_files'].items()if name.startswith('.github/workflows/'))
    body=wf.split('    paths:\n',1)[1].split('\npermissions:',1)[0]
    paths=[x.strip()[2:]for x in body.splitlines()if x.strip().startswith('- ')]
    assert len(paths)==34 and set(paths)==set(inputs)|{'.github/workflows/typed-chain2077-add-layout-v1-source-cold.yml'}
    assert 'branches: [codex/hia-native-20261210-closure]'in wf or 'branches: ["codex/hia-native-20261210-closure"]'in wf or 'branches:\n      - codex/hia-native-20261210-closure'in wf
    expected_line=next(x.strip()for x in wf.splitlines()if x.strip().startswith('expected = '))
    expected=json.loads(expected_line[len('expected = '):]);assert expected=={n:[p['bytes'],p['sha256']]for n,p in inputs.items()}
    lines=wf.splitlines();blocks=[];i=0
    while i<len(lines):
        if lines[i].strip()=='run: |':
            j=i+1;block=[]
            while j<len(lines)and(lines[j].startswith('          ')or not lines[j].strip()):
                block.append(lines[j][10:]if lines[j].startswith('          ')else '');j+=1
            script='\n'.join(block)+'\n';p=subprocess.run(['bash','-n'],input=script,text=True,capture_output=True)
            assert p.returncode==0,p.stderr;blocks.append(dict(lines=len(block),bytes=len(script.encode()),sha256=hashlib.sha256(script.encode()).hexdigest()));i=j
        else:i+=1
    report_raw,report_record=stable(actual/'report.json');report=json.loads(report_raw)
    assert report['status']=='PASS_FORMAL_SOURCE_ONLY'and report['source']==r['source']
    assert (report['functions'],report['blocks'],report['instructions'],report['units'])==(2077,22721,89254,38)
    assert report['core_units']==36 and report['external_support_units']==2 and report['unchanged_functions']==2071
    assert report['changed_functions']==['tad218_create_add','tad218_backward']and report['added_functions']==['tad218_add_layout_compare','tad218_add_output','tad218_leaf_edge','tad218_gradient_policy']
    assert report['predicted_units_fully_matched']and report['all_inputs_and_generated_sources_rechecked']
    for name in ('compiler_executed','linker_executed','result_executable_executed','Torch_executed','runtime_qualified','historical_qualification_transferred'):assert report[name]is False
    assert len(report['bound_input_inventory'])==28 and len(report['generated_input_inventory'])==44 and len(report['complete_output_inventory'])==47
    rows={}
    for key in ('bound_input_inventory','generated_input_inventory','complete_output_inventory'):
        for name,before in report[key].items():
            path=before['path']
            assert path == (str(actual/name) if key=='complete_output_inventory' else name)
            raw,row=stable(path);assert row==before
            if path in rows:assert rows[path]==row
            rows[path]=row
    stage=report['stages'];assert len(stage)==1
    stage=stage[0];receipt=json.loads(stable(stage['actual']['receipt']['path'])[0]);assert receipt==stage['actual']['original']
    assert receipt['exit_code']==0 and receipt['stdout_EOF']and receipt['stderr_EOF']and receipt['started']and not receipt['forced_cleanup']
    for stream in ('stdout','stderr'):
        raw,row=stable(stage['actual']['streams'][stream]['path']);assert row==stage['actual']['streams'][stream]
        assert len(raw)==receipt[stream+'_bytes']and hashlib.sha256(raw).hexdigest()==receipt[stream+'_sha256']
    result=dict(schema='heptatorch.formal2077.complete-package-and-local-SOURCE-review.v1',status='PASS_FULL_SOURCE_PACKAGE_AND_ACTUAL_LOCAL_FORMAL_SOURCE',
       review=pin(rraw),publication_files=12,complete_workflow_inputs=33,source_only_python_modules=py,
       whole_module_inverses=inverses,unchanged_helpers=r['preserved_build_functions'],reader_functions=r['preserved_reader_functions'],
       exact_trigger_paths=34,bash_blocks_checked=blocks,
       source=r['source'],functions=2077,blocks=22721,instructions=89254,original_partitioner_units=38,
       actual_formal_SOURCE_report=report_record,full_unchanged_physical_inputs_outputs=len(rows),bound_inputs=28,generated=44,output_inventory=47,
       original_partition_process_receipt=stage['actual'],source_policy_completed=True,compiler_or_linker_executed=False,
       candidate_or_Torch_executed=False,new_formal_CI=None,actual_formal_CI_ELF=None,
       source_only_local_execution_environment=report['interpreter'],local_context_not_ai395_or_GitHub_runner=True)
    raw=(json.dumps(result,sort_keys=True,indent=2)+'\n').encode()
    with out.open('xb')as f:f.write(raw)
    print(json.dumps(dict(status=result['status'],result=pin(raw),source=r['source'],publication12=True,inputs33=True,actual_local_SOURCE=True,cold=False),sort_keys=True))

if __name__=='__main__':main()

