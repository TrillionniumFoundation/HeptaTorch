#!/usr/bin/env python3
"""Pure complete-frame reader and exact comparison for the frozen wide8 plan."""
import argparse,collections,copy,hashlib,importlib.util,json,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def main():
 ap=argparse.ArgumentParser(allow_abbrev=False)
 for n in ('native','reference','output'):ap.add_argument('--'+n,type=Path,required=True)
 a=ap.parse_args();assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
 a.output.mkdir(parents=True,exist_ok=False);inputs={}
 def admit(p,want=None):
  p=p.resolve();assert p.is_file() and not p.is_symlink();b=p.read_bytes();actual=pin(b)
  if want is not None:assert actual==want,(p,actual,want)
  inputs[str(p)]=actual;return b
 lock=json.loads(admit(HERE/'source-lock.json'))
 for row in lock['files']:admit(HERE/row['path'],{k:row[k] for k in ('bytes','sha256')})
 spec=importlib.util.spec_from_file_location('wide8_pure_original_reader_successor',HERE/'reader.py')
 C=importlib.util.module_from_spec(spec);spec.loader.exec_module(C)
 raw=admit(HERE/'cases.json',dict(bytes=27472,sha256='2bab9e99085701c99138b03cda58ae345a0edfa3510b1989429c895bdd394349'));plan=json.loads(raw)
 reference=json.loads(admit(a.reference,dict(bytes=1190549,sha256='e1ce9aff8448712bd1fd7690b2049d91a1c6423c4baddd84e17efcaf318353eb')))
 native=json.loads(admit(a.native/'report.json'))
 assert reference['status']=='OBSERVED_FIXED_TORCH_ADAM_BINARY64_OPTIONS_F64_PUBLIC8' and reference['inputs_unchanged'] and reference['rng_unchanged']
 assert reference['audit']['process_attempts']==reference['original_audit']['process_attempts']==0
 assert reference['case_source']==pin(raw) and native['plan']==pin(raw)
 assert reference['cases']==native['cases']==8 and reference['cycles']==native['cycles']==64 and reference['snapshots']==native['snapshots']==1552
 assert native['status']=='PASS_COMPLETE_PUBLIC8_NATIVE_OBSERVATIONS' and native['all_inputs_unchanged'] and not native['failed_cases']
 assert tuple(plan['native_tensor_fields'])==C.BASIS_FIELDS and set(plan['original_tensor_fields'])==set(C.FULL)
 for p,want in native['inputs'].items():admit(Path(p),want)
 diffs=[];snapshots=[];replays=[];total_fields=0;words=collections.Counter();controls=[]
 def walk(actual,expected,path):
  nonlocal total_fields
  if isinstance(actual,dict) and 'logical_hex' in actual:
   assert set(actual)==set(C.FIELDS) and set(expected)==set(C.FULL),path
   mismatch=[]
   for key in C.FIELDS:
    total_fields+=1
    if type(actual[key]) is not type(expected[key]) or actual[key]!=expected[key]:
     d=dict(path=path,field=key,native=actual[key],reference=expected[key]);diffs.append(d);mismatch.append(key)
   snapshots.append(dict(path=path,dtype=actual['dtype'],numel=actual['numel'],fields=len(C.FIELDS),status='PASS' if not mismatch else 'FAIL',different_fields=mismatch))
   words[str(actual['dtype'])]+=actual['numel'];return
  if isinstance(actual,dict):
   assert isinstance(expected,dict) and set(actual)==set(expected),(path,set(actual),set(expected))
   for key in sorted(actual):walk(actual[key],expected[key],path+'/'+key)
  elif isinstance(actual,list):
   assert isinstance(expected,list) and len(actual)==len(expected),path
   for i,(x,y) in enumerate(zip(actual,expected,strict=True)):walk(x,y,path+'/'+str(i))
  elif type(actual) is not type(expected) or actual!=expected:diffs.append(dict(path=path,native=actual,reference=expected))
 keys=('name','spec','initial','cycles','held_gradients','held_states_after_optimizer_release','snapshots','default_dtype_trace')
 for i,(declared,nrow,rrow) in enumerate(zip(plan['cases'],native['rows'],reference['rows'],strict=True)):
  assert nrow['spec']==rrow['spec']==declared and nrow['name']==rrow['name']==declared['name']
  assert nrow['status']=='PASS_PUBLIC_NATIVE_OBSERVATION' and rrow['status']=='PASS_COMPLETE_REFERENCE_OBSERVATION'
  folder=a.native/f'{i:02d}';assert json.loads(admit(folder/'report.json'))==nrow
  terminal=json.loads(admit(folder/'transport.json'));assert terminal==nrow['transport']
  assert terminal['exit_code']==0 and terminal['stdin_closed_normally'] and terminal['stdout_EOF'] and terminal['stderr_EOF']
  assert admit(folder/'stderr.bin',terminal['stderr'])==b'' and admit(folder/'stdout-after-eof.bin',terminal['stdout_after_final_response'])==b''
  requests=admit(folder/'requests.frames.bin',terminal['requests']);responses=admit(folder/'responses.frames.bin',terminal['responses']);ledger=json.loads(admit(folder/'frames.json'))
  frames=C.decode_saved_frames(requests,responses,ledger,terminal['pid'])
  replay=C.SavedAdamDefaultReader(frames,nrow,declared).run();replays.append(dict(index=i,**replay))
  assert replay['frames']==terminal['frames']==nrow['frames'] and replay['snapshots']==declared['expected_snapshot_count']
  walk({k:nrow[k] for k in keys},{k:rrow[k] for k in keys},declared['name'])
  if i==0:
   bad=bytearray(requests);bad[16]^=1
   try:C.decode_saved_frames(bytes(bad),responses,ledger,terminal['pid'])
   except (ValueError,AssertionError):controls.append('changed_request_magic_rejected')
   else:raise AssertionError('mutated request accepted')
   badrow=copy.deepcopy(nrow);badrow['initial']['parameters'][0]['parameter']['logical_hex']='00'*32
   try:C.SavedAdamDefaultReader(frames,badrow,declared).run()
   except (ValueError,AssertionError):controls.append('changed_reported_tensor_bytes_rejected')
   else:raise AssertionError('mutated snapshot accepted')
   badledger=copy.deepcopy(ledger);badledger[-1]['response']['sha256']='0'*64
   try:C.decode_saved_frames(requests,responses,badledger,terminal['pid'])
   except (ValueError,AssertionError):controls.append('changed_response_ledger_rejected')
   else:raise AssertionError('mutated ledger accepted')
   for field,replacement in (('is_view',False),('storage_hex','00')):
    badrow=copy.deepcopy(nrow);badrow['initial']['parameters'][0]['parameter'][field]=replacement
    assert replacement!=nrow['initial']['parameters'][0]['parameter'][field]
    try:C.SavedAdamDefaultReader(frames,badrow,declared).run()
    except (ValueError,AssertionError):controls.append('changed_reported_'+field+'_rejected')
    else:raise AssertionError('mutated direct field accepted')
 assert len(snapshots)==1552 and total_fields==1552*14 and sum(r['frames'] for r in replays)==native['frames']
 assert C.AUDIT==dict(process_attempts=0,Torch_import_attempts=0)
 for p,want in inputs.items():assert pin(Path(p).read_bytes())==want,p
 report=dict(schema='heptatorch.scalar65.wide8-direct-public14.v1',status='PASS_EXACT_FIXED_PUBLIC14_FIELDS' if not diffs else 'FAIL_EXACT_PUBLIC14_FIELDS',cases=8,cycles=64,snapshots=len(snapshots),fields=total_fields,frames=native['frames'],words=dict(words),differences=diffs,difference_count=len(diffs),snapshot_checks=snapshots,complete_replays=replays,negative_controls=controls,inputs=inputs,all_inputs_unchanged=True,audit=C.AUDIT,reference=pin(a.reference.read_bytes()),native=pin((a.native/'report.json').read_bytes()),is_view_and_storage_hex_qualification=not bool(diffs),direct_public_fields=14,old_owner_tables_qualified=False,original14_qualified=False,original35_qualified=False,full_pytorch_rewrite_complete=False)
 (a.output/'report.json').write_text(json.dumps(report,sort_keys=True,indent=2)+'\n')
 print(json.dumps({k:report[k] for k in ('status','cases','cycles','snapshots','fields','frames','words','difference_count','audit')}),flush=True)
 return int(bool(diffs))
if __name__=='__main__':raise SystemExit(main())
