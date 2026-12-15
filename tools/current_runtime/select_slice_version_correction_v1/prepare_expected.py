#!/usr/bin/env python3
"""Prepare two new expectation literals, preserving old readers and every recipe."""
import ast
import difflib
import hashlib
import json
from pathlib import Path

ROOT=Path(__file__).resolve().parent
WORK=ROOT.parent
ORIGINALS={'select':'native_select_backward60003_v2a/qualification','slice':'native_slice_backward60004_v1/qualification'}
REPLACEMENTS=[(b'out_expect=cases.snapshot(outrow,1)',b'out_expect=cases.snapshot(outrow,0)'),
              (b'expected["output"]=cases.snapshot(cases.zeroed(outrow),2)',
               b'expected["output"]=cases.snapshot(cases.zeroed(outrow),1)')]

def fact(raw):
    return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),
        git_blob_sha1=hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest())

def main():
    results={}
    for operator,relative in ORIGINALS.items():
        origin=WORK/relative;before=(origin/'native_core.py').read_bytes();after=before
        for old,new in REPLACEMENTS:
            assert after.count(old)==1 and new not in after
            after=after.replace(old,new)
        restored=after
        for old,new in reversed(REPLACEMENTS): restored=restored.replace(new,old)
        assert restored==before
        old_ast=ast.parse(before);new_ast=ast.parse(after)
        old_constants=[(n.value,n.lineno,n.col_offset) for n in ast.walk(old_ast) if isinstance(n,ast.Constant)]
        new_constants=[(n.value,n.lineno,n.col_offset) for n in ast.walk(new_ast) if isinstance(n,ast.Constant)]
        changed=[dict(before=x,after=y) for x,y in zip(old_constants,new_constants) if x!=y]
        assert len(old_constants)==len(new_constants) and len(changed)==2
        assert sorted((x['before'][0],x['after'][0]) for x in changed)==[(1,0),(2,1)]
        out=ROOT/'qualification'/operator;out.mkdir(parents=True,exist_ok=False)
        (out/'native_core.before.py').write_bytes(before);(out/'native_core.after.py').write_bytes(after)
        original_files={}
        for name in ['cases.py','source-lock.json','support.py','qualify.py','replay.py']:
            raw=(origin/name).read_bytes();original_files[name]=dict(path=str((origin/name).relative_to(WORK)),**fact(raw))
            if name in ['cases.py','source-lock.json']:
                (out/('original-source-lock.json' if name=='source-lock.json' else name)).write_bytes(raw)
        results[operator]=dict(original_directory=relative,before=fact(before),after=fact(after),
            complete_before=before.decode(),complete_after=after.decode(),
            forward_unified_diff=''.join(difflib.unified_diff(before.decode().splitlines(True),after.decode().splitlines(True),fromfile=relative+'/native_core.py',tofile='new-candidate/'+operator+'/native_core.py')),
            inverse_unified_diff=''.join(difflib.unified_diff(after.decode().splitlines(True),before.decode().splitlines(True),fromfile='new-candidate/'+operator+'/native_core.py',tofile=relative+'/native_core.py')),
            complete_inverse_byte_equal=True,changed_AST_constants=changed,all_other_source_bytes_unchanged=True,
            recipe_cases_byte_unchanged=True,original_files=original_files,
            comparison_equality_unchanged=True,all17fields_unchanged=True,
            source_initial_version_unchanged=0,source_mutated_version_unchanged=1,
            output_initial_version=0,output_after_public_fill_version=1,
            original_records_modified=False,candidate_native_executed=False,
            initial_version_basis='direct original official observation' if operator=='select' else 'pinned official dispatcher source inference; direct slice observation pending')
    report=dict(schema='heptatorch.select-slice-public-version.expected-source-derivation.v1',
        status='PASS_ONLY_TWO_EXPECTATION_LITERALS_PER_OPERATOR',operators=results,
        source_lock_rebinding_required_for_new_core_and_new_product=True,
        new_compiler_or_native_run=False,Torch_run=False,old_pure_run=False)
    (ROOT/'qualification'/'whole-expectation-inverse.json').write_text(json.dumps(report,sort_keys=True,indent=2)+'\n')
    print(json.dumps({k:{'before':v['before'],'after':v['after'],'cases':v['original_files']['cases.py']} for k,v in results.items()},sort_keys=True))

if __name__=='__main__':main()
