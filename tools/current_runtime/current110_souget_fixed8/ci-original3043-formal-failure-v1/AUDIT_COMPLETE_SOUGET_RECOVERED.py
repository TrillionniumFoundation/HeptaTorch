"""Audit every original failed-run ZIP member and every retained wire frame."""
import collections,gzip,hashlib,json,os,re,stat,struct,time,zipfile,zlib
from pathlib import Path,PurePosixPath

ROOT=Path(__file__).resolve().parent
ZIP=Path('/dev/shm/heptatorch-souget-formal-failure-52931074957/complete.zip')
OUT=Path('/dev/shm/heptatorch-souget-formal-failure-audit-v1')
EXPECTED={'bytes':150175380,'sha256':'05b9edf8a44bb70f700be7d747a486ecfcb00130085a3815779da4d3c80f90c3'}
def need(v,m):
    if not v:raise ValueError(m)
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def enc(j):return (json.dumps(j,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def version(p):
    s=p.stat();return dict(device=s.st_dev,inode=s.st_ino,size=s.st_size,mtime_ns=s.st_mtime_ns,ctime_ns=s.st_ctime_ns)
def filepin(p):
    h=hashlib.sha256();n=0
    with p.open('rb')as f:
        for b in iter(lambda:f.read(1<<20),b''):h.update(b);n+=len(b)
    return dict(bytes=n,sha256=h.hexdigest())
def put(path,b):
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('xb')as f:f.write(b)
    need(filepin(path)==pin(b),'entire created byte readback')
    return pin(b)

class Frames:
    def __init__(self,z,name,magic):
        self.file=z.open(name);self.name=name;self.magic=magic;self.count=0;self.bytes=0;self.tail=None
    def next(self):
        at=self.bytes;h=self.file.read(16);self.bytes+=len(h)
        if not h:return None
        if len(h)!=16:self.tail=dict(offset=at,reason='partial envelope',actual=pin(h));return None
        magic,n=struct.unpack('<8sQ',h);need(magic==self.magic and n<=1<<20,'original bounded envelope')
        b=self.file.read(n);self.bytes+=len(b)
        if len(b)!=n:self.tail=dict(offset=at,reason='partial body',expected_body_bytes=n,actual=pin(h+b));return None
        self.count+=1;return h+b
    def finish(self):
        need(not self.file.read(1),'entire wire stream consumed');self.file.close()
        return dict(complete_frames=self.count,consumed_bytes=self.bytes,partial_tail=self.tail)

def frame_key(raw):
    b=raw[16:]
    if len(b)<96:return 'short-body'
    n=struct.unpack_from('<Q',b,8)[0]
    if n!=1:return 'multi-command:'+str(n)
    w=struct.unpack_from('<8Q',b,32)
    return str(w[0])+(':'+str(w[2])+':'+str(w[3])if w[0]==96 else '')

def audit_session(z,prefix,rows):
    req=Frames(z,prefix+'requests.frames.bin',b'HTOWNR01')
    rsp=Frames(z,prefix+'responses.frames.bin',b'HTOWNS01')
    counts=collections.Counter();status=collections.Counter();last=None;events=0
    with z.open(prefix+'frames.jsonl')as f:
        for line in f:
            need(line.endswith(b'\n'),'complete retained event line')
            j=json.loads(line);events+=1;need(j['frame']==events,'all contiguous retained events')
            a,b=req.next(),rsp.next();need(a is not None and b is not None,'every retained event has two complete frames')
            need(pin(a)==j['request']and pin(b)==j['response'],'every full event request/response digest')
            key=frame_key(a);counts[key]+=1;status[str(j['status'])]+=1
            last=dict(frame=events,request=pin(a),response=pin(b),key=key,status=j['status'])
    unrecorded=[]
    for label,stream in [('request',req),('response',rsp)]:
        while True:
            b=stream.next()
            if b is None:break
            unrecorded.append(dict(side=label,ordinal=stream.count,whole=pin(b),key=frame_key(b)if label=='request'else None))
    ends=dict(request=req.finish(),response=rsp.finish())
    tname=prefix+'transport.json';transport=json.loads(z.read(tname))if tname in rows else None
    if transport is not None:
        need(transport['completed_frames']==events and transport['attempted_frames']==events
             and transport['exit_code']==0 and transport['clean_eof']is True
             and not transport['cleanup_errors']and transport['error']is None,'whole completed native/replay transport')
        need(not unrecorded and all(v['partial_tail']is None for v in ends.values()),'all completed wires have exact EOF')
        for n in ('frames.jsonl','requests.frames.bin','responses.frames.bin'):
            need(transport[n]=={k:rows[prefix+n][k]for k in('bytes','sha256')},'all whole transport file pins')
    return dict(prefix=prefix,events=events,action_counts=dict(sorted(counts.items())),status_counts=dict(sorted(status.items())),
                last_completed_event=last,unrecorded_complete_frames=unrecorded,wire_ends=ends,
                transport=transport,per_action_timing_available=False,per_action_child_cpu_available=False)

def main():
    started=time.monotonic();need(not OUT.exists(),'fresh full audit output');OUT.mkdir()
    before=version(ZIP);need(filepin(ZIP)==EXPECTED,'entire original failed-run ZIP')
    census=[];selected=[];watermarks=collections.defaultdict(list);sessions=[]
    with zipfile.ZipFile(ZIP)as z:
        members=z.infolist();need(len(members)==9031 and len({m.filename for m in members})==len(members),'all9031 unique archive names')
        for i,m in enumerate(members):
            p=PurePosixPath(m.filename);need(not p.is_absolute()and all(x not in ('..','')for x in p.parts)and'\\'not in m.filename,'ordinary relative archive names')
            mode=m.external_attr>>16;need(not stat.S_ISLNK(mode),'no symbolic ZIP member')
            n=0;h=hashlib.sha256();g=hashlib.sha1(b'blob '+str(m.file_size).encode()+b'\0');crc=0;buf=[]
            retain=(m.filename.endswith(('/REPORT.json','/WORKER_PROCESS.json','/FAILURE_OUTPUT_INVENTORY.json','/worker.stdout','/worker.stderr','/transport.json'))
                    or '/batches/'in m.filename and m.filename.endswith(('/requests.frames.bin','/responses.frames.bin','/frames.jsonl'))
                    or '/owners/census-'in m.filename and m.filename.endswith('.json')
                    or m.filename=='native/result/cold/heptatorch')
            observe='/owners/census-'in m.filename and m.filename.endswith('.json')
            with z.open(m)as f:
                for b in iter(lambda:f.read(1<<20),b''):
                    n+=len(b);h.update(b);g.update(b);crc=zlib.crc32(b,crc)
                    if retain or observe:buf.append(b)
                need(f.read(1)==b'','complete member EOF')
            need(n==m.file_size and crc&0xffffffff==m.CRC,'all original member sizes and CRC')
            row=dict(name=m.filename,bytes=n,sha256=h.hexdigest(),git_blob_sha=g.hexdigest(),crc32=f'{crc&0xffffffff:08x}',
                     compressed_bytes=m.compress_size,compression=m.compress_type,header_offset=m.header_offset,
                     external_attr=m.external_attr,flag_bits=m.flag_bits,directory=m.is_dir(),complete_EOF=True)
            census.append(row)
            if retain:
                raw=b''.join(buf);put(OUT/'retained'/m.filename,raw);selected.append(row)
            if observe:
                j=json.loads(b''.join(buf));key=m.filename.split('/owners/')[0]
                watermarks[key].append(dict(name=m.filename,frame=j['frame'],label=j['label'],next_node=j['next_node'],
                                            live_counts=j['live_counts'],slots=j['slots'],whole_census=pin(b''.join(buf))))
            if i and i%4000==0:print(json.dumps({'members_read':i,'elapsed':time.monotonic()-started}),flush=True)
        need(sum(r['bytes']for r in census)==789195158,'entire789,195,158 decompressed original bytes')
        byname={r['name']:r for r in census}
        prefixes=sorted({n.removesuffix('frames.jsonl')for n in byname if '/batches/'in n and n.endswith('/frames.jsonl')})
        for prefix in prefixes:
            sessions.append(audit_session(z,prefix,byname));print(json.dumps({'session':prefix,'events':sessions[-1]['events']}),flush=True)
        workers=[]
        for client in ('matching','canonical'):
            pre='original3043-'+client+'/result/'
            worker=json.loads(z.read(pre+'WORKER_PROCESS.json'));report=json.loads(z.read(pre+'REPORT.json'))
            progress=[json.loads(line)for line in z.read(pre+'worker.stdout').splitlines()]
            need(len(progress)==1 and [j['matched']for j in progress]==[128]and all(j['mismatched']==0 for j in progress),'all original completed128 progress')
            workers.append(dict(client=client,worker=worker,status=report['status'],resources=report['resources'],elapsed_seconds=report['elapsed_seconds'],error=report['error'],progress=progress,
                                complete_original_report=report['complete_original_report'],complete_original_report_missing=report['complete_original_report_missing']))
    need(version(ZIP)==before and filepin(ZIP)==EXPECTED,'whole original ZIP unchanged after every read')
    common=[]
    for client in ('matching','canonical'):
        for batch in range(1):
            a=f'original3043-{client}/result/actual/batches/{batch:04d}/native/';b=a.replace('/native/','/replay/')
            values={n:{k:byname[a+n][k]for k in('bytes','sha256')}for n in ('frames.jsonl','requests.frames.bin','responses.frames.bin')}
            need(all(values[n]=={k:byname[b+n][k]for k in('bytes','sha256')}for n in values),'all original native and replay whole wires equal')
            common.append(dict(client=client,batch=batch,native_replay_equal=True,complete_streams=values))
    summary={'schema':'heptatorch.souget-formal.full-failed-run-audit.v1','status':'PASS_COMPLETE_ORIGINAL_FAILURE_CUSTODY_AUDIT',
             'run_id':52931074957,'job_id':163873770084,'artifact_id':18319501950,'head':'6ae9b172cc773d1ff976ec318d8083fd249adb15',
             'archive':EXPECTED,'archive_version':before,'all_zip_members':len(census),'all_uncompressed_member_bytes':sum(r['bytes']for r in census),
             'every_member_CRC_size_SHA256_EOF_verified':True,'workers':workers,'sessions':sessions,'completed_native_replay_equal':common,
             'owner_watermark_summaries':{k:{'census_count':len(v),'minimum_next_node':min(x['next_node']for x in v),'maximum_next_node':max(x['next_node']for x in v),'last_census':sorted(v,key=lambda x:x['name'])[-1]}for k,v in watermarks.items()},
             'all_wire_events_and_all_original_Owner_censuses_retained':True,
             'actual_CI_native':{k:byname['native/result/cold/heptatorch'][k]for k in('bytes','sha256')},
             'matches_previously_tested_local_so_uget_native':{k:byname['native/result/cold/heptatorch'][k]for k in('bytes','sha256')}==dict(bytes=16773120,sha256='468042756c234a541476062fc3240a458b546f17b412099fd20e9cf200b3d7d2'),
             'per_frame_timing_or_child_cpu_in_original_archive':False,'native_executed_by_this_audit':False,
             'actual_original3043_pass':False,'fresh_qualification_conferred':False,'elapsed_seconds':time.monotonic()-started}
    for name,j in [('COMPLETE_ZIP_CENSUS.json',dict(archive=EXPECTED,members=census)),('COMPLETE_OWNER_WATERMARKS.json',dict(archive=EXPECTED,rows=dict(watermarks))),('RETAINED_ORIGINAL_FILES.json',selected),('REPORT.json',summary)]:
        raw=enc(j);put(OUT/name,raw);packed=gzip.compress(raw,compresslevel=6,mtime=0);need(gzip.decompress(packed)==raw,'complete compression roundtrip');put(OUT/(name+'.gz'),packed)
        if name=='REPORT.json':put(ROOT/'ACTUAL_RECOVERED_AUDIT_REPORT.json',raw)
    print(json.dumps({'status':summary['status'],'report':pin(enc(summary)),'sessions':len(sessions),'members':len(census),'elapsed':summary['elapsed_seconds']},sort_keys=True))
if __name__=='__main__':main()
