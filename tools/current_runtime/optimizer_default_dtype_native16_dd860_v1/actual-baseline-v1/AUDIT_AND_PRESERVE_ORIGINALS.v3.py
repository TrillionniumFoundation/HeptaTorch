#!/usr/bin/env python3
"""Read original defaultdtype16 failure and preserve every original file; no application execution."""
import hashlib,json,os,resource,signal,stat,struct,time,zipfile,zlib
from pathlib import Path
def need(c,m):
 if not c:raise AssertionError(m)
def pin(b):
 return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def put(p,b):
 with p.open('xb')as f:need(f.write(b)==len(b),'full create-only write')
 need(p.read_bytes()==b,'complete output readback')
def physical(st):return[str(getattr(st,k))for k in('st_dev','st_ino','st_mode','st_size','st_mtime_ns','st_ctime_ns')]
resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));os.nice(max(0,19-os.nice(0)));signal.alarm(15)
started=time.monotonic();cpu=time.process_time()
Q=Path('/home/qq/HeptaTorch-work/owner-optimizer-default-dtype-r71-v1/native16-dd860-v1')
A=Q/'actual-native16-v1'
O=Q/'actual-baseline-custody-v3'
O.mkdir(parents=True,exist_ok=False)
def checked(p,n,h):
 b=p.read_bytes();need((len(b),hashlib.sha256(b).hexdigest())==(n,h),'whole frozen '+str(p));return b
raw_report=checked(A/'result/REPORT.json',1588039,'e0006915600d80827fcfce3c232d59ad5278e266705d2724755ba01d2706a5e4')
raw_terminal=checked(A/'process/TERMINAL.json',8778,'8a906db387e4cbbbb11f152f7803ec4849561ecb6b5e282121b5b2c63bf2eff0')
raw_reference=checked(Q/'inputs/REFERENCE_REPORT.json',888590,'29ae4893fe0f57cbceff0d3e5dfe2edad12421d1b82e614d2f93db6c4bb9a986')
raw_plan=checked(Q/'inputs/PLAN.json',30129,'16ba2618a5ae90403815699e25dc2c11a7b3413f99f3a1548a254510dca00609')
report=json.loads(raw_report);terminal=json.loads(raw_terminal);reference=json.loads(raw_reference);plan=json.loads(raw_plan)
need(report['completed_cases']==16 and report['passed_cases']==8 and report['completed_stages']==90,'original16/8/90')
need(terminal['exit_code']==1 and terminal['stdout_EOF'] and terminal['stderr_EOF'] and terminal['cleanup_complete'],'original strict FAIL termination')
need(len(reference['cases'])==16 and all(len(c['stages'])==9 for c in reference['cases']),'whole original16/144 reference')
def frames(raw, magic):
    rows = []
    at = 0
    while at < len(raw):
        need(at + 16 <= len(raw), 'complete outer frame header')
        actual, size = struct.unpack_from('<8sQ', raw, at)
        need(actual == magic and at + 16 + size <= len(raw), 'complete outer frame extent')
        rows.append((raw[at + 16:at + 16 + size], raw[at:at + 16 + size]))
        at += 16 + size
    need(at == len(raw), 'complete outer stream EOF')
    return rows


def single_success_record(request, response, expected_words):
    need(len(request) == 96 and request[:8] in (b'HTORCH03', b'HTINSP01') and
         struct.unpack_from('<Q', request, 8)[0] == 1 and
         struct.unpack_from('<Q', request, 16)[0] == 96 and
         struct.unpack_from('<8Q', request, 32) == expected_words,
         'exact immediate original client fallback request')
    need(len(response) >= 64 and struct.unpack_from('<8s3Q', response) ==
         (b'HTORSP03', 3, 1, 0), 'whole original fallback success header')
    op, error, value, size = struct.unpack_from('<4Q', response, 32)
    need(op == expected_words[0] and error == 0 and len(response) == 64 + size,
         'complete fallback result record and payload EOF')
    return value, response[64:]


