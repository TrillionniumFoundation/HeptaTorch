"""Verify the complete finite resource7 control packet without executing workloads."""
from pathlib import Path
import ast
import hashlib
import json

ROOT = Path(__file__).resolve().parent
def need(ok, message):
    if not ok: raise ValueError(message)
def raw(name): return (ROOT / name).read_bytes()
def sha(value): return hashlib.sha256(value).hexdigest()
def data(name): return json.loads(raw(name))
def sdk(name):
    value=data(name);need(not value.get('isError'),'successful SDK '+name)
    return value.get('structuredContent') or json.loads(''.join(row['text'] for row in value['content'] if row['type']=='text'))

def check_inverse(before, after, ledger):
    need(len(before)==ledger['original_bytes'] and sha(before)==ledger['original_sha256'],'entire inverse input')
    need(len(after)==ledger['derived_bytes'] and sha(after)==ledger['derived_sha256'],'entire inverse output')
    restored=after
    for edit in reversed(ledger['edits']):
        old,new=bytes.fromhex(edit['before_hex']),bytes.fromhex(edit['after_hex'])
        need(restored.count(new)==edit['count']==1,'one exact inverse source span')
        restored=restored.replace(new,old,1)
    need(restored==before and ledger['whole_file_inverse_exact'] is True,'every original byte recovered')

