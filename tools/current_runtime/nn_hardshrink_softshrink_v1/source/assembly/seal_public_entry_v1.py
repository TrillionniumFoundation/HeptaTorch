"""Seal first public entry completely, retaining source bytes and identity transformations."""
import ast,base64,difflib,hashlib,io,json,lzma,os,shutil,stat,sys,tarfile,time
from pathlib import Path
P=Path('/var/tmp/HeptaTorch-shrink-f32-publication-v1');Q=P/'repository-v2/tools/current_runtime/nn_hardshrink_softshrink_v1';E=P/'public-entry-v1'
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def raw(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def save(p,b):
    if not isinstance(b,bytes):b=raw(b)
    p.parent.mkdir(parents=True,exist_ok=True)
    with p.open('xb')as f:assert f.write(b)==len(b);f.flush();os.fsync(f.fileno())
    return pin(b)
def physical(p):
    s=p.lstat();assert stat.S_ISREG(s.st_mode)and s.st_nlink==1
    return {k:str(getattr(s,k))for k in ('st_dev','st_ino','st_mode','st_nlink','st_size','st_mtime_ns','st_ctime_ns','st_uid','st_gid')}
def add(t,n,b):
    m=tarfile.TarInfo(n);m.mode=0o644;m.size=len(b);m.mtime=0;t.addfile(m,io.BytesIO(b))
def main():
    assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
    start=time.monotonic();shutil.copytree(P/'repository-v1/tools/current_runtime/nn_hardshrink_softshrink_v1',Q);r=json.loads((E/'report.json').read_bytes())
    assert r['status']=='PASS_COMPLETE_SAVED_SHRINK_F32_RECORD_RECHECK'and (r['final_numeric_cases'],r['final_numeric_sessions'],r['final_numeric_frames'],r['final_compared_fields'])==(824,824,84990,455506)
    assert r['history_passed']==[0,824]and (r['historical_saved_numeric_cases'],r['historical_saved_numeric_frames'])==(1648,115862)and r['separate_saved_export_observations']==5 and r['new_star_import_smoke_execution']is False
    assert r['new_native_execution']is False and r['new_Torch_execution']is False and r['new_compiler_linker_execution']is False
    science=json.loads((P/'scientific-final-v1/manifest.json').read_bytes());byhash={x['sha256']:x['path']for x in science['files']}
    fixed={pin((E/n).read_bytes())['sha256']:n for n in ('restore/scientific-atoms.tar.xz','restore/manifest.json')}
    rows=[];atoms={};ledger={}
    for p in sorted(E.rglob('*')):
        if p.is_dir():continue
        ph=physical(p);b=p.read_bytes();assert physical(p)==ph;sha=hashlib.sha256(b).hexdigest();n=p.relative_to(E).as_posix()
        # Raw H envelopes are held separately; entry records contain only local process receipts.
        if p.suffix in ('.json','.jsonl'):assert not any(s in b for s in (b'"ssh_target"',b'"launch_nonce"',b'"request_fingerprint"',b'"audit_recorded"'))
        if sha in byhash:recipe={'kind':'scientific','path':byhash[sha]}
        elif sha in fixed:recipe={'kind':'core-file','path':fixed[sha]}
        else:atoms[sha]=b;recipe={'kind':'atom'}
        rows.append({'path':n,'source':str(p),**pin(b),'mode':stat.S_IMODE(int(ph['st_mode'])),'physical':ph,'recipe':recipe});ledger[str(p)]=ph
    manifest={'schema':'heptatorch.shrink-f32.public-entry-records.v1','files':rows,'new_atoms':len(atoms),'entry_report':r,'private_H_SDK_excluded':True,'originals_unchanged':True}
    mb=raw(manifest);archive=P/'entry-records-v1.tar.xz'
    with tarfile.open(archive,'x:xz',preset=6)as t:
        add(t,'manifest.json',mb)
        for k,b in atoms.items():add(t,'atoms/'+k,b)
    parts=[];ah=hashlib.sha256();total=0
    with archive.open('rb')as f:
        while b:=f.read(45000):
            n='entry-records/parts/%04d.xz.b64'%len(parts);content=base64.b64encode(b)+b'\n'
            parts.append({'path':n,**save(Q/n,content),'decoded':pin(b)});ah.update(b);total+=len(b)
    transport={'schema':'heptatorch.shrink-f32.public-entry-records.transport.v1','files':len(rows),'bytes':sum(x['bytes']for x in rows),'archive':{'bytes':total,'sha256':ah.hexdigest()},'manifest':pin(mb),'parts':parts}
    save(Q/'entry-records/transport.json',transport)
    save(Q/'records/producer-entry-report.json',(E/'report.json').read_bytes())
    save(Q/'records/producer-entry-terminal.json',(P/'source/public-entry-v1-terminal-public.json').read_bytes())
    save(Q/'records/producer-entry-stdout.bin',(P/'source/public-entry-v1-stdout.bin').read_bytes())
    save(Q/'records/producer-entry-stderr.bin',b'')
    readme_before=(Q/'README.md').read_bytes();save(Q/'source/entry-v1/README.md',readme_before)
    readme_suffix=('\n## Complete first public execution records\n\nThe first successful public entry is retained as '+str(len(rows))+' logical files / '+str(transport['bytes'])+' bytes. The additional reader consumes every logical byte and validates all original POSIX mode and nine-field identity metadata. Its default pass does not expand these first-entry files and does not claim to reproduce their inodes. The scientific originals are still fully restored by the core entry. Optional --expand explicitly creates new copies and checks their resulting modes.\n').encode()
    readme_after=readme_before+readme_suffix;assert readme_after[:-len(readme_suffix)]==readme_before
    save(Q/'source/entry-v1/readme-derivation.json',{'before':pin(readme_before),'after':pin(readme_after),'suffix_utf8':readme_suffix.decode(),'complete_prefix_inverse':True})
    with (Q/'README.md').open('wb')as f:assert f.write(readme_after)==len(readme_after);f.flush();os.fsync(f.fileno())
    old=(Q/'run.py').read_text();save(Q/'source/entry-v1/run.py',old.encode())
    save(Q/'source/entry-v1/EXECUTION_INPUTS.json',(Q/'EXECUTION_INPUTS.json').read_bytes())
    before="    terminals=[]\n"
    after="    commands.append(('entry-records',[packet/'verify_entry_records.py','--packet',packet,'--core-output',out,'--output',out/'entry-records']))\n"+before
    assert old.count(before)==1;new=old.replace(before,after,1)
    b2="'scientific_files':restore['files'],'scientific_bytes':restore['bytes'],"
    a2=b2+"'published_entry_records':json.loads((out/'entry-records/report.json').read_bytes()),"
    assert new.count(b2)==1;new=new.replace(b2,a2,1);ast.parse(new)
    assert new.replace(a2,b2,1).replace(after,before,1)==old
    save(Q/'source/entry-v1/whole-file.patch',''.join(difflib.unified_diff(old.splitlines(True),new.splitlines(True),fromfile='run-v1.py',tofile='run-final.py')).encode())
    save(Q/'source/entry-v1/derivation.json',{'before':pin(old.encode()),'after':pin(new.encode()),'replacements':[{'before':before,'after':after},{'before':b2,'after':a2}],'complete_inverse':True,'existing_core_comparisons_unchanged':True})
    with (Q/'run.py').open('wb')as f:assert f.write(new.encode())==len(new.encode());f.flush();os.fsync(f.fileno())
    for name in ('verify_entry_records.py','seal_public_entry_v1.py'):save(Q/('source/assembly/'+name if name.startswith('seal_')else name),(P/'source'/name).read_bytes())
    save(Q/'source/assembly/seal-entry-derivation-v1.json',(P/'source/seal-entry-derivation-v1.json').read_bytes())
    vd=json.loads((P/'source/entry-record-reader-derivation-v1.json').read_bytes());text=vd['before']
    for pair in vd['replacements']:assert text.count(pair['before'])==1;text=text.replace(pair['before'],pair['after'],1)
    assert text==vd['after']and text.encode()==(Q/'verify_entry_records.py').read_bytes()
    for pair in reversed(vd['replacements']):assert text.count(pair['after'])==1;text=text.replace(pair['after'],pair['before'],1)
    assert text==vd['before'];ast.parse(vd['after'])
    save(Q/'source/entry-record-reader/before.py',vd['before'].encode());save(Q/'source/entry-record-reader/after.py',vd['after'].encode());save(Q/'source/entry-record-reader/replacements.json',vd['replacements'])
    save(Q/'source/entry-record-reader/report.json',{'before':pin(vd['before'].encode()),'after':pin(vd['after'].encode()),'whole_file_forward_inverse':True,'nine_identity_fields_preserved':True,'read_identity_fields_extended_from_7_to_9':False,'numerical_comparisons_changed':False})
    save(Q/'source/entry-record-reader/whole-file.patch',''.join(difflib.unified_diff(vd['before'].splitlines(True),vd['after'].splitlines(True),fromfile='before.py',tofile='after.py')).encode())
    inputs=[]
    for p in sorted(Q.rglob('*')):
        if p.is_dir()or p==Q/'EXECUTION_INPUTS.json':continue
        b=p.read_bytes();inputs.append({'path':p.relative_to(Q).as_posix(),**pin(b),'git_oid':hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()})
    with (Q/'EXECUTION_INPUTS.json').open('wb')as f:
        b=raw({'schema':'heptatorch.shrink-f32.public-execution-inputs.v1','files':inputs});assert f.write(b)==len(b);f.flush();os.fsync(f.fileno())
    assert all(physical(Path(p))==ph for p,ph in ledger.items())
    report={'status':'PASS_COMPLETE_PUBLIC_ENTRY_CAS_SEAL','files':len(rows),'bytes':transport['bytes'],'new_atoms':len(atoms),'new_atom_bytes':sum(map(len,atoms.values())),'archive':transport['archive'],'parts':len(parts),'complete_originals_unchanged':True,'packet_files':len(inputs)+1,'new_native_Torch_compiler_execution':False,'seconds':time.monotonic()-start}
    save(P/'entry-records-seal-v1/report.json',report);print(json.dumps(report,sort_keys=True))
if __name__=='__main__':main()
