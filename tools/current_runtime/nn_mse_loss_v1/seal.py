#!/usr/bin/env python3
"""Seal every frozen MSE file and the immutable replay dependency closure."""
import argparse,base64,collections,hashlib,importlib.util,io,json,os,shutil,stat,tarfile,time,gzip
from pathlib import Path
_s=importlib.util.spec_from_file_location('mse_restore',Path(__file__).with_name('restore.py'))
R=importlib.util.module_from_spec(_s);_s.loader.exec_module(R)
NONAUTH_STATUS={'57f498c3ae6c58f45f13284a3fb65ddf03abeeaa07085f37269c00dbe06c0882','776e43dcd03ad63f04036dc350dac6338214e7fdb88a3d89100d4d8d336141e8'}
PRIVATE_FIELDS={'ssh_target','remote_job_dir','request_fingerprint','authorization','access_token','refresh_token','password','private_key'}
def public_file(path,key):
    assert 'full-sdk' not in str(path).lower() and '-private-' not in path.name,str(path)
    if path.suffix=='.json' and path.stat().st_size<2000000:
        value=json.loads(path.read_bytes())
        def walk(x):
            if isinstance(x,dict):
                assert not(set(x)&PRIVATE_FIELDS),(str(path),sorted(set(x)&PRIVATE_FIELDS))
                for k,v in x.items():
                    if k in {'nonce','launch_nonce'}:assert key in NONAUTH_STATUS,(str(path),'unreviewed job marker')
                    walk(v)
            elif isinstance(x,list):
                for v in x:walk(v)
        walk(value)
def entries(source):
    result=[source]
    for here,dirs,files in os.walk(source,followlinks=False):
        dirs.sort();files.sort()
        for name in list(dirs):
            p=Path(here)/name;result.append(p)
            if p.is_symlink():dirs.remove(name)
        result.extend(Path(here)/name for name in files)
    return result
def add_tar(tf,name,size,mode,f):
    m=tarfile.TarInfo(name);m.size=size;m.mode=mode;m.mtime=0;m.uid=0;m.gid=0;m.uname='';m.gname='';tf.addfile(m,f)