def exact_original_f32_f64_rankn_fallback(index, requests, responses):
    q, r = requests[index][0], responses[index][0]
    need(len(q) == 96 and q[:8] == b'HTORCH03' and
         struct.unpack_from('<3Q', q, 8) == (1, 96, 0) and
         r == struct.pack('<8s3Q', b'HTORSP03', 3, 0, 7),
         'only the exact empty status7 original legacy probe')
    words = struct.unpack_from('<8Q', q, 32)
    opcode, handle = words[:2]
    need(opcode in (13, 41) and handle != 0 and words[2:] == (0,)*6
         and index + 1 < len(requests), 'only original metadata/release fallback probes')
    action = 2 if opcode == 13 else 5
    following = (147, 1, action, handle, 0, 0, 0, 0)
    value, payload = single_success_record(requests[index+1][0], responses[index+1][0], following)
    need(requests[index+1][0][:8] == b'HTORCH03' and
         struct.unpack_from('<Q', requests[index+1][0], 24)[0] == 0,
         'unversioned exact147 fallback envelope')
    row = dict(rejected_frame=index+1, successful_frame=index+2,
               opcode=opcode, status=7, handle=handle, action=action)
    if opcode == 41:
        need(value == 1 and not payload, 'original full owned-reference release acknowledgment')
        return row
    need(value == handle and len(payload) >= 112 and len(payload) % 8 == 0,
         'complete original rankN metadata fallback')
    fields = struct.unpack('<'+'Q'*(len(payload)//8), payload)
    version, code, rank, count, offset, elements, storage, version_id, current_version, requires, view, base, geometry_hold, geometry_bytes = fields[:14]
    need(version == 1 and code in (0,4) and rank <= 64 and len(fields) == 14+2*rank
         and requires in (0,1) and view in (0,1) and storage and version_id,
         'original rankN metadata header domain')
    shape, strides = fields[14:14+rank], fields[14+rank:]
    product = 1
    for size in shape:
        product *= size
    need(product == count and count <= 16777216 and all(x <= 262144 for x in shape)
         and all(x < 1<<63 for x in strides) and offset <= elements,
         'complete original rankN geometry domain')
    need(not count or offset+sum((size-1)*step for size,step in zip(shape,strides)) < elements,
         'original initialized Storage extent')
    need(index+2 < len(requests), 'physical dtype request after rankN metadata')
    typed_request = requests[index+2][0]
    need(typed_request[:8] == b'HTINSP01' and
         struct.unpack_from('<Q',typed_request,24)[0] == 1,
         'original versioned physical dtype envelope')
    typed_value, typed_payload = single_success_record(
        typed_request,responses[index+2][0],(96,handle,6,0,0,0,0,0))
    need(len(typed_payload) == 40, 'complete original physical dtype metadata')
    dtype,width,incarnation,leaf,typed_view = struct.unpack('<5Q',typed_payload)
    need(typed_value == dtype == code and width == {0:4,4:8}[code] and incarnation != 0
         and leaf in (0,1) and typed_view == view,
         'all original F32/F64 physical dtype/leaf/alias obligations')
    row.update(typed_frame=index+3, rank=rank, dtype=code, complete_metadata=pin(payload),
               complete_typed_metadata=pin(typed_payload))
    return row


def differences(a,b,path='$'):
 if type(a)is not type(b):return[dict(path=path,reason='type',actual=a,expected=b)]
 if isinstance(a,dict):
  if a.keys()!=b.keys():return[dict(path=path,actual_keys=sorted(a),expected_keys=sorted(b))]
  return[y for k in a for y in differences(a[k],b[k],path+'.'+k)]
 if isinstance(a,list):
  if len(a)!=len(b):return[dict(path=path,actual_length=len(a),expected_length=len(b))]
  return[y for i,(x,z)in enumerate(zip(a,b))for y in differences(x,z,path+'['+str(i)+']')]
 return[]if a==b else[dict(path=path,actual=a,expected=b)]

rows=[];all_frames=0;all_audits=0;equal_stages=0;different_stages=0
for c,ref in zip(report['cases'],reference['cases']):
 need(c['case']==ref['case'] and c['name']==ref['name'],'same fixed reference case')
 stages=[]
 for i,item in enumerate(c['stages']):
  want=ref['stages'][i]
  need(item['stage']==want['stage'] and item['actual']['stage']==want['stage'],'same ordinal stage')
  delta=differences(item['actual'],want)
  need(delta==item['differences'],'complete independent Python-int type-sensitive comparison equals original')
  equal_stages+=not delta;different_stages+=bool(delta)
  stages.append(dict(stage=item['stage'],matched=not delta,differences=delta,actual_operation_outcomes=item['actual']['operations']))
 trace=A/'result'/('case-%02d-trace'%c['case'])
 for name,expected in c['complete_saved_files'].items():
  need(pin((trace/name).read_bytes())==expected,'complete case saved file pin')
 requests=frames((trace/'requests.frames.bin').read_bytes(),b'HTOWNR01');responses=frames((trace/'responses.frames.bin').read_bytes(),b'HTOWNS01')
 events=[json.loads(x)for x in(trace/'frames.jsonl').read_text().splitlines()]
 need(len(requests)==len(responses)==len(events),'all full original request/reply/event joins')
 trans=json.loads((trace/'transport.json').read_bytes())
 need(trans['process_stopped'] and not trans['cleanup_errors'],'complete original stopped child record')
 if c['status']=='FAIL':
  need(trans['exit_code']==c['native_exit_after_cleanup']==-15 and trans['clean_eof'] is False and trans['binary_after'] is None and trans['error']=='session aborted; request not retried' and c['native_pid_after_cleanup'] is None and c['remaining_direct_children']==[],'preserve original failed-session SIGTERM cleanup and absent identity')
 else:
  need(c['status']=='PASS_ACTUAL_NATIVE_DEFAULT_DTYPE_ALL9_FIXED_TORCH_STAGES' and trans['clean_eof'] and trans['exit_code']==0 and c['terminal']['exit_code']==0 and c['terminal']['child_reaped'] and c['terminal']['pid_absent'] and c['terminal']['process_group_absent'],'only original successful case clean termination')
 need(trans['attempted_frames']==trans['completed_frames']==len(requests),'all frames complete')
 need(trans['stderr']['bytes']==trans['stdout_after_responses']['bytes']==0,'original empty trailing streams')
 rejects=[];fallbacks=[];success_audits=[];optimizer_frames=[]
 for i,((q,qw),(r,rw),event)in enumerate(zip(requests,responses,events)):
  need(event['frame']==i+1,'monotone frame')
  need(event['request']=={k:pin(qw)[k]for k in('bytes','sha256')}and event['response']=={k:pin(rw)[k]for k in('bytes','sha256')},'full exact frame/event hashes')
  need(len(q)>=32 and struct.unpack_from('<Q',q,16)[0]==len(q),'whole request extent')
  n=struct.unpack_from('<Q',q,8)[0];need(n>0 and len(q)>=32+64*n,'whole request population')
  magic,version,count,status=struct.unpack_from('<8s3Q',r)
  need(magic==b'HTORSP03' and version==3 and status==event['status'],'whole response header')
  words=[list(struct.unpack_from('<8Q',q,32+64*j))for j in range(n)]
  if status:
   need(count==0 and len(r)==32,'whole refused reply no partial payload')
   rejection=dict(frame=i+1,status=status,words=words,request_magic=q[:8].decode(),request_version=struct.unpack_from('<Q',q,24)[0],request=pin(qw),response=pin(rw))
   if status==7 and n==1 and words[0][0]in(13,41):
    exact=exact_original_f32_f64_rankn_fallback(i,requests,responses);fallbacks.append(exact)
   else:rejects.append(rejection)
   continue
  need(count==n,'all successful result records')
  at=32
  for j,word in enumerate(words):
   need(at+32<=len(r),'complete response record');op,error,value,size=struct.unpack_from('<4Q',r,at);at+=32
   need(op==word[0] and error==0 and at+size<=len(r),'complete original response record');payload=r[at:at+size];at+=size
   if op==53:
    need(n==1 and value==1 and not payload,'full public53 successful record');success_audits.append(i+1)
   if 71<=op<=79:optimizer_frames.append(dict(frame=i+1,opcode=op,mode=word[4]if op==77 else None,value=value))
  need(at==len(r),'whole response EOF')
 need(success_audits==[v['frame']for v in c['public53']],'all success53 including partial failed cases')
 if c['case']in(1,5,9,11,13,15):
  need(len(rejects)==1 and rejects[0]['status']==9 and rejects[0]['words'][0][0]==77 and rejects[0]['words'][0][4]==5,'real initial state bind77/mode5 rejection')
  need(len(stages)==3 and stages[0]['matched'] and stages[1]['matched'] and not stages[2]['matched'],'two matched prefix and failed third stage')
 elif c['case']in(6,7):
  need(not rejects and not optimizer_frames and not stages and c['failure']['type']=='NotImplementedError','actual client RMS F64 admission rejection before native optimizer')
 else:
  need(not rejects and len(stages)==9 and all(x['matched']for x in stages),'all original passed nine stages remain matched')
 all_frames+=len(requests);all_audits+=len(success_audits)
 rows.append(dict(case=c['case'],name=c['name'],original_status=c['status'],phase=c['phase'],recorded_stages=len(stages),stages=stages,raw_frames=len(requests),whole_public53_successes=len(success_audits),original_transport_exit_code=trans['exit_code'],ordinary_rejections=rejects,original_exact_metadata_release_fallbacks=fallbacks,optimizer_frames=optimizer_frames))
need(equal_stages==84 and different_stages==6,'84 full matches/6 recorded failing stages')
audit=dict(schema='heptatorch.defaultdtype16.dd860.complete-original-baseline-audit.v1',status='PASS_READONLY_AUDIT_OF_ORIGINAL_FAIL',original_application_status='FAIL',original_report=pin(raw_report),original_terminal=pin(raw_terminal),original_reference=pin(raw_reference),original_plan=pin(raw_plan),cases=rows,recorded_stages=90,exact_matched_stages=equal_stages,recorded_differing_stages=different_stages,not_observed_stages=54,whole_raw_frames=all_frames,whole_raw_public53_successes=all_audits,original_report_successful_case_frame_aggregate=report['frames'],original_report_successful_case_public53_aggregate=report['public53_successes'],new_HIA_VM_execution=False,new_native_execution=False,new_Torch_execution=False,originals_modified=False)
audit_raw=enc(audit);put(O/'COMPLETE_FAILURE_AND_REFERENCE_AUDIT.json',audit_raw)
files=sorted(p for p in A.rglob('*')if p.is_file());need(files and all(not p.is_symlink()for p in A.rglob('*')),'all regular original members no symlinks')
members=[]
for p in files:
 st=p.stat();need(stat.S_ISREG(st.st_mode),'regular only');b=p.read_bytes()
 members.append(dict(path=p.relative_to(A).as_posix(),content=pin(b),mode=stat.S_IMODE(st.st_mode),mtime_ns=str(st.st_mtime_ns),physical_decimal_strings=physical(st)))
archive=O/'COMPLETE_ORIGINALS.zip'
with zipfile.ZipFile(archive,'x',zipfile.ZIP_DEFLATED,compresslevel=6)as z:
 for row,p in zip(members,files):
  b=p.read_bytes();need(pin(b)==row['content'] and physical(p.stat())==row['physical_decimal_strings'],'original stable before archive')
  zi=zipfile.ZipInfo('originals/'+row['path'],(2020,1,1,0,0,0));zi.compress_type=zipfile.ZIP_DEFLATED;zi.external_attr=(stat.S_IFREG|row['mode'])<<16
  z.writestr(zi,b)
whole=archive.read_bytes()
with zipfile.ZipFile(archive)as z:
 infos=z.infolist();need(len(infos)==len(members) and len(set(i.filename for i in infos))==len(infos),'complete unique ZIP census')
 for row,info in zip(members,infos):
  need(info.filename=='originals/'+row['path'] and info.file_size==row['content']['bytes'],'complete ordered member')
  b=z.read(info);need(pin(b)==row['content'] and zlib.crc32(b)&0xffffffff==info.CRC,'complete CRC and content')
  fields=struct.unpack_from('<IHHHHHIIIHH',whole,info.header_offset);need(fields[0]==0x04034b50 and fields[3]==8,'exact local DEFLATE header')
  start=info.header_offset+30+fields[-2]+fields[-1];compressed=whole[start:start+info.compress_size]
  d=zlib.decompressobj(-15);restored=d.decompress(compressed)+d.flush()
  need(d.eof and not d.unused_data and not d.unconsumed_tail and restored==b,'whole raw DEFLATE EOF and byte inverse')
for row,p in zip(members,files):
 need(physical(p.stat())==row['physical_decimal_strings'] and pin(p.read_bytes())==row['content'],'all originals stable after full inverse')
need(sorted(p.relative_to(A).as_posix()for p in A.rglob('*')if p.is_file())==sorted(r['path']for r in members),'whole original census unchanged with same string ordering')
parts=[];parts_dir=O/'parts';parts_dir.mkdir()
for i,start in enumerate(range(0,len(whole),180000)):
 b=whole[start:start+180000];name='part-%03d.bin'%i;put(parts_dir/name,b);parts.append(dict(path='parts/'+name,offset=start,content=pin(b)))
index=dict(schema='heptatorch.defaultdtype16.dd860.complete-original-custody.v1',source_directory=str(A),application_status='FAIL',archive=pin(whole),members=members,member_count=len(members),expanded_bytes=sum(x['content']['bytes']for x in members),parts=parts,all_crc_hash_mode_and_deflate_EOF_verified=True,all_originals_before_after_equal=True,complete_failure_audit=pin(audit_raw),new_HIA_VM_execution=False,new_native_execution=False,new_Torch_execution=False)
ib=enc(index);put(O/'INDEX.json',ib)
used=time.process_time()-cpu;elapsed=time.monotonic()-started;need(used<=10 and elapsed<=15,'pure custody original10/15/256 bounds')
result=dict(schema='heptatorch.defaultdtype16.dd860.custody-read-report.v1',status='PASS_COMPLETE_ORIGINAL_FAIL_CUSTODY_AND_EXACT_AUDIT',index=pin(ib),audit=pin(audit_raw),archive=pin(whole),members=len(members),parts=len(parts),expanded_bytes=index['expanded_bytes'],exact_matched_stages=equal_stages,recorded_differing_stages=different_stages,whole_raw_frames=all_frames,whole_raw_public53_successes=all_audits,CPU_seconds=used,wall_seconds=elapsed,limits=dict(CPU_seconds=10,wall_seconds=15,AS_bytes=268435456,nice=19),new_native_execution=False,new_HIA_VM_execution=False,new_Torch_execution=False)
rb=enc(result);put(O/'REPORT.json',rb);print(json.dumps(dict(directory=str(O),report=pin(rb),index=pin(ib),audit=pin(audit_raw),archive=pin(whole),parts=len(parts),members=len(members),status=result['status'])),flush=True)
