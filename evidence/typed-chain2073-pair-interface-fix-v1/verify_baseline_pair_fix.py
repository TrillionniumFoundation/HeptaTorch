#!/usr/bin/env python3
"""Recheck full inverses and run only real pair identity guards + whole ELF read."""
import ast
import hashlib
import json
from pathlib import Path
import sys

def pin(raw):
    return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),
        git_blob_sha1=hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest())

def functions(source):
    tree=ast.parse(source)
    return {n.name:ast.get_source_segment(source,n) for n in tree.body if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef))}

def assertions(source):
    tree=ast.parse(source)
    f=next(n for n in tree.body if isinstance(n,ast.FunctionDef)and n.name=='original_pair')
    nodes=[]; started=False
    for n in f.body:
        if isinstance(n,ast.Expr)and isinstance(n.value,ast.Call)and isinstance(n.value.func,ast.Name)and n.value.func.id=='need':
            started=True
        if started and not isinstance(n,ast.Return): nodes.append(n)
    assert len(nodes)in(2,4)
    return compile(ast.fix_missing_locations(ast.Module(body=nodes,type_ignores=[])),'original_pair.actual-identity-tail','exec')

def main():
    review_path=Path(sys.argv[1]).resolve(strict=True)
    root=Path(sys.argv[2]).resolve(strict=True)
    result_path=Path(sys.argv[3])
    raw=review_path.read_bytes(); review=json.loads(raw)
    assert len(review['files'])==3
    byname={r['path']:r for r in review['files']}
    for row in review['files']:
        for phase in ('before','after'):
            assert pin(row[phase]['text'].encode())=={k:row[phase][k]for k in ('bytes','sha256','git_blob_sha1')}
        source=row['before']['text']
        for edit in row['edits']:
            assert source.count(edit['before'])==1
            source=source.replace(edit['before'],edit['after'])
        assert source==row['after']['text']
        for edit in reversed(row['edits']):
            assert source.count(edit['after'])==1
            source=source.replace(edit['after'],edit['before'])
        assert source==row['before']['text']
    CI='tools/ci/typed_chain2073_native_ci_v1/ci.py'
    LOCK='tools/ci/typed_chain2073_native_ci_v1/source-lock.json'
    WF='.github/workflows/typed-chain2073-native-baseline.yml'
    before=byname[CI]['before']['text'];after=byname[CI]['after']['text']
    bf=functions(before);af=functions(after)
    assert bf.keys()==af.keys()
    assert [k for k in bf if bf[k]!=af[k]]==['original_pair']
    lock_before=json.loads(byname[LOCK]['before']['text']);lock_after=json.loads(byname[LOCK]['after']['text'])
    assert len(lock_before['files'])==64
    after_pin={k:byname[CI]['after'][k]for k in ('bytes','sha256','git_blob_sha1')}
    assert lock_after['files'][CI]==after_pin
    lock_after['files'][CI]=lock_before['files'][CI]
    assert lock_after==lock_before
    wf_edits=byname[WF]['edits']; assert len(wf_edits)==1
    old_fixed=ast.literal_eval(wf_edits[0]['before'].strip()[len('fixed = '):])
    new_fixed=ast.literal_eval(wf_edits[0]['after'].strip()[len('fixed = '):])
    assert old_fixed.keys()==new_fixed.keys()=={CI,LOCK}
    for n in (CI,LOCK):
        assert old_fixed[n]=={k:byname[n]['before'][k]for k in ('bytes','sha256','git_blob_sha1')}
        assert new_fixed[n]=={k:byname[n]['after'][k]for k in ('bytes','sha256','git_blob_sha1')}
    ns={'__name__':'baseline_identity_review','__file__':str(review_path.parent/'files'/CI)}
    exec(compile(after,CI,'exec',dont_inherit=True,optimize=0),ns)
    pair_raw,pair_record=ns['read'](root/'pair.json')
    assert pair_record['identity']==dict(bytes=398502,sha256='386a56d2855e7be6ca051e9d94fd254dd7e0a51d4a03164d94237898d29c7b45',git_blob_sha1='d7db798f1f458b53c45930bc28598da411340b4e')
    pair=ns['parse'](pair_raw)
    assert set(pair['native'])=={'bytes','sha256'}
    ns.update(pair=pair,root=root)
    try:
        exec(assertions(before),ns)
    except AssertionError as exc:
        old_error=str(exc)
    else: raise AssertionError('old exact guard must reject actual original two-field pair')
    assert old_error=='complete independently rechecked fresh pair, no numerical promotion'
    exec(assertions(after),ns)
    actual_elf=ns['actual_elf']
    assert actual_elf['identity']==ns['ELF']
    ns['pair']=dict(pair,native=dict(pair['native'],git_blob_sha1=ns['ELF']['git_blob_sha1']))
    try:
        exec(assertions(after),ns)
    except AssertionError as exc: extra_field_rejected=str(exc)
    else:raise AssertionError('new pair schema may not accept an extra third field')
    assert extra_field_rejected==old_error
    result=dict(schema='heptatorch.original2073.actual-pair-elf-interface-readback.v1',
       status='PASS_MINIMAL_INTERFACE_FIX_WITH_ORIGINAL_FULL_PAIR_AND_WHOLE_ELF',
       review=pin(raw),source_files=3,whole_inverses=4,changed_functions=['original_pair'],
       unchanged_ci_functions=len(bf)-1,original_source_lock_files=64,workflow_changed_only_two_bootstrap_pins=True,
       actual_pair=pair_record,actual_elf=actual_elf,pair_exact_two_field_identity=pair['native'],
       original_guard_error=old_error,new_guard_and_whole_elf_read_pass=True,extra_pair_field_rejected=extra_field_rejected,
       full_source_cold_rows=len(pair['complete_rechecked_records']),
       complete_artifact_rows=[len(x)for x in pair['actual_native_artifact_records']],
       original_pair_reader_reexecuted=False,original_pair_report_used_whole=True,
       numerical_or_Owner_predicates_changed=False,reference_or_native_executed=False,
       new_CI_executed=False)
    encoded=(json.dumps(result,sort_keys=True,indent=2)+'\n').encode()
    with result_path.open('xb')as stream:stream.write(encoded)
    print(json.dumps(dict(status=result['status'],result=pin(encoded),old_error=old_error,actual_elf=actual_elf['identity'],unchanged_ci_functions=result['unchanged_ci_functions']),sort_keys=True))

if __name__=='__main__':main()
