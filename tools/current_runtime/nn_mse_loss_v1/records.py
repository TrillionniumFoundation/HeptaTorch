"""Reference-CAS for the complete public offline execution and its input packet."""
import argparse,base64,collections,importlib.util,io,json,os,shutil,stat,tarfile,time
from pathlib import Path
_s=importlib.util.spec_from_file_location('mse_restore_records',Path(__file__).with_name('restore.py'));R=importlib.util.module_from_spec(_s);_s.loader.exec_module(R)
def pin(b):return {'bytes':len(b),'sha256':R.sha(b)}
def walk(top):
    rows=[top]
    for here,dirs,files in os.walk(top,followlinks=False):
        dirs.sort();files.sort()
        for n in dirs:
            p=Path(here)/n;assert not p.is_symlink();rows.append(p)
        rows.extend(Path(here)/n for n in files)
    return rows
def add(tf,name,b,mode=0o444):
    m=tarfile.TarInfo(name);m.size=len(b);m.mode=mode;m.mtime=0;m.uid=m.gid=0;m.uname=m.gname='';tf.addfile(m,io.BytesIO(b))
def seal(a):
    start=time.monotonic();a.output.mkdir(parents=True,exist_ok=False);atoms=a.output/'atoms';atoms.mkdir();core=a.core.resolve(strict=True);package=a.package.resolve(strict=True)
    cm=json.loads((core/'manifest.json').read_bytes());assert len(cm['files'])==6125
    known={};inputs=[]
    for row in cm['files']:
        key=row['sha256']
        if key not in known:known[key]=({'kind':'core-file','path':row['path']},core/'restored'/row['path'])
    for n,k in [('new-atoms.tar.xz','core-archive'),('manifest.json','core-manifest')]:
        p=core/n;got=R.digest(p);known[got['sha256']]=({'kind':k},p)
    for p in sorted(package.rglob('*')):
        if not p.is_file()or p.name in {'README.md','files.json'}:continue
        got=R.digest(p);known.setdefault(got['sha256'],({'kind':'package-file','path':str(p.relative_to(package))},p))
    files=[];dirs=[];new={};roots={'entry':a.entry.resolve(strict=True),'control':a.control.resolve(strict=True),'initial-package':a.initial_packet.resolve(strict=True)}
    for alias,top in roots.items():
        for p in walk(top):
            before=R.physical(p);mode=stat.S_IMODE(p.lstat().st_mode);rel=str(Path(alias)/p.relative_to(top));row={'path':rel,'source':str(p),'mode':mode,'physical':before}
            if p.is_dir():dirs.append(row)
            else:
                got=R.digest(p);row.update({k:got[k]for k in ('bytes','sha256')});key=got['sha256']
                if key in known:
                    recipe,ref=known[key];R.exact_equal(p,ref);row['recipe']=recipe
                else:
                    ref=atoms/key;row['recipe']={'kind':'atom','sha256':key}
                    if key not in new:
                        shutil.copyfile(p,ref);assert R.digest(ref)['sha256']==key;new[key]={'source':str(p),'bytes':got['bytes']}
                    R.exact_equal(p,ref)
                files.append(row)
            assert R.physical(p)==before;inputs.append({'source':str(p),'physical':before})
    assert len({r['path']for r in files+dirs})==len(files+dirs)
    manifest={'schema':'heptatorch.nn-mse-loss.verification-reference-cas.v1','roots':{k:str(v)for k,v in roots.items()},'files':files,'directories':dirs,'symlinks':[],
      'core_manifest':{k:R.digest(core/'manifest.json')[k]for k in ('bytes','sha256')},
      'new_atoms':{'count':len(new),'bytes':sum(x['bytes']for x in new.values()),'sha256':sorted(new)},
      'all_original_execution_files_included':True,'private_full_SDK_included':False,'native_Torch_compiler_executed':False}
    mb=R.canonical(manifest);(a.output/'manifest.json').write_bytes(mb);archive=a.output/'new-atoms.tar.xz'
    with tarfile.open(archive,'w:xz',format=tarfile.USTAR_FORMAT,preset=6)as tf:
        add(tf,'manifest.json',mb,0o644)
        for key in sorted(new):add(tf,'atoms/'+key,(atoms/key).read_bytes())
    seen=set()
    with tarfile.open(archive,'r:xz')as tf:
        for m in tf:
            assert m.isfile()and m.name not in seen;seen.add(m.name);b=tf.extractfile(m).read()
            if m.name=='manifest.json':assert b==mb
            else:
                key=m.name.removeprefix('atoms/');assert R.sha(b)==key and b==Path(new[key]['source']).read_bytes()
    assert len(seen)==len(new)+1;R.verify_snapshots(inputs)
    dst=package/'records';dst.mkdir(exist_ok=False);(dst/'parts').mkdir();parts=[]
    with archive.open('rb')as f:
        i=0
        while True:
            chunk=f.read(45000)
            if not chunk:break
            b=base64.b64encode(chunk)+b'\n';name='parts/%04d.b64'%i;(dst/name).write_bytes(b)
            parts.append({'path':name,**pin(b),'decoded_bytes':len(chunk),'decoded_sha256':R.sha(chunk)});i+=1
    R.write_json(dst/'transport.json',{'archive':pin(archive.read_bytes()),'manifest':pin(mb),'parts':parts})
    report={'status':'PASS_COMPLETE_OFFLINE_EXECUTION_REFERENCE_CAS','files':len(files),'bytes':sum(r['bytes']for r in files),'directories':len(dirs),'recipe_counts':dict(collections.Counter(r['recipe']['kind']for r in files)),'new_atoms':{k:manifest['new_atoms'][k]for k in ('count','bytes')},'archive':pin(archive.read_bytes()),'manifest':pin(mb),'all_actual_original_bytes_modes_physical_unchanged':True,'all_archive_members_byte_compared':True,'native_Torch_compiler_executed':False,'seconds':time.monotonic()-start}
    R.write_json(dst/'seal-report.json',report)
    for p in dst.rglob('*'):
        if p.is_file():os.chmod(p,0o644)
    print(json.dumps(report,sort_keys=True))
