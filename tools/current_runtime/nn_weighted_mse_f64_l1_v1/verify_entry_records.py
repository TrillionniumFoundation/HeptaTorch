"""Read every byte of the saved first public entry through exact scientific CAS refs."""
import argparse,base64,hashlib,io,json,lzma,os,re,stat,sys,tarfile
from pathlib import Path,PurePosixPath
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def safe(s):
    p=PurePosixPath(s);assert s and str(p)==s and not p.is_absolute()and '..'not in p.parts and '\\'not in s
    return s
def save(p,v):
    b=v if isinstance(v,bytes)else(json.dumps(v,sort_keys=True,indent=2)+'\n').encode();p.parent.mkdir(parents=True,exist_ok=True)
    with p.open('xb')as f:assert f.write(b)==len(b);f.flush();os.fsync(f.fileno())
def read(p):
    s=p.lstat();assert stat.S_ISREG(s.st_mode)and s.st_nlink==1
    ph=(s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns,s.st_uid,s.st_gid)
    b=p.read_bytes();t=p.lstat();assert ph==(t.st_dev,t.st_ino,t.st_mode,t.st_nlink,t.st_size,t.st_mtime_ns,t.st_ctime_ns,t.st_uid,t.st_gid)
    return b
def main():
    ap=argparse.ArgumentParser(allow_abbrev=False);ap.add_argument('--packet',type=Path,required=True);ap.add_argument('--core-output',type=Path,required=True);ap.add_argument('--output',type=Path,required=True);ap.add_argument('--expand',action='store_true');a=ap.parse_args()
    assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
    out=a.output.absolute();out.mkdir(parents=True,exist_ok=False);packet=a.packet.resolve(strict=True);core=a.core_output.resolve(strict=True)
    tr=json.loads(read(packet/'entry-records/transport.json'));assert tr['schema']=='heptatorch.weighted-f64-l1.public-entry-records.transport.v1'
    chunks=[];seen=set()
    for row in tr['parts']:
        name=safe(row['path']);assert name not in seen;seen.add(name);b=read(packet/name)
        assert pin(b)=={k:row[k]for k in('bytes','sha256')}and b.endswith(b'\n')and b'\n'not in b[:-1]
        c=base64.b64decode(b[:-1],validate=True);assert pin(c)==row['decoded'];chunks.append(c)
    archive=b''.join(chunks);assert pin(archive)==tr['archive'];dec=lzma.LZMADecompressor();dec.decompress(archive);assert dec.eof and not dec.unused_data
    atoms={};manifest=None;seen=set()
    with tarfile.open(fileobj=io.BytesIO(archive),mode='r:xz')as t:
        for m in t:
            name=safe(m.name);assert m.isfile()and name not in seen;seen.add(name);b=t.extractfile(m).read();assert len(b)==m.size
            if name=='manifest.json':assert pin(b)==tr['manifest'];manifest=json.loads(b);save(out/'manifest.json',b)
            else:
                assert name.startswith('atoms/')and re.fullmatch('[a-f0-9]{64}',name[6:])and hashlib.sha256(b).hexdigest()==name[6:]
                atoms[name[6:]]=b
    assert manifest and manifest['schema']=='heptatorch.weighted-f64-l1.public-entry-records.v1'
    assert len(atoms)==manifest['new_atoms']and len(seen)==len(atoms)+1
    used=set();paths=set();total=0;actual=[]
    for row in manifest['files']:
        name=safe(row['path']);assert name not in paths;paths.add(name)
        assert type(row['mode'])is int and 0<=row['mode']<=0o7777 and type(row['bytes'])is int and row['bytes']>=0
        ph=row['physical'];assert set(ph)==set(('st_dev','st_ino','st_mode','st_nlink','st_size','st_mtime_ns','st_ctime_ns','st_uid','st_gid'))
        assert all(type(v)is str and str(int(v))==v for v in ph.values())and int(ph['st_nlink'])==1
        assert int(ph['st_size'])==row['bytes']and stat.S_ISREG(int(ph['st_mode']))and stat.S_IMODE(int(ph['st_mode']))==row['mode']
        source=Path(row['source']);assert source.is_absolute()and str(source)==row['source']and '..'not in source.parts
        ref=row['recipe'];kind=ref['kind']
        if kind=='atom':b=atoms[row['sha256']];used.add(row['sha256'])
        elif kind=='scientific':b=read(core/'restore/restored'/safe(ref['path']))
        elif kind=='core-file':
            assert ref['path']in ('restore/scientific-atoms.tar.xz','restore/manifest.json')
            b=read(core/ref['path'])
        else:raise AssertionError(ref)
        assert pin(b)=={k:row[k]for k in('bytes','sha256')};total+=len(b)
        if a.expand:
            p=out/'restored'/name;save(p,b);os.chmod(p,row['mode']);assert read(p)==b and stat.S_IMODE(p.stat().st_mode)==row['mode']
            actual.append({'path':name,'size':len(b),'mode':row['mode']})
    assert used==set(atoms)and len(paths)==tr['files']and total==tr['bytes']
    result={'status':'PASS_COMPLETE_SAVED_PUBLIC_ENTRY_LOGICAL_BYTES','files':len(paths),'bytes':total,
      'all_logical_bytes_and_mode_metadata_verified':True,'all_materialized_modes_verified':bool(a.expand),'expanded':bool(a.expand),
      'all_nine_historical_fields_preserved_as_metadata':True,'historical_physical_not_misattributed_to_restoration':True,'new_native_Torch_compiler_execution':False,
      'original_public_entry':manifest['entry_report'],'new_atoms':len(atoms)}
    if a.expand:save(out/'restored-files.json',actual)
    save(out/'report.json',result);print(json.dumps({k:result[k]for k in('status','files','bytes','expanded')},sort_keys=True))
if __name__=='__main__':main()
