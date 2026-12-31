"""Read all five persistent stage capsules after an executor restart.

Original stage executions and their recorded physical identities are preserved.
This performs only current reads of the persistent capsules; it neither reruns
any stage nor claims the reset temporary output entities still exist.
"""
from pathlib import Path
import base64,hashlib,io,json,os,stat,tarfile,zlib

ROOT=Path(__file__).resolve().parent
INITIAL=Path('/workspace/heptatorch-root-capacity-souget-physical-cache-v1')
STAGES=('source','native','model','fixed','paired')
LIMITS=dict(blocks=2560,blocks_per_function=256,functions=256,image_bytes=16777216,instructions=8192,link_bytes=33554432,object_bytes=1048576,objects=64,parameters=16,results=3,source_bytes=1048576,stack_bytes=8388608,stack_path_bytes=8384512,stack_reserve_bytes=4096)
NATIVE=dict(bytes=16777216,sha256='8992ede2a71c390e582773548f406d3feaa490eaf3ec8d8b7d9842acf986d241')
CANDIDATE=dict(bytes=7597,sha256='b599222415fc1b2b427db2ebf0db6eb85bcc75a67a9d2922559171ad6ca783a1')
READS=[]
def need(v,m):
    if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def gitsha(b):return hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()
def enc(j):return(json.dumps(j,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def version(s):return {k:getattr(s,'st_'+k)for k in('dev','ino','mode','nlink','uid','gid','size','mtime_ns','ctime_ns')}
def read(p):
    path_before=p.lstat();need(stat.S_ISREG(path_before.st_mode),'ordinary complete persistent input')
    with os.fdopen(os.open(p,os.O_RDONLY|os.O_NOFOLLOW),'rb')as f:
        before=os.fstat(f.fileno());b=f.read();after=os.fstat(f.fileno())
    need(version(path_before)==version(before)==version(after)==version(p.lstat())and len(b)==before.st_size,'whole persistent input and all nine current fields stable')
    READS.append(dict(path=str(p),**pin(b),git_blob_sha=gitsha(b),version_before=version(before),version_after=version(after)))
    return b
def decode(b,expected):
    d=zlib.decompressobj(31);raw=d.decompress(b,expected['bytes']+1)
    need(len(raw)<=expected['bytes']and not d.unconsumed_tail,'exact original decoded bound')
    raw+=d.flush();need(d.eof and not d.unused_data and not d.unconsumed_tail and pin(raw)==expected,'single whole gzip CRC EOF and original decoded pin')
    return raw
def inspect(stage):
    capsule=ROOT/(stage+'-capsule')
    envelope_raw=read(capsule/'CAPSULE.envelope.json');e=json.loads(envelope_raw)
    manifest_raw=read(capsule/'CAPSULE.MANIFEST.json');m=json.loads(manifest_raw)
    need(e['schema']=='heptatorch.complete-directory-lossless-capsule-envelope.v1'and e['complete_roundtrip_equal']is True and e['complete_manifest']==pin(manifest_raw),'complete actual capsule and manifest identities')
    need(m['schema']=='heptatorch.complete-directory-lossless-capsule.v1'and m['all_nine_physical_fields_unchanged']is True and e['logical_files']==m['files_count']==len(m['files']),'original capture population and physical observations retained')
    parts=[];offset=0
    for i,row in enumerate(e['parts']):
        need(row['name']==f'parts/part-{i:03d}.json','unique canonical ordered part name')
        raw=read(capsule/row['name']);need(pin(raw)=={k:row[k]for k in('bytes','sha256')}and gitsha(raw)==row['git_blob_sha'],'entire transport part JSON')
        part=json.loads(raw);need(part['schema']=='heptatorch.complete-capsule-part.v1'and type(part['index'])is int and type(part['offset'])is int and part['index']==i and part['offset']==offset,'complete contiguous part coordinates')
        chunk=base64.b64decode(part['data_base64'],validate=True);need(pin(chunk)==part['raw'],'entire original decoded part');parts.append(chunk);offset+=len(chunk)
    compressed=b''.join(parts)
    need(pin(compressed)==e['compressed']and read(capsule/'COMPLETE.tar.gz')==compressed,'whole compressed archive equals every complete ordered part')
    archive_raw=decode(compressed,e['decoded_tar']);members={}
    with tarfile.open(fileobj=io.BytesIO(archive_raw),mode='r:')as archive:
        for item in archive:
            need(item.isfile()and not item.sparse and item.name not in members,'unique regular original archive member')
            b=archive.extractfile(item).read();need(len(b)==item.size,'complete original member extent');members[item.name]=b
    need(members.pop('MANIFEST.json')==manifest_raw and set(members)=={r['member']for r in m['files']}and len(members)==e['unique_payloads'],'complete closed member population and embedded manifest')
    logical={};original_entities=[]
    for row in m['files']:
        b=members[row['member']];name=row['logical']
        need(name not in logical and Path(name).as_posix()==name and not Path(name).is_absolute()and '..'not in Path(name).parts,'canonical unique relative original path')
        need(row['member']=='content/'+row['sha256']and pin(b)=={k:row[k]for k in('bytes','sha256')}and gitsha(b)==row['git_blob_sha'],'whole original member SHA256 and Git identity')
        need(row['version_before']==row['version_after']and set(row['version_before'])=={'dev','ino','mode','nlink','uid','gid','size','mtime_ns','ctime_ns'}and row['version_before']['size']==len(b),'all original nine-field capture observations preserved exactly')
        logical[name]=b;original_entities.append(dict(logical=name,original_path=row['original_path'],**pin(b),git_blob_sha=gitsha(b),recorded_version_before=row['version_before'],recorded_version_after=row['version_after']))
    need(sum(len(b)for b in logical.values())==m['all_original_bytes'],'all original logical bytes included')
    process_raw=read(ROOT/(stage+'.PROCESS.json'));process=json.loads(process_raw)
    for stream in ('stdout','stderr'):
        b=read(ROOT/(stage+'.'+stream));need(pin(b)==process[stream]and process[stream+'_EOF']is True,'whole actual original process stream and EOF')
    need(process['stage']==stage and process['exit_code']==0 and process['outer_timeout']is False and process['child_reaped']is True,'original bounded stage actually succeeded and was reaped')
    capture_process=json.loads(read(ROOT/(stage+'.CAPTURE_PROCESS.json')))
    for stream in ('stdout','stderr'):
        need(pin(read(ROOT/(stage+'.CAPTURE.'+stream)))==capture_process[stream],'whole original capture process stream')
    need(capture_process['exit_code']==0 and capture_process['whole_output_persistent']is True,'original complete persistent capture succeeded')
    capture_report=json.loads(read(capsule/'CAPTURE_REPORT.json'))
    need(capture_report['status']=='PASS_COMPLETE_PHYSICAL_CAPTURE_AND_ROUNDTRIP'and capture_report['compressed']==e['compressed']and capture_report['decoded_tar']==e['decoded_tar']and capture_report['logical_files']==e['logical_files']and capture_report['unique_payloads']==e['unique_payloads'],'complete original capture report agrees with actual archive')
    need('REPORT.json'in logical,'entire actual stage report retained')
    report_raw=logical['REPORT.json'];report=json.loads(report_raw)
    summary=dict(stage=stage,process=process,original_process_file=pin(process_raw),actual_report=pin(report_raw),actual_status=report.get('status'),manifest=pin(manifest_raw),envelope=pin(envelope_raw),compressed=e['compressed'],decoded_tar=e['decoded_tar'],parts=len(e['parts']),logical_files=len(logical),unique_payloads=len(members),all_original_logical_bytes=m['all_original_bytes'],recorded_original_root=m['source_root'],original_root_present_at_this_read=Path(m['source_root']).exists(),all_original_entities=original_entities,current_operation='read complete persistent capsule only; no stage or original executable rerun')
    return summary,logical,report
def main():
    candidate=read(ROOT/'CANDIDATE.hepta');need(pin(candidate)==CANDIDATE and read(INITIAL/'CANDIDATE.hepta')==candidate,'entire original candidate remains fixed')
    stages=[];reports={};native_seen=False
    for stage in STAGES:
        summary,logical,report=inspect(stage);stages.append(summary);reports[stage]=report
        if stage=='source':
            need(read(ROOT/'SOURCE_PREPARATION_REPORT.json')==logical['REPORT.json'],'whole source stage report equals durable original')
            need(report['all14_original_limits']==LIMITS and report['full_pytorch_rewrite_complete']is False and report['original3043_qualification']is None and report['fresh65_qualification']is None,'all fourteen source caps and unchanged qualification')
        elif stage=='native':
            need(read(ROOT/'NATIVE_BUILD_REPORT.json')==logical['REPORT.json'],'whole native stage report equals durable original')
            need(report['all14_original_limits']==LIMITS and {k:report['native'][k]for k in('bytes','sha256')}==NATIVE and report['full_pytorch_rewrite_complete']is False and report['original3043_qualification']is None and report['fresh65_qualification']is None and report['SOURCE_qualification']is None,'all native caps, original output identity and unchanged qualification')
            matching=[name for name,b in logical.items()if pin(b)==NATIVE];need(matching==['heptatorch','linker.stdout'],'entire fixed native executable present as original capsule member');native_seen=True
        elif stage=='model':
            review=json.loads(read(ROOT/'MODEL_V4_COMPLETE_ACTUAL_REVIEW.json'))
            need(review['status']=='PASS_COMPLETE_ACTUAL_MODEL_AND_LOSSLESS_CAPSULE'and review['report']==report and review['proof_version_inverse']['whole_original_v3_pin_equal']is True,'entire pre-restart actual model review and proof inverse retained')
            need(report['counts']['cases']==289 and report['mutants_rejected']==10 and report['original3043_qualification']is None,'original full model population and qualification')
            proof=decode(logical['COMPLETE_PROOF.json.gz'],report['proof']['decoded']);j=json.loads(proof)
            need(j['candidate'].encode()==candidate,'entire model proof binds exact candidate body')
        elif stage=='fixed':
            need(report['original_full3043_qualification']is None and report['numerical_qualification']is None,'fixed prefix remains diagnostic only')
        elif stage=='paired':
            need(report['status']=='PASS_WHOLE_FIVE_STREAMS_AND_ALL140_OWNERS_24_BOUNDARIES'and report['original3043_qualification']is None and report['same_attempt_speedup_claim']is False and report['candidate_driver_actual_raw_Owners_verified']==140 and report['total_frames']==12220,'full original paired readback remains diagnostic and unqualified')
        del logical,report
    need(native_seen and reports['paired']['candidate_actual_report']==stages[3]['actual_report'],'whole paired report binds actual fixed stage report')
    old_files=sorted(p for p in INITIAL.rglob('*')if p.is_file());need(len(old_files)==33,'all33 retained initial controls and reports')
    result=dict(schema='heptatorch.physical-cursor-candidate.all-five-persistent-capsules-review.v2',status='PASS_ALL_FIVE_WHOLE_PERSISTENT_CAPSULES',candidate=CANDIDATE,native=NATIVE,all14_original_limits=LIMITS,initial_attempt=dict(retained_control_and_report_files=33,first_temporary_capsule_originals_lost_on_prior_executor_reset=True,new_runs_do_not_replace_initial_attempt_identities=True),recovered_attempt=dict(all_five_outputs_completely_captured_before_latest_reset=True,current_operation_is_persistent_capsule_readback=True,original_temporary_entity_continuity_claimed=False,stages_rerun_by_this_reader=False,model_whole_review_completed_before_latest_reset=True),stages=stages,complete_current_persistent_reads=READS,full_pytorch_rewrite_complete=False,SOURCE_qualification=None,original3043_qualification=None,fresh65_qualification=None,original32_qualification=None)
    p=ROOT/'COMPLETE_CANDIDATE_CAPSULE_REVIEW.json'
    with p.open('xb')as f:f.write(enc(result));f.flush();os.fsync(f.fileno())
    print(json.dumps(dict(status=result['status'],stages=[{k:s[k]for k in('stage','actual_status','logical_files','unique_payloads','all_original_logical_bytes','parts','original_root_present_at_this_read')}for s in stages],candidate=CANDIDATE,native=NATIVE,all14_original_caps=True,qualification=False),sort_keys=True))
if __name__=='__main__':main()