def restore(a):
    started=time.monotonic();out=a.output.resolve();out.mkdir(parents=True,exist_ok=False)
    manifest,atoms=R.extract_atoms(a.package/'records',out);assert manifest['schema']=='heptatorch.nn-mse-loss.verification-reference-cas.v1'
    assert pin((a.core/'manifest.json').read_bytes())==manifest['core_manifest']
    root=out/'restored';root.mkdir();identities=[];seen=set();references={}
    for row in manifest['directories']:
        assert row['path']not in seen;seen.add(row['path']);R.checked_path(root,row['path']).mkdir(parents=True,exist_ok=True)
    for row in manifest['files']:
        assert row['path']not in seen;seen.add(row['path']);p=R.checked_path(root,row['path']);p.parent.mkdir(parents=True,exist_ok=True);v=row['recipe'];kind=v['kind']
        if kind=='core-file':src=R.checked_path(a.core/'restored',v['path'])
        elif kind=='core-archive':src=a.core/'new-atoms.tar.xz'
        elif kind=='core-manifest':src=a.core/'manifest.json'
        elif kind=='package-file':src=R.checked_path(a.package,v['path'])
        elif kind=='atom':src=atoms/v['sha256']
        else:raise AssertionError(('unknown record recipe',v))
        old=R.physical(src);references.setdefault(str(src),old);assert references[str(src)]==old
        with src.open('rb')as f,p.open('xb')as g:shutil.copyfileobj(f,g,1<<20)
        os.chmod(p,row['mode']);got=R.digest(p);assert (got['bytes'],got['sha256'],got['mode'])==(row['bytes'],row['sha256'],row['mode']);R.exact_equal(src,p)
        if a.compare_originals:assert R.physical(row['source'])==row['physical'];R.exact_equal(row['source'],p)
        identities.append({'path':row['path'],'historical':row['physical'],'restored':got['physical']})
    assert not manifest['symlinks']
    for row in sorted(manifest['directories'],key=lambda x:len(Path(x['path']).parts),reverse=True):
        p=R.checked_path(root,row['path']);os.chmod(p,row['mode']);assert stat.S_IMODE(p.stat().st_mode)==row['mode']
        if a.compare_originals:assert R.physical(row['source'])==row['physical']
    for name,old in references.items():assert R.physical(name)==old
    R.write_json(out/'identities.json',identities)
    report={'status':'PASS_COMPLETE_OFFLINE_EXECUTION_RESTORE','files':len(manifest['files']),'bytes':sum(r['bytes']for r in manifest['files']),'directories':len(manifest['directories']),'all_bytes_and_modes_verified':True,'all_actual_originals_compared':a.compare_originals,'all_reference_inputs_unchanged':True,'native_Torch_compiler_executed':False,'seconds':time.monotonic()-started}
    R.write_json(out/'report.json',report);print(json.dumps(report,sort_keys=True))
def main():
    p=argparse.ArgumentParser(allow_abbrev=False);sub=p.add_subparsers(dest='command',required=True)
    s=sub.add_parser('seal');r=sub.add_parser('restore')
    for q in (s,r):
        q.add_argument('--package',type=Path,required=True);q.add_argument('--core',type=Path,required=True);q.add_argument('--output',type=Path,required=True)
    s.add_argument('--entry',type=Path,required=True);s.add_argument('--control',type=Path,required=True);s.add_argument('--initial-packet',type=Path,required=True)
    r.add_argument('--compare-originals',action='store_true');a=p.parse_args();seal(a)if a.command=='seal'else restore(a)
if __name__=='__main__':main()
