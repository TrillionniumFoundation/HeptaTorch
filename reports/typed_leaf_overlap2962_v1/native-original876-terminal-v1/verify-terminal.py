#!/usr/bin/env python3
"""Verify complete original876 terminal/report custody without executing workloads."""
import base64
import hashlib
import json
from pathlib import Path
ROOT=Path(__file__).resolve().parent
def need(value,message):
    if not value:
        raise AssertionError(message)
def pin(raw):
    return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
packet=json.loads((ROOT/'raw-original-report-readback.json').read_bytes())
expected=packet['expected']
need(expected['bytes']==208571 and expected['sha256']=='9844cf6e27d7d02c43dfd949f7040d796bff6e07d2f06c306e56ea5003950918','fixed complete report')
parts=[];offset=0
for result in packet['original_chunks']:
    need(not result.get('isError'),'original chunk SDK succeeded')
    c=json.loads(result['content'][0]['text']);raw=base64.b64decode(c['data_base64'],validate=True)
    need(c['offset']==offset and c['version']==expected['version'] and c['size']==expected['bytes']
         and hashlib.sha256(raw).hexdigest()==c['chunk_sha256'],'each complete immutable original chunk')
    offset+=len(raw);need(c['next_offset']==offset,'contiguous original report')
    parts.append(raw)
need(c['eof'],'original report EOF')
raw=b''.join(parts)
need(pin(raw)=={k:expected[k] for k in ('bytes','sha256')} and raw==(ROOT/'qualification.json').read_bytes(),'whole original report byte equality')
q=json.loads(raw)
terminal=json.loads(packet['original_terminal']['content'][0]['text'])
streams=json.loads(packet['original_streams']['content'][0]['text'])
need(terminal['job_id']=='1a287a33ac0-774e-4587' and terminal['state']=='succeeded' and terminal['exit_code']==0
     and not terminal['timed_out'] and not terminal['cancelled'] and terminal['output_complete'] and terminal['output_durable'],'actual original durable terminal')
stdout=bytes.fromhex(streams['stdout']['bytes_hex'])
stderr=bytes.fromhex(streams['stderr']['bytes_hex'])
need(len(stdout)==streams['stdout']['size']==streams['stdout']['next_offset']==303
     and len(stderr)==streams['stderr']['size']==streams['stderr']['next_offset']==0
     and streams['stdout']['offset']==streams['stderr']['offset']==0
     and streams['stdout']['eof'] and streams['stderr']['eof'],'both original full streams through EOF')
announcement=json.loads(stdout)
need(announcement=={k:q[k] for k in ('frames','native_sha256','owner_observations','source_sha256','status','total_native_cases')},'actual process output and complete report agree')
need(q['status']=='PASS_ACTUAL2962_COMPLETE_ORIGINAL4_32_24_816' and q['total_native_cases']==876
     and q['frames']==35892 and q['owner_observations']==130764,'complete original population')
need(q['source_sha256']=='6cf67cb616a79cfd4d9909ec81f1f623a451654a676c117e9b0da93364fcdb24'
     and q['native_sha256']=='40d102f58658476186b557f30316b40e307d4fa12bc8315e8edfc09d72dd2625'
     and q['objects']==56 and q['native_build_processes']==57 and q['outer_inputs']==18 and q['outer_build_processes']==3,'same actual source/image and original entire cold-binding counts')
need(len(q['terminals'])==4 and all(t['exit_code']==0 and not t['timed_out'] and t['stdout_EOF']
     and t['stderr_EOF'] and t['stderr']['bytes']==0 for t in q['terminals']),'all original child terminals complete')
groups=q['groups'];need([g['name'] for g in groups]==['original-four-active4','original32-and24','original816'],'all original grouped populations')
need([g['qualification']['cases'] for g in groups]==[4,56,816],'no exclusions')
need([g['qualification']['frames'] for g in groups]==[168,2352,33372],'all original protocol frames')
need(groups[0]['qualification']['owner_observations']==636 and groups[1]['qualification']['owner_observations']==8904
     and groups[2]['qualification']['owner_snapshots']==121224,'all original owner observations')
for field in ('all_original_numerical_Version_physical_storage_held_Owner_release_assertions_preserved',
              'complete_source_inverses_and_all56_object_binding_before_after',
              'every_unique_Owner_length_SHA256_gzip_CRC_EOF_verified',
              'original_inner900_and_original816_inner14400_deadlines_unchanged'):
    need(q[field] is True,'original producer predicate '+field)
need(q['prior_numeric_qualification_transferred'] is False and q['full_PyTorch_rewrite_complete'] is False
     and q['new_cold_executed_by_this_driver'] is False,'retain original scope')
report=dict(status='PASS_WHOLE_ORIGINAL876_REPORT_AND_ACTUAL_TERMINAL_READBACK',
    report=pin(raw),job_id=terminal['job_id'],stdout=pin(stdout),stderr=pin(stderr),cases=876,frames=35892,
    owner_observations=130764,source_sha256=q['source_sha256'],native_sha256=q['native_sha256'],
    complete_original_report_read=True,all_reported_group_counts_and_terminals_checked=True,
    producer_performed_complete_Owner_and_binding_checks=True,
    independent_full_raw_original_archive_readback_completed_here=False,
    new_native_or_Torch_execution=False,full_PyTorch_rewrite_complete=False)
(ROOT/'verified-terminal.json').write_text(json.dumps(report,sort_keys=True,indent=2)+'\n')
print(json.dumps(report,sort_keys=True))
