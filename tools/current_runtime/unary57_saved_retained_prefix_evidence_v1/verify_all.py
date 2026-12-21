"""Complete offline source, product, frame, observer and owner verification."""
import argparse,gzip,hashlib,importlib.util,json,stat,struct,subprocess,sys,time
from pathlib import Path
if sys.flags.optimize:raise SystemExit('Assertions must remain enabled; do not use -O.')
ROOT=Path(__file__).resolve().parent
OLD=Path('/var/tmp/HeptaTorch-unary57-retained-error-prefix-v2')
def sha(b):return hashlib.sha256(b).hexdigest()
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def load(path,name):
 spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);sys.modules[name]=m;spec.loader.exec_module(m);return m
def purge():
 for k in list(sys.modules):
  if k=='heptatorch'or k.startswith('heptatorch.')or k in('record_tools','owner_client'):sys.modules.pop(k)
def physical(s):return[str(x)for x in(s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns)]
def run(argv,where):
 where.mkdir();(where/'request.json').write_bytes(enc(dict(argv=argv,timeout_seconds=1200)));start=time.monotonic()
 p=subprocess.run(argv,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=1200)
 (where/'stdout.bin').write_bytes(p.stdout);(where/'stderr.bin').write_bytes(p.stderr)
 term=dict(exit_code=p.returncode,stdout_eof=True,stderr_eof=True,stdout_bytes=len(p.stdout),stderr_bytes=len(p.stderr),elapsed_seconds=time.monotonic()-start,timed_out=False)
 (where/'terminal.json').write_bytes(enc(term));assert p.returncode==0,(argv,p.stderr.decode(errors='replace'));return term
def frame_check(R,manifest):
 purge();sys.path.insert(0,str(R/'boundary36-v2/bindings'));from heptatorch import _native as api
 images={(r['bytes'],r['sha256'])for r in manifest['files']if Path(r['path']).name=='heptatorch'}
 rows=[];frames_total=0;errors=0
 for entry in manifest['files']:
  if not entry['path'].endswith('/frames.jsonl'):continue
  directory=(R/entry['path']).parent;term=json.loads((directory/'transport.json').read_bytes())
  assert term['clean_eof']and term['process_stopped']and term['exit_code']==0 and not term['cleanup_errors']and term['error']is None and term['automatic_request_retry']is False
  pin=term['binary_before'];assert pin==term['binary_after']and(pin['bytes'],pin['sha256'])in images
  for filename,key in [('frames.jsonl','frames.jsonl'),('requests.frames.bin','requests.frames.bin'),('responses.frames.bin','responses.frames.bin'),('stderr.bin','stderr'),('stdout-after-responses.bin','stdout_after_responses')]:
   b=(directory/filename).read_bytes();assert len(b)==term[key]['bytes']and sha(b)==term[key]['sha256']
   if key in('stderr','stdout_after_responses'):assert not b
  count=0;local_errors=0
  with(directory/'requests.frames.bin').open('rb')as requests,(directory/'responses.frames.bin').open('rb')as responses,(directory/'frames.jsonl').open()as records:
   for line in records:
    event=json.loads(line);count+=1;assert event['frame']==count
    pieces=[]
    for key,stream,magic in [('request',requests,b'HTOWNR01'),('response',responses,b'HTOWNS01')]:
     raw=stream.read(event[key]['bytes']);assert len(raw)==event[key]['bytes']and sha(raw)==event[key]['sha256']and raw[:8]==magic and struct.unpack_from('<Q',raw,8)[0]+16==len(raw);pieces.append(raw)
    body=pieces[1][16:];magic,version,n,status=struct.unpack_from('<8s3Q',body);assert magic==b'HTORSP03'and version==3 and status==event['status']
    try:parsed=api._parse_response(body)
    except api.NativeError as error:assert error.status==status and status and n==0 and len(body)==32;local_errors+=1
    else:
     assert status==0 and len(parsed)==n;at=32
     for reply in parsed:
      op,err,value,size=struct.unpack_from('<4Q',body,at);assert not err and reply.opcode==op and reply.value==value and reply.payload==body[at+32:at+32+size];at+=32+size
     assert at==len(body)
   assert not requests.read(1)and not responses.read(1)
  assert count==term['completed_frames']==term['attempted_frames'];frames_total+=count;errors+=local_errors
  rows.append(dict(path=str(directory.relative_to(R)),frames=count,normalized_error_frames=local_errors,image=pin['sha256'],all_raw_bytes_parsed=True))
 return dict(status='PASS_ALL_CAPTURED_PUBLIC_FRAMES',sessions=len(rows),frames=frames_total,normalized_errors=errors,rows=rows,native_executed=False)
