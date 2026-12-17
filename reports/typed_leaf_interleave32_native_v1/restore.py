#!/usr/bin/env python3
"""Restore only completely validated archived2885 originals, then run the complete reader."""
import gzip,hashlib,importlib.util,json,os,stat,sys,tarfile,zipfile
from pathlib import Path,PurePosixPath
HERE=Path(__file__).resolve().parent
ROOT=Path('/tmp/heptatorch-interleaved-leaf2876-c10d-v1')
ZIP=HERE/'HeptaTorch_InterleavedLeaf2885_CompleteColdAndSource_Originals_v1.zip'
EXPECTED='f6d4cd628c86ef42fc9f92491ad7859bc10724b03fc89f687f507637abb13e35'
def need(ok,message):
    if not ok:raise AssertionError(message)
def pin(path):
    with Path(path).open('rb')as f:return dict(bytes=Path(path).stat().st_size,sha256=hashlib.file_digest(f,'sha256').hexdigest())
def save(path,data):
    with path.open('x')as f:json.dump(data,f,indent=2,sort_keys=True);f.write('\n')
def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'run -I -S -B')
    need(pin(ZIP)==dict(bytes=23376664,sha256=EXPECTED),'whole exact Library archive')
    need(os.getxattr(ZIP,'user.library-file-version')==b'0','official materialization xattr')
    need(not ROOT.exists(),'fresh restoration root, never overwrite surviving originals')
    with zipfile.ZipFile(ZIP)as z:
        names=z.namelist();need(len(names)==3 and len(set(names))==3,'exact three ZIP members')
        tarname=ZIP.stem+'.tar.gz';manifest_name=tarname+'.manifest.jsonl.gz';verification_name=tarname+'.verification.json'
        need(set(names)=={tarname,manifest_name,verification_name},'exact known wrapper member set')
        verification=json.loads(z.read(verification_name));need(verification['status']=='PASS_COMPLETE_EVIDENCE_TAR_READBACK','original complete archive proof')
        with z.open(tarname)as f:need(hashlib.file_digest(f,'sha256').hexdigest()==verification['archive']['sha256'],'whole inner gzip SHA and ZIP CRC EOF')
        manifest_raw=z.read(manifest_name)
        need(hashlib.sha256(manifest_raw).hexdigest()==verification['manifest']['sha256'],'whole inner inventory bytes')
        entries=[json.loads(line)for line in gzip.decompress(manifest_raw).splitlines()]
        manifest={row['path']:{k:v for k,v in row.items()if k!='path'}for row in entries}
        need(len(manifest)==len(entries)==376,'all original archive entries')
        ROOT.mkdir();observed={};directories=[]
        with z.open(tarname)as compressed:
            with tarfile.open(fileobj=compressed,mode='r|gz')as tar:
                for member in tar:
                    name=member.name;relative=PurePosixPath(name)
                    need(not relative.is_absolute() and '..'not in relative.parts and name in manifest and name not in observed,'one safe original path')
                    target=ROOT if name=='.'else ROOT.joinpath(*relative.parts)
                    row=dict(mode=member.mode)
                    if member.isdir():
                        row.update(type='directory');target.mkdir(parents=True,exist_ok=True);directories.append((target,member.mode))
                    elif member.isfile():
                        target.parent.mkdir(parents=True,exist_ok=True);h=hashlib.sha256();count=0
                        with tar.extractfile(member)as src,target.open('xb')as dst:
                            while chunk:=src.read(1<<20):h.update(chunk);count+=len(chunk);dst.write(chunk)
                        need(count==member.size,'every original file byte to EOF')
                        os.chmod(target,member.mode);row.update(type='file',bytes=count,sha256=h.hexdigest())
                    elif member.issym():
                        target.parent.mkdir(parents=True,exist_ok=True)
                        link=PurePosixPath(member.linkname)
                        need(not link.is_absolute() and (target.parent/str(link)).resolve().is_relative_to(ROOT),'safe original symbolic link')
                        os.symlink(member.linkname,target);row.update(type='symlink',target=member.linkname)
                    else:raise AssertionError('unsupported archived file type')
                    need(row==manifest[name],'every original mode/type/SHA/link '+name);observed[name]=row
        need(observed==manifest,'whole original archive population')
        with z.open(tarname)as compressed:
            with gzip.GzipFile(fileobj=compressed,mode='rb')as complete:
                while complete.read(1<<20):pass
        for directory,mode in reversed(directories):os.chmod(directory,mode)
    actual={}
    for path in [ROOT,*sorted(ROOT.rglob('*'))]:
        name='.'if path==ROOT else str(path.relative_to(ROOT));st=path.lstat();row=dict(mode=stat.S_IMODE(st.st_mode))
        if stat.S_ISREG(st.st_mode):row.update(type='file',**pin(path))
        elif stat.S_ISDIR(st.st_mode):row.update(type='directory')
        elif stat.S_ISLNK(st.st_mode):row.update(type='symlink',target=os.readlink(path))
        else:raise AssertionError('unexpected restored entry')
        actual[name]=row
    need(actual==manifest,'entire extracted tree read back independently')
    original=json.loads((ROOT/'cold-v1/inputs-before.json').read_bytes())
    need(len(original)==15 and {p:pin(p)for p in original}==original,'all actual original absolute input paths still exact')
    binder=ROOT/'repo/tests/typed_leaf_interleave2876_v1/binding.py'
    need(pin(binder)['sha256']=='0a6582a2f5337065595dd3a8a1e0d5c3c42d84dff688c052ee5e3537ec40a76e','complete fixed artifact reader')
    spec=importlib.util.spec_from_file_location('restored2885_complete_original_binding',binder);module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
    bound=module.bind(ROOT/'cold-v1/build.json',ROOT/'cold-v1/native/heptatorch')
    save(HERE/'complete-restored-binding.json',bound)
    report=dict(status='PASS_COMPLETE_LIBRARY2885_RESTORATION_AND_FULL_ARTIFACT_READER',archive=pin(ZIP),
        restored_root=str(ROOT),entries=len(actual),files=sum(x['type']=='file'for x in actual.values()),
        original_bytes=sum(x.get('bytes',0)for x in actual.values()),all_original_paths_bytes_modes_links=True,
        complete_gzip_zip_crc_and_eof=True,all15_original_absolute_inputs_exact=True,
        full55_object_reader_passed=True,source_sha256=bound['source_sha256'],native_sha256=bound['native_sha256'],
        new_cold_build_executed=False,new_native_executed=False,qualification_transferred=False)
    save(HERE/'restoration.json',report);print(json.dumps(report,sort_keys=True))
if __name__=='__main__':main()
