"""Read the entire actual model capsule and invert only its proof schema tag."""
from pathlib import Path
import base64,hashlib,io,json,os,stat,tarfile,zlib

ROOT=Path(__file__).resolve().parent
OUT=Path('/dev/shm/heptatorch-root-capacity-souget-physical-cache-recovery-v2/model-v4')
PREVIOUS=Path('/workspace/heptatorch-root-capacity-souget-physical-cache-v1')
READS=[]
def need(v,m):
    if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def gitsha(b):return hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()
def enc(j):return(json.dumps(j,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def version(s):return {k:getattr(s,'st_'+k)for k in('dev','ino','mode','nlink','uid','gid','size','mtime_ns','ctime_ns')}
def read(p):
    path_before=p.lstat();need(stat.S_ISREG(path_before.st_mode),'ordinary current output')
    with os.fdopen(os.open(p,os.O_RDONLY|os.O_NOFOLLOW),'rb')as f:
        before=os.fstat(f.fileno());b=f.read();after=os.fstat(f.fileno())
    need(version(path_before)==version(before)==version(after)==version(p.lstat())and len(b)==before.st_size,'complete stable physical file and all nine fields')
    READS.append(dict(path=str(p),**pin(b),git_blob_sha=gitsha(b),version_before=version(before),version_after=version(after)))
    return b
def decode(b,expected,wbits):
    d=zlib.decompressobj(wbits);raw=d.decompress(b,expected['bytes']+1)
    need(len(raw)<=expected['bytes']and not d.unconsumed_tail,'declared complete decoded extent')
    raw+=d.flush();need(d.eof and not d.unused_data and not d.unconsumed_tail and pin(raw)==expected,'single complete compressed payload CRC EOF and identity')
    return raw
def unpack(row):
    packed=base64.b64decode(row['data_base64'],validate=True);need(pin(packed)==row['zlib'],'entire nested compressed payload')
    return decode(packed,row['raw'],15)
def main():
    pre=json.loads(read(ROOT/'MODEL_V4_PRELAUNCH_LEDGER.json'))
    for row in pre['files']:
        b=read(Path(row['path']));need(pin(b)=={k:row[k]for k in('bytes','sha256')}and gitsha(b)==row['git_blob_sha'],'entire frozen prelaunch file remains exact')
    process=json.loads(read(ROOT/'model.PROCESS.json'));stdout=read(ROOT/'model.stdout');stderr=read(ROOT/'model.stderr')
    need(process['command']==pre['command'][-2:]and process['exit_code']==0 and process['outer_timeout']is False and process['outer_seconds']==100 and process['stdout_EOF']is True and process['stderr_EOF']is True and process['child_reaped']is True,'exact actual successful bounded command and complete terminal streams')
    need(pin(stdout)==process['stdout']and pin(stderr)==process['stderr']and stderr==b'','entire original actual process streams')
    capture=json.loads(read(ROOT/'model.CAPTURE_PROCESS.json'));capture_stdout=read(ROOT/'model.CAPTURE.stdout');capture_stderr=read(ROOT/'model.CAPTURE.stderr')
    need(capture['exit_code']==0 and capture['whole_output_persistent']is True and capture['stdout']==pin(capture_stdout)and capture['stderr']==pin(capture_stderr)and capture_stderr==b'','entire successful persistent capture process')
    capsule=ROOT/'model-capsule';envelope_raw=read(capsule/'CAPSULE.envelope.json');e=json.loads(envelope_raw)
    manifest_raw=read(capsule/'CAPSULE.MANIFEST.json');m=json.loads(manifest_raw)
    need(e['complete_manifest']==pin(manifest_raw)and e['logical_files']==e['unique_payloads']==m['files_count']==len(m['files'])==2 and e['complete_roundtrip_equal']is True,'complete actual model capsule population')
    parts=[];offset=0
    for i,row in enumerate(e['parts']):
        need(row['name']==f'parts/part-{i:03d}.json','canonical ordered original part name')
        raw=read(capsule/row['name']);need(pin(raw)=={k:row[k]for k in('bytes','sha256')}and gitsha(raw)==row['git_blob_sha'],'entire original transport part identity')
        part=json.loads(raw);need(type(part['index'])is int and type(part['offset'])is int and part['index']==i and part['offset']==offset,'complete contiguous part order')
        chunk=base64.b64decode(part['data_base64'],validate=True);need(pin(chunk)==part['raw'],'whole part decoded payload');parts.append(chunk);offset+=len(chunk)
    compressed=b''.join(parts);need(pin(compressed)==e['compressed']and read(capsule/'COMPLETE.tar.gz')==compressed,'entire capsule and all parts equal')
    tar=decode(compressed,e['decoded_tar'],31);members={}
    with tarfile.open(fileobj=io.BytesIO(tar),mode='r:')as archive:
        for item in archive:
            need(item.isfile()and not item.sparse and item.name not in members,'unique ordinary complete archive member')
            value=archive.extractfile(item).read();need(len(value)==item.size,'whole archive member');members[item.name]=value
    need(members.pop('MANIFEST.json')==manifest_raw and set(members)=={r['member']for r in m['files']},'complete closed archive and exact embedded manifest')
    logical={}
    for row in m['files']:
        value=members[row['member']]
        need(row['logical']not in logical and row['member']=='content/'+row['sha256']and row['version_before']==row['version_after'],'unique canonical logical body and unchanged original capture fields')
        need(pin(value)=={k:row[k]for k in('bytes','sha256')}and gitsha(value)==row['git_blob_sha']and read(OUT/row['logical'])==value,'every complete archived output equals actual original')
        logical[row['logical']]=value
    need(set(logical)=={'COMPLETE_PROOF.json.gz','REPORT.json'},'complete original model output files')
    report=json.loads(logical['REPORT.json']);need(read(ROOT/'PHYSICAL_CACHE_MODEL_V4_REPORT.json')==logical['REPORT.json'],'entire durable and stage report equality')
    need(report['status']=='PASS_COMPLETE_OWNER_WRITES_FIRST_TRAPS_AND_ORDERED_READ_SUBSEQUENCE'and report['schema']=='heptatorch.view-sync-physical-cursor.actual-complete-source-model.v4','actual original model report status and v4 schema')
    need(report['counts']==dict(cases=289,exact_predecessor_event_cases=142,first_traps=58,original_view_base_calls=157,write_cases=152)and report['mutants_rejected']==10 and report['closure_functions']==205 and report['within_page_pointer_identities']==1785,'complete unchanged actual populations')
    need((report['original_cpu_seconds'],report['original_wall_seconds'],report['original_address_space_bytes'])==(60,90,1<<30)and report['original3043_qualification']is None and report['native_executed']is False,'original model budgets and qualification boundary')
    old_report=json.loads(read(PREVIOUS/'PHYSICAL_CACHE_MODEL_V3_REPORT.json'))
    need({k:v for k,v in report.items()if k not in('schema','proof','elapsed_seconds')}=={k:v for k,v in old_report.items()if k not in('schema','proof','elapsed_seconds')},'every non-version non-timing report field equals actual prior v3 report')
    need(pin(logical['COMPLETE_PROOF.json.gz'])==report['proof']['compressed'],'entire actual compressed proof')
    proof_raw=decode(logical['COMPLETE_PROOF.json.gz'],report['proof']['decoded'],31);proof=json.loads(proof_raw)
    need((json.dumps(proof,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode()==proof_raw,'complete canonical actual proof JSON')
    current=b'heptatorch.view-sync-physical-cursor.complete-source-model-proof.v4';previous=b'heptatorch.view-sync-physical-cursor.complete-source-model-proof.v3'
    need(proof_raw.count(current)==1 and previous not in proof_raw,'one exact proof version literal')
    inverse=proof_raw.replace(current,previous,1)
    need(pin(inverse)==old_report['proof']['decoded']==dict(bytes=5141658,sha256='6883d3203d8e2fd3a1b631a84a8c4034360002e2296bb87c69ec743281059204'),'whole current proof reverses byte-for-byte to original reported v3 proof identity')
    need(len(proof['cases'])==289 and len(proof['mutants'])==10,'all complete proof cases and fault witnesses')
    payloads=0;event_streams=0;event_records=0;decoded_event_bytes=0
    for sha,row in proof['inputs'].items():
        value=unpack(row);need(pin(value)['sha256']==sha,'every complete retained Owner key');payloads+=1
    for case in proof['cases']:
        for side in ('old','new','cache_predecessor'):
            if side not in case:continue
            row=case[side]['events'];value=unpack(row);need(row['schema']=='heptatorch.complete-memory-event-fixed12.v1'and row['format']=='<BQBBB'and len(value)==12*row['records'],'every complete actual ordered memory-event extent')
            event_streams+=1;event_records+=row['records'];decoded_event_bytes+=len(value)
        for side in ('input','output'):
            need(proof['inputs'][case[side]['sha256']]['raw']==case[side],'all complete case input/output references')
    stdout_json=json.loads(stdout)
    need(stdout_json==dict(status=report['status'],counts=report['counts'],mutants=report['mutants_rejected'],elapsed=report['elapsed_seconds'],proof=report['proof']),'whole actual stdout binds actual durable report')
    result=dict(schema='heptatorch.physical-cursor-model-v4.complete-actual-output-review.v1',status='PASS_COMPLETE_ACTUAL_MODEL_AND_LOSSLESS_CAPSULE',process=process,report=report,capsule_envelope=pin(envelope_raw),capsule_manifest=pin(manifest_raw),compressed_capsule=pin(compressed),decoded_tar=pin(tar),proof_version_inverse=dict(current=report['proof']['decoded'],original_v3=pin(inverse),only_changed_bytes=dict(before=previous.decode(),after=current.decode()),whole_original_v3_pin_equal=True,historical_execution_recreated=False,current_model_actually_rerun=True),complete_Owner_payloads=payloads,complete_event_streams=event_streams,complete_event_records=event_records,complete_event_bytes=decoded_event_bytes,all_current_physical_reads=READS,original_cases=289,original_mutants=10,full_SOURCE_admission=None,original32_admission=None)
    p=ROOT/'MODEL_V4_COMPLETE_ACTUAL_REVIEW.json'
    with p.open('xb')as f:f.write(enc(result));f.flush();os.fsync(f.fileno())
    print(json.dumps({k:result[k]for k in('status','original_cases','original_mutants','complete_Owner_payloads','complete_event_streams','complete_event_records','complete_event_bytes','proof_version_inverse')},sort_keys=True))
if __name__=='__main__':main()
