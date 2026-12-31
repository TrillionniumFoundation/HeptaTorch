"""Read every actual diagnostic wire byte and original observed Owner extent.

No native execution and no full3043 admission. Both exact reports remain raw.
"""
from pathlib import Path
import hashlib,json,lzma,struct,zipfile

ROOT=Path('/tmp')
OUT=Path('/workspace/heptatorch-numeric-v12-prefix-v1/ACTUAL_COMPLETE_COMPARISON.json')
ARCHIVE=Path('/dev/shm/heptatorch-numeric-v9-archive-recovery-v1/complete.zip')
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def enc(x):return (json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
reports=[];streams=[];bindings=[]
for label,sha in [('original','7c60440b5b1fb8fba57a57e2da13eba49ed725a7c178dc9f0a7b0693213246fc'),('candidate','bc824faca1e8792e3761e384e2605847bbd532602f2bfc9f035798f2d7c3e423')]:
 root=ROOT/('heptatorch-souget-fixed8-bounded-original-v1' if label=='original' else 'heptatorch-numeric-v12-bounded-candidate-v1');raw=(root/'REPORT.json').read_bytes();r=json.loads(raw);t=json.loads((root/'trace/transport.json').read_bytes())
 need(r['status']=='PASS_DIAGNOSTIC_ONLY' and t==r['terminal'],'actual complete terminal and report')
 need(t['exit_code']==0 and t['clean_eof'] and t['process_stopped'] and t['error'] is None and not t['cleanup_errors'],'actual zero exit complete EOF')
 need(t['binary_before']==t['binary_after']==pin((root/'diagnostic-native').read_bytes())=={'bytes':16773120 if label=='original' else 16777216,'sha256':sha},'full before/after physical image')
 files={name:(root/'trace'/name).read_bytes() for name in ['frames.jsonl','requests.frames.bin','responses.frames.bin','stderr.bin','stdout-after-responses.bin']}
 for name in ['frames.jsonl','requests.frames.bin','responses.frames.bin']:need(pin(files[name])==t[name],'whole actual terminal stream pin')
 need(not files['stderr.bin'] and not files['stdout-after-responses.bin'],'empty terminal streams')
 events=[json.loads(line) for line in files['frames.jsonl'].splitlines()];need(len(events)==t['completed_frames']==t['attempted_frames'],'all actual frames completed')
 offset={'request':0,'response':0}
 for n,event in enumerate(events,1):
  need(event['frame']==n and set(event)=={'frame','request','response','status'},'complete ordered event')
  for role,magic in [('request',b'HTOWNR01'),('response',b'HTOWNS01')]:
   b=files[role+'s.frames.bin'];at=offset[role];need(at+16<=len(b),'whole frame header');m,length=struct.unpack_from('<8sQ',b,at);need(m==magic and 32<=length<=1<<20 and at+16+length<=len(b),'whole framed extent')
   whole=b[at:at+16+length];need(pin(whole)==event[role],'every exact framed body SHA');offset[role]+=len(whole)
   if role=='response':
    m,version,count,status=struct.unpack_from('<8s3Q',whole,16);need(m==b'HTORSP03' and version==3 and status==event['status'],'actual response header and status')
    if status:need(count==0 and length==32,'atomic refusal exposes no partial result')
    else:
     pos=48
     for _ in range(count):
      need(pos+32<=len(whole),'whole response record');opcode,error,value,size=struct.unpack_from('<4Q',whole,pos);pos+=32;need(error==0 and pos+size<=len(whole),'complete success record');pos+=size
     need(pos==len(whole),'no response tail')
 need(offset['request']==len(files['requests.frames.bin']) and offset['response']==len(files['responses.frames.bin']),'both complete stream EOF')
 boundary=(root/'BOUNDARY_REPORT.json').read_bytes();need(json.loads(boundary)==r['native_boundary_controls'],'entire original boundary controls')
 for c in r['native_boundary_controls']['cases']:
  need(events[c['event']['frame']-1]==c['event'],'all24 controls bind actual raw wire')
 need(len(r['native_boundary_controls']['cases'])==r['native_boundary_controls']['boundary_count']==24,'all24 original controls')
 reports.append(r);streams.append(files);bindings.append({'label':label,'report':pin(raw),'terminal':pin((root/'trace/transport.json').read_bytes()),'frames':len(events),'all_streams':{k:pin(v) for k,v in files.items()}})
need(streams[0]==streams[1],'all five original/new actual streams byte equal')
a,b=reports;need(a['original_owner_observations']==b['original_owner_observations'] and a['native_boundary_controls']==b['native_boundary_controls'],'entire Owner and refusal relation')
need(a['original_prefix_frames']==b['original_prefix_frames']==11812,'actual unfiltered fixed prefix')
with ARCHIVE.open('rb') as f:need(hashlib.file_digest(f,'sha256').hexdigest()=='163486394f239d0fa426b62151428ed60fec9afaa5a2257af73a5ddd75865e9e','complete original archive bytes')
owner_rows=[]
with zipfile.ZipFile(ARCHIVE) as z:
 prefix='original3043-matching/result/actual/batches/0000/native/'
 events=z.read(prefix+'frames.jsonl').splitlines();current=streams[0]['frames.jsonl'].splitlines()
 need(events[:11812]==current[:11812],'entire original frame event prefix byte equal')
 original_index=json.loads(z.read(prefix+'owners/index.json'));selected=[r for r in original_index if r['frame']<=11812];need(len(selected)==140,'actual original complete checkpoint population')
 for row,observation in zip(selected,a['original_owner_observations']):
  packed=z.read(prefix+'owners/'+row['raw']);d=lzma.LZMADecompressor();whole=d.decompress(packed);need(d.eof and not d.unused_data,'complete single Owner XZ extent')
  need(pin(whole)=={'bytes':row['length'],'sha256':row['sha256']},'all140 complete original Owner bytes')
  need(observation=={'frame':row['frame'],'label':row['label'],**pin(whole)},'actual full-byte comparison record identifies complete original Owner')
  owner_rows.append({'frame':row['frame'],'label':row['label'],'compressed':pin(packed),'decoded':pin(whole)})
timings={'old_seconds':a['elapsed_seconds'],'new_seconds':b['elapsed_seconds'],'old_child_cpu':a['child_user_seconds']+a['child_system_seconds'],'new_child_cpu':b['child_user_seconds']+b['child_system_seconds'],'complete_group_measurements':{'old':a['timed_groups'],'new':b['timed_groups']},'complete_repeat_measurements':{'old':a['repeat_controls'],'new':b['repeat_controls']},'measurement_scope':'reuses the genuine preceding v10 baseline run and independently runs v12 once with the identical selection and limits; next_node425, not the full-batch3887 static watermark; no full3043 speed guarantee'}
result={'schema':'heptatorch.v12-prefix.complete-actual-readback.v1','status':'PASS_COMPLETE_DIAGNOSTIC_BYTES_ONLY','actual_bindings':bindings,'original_prefix_frames':11812,'original_owner_observations':owner_rows,'actual_total_frames_each':12220,'original_boundary_controls':24,'all_original_new_raw_streams_equal':True,'all_reported_full_owner_comparisons_equal':True,'timing':timings,'fresh65_qualification':None,'original3043_qualification':None,'native_executed_by_this_reader':False}
need(not OUT.exists(),'fresh independent readback report');OUT.write_bytes(enc(result));print(json.dumps({'status':result['status'],'report':pin(OUT.read_bytes()),'frames_each':12220,'owners_each':140},sort_keys=True))
