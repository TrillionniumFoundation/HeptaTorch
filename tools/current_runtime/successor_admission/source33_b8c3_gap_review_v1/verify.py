"""Verify all static-review archive bytes and optional fresh restoration.

This reader never imports or executes an archived source proof, observer, native
image, compiler, linker, or Torch. It grants no source33 or original35 admission.
"""
from pathlib import Path,PurePosixPath
import argparse,base64,hashlib,io,json,os,stat,tarfile,zlib

HERE=Path(__file__).resolve().parent
EXPECTED_GZIP=(1312496,'24efd63d15d942782de49c2ec8c7017873b542d2f997f299a44cd998cf8e56a8')
EXPECTED_TAR=(9574400,'3a19265a52740220a9f1a7d08357eb524524502a267794aa3c1f9aa1b8c8625f')
EXPECTED_MANIFEST=(50117,'8734a2a0e8e15b8d490a74b08dec4ee7e364b4b5386d09543e9950fe65d01e4c')

def need(ok,message):
    if not ok:raise ValueError(message)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def oid(raw):return hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()
def pin(raw):return (len(raw),sha(raw))
def version(s):
    return dict(device=s.st_dev,inode=s.st_ino,mode=s.st_mode,bytes=s.st_size,
                mtime_ns=s.st_mtime_ns,ctime_ns=s.st_ctime_ns,nlink=s.st_nlink)
def relative(name):
    p=PurePosixPath(name)
    need(not p.is_absolute() and str(p)==name and all(x not in ('','..','.')for x in p.parts),'contained canonical path')
    return Path(*p.parts)
def read(path):
    before=path.lstat()
    need(stat.S_ISREG(before.st_mode) and not path.is_symlink() and path.resolve(strict=True)==path,'regular canonical input')
    raw=path.read_bytes();after=path.lstat()
    need(version(before)==version(after),'input changed during whole read')
    return raw
