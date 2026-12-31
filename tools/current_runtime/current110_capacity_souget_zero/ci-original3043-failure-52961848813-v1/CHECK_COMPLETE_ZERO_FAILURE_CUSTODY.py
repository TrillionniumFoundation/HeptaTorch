"""Read all retained bytes of the actual capacity-zero failed formal run.

All 335 custody parts, three manifest parts, fifteen original wire sessions,
and 10,130 complete Owner censuses are checked. Seven original indexes and
1,156 unindexed censuses remain distinct. The original ZIP has 18,808 members;
its full measured census is retained, while 18,388 original payloads are embedded.
No original numerical success, missing index or live pointer is inferred.
"""
from pathlib import Path
import argparse,ast,base64,collections,gzip,hashlib,json,resource,signal,struct,tarfile,tempfile,time,zlib

def need(v,m):
    if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def gitsha(b):return hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()
def enc(j):return(json.dumps(j,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def alarm(s,f):raise TimeoutError('complete custody reader120second wall bound')
class CompleteGzipStream:
    """One bounded gzip stream, including CRC, every tar byte and exact EOF."""
    def __init__(self,source,expected):
        self.source=source;self.expected=expected;self.decoder=zlib.decompressobj(31)
        self.pending=b'';self.finished=False;self.total=0;self.hash=hashlib.sha256()
    def read(self,size):
        need(type(size)is int and 0<=size<=1<<20,'bounded complete gzip read')
        out=bytearray()
        while len(out)<size and not self.finished:
            if self.decoder.eof:
                need(not self.decoder.unused_data and not self.decoder.unconsumed_tail
                     and not self.pending and self.source.read(1)==b'','single gzip and exact compressed EOF')
                need(self.decoder.flush()==b'','complete gzip flush')
                self.finished=True;break
            if not self.pending:
                self.pending=self.source.read(65536)
                need(self.pending,'complete gzip must reach its CRC and EOF')
            chunk=self.decoder.decompress(self.pending,size-len(out))
            self.pending=self.decoder.unconsumed_tail;out.extend(chunk)
        raw=bytes(out);self.total+=len(raw);self.hash.update(raw)
        need(self.total<=self.expected['bytes'],'bounded complete decoded tar')
        return raw
    def finish(self):
        while self.read(1<<20):pass
        need(self.finished and dict(bytes=self.total,sha256=self.hash.hexdigest())==self.expected,
             'every decoded tar byte including all padding and exact EOF')

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--custody',type=Path,default=Path(__file__).resolve().parent);ap.add_argument('--report',type=Path);a=ap.parse_args()
    resource.setrlimit(resource.RLIMIT_CPU,(90,90));resource.setrlimit(resource.RLIMIT_AS,(1<<30,1<<30));resource.setrlimit(resource.RLIMIT_CORE,(0,0));signal.signal(signal.SIGALRM,alarm);signal.alarm(120)
    started=time.monotonic();root=a.custody
    envelope_raw=(root/'COMPLETE_FAILURE_CUSTODY.envelope.json').read_bytes()
    need(pin(envelope_raw)==dict(bytes=172777,sha256='671abf919bf7dee0992e278b354c925139ed27d93b94de7b5d32b9f051c24bcf'),'entire frozen custody envelope')
    env=json.loads(envelope_raw);offset=0;packed=tempfile.TemporaryFile(dir='/dev/shm');packed_hash=hashlib.sha256()
    need(len(env['parts'])==335 and env['logical_files']==18394,'complete fixed custody part population')
    for i,row in enumerate(env['parts']):
        b=(root/row['name']).read_bytes();need(pin(b)=={k:row[k]for k in('bytes','sha256')}and gitsha(b)==row['git_blob_sha'],'whole transport part bytes and Git identity')
        j=json.loads(b);raw=base64.b64decode(j['data_base64'],validate=True)
        need(j['index']==i and j['offset']==offset and j['raw']==pin(raw),'complete ordered part and offset')
        need(packed.write(raw)==len(raw),'entire compressed part written');packed_hash.update(raw);offset+=len(raw)
    packed.flush();packed.seek(0)
    need(dict(bytes=offset,sha256=packed_hash.hexdigest())==env['compressed']==dict(bytes=160730115,sha256='5189e6e4250ce7fc8b488e94df209f8e1fde4faa8f6b4cbc074dd7422250464f'),'whole compressed custody')
    need(env['decoded_tar']==dict(bytes=740075520,sha256='422fa20f8dfd86acf7a18610b3ea2450e794e7d5a3aef0c4c609c8dac1745e03'),'fixed complete decoded tar')
    manifest_envelope=(root/'COMPLETE_FAILURE_CUSTODY_MANIFEST.envelope.json').read_bytes()
    need(pin(manifest_envelope)==dict(bytes=1940,sha256='2f76459640996542ca7a7435fba152a70b1d76aa39fe3b16eb2f57e7a3a1aa77'),'whole frozen complete-manifest envelope')
    menv=json.loads(manifest_envelope);need(len(menv['parts'])==3,'all three manifest parts');mparts=[];offset=0
    for i,row in enumerate(menv['parts']):
        b=(root/row['name']).read_bytes();need(pin(b)=={k:row[k]for k in('bytes','sha256')}and gitsha(b)==row['git_blob_sha'],'whole manifest transport part')
        j=json.loads(b);v=base64.b64decode(j['data_base64'],validate=True)
        need(j['index']==i and j['offset']==offset and j['raw']==pin(v),'ordered complete manifest fragment');mparts.append(v);offset+=len(v)
    mpacked=b''.join(mparts);del mparts
    need(pin(mpacked)==menv['compressed']==dict(bytes=1273028,sha256='f870eb6e5758a41f1832d63496046290de5d78f8729acdb744901f94c3e4efaa'),'whole separately compressed manifest')
    md=zlib.decompressobj(31);outside=md.decompress(mpacked,10000001)
    need(len(outside)<=10000000 and md.eof and not md.unused_data and not md.unconsumed_tail,'one complete bounded manifest gzip')
    need(md.flush()==b''and pin(outside)==menv['decoded_manifest']==env['complete_manifest'],'entire original manifest restored from all three pieces')
    del mpacked
    need(pin(outside)==dict(bytes=6332589,sha256='6aea4659da6c0a187a77485686d316801d3c5345d93d46ff5347dad6734e7022'),'whole stable manifest identity')
    manifest=json.loads(outside);need(manifest['files_count']==len(manifest['files'])==18394,'all18394 logical files')
    need(manifest['complete_original_members_preserved']==18388 and manifest['complete_original_ZIP_bytes_in_this_tar']is False,'explicit retained population and whole ZIP boundary')
    logical={row['logical']:row for row in manifest['files']};need(len(logical)==18394,'unique logical names')
    wanted={row['member']:{k:row[k]for k in('bytes','sha256')}for row in manifest['files']}
    auditor_path=Path(__file__).with_name('AUDIT_COMPLETE_ZERO_RECOVERY.py');auditor=auditor_path.read_bytes()
    need(pin(auditor)==dict(bytes=15070,sha256='e234ca90db4b3d1943b6e2ae136b04f90cedbf3f59b15f508f6fcbea5814b582'),'whole original completed audit controller')
    source=auditor.decode();tree=ast.parse(source);names=('need','pin','Frames','frame_key','wire_status','audit_session','replay_prefixes')
    definitions={n.name:ast.get_source_segment(source,n)for n in tree.body if isinstance(n,(ast.FunctionDef,ast.ClassDef))and n.name in names}
    need(set(definitions)==set(names),'all original pure wire definitions')
    scope=dict(collections=collections,json=json,struct=struct,hashlib=hashlib)
    for name in names:exec(compile(definitions[name],str(auditor_path),'exec'),scope)
    with tempfile.TemporaryDirectory(prefix='heptatorch-zero-failure-readback-',dir='/dev/shm')as td:
        base=Path(td);seen=set()
        decoded=CompleteGzipStream(packed,env['decoded_tar'])
        with tarfile.open(fileobj=decoded,mode='r|',bufsize=65536)as t:
            for member in t:
                need(member.isfile()and not member.sparse and member.name not in seen,'ordinary unique tar member');seen.add(member.name)
                b=t.extractfile(member).read();need(len(b)==member.size,'entire tar payload')
                if member.name=='MANIFEST.json':need(b==outside,'whole embedded external manifest equality')
                else:
                    need(member.name in wanted and pin(b)==wanted[member.name],'every full unique original payload')
                    need(member.name=='content/'+wanted[member.name]['sha256'],'fixed content identity path')
                    (base/wanted[member.name]['sha256']).write_bytes(b)
        need(seen=={'MANIFEST.json',*wanted},'entire closed tar member set')
        decoded.finish();packed.close()
        def get(name):
            row=logical[name];b=(base/row['sha256']).read_bytes();need(pin(b)=={k:row[k]for k in('bytes','sha256')},'complete logical payload '+name);return b
        report=json.loads(get('REPORT.json'))
        need(report['status']=='PASS_COMPLETE_ORIGINAL_FAILURE_CUSTODY_AUDIT'and report['actual_original3043_pass']is False and report['native_executed_by_this_audit']is False,'observed failure-only original audit')
        census=json.loads(get('COMPLETE_ZIP_CENSUS.json'));rows={r['name']:r for r in census['members']}
        need(len(rows)==len(census['members'])==18808 and sum(r['bytes']for r in rows.values())==1411261276,'complete original ZIP member census')
        need(census['archive']==report['archive']==manifest['original_complete_ZIP'],'exact original full archive identity')
        originals=[n for n in logical if n.startswith('retained/')]
        need(len(originals)==18388,'all18388 retained complete original members')
        for name in originals:
            b=get(name);row=rows[name[len('retained/'):]]
            need(pin(b)=={k:row[k]for k in('bytes','sha256')}and gitsha(b)==row['git_blob_sha'],'every retained original matches full ZIP census')
        class Retained:
            def open(self,name):
                row=logical['retained/'+name];return(base/row['sha256']).open('rb')
            def read(self,name):return get('retained/'+name)
        sessions=[scope['audit_session'](Retained(),s['prefix'],rows)for s in report['sessions']]
        need(sessions==report['sessions']and len(sessions)==15 and sum(s['events']for s in sessions)==1515145,'all fifteen complete original wire sessions and pending tails independently reproduced')
        prefixes=scope['replay_prefixes'](Retained(),rows,sessions)
        need(prefixes==report['all_replay_prefixes_complete_byte_comparison'],'all full and partial original replay streams exactly equal native prefixes')
        expected=json.loads(get('COMPLETE_OWNER_WATERMARKS.json'));watermarks=collections.defaultdict(list)
        for name in originals:
            actual=name[len('retained/'):]
            if '/owners/census-'not in actual or not actual.endswith('.json'):continue
            b=get(name);j=json.loads(b);key=actual.split('/owners/')[0]
            watermarks[key].append(dict(name=actual,frame=j['frame'],label=j['label'],next_node=j['next_node'],live_counts=j['live_counts'],slots=j['slots'],whole_census=pin(b)))
        for values in watermarks.values():values.sort(key=lambda r:r['name'])
        prior={k:sorted(v,key=lambda r:r['name'])for k,v in expected['rows'].items()}
        need(dict(watermarks)==prior and sum(map(len,watermarks.values()))==10130,'all10130 complete original census records and watermarks')
        owner_report_raw=get('COMPLETE_OWNER_PHYSICAL_AUDIT_REPORT.json');owner_report=json.loads(owner_report_raw)
        need(pin(owner_report_raw)==dict(bytes=8659,sha256='054557e7baa8afd3cfcc189f3f2394a4a7f8ad659dcda0cb8c18922ebf2ff809'),'complete previously executed original Owner decoder report')
        linkage_raw=get('COMPLETE_OWNER_PHYSICAL_LINKAGE.json');linkage=json.loads(linkage_raw)
        need(pin(linkage_raw)==owner_report['complete_linkage']==dict(bytes=14812386,sha256='b80f907129f1ec057176705dd338d7855e1295c64c5dc5677ec500f17d6b2cba'),'whole physical Owner linkage')
        need(owner_report['status']=='PASS_ALL_ORIGINAL_OWNER_BYTES_CENSUSES_AND_INDEX_LINKS'and owner_report['native_processes_executed']==0 and linkage['native_executed']is False and linkage['archive']==report['archive'],'preserved full original Owner semantic audit')
        original_decoder=Path(__file__).with_name('original-owner-observer.py').read_bytes();decoder_derivation=Path(__file__).with_name('COMPLETE_OWNER_DECODER_DERIVATION.json').read_bytes();normalizer=Path(__file__).with_name('VERIFY_COMPLETE_ZERO_OWNER_ORIGINALS.py').read_bytes()
        need(pin(original_decoder)==owner_report['original_decoder']==linkage['original_decoder']and pin(decoder_derivation)==owner_report['decoder_derivation']==linkage['decoder_derivation'],'whole original decoder and complete pure derivation')
        need(pin(normalizer)==dict(bytes=14216,sha256='87ecfa5dd56e8d11eb66d9fcd4f058c1828227346037e3e11944a09041c9a320')and normalizer.count(b"core=decoder(raw,0,'')")==2,'complete previously executed physical decoder and exact core normalization')
        physical={r['name']:r for r in linkage['physical_members']};unique=linkage['unique_decoded_contents']
        need(set(physical)=={n[len('retained/'):]for n in originals if n.endswith('.owner.xz')}and len(physical)==len(linkage['physical_members'])==8107 and len(unique)==4101,'all physical Owner members and prior decoded contents')
        for name,row in physical.items():
            raw=get('retained/'+name);key=row['complete_decoded_content_key']
            need(pin(raw)==row['compressed']==unique[key]['compressed']and row['decoded']==unique[key]['decoded'],'entire compressed Owner and its recorded full decoder identity')
            need(name.rsplit('/',1)[1]==row['decoded']['sha256']+'.owner.xz','entire original digest-named Owner')
        linked=[];replays=0;covered_censuses=set()
        need(linkage['sessions']==owner_report['sessions']and len(linkage['sessions'])==7,'all seven complete physical Owner session proofs')
        for session in linkage['sessions']:
            prefix=session['prefix'];iname=prefix+'owners/index.json';index_raw=get('retained/'+iname);index=json.loads(index_raw);summary_raw=get('retained/'+prefix+'owners/SUMMARY.json');summary=json.loads(summary_raw)
            need(pin(index_raw)==session['index']==summary['index']and pin(summary_raw)==session['summary'],'complete original Owner index and summary')
            need(len(index)==session['physical_records']==summary['full_owner_reads']==1282 and summary['all_eight_tables_checked']and summary['only_descriptor_pages_remain'],'complete original1282 Owner records')
            for ordinal,row in enumerate(index):
                name=prefix+'owners/'+row['raw'];item=physical[name];key=item['complete_decoded_content_key'];cname=prefix+'owners/'+row['census']['path'];craw=get('retained/'+cname);census=json.loads(craw)
                need(row['census']['path']=='census-%04d.json'%ordinal and pin(craw)=={k:row['census'][k]for k in('bytes','sha256')},'each whole original physical census and ordinal')
                need(item['decoded']==dict(bytes=row['length'],sha256=row['sha256'])and census['frame']==row['frame']and census['label']==row['label'],'entire index-to-decoded-Owner and census binding')
                core=dict(census,frame=0,label='');need(pin(enc(core))==unique[key]['core_pin'],'all original census fields equal the previously fully decoded Owner core');covered_censuses.add(cname)
                linked.append(dict(index=iname,ordinal=ordinal,frame=row['frame'],label=row['label'],raw_member=name,original_pointer=row['pointer'],original_live=row['live'],census_member=cname,census=pin(craw),complete_decoded_content_key=key,complete_census_equal=True))
            replay=session['complete_replay_report']
            if replay is not None:
                rr=get('retained/'+replay['name']);r=json.loads(rr);need(pin(rr)==replay['whole']and r['status']=='PASS'and r['reads']==r['expected_reads']==replay['reads']==1282,'whole original complete replay Owner report')
                need(r['records']==[dict(frame=x['frame'],sha256=x['sha256'],bytes=x['length'],equal=True)for x in index],'every complete original Owner replay record');replays+=1
            need(session['partial_replay_owner_read_count_inferred']is False,'no inferred Owner reads for either partial replay')
        need(linked==linkage['all_index_records']and len(linked)==8974 and replays==6,'all physical original Owner linkage records independently restored')
        partial_links=[];partial_sessions=[]
        partial_prefixes=[s['prefix']for s in sessions if s['prefix'].endswith('/native/')and s['transport']is None]
        need(partial_prefixes==['original3043-canonical/result/actual/batches/0003/native/'],'the exact original unindexed native session')
        by_session={s['prefix']:s for s in sessions}
        for prefix in partial_prefixes:
            owner_prefix=prefix+'owners/'
            need(owner_prefix+'index.json'not in rows and owner_prefix+'SUMMARY.json'not in rows,
                 'missing original final index and summary remain missing')
            raw_names=sorted(n for n in physical if n.startswith(owner_prefix))
            census_names=sorted(n[len('retained/'):]for n in originals if n.startswith('retained/'+owner_prefix+'census-')and n.endswith('.json'))
            need(len(raw_names)==925 and len(census_names)==1156,'whole original unindexed physical population')
            cores=collections.defaultdict(list);covered_raw=set();last_frame=-1;ambiguous=0
            for name in raw_names:
                key=physical[name]['complete_decoded_content_key']
                cores[unique[key]['core_pin']['sha256']].append((name,key))
            for ordinal,cname in enumerate(census_names):
                need(cname==owner_prefix+'census-%04d.json'%ordinal,'all unindexed original census ordinals')
                craw=get('retained/'+cname);census=json.loads(craw)
                need(type(census['frame'])is int and last_frame<=census['frame']<=by_session[prefix]['events'],'all unindexed original frame bounds')
                last_frame=census['frame'];core_pin=pin(enc(dict(census,frame=0,label='')))
                candidates=[]
                for name,key in cores.get(core_pin['sha256'],[]):
                    need(core_pin==unique[key]['core_pin'],'all complete original census fields bind the decoded Owner core')
                    candidates.append(dict(raw_member=name,complete_decoded_content_key=key,decoded=physical[name]['decoded']))
                    covered_raw.add(name)
                need(candidates,'each whole unindexed census has complete retained raw content')
                if len(candidates)>1:ambiguous+=1
                partial_links.append(dict(census_member=cname,census=pin(craw),frame=census['frame'],label=census['label'],
                    complete_raw_content_candidates=candidates,complete_census_equal=True,
                    original_index_record_present=False,original_pointer_inferred=False))
                need(cname not in covered_censuses,'original indexed and unindexed census populations are disjoint')
                covered_censuses.add(cname)
            partial_sessions.append(dict(prefix=prefix,compressed_Owner_members=len(raw_names),complete_censuses=len(census_names),
                last_capture_frame=last_frame,complete_native_events=by_session[prefix]['events'],
                census_records_with_multiple_content_candidates=ambiguous,
                retained_raw_members_without_a_completed_census=sorted(set(raw_names)-covered_raw),
                original_index_present=False,final_descriptor_only_contract_claimed=False,
                partial_replay_owner_read_count_inferred=False))
        need(partial_links==linkage['partial_census_content_links']and len(partial_links)==1156,
             'every complete unindexed original census-to-content candidate relation reproduced')
        need(partial_sessions==linkage['partial_native_sessions']==owner_report['partial_native_owner_sessions'],
             'whole original interrupted-session facts without invented indexes pointers or cleanup')
        need(covered_censuses=={n[len('retained/'):]for n in originals if '/owners/census-'in n and n.endswith('.json')}
             and len(covered_censuses)==len(linked)+len(partial_links)==10130,
             'complete disjoint indexed and unindexed census population')
        need(set(unique)=={r['complete_decoded_content_key']for r in physical.values()},
             'all prior decoded Owner contents are bound to retained physical originals')
        for worker in report['workers']:
            prefix='retained/original3043-'+worker['client']+'/result/'
            need(json.loads(get(prefix+'WORKER_PROCESS.json'))==worker['worker'],'complete original worker process record')
            progress=[json.loads(line)for line in get(prefix+'worker.stdout').splitlines()]
            need(progress==worker['progress']and len(progress)==3 and [x['matched']for x in progress]==[128,256,384]and all(x['mismatched']==0 for x in progress),'exact original completed population')
    result=dict(schema='heptatorch.capacity-zero.complete-independent-custody-reader.v1',status='PASS_COMPLETE_RETAINED_FAILURE_BYTES_EVENTS_AND_CENSUSES',
        logical_files=18394,complete_original_members=18388,unique_content_members=len(wanted),
        all_original_ZIP_census_members=18808,all_original_ZIP_uncompressed_bytes=1411261276,whole_original_ZIP_embedded=False,
        complete_original_wire_sessions=15,complete_original_frame_events=1515145,complete_original_owner_censuses=10130,
        all_original_pending_tails_equal=True,all_complete_and_partial_replay_prefixes_equal=True,
        complete_original_compressed_Owner_members=8107,complete_original_index_records=8974,
        complete_unindexed_census_content_relations=1156,complete_original_Owner_replay_reports=6,
        original_partial_index_present=False,original_partial_pointer_inferred=False,partial_final_cleanup_inferred=False,
        previous_full_original_Owner_decoder_result_bound=True,full_Owner_decoder_reexecuted_by_this_reader=False,
        actual_original3043_pass=False,native_executed=False,elapsed_seconds=time.monotonic()-started)
    signal.alarm(0)
    if a.report is not None:
        with a.report.open('xb')as f:f.write(enc(result))
    print(json.dumps(result,sort_keys=True))
if __name__=='__main__':main()