def main():
    scope=data('scope.json')
    need(scope['native_execution_count']==1 and scope['all_failures_retained'] is True,'one actual workload and retained failures')
    need(scope['full_reports_and_complete_custody_git_transfer_pending'] is True,'this control packet does not claim archive transfer')
    need(scope['whole35_status']=='OPEN' and scope['all17_full_subsystems_status']=='OPEN_HOLD'
         and scope['full_pytorch_rewrite_complete'] is False,'whole project remains open')
    for folder in ['native-v1','pure-v1','pure-v2','capture']:
        base=ROOT/'source'/folder
        lock=json.loads((base/'source-lock.json').read_bytes())
        need(set(lock['files'])=={p.name for p in base.iterdir()}-{'source-lock.json'},'closed complete source package '+folder)
        for name,row in lock['files'].items():
            value=(base/name).read_bytes()
            need(len(value)==row['bytes'] and sha(value)==row['sha256'],'source package member '+folder+'/'+name)
            if name.endswith('.py'): ast.parse(value)
    old=raw('source/native-v1/actual-domain.py')
    check_inverse(old,raw('source/pure-v1/actual-domain.py'),data('source/pure-v1/reader-inverse.json'))
    check_inverse(old,raw('source/pure-v2/actual-domain.py'),data('source/pure-v2/reader-inverse.json'))
    check_inverse(raw('source/pure-v1/replay.py'),raw('source/pure-v2/replay.py'),data('source/pure-v2/replay-inverse.json'))
    decoder=raw('source/pure-v2/original-owner-view05.py')
    need(len(decoder)==45917 and sha(decoder)=='4bf58b2fbccdf1e9f670c0cef854e110c72d1a1c03453e55121e10f2048a6d1f'
         and decoder.count(b'        if op == 0:\n            edges = []\n')==1,'complete original leaf-edge encoding')
    summaries={}
    for name,row in scope['jobs'].items():
        prefix='control/'+name+'/'
        launch=sdk(prefix+'launch-sdk.json')
        need(launch['job']['id']==row['job_id'] and launch['job']['request_digest']==row['request_digest']
             and launch['job']['launch_state']=='launched' and launch['reused'] is False,'one exact original launch')
        terminal=sdk(prefix+'terminal-sdk.json')
        need(terminal['job_id']==row['job_id'] and terminal['exit_code']==row['exit_code']
             and terminal['state']==('succeeded' if row['exit_code']==0 else 'failed')
             and terminal['output_complete'] and terminal['output_durable'] and terminal['terminal_publication_confirmed']
             and not terminal['timed_out'] and not any(terminal['log_truncated'].values()),'authoritative complete terminal')
        channels={'stdout':bytearray(),'stderr':bytearray()}
        for path in sorted((ROOT/prefix).glob('read-*-sdk.json')):
            item=sdk(path.relative_to(ROOT).as_posix());need(item['job_id']==row['job_id'],'same stream job')
            for channel in channels:
                part=item[channel];value=bytes.fromhex(part['bytes_hex'])
                need(part['offset']==len(channels[channel]) and part['next_offset']==part['offset']+len(value)
                     and value.decode()==part['text'],'complete ordered durable stream')
                channels[channel].extend(value)
        for channel,value in channels.items():
            need(bytes(value)==raw(prefix+'complete.'+channel) and len(value)==row[channel+'_bytes']
                 and sha(value)==row[channel+'_sha256'] and terminal['log_bytes'][channel]['stored']==len(value)
                 and terminal['log_bytes'][channel]['seen']==len(value),'complete stream authority and exact SHA')
        summaries[name]=[json.loads(line) for line in channels['stdout'].splitlines()]
    actual=summaries['native'];need(len(actual)==5,'all three workers, native aggregate and failed supplemental reader')
    need([row['case_count']for row in actual[:3]]==[3,1,3] and all(row['status']=='PASS'for row in actual[:3]),'all original seven actual cases')
    need(sum(row['checks']for row in actual[:3])==1060 and sum(row['frames_before_EOF']for row in actual[:3])==378,'all original frames and checks')
    need(actual[3]==dict(status='PASS_CURRENT_RESOURCE7',cases=7,checks=1060,frames=378,failures=[],error=None),'entire native aggregate summary')
    need(actual[4]['status']=='FAIL_RESOURCE7_SUCCESSOR_SOURCE_OR_ACTUAL' and actual[4]['native_executed'] is True
         and actual[4]['receipt']['exit_code']==0 and actual[4]['receipt']['timeout_seconds']==1200
         and actual[4]['original_worker_timeout_seconds']==900,'failed supplemental reader does not change original native result')
    need(summaries['pure-v1'][0]['status']=='FAIL_ORIGINAL_RESOURCE7_PURE_REPLAY'
         and summaries['pure-v1'][0]['native_executed'] is False,'first pure reader failure retained')
    final=summaries['pure-v2'][0]
    need(len(summaries['pure-v2'])==1 and final['status']=='PASS_ALL_ORIGINAL_RESOURCE7_WITH_COMPLETE_SOURCE_AND_PHYSICAL_DOMAIN'
         and final['native_executed'] is False and final['Torch_executed'] is False
         and final['original_qualification']==scope['original_qualification']
         and final['all_inputs_unchanged'] and final['all_input_physical_identities_unchanged']
         and final['all_original_output_populations_unchanged'],'complete successful pure replay')
    domain=data('reports/physical-domain-qualification.json')
    need(len(raw('reports/physical-domain-qualification.json'))==5313
         and sha(raw('reports/physical-domain-qualification.json'))=='4881f424f71159bfdf0139caa37b64e8c14e88a6f136856aaee5d644f067dd71','entire physical domain report pin')
    need(domain['cases']==len(domain['results'])==7 and domain['snapshots']==391 and domain['live_descriptor_reads']==1675
         and domain['raw_owner_bytes']==487096816 and domain['unique_owners']==167 and domain['unique_owner_bytes']==209667056,
         'complete physical denominator')
    for key in ['snapshots','live_descriptor_reads','raw_owner_bytes']:
        need(sum(row[key]for row in domain['results'])==domain[key],'all seven physical row totals')
    need(all(row['status']=='PASS_COMPLETE_ACTUAL_ORIGINAL_SOURCE_DOMAIN' and row['original_RLIMIT_AS_bytes']==134217728
             for row in domain['results']),'all complete original physical domains')
    capture=data('reports/complete-custody-capture.json')
    need(sha(raw('reports/complete-custody-capture.json'))=='addd624e0ec51339a2a5b940b06e597d747d940a641f197fa06812598bb1e8b5'
         and capture['status']=='PASS_COMPLETE_ORIGINAL_RESOURCE7_CUSTODY_CAPTURE'
         and capture['total_files']==2659 and capture['original_bound_input_files']==2329
         and capture['original_output_files']==971 and capture['unique_objects']==1608
         and capture['total_file_bytes']==513076260 and capture['unique_object_bytes']==315127668
         and capture['physical_domain']==domain and capture['every_archive_object_full_readback'] is True,
         'entire H custody capture result')
    manifest=ROOT/'publication-manifest.json'
    if manifest.exists():
        inventory=json.loads(manifest.read_bytes());prefix=inventory['prefix']+'/'
        expected=set()
        for row in inventory['files']:
            need(row['path'].startswith(prefix),'publication prefix')
            name=row['path'][len(prefix):];value=raw(name)
            need(len(value)==row['bytes'] and sha(value)==row['sha256'],'complete published member')
            expected.add(name)
        need(expected=={p.relative_to(ROOT).as_posix()for p in ROOT.rglob('*')if p.is_file()}-{'publication-manifest.json'},'closed publication population')
    print(json.dumps(dict(status='PASS_RESOURCE7_COMPLETE_CONTROL_AND_READER_SOURCES',original_cases=7,assertions=1060,
        frames=378,physical_snapshots=391,complete_custody_captured_on_H=True,complete_custody_git_transfer_pending=True,
        native_or_Torch_executed_by_verifier=False,full_pytorch_rewrite_complete=False),sort_keys=True))

if __name__=='__main__':main()
