"""Seal first public entry completely, retaining source bytes and identity transformations."""
import ast,base64,difflib,hashlib,io,json,lzma,os,shutil,stat,sys,tarfile,time
from pathlib import Path
P=Path('/var/tmp/HeptaTorch-weighted-publication-v1');Q=P/'repository-v2/tools/current_runtime/nn_weighted_mse_loss_v1';E=P/'public-entry-v1'
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def raw(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def save(p,b):
    if not isinstance(b,bytes):b=raw(b)
    p.parent.mkdir(parents=True,exist_ok=True)
    with p.open('xb')as f:assert f.write(b)==len(b);f.flush();os.fsync(f.fileno())
    return pin(b)
def physical(p):
    s=p.lstat();assert stat.S_ISREG(s.st_mode)and s.st_nlink==1
    return {k:str(getattr(s,k))for k in ('st_dev','st_ino','st_mode','st_nlink','st_size','st_mtime_ns','st_ctime_ns')}
def add(t,n,b):
    m=tarfile.TarInfo(n);m.mode=0o644;m.size=len(b);m.mtime=0;t.addfile(m,io.BytesIO(b))
def main():
    assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
    start=time.monotonic();shutil.copytree(P/'repository-v1/tools/current_runtime/nn_weighted_mse_loss_v1',Q);r=json.loads((E/'report.json').read_bytes())
    assert r['status']=='PASS_COMPLETE_PUBLIC_WEIGHTED_F32_UNWEIGHTED_F64_MSE'and (r['final_qualified_cases'],r['final_qualified_sessions'],r['final_qualified_frames'])==(746,747,86056)
    science=json.loads((P/'scientific-extended-v3/manifest.json').read_bytes());byhash={x['sha256']:x['path']for x in science['files']}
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
    manifest={'schema':'heptatorch.weighted-mse.public-entry-records.v1','files':rows,'new_atoms':len(atoms),'entry_report':r,'private_H_SDK_excluded':True,'originals_unchanged':True}
    mb=raw(manifest);archive=P/'entry-records-v1.tar.xz'
    with tarfile.open(archive,'x:xz',preset=6)as t:
        add(t,'manifest.json',mb)
        for k,b in atoms.items():add(t,'atoms/'+k,b)
    parts=[];ah=hashlib.sha256();total=0
    with archive.open('rb')as f:
        while b:=f.read(45000):
            n='entry-records/parts/%04d.xz.b64'%len(parts);content=base64.b64encode(b)+b'\n'
            parts.append({'path':n,**save(Q/n,content),'decoded':pin(b)});ah.update(b);total+=len(b)
    transport={'schema':'heptatorch.weighted-mse.public-entry-records.transport.v1','files':len(rows),'bytes':sum(x['bytes']for x in rows),'archive':{'bytes':total,'sha256':ah.hexdigest()},'manifest':pin(mb),'parts':parts}
    save(Q/'entry-records/transport.json',transport)
    save(Q/'records/producer-entry-report.json',(E/'report.json').read_bytes())
    save(Q/'records/producer-entry-terminal.json',(P/'source/public-entry-v1-terminal-public.json').read_bytes())
    save(Q/'records/producer-entry-stdout.bin',(P/'source/public-entry-v1-stdout.bin').read_bytes())
    save(Q/'records/producer-entry-stderr.bin',b'')
    old=(Q/'run.py').read_text();save(Q/'source/entry-v1/run.py',old.encode())
    save(Q/'source/entry-v1/EXECUTION_INPUTS.json',(Q/'EXECUTION_INPUTS.json').read_bytes())
    before="      ('regressions',[packet/'replay_current_regressions_v1.py','--restored',restored,'--manifest',out/'restore/manifest.json','--output',out/'regressions'])]"
    after=before[:-1]+",\n      ('entry-records',[packet/'verify_entry_records.py','--packet',packet,'--core-output',out,'--output',out/'entry-records'])]"
    assert old.count(before)==1;new=old.replace(before,after,1)
    b2="'scientific_files':restore['files'],'scientific_bytes':restore['bytes'],"
    a2=b2+"'published_entry_records':json.loads((out/'entry-records/report.json').read_bytes()),"
    assert new.count(b2)==1;new=new.replace(b2,a2,1);ast.parse(new)
    assert new.replace(a2,b2,1).replace(after,before,1)==old
    save(Q/'source/entry-v1/whole-file.patch',''.join(difflib.unified_diff(old.splitlines(True),new.splitlines(True),fromfile='run-v1.py',tofile='run-final.py')).encode())
    save(Q/'source/entry-v1/derivation.json',{'before':pin(old.encode()),'after':pin(new.encode()),'replacements':[{'before':before,'after':after},{'before':b2,'after':a2}],'complete_inverse':True,'existing_core_comparisons_unchanged':True})
    with (Q/'run.py').open('wb')as f:assert f.write(new.encode())==len(new.encode());f.flush();os.fsync(f.fileno())
    for name in ('verify_entry_records.py','seal_public_entry_v1.py'):save(Q/('source/assembly/'+name if name.startswith('seal_')else name),(P/'source'/name).read_bytes())
    inputs=[]
    for p in sorted(Q.rglob('*')):
        if p.is_dir()or p==Q/'EXECUTION_INPUTS.json':continue
        b=p.read_bytes();inputs.append({'path':p.relative_to(Q).as_posix(),**pin(b),'git_oid':hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()})
    with (Q/'EXECUTION_INPUTS.json').open('wb')as f:
        b=raw({'schema':'heptatorch.weighted-mse.public-execution-inputs.v1','files':inputs});assert f.write(b)==len(b);f.flush();os.fsync(f.fileno())
    assert all(physical(Path(p))==ph for p,ph in ledger.items())
    report={'status':'PASS_COMPLETE_PUBLIC_ENTRY_CAS_SEAL','files':len(rows),'bytes':transport['bytes'],'new_atoms':len(atoms),'new_atom_bytes':sum(map(len,atoms.values())),'archive':transport['archive'],'parts':len(parts),'complete_originals_unchanged':True,'packet_files':len(inputs)+1,'new_native_Torch_compiler_execution':False,'seconds':time.monotonic()-start}
    save(P/'entry-records-seal-v1/report.json',report);print(json.dumps(report,sort_keys=True))
if __name__=='__main__':main()
