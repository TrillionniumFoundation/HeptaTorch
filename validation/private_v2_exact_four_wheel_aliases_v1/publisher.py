"""Publish complete exact-alias source and replay evidence without changing any Git ref."""
import base64,hashlib,json,shutil,stat,subprocess,sys
from pathlib import Path
ROOT=Path('/data/heptatorch-26f138-private-v2-wheel-alias4-v1')
OUT=Path('/data/heptatorch-26f138-private-v2-wheel-alias4-publication-v1')
PREFIX='validation/private_v2_exact_four_wheel_aliases_v1'
REPO='TrillionniumFoundation/HeptaTorch'
def need(c,m):
    if not c:raise AssertionError(m)
def ident(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def encoded(v):return (json.dumps(v,sort_keys=True,indent=2)+'\n').encode()
def stable(p):
    before=p.lstat();need(stat.S_ISREG(before.st_mode) and before.st_nlink==1 and not p.is_symlink(),'ordinary unique complete evidence')
    raw=p.read_bytes();after=p.lstat();fields=lambda s:(s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns)
    need(fields(before)==fields(after) and len(raw)==before.st_size,'whole stable bytes');return raw,stat.S_IMODE(before.st_mode)
def save(p,raw,mode=0o644):
    with p.open('xb') as stream:stream.write(raw)
    p.chmod(mode)
def publish(p):
    raw,mode=stable(p);blob=hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest();gh=shutil.which('gh');need(gh and len(raw)<95_000_000,'authenticated existing Git CLI and full blob extent')
    r=subprocess.run([gh,'api','--method','POST','repos/'+REPO+'/git/blobs','--input','-'],input=encoded(dict(content=base64.b64encode(raw).decode(),encoding='base64')),capture_output=True,timeout=240)
    need(r.returncode==0 and json.loads(r.stdout)['sha']==blob,'entire created immutable Git blob')
    r=subprocess.run([gh,'api','repos/'+REPO+'/git/blobs/'+blob],capture_output=True,timeout=240);need(r.returncode==0,'full Git GET')
    got=json.loads(r.stdout);need(got['encoding']=='base64' and got['size']==len(raw),'complete GET extent')
    body=base64.b64decode(got['content']);need(body==raw and ident(body)==ident(raw),'every complete Git byte recovered')
    target=OUT/'git-restored'/p.name;save(target,body,mode);need(stable(target)==(raw,mode),'all restored bytes and modes equal')
    row=dict(path=PREFIX+'/'+p.name,blob_sha=blob,git_sha=blob,**ident(raw),mode=mode,desktop_path=str(p),encoding='utf-8',complete_git_readback_equal=True,complete_filesystem_restore_equal=True)
    print(json.dumps(dict(event='COMPLETE_BLOB_FULL_GET_RESTORE',path=row['path'],blob_sha=blob,bytes=len(raw))),flush=True);return row
def main():
    supplied=json.loads(sys.stdin.buffer.read());terminal=supplied['terminal'];status,streams=terminal['status'],terminal['streams']
    need(status['job_id']=='1a280dadbfc-10ced-22882' and status['state']=='succeeded' and status['exit_code']==0 and status['output_complete'] and status['output_durable'] and status['terminal_publication_confirmed'],'authoritative full replay terminal')
    for name in ('stdout','stderr'):
        r=streams[name];raw=bytes.fromhex(r['bytes_hex']);need(r['offset']==0 and r['eof'] and r['next_offset']==r['size']==len(raw)==status['log_bytes'][name]['seen']==status['log_bytes'][name]['stored'],'entire lossless tool stream')
        need(status['log_synced'][name] and not status['log_truncated'][name] and status['log_errors'][name] is None,'complete durable untruncated stream')
    OUT.mkdir();files=OUT/'files';files.mkdir();(OUT/'git-restored').mkdir();originals={}
    for name in ('wheel_alias4.py','original_reference_environment.py','derived_reference_environment.py','source-inverse.json','build.py'):
        raw,mode=stable(ROOT/name);save(files/name,raw,mode);originals[name]=dict(original=str(ROOT/name),**ident(raw),mode=mode)
    raw,mode=stable(ROOT/'verification-v1/report.json');need(ident(raw)==dict(bytes=6999744,sha256='1e5858ef66a95fc1c86fa57c41ade00ced9110f4daa145b74dcd94f8c199b285'),'fixed entire actual replay report')
    report=json.loads(raw);need(report['status']=='PASS_COMPLETE_ALIAS4_PRIVATE_REPLAY' and len(report['all_installed_files'])==17482 and not report['processes_attempted'],'whole installation and no process attempts')
    need(report['historical_private_verification']['all_single_link'] is True and report['current_private_verification']['all_single_link'] is False,'historical and current physical link facts remain distinct')
    save(files/'report.json',raw,mode);originals['report.json']=dict(original=str(ROOT/'verification-v1/report.json'),**ident(raw),mode=mode)
    save(files/'observed-controller-terminal.json',encoded(terminal));save(files/'verification-controller.py',supplied['controller'].encode());save(files/'publisher.py',Path(__file__).read_bytes())
    save(files/'README.md',b'''# Exact four preserved private-v2 wheel aliases\n\nThis is a scoped current physical-custody repair, not a numerical or all-PyTorch qualification. The complete original 7,644-byte reference custodian is retained with an exact two-edit forward and inverse derivation. The 12,567 original immutable wheel member byte/mode predicates, all 17,482 installed file rules, independent copied-source identities and original anchor predicates remain. Only the wheel at the exact original35/private-v2 prefix may have four links. All four fixed names have the same recorded physical entity, size, mode, link count and complete SHA256, checked before and after verification. Every other private file must still have one link.\n\nThe actual historical before/after records are unchanged and report all_single_link=true. The current result explicitly reports all_single_link=false and includes the exact four-name proof; the historical comparison permits only that fact and three explicit new metadata fields to differ. Historical process argv, PID and streams are not rewritten. The independent current replay also rehashes all 17,482 complete installed files while blocking process/fork/forkpty and Torch import.\n\nActual durable job 1a280dadbfc-10ced-22882 succeeded with exit 0, complete 191-byte stdout, empty stderr and both EOFs. All complete source, inverse, current 6,999,744-byte replay report, controller and observed terminal bytes are independently fetched from immutable Git blobs and restored with their modes. External installed dependencies remain bound by the complete report rather than copied into this source/evidence package. No Git reference is moved by this publisher. Full PyTorch qualification remains HOLD.\n''')
    rows=[publish(p) for p in sorted(files.iterdir())]
    for name,pin in originals.items():
        raw,mode=stable(Path(pin['original']));need(ident(raw)=={k:pin[k] for k in ('bytes','sha256')} and mode==pin['mode'] and stable(OUT/'git-restored'/name)==(raw,mode),'all actual original and restored bytes remain equal')
    proof=dict(status='PASS_ALL_COMPLETE_ALIAS4_SOURCE_AND_REPLAY_FILES_GOT_AND_RESTORED',files=len(rows),originals=originals,all_original_and_restored_bytes_and_modes_equal=True,git_ref_modified=False,numerical_qualification_claimed=False,full_project_status='HOLD')
    save(files/'git-complete-originals-proof.json',encoded(proof));rows.append(publish(files/'git-complete-originals-proof.json'))
    result=dict(schema='heptatorch.private-v2.exact-four-wheel-aliases.full-publication-map.v1',status=proof['status'],files=rows,whole_private_installation_files=17482,whole_immutable_wheel_members=12567,all_git_bytes_and_modes_restored=True,git_ref_modified=False,numerical_qualification_claimed=False,full_project_status='HOLD')
    save(OUT/'publication-map.json',encoded(result));row=publish(OUT/'publication-map.json');print(json.dumps(dict(status=result['status'],map_git_blob=row['blob_sha'],map_sha256=row['sha256'],map_bytes=row['bytes'],files=len(rows),publication_map=str(OUT/'publication-map.json'))),flush=True)
if __name__=='__main__':main()
