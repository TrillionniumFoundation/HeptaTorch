"""Preserve every physical file and all639 complete Owners of actual common2662 F64 original48."""
import base64,hashlib,io,json,lzma,stat,subprocess,sys,tarfile,time,zlib
from pathlib import Path
OUT=Path('/data/heptatorch-26f138-f6448-v5-complete-publication-v1')
PREFIX='reports/f6448_common2662_complete_execution_v1'
REPO='TrillionniumFoundation/HeptaTorch'
def need(v,m):
    if not v:raise ValueError(m)
def identity(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def encoded(x):return (json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def save(p,b,mode=0o644):
    p.parent.mkdir(parents=True,exist_ok=True)
    with p.open('xb') as f:f.write(b)
    p.chmod(mode)
def whole(p):
    a=p.lstat();need(stat.S_ISREG(a.st_mode) and a.st_nlink==1 and not p.is_symlink(),'ordinary unique complete actual evidence')
    b=p.read_bytes();z=p.lstat()
    need(all(getattr(a,k)==getattr(z,k) for k in ('st_dev','st_ino','st_size','st_mode','st_mtime_ns','st_ctime_ns')) and len(b)==a.st_size,'complete stable original bytes')
    return b,dict(**identity(b),mode=stat.S_IMODE(a.st_mode))
def terminal(record,failed):
    s=record['status'];need(s['state']==('failed' if failed else 'succeeded') and s['exit_code']==(1 if failed else 0) and s['output_complete'] and s['output_durable'] and s['terminal_publication_confirmed'] and not s['timed_out'],'authoritative exact actual terminal')
    for channel in ('stdout','stderr'):
        v=record['streams'][channel];raw=bytes.fromhex(v['bytes_hex'])
        need(v['offset']==0 and v['eof'] and v['size']==v['next_offset']==len(raw)==s['log_bytes'][channel]['seen']==s['log_bytes'][channel]['stored'] and raw.decode()==v['text'] and s['log_synced'][channel] and not s['log_truncated'][channel] and s['log_errors'][channel] is None,'every original actual terminal stream byte')
def main():
    supplied=json.load(sys.stdin);census=supplied['census'];need(set(census)=={'f6448_v5'},'the actual independently completed f6448 v3 run')
    terminal(supplied['census_controller'],False)
    for family,record in supplied['suite_controllers'].items():terminal(record,False)
    need(set(supplied['suite_controllers'])==set(census),'the actual complete f6448 suite terminal')
    OUT.mkdir();package=OUT/'package';package.mkdir();downloaded=OUT/'downloaded';downloaded.mkdir()
    raw_files={};entries={};root_inventories={};locations={}
    for family,expected in census.items():
        root=Path(expected['root']);local={}
        for p in sorted(root.rglob('*')):
            if p.is_dir():continue
            raw,pin=whole(p);relative=p.relative_to(root).as_posix();name=family+'/'+relative
            local[relative]=pin;entries[name]=pin;raw_files[name]=raw;locations[name]=p
        need(len(local)==expected['files'] and sum(v['bytes'] for v in local.values())==expected['payload_bytes'] and identity(encoded(local))['sha256']==expected['whole_inventory_sha256'],'entire original census and every complete original byte unchanged')
        root_inventories[family]=local
    need(len(entries)==1699 and sum(v['bytes'] for v in entries.values())==363087234,'all1699 physical original files and363087234 bytes')
    frozen=supplied['essential_reports']
    for name,row in frozen.items():
        b=raw_files[name];need(identity(b)=={k:row[k] for k in ('bytes','sha256')} and json.loads(b)['status']==row['status'],'every complete original result and original status unchanged')
    suite=json.loads(raw_files['f6448_v5/execution-v1/suite-report.json'])
    native=json.loads(raw_files['f6448_v5/execution-v1/native/report.json'])
    pure=json.loads(raw_files['f6448_v5/pure-v1/report.json'])
    need(suite['status']=='PASS_COMPLETE_ORIGINAL48_NATIVE_AND_PURE_ON_UNIFIED2662' and suite['native_process']['exit_code']==suite['pure_process']['exit_code']==0,'actual native and independent replay both exit0')
    need(native['status']=='PASS' and native['native_children']==48 and native['frames']==3495 and native['failures']==[] and native['all_inputs_unchanged'] and len(native['inputs'])==87631,'complete original48 native children and all87631 bound inputs')
    need(pure['status']=='PASS_PHYSICAL_F64_48' and pure['cases']==48 and pure['frames']==3495 and pure['checks']==18899 and pure['owner_blobs']==639 and pure['native_child_EOFs']==96 and pure['all_physical_inputs_unchanged'],'all original physical pure replay predicates')
    need(suite['original_numeric_groups']==33 and suite['original_boundary_cases']==12 and suite['original_entry_requests']==87 and suite['original_OOM_controls']==2 and suite['numerical_successors']==25 and suite['view_successors']==2 and suite['alias_successors']==2 and suite['actual_refusals']==57 and suite['native_only_factory_controls']==1,'the entire original ordered48-case scope and all87 original entry requests')
    need(pure['original_input_values']==1798174 and pure['exact_non_nan']==1793296 and pure['nan_classification']==4878 and pure['complete_snapshot_predicate_calls']==7901,'all original numerical values and complete snapshot predicate calls')
    need(native['original_strict55_failed_groups']==pure['original_strict55_failed_groups']==4 and native['original_strict55_mismatches']==pure['original_strict55_mismatches']==4008 and not native['original_strict55_modified'] and not suite['AD_factory_Torch_compatibility_claimed'] and not suite['historical_missing_reference_argv_reconstructed'] and not suite['prior_image_PASS_transferred'],'strict55 original failures and finite native-only AD scope remain explicit')
    for report in (suite,native,pure):
        need(report['source_sha256']=='7297311e3b25100760c316b68fc5a7d5d0247bb0157f2239eac9ab0885165853' and report['native_sha256']=='631187656ed6e9cc1e592199cb1d3bfbb1020912a57a74de3919b4b92809d5de','one actual common2662 source and ELF')
    owners={};owner_bytes=0
    for name,packed in sorted(raw_files.items()):
        if '/complete-owner/' not in name or not name.endswith('.bin.gz'):continue
        decoder=zlib.decompressobj(31);raw=decoder.decompress(packed)+decoder.flush();row=identity(raw)
        need(decoder.eof and not decoder.unused_data and not decoder.unconsumed_tail and Path(name).name==row['sha256']+'.bin.gz','every entire original Owner gzip CRC exact EOF and content address')
        owners[name]=row;owner_bytes+=len(raw)
    need(len(owners)==639,'all639 original complete Owner archives in the physical original census')
    outcomes={'f6448_v5':dict(suite_status=suite['status'],suite_report=dict(relative_path='f6448_v5/execution-v1/suite-report.json',**identity(raw_files['f6448_v5/execution-v1/suite-report.json'])),actual_controller=supplied['suite_controllers']['f6448_v5']['status'],cases=48,native_children=48,frames=3495,checks=18899,complete_original_bound_inputs=87631,complete_Owner_archives=639,complete_Owner_logical_bytes=owner_bytes,original_numeric_values=1798174,qualification_scope='original48 only; strict55 four failed groups and4008 mismatches unchanged; native-only AD factory is not Torch equivalence',new_Torch_execution_by_archive=False)}
    archive_path=OUT/'complete.tar.xz'
    with lzma.LZMAFile(archive_path,'wb',preset=1) as compressed:
        with tarfile.open(fileobj=compressed,mode='w|',format=tarfile.PAX_FORMAT) as archive:
            for name,raw in sorted(raw_files.items()):
                item=tarfile.TarInfo(name);item.size=len(raw);item.mode=entries[name]['mode'];item.mtime=0;item.uid=item.gid=0;item.uname=item.gname='';archive.addfile(item,io.BytesIO(raw))
    archive_raw=archive_path.read_bytes();parts=[]
    for index,off in enumerate(range(0,len(archive_raw),7340032)):
        name='complete.tar.xz.part-%03d.bin'%index;piece=archive_raw[off:off+7340032];save(package/name,piece);parts.append(dict(name=name,**identity(piece)))
    manifest=dict(schema='heptatorch.common2662.complete-f6448-native-and-pure-archive.v1',complete_Owner_archive_files=owners,complete_Owner_logical_bytes=owner_bytes,complete_files=len(entries),complete_bytes=sum(v['bytes'] for v in entries.values()),files=entries,archive=identity(archive_raw),parts=parts,outcomes=outcomes,essential_original_reports=frozen,original_roots={k:v['root'] for k,v in census.items()},external_build_and_private_installations_embedded=False,all_original_terminals_preserved=True,numerical_requalification_claimed=False,full_project_status='HOLD')
    raw=encoded(manifest);save(package/'manifest.json',raw)
    template=supplied['restore_template'];save(package/'restore.py',template.replace('__MANIFEST_SHA__',identity(raw)['sha256']).encode())
    original=supplied['original_restore_template'].encode();inverse=supplied['restore_source_inverse'];need(identity(original)==inverse['original'] and identity(template.encode())==inverse['derived_template'],'both complete original and derived restore sources')
    text=original.decode()
    for edit in inverse['edits']:need(text.count(edit['before'])==edit['count'] and edit['after'] not in text,'counted full restore source transition');text=text.replace(edit['before'],edit['after'])
    need(text==template,'entire derived physical restore source')
    for edit in reversed(inverse['edits']):need(text.count(edit['after'])==edit['count'],'complete reverse restore source transition');text=text.replace(edit['after'],edit['before'])
    need(text.encode()==original,'every original restore source byte recovered')
    save(package/'original-restore.py.template',original);save(package/'restore-source-inverse.json',encoded(inverse));save(package/'produce.py',Path(__file__).read_bytes())
    original_producer=supplied['original_producer'].encode();producer_inverse=supplied['producer_source_inverse']
    need(identity(original_producer)==producer_inverse['original'] and identity(Path(__file__).read_bytes())==producer_inverse['derived_template'],'complete original and current archive controller identities')
    producer_text=original_producer.decode()
    for edit in producer_inverse['edits']:
        need(producer_text.count(edit['before'])==edit['count'] and edit['after'] not in producer_text,'whole counted archive controller transition')
        producer_text=producer_text.replace(edit['before'],edit['after'])
    need(producer_text.encode()==Path(__file__).read_bytes(),'whole actual archive controller forward equality')
    for edit in reversed(producer_inverse['edits']):
        need(producer_text.count(edit['after'])==edit['count'],'whole archive controller reverse count')
        producer_text=producer_text.replace(edit['after'],edit['before'])
    need(producer_text.encode()==original_producer,'every original archive controller byte restored')
    save(package/'original-produce-public192.py',original_producer)
    save(package/'produce-source-inverse.json',encoded(producer_inverse))
    save(package/'actual-suite-terminals.json',encoded(supplied['suite_controllers']));save(package/'full-original-census-and-controller.json',encoded(dict(census=census,controller=supplied['census_controller'])))
    save(package/'README.md',supplied['readme'].encode())
    failures=[]
    def api(args,raw=None):
        for attempt in range(4):
            r=subprocess.run(['gh','api',*args],input=raw,capture_output=True,timeout=240)
            if r.returncode==0:return json.loads(r.stdout)
            failures.append(dict(args=args,attempt=attempt,exit_code=r.returncode,stdout_base64=base64.b64encode(r.stdout).decode(),stderr_base64=base64.b64encode(r.stderr).decode()));(OUT/'Git-failures.json').write_bytes(encoded(failures))
            need(attempt<3 and any(str(n).encode() in r.stderr for n in (429,500,502,503,504)),'complete failed Git request retained');time.sleep((1,3,9)[attempt])
    def publish(p):
        raw,pin=whole(p);blob=hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()
        made=api(['--method','POST','repos/'+REPO+'/git/blobs','--input','-'],encoded(dict(encoding='base64',content=base64.b64encode(raw).decode())))
        need(made['sha']==blob,'entire created immutable Git blob');got=api(['repos/'+REPO+'/git/blobs/'+blob]);need(got['sha']==blob and got['size']==len(raw) and got['encoding']=='base64','entire Git blob extent')
        body=base64.b64decode(got['content']);need(body==raw,'every immutable Git byte');save(downloaded/p.name,body,pin['mode']);need(whole(downloaded/p.name)[1]==pin,'every full Git-returned package file and mode')
        print(json.dumps(dict(event='COMPLETE_IMMUTABLE_GIT_GET',file=p.name,bytes=len(raw))),flush=True)
        return dict(path=PREFIX+'/'+p.name,desktop_path=str(p),blob_sha=blob,git_sha=blob,**pin,encoding='base64' if '.part-' in p.name else 'utf-8',complete_git_readback_equal=True)
    rows=[publish(p) for p in sorted(package.iterdir())]
    command=[sys.executable,'-I','-S','-B',str(downloaded/'restore.py'),'--package',str(downloaded),'--output',str(OUT/'restored')]
    child=subprocess.run(command,capture_output=True,timeout=1800);save(package/'restore.stdout',child.stdout);save(package/'restore.stderr',child.stderr)
    need(child.returncode==0 and child.stderr==b'','complete independent Git-returned archive restore process')
    proof=json.loads((OUT/'restored/restore-observed.json').read_bytes());need(proof['complete_files']==1699 and proof['complete_bytes']==363087234 and proof['preserved_actual_outcomes']==outcomes and proof['complete_Owner_archives']==639 and proof['complete_Owner_logical_bytes']==owner_bytes and proof['all_Owner_gzip_CRC_SHA_and_exact_EOF_verified'],'whole1699 original bytes and all639 logical Owners restored with exact actual outcomes')
    for family,local in root_inventories.items():
        root=Path(census[family]['root']);need({p.relative_to(root).as_posix() for p in root.rglob('*') if p.is_file()}==set(local),'entire original census unchanged after Git restore')
    for name,pin in entries.items():need(whole(locations[name])==(raw_files[name],pin) and whole(OUT/'restored'/name)==(raw_files[name],pin),'every original and restored complete byte and original mode')
    save(package/'restore-observed.json',encoded(proof));verification=dict(status='PASS_ALL1699_F6448_ACTUAL_SUITE_FILES_AND639_OWNERS_COMPLETE_GIT_GET_AND_RESTORE',complete_files=1699,complete_bytes=363087234,complete_Owner_archives=639,complete_Owner_logical_bytes=owner_bytes,archive=manifest['archive'],manifest=identity((package/'manifest.json').read_bytes()),restore_argv=command,restore_exit=child.returncode,restore_stdout=identity(child.stdout),restore_stderr=identity(child.stderr),original_censuses_and_every_byte_unchanged=True,preserved_actual_outcomes=outcomes,prior_actual_failures_reclassified=False,numerical_qualification_executed=False,native_executed=False,Torch_executed=False,git_ref_modified=False,full_project_status='HOLD')
    save(package/'verification.json',encoded(verification))
    for name in ('restore.stdout','restore.stderr','restore-observed.json','verification.json'):rows.append(publish(package/name))
    result=dict(schema='heptatorch.common2662.complete-f6448-native-and-pure-publication-map.v1',status=verification['status'],files=rows,verification=verification,complete_Git_request_failures=failures,git_ref_modified=False,all35_qualified=False,full_project_status='HOLD')
    p=OUT/'publication-map.json';save(p,encoded(result));row=publish(p);print(json.dumps(dict(status=result['status'],files=len(rows),map=row)),flush=True)
if __name__=='__main__':main()
