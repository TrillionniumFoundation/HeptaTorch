#!/usr/bin/env python3
"""Preserve every original of the completed local bitmap linker execution."""
import hashlib, json, os, stat, struct, zipfile
from pathlib import Path, PurePosixPath

ROOT=Path('/dev/shm/root-heptatorch-recovery-c10d-v7')
DEST=ROOT/'f41-preserved-v1'
FIELDS=('st_dev','st_ino','st_mode','st_nlink','st_size','st_mtime_ns','st_ctime_ns')
def need(ok,why):
    if not ok:raise ValueError(why)
def read(p):
    a=p.lstat();need(stat.S_ISREG(a.st_mode) and a.st_nlink==1 and not p.is_symlink(),'one ordinary original')
    h=hashlib.sha256();size=0
    with p.open('rb') as f:
        while b:=f.read(65536):h.update(b);size+=len(b)
    z=p.lstat();need(all(getattr(a,k)==getattr(z,k) for k in FIELDS),'original physically stable')
    return dict(bytes=size,sha256=h.hexdigest(),mode=stat.S_IMODE(a.st_mode),physical={k:getattr(a,k) for k in FIELDS})
def main():
    DEST.mkdir(exist_ok=False);rows={};paths={}
    for label,directory in [('native',ROOT/'f41-actual-native-v1'),('source-plan',ROOT/'f41-source-plan-v1')]:
        custody=json.loads((directory/'custody.json').read_text())
        actual={str(p.relative_to(directory)) for p in directory.rglob('*') if p.is_file()}
        need(actual==set(custody['files'])|{'custody.json'},'complete original custody namespace')
        for name in sorted(actual):
            p=directory/name;fact=read(p)
            if name!='custody.json':need(fact==custody['files'][name],'entire original SHA/mode/physical identity')
            key=label+'/'+name;rows[key]=fact;paths[key]=p
    source=Path(__file__);rows['preserver.py']=read(source);paths['preserver.py']=source
    manifest={'schema':'heptatorch.bitmap-strength.local-complete-originals.v1','files':rows,'file_count':len(rows),'complete_bytes':sum(x['bytes'] for x in rows.values()),'original_native_processes':10,'numerical_or_native_rerun_by_preserver':False}
    manifest_raw=(json.dumps(manifest,sort_keys=True,indent=2)+'\n').encode()
    archive=DEST/'HeptaTorch_BitmapStrength_LocalNative10_CompleteOriginals_v1.zip'
    with zipfile.ZipFile(archive,'x',compression=zipfile.ZIP_DEFLATED,compresslevel=6,allowZip64=True) as z:
        for name,p in paths.items():
            need(read(p)==rows[name],'whole original unchanged immediately before ZIP')
            z.write(p,name)
        m=zipfile.ZipInfo('manifest.json');m.external_attr=(stat.S_IFREG|0o644)<<16;m.compress_type=zipfile.ZIP_DEFLATED
        z.writestr(m,manifest_raw)
    checked={}
    with zipfile.ZipFile(archive) as z:
        members=z.infolist();need(len(members)==len(rows)+1,'entire archive population')
        for m in members:
            n=PurePosixPath(m.filename);mode=m.external_attr>>16
            need(str(n)==m.filename and not n.is_absolute() and '..' not in n.parts and stat.S_ISREG(mode) and m.filename not in checked,'unique regular member')
            h=hashlib.sha256();size=0
            with z.open(m) as f:
                while b:=f.read(65536):h.update(b);size+=len(b)
                need(f.read(1)==b'','complete member EOF')
            expected=rows.get(m.filename,{'bytes':len(manifest_raw),'sha256':hashlib.sha256(manifest_raw).hexdigest(),'mode':0o644})
            actual=dict(bytes=size,sha256=h.hexdigest(),mode=stat.S_IMODE(mode))
            need(actual=={k:expected[k] for k in actual} and size==m.file_size,'every original payload SHA/mode/CRC')
            checked[m.filename]=actual
        need(set(checked)==set(rows)|{'manifest.json'} and z.read('manifest.json')==manifest_raw,'whole manifest and namespace')
    for name,p in paths.items():need(read(p)==rows[name],'all source physical identities unchanged after complete readback')
    with archive.open('rb') as f:
        f.seek(max(0,archive.stat().st_size-65557));start=f.tell();tail=f.read()
    p=tail.rfind(b'PK\x05\x06');need(p>=0 and p+22<=len(tail),'ZIP EOCD')
    e=struct.unpack_from('<4s4H2LH',tail,p);need(start+p+22+e[-1]==archive.stat().st_size,'exact ZIP EOF')
    fact=read(archive)
    proof={'schema':'heptatorch.bitmap-strength.complete-originals-readback.v1','status':'PASS_ALL_ORIGINAL_FILES_AND_PHYSICAL_CUSTODY','archive':dict(path=str(archive),**fact),'original_files':len(rows),'archive_members':len(checked),'original_bytes':manifest['complete_bytes'],'manifest':{'bytes':len(manifest_raw),'sha256':hashlib.sha256(manifest_raw).hexdigest()},'all_member_SHA_mode_CRC_EOF':True,'zip_exact_EOF':True,'all_original_physical_inputs_unchanged':True,'new_native_executions':0}
    (DEST/'readback.json').write_text(json.dumps(proof,sort_keys=True,indent=2)+'\n')
    print(json.dumps(proof,sort_keys=True))
if __name__=='__main__':main()