def encoded(value):return(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def save(path,raw,mode):
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('xb')as out:
        out.write(raw);out.flush();os.fsync(out.fileno())
    path.chmod(mode);need(read(path)==raw,'restored whole bytes')
    s=path.lstat();need(stat.S_IMODE(s.st_mode)==mode and s.st_nlink==1,'restored mode and independent file')
    return dict(bytes=len(raw),sha256=sha(raw),git_blob_sha1=oid(raw),mode=mode,physical_version=version(s))

def main():
    parser=argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument('--output',type=Path,required=True)
    parser.add_argument('--restore',action='store_true')
    args=parser.parse_args()
    out=args.output.absolute();need(out.parent.resolve(strict=True)==out.parent,'canonical output parent')
    out.mkdir(exist_ok=False)
    idx=json.loads(read(HERE/'archive-index.json'))
    need(idx['schema']=='heptatorch.source33.static-capsule-transport.v1' and len(idx['parts'])==28,'complete transport index')
    chunks=[];offset=0
    for index,row in enumerate(idx['parts']):
        need(row['path']=='transport/part-%04d.b64'%index and row['offset']==offset,'ordered contiguous transport')
        raw=read(HERE/relative(row['path']))
        need(pin(raw)==(row['bytes'],row['sha256']) and oid(raw)==row['git_blob_sha1'],'whole encoded transport piece')
        need(raw.endswith(b'\n') and b'\n'not in raw[:-1],'single canonical base64 line')
        decoded=base64.b64decode(raw[:-1],validate=True)
        need(base64.b64encode(decoded)+b'\n'==raw and pin(decoded)==(row['raw_bytes'],row['raw_sha256']),'whole decoded transport piece')
        need(len(decoded)==48000 or index==27,'raw piece length')
        chunks.append(decoded);offset+=len(decoded)
    packed=b''.join(chunks);need(pin(packed)==EXPECTED_GZIP,'complete gzip identity')
    need((idx['gzip']['bytes'],idx['gzip']['sha256'])==EXPECTED_GZIP,'index gzip pin')
    d=zlib.decompressobj(31);rawtar=d.decompress(packed,EXPECTED_TAR[0]+1)
    need(d.eof and not d.unconsumed_tail and not d.unused_data,'exactly one complete gzip stream')
    tail=d.flush();need(not tail,'gzip output fully consumed')
    need(pin(rawtar)==EXPECTED_TAR and(idx['tar']['bytes'],idx['tar']['sha256'])==EXPECTED_TAR,'complete raw tar identity')
    manifest_raw=read(HERE/'originals-manifest.json');need(pin(manifest_raw)==EXPECTED_MANIFEST,'whole manifest identity')
    manifest=json.loads(manifest_raw)
    need(manifest['logical_files']==84 and manifest['logical_bytes']==9459512 and len(manifest['files'])==84,'complete original denominator')
    need(idx['logical_files']==84 and idx['logical_bytes']==9459512,'transport denominator')
    need((idx['manifest']['bytes'],idx['manifest']['sha256'])==EXPECTED_MANIFEST,'index manifest pin')
    rows=manifest['files'];need(len({r['path']for r in rows})==84,'unique original paths')
    checked=[];restored=[];total=0
    with tarfile.open(fileobj=io.BytesIO(rawtar),mode='r:')as tf:
        members=tf.getmembers();need(len(members)==85,'all archive members')
        first=members[0]
        need(first.name=='manifest.json' and first.isfile() and first.mode==0o644,'first manifest member')
        need(tf.extractfile(first).read()==manifest_raw,'archive and public manifest exact bytes')
        for item,row in zip(members[1:],rows,strict=True):
            name='originals/'+relative(row['path']).as_posix()
            need(item.name==name and item.isfile() and item.mode==row['mode'] and item.size==row['bytes'],'original full path/type/mode/size')
            data=tf.extractfile(item).read()
            need(pin(data)==(row['bytes'],row['sha256']) and oid(data)==row['git_blob_sha1'],'whole original member identity')
            checked.append(dict(path=row['path'],bytes=len(data),sha256=sha(data),mode=item.mode));total+=len(data)
            if args.restore:restored.append(dict(path=name,**save(out/relative(name),data,item.mode)))
    need(total==9459512 and len(checked)==84,'all original bytes')
    refs=json.loads(read(HERE/'recovered-reference-inputs.json'))['files']
    need(len(refs)==11 and len({r['path']for r in refs})==11,'all extra historical source inputs')
    reference_checks=[]
    for row in refs:
        name='recovered-reference-inputs/'+relative(row['path']).as_posix()
        path=HERE/relative(name);raw=read(path)
        need(pin(raw)==(row['bytes'],row['sha256']) and oid(raw)==row['git_blob_sha1'],'entire recovered Git input')
        need(stat.S_IMODE(path.stat().st_mode)==row['mode'],'recovered Git input mode')
        reference_checks.append(dict(path=name,bytes=len(raw),sha256=sha(raw),mode=row['mode']))
        if args.restore:restored.append(dict(path=name,**save(out/relative(name),raw,row['mode'])))
    followup=json.loads(read(HERE/'PAIR_FOLLOWUP.json'))
    need(followup['status']=='COMPLETE_PAIR_RECEIPTS_CAPTURED_AS_DATA' and len(followup['files'])==7,'all subsequent pair receipt files')
    followup_checks=[]
    for row in followup['files']:
        name=relative(row['path']).as_posix();raw=read(HERE/relative(name))
        need(pin(raw)==(row['bytes'],row['sha256']),'whole followup receipt identity')
        followup_checks.append(dict(path=name,bytes=len(raw),sha256=sha(raw),captured_source_mode=row['source_mode']))
        if args.restore:restored.append(dict(path=name,**save(out/relative(name),raw,row['source_mode'])))
    need(followup['producer_pair_profile']['sha256']=='7d59db27dbd5951b9042528422ea612ff5c02fcb682d697adeec6a2175614157','exact subsequent profile')
    result=dict(schema='heptatorch.source33.static-package-complete-readback.v1',
        status='PASS_COMPLETE_STATIC_PACKAGE_BYTES',originals=84,original_bytes=total,
        extra_historical_Git_sources=11,extra_bytes=sum(r['bytes']for r in reference_checks),
        gzip_bytes=EXPECTED_GZIP[0],gzip_sha256=EXPECTED_GZIP[1],
        tar_bytes=EXPECTED_TAR[0],tar_sha256=EXPECTED_TAR[1],
        checked_originals=checked,checked_extra_sources=reference_checks,
        checked_followup_receipts=followup_checks,followup_receipt_count=len(followup_checks),
        followup_bytes=sum(r['bytes']for r in followup_checks),
        producer_pair_reader_reexecuted=False,producer_pair_products_reread=False,
        restored_files=restored,restoration_requested=args.restore,
        restored_files_have_new_physical_identities=bool(args.restore),
        historical_physical_identity_restored=False,
        source33_executed=False,source_proof_helpers_executed=False,native_executed=False,
        Torch_executed=False,compiler_executed=False,linker_executed=False,
        source33_qualified=False,original35_qualified=False,default_changed=False,
        full_pytorch_rewrite_complete=False)
    save(out/'report.json',encoded(result),0o644)
    print(json.dumps({k:result[k]for k in('status','originals','original_bytes','extra_historical_Git_sources','extra_bytes','restoration_requested','source33_qualified')},sort_keys=True))

if __name__=='__main__':main()
