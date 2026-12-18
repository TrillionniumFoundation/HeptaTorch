"""Verify original H bytes and compare the complete independently executed proof."""
import base64,hashlib,json
from pathlib import Path
ROOT=Path(__file__).resolve().parent
LOCAL_BUILD='/dev/shm/heptatorch-ng6-sub3398-shared-r153-cold-v2/native-first'
H_BUILD='/data/heptatorch-ng6-sub3398-shared-h-cold-r153-v2/paired/native-first'
LOCAL_REPO=str(ROOT/'repository')
H_REPO='/data/heptatorch-family-source-sub3398-shared-r153-v1/repository'
def need(ok,message):
    if not ok:raise ValueError(message)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def encoded(value):return (json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def tool(name):
    raw=(ROOT/name).read_bytes();o=json.loads(raw);need(not o.get('isError'),'original successful transport')
    values=[v['text'] for v in o['content'] if v['type']=='text'];need(len(values)==1,'one complete raw JSON tool response')
    return json.loads(values[0]),pin(raw)
def main():
    position=0;version=None;parts=[];chunks=[]
    for offset in (0,65536,131072,196608):
        j,transport=tool('H-read-coverage'+str(offset)+'.json');b=base64.b64decode(j['data_base64'],validate=True)
        need(j['offset']==position==offset and j['next_offset']==offset+len(b) and j['size']==238637,'complete contiguous source report')
        need(j['path']=='/data/heptatorch-family-source-sub3398-shared-r153-v1/source-coverage.json' and pin(b)['sha256']==j['chunk_sha256'],'exact original file and each chunk SHA')
        version=version or j['version'];need(j['version']==version,'one original file version')
        position+=len(b);need(j['eof'] is (position==238637),'exact full report EOF')
        parts.append(b);chunks.append(dict(offset=offset,bytes=len(b),sha256=j['chunk_sha256'],transport=transport))
    raw=b''.join(parts);need(pin(raw)==dict(bytes=238637,sha256='5160e7dd8de8cd7275d655c974d50cd1dbcd151d0aebde2e1bf763aae01915b9'),'whole actual H source report')
    actual=json.loads(raw);local_raw=(ROOT/'actual-local/source-coverage.json').read_bytes()
    need(pin(local_raw)==dict(bytes=238595,sha256='88dfeb24b6d5d5c83f3669bc27379d592d3645c645bc8f1ae7831c48bf7be29c'),'whole independently executed local source report')
    local=json.loads(local_raw)
    names=['runtime.hepta','owners.hepta','owners.o','f64subunit3398_23.hepta','f64subunit3398_23.o','heptatorch']
    mappings={LOCAL_BUILD+'/'+n:H_BUILD+'/'+n for n in names};seen=set()
    def relocate(value):
        if isinstance(value,dict):return {relocate(k):relocate(v) for k,v in value.items()}
        if isinstance(value,list):return [relocate(v) for v in value]
        if isinstance(value,str):
            if value in mappings:seen.add(value);return mappings[value]
            need(not value.startswith(LOCAL_BUILD+'/') and not value.startswith(LOCAL_REPO+'/'),'no unknown relocated input path')
        return value
    need(relocate(local)==actual and seen==set(mappings),'complete two-host source/ABI proof equality under exact six-input path map')
    need(actual['clone_and_resize_preserve_family'] is None and actual['no_intermediate_new_family_for_original_frames'] is False and actual['runtime_family_trace_required'] is True and actual['static_global_indirect_address_proof_complete'] is False,'complete conditional boundaries retained')
    inv,_=tool('H-read-report0.json');ir=base64.b64decode(inv['data_base64'],validate=True)
    need(inv['offset']==0 and inv['eof'] is True and inv['next_offset']==inv['size']==len(ir)==2804 and pin(ir)['sha256']==inv['chunk_sha256'],'entire actual invocation record')
    invocation=json.loads(ir);need(invocation['source_coverage']==pin(raw),'entire original report join')
    local_inv=json.loads((ROOT/'actual-local/source-invocation.json').read_bytes());bound=dict(local_inv['complete_inputs'])
    own='tools/current_runtime/resource_frame_domain_sub3398_shared_r153_v1/family_source.py'
    bound[LOCAL_REPO+'/'+own]=dict(bytes=13023,sha256='7936e26ee2976bb5471a885536a93916bc4273db1e5c207ab9553ffe03a42aa4')
    code_names=[own,'tools/current_runtime/resource_frame_domain_sub3398_shared_r153_v1/family_source_static_basis.py','tools/current_runtime/family_entry_abi_sub3398_shared_r153_v1/abi_binding.py','tools/current_runtime/family_entry_abi_sub3398_shared_r153_v1/inspect_actual_abi.py']
    mappings.update({LOCAL_REPO+'/'+n:H_REPO+'/'+n for n in code_names});seen.clear()
    need(relocate(bound)==invocation['complete_inputs'] and seen==set(mappings) and len(bound)==10,'all ten complete independent actual input identities')
    page,page_pin=tool('H-read-pty.json');stdout=bytes.fromhex(page['bytes_hex'])
    need(page['offset']==0 and page['next_offset']==page['available_end']==len(stdout)==360 and pin(stdout)['sha256']==page['chunk_sha256'],'complete original PTY bytes')
    need(page['output_complete'] is True and page['truncated_before_offset'] is False and page['utf8_pending'] is False and page['text_is_lossy'] is False,'whole lossless PTY capture')
    terminal=page['status'];need(terminal['state']=='exited' and terminal['exit_code']==0 and terminal['capture_error'] is None and terminal['output_complete'] is True and terminal['bytes_seen']==terminal['bytes_stored']==360,'authoritative original exit zero and exact EOF')
    launch,_=tool('H-launch-response.json');need(launch['session_id']==page['session_id'] and launch['status']['pid']==terminal['pid']==invocation['process']['pid'] and launch['status']['boot']==terminal['boot'],'same actual once-launched task')
    summary=json.loads(stdout);need(summary['source_coverage']==pin(raw) and summary['report']==pin(ir) and summary['complete_inputs']==10,'all complete source, invocation and original stdout joined')
    need(invocation['audit']==dict(process_attempts=0,network_attempts=0) and invocation['native_or_Torch_executed'] is False and invocation['actual_runtime_trace_executed'] is False,'actual read-only scope')
    report=dict(status='PASS_COMPLETE_SHARED_SUB3398_H_RECOVERY_AND_INDEPENDENT_TWO_HOST_PROOF_JOIN',source_coverage=pin(raw),local_independent_source_coverage=pin(local_raw),complete_exact_path_mapping=mappings,all_other_typed_JSON_values_equal=True,complete_actual_inputs=invocation['complete_inputs'],original_terminal=terminal,original_terminal_transport=page_pin,original_stdout=pin(stdout),invocation=pin(ir),chunks=chunks,original_task_reexecuted=False,native_or_Torch_executed=False,actual_runtime_trace_executed=False,numerical_qualification_transferred=False,static_global_indirect_address_proof_complete=False,runtime_family_trace_required=True)
    out=ROOT/'actual-H';out.mkdir(exist_ok=False)
    for name,b in [('source-coverage.json',raw),('invocation-report.json',ir),('stdout.txt',stdout),('complete-readback.json',encoded(report))]:
        with (out/name).open('xb') as f:f.write(b)
        need((out/name).read_bytes()==b,'whole independent output readback')
    print(json.dumps(dict(status=report['status'],source_coverage=pin(raw),readback=pin(encoded(report)),original_exit_code=0,all_other_typed_JSON_values_equal=True,numerical_qualification_transferred=False)))
if __name__=='__main__':main()
