#!/usr/bin/env python3
"""Derive independent ordinary-API Version corrections; never execute HIA/Torch."""
import hashlib
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parent
WORK = ROOT.parent
FUNCTION = re.compile(rb'(?ms)^fn ([A-Za-z0-9_]+)\(.*?^end\n')
PARENTS = {
    'standalone2314': dict(path='native_select_backward60003_v2/generated/source-v2/aggregate.hepta',
        functions=2314, bytes=7221013, sha256='2c79be5f8addb18d347d1ae7a31d7692302db653f0904ce98d8869e76e471d9a',
        git_blob_sha1='38a7e59f7a75c5156671cbfaf83975263ad55078', operators=['select']),
    'combined2352': dict(path='scope_main6d117_2352_v1/aggregate.hepta',
        functions=2352, bytes=7321478, sha256='e95b6f387248a918c5b6bfd99ce1a834f28dd256b93c10f14aa6abfd819feeb4',
        git_blob_sha1='5bbef5d23e11c5fa38bf5f4c9ad89d14b4be9376', operators=['select']),
    'combined2364': dict(path='native_slice_backward60004_v1/generated-v1/aggregate.hepta',
        functions=2364, bytes=7358989, sha256='7201c4dee1b9017b22ccbfab0fc310608c6fdbf55819d8eec0f7145b39cc5b18',
        git_blob_sha1='b50a3d895da23fa45c111e7d07ffdabc61f77c1e', operators=['select','slice']),
}

def fact(raw):
    return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),
        git_blob_sha1=hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest())

def save(path, value):
    path.parent.mkdir(parents=True,exist_ok=True)
    assert not path.exists(), str(path)
    path.write_text(json.dumps(value,sort_keys=True,indent=2,ensure_ascii=False)+'\n')

def functions(raw):
    found=list(FUNCTION.finditer(raw));names=[m.group(1).decode() for m in found]
    assert len(set(names))==len(names)
    return {m.group(1).decode():m.group(0) for m in found}

def revised_body(operator, before):
    if operator=='select':
        first,last,branch='v28','v30','v27'
    else:
        first,last,branch='v37','v39','v36'
    old=(f'  branch {branch} version(fill_s,fill_out) failed()\n'
         'block version(version_s:mutbuf,version_out:u64)\n'
         f'  {first}:u64 = call(version_s,version_out) {{"function":"bump_version"}}\n'
         f'  v{int(first[1:])+1}:u64 = const() {{"value":1}}\n'
         f'  {last}:bool = compare.eq({first},v{int(first[1:])+1})\n'
         f'  branch {last} validate(version_s,version_out) failed()\n').encode()
    new=f'  branch {branch} validate(fill_s,fill_out) failed()\n'.encode()
    assert before.count(old)==1
    assert before.count(b'{"function":"bump_version"}')==1
    after=before.replace(old,new)
    assert b'"function":"bump_version"' not in after
    assert after.replace(new,old)==before
    return after,old,new

def main():
    summary={}
    for label, parent in PARENTS.items():
        raw=(WORK/parent['path']).read_bytes()
        assert fact(raw)=={k:parent[k] for k in ('bytes','sha256','git_blob_sha1')}
        old_functions=functions(raw);assert len(old_functions)==parent['functions']
        revised=raw;changes=[]
        for operator in parent['operators']:
            name=f'rankn_{operator}_backward6000{3 if operator=="select" else 4}_make'
            before=old_functions[name];after,old,new=revised_body(operator,before)
            assert revised.count(before)==1
            revised=revised.replace(before,after)
            changes.append(dict(function=name,operator=operator,before=fact(before),after=fact(after),
                complete_before=before.decode(),complete_after=after.decode(),
                removed_block=old.decode(),replacement_edge=new.decode()))
        new_functions=functions(revised)
        assert list(old_functions)==list(new_functions)
        changed=[name for name in old_functions if old_functions[name]!=new_functions[name]]
        assert set(changed)=={row['function'] for row in changes}
        inverse=revised
        for change in reversed(changes):
            after=change['complete_after'].encode();before=change['complete_before'].encode()
            assert inverse.count(after)==1
            inverse=inverse.replace(after,before)
        assert inverse==raw
        out=ROOT/label;out.mkdir(parents=True,exist_ok=False)
        (out/'aggregate.hepta').write_bytes(revised)
        for row in changes:
            (out/(row['function']+'.before.hepta')).write_text(row['complete_before'])
            (out/(row['function']+'.after.hepta')).write_text(row['complete_after'])
        proof=dict(schema='heptatorch.select-slice-public-version.whole-inverse.v1',
            status='PASS_EXACT_SOURCE_DERIVATION_ONLY',parent={**fact(raw),'path':parent['path']},
            candidate=fact(revised),function_count=parent['functions'],changed_function_count=len(changes),
            unchanged_function_count=parent['functions']-len(changes),function_order_unchanged=True,
            complete_inverse_restores_exact_parent=True,changes=changes,
            all_functions=[dict(name=name,before=fact(old_functions[name]),after=fact(new_functions[name]),
                unchanged=old_functions[name]==new_functions[name]) for name in old_functions],
            operations_changed=['omit internal construction-time output Version bump'],
            routing_unchanged=True,public_mutation_version_increment_unchanged=True,
            old_comparator_changed=False,old_records_changed=False,native_executed=False,Torch_executed=False,
            candidate_build=None,candidate_native=None,official_slice_observation=None)
        save(out/'whole-inverse.json',proof)
        summary[label]=dict(parent=proof['parent'],candidate=proof['candidate'],
            function_count=parent['functions'],changed_functions=changed,
            complete_inverse=fact((out/'whole-inverse.json').read_bytes()),candidate_build=None,candidate_native=None)
    save(ROOT/'source-candidates.json',dict(schema='heptatorch.select-slice-public-version.candidates.v1',
        candidates=summary,priority_candidate='combined2364',
        evidence_run=49601898345,evidence_job=152747199286,
        select_initial_version_zero='actual_direct_aten_observation',
        slice_initial_version_zero='pinned_official_dispatch_source_inference_not_actual_capture',
        design_pytorch_commit='31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457',
        observed_reference_pytorch_commit='d0f2af8b66b20da4baa50644c0cd3f887a2eae2e',
        original_failure_preserved=True,native_executed=False,Torch_executed=False,ref_written=False))
    print(json.dumps(summary,sort_keys=True))

if __name__=='__main__': main()
