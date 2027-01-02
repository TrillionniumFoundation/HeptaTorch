#!/usr/bin/env python3
"""Seal exact already-read Git payloads; do not execute the candidate."""
import hashlib,json
from pathlib import Path
D=Path(__file__).resolve().parent
W=D.parents[1]
PREFIX='tools/current_runtime/optimizer_scheduler_v1/constant-lr-v1/d5-composition-v1/'
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
def item(name):
    b=(D/name).read_bytes()
    return dict(path=PREFIX+name,**pin(b))
def main():
    rows={r['path']:r for r in map(json.loads,(W/'GIT_PIN_LOG.jsonl').read_text().splitlines())if r['path'].startswith(PREFIX)and r['path']!=PREFIX+'DELIVERY.json'}
    for path,row in rows.items():
        assert row['whole_Git_readback_equal'] is True
        assert pin(Path(row['local_path']).read_bytes())=={k:row[k]for k in('bytes','sha256','git_blob_sha')},path
    index=json.loads((D/'source-custody-v1/INDEX.json').read_bytes())
    for part in index['parts']:
        row=rows[PREFIX+'source-custody-v1/'+part['path']]
        assert{ k:row[k]for k in('bytes','sha256','git_blob_sha')}==part['content']
    report=json.loads((D/'source-process-v1/result/REPORT.json').read_bytes())
    terminal=json.loads((D/'source-process-v1/TERMINAL.json').read_bytes())
    assert report['status']=='PASS_COMPLETE113_CONSTANTLR_ON_D5_SOURCE_ONLY'
    assert terminal['original_limits']==dict(AS=2147483648,CPU=60,wall=90)
    assert terminal['child_cpu_seconds']==10.808227 and terminal['exit_code']==0 and terminal['stdout_EOF']and terminal['stderr_EOF']
    payload=dict(schema='heptatorch.constantlr.d5-composition.delivery.v1',status='COMPLETE_SOURCE_CLIENT_RELATION_AND_CUSTODY_PASS_NO_NEW_NATIVE',prefix=PREFIX,
      parent=dict(runtime=dict(bytes=16212284,sha256='e5b9115d6d3a8bccdcbc108ba9c4932361804274a3568a2dda4ae809934f9fc2'),PROFILE=dict(bytes=77803,sha256='11d4ba5de88f55bfb9cb208a2e3c9176a2131bfbd321e116a44765b85312b35e',git_blob_sha='2af0927472725034c3fb097ed4ec74e0b57a04e8'),tested_client16_manifest=dict(bytes=3088,sha256='68d76949fc233796ce469681e3a5e05a69d043325872f9a1cba11d8329838ced',git_blob_sha='8d454021c18d8622225d1f2f9d353c704f08a152')),
      implementation=dict(changed_functions=report['changed_functions'],new_functions=[],other4665_complete_bodies_identical=True,other63_complete_units_identical=True,all_ABI_import_export_lists_and_14caps_unchanged=True,unit26_declarations=256),
      source=dict(runtime=report['runtime'],PROFILE=report['profile'],ENTRY=report['entry'],functions=4668,blocks=45304,instructions=215077,units=64,constructor_execution='53010',constructor_report=item('source-process-v1/result/REPORT.json'),terminal=item('source-process-v1/TERMINAL.json'),constructor_limits=terminal['original_limits'],child_CPU_seconds=terminal['child_cpu_seconds'],wall_seconds=terminal['wall_seconds'],stages=['parent load/check','whole runtime and all64 transformation/inverses','complete113 write/readback','candidate load/check','parent and candidate recheck'],separate_10CPU_15wall_256MiB_ENTRY_qualification_claimed_by_this_delivery=False),
      call_census=dict(execution='12710',before=27456,after=27460,math_before=375,math_after=379,report=item('IMPORT_CENSUS_REPORT.json'),complete_proof=item('COMPLETE_IMPORT_CENSUS.zlib.json'),limits=dict(CPU=10,wall=15,AS=268435456)),
      client=dict(files=16,manifest=item('client16-v1/MANIFEST.json'),relation=item('client16-v1/COMPLETE_CLIENT_RELATION.json'),changed_paths=['optim/lr_scheduler.py'],other15_files_equal=True),
      custody=dict(archive=index['archive'],ZIP_members=index['ZIP_members'],expanded_bytes=index['expanded_bytes'],parts=len(index['parts']),index=item('source-custody-v1/INDEX.json'),manifest=item('source-custody-v1/MANIFEST.json'),independent_readback=item('source-custody-v1/INDEPENDENT_READBACK.json'),reader_execution='59946',reader=item('RESTORE_COMPLETE_COMPOSITION.v1.py'),all_parts_whole_Git_readback=True,all162_members_independently_restored=True,physical_identity_inherited=False),
      dependencies=dict(ConstantLR_core_ledger='504b8e83f043bb0456d3d696c29839a72f49f5b2',standalone_reference_native_public24_ledger='cda4bdae52642368378aebe1910c9a5997daa9c8',standalone_application_qualification_inherited=False),
      qualifications=dict(new_native65=False,new_MACHINE64=False,combined_application=False,formal_cgroup=False,full_SOURCE=False,whole_Owner=False,all_PyTorch=False),
      file_count=len(rows),payload_bytes=sum(r['bytes']for r in rows.values()),files=[rows[p]for p in sorted(rows)])
    raw=(json.dumps(payload,indent=2,sort_keys=True)+'\n').encode();out=D/'DELIVERY.json'
    with out.open('xb')as f:assert f.write(raw)==len(raw)
    assert out.read_bytes()==raw
    print(json.dumps(dict(**pin(raw),files=payload['file_count'],payload_bytes=payload['payload_bytes']),sort_keys=True))
if __name__=='__main__':main()
