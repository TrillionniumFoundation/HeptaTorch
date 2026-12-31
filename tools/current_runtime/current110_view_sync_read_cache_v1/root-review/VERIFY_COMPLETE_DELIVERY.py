"""Read all frozen parts and every complete source/model/native artifact."""
from pathlib import Path
import base64,collections,gzip,hashlib,io,json,lzma,os,resource,signal,struct,tarfile,time,zipfile,zlib
ROOT=Path('/workspace/heptatorch-view-sync-read-cache-v1')
TRANSPORT=Path('/dev/shm/heptatorch-view-sync-stage-transport-v1')
PREFIX='tools/current_runtime/current110_view_sync_read_cache_v1'
LABELS=('source','build','model','model-failures','original','candidate')
def need(v,m):
    if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def gitsha(b):return hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()
def enc(j):return(json.dumps(j,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def unpack(raw):
    d=zlib.decompressobj();out=d.decompress(raw)+d.flush();need(d.eof and not d.unused_data and not d.unconsumed_tail,'whole single zlib stream');return out
def frames(raw,magic):
    rows=[];at=0
    while at<len(raw):
        need(at+16<=len(raw)and raw[at:at+8]==magic,'whole actual frame header');n=struct.unpack_from('<Q',raw,at+8)[0];end=at+16+n;need(end<=len(raw),'whole actual frame payload');rows.append(raw[at:end]);at=end
    return rows
def alarm(a,b):raise TimeoutError('complete frozen delivery reader90second bound')
def main():
    resource.setrlimit(resource.RLIMIT_CPU,(60,60));resource.setrlimit(resource.RLIMIT_AS,(1<<30,1<<30));signal.signal(signal.SIGALRM,alarm);signal.alarm(90);os.nice(19);start=time.monotonic()
    stages={};summaries=[];transport_rows=[]
    for label in LABELS:
        rows=json.loads((ROOT/(label.upper()+'_TRANSPORT_FILES.json')).read_bytes());transport_rows.extend(rows)
        for row in rows:
            raw=Path(row['path']).read_bytes();need(pin(raw)=={k:row[k]for k in('bytes','sha256')}and gitsha(raw)==row['git_blob_sha'],'every complete immutable transport file')
            receipt=json.loads((ROOT/'git-receipts'/(row['git_blob_sha']+'.json')).read_bytes());need(receipt['whole_utf8_equal']and receipt['fetched_blob_sha']==row['git_blob_sha'],'actual complete Git readback receipt for every transport')
        e=json.loads((TRANSPORT/label/'COMPLETE_STAGE.envelope.json').read_bytes());parts=[];offset=0
        for i,row in enumerate(e['parts']):
            p=json.loads(Path(row['path']).read_bytes());b=base64.b64decode(p['data_base64'],validate=True);need(p['index']==i and p['offset']==offset and pin(b)==p['raw'],'each exact contiguous raw part');parts.append(b);offset+=len(b)
        compressed=b''.join(parts);need(pin(compressed)==e['compressed'],'complete reconstructed gzip')
        d=zlib.decompressobj(16+zlib.MAX_WBITS);decoded=d.decompress(compressed)+d.flush();need(d.eof and not d.unused_data and not d.unconsumed_tail and pin(decoded)==e['decoded_tar'],'complete single gzip decoded bytes and CRC/EOF')
        logical={}
        with tarfile.open(fileobj=io.BytesIO(decoded),mode='r:')as t:
            names=t.getnames();need(len(names)==len(set(names)),'no duplicate tar members');manifest=t.extractfile('MANIFEST.json').read();need(pin(manifest)==e['complete_manifest'],'complete stage manifest')
            m=json.loads(manifest);need(len(m['files'])==e['logical_files'],'entire logical stage population');members={}
            for row in m['files']:
                member=row['member']
                if member not in members:members[member]=t.extractfile(member).read()
                b=members[member];need(pin(b)=={k:row[k]for k in('bytes','sha256')},'every complete original logical file');need(row['logical']not in logical,'unique original logical name');logical[row['logical']]=b
            need(set(names)=={'MANIFEST.json',*members},'closed complete physical tar population')
        stages[label]=logical;summaries.append(dict(label=label,transport_files=len(rows),logical_files=len(logical),physical_bytes=sum(len(b)for b in logical.values()),compressed=e['compressed'],decoded_tar=e['decoded_tar']))
    source=stages['source'];relation=json.loads(source['COMPLETE_FUNCTION_INVERSE.json']);need(relation['function']=='to_view_sync_requires'and relation['provider']=='scan3920v1_25','exact actual optimization identity')
    source_report=json.loads(source['REPORT.json']);inverse_raw=gzip.decompress(source['COMPLETE_THREE_FILE_INVERSES.json.gz'])
    need(pin(source['COMPLETE_THREE_FILE_INVERSES.json.gz'])==source_report['whole_inverse']['compressed']and pin(inverse_raw)==source_report['whole_inverse']['decoded'],'complete source inverse bytes match actual preparation')
    inverse=json.loads(inverse_raw);need(len(inverse['files'])==3,'all three full source-file inverses')
    canonical=Path('/workspace/heptatorch-root-integer-classification-v2/canonical110/source82/tools/current_runtime/source')
    for row in inverse['files']:
        old=row['before']['whole_utf8'].encode();new=row['after']['whole_utf8'].encode();need(pin(old)=={k:row['before'][k]for k in('bytes','sha256')}and pin(new)=={k:row['after'][k]for k in('bytes','sha256')},'all whole inverse file identities')
        need((canonical/row['name']).read_bytes()==old,'all complete canonical before files');need(source['candidate/'+row['name']]==new,'all complete actual candidate after files')
        if row['name']!='manifest.json':need(old.count(relation['before']['whole_utf8'].encode())==1 and old.replace(relation['before']['whole_utf8'].encode(),relation['after']['whole_utf8'].encode())==new,'whole aggregate/provider exact one-body replacement')
    logical_relation=json.loads(source['COMPLETE110_SOURCE_RELATION.json']);need(len(logical_relation['files'])==110 and sum(not r['unchanged']for r in logical_relation['files'])==3,'complete110 source physical relation')
    for row in logical_relation['files']:
        before=(canonical.parents[3]/row['logical']).read_bytes();need(pin(before)==row['before'],'each complete canonical110 input')
        prefix='source82/tools/current_runtime/source/'
        after=source['candidate/'+row['logical'].removeprefix(prefix)]if not row['unchanged']else before
        need(pin(after)==row['after']and (before==after)==row['unchanged'],'every complete110 physical forward/reverse source relationship')
    model=stages['model'];mr=json.loads(model['REPORT.json']);packed=model['COMPLETE_PROOF.json.gz'];need(pin(packed)==mr['proof']['compressed'],'whole source-model gzip proof')
    full=gzip.decompress(packed);need(pin(full)==mr['proof']['decoded'],'whole source-model decoded proof');proof=json.loads(full)
    need(proof['all205_original_bodies'].encode()==source['COMPLETE_ORIGINAL_CLOSURE.hepta']and proof['candidate']==relation['after']['whole_utf8'],'every actual original205 body and candidate retained')
    inputs={}
    for key,row in proof['inputs'].items():
        packed=base64.b64decode(row['data_base64'],validate=True);need(pin(packed)==row['zlib'],'whole model memory compression identity');raw=unpack(packed);need(pin(raw)==row['raw']and row['raw']['sha256']==key,'all complete model input/output memories');inputs[key]=raw
    counts=collections.Counter();total_events=0;case_names=set()
    for case in proof['cases']:
        need(case['label']not in case_names,'all unique original source-model cases');case_names.add(case['label']);before=inputs[case['input']['sha256']];after=inputs[case['output']['sha256']]
        need(pin(before)==case['input']and pin(after)==case['output'],'whole case state pins');traces={};stores={}
        for name in('old','new'):
            row=case[name]['events'];packed=base64.b64decode(row['data_base64'],validate=True);need(pin(packed)==row['zlib'],'whole complete event compression identity');raw=unpack(packed)
            need(pin(raw)==row['raw']and len(raw)==12*row['records']and row['format']=='<BQBBB','entire fixed12 original event population');total_events+=row['records'];state=bytearray(before);writes=[]
            for at in range(0,len(raw),12):
                op,offset,present,prior,value=struct.unpack_from('<BQBBB',raw,at);need(op in(1,2)and present in(0,1),'complete memory-event type')
                if present:
                    need(offset<len(state)and state[offset]==prior,'every actual byte load/store sees the complete evolving original state')
                    if op==2:state[offset]=value;writes.append(raw[at:at+12])
                    else:need(value==0,'lossless load encoding has no stored value')
                else:
                    need(offset>=len(state)and at+12==len(raw),'first failing memory access is the terminal event')
                    trap=case[name]['outcome']['first_trap'];need(trap==dict(operation='buffer.load'if op==1 else'buffer.store',offset=offset,buffer_bytes=len(state)),'entire first trap identity')
                    if op==2:writes.append(raw[at:at+12])
            need(bytes(state)==after,'every original partial-write prefix reconstructs the complete output Owner');traces[name]=raw;stores[name]=writes
        need(case['old']['outcome']==case['new']['outcome']and stores['old']==stores['new'],'complete outputs/first traps/ordered stores equal')
        cursor=0;old=traces['old']
        for at in range(0,len(traces['new']),12):
            event=traces['new'][at:at+12]
            while cursor<len(old)and old[cursor:cursor+12]!=event:cursor+=12
            need(cursor<len(old),'all retained new memory events are an ordered original subsequence');cursor+=12
        counts['cases']+=1;counts['first_traps']+=int(case['old']['outcome']['first_trap']is not None);counts['write_cases']+=int(bool(stores['old']));counts['original_view_base_calls']+=case['old']['calls'].get('to_view_base_node',0)
    need(dict(counts)==mr['counts']and counts['cases']==137 and len(proof['mutants'])==mr['mutants_rejected']==5,'all original cases, first traps, writes and five rejected actual mutants')
    for mutant in proof['mutants']:need(mutant['input_case']in case_names and mutant['whole_mutant_utf8']!=proof['candidate']and mutant['error'],'every whole actually rejected source mutant')
    build=stages['build'];br=json.loads(build['REPORT.json']);need(br['status']=='PASS_DIAGNOSTIC_BUILD_ONLY'and len(br['complete64_objects'])==64,'complete observed native diagnostic build')
    need(br['source_summary']['complete_core_bodies_matched']==4470 and source_report['source_summary']['complete_core_bodies_matched']==4470,'all4470 whole core functions are checked by both original source gates')
    need(pin(build['heptatorch'])=={k:br['native'][k]for k in('bytes','sha256')}and build['heptatorch']==build['linker.stdout'],'complete actual native image equals actual linker stdout')
    need(all(p['exit_code']==0 and p['stdout_EOF']and p['stderr_EOF']and p['stderr']['bytes']==0 for p in br['processes']),'both actual compiler/linker clean complete EOF')
    original=stages['original'];candidate=stages['candidate'];reports={n:json.loads(stages[n]['REPORT.json'])for n in('original','candidate')}
    for name in('requests.frames.bin','responses.frames.bin','frames.jsonl'):need(original['trace/'+name]==candidate['trace/'+name],'every complete original/candidate wire byte')
    req=frames(original['trace/requests.frames.bin'],b'HTOWNR01');res=frames(original['trace/responses.frames.bin'],b'HTOWNS01');events=[json.loads(x)for x in original['trace/frames.jsonl'].splitlines()]
    need(len(req)==len(res)==len(events)==12220,'all12220 complete native frames')
    for i,e in enumerate(events):need(e['frame']==i+1 and e['request']==pin(req[i])and e['response']==pin(res[i]),'every full original event request/response bound')
    zip_path=Path('/dev/shm/heptatorch-numeric-v9-archive-recovery-v1/complete.zip')
    with zip_path.open('rb')as f:need(hashlib.file_digest(f,'sha256').hexdigest()=='163486394f239d0fa426b62151428ed60fec9afaa5a2257af73a5ddd75865e9e'and zip_path.stat().st_size==239660211,'whole original v9 source archive')
    owner_checks=[]
    with zipfile.ZipFile(zip_path)as z:
        prefix='original3043-matching/result/actual/batches/0000/native/owners/';index=json.loads(z.read(prefix+'index.json'));selected=[r for r in index if r['frame']<=11812]
        need(len(selected)==140,'all140 original unfiltered Owner checkpoints')
        for i,row in enumerate(selected):
            raw=z.read(prefix+row['raw']);d=lzma.LZMADecompressor();expected=d.decompress(raw);need(d.eof and not d.unused_data and pin(expected)==dict(bytes=row['length'],sha256=row['sha256']),'whole original archived Owner')
            actuals=[]
            for name in('original','candidate'):
                observed=reports[name]['original_owner_observations'][i];need(observed['frame']==row['frame']and observed['label']==row['label'],'same original Owner ordering and labels')
                image=observed['complete_actual_snapshot'];packed=stages[name][image['path']];need(pin(packed)=={k:image[k]for k in('bytes','sha256')},'entire retained actual Owner snapshot')
                dd=lzma.LZMADecompressor();actual=dd.decompress(packed);need(dd.eof and not dd.unused_data and actual==expected,'every original archived and fresh actual Owner byte equal');actuals.append(actual)
            need(actuals[0]==actuals[1],'complete original/candidate Owner equality');owner_checks.append(dict(frame=row['frame'],label=row['label'],whole_owner=pin(expected)))
    need(original['BOUNDARY_REPORT.json']==candidate['BOUNDARY_REPORT.json'],'all24 whole native boundary reports including all byte deltas')
    boundary=json.loads(original['BOUNDARY_REPORT.json']);need(boundary['boundary_count']==24 and boundary['every_original_byte_restored_before_close'],'original24 boundaries and complete final Owner restore')
    for name,report in reports.items():
        terminal=json.loads(stages[name]['trace/transport.json']);need(report['status']=='PASS_DIAGNOSTIC_ONLY'and report['terminal']==terminal and terminal['completed_frames']==12220 and terminal['exit_code']==0 and terminal['clean_eof']and terminal['process_stopped']and not terminal['cleanup_errors']and terminal['error']is None and terminal['stderr']['bytes']==terminal['stdout_after_responses']['bytes']==0,'complete native successful terminal '+name)
    result=dict(schema='heptatorch.view-sync-read-cache.complete-frozen-delivery-readback.v1',status='PASS_ALL_COMPLETE_SOURCE_MODEL_NATIVE_CUSTODY',transport_files=len(transport_rows),transport_bytes=sum(r['bytes']for r in transport_rows),
                stage_summaries=summaries,logical_files=sum(x['logical_files']for x in summaries),source_changes=3,source_unchanged=107,source_functions=4470,source_model=dict(counts=dict(counts),complete_memory_events=total_events,mutants=5,closure_functions=205),
                native=br['native'],native_image_headroom_bytes=br['all14_original_limits']['image_bytes']-br['native']['bytes'],actual_frames_per_target=12220,whole_owner_checks=owner_checks,whole_boundary_cases=24,
                measured=[dict(target=n,wall_seconds=r['elapsed_seconds'],child_user_seconds=r['child_user_seconds'],child_system_seconds=r['child_system_seconds'],timed_groups=r['timed_groups'],repeat_controls=r['repeat_controls'])for n,r in reports.items()],
                performance_interpretation='The complete measured pair did not show an end-to-end speedup. All mixed per-action samples are retained. No original3043 projection is made.',
                original3043_qualification=None,fresh65_qualification=None,canonical_adoption=False,elapsed_seconds=time.monotonic()-start)
    signal.alarm(0);raw=enc(result);Path('/tmp/heptatorch-root-view-sync-full-review-v1/REPORT.json').open('xb').write(raw)
    print(json.dumps(dict(status=result['status'],logical_files=result['logical_files'],model_events=total_events,frames=12220,owners=140,boundaries=24,report=pin(raw),elapsed=result['elapsed_seconds']),sort_keys=True))
if __name__=='__main__':main()