def ieee_check(R,O):
 purge();P=R/'ieee8-full-comparison-v1';old=(P/'verify.original.py').read_bytes();new=(P/'verify.identity-rebound.py').read_bytes();d=json.loads((P/'verifier-derivation.json').read_bytes());forward=old
 for a,b in d['changes']:assert forward.count(a.encode())==1;forward=forward.replace(a.encode(),b.encode())
 assert forward==new
 inverse=new
 for a,b in reversed(d['changes']):assert inverse.count(b.encode())==1;inverse=inverse.replace(b.encode(),a.encode())
 assert inverse==old and len(d['changes'])==2
 v=load(P/'verify.identity-rebound.py','fixed_ieee_eight');matrix=json.loads((P/'native/matrix.json').read_bytes());native=json.loads((P/'native/native-v1/report.json').read_bytes());oracle=v.exact(P/'oracle/torch-v1/report.json',v.TORCH_REPORT)
 assert(P/'native/matrix.json').read_bytes()==(P/'oracle/matrix.json').read_bytes()
 replay=v.execute_recorded_observer(P/'native',matrix,native);comparison=v.compare(matrix,native,oracle)
 rr=dict(status='PASS_COMPLETE_RECORDED_EXECUTION_REPLAY',cases=replay,frames=sum(x['frames']for x in replay),native_process_started=False,torch_process_started=False)
 assert enc(rr)==(P/'observer-replay.json').read_bytes()and enc(comparison)==(P/'comparison.json').read_bytes()
 assert len(replay)==8 and rr['frames']==608 and comparison['status']=='PASS'and comparison['total_checks']==1403 and not comparison['nan_payload_bit_differences']
 O.mkdir();(O/'observer-replay.json').write_bytes(enc(rr));(O/'comparison.json').write_bytes(enc(comparison))
 return dict(status='PASS_UNCHANGED_IEEE8_REPLAY_AND_COMPARISON',cases=8,frames=608,checks=1403,native_executed=False,torch_executed=False)
def differential_check(R,O):
 source=R/'primary-input-custody-v2/files/verify_differentials_v1.py';raw=source.read_bytes();assert sha(raw)=='d65095dca533dfdb2745f0878187a933098f769759c76ed4d3103ad8989b01bc'
 text=raw.decode();before='R=pathlib.Path("/var/tmp/HeptaTorch-unary57-retained-error-prefix-v2");O=R/"complete-differential-verification-v1";O.mkdir()'
 after='R=pathlib.Path('+repr(str(R))+');O=pathlib.Path('+repr(str(O))+');O.mkdir()'
 a='p=pathlib.Path(row["archive"]);b=p.read_bytes()'
 b='p=R/pathlib.Path(row["archive"]).relative_to(pathlib.Path('+repr(str(OLD))+'));b=p.read_bytes()'
 changes=[(before,after),(a,b)];new=text
 for a,b in changes:assert new.count(a)==1;new=new.replace(a,b)
 inv=new
 for a,b in reversed(changes):assert inv.count(b)==1;inv=inv.replace(b,a)
 assert inv==text
 exec(compile(new,'<complete-recorded-owner-differential>','exec'),{})
 for name in('boundary36.json','targeted142.json','report.json'):assert(O/name).read_bytes()==(R/'complete-differential-verification-v1'/name).read_bytes()
 (O/'reader-location-derivation.json').write_bytes(enc(dict(original_sha256=sha(raw),derived_sha256=sha(new.encode()),changes=changes,whole_inverse=True,assertions_and_comparisons_unchanged=True)))
 return json.loads((O/'report.json').read_bytes())

