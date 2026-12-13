#!/usr/bin/env python3
"""Original 10c63/1104a evidence; old failures and growth snapshots remain unchanged."""
import base64
import hashlib
import json
from pathlib import Path


def need(value,message):
    if not value:raise ValueError('Generator/public192 original evidence: '+message)


def sha(raw):return hashlib.sha256(raw).hexdigest()


def sdk(result):
    need(isinstance(result,dict)and result.get('isError')is not True,'successful original native SDK envelope')
    text=[row['text']for row in result['content']if row['type']=='text']
    need(len(text)==1,'one unmodified original SDK JSON string')
    return json.loads(text[0])


def original_streams(job,request,launch,terminal,pages,state,exit_code,stdout_bytes):
    need(launch['job']['id']==terminal['job_id']==job and launch['audit_recorded']is True
         and launch['job']['launch_state']=='launched'and launch['job']['launch_error']is None,
         'same actual durable job identity')
    for key in ('host','executable','args','cwd','idempotency_key'):
        need(launch['job'][key]==request[key],'same original typed launch field '+key)
    need(launch['job']['env_keys']==sorted(request['env']),'same explicit original environment names')
    need(terminal['state']==state and type(terminal['exit_code'])is int and terminal['exit_code']==exit_code,
         'unchanged actual terminal outcome')
    for key in ('audit_recorded','output_complete','output_durable','terminal_publication_confirmed'):
        need(terminal[key]is True,'complete original publication '+key)
    for key in ('cancelled','timed_out','automatic_retry'):
        need(terminal[key]is False,'no unrecorded retry/cancellation '+key)
    streams={}
    for channel,expected in (('stdout',stdout_bytes),('stderr',0)):
        at,previous_size=0,0;blocks=[]
        for page in pages:
            need(page['job_id']==job and page['audit_recorded']is True,'same original output job')
            row=page[channel];raw=row['text'].encode()
            need(raw==bytes.fromhex(row['bytes_hex'])and row['offset']==at
                 and row['next_offset']==at+len(raw)and previous_size<=row['size']<=expected
                 and row['next_offset']<=row['size']and row['eof']==(row['next_offset']==row['size']),
                 'complete contiguous original growth snapshot')
            blocks.append(raw);at=row['next_offset'];previous_size=row['size']
        need(at==previous_size==expected and terminal['log_bytes'][channel]['seen']==expected
             and terminal['log_bytes'][channel]['stored']==expected and terminal['log_synced'][channel]is True
             and terminal['log_truncated'][channel]is False and terminal['log_errors'][channel]is None,
             'whole final stream with all earlier growth snapshots retained')
        streams[channel]=b''.join(blocks)
    return streams


def completed_post206(authority_raw,report_raw,expected_request,original_root):
    a=json.loads(authority_raw);r=json.loads(report_raw)
    need(a['job_id']=='1a26d50c3df-10ced-10c63'and a['request']==expected_request,
         'the exact completed six-stage request')
    streams=original_streams(a['job_id'],a['request'],json.loads(a['launch_raw']),json.loads(a['terminal_raw']),
        [json.loads(x)for x in a['output_pages_raw']],'succeeded',0,15688)
    need(len(a['output_pages_raw'])==2 and len(r['processes'])==6 and len(r['inputs'])==26371,
         'all original two pages, six stages and complete26371-input final inventory')
    names=['bind-dtype','bind-resources','unique12570-fixed-reference','complete-resource-source-extension',
           'exact-original87-F64-source-extension','complete-unified206-source-seal']
    need([p['name']for p in r['processes']]==names,'all six original stages in their exact order')
    rows=[]
    for p in r['processes']:
        need(p['exit_code']==0 and p['timed_out']is False and p['stdout_EOF']is p['stderr_EOF']is True
             and p['stderr_bytes']==0 and p['timeout_seconds']==7200,'every original source child actually completed')
        rows.extend((dict(stage=p['name'],status='RUNNING',argv=p['argv']),p))
    rows.append({k:v for k,v in r.items()if k not in ('inputs','processes')})
    need([json.loads(line)for line in streams['stdout'].splitlines()]==rows,
         'all thirteen original stdout records equal the complete physical report')
    need(r['status']=='PREPARED_ACTUAL1445_UNIFIED206_WITH_RESOURCE_F64_AND_UNIQUE12570_ONLY'
         and r['prepared']==str(original_root)and r['original_files']==206 and r['original_groups']==35
         and r['original_cases']==16365 and r['F64_cases']==1124 and r['F64_sessions']==1175,
         'the complete original source scope and unchanged denominators')
    for key in ('Torch_executed','native_executed','numerical_qualification_transferred',
                'original_deadlines_and_denominators_changed','full_pytorch_rewrite_complete'):
        need(r[key]is False,'no additional qualification from predecessor '+key)
    return r,dict(job_id=a['job_id'],state='succeeded',exit_code=0,stdout_bytes=15688,stderr_bytes=0,
        whole_original_growth_pages=2,actual_source_processes=6,input_files=26371,
        actual_report_sha256=sha(report_raw),original_authority_sha256=sha(authority_raw))


