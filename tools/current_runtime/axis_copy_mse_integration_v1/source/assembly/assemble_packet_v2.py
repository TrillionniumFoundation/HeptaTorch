"""Assemble the immutable public scientific packet; never run scientific producers."""
import base64,hashlib,io,json,lzma,os,re,stat,sys,tarfile,time
from pathlib import Path,PurePosixPath
P=Path('/var/tmp/HeptaTorch-joint-publication-v1')
S=P/'scientific-v1';Q=P/'repository-v2/tools/current_runtime/axis_copy_mse_integration_v1'
FIELDS=('st_dev','st_ino','st_mode','st_nlink','st_size','st_mtime_ns','st_ctime_ns')
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def raw(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def save(p,b):
    if not isinstance(b,bytes):b=raw(b)
    p.parent.mkdir(parents=True,exist_ok=True)
    with p.open('xb')as f:assert f.write(b)==len(b);f.flush();os.fsync(f.fileno())
    return pin(b)
def physical(p):
    s=p.lstat();assert stat.S_ISREG(s.st_mode)and s.st_nlink==1
    return {k:str(getattr(s,k))for k in FIELDS},s
def safe(s):
    p=PurePosixPath(s);assert str(p)==s and s and not p.is_absolute()and all(x not in ('','.','..')for x in p.parts)and '\\'not in s
    return str(p)
def add(tf,name,b,mode=0o644):
    t=tarfile.TarInfo(safe(name));t.size=len(b);t.mode=mode;t.mtime=0;t.uid=t.gid=0;t.uname=t.gname='';tf.addfile(t,io.BytesIO(b))
def main():
    assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
    start=time.monotonic();bundle=P/'inputs/entry-source-v1.tar.xz';expected=json.loads((P/'inputs/entry-source-v1.json').read_bytes())
    b=bundle.read_bytes();assert pin(b)==expected['archive'];Q.mkdir(parents=True,exist_ok=False)
    dec=lzma.LZMADecompressor();dec.decompress(b);assert dec.eof and not dec.unused_data
    members={}
    with tarfile.open(fileobj=io.BytesIO(b),mode='r:xz')as tf:
        for t in tf:
            name=safe(t.name);assert t.isfile()and name not in members
            data=tf.extractfile(t).read();assert len(data)==t.size and pin(data)==expected['files'][name]
            save(Q/name,data);os.chmod(Q/name,t.mode);members[name]=pin(data)
    assert members==expected['files']
    extras=json.loads((P/'inputs/assembly-v2-extras.json').read_bytes())
    for name,text in extras.items():save(Q/str(safe(name)),text.encode())
    save(Q/'source/assembly/assemble_packet_v2.py',Path(__file__).read_bytes())
    mraw=(S/'manifest.json').read_bytes();assert pin(mraw)=={'bytes':4234555,'sha256':'d9e0771966963b960133086c9abf645407b346df0b853da3a5aacdf4f0a8dab9'}
    manifest=json.loads(mraw);assert len(manifest['files'])==4845
    by_source={r['source']:r for r in manifest['files']};assert len(by_source)==len(manifest['files'])
    oldraw=(Q/'source/products/generated-v1/historical-inputs.json').read_bytes()
    assert pin(oldraw)=={'bytes':88643,'sha256':'295036d11969d6c7ac4705ad345d49229b530303f91da9c60f73647ac119e804'}
    old=json.loads(oldraw);assert len(old)==224;rows=[]
    for row in old:
        r=by_source[row['path']];path=Path(row['path']);ph,st=physical(path)
        assert ph==r['physical']==dict(zip(FIELDS,map(str,row['physical'])))
        data=path.read_bytes();assert physical(path)[0]==ph
        assert pin(data)=={k:r[k]for k in('bytes','sha256')}=={k:row[k]for k in('bytes','sha256')}
        assert stat.S_IMODE(st.st_mode)==r['mode']==row['mode']
        rows.append({'source':row['path'],'path':r['path'],'bytes':r['bytes'],'sha256':r['sha256'],'mode':r['mode'],
          'physical':dict(ph,st_uid=str(st.st_uid),st_gid=str(st.st_gid))})
    template={'restore_root':'TO_BE_FILLED_BY_PUBLIC_RESTORER','files':rows}
    tb=raw(template);save(S/'product-identity-template-v1.json',tb)
    save(Q/'EXCLUDED_PRIVATE.json',{'schema':'heptatorch.joint.private-exclusions.v1','original_files_untouched':True,
      'files':manifest['excluded'],'tool_private_sidecars_never_opened':manifest['tool_private_sidecars']})
    for name in ('selection-report.json','scientific-export-derivation.json'):
        save(Q/'source/scientific-selection'/name,(S/name).read_bytes())
    archive=P/'scientific-v1/public-scientific-atoms-v1.tar.xz';seen=set();atom_bytes=0
    with archive.open('xb')as stream:
        with lzma.LZMAFile(stream,'wb',filters=[{'id':lzma.FILTER_LZMA2,'preset':6,'dict_size':64<<20}])as compressed:
            with tarfile.open(fileobj=compressed,mode='w|',format=tarfile.PAX_FORMAT)as tf:
                add(tf,'manifest.json',mraw);add(tf,'product-identity-template.json',tb)
                for r in manifest['files']:
                    if r['recipe']['kind']!='atom'or r['sha256']in seen:continue
                    k=r['sha256'];data=(S/'atoms'/k).read_bytes();assert pin(data)=={n:r[n]for n in('bytes','sha256')}
                    add(tf,'atoms/'+k,data);seen.add(k);atom_bytes+=len(data)
        stream.flush();os.fsync(stream.fileno())
    assert seen==set(manifest['atoms']['sha256'])and len(seen)==2171 and atom_bytes==122021059
    ah=hashlib.sha256();size=0;parts=[]
    with archive.open('rb')as f:
        while data:=f.read(45000):
            name='parts/%04d.xz.b64'%len(parts);content=base64.b64encode(data)+b'\n';p=save(Q/name,content)
            parts.append({'path':name,**p,'decoded_bytes':len(data),'decoded_sha256':hashlib.sha256(data).hexdigest()});ah.update(data);size+=len(data)
    transport={'schema':'heptatorch.axis-copy-mse.transport.v1','archive':{'bytes':size,'sha256':ah.hexdigest()},
      'manifest.json':pin(mraw),'product-identity-template.json':pin(tb),'parts':parts,
      'mse_manifest':{'bytes':4683986,'sha256':'fced2a23a7cc90059263f54741288dc81e1f6f2d592057a68ef7165dcd5bc153'}}
    save(Q/'transport.json',transport)
    freeze=[]
    for p in sorted(Q.rglob('*')):
        if p.is_dir():continue
        ph,st=physical(p);b=p.read_bytes();assert physical(p)[0]==ph
        freeze.append({'path':p.relative_to(Q).as_posix(),**pin(b),'git_oid':hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()})
    save(Q/'EXECUTION_INPUTS.json',{'schema':'heptatorch.joint.public-execution-inputs.v1','files':freeze})
    report={'status':'PASS_PUBLIC_SCIENTIFIC_PACKET_ASSEMBLED','packet':str(Q),'source_files':len(members),'parts':len(parts),
      'archive':transport['archive'],'scientific_files':4845,'scientific_bytes':239249786,'new_atoms':2171,
      'product_template_files':224,'historical_seven_fields_exact':True,'uid_gid_newly_recorded_same_unchanged_input':True,
      'frozen_execution_inputs':len(freeze),'native_Torch_compiler_executed':False,'seconds':time.monotonic()-start}
    save(P/'assembly-v2/report.json',report);print(json.dumps(report,sort_keys=True))
if __name__=='__main__':main()
