"""Verify full control records; the separately pinned large archive stays on H."""
from pathlib import Path
import hashlib,json
HERE=Path(__file__).resolve().parent
def need(x,m):
 if not x:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def read(n):return json.loads((HERE/n).read_bytes())
def sdk(n):
 v=read(n)
 while v.get('status')=='fulfilled':v=v['value']
 need(not v.get('isError'),'successful original SDK record')
 return json.loads(''.join(x['text']for x in v['content']if x['type']=='text'))
def main():
 s=read('scope.json');r=read('a85e/report.json');a=sdk('a85e/terminal-status-sdk.json')
 need(pin((HERE/'a85e/report.json').read_bytes())==s['complete_report']==dict(bytes=88839,sha256='39010d0a3dabaf4f98169e8bbc57170e76996c16c0e6a7e35d9a346cc7900c37'),'entire capture report')
 need(a['state']=='succeeded'and a['exit_code']==0 and a['output_complete']and a['output_durable'],'authoritative completed capture')
 for c in('stdout','stderr'):
  b=(HERE/('a85e/complete.'+c)).read_bytes();need(pin(b)==s['complete_streams'][c],'entire durable stream')
  need(len(b)==a['log_bytes'][c]['seen']==a['log_bytes'][c]['stored'],'durable complete stream census')
  at=0
  for n in('a85e/first-streams-sdk.json','a85e/remaining-streams-sdk.json'):
   page=sdk(n)[c];chunk=bytes.fromhex(page['bytes_hex']);need(page['offset']==at and chunk==page['text'].encode()and chunk==b[at:at+len(chunk)],'entire contiguous original byte stream');at+=len(chunk);need(page['next_offset']==at,'exact byte cursor')
  need(at==len(b)and page['eof']and page['size']==at,'terminal complete byte stream')
 need(r['status']==s['status']=='PASS_ALL_ORIGINAL776_RAW_FRAMES_AND_ALL_BOUND_INPUT_CUSTODY','capture result')
 need(r['pure_replay']==read('original/pure-qualification.json'),'entire original776 pure result unchanged')
 need((r['all_custody_files'],r['all_custody_bytes'],r['unique_objects'],r['unique_object_bytes'])==(48890,3616256097,21720,1295288377),'complete custody populations')
 need(r['full_archive_member_readback']and r['all_original_physical_identities_unchanged']and r['all_original_input_and_output_bytes_and_modes_unchanged'],'complete physical and content preservation')
 info=sdk('a85e/complete-archive-file-info-sdk.json');need(dict(bytes=info['size'],sha256=info['sha256'])==r['archive']==s['archive'],'entire immutable archive identity')
 old=(HERE/'source/capture-v1.py').read_bytes();new=(HERE/'source/capture-v2.py').read_bytes();d=read('source/loader-inverse-v2.json');need(pin(old)==d['original']and pin(new)==d['derived'],'complete loader source versions');need(new.count(d['after'].encode())==d['count']and new.replace(d['after'].encode(),d['before'].encode(),d['count'])==old,'entire one-edit loader inverse')
 fence=sdk('a818/retirement-sdk.json');need(fence['historical_execution_outcome']=='unknown'and fence['future_original_launch_fenced']and not fence['current_process_quiescence_verified'],'unknown historical launch remains unknown')
 failed=sdk('a82f/terminal-status-sdk.json');need(failed['state']=='failed'and failed['exit_code']==1 and read('a82f/report.json')['status'].startswith('FAIL_'),'original failed loader is retained')
 need(not s['full_raw_frame_and_bound_input_archive_transferred_to_Git']and not s['entire_405654276_byte_archive_is_in_this_packet'],'large archive transfer remains explicit')
 print(json.dumps(dict(status='PASS_COMPLETE_CUSTODY_CAPTURE_CONTROL_EVIDENCE',capture_exit_code=0,stdout_bytes=7727,stderr_bytes=0,all_custody_files=48890,all_custody_bytes=3616256097,unique_objects=21720,full_archive_complete_on_original_H=True,full_archive_Git_transfer_pending=True,original776_reexecuted=False,native_or_Torch_executed_here=False,whole35_status='OPEN',all17_full_subsystems_status='OPEN_HOLD',full_pytorch_rewrite_complete=False),sort_keys=True))
if __name__=='__main__':main()
