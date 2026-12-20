"""Verify and optionally restore exact original evidence bytes; execute no workloads."""
from pathlib import Path,PurePosixPath
import argparse,base64,hashlib,io,json,stat,tarfile
HERE=Path(__file__).resolve().parent
def need(ok,message):
 if not ok:raise ValueError(message)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def read_json(name):return json.loads((HERE/name).read_bytes())
def archive(name):
 spec=read_json('archive-transport.json')['archives'][name];raw=bytearray();seen=set()
 for part in spec['parts']:
  p=PurePosixPath(part['path']);need(not p.is_absolute()and '..'not in p.parts and p.as_posix()not in seen,'unique confined part');seen.add(p.as_posix());encoded=(HERE/p).read_bytes();need(pin(encoded)==part['encoded'],'entire encoded part');b=base64.b64decode(encoded,validate=True);need(pin(b)==part['raw']and part['offset']==len(raw),'entire contiguous decoded part');raw.extend(b)
 need(pin(raw)==spec['archive'],'entire original archive');return bytes(raw)
def members(raw,rows):
 saved={}
 with tarfile.open(fileobj=io.BytesIO(raw),mode='r:xz')as tar:
  ms=tar.getmembers();need(len(ms)==len(rows),'complete exact member population')
  for m,r in zip(ms,rows):
   p=PurePosixPath(m.name);need(m.isfile()and not p.is_absolute()and '..'not in p.parts and m.name==r['path']and m.name not in saved,'unique confined ordinary member');need(m.mode==r.get('mode',0o644),'original member mode');b=tar.extractfile(m).read();need(pin(b)=={k:r[k]for k in('bytes','sha256')},'whole original member');saved[m.name]=b
 return saved
def main():
 ap=argparse.ArgumentParser(allow_abbrev=False,description=__doc__);ap.add_argument('--output',type=Path);a=ap.parse_args()
 index=read_json('complete-reports-index.json');raw=archive('complete_reports');need(pin(raw)==index['archive'],'actual archive receipt');saved=members(raw,index['original_files']);need(len(saved)==7 and sum(map(len,saved.values()))==index['total_original_bytes']==25442806,'all seven complete original reports')
 trace_index=read_json('preserved-read-transports-index.json');trace_raw=archive('preserved_read_transports');need(pin(trace_raw)==trace_index['archive'],'complete original read transport archive');traces=members(trace_raw,trace_index['files']);need(len(traces)==134,'all134 retained read transports')
 outer=json.loads(saved['original/report.json']);native=json.loads(saved['original/native/report.json']);pure=json.loads(saved['original/native/physical-qualification.json']);receipt=json.loads(saved['original/execution/process.json'])
 need(pin(saved['original/report.json'])==dict(bytes=12463512,sha256='e09b071778f670396bd24a3aba18283f9dd6f471bb5ed06a63b3fe4cbdb0737c'),'exact a6ce outer report')
 need(pin(saved['original/native/report.json'])==dict(bytes=12877282,sha256='01ad7bf747ba2de37fb5ec686fc9df87bf5e7c3cb79ac953ec7709ad3100b7ad'),'exact a6ce native report')
 need(pin(saved['original/native/physical-qualification.json'])==dict(bytes=85018,sha256='06147bef8aa9ae3fd03d1e41a353f9220a6444eada7403cb3df90c61d76dc32a'),'exact a6ce pure qualification')
 need(outer['status']=='PASS_ALL_ORIGINAL_TYPED_RELU776_WITH_EXPLICIT_CONTROLS7'and outer['native_executed']is True and outer['Torch_executed_here']is False and outer['all_inputs_unchanged']is True,'actual finite original result')
 need(native['status']=='PASS'and native['cases']==native['expected_cases']==len(native['results'])==776 and native['failures']==[],'all original776')
 need(all(r['status']=='PASS'and r['name']=='case-%03d'%i for i,r in enumerate(native['results'])),'each original case in original order')
 need(native['native_sha256']==index['native_sha256']=='b689e489a4c3aae20161effccabfa24cea4a04051c8ef4806aba22d37489b057'and native['source_sha256']==index['source_sha256']=='8556f9bf6817808afeaace78bbf7e95288583a2df89607944745827b8a1484d2','exact original binary and HIA source')
 need((native['frames'],native['checks'],native['owner_reads'],native['mapping_reads'])==(22104,76215,5753,8),'complete original census')
 need(pure['cases']==pure['native_sessions']==776 and pure['protocol_controls']==90 and pure['actual_allocation_refusals']==pure['identical_request_recoveries']==4 and pure['physical_replay']is True and pure['bitwise_elements']==559727,'all fixed original controls and bitwise elements')
 need(outer['physical_qualification']==pure and outer['receipt']==receipt,'entire nested report equality');need(saved['original/execution/process.json']==saved['original/execution/runner.json'],'whole same supervisor receipt')
 need(receipt['started']and receipt['exit_code']==0 and receipt['timeout_seconds']==1200 and receipt['stdout_EOF']and receipt['stderr_EOF']and receipt['stderr_bytes']==0,'original unchanged1200 completion')
 need(not any(receipt.get(k)for k in('timed_out','execution_error','forced_cleanup','cleanup_errors','running_descendants_after_cleanup','terminated_process_groups')),'normal original termination')
 for ch in('stdout','stderr'):need(pin(saved['original/execution/runner.'+ch])==dict(bytes=receipt[ch+'_bytes'],sha256=receipt[ch+'_sha256']),'full original stream')
 if a.output:
  a.output.mkdir(parents=True,exist_ok=False)
  for row in index['original_files']:
   p=a.output/row['path'];p.parent.mkdir(parents=True,exist_ok=True)
   with p.open('xb')as f:f.write(saved[row['path']])
   p.chmod(row['mode']);need(p.read_bytes()==saved[row['path']]and stat.S_IMODE(p.stat().st_mode)==row['mode'],'exact restored content and mode')
 result=dict(status='PASS_ALL_SEVEN_ORIGINAL_REPORTS_AND_ALL776_RESULTS',files=7,original_bytes=25442806,cases=776,frames=22104,assertions=76215,owner_snapshots=5753,mapping_reads=8,bitwise_elements=559727,protocol_controls=90,allocation_refusals=4,trace_files=len(traces),native_or_Torch_executed=False,copied_files_are_new_physical_identities=bool(a.output),full_raw_frame_and_bound_input_archive_pending=True,whole35_status='OPEN',all17_full_subsystems_status='OPEN_HOLD',full_pytorch_rewrite_complete=False)
 print(json.dumps(result,sort_keys=True))
if __name__=='__main__':main()