def failed_original33(capsule_raw,physical_report,expected_request):
    capsule=json.loads(capsule_raw)
    need(capsule['job_id']=='1a26d76b556-10ced-1104a'and len(capsule['files'])==12,
         'complete immutable original33 failure capsule')
    files={}
    for row in capsule['files']:
        raw=row['text'].encode();need(row['name']not in files and len(raw)==row['bytes']and sha(raw)==row['sha256'],
            'every complete original file, never reserialized')
        files[row['name']]=raw
    submission=json.loads(files['original33-actual-submission-v1.json'])
    need(submission['tool']=='mcp__codex_apps__h_process_start'and submission['request']==expected_request,
         'the original exactly submitted typed request')
    launch=sdk(submission['result'])
    terminal=sdk(json.loads(files['original33-status-1797132973156.json'])['result'])
    page=sdk(json.loads(files['original33-output-page-0000-v1.json'])['result'])
    streams=original_streams(capsule['job_id'],expected_request,launch,terminal,[page],'failed',1,4142)
    need(launch['job']['request_digest']==capsule['request_digest']==
         '9e397c65ce7f41a81e5bcdc23534c7ee8ac4060e17faff7ad33aab6226d9bf78',
         'the exact actual failed request digest')
    info=sdk(json.loads(files['original33-report-file-info-v1.json'])['result'])
    at,parts=0,[]
    for index in range(4):
        record=json.loads(files['original33-report-chunk-%04d-v1.json'%index]);request=record['request'];row=sdk(record['result'])
        raw=base64.b64decode(row['data_base64'],validate=True)
        need(request['offset']==row['offset']==at and request['expected_version']==row['version']==info['version']
             and row['path']==request['path']==info['path']and row['size']==info['size']==242889
             and row['next_offset']==at+len(raw)and sha(raw)==row['chunk_sha256']
             and row['eof']==(row['next_offset']==row['size']),
             'all four original physical-report pages')
        parts.append(raw);at=row['next_offset']
    original=b''.join(parts)
    need(at==242889 and original==physical_report==files['original33-report.json']
         and sha(original)==info['sha256']=='b5d8f75200dabb83c4bd9d0085795a338ddcb1e3def205b409565c712e19aead',
         'whole physical original failure report equals both immutable copies')
    r=json.loads(original)
    need(r['status']=='FAIL_SOURCE_PREFLIGHT'and len(r['stages'])==33
         and r['failures']==['generator-current-source'],'the original failed outcome remains failed')
    records=[{k:row[k]for k in ('name','status','seconds')}for row in r['stages']]
    records.append({k:r[k]for k in ('status','failures','source_sha256','native_sha256')})
    need([json.loads(line)for line in streams['stdout'].splitlines()]==records,
         'all thirty-four failed-preflight stdout records equal their original report')
    public=[row for row in r['stages']if row['name']=='public192-complete-reader-source']
    need(len(public)==1 and public[0]['status']=='PASS_SOURCE_ADMISSION_ONLY'
         and public[0]['return_value_serialized']is False and public[0]['result_type']=='_GeneratorContextManager',
         'retain the exact unentered-context marker instead of inventing source-body execution')
    successes=[row for row in r['stages']if row['status']=='PASS_SOURCE_ADMISSION_ONLY']
    failures=[row for row in r['stages']if row['status']=='FAIL']
    need(len(successes)==32 and sum(row['return_value_serialized']is True for row in successes)==31
         and len(failures)==1 and failures[0]['name']=='generator-current-source'
         and 'ValueError: changed pinned support unit: owners' in failures[0]['traceback'],
         'thirty-one serialized source successes, one unentered marker and one actual Generator failure')
    return r,dict(job_id=capsule['job_id'],state='failed',exit_code=1,stdout_bytes=4142,stderr_bytes=0,
        original_reported_PASS_markers=32,serialized_successful_source_results=31,unentered_context_markers=1,
        actual_failed_stages=1,original_outcome_rewritten=False,original_report_sha256=sha(original),
        original_complete_capsule_sha256=sha(capsule_raw))
