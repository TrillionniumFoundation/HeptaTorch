#!/usr/bin/env python3
"""Seal selected H evidence with immutable base references and exact new atoms."""
import argparse
import base64
import collections
import hashlib
import importlib.util
import io
import json
import os
from pathlib import Path
import shutil
import stat
import tarfile
import time
_spec=importlib.util.spec_from_file_location('record_restore',Path(__file__).with_name('restore.py'))
R=importlib.util.module_from_spec(_spec);_spec.loader.exec_module(R)

ROOTS = (
    'primary-entry-v1','primary-entry-control-v1',
    'current12-reference-replay-v1','current12-reference-control-v1',
    'current12-scripts-v2','baseline','client',
    'recovery-input.json','download-requests.json','download-results.json','recovery-report.json',
)
# Complete four-file field review found only non-authentication job metadata.
# The same two bodies also occur under content-addressed filenames.
NONAUTH_STATUS = {
    '57f498c3ae6c58f45f13284a3fb65ddf03abeeaa07085f37269c00dbe06c0882',
    '776e43dcd03ad63f04036dc350dac6338214e7fdb88a3d89100d4d8d336141e8',
}


def check_public_scope(path,key):
    assert 'full-sdk' not in str(path).lower(), ('full-sdk outside public scope',str(path))
    # Detect the equivalent extensionless CAS bodies as well as JSON wrappers.
    if path.stat().st_size <= 2_000_000:
        data = path.read_bytes()
        if b'launch_nonce' in data or b'"nonce"' in data:
            assert key in NONAUTH_STATUS, ('unclassified nonce-bearing record',str(path))


def entries(source):
    out=[]
    for name in ROOTS:
        top=source/name
        assert top.exists() and not top.is_symlink(), ('missing selected root',str(top))
        out.append(top)
        if top.is_dir():
            for here,dirs,files in os.walk(top,followlinks=False):
                dirs.sort(); files.sort()
                for name in list(dirs):
                    p=Path(here)/name
                    out.append(p)
                    if p.is_symlink():
                        dirs.remove(name)
                out.extend(Path(here)/name for name in files)
    assert len(out)==len(set(str(p) for p in out))
    return sorted(out,key=lambda p:str(p.relative_to(source)))


def describe_link(source,path):
    target=os.readlink(path)
    real=Path(os.path.realpath(path))
    try:
        rel=real.relative_to(source)
    except ValueError:
        raise AssertionError(('link outside declared root',str(path),target))
    top=rel.parts[0]
    if top=='package':
        mapping={'kind':'package','path':str(Path(*rel.parts[1:]))}
    else:
        assert top in ROOTS, ('link target not selected',str(path),target)
        mapping={'kind':'selected','path':str(rel)}
    assert real.exists() and (real.is_dir() or real.is_file())
    return {'path':str(path.relative_to(source)),'source':str(path),
            'mode':stat.S_IMODE(os.lstat(path).st_mode),'physical':R.physical(path),
            'link_text':target,'target_mapping':mapping,'target_is_directory':real.is_dir()}


def tar_add(tf,name,size,mode,stream):
    m=tarfile.TarInfo(name)
    m.size=size; m.mode=mode; m.mtime=0; m.uid=0; m.gid=0; m.uname=''; m.gname=''
    tf.addfile(m,stream)


