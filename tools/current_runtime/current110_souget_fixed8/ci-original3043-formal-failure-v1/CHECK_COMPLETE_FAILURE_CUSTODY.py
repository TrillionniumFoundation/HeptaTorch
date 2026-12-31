"""Read the complete frozen failure custody, without executing a native product.

All transport parts, all unique payload bytes, every one of six wire sessions,
and all4738 retained original Owner census records are read again. The original
ZIP has9031 members; non-retained payloads are represented by its complete
previously measured census, not asserted to be embedded in this transport.
"""
from pathlib import Path
import argparse,base64,collections,gzip,hashlib,io,json,resource,signal,tarfile,tempfile,time,zlib

def need(v,m):
    if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def gitsha(b):return hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()
def enc(j):return(json.dumps(j,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def alarm(s,f):raise TimeoutError('complete custody reader120second wall bound')
def main():
    ap=argparse.ArgumentParser();ap.add_argument('--custody',type=Path,default=Path(__file__).resolve().parent);ap.add_argument('--report',type=Path);a=ap.parse_args()
    resource.setrlimit(resource.RLIMIT_CPU,(90,90));resource.setrlimit(resource.RLIMIT_AS,(1<<30,1<<30));resource.setrlimit(resource.RLIMIT_CORE,(0,0));signal.signal(signal.SIGALRM,alarm);signal.alarm(120)
    started=time.monotonic();root=a.custody
    envelope_raw=(root/'COMPLETE_FAILURE_CUSTODY.envelope.json').read_bytes()
    need(pin(envelope_raw)==dict(bytes=19616,sha256='a8ed1ac2415168feb96d9cc43d08a1b0da138dd364f07802f2d5f2a87c1eab9c'),'entire frozen custody envelope')
    env=json.loads(envelope_raw);pieces=[];offset=0
    for i,row in enumerate(env['parts']):
        b=(root/row['name']).read_bytes();need(pin(b)=={k:row[k]for k in('bytes','sha256')}and gitsha(b)==row['git_blob_sha'],'whole transport part bytes and Git identity')
        j=json.loads(b);raw=base64.b64decode(j['data_base64'],validate=True)
        need(j['index']==i and j['offset']==offset and j['raw']==pin(raw),'complete ordered part and offset');pieces.append(raw);offset+=len(raw)
    packed=b''.join(pieces);del pieces
    need(pin(packed)==env['compressed']==dict(bytes=18453478,sha256='c857ed36fcb17f9fc70fe6f583c1765476cf8ecf66b51fee21704d479254e7aa'),'whole compressed custody')
    decoder=zlib.decompressobj(31);h=hashlib.sha256();total=0
    for at in range(0,len(packed),65536):
        b=decoder.decompress(packed[at:at+65536]);h.update(b);total+=len(b)
    b=decoder.flush();h.update(b);total+=len(b)
    need(decoder.eof and not decoder.unused_data and not decoder.unconsumed_tail,'single whole gzip CRC and exact EOF')
    need(dict(bytes=total,sha256=h.hexdigest())==env['decoded_tar'],'complete decoded tar bytes')
    outside=(root/'COMPLETE_FAILURE_CUSTODY.MANIFEST.json').read_bytes();need(pin(outside)==env['complete_manifest'],'entire external manifest')
    manifest=json.loads(outside);need(manifest['files_count']==len(manifest['files'])==4790,'all4790 logical files')
    need(manifest['complete_original_members_preserved']==4785 and manifest['complete_original_ZIP_bytes_in_this_tar']is False,'explicit retained population and whole ZIP boundary')
    logical={row['logical']:row for row in manifest['files']};need(len(logical)==4790,'unique logical names')
    wanted={row['member']:{k:row[k]for k in('bytes','sha256')}for row in manifest['files']}
    auditor=Path(__file__).with_name('AUDIT_COMPLETE_SOUGET_RECOVERED.py').read_bytes()
    need(pin(auditor)==dict(bytes=11487,sha256='fb6b60950d7d8c69f3280e7a7b90f9531c00be993ec61ece4f937c39e6e78e83'),'whole original completed audit controller')
    scope={'__name__':'complete_failure_custody_readonly','__file__':str(Path(__file__).with_name('AUDIT_COMPLETE_SOUGET_RECOVERED.py'))}
    exec(compile(auditor,scope['__file__'],'exec'),scope)
    with tempfile.TemporaryDirectory(prefix='heptatorch-souget-failure-readback-',dir='/dev/shm')as td:
        base=Path(td);seen=set()
        with tarfile.open(fileobj=io.BytesIO(packed),mode='r|gz')as t:
            for member in t:
                need(member.isfile()and not member.sparse and member.name not in seen,'ordinary unique tar member');seen.add(member.name)
                b=t.extractfile(member).read();need(len(b)==member.size,'entire tar payload')
                if member.name=='MANIFEST.json':need(b==outside,'whole embedded external manifest equality')
                else:
                    need(member.name in wanted and pin(b)==wanted[member.name],'every full unique original payload')
                    need(member.name=='content/'+wanted[member.name]['sha256'],'fixed content identity path')
                    (base/wanted[member.name]['sha256']).write_bytes(b)
        need(seen=={'MANIFEST.json',*wanted},'entire closed tar member set')
        del packed
        def get(name):
            row=logical[name];b=(base/row['sha256']).read_bytes();need(pin(b)=={k:row[k]for k in('bytes','sha256')},'complete logical payload '+name);return b
        report=json.loads(get('REPORT.json'))
        need(report['status']=='PASS_COMPLETE_ORIGINAL_FAILURE_CUSTODY_AUDIT'and report['actual_original3043_pass']is False and report['native_executed_by_this_audit']is False,'observed failure-only original audit')
        census=json.loads(get('COMPLETE_ZIP_CENSUS.json'));rows={r['name']:r for r in census['members']}
        need(len(rows)==9031 and sum(r['bytes']for r in rows.values())==789195158,'complete original ZIP member census')
        need(census['archive']==report['archive']==manifest['original_complete_ZIP'],'exact original full archive identity')
        originals=[n for n in logical if n.startswith('retained/')]
        need(len(originals)==4785,'all4785 retained complete original members')
        for name in originals:
            b=get(name);row=rows[name[len('retained/'):]]
            need(pin(b)=={k:row[k]for k in('bytes','sha256')}and gitsha(b)==row['git_blob_sha'],'every retained original matches full ZIP census')
        class Retained:
            def open(self,name):
                row=logical['retained/'+name];return(base/row['sha256']).open('rb')
            def read(self,name):return get('retained/'+name)
        sessions=[scope['audit_session'](Retained(),s['prefix'],rows)for s in report['sessions']]
        need(sessions==report['sessions']and len(sessions)==6 and sum(s['events']for s in sessions)==616416,'all six complete original wire sessions and pending tails independently reproduced')
        expected=json.loads(get('COMPLETE_OWNER_WATERMARKS.json'));watermarks=collections.defaultdict(list)
        for name in originals:
            actual=name[len('retained/'):]
            if '/owners/census-'not in actual or not actual.endswith('.json'):continue
            b=get(name);j=json.loads(b);key=actual.split('/owners/')[0]
            watermarks[key].append(dict(name=actual,frame=j['frame'],label=j['label'],next_node=j['next_node'],live_counts=j['live_counts'],slots=j['slots'],whole_census=pin(b)))
        for values in watermarks.values():values.sort(key=lambda r:r['name'])
        prior={k:sorted(v,key=lambda r:r['name'])for k,v in expected['rows'].items()}
        need(dict(watermarks)==prior and sum(map(len,watermarks.values()))==4738,'all4738 complete original census records and watermarks')
        for worker in report['workers']:
            prefix='retained/original3043-'+worker['client']+'/result/'
            need(json.loads(get(prefix+'WORKER_PROCESS.json'))==worker['worker'],'complete original worker process record')
            progress=[json.loads(line)for line in get(prefix+'worker.stdout').splitlines()]
            need(progress==worker['progress']and len(progress)==1 and progress[0]['matched']==128 and progress[0]['mismatched']==0,'exact original completed population')
    result=dict(schema='heptatorch.souget-formal.complete-independent-custody-reader.v1',status='PASS_COMPLETE_RETAINED_FAILURE_BYTES_EVENTS_AND_CENSUSES',logical_files=4790,complete_original_members=4785,unique_content_members=len(wanted),all_original_ZIP_census_members=9031,all_original_ZIP_uncompressed_bytes=789195158,whole_original_ZIP_embedded=False,complete_original_wire_sessions=6,complete_original_frame_events=616416,complete_original_owner_censuses=4738,all_original_pending_tails_equal=True,actual_original3043_pass=False,native_executed=False,elapsed_seconds=time.monotonic()-started)
    signal.alarm(0)
    if a.report is not None:
        with a.report.open('xb')as f:f.write(enc(result))
    print(json.dumps(result,sort_keys=True))
if __name__=='__main__':main()
