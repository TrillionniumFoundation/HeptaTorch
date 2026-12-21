"""Restore complete joint scientific bytes with explicit ancestor CAS references."""
import argparse,base64,hashlib,json,lzma,os,re,shutil,stat,sys,tarfile,time
from pathlib import Path,PurePosixPath
PHYSICAL=('st_dev','st_ino','st_mode','st_nlink','st_size','st_mtime_ns','st_ctime_ns','st_uid','st_gid')
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def encoded(x):return (json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def save(p,v):
    b=v if isinstance(v,bytes) else encoded(v);p.parent.mkdir(parents=True,exist_ok=True)
    with p.open('xb') as f:assert f.write(b)==len(b);f.flush();os.fsync(f.fileno())
    return pin(b)
def safe(s):
    assert isinstance(s,str) and s and '\\'not in s
    p=PurePosixPath(s);assert str(p)==s and not p.is_absolute() and all(x not in ('','.','..')for x in p.parts)
    return p
def phys(p):
    s=p.lstat();assert stat.S_ISREG(s.st_mode) and s.st_nlink==1,(str(p),'ordinary single-link file required')
    return {k:str(getattr(s,k)) for k in PHYSICAL}
def read(p):
    before=phys(p);b=p.read_bytes();assert phys(p)==before and len(b)==int(before['st_size'])
    return b,before
def row_mode(row):
    assert type(row['mode'])is int and 0<=row['mode']<=0o7777
    assert type(row['bytes'])is int and row['bytes']>=0
    assert re.fullmatch('[0-9a-f]{64}',row['sha256'])
def restore(packet,mse_root,mse_manifest,out):
    started=time.monotonic();packet=packet.resolve(strict=True);mse_root=mse_root.resolve(strict=True)
    out=out.absolute();out.mkdir(parents=True,exist_ok=False)
    traw,tph=read(packet/'transport.json');transport=json.loads(traw)
    assert transport['schema']=='heptatorch.axis-copy-mse.transport.v1'
    mraw,mph=read(mse_manifest);assert pin(mraw)==transport['mse_manifest']
    ancestor=json.loads(mraw);assert ancestor['schema']=='heptatorch.nn-mse-loss.reference-cas.v1' and len(ancestor['files'])==6125
    by_path={r['path']:r for r in ancestor['files']};assert len(by_path)==6125
    archive=out/'scientific-atoms.tar.xz';h=hashlib.sha256();size=0;part_inputs=[];seen=set()
    with archive.open('xb')as dst:
        for row in transport['parts']:
            name=str(safe(row['path']));assert name not in seen;seen.add(name)
            raw,ph=read(packet/name);assert pin(raw)=={k:row[k]for k in('bytes','sha256')}
            assert raw.endswith(b'\n')and b'\n'not in raw[:-1]
            b=base64.b64decode(raw[:-1],validate=True);assert pin(b)=={'bytes':row['decoded_bytes'],'sha256':row['decoded_sha256']}
            assert dst.write(b)==len(b);h.update(b);size+=len(b)
            part_inputs.append({'path':str(packet/name),'physical':ph,**pin(raw)})
        dst.flush();os.fsync(dst.fileno())
    assert {'bytes':size,'sha256':h.hexdigest()}==transport['archive']
    dec=lzma.LZMADecompressor();unpacked=0
    with archive.open('rb')as f:
        while b:=f.read(1<<16):
            assert not dec.eof
            x=dec.decompress(b,max_length=1<<20);unpacked+=len(x)
            while not dec.needs_input and not dec.eof:unpacked+=len(dec.decompress(b'',max_length=1<<20))
            assert not dec.unused_data
    assert dec.eof and not dec.unused_data
    atoms=out/'atoms';atoms.mkdir();members=set();manifest=None;template=None
    with tarfile.open(archive,'r:xz')as tf:
        for member in tf:
            name=str(safe(member.name));assert member.isfile() and name not in members;members.add(name)
            inp=tf.extractfile(member);assert inp is not None
            if name in ('manifest.json','product-identity-template.json'):
                b=inp.read();assert len(b)==member.size and pin(b)==transport[name]
                save(out/name,b)
                if name=='manifest.json':manifest=json.loads(b)
                else:template=json.loads(b)
            else:
                assert name.startswith('atoms/')and re.fullmatch('[0-9a-f]{64}',name[6:])
                key=name[6:];digest=hashlib.sha256();n=0
                with (atoms/key).open('xb')as dst:
                    while b:=inp.read(1<<20):assert dst.write(b)==len(b);digest.update(b);n+=len(b)
                    dst.flush();os.fsync(dst.fileno())
                assert n==member.size and digest.hexdigest()==key
    assert manifest and template and manifest['schema']=='heptatorch.axis-copy-mse.scientific-records.v1'
    assert set(p.name for p in atoms.iterdir())==set(manifest['atoms']['sha256'])
    assert len(members)==manifest['atoms']['count']+2
    assert sum(p.stat().st_size for p in atoms.iterdir())==manifest['atoms']['bytes']
    root=out/'restored';root.mkdir();paths=set();identities=[];used_ancestors={}
    for row in manifest['files']:
        name=str(safe(row['path']));row_mode(row);assert name not in paths;paths.add(name)
        recipe=row['recipe'];assert recipe['sha256']==row['sha256']
        if recipe['kind']=='atom':src=atoms/recipe['sha256']
        elif recipe['kind']=='mse-record':
            rel=str(safe(recipe['path']));ar=by_path[rel]
            assert {k:ar[k]for k in('bytes','sha256')}=={k:row[k]for k in('bytes','sha256')}
            src=mse_root/rel;assert src.resolve(strict=True)==src
            if rel not in used_ancestors:
                b,ph=read(src);assert pin(b)=={k:ar[k]for k in('bytes','sha256')}
                assert stat.S_IMODE(int(ph['st_mode']))==ar['mode']
                used_ancestors[rel]={'path':str(src),'physical':ph,**pin(b)}
        else:raise AssertionError(recipe)
        dst=root/name;dst.parent.mkdir(parents=True,exist_ok=True)
        with src.open('rb')as fi,dst.open('xb')as fo:shutil.copyfileobj(fi,fo,1<<20);fo.flush();os.fsync(fo.fileno())
        os.chmod(dst,row['mode']);b,ph=read(dst)
        assert pin(b)=={k:row[k]for k in('bytes','sha256')} and stat.S_IMODE(int(ph['st_mode']))==row['mode']
        assert src.read_bytes()==b
        identities.append({'path':name,'source':row['source'],'historical':row['physical'],'restored':ph,'complete_bytes_and_mode_equal':True})
    assert len(paths)==4845 and sum(r['bytes']for r in manifest['files'])==239249786
    assert len(manifest['excluded'])==6
    for row in manifest['excluded']:assert row['path']not in paths
    template['restore_root']=str(root);assert len(template['files'])==224
    for row in template['files']:
        expected=[r for r in manifest['files']if r['path']==row['path']];assert len(expected)==1
        expected=expected[0]
        assert all(row[k]==expected[k]for k in('source','bytes','sha256','mode'))
        assert all(row['physical'][k]==v for k,v in expected['physical'].items())
    save(out/'product-identity-manifest.json',template)
    for row in part_inputs+list(used_ancestors.values()):assert phys(Path(row['path']))==row['physical']
    assert phys(packet/'transport.json')==tph and phys(mse_manifest)==mph
    save(out/'new-identities.json',identities)
    save(out/'inputs-before-after.json',{'parts':part_inputs,'ancestor_records':list(used_ancestors.values()),'all_unchanged':True})
    result={'status':'PASS_COMPLETE_JOINT_SCIENTIFIC_RESTORE','files':len(paths),'bytes':sum(r['bytes']for r in manifest['files']),
      'private_files_or_mixed_containers_excluded':len(manifest['excluded']),'new_atoms':manifest['atoms']['count'],
      'ancestor_files_read':len(used_ancestors),'all_bytes_modes_verified':True,'new_physical_identities_recorded':True,
      'original_private_records_untouched':True,'native_Torch_compiler_executed':False,'seconds':time.monotonic()-started}
    save(out/'report.json',result);return result
def main():
    p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument('--packet',type=Path,required=True);p.add_argument('--mse-restored',type=Path,required=True);p.add_argument('--mse-manifest',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
    assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
    print(json.dumps(restore(a.packet,a.mse_restored,a.mse_manifest,a.output),sort_keys=True))
if __name__=='__main__':main()