def seal(source,output):
    started=time.monotonic()
    source=Path(source).resolve()
    output=Path(output).absolute()
    output.mkdir(parents=True,exist_ok=False)
    assert output != source and source not in output.parents
    stage=output/'new-atom-sources'; stage.mkdir()
    packet=output/'package'; packet.mkdir()
    base=R.load_base(source/'package',source/'primary-entry-v1/objects')
    originals=entries(source)
    directories=[]; files=[]; symlinks=[]; atom_sources={}; originals_snapshots=[]
    for p in originals:
        before=R.physical(p)
        s=os.lstat(p)
        rel=str(p.relative_to(source))
        row={'path':rel,'source':str(p),'mode':stat.S_IMODE(s.st_mode),'physical':before}
        if stat.S_ISLNK(s.st_mode):
            symlinks.append(describe_link(source,p))
        elif stat.S_ISDIR(s.st_mode):
            directories.append(row)
        elif stat.S_ISREG(s.st_mode):
            got=R.digest(p)
            assert got['physical']==before
            row.update({'bytes':got['bytes'],'sha256':got['sha256']})
            key=got['sha256']
            check_public_scope(p,key)
            if key in base['object_info']:
                reference=base['objects']/key
                row['recipe']={'kind':'object','sha256':key}
            elif key in base['package_by_sha']:
                ref=sorted(base['package_by_sha'][key])[0]
                reference=base['package']/ref
                row['recipe']={'kind':'package','path':ref}
            elif (got['bytes'],key)==(R.ARCHIVE_BYTES,R.ARCHIVE_SHA):
                # This pre-existing public base remains a dependency, never a new atom.
                row['recipe']={'kind':'original_archive','sha256':key}
                reference=None
            else:
                row['recipe']={'kind':'atom','sha256':key}
                reference=stage/key
                if key not in atom_sources:
                    with p.open('rb') as inp,reference.open('xb') as dst:
                        shutil.copyfileobj(inp,dst,1<<20)
                    assert R.digest(reference)['sha256']==key
                    atom_sources[key]={'source':str(p),'path':str(reference),'bytes':got['bytes']}
                assert reference.stat().st_size==got['bytes']
            if reference is not None:
                R.exact_equal(p,reference)
            files.append(row)
        else:
            raise AssertionError(('unsupported file type',str(p),s.st_mode))
        assert R.physical(p)==before, ('source changed',str(p))
        originals_snapshots.append({'source':str(p),'physical':before})
    assert len(files)+len(directories)+len(symlinks)==len(originals)
    assert len(files)==5332 and len(symlinks)==10
    R.verify_snapshots(originals_snapshots)
    R.verify_snapshots(base['snapshots'])
    recipes=collections.Counter(r['recipe']['kind'] for r in files)
    manifest={'schema':'heptatorch.loadstate.current12.reference-cas.v1',
              'source_root':str(source),'selected_roots':list(ROOTS),
              'basis':{'repository':'TrillionniumFoundation/HeptaTorch',
                       'commit':'94acd8f033aa9f663ebf6e7011106caae466fed3',
                       'namespace':'tools/current_runtime/load_state_dict_v1',
                       'namespace_tree':'593a53a3098ae54de1e16bf54b377902bb480491',
                       'files_sha256':R.FILES_SHA,'files_bytes':R.FILES_BYTES,
                       'package_files':286,'objects':1397,'base_archive_bytes':R.ARCHIVE_BYTES,
                       'base_archive_sha256':R.ARCHIVE_SHA},
              'files':files,'directories':directories,'symlinks':symlinks,'excluded':[],
              'excluded_top_level':['full-sdk records with private launch/routing metadata','MSE transfers','H .hepta-lock files','unselected integration receipts'],
              'reviewed_nonauthentication_status_sha256':sorted(NONAUTH_STATUS),
              'new_atoms':{'count':len(atom_sources),'bytes':sum(r['bytes'] for r in atom_sources.values()),'sha256':sorted(atom_sources)},
              'physical_identity_policy':{'fields':list(R.PHYSICAL),'integers_encoded_as_decimal_strings':True,
                                          'atime_not_a_stability_field':True,'restoration_records_new_identities':True},
              'scope':{'native_executed':False,'Torch_executed':False,'compiler_executed':False,
                       'passed_readers_reexecuted':False,'old_primary_rootfs_seal_gap_repaired':False,
                       'old_primary_restore_session_72689':'UNKNOWN; old output missing after reset; not replaced by this H epoch'}}
    mbytes=R.canonical(manifest)
    (output/'manifest.json').write_bytes(mbytes)
    archive=output/'new-atoms.tar.xz'
    with tarfile.open(archive,'w:xz',format=tarfile.USTAR_FORMAT,preset=6) as tf:
        tar_add(tf,'manifest.json',len(mbytes),0o644,io.BytesIO(mbytes))
        for key,entry in sorted(atom_sources.items()):
            with open(entry['path'],'rb') as f:
                tar_add(tf,'atoms/'+key,entry['bytes'],0o444,f)
    member_count=0
    with tarfile.open(archive,'r:xz') as tf:
        for member in tf:
            assert member.isfile()
            inp=tf.extractfile(member)
            assert inp is not None
            if member.name=='manifest.json':
                assert inp.read()==mbytes
            else:
                key=member.name.split('/')[1]
                ent=atom_sources[key]
                n=0; h=hashlib.sha256()
                with open(ent['source'],'rb') as original:
                    while True:
                        b=inp.read(1<<20); c=original.read(1<<20)
                        assert b==c, ('archive member byte mismatch',member.name)
                        if not b: break
                        n+=len(b);h.update(b)
                assert n==ent['bytes'] and h.hexdigest()==key
            member_count+=1
    assert member_count==len(atom_sources)+1
    archive_info=R.digest(archive)
    parts=[];(packet/'parts').mkdir()
    with archive.open('rb') as inp:
        i=0
        while True:
            chunk=inp.read(45000)
            if not chunk: break
            body=base64.b64encode(chunk)+b'\n'
            rel='parts/%04d.b64'%i
            (packet/rel).write_bytes(body)
            parts.append({'path':rel,'bytes':len(body),'sha256':R.sha(body),
                          'decoded_bytes':len(chunk),'decoded_sha256':R.sha(chunk)})
            i+=1
    R.write_json(packet/'transport.json',{'schema':'heptatorch.loadstate.current12.reference-cas.transport.v1',
                                         'manifest':{'bytes':len(mbytes),'sha256':R.sha(mbytes)},
                                         'archive':{k:archive_info[k] for k in ('bytes','sha256')},'parts':parts})
    for name in ('restore.py','seal.py','privacy-assessment-v1.json'):
        shutil.copyfile(Path(__file__).parent/name,packet/name)
    R.verify_snapshots(originals_snapshots)
    R.verify_snapshots(base['snapshots'])
    snapshot={'schema':'heptatorch.loadstate.current12.reference-cas.physical.v1',
              'selected':originals_snapshots,'base':base['snapshots'],'all_unchanged':True}
    import gzip
    (packet/'basis-physical.json.gz').write_bytes(gzip.compress(R.canonical(snapshot),mtime=0))
    report={'schema':'heptatorch.loadstate.current12.reference-cas.seal.v1','status':'PASS',
            'files':len(files),'bytes':sum(r['bytes'] for r in files),'directories':len(directories),
            'symlinks':len(symlinks),'excluded_private_records':0,'recipe_counts':dict(recipes),
            'new_atoms':{'count':len(atom_sources),'bytes':manifest['new_atoms']['bytes']},
            'archive':{k:archive_info[k] for k in ('bytes','sha256')},
            'manifest':{'bytes':len(mbytes),'sha256':R.sha(mbytes)},
            'all_original_bytes_mode_physical_unchanged':True,'all_archive_members_compared_to_actual_sources':True,
            'base_objects':1397,'base_package_files':286,'native_executed':False,'Torch_executed':False,
            'compiler_executed':False,'passed_readers_reexecuted':False,'seconds':time.monotonic()-started}
    R.write_json(packet/'seal-report.json',report)
    print(json.dumps(report,sort_keys=True))


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--source-root',required=True)
    p.add_argument('--output',required=True)
    a=p.parse_args()
    seal(a.source_root,a.output)