def main():
    ap=argparse.ArgumentParser(allow_abbrev=False)
    ap.add_argument('--mse-root',type=Path,required=True);ap.add_argument('--loadstate-root',type=Path,required=True);ap.add_argument('--output',type=Path,required=True)
    a=ap.parse_args();started=time.monotonic();a.output.mkdir(parents=True,exist_ok=False)
    src=a.mse_root.resolve(strict=True);dep=a.loadstate_root.resolve(strict=True)
    assert src not in a.output.resolve().parents and dep not in a.output.resolve().parents
    roots={'mse':src,'dependency/originals':dep/'primary-entry-v1/originals','dependency/basis':dep/'primary-entry-v1/replay/basis/candidate'}
    base=R.load_base(dep/'package',dep/'primary-entry-v1/objects')
    packet=a.output/'package';packet.mkdir();stage=a.output/'atoms';stage.mkdir()
    rows=[];dirs=[];links=[];atoms={};snapshots=[];counts={}
    for alias,root in roots.items():
        count=0
        for path in sorted(entries(root),key=lambda p:str(p)):
            old=R.physical(path);s=path.lstat();rel=str(Path(alias)/path.relative_to(root))
            row={'path':rel,'source':str(path),'mode':stat.S_IMODE(s.st_mode),'physical':old}
            if stat.S_ISDIR(s.st_mode):dirs.append(row)
            elif stat.S_ISLNK(s.st_mode):
                real=path.resolve(strict=True);mapping=None
                for dest,origin in roots.items():
                    try:mapping={'kind':'selected','path':str(Path(dest)/real.relative_to(origin))};break
                    except ValueError:pass
                assert mapping is not None,('outside closure link',str(path),os.readlink(path))
                links.append({**row,'link_text':os.readlink(path),'target_mapping':mapping,'target_is_directory':real.is_dir()})
            else:
                assert stat.S_ISREG(s.st_mode),str(path)
                got=R.digest(path);assert got['physical']==old
                row.update({k:got[k]for k in ('bytes','sha256')});key=got['sha256'];public_file(path,key)
                if key in base['object_info']:
                    reference=base['objects']/key;row['recipe']={'kind':'object','sha256':key}
                elif key in base['package_by_sha']:
                    name=sorted(base['package_by_sha'][key])[0];reference=base['package']/name;row['recipe']={'kind':'package','path':name}
                else:
                    reference=stage/key;row['recipe']={'kind':'atom','sha256':key}
                    if key not in atoms:
                        with path.open('rb')as i,reference.open('xb')as o:shutil.copyfileobj(i,o,1<<20)
                        assert R.digest(reference)['sha256']==key
                        atoms[key]={'source':str(path),'bytes':got['bytes'],'path':str(reference)}
                R.exact_equal(path,reference);rows.append(row);count+=1
            assert R.physical(path)==old,('changed source',str(path))
            snapshots.append({'source':str(path),'physical':old})
        counts[alias]=count
    assert counts=={'mse':2963,'dependency/originals':3127,'dependency/basis':35},counts
    assert len({r['path']for r in rows+dirs+links})==len(rows+dirs+links)
    assert len(rows)==6125 and not links
    R.verify_snapshots(snapshots);R.verify_snapshots(base['snapshots'])
    manifest={'schema':'heptatorch.nn-mse-loss.reference-cas.v1','source_root':str(src),'roots':{k:str(v)for k,v in roots.items()},'selected_roots':list(roots),'files':rows,'directories':dirs,'symlinks':links,'excluded':[],
      'basis':{'repository':'TrillionniumFoundation/HeptaTorch','commit':'94acd8f033aa9f663ebf6e7011106caae466fed3','namespace':'tools/current_runtime/load_state_dict_v1','namespace_tree':'593a53a3098ae54de1e16bf54b377902bb480491','files_sha256':R.FILES_SHA,'files_bytes':R.FILES_BYTES,'package_files':286,'objects':1397},
      'new_atoms':{'count':len(atoms),'bytes':sum(x['bytes']for x in atoms.values()),'sha256':sorted(atoms)},
      'physical_identity_policy':{'fields':list(R.PHYSICAL),'integers_encoded_as_decimal_strings':True,'atime_not_a_stability_field':True,'restoration_records_new_identities':True},
      'excluded_scope':['Private full H SDK archive outside frozen MSE root','ROOT axis/copy/MSE fusion task','Legacy unrelated 9 MB diagnosis'],
      'historical_gap':'Old rootfs MSE v2 and original-v3 final raw are not recovered or reclassified by v3r1.',
      'scope':{'native_executed':False,'Torch_executed':False,'compiler_executed':False,'source33_qualified':False,'original35_qualified':False,'default_promoted':False}}
    mb=R.canonical(manifest);(a.output/'manifest.json').write_bytes(mb)
    archive=a.output/'new-atoms.tar.xz'
    with tarfile.open(archive,'w:xz',format=tarfile.USTAR_FORMAT,preset=6)as tf:
        add_tar(tf,'manifest.json',len(mb),0o644,io.BytesIO(mb))
        for key,v in sorted(atoms.items()):
            with open(v['path'],'rb')as f:add_tar(tf,'atoms/'+key,v['bytes'],0o444,f)
    members=0
    with tarfile.open(archive,'r:xz')as tf:
        for m in tf:
            assert m.isfile();f=tf.extractfile(m)
            if m.name=='manifest.json':assert f.read()==mb
            else:
                key=m.name.removeprefix('atoms/');v=atoms[key];n=0;h=hashlib.sha256()
                with open(v['source'],'rb')as original:
                    while True:
                        b=f.read(1<<20);c=original.read(1<<20);assert b==c,m.name
                        if not b:break
                        h.update(b);n+=len(b)
                assert(n,h.hexdigest())==(v['bytes'],key)
            members+=1
    assert members==len(atoms)+1
    info=R.digest(archive);parts=[];(packet/'parts').mkdir()
    with archive.open('rb')as f:
        i=0
        while True:
            chunk=f.read(45000)
            if not chunk:break
            b=base64.b64encode(chunk)+b'\n';rel='parts/%04d.b64'%i;(packet/rel).write_bytes(b)
            parts.append({'path':rel,'bytes':len(b),'sha256':R.sha(b),'decoded_bytes':len(chunk),'decoded_sha256':R.sha(chunk)});i+=1
    R.write_json(packet/'transport.json',{'schema':'heptatorch.nn-mse-loss.transport.v1','archive':{k:info[k]for k in ('bytes','sha256')},'manifest':{'bytes':len(mb),'sha256':R.sha(mb)},'parts':parts})
    R.verify_snapshots(snapshots);R.verify_snapshots(base['snapshots'])
    (packet/'original-physical.json.gz').write_bytes(gzip.compress(R.canonical({'selected':snapshots,'base':base['snapshots'],'all_unchanged':True}),mtime=0))
    for n in ('restore.py','seal.py'):shutil.copyfile(Path(__file__).with_name(n),packet/n)
    report={'status':'PASS_COMPLETE_MSE_REFERENCE_CAS','files':len(rows),'bytes':sum(r['bytes']for r in rows),'root_counts':counts,'directories':len(dirs),'symlinks':len(links),'recipe_counts':dict(collections.Counter(r['recipe']['kind']for r in rows)),'new_atoms':{'count':len(atoms),'bytes':manifest['new_atoms']['bytes']},'archive':{k:info[k]for k in ('bytes','sha256')},'manifest':{'bytes':len(mb),'sha256':R.sha(mb)},'all_original_bytes_modes_physical_unchanged':True,'every_archive_member_compared_to_actual_original':True,'native_Torch_compiler_executed':False,'seconds':time.monotonic()-started}
    R.write_json(packet/'seal-report.json',report)
    for p in packet.rglob('*'):
        if p.is_file():os.chmod(p,0o644)
    print(json.dumps(report,sort_keys=True))
if __name__=='__main__':main()