def main():
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument('--originals',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();R=a.originals.resolve();O=a.output.resolve();O.mkdir(parents=True,exist_ok=False);start=time.monotonic()
 manifest_raw=(R.parent/'archive-manifest.json').read_bytes();assert len(manifest_raw)==5647565 and sha(manifest_raw)=='9167c414187c39973ab7609e2d1e46fe067d834c3b72d7deeaf390e55354c27c'
 manifest=json.loads(manifest_raw);assert len(manifest['files'])==7038;current={}
 for row in manifest['files']:
  q=R/row['path'];s=q.lstat();assert stat.S_ISREG(s.st_mode)and s.st_nlink==1 and stat.S_IMODE(s.st_mode)==row['mode'];raw=q.read_bytes();assert len(raw)==row['bytes']and sha(raw)==row['sha256'];assert physical(s)==physical(q.lstat());current[row['path']]=physical(s)
 assert set(current)=={str(q.relative_to(R))for q in R.rglob('*')if q.is_file()}
 assert sum(r['bytes']for r in manifest['files'])==344895164
 source_script=R/'source-only-verifier-v1/verify_source.py';assert sha(source_script.read_bytes())=='2bb0fe898ed86253d2f07abb64d024d9f25b810f3e852ed2178bcdff80e6a661'
 source_terminal=run([sys.executable,'-I','-S','-B',str(source_script),'--basis',str(R/'basis-v1'),'--candidate',str(R/'candidate-v3'),'--output',str(O/'source')],O/'source-control')
 source=json.loads((O/'source/report.json').read_bytes());gold=json.loads((R/'source-only-verifier-v1/actual/report.json').read_bytes())
 for key in('status','functions','changes','helpers','external_calls','limits','units','native_executed','source33_qualified','original35_qualified','global_owner_qualified','default_promoted'):assert source[key]==gold[key]
 assert len(source['inputs'])==len(gold['inputs'])==70
 product_terminal=run([sys.executable,'-I','-S','-B',str(ROOT/'verify_products.py'),'--originals',str(R),'--output',str(O/'products')],O/'product-control')
 products=json.loads((O/'products/report.json').read_bytes());assert products['status']=='PASS_COMPLETE_PRODUCT_AND_DIAGNOSTIC_READBACK'
 frames=frame_check(R,manifest);(O/'all-public-frames.json').write_bytes(enc(frames))
 boundary_terminal=run([sys.executable,'-I','-S','-B',str(ROOT/'replay_boundary.py'),'--originals',str(R),'--output',str(O/'boundary')],O/'boundary-control')
 boundary=json.loads((O/'boundary/report.json').read_bytes());assert boundary['status']=='PASS_COMPLETE_FROZEN_BOUNDARY_REPLAY'and boundary['cases']==288 and boundary['frames']==10960 and boundary['checks']==2384 and boundary['owner_captures']==456
 ieee=ieee_check(R,O/'ieee');differential=differential_check(R,O/'differential')
 finite_paths=['regression226-prefix-v1/report.json','regression226-prefix-v1/actual/unary7/report.json','regression226-prefix-v1/actual/layout4/report.json','regression226-prefix-v1/actual/mean41/report.json','regression226-prefix-v1/actual/extra6/report.json','regression226-prefix-v1/actual/regressions168/report.json','regression226-prefix-v1/actual/regressions168/release34/report.json','regression226-prefix-v1/actual/regressions168/focused20/report.json','regression226-prefix-v1/actual/regressions168/flatten46/report.json','regression226-prefix-v1/actual/regressions168/shape68/report.json','selection143-prefix-v1/report.json']
 finite=[]
 for path in finite_paths:
  raw=(R/path).read_bytes();report=json.loads(raw);assert report['status']=='PASS';finite.append(dict(path=path,bytes=len(raw),sha256=sha(raw),status=report['status']))
 production='7e6f1b82dd8b773867510b8c077d8d8a63988ff782fc2265c4f8a7335adbc016'
 finite_sessions=[row for row in frames['rows']if row['path'].startswith(('regression226-prefix-v1/','selection143-prefix-v1/'))];assert finite_sessions and all(row['image']==production for row in finite_sessions)
 (O/'regression-and-selection-records.json').write_bytes(enc(dict(status='PASS_COMPLETE_RECORDED_REPORTS_AND_ALL_RAW_FRAMES',original_226_and_114_plus_29_reports=finite,all_session_images=production,sessions=len(finite_sessions),frames=sum(row['frames']for row in finite_sessions),native_reexecuted=False)))
 controller=gzip.decompress((R/'controller-custody-v1/complete-controller-records.json.gz').read_bytes());assert len(controller)==1969560 and sha(controller)=='e97b2b1b9379e87dc2942f8b6e37fcc8df4a02f1a3a67a63d0c3ee14c6717a01'
 records=json.loads(controller);assert len(records['records'])==142 and not records['absent_keys']
 for path,before in current.items():assert physical((R/path).lstat())==before
 assert set(current)=={str(q.relative_to(R))for q in R.rglob('*')if q.is_file()}
 result=dict(status='PASS_COMPLETE_OFFLINE_EVIDENCE_VERIFICATION',original_files=7038,original_bytes=344895164,all_restored_physical_inputs_unchanged=True,source_units=31,source_inputs=70,original_limits=14,production_tool_processes=32,diagnostic_tool_processes=8,captured_sessions=frames['sessions'],captured_frames=frames['frames'],normalized_error_frames=frames['normalized_errors'],boundary_observer_cases=288,boundary_observer_frames=10960,boundary_observer_checks=2384,owner_capture_replays=456,ieee8_cases=8,ieee8_frames=608,ieee8_comparisons=1403,original142_cases=differential['original142_cases'],original142_calls=differential['original142_calls'],original142_frames_per_image=differential['original142_frames_per_image'],complete_controller_records=142,native_executed=False,torch_executed=False,compiler_executed=False,real_allocator_exhaustion_claimed=False,source33_qualified=False,original35_qualified=False,global_owner_qualified=False,default_promoted=False,elapsed_seconds=time.monotonic()-start)
 (O/'report.json').write_bytes(enc(result));print(json.dumps(result,sort_keys=True))
if __name__=='__main__':main()
