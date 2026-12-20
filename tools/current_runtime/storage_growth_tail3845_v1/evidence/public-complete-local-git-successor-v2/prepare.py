#!/usr/bin/env python3
"""Validate the complete existing archive and create only local Git objects."""
import base64,hashlib,json,lzma,os,re,stat,subprocess,sys,tarfile,time,traceback
from pathlib import Path,PurePosixPath
ROOT=Path('/tmp/HeptaTorch-public3845-complete-originals-H-v2')
OUT=Path('/tmp/HeptaTorch-public3845-complete-git-objects-H-v2')
REPO=Path('/tmp/HeptaTorch-joint3836-retain800-public-Make-v1/repository')
PARENT='b9fce978e015a616e846d98bddafaba52b2df14b'
PREFIX='tools/current_runtime/storage_growth_tail3845_v1/evidence/public-entry-complete-originals-v1/'
LIST=dict(bytes=39211,sha256='130c39a8566696f302249283517e407bea48d3a508885ddcab26731f8ba3e25b')
MANIFEST=dict(bytes=46714,sha256='b7c84084c209b3103355a8b99d2b51eeea3b621d0b2b31acfb49561a6f69808b')
VERIFICATION=dict(bytes=2150,sha256='780a4877b583f6d0face2552ee1191f444c933f9cab430f73acfeb770cfa1899')
ARCHIVE=dict(bytes=103129276,sha256='f4f03721bb654f95d11ce4592d1d1389e7e547eea3a784058a5d2b4639cd6b4f')
INDEX=dict(bytes=5089456,sha256='7203f21607dd47fdf70e99401687cf1509dcfee70e28171c450b7cb1c23ce086')
def need(ok,message):
    if not ok:raise ValueError(message)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def blob(raw):return hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def identity(s):return[s.st_dev,s.st_ino,s.st_size,s.st_mode,s.st_nlink,s.st_mtime_ns,s.st_ctime_ns]
def safe(name):
    p=PurePosixPath(name)
    need(type(name)is str and name and not p.is_absolute()and str(p)==name and
         all(x not in('','.','..')for x in name.split('/')),'safe exact member')
    return Path(*p.parts)
def read(path,want=None):
    a=path.lstat();need(stat.S_ISREG(a.st_mode)and a.st_nlink==1,'independent actual source file')
    raw=path.read_bytes();b=path.lstat();need(identity(a)==identity(b),'source identity unchanged during full read')
    if want is not None:need(pin(raw)=={k:want[k]for k in('bytes','sha256')},'whole original file '+str(path))
    return raw,dict(path=str(path),**pin(raw),mode=stat.S_IMODE(b.st_mode),physical_identity=identity(b))
def stream_pin(path):
    a=path.lstat();need(stat.S_ISREG(a.st_mode)and a.st_nlink==1,'independent archive')
    h=hashlib.sha256();size=0
    with path.open('rb')as f:
        while True:
            raw=f.read(1048576)
            if not raw:break
            h.update(raw);size+=len(raw)
    b=path.lstat();need(identity(a)==identity(b),'archive identity unchanged')
    return dict(bytes=size,sha256=h.hexdigest()),identity(b)
def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'isolated complete predicates')
    OUT.mkdir(parents=True,exist_ok=False);os.umask(0o022);started=time.monotonic()
    report=dict(schema='heptatorch.public3845.complete-local-git-object-preparation.v1',status='RUNNING',
        repository=str(REPO),output=str(OUT),prefix=PREFIX,parent=PARENT,
        remote_refs_changed=False,main_changed=False,worktree_changed=False,remote_push_performed=False,
        native_executed=False,Torch_executed=False,physical_identity_transfer_granted=False)
    commands=[];records=[]
    env=dict(os.environ,GIT_INDEX_FILE=str(OUT/'isolated.index'),GIT_AUTHOR_NAME='HeptaTorch Archive',
        GIT_AUTHOR_EMAIL='archive@heptatorch.invalid',GIT_COMMITTER_NAME='HeptaTorch Archive',
        GIT_COMMITTER_EMAIL='archive@heptatorch.invalid')
    def git(args,data=None):
        allowed={'rev-parse','ls-tree','read-tree','hash-object','update-index','write-tree','commit-tree','cat-file','diff-tree'}
        need(args and args[0]in allowed,'only fixed local object/index Git commands')
        argv=['/usr/bin/git','-C',str(REPO),*args]
        p=subprocess.run(argv,input=data,stdout=subprocess.PIPE,stderr=subprocess.PIPE,env=env,timeout=60,check=False)
        commands.append(dict(argv=argv,exit_code=p.returncode,stdout=pin(p.stdout),stderr=pin(p.stderr)))
        need(p.returncode==0 and p.stderr==b'','clean local Git command '+args[0])
        return p.stdout
    try:
        interpreter=Path(sys.executable).resolve(strict=True)
        need(interpreter==Path('/usr/bin/python3.12')and sys.version_info[:2]==(3,12),'explicit archive-only successor interpreter')
        py,pyrecord=read(interpreter,dict(bytes=8014048,sha256='665275d9e92ca17f6d04903b20c235ff1071d121c0a920ce1e08b6f234c7091a'))
        need(pyrecord['mode']==0o755,'actual successor interpreter mode')
        report['actual_interpreter']=dict(pyrecord,version=sys.version)
        raw,_=read(ROOT/'publish-files.json',LIST);listing=json.loads(raw)
        need(listing['root']==str(ROOT)and len(listing['files'])==209,'all 209 original publication members')
        mr,_=read(ROOT/'archive-manifest.json',MANIFEST);m=json.loads(mr)
        vr,_=read(ROOT/'verification.json',VERIFICATION);v=json.loads(vr)
        ir,irecord=read(ROOT/'archive-index.json',INDEX);idx=json.loads(ir)
        need(m['archive']==v['archive']==ARCHIVE and m['index']==v['index']==INDEX and
             m['verification']==VERIFICATION and m['original_files']==idx['file_count']==v['files']==8369,
             'all complete archive identities and populations')
        need(v['status']=='PASS_ALL_ORIGINAL_BYTES_MODES_AND_COMPLETE_XZ_TAR_READBACK'and
             v['xz_single_stream_CRC64_EOF_no_trailing_bytes']is True and v['all_tar_member_bytes_checked']is True and
             v['all_original_bytes_modes_and_identities_unchanged']is True and
             v['native_replayed_by_this_archiver']is False and v['Torch_executed']is False,
             'complete original actual archive verification')
        need(len(idx['files'])==8369 and sum(r['bytes']for r in idx['files'])==idx['total_original_bytes']==2380461788 and
             len(idx['contents'])==idx['unique_content_count']==1599 and
             sum(r['bytes']for r in idx['contents'].values())==idx['unique_content_bytes']==753580652,
             'all original bytes and complete deduplication census')
        names=set();paths=set()
        for row in idx['files']:
            safe(row['record_path'])
            need(row['record_path']not in names and row['original_path']not in paths,'complete unique original names')
            names.add(row['record_path']);paths.add(row['original_path'])
            need(row['content']=='content/'+row['sha256']and idx['contents'][row['sha256']]=={k:row[k]for k in('bytes','sha256')}
                 and type(row['mode'])is int and 0<=row['mode']<=0o777 and len(row['physical_identity'])==7,
                 'complete original bytes/mode/physical ledger')
        partnames=[r['path']for r in m['parts']]
        need(partnames==['archive-part-%04d.b64'%i for i in range(197)],'all 197 compressed parts')
        iparts=sorted(n for n in listing['files']if n.startswith('index-part-'))
        need(iparts==['index-part-%04d.b64'%i for i in range(10)]and
             set(listing['files'])==set(partnames+iparts+['archive-manifest.json','verification.json']),
             'closed complete publication member population')
        ah=hashlib.sha256();asize=0;index_parts=[]
        for name,want in sorted(listing['files'].items()):
            b,rec=read(ROOT/safe(name),want)
            need(want['mode']=='100644'and blob(b)==want['git_blob']and len(b)<=1048576,
                 'every complete Git blob and declared mode')
            rec.update(relative_path=name,git_mode=want['mode'],git_blob=want['git_blob']);records.append(rec)
            if name in partnames:
                p=m['parts'][int(name.split('-')[-1].split('.')[0])]
                need(pin(b)==p['encoded']and b.endswith(b'\n'),'whole encoded compressed part')
                data=base64.b64decode(b[:-1],validate=True)
                need(base64.b64encode(data)+b'\n'==b and pin(data)==p['raw'],'whole canonical decoded compressed part')
                ah.update(data);asize+=len(data)
            elif name in iparts:
                need(b.endswith(b'\n'),'complete index part final newline');data=base64.b64decode(b[:-1],validate=True)
                need(base64.b64encode(data)+b'\n'==b,'canonical complete index part');index_parts.append(data)
        need(dict(bytes=asize,sha256=ah.hexdigest())==ARCHIVE and b''.join(index_parts)==ir,'all reconstructed original bytes')
        archive=ROOT/'complete-originals.tar.xz';ap,apident=stream_pin(archive);need(ap==ARCHIVE,'whole original compressed file')
        decoder=lzma.LZMADecompressor(format=lzma.FORMAT_XZ);expanded=0
        with archive.open('rb')as f:
            while True:
                b=f.read(65536)
                if not b:break
                need(not decoder.eof,'no second XZ stream')
                expanded+=len(decoder.decompress(b,max_length=65536))
                while not decoder.needs_input and not decoder.eof:
                    expanded+=len(decoder.decompress(b'',max_length=65536))
                    need(expanded<=v['uncompressed_tar_bytes'],'bounded original expanded archive')
                if decoder.eof:need(not decoder.unused_data and f.read()==b'','single complete original XZ stream')
        need(decoder.eof and not decoder.unused_data and decoder.check==lzma.CHECK_CRC64 and
             expanded==v['uncompressed_tar_bytes'],'full CRC64 EOF and original expanded size')
        expected=['archive-index.json']+['content/'+k for k in sorted(idx['contents'])];seen=[]
        with tarfile.open(archive,'r|xz')as tf:
            for member in tf:
                need(len(seen)<len(expected)and member.name==expected[len(seen)]and member.isfile()and
                     member.mode==0o644 and member.uid==member.gid==member.mtime==0 and
                     member.uname==member.gname==''and not member.pax_headers,'exact original tar header and order')
                h=hashlib.sha256();size=0;memberstream=tf.extractfile(member)
                while True:
                    b=memberstream.read(65536)
                    if not b:break
                    h.update(b);size+=len(b)
                need(size==member.size,'complete original member body')
                want=INDEX if member.name=='archive-index.json'else idx['contents'][member.name.split('/')[1]]
                need(dict(bytes=size,sha256=h.hexdigest())==want,'whole original tar member bytes')
                seen.append(member.name)
        need(seen==expected,'all 1600 complete tar members')
        need(stream_pin(archive)==(ARCHIVE,apident),'whole original archive unchanged after complete decompression')
        need(git(['rev-parse','HEAD']).decode().strip()==PARENT,'exact unchanged detached parent')
        need(git(['ls-tree','-r','--name-only',PARENT,'--',PREFIX])==b'','new independent archive namespace')
        git(['read-tree',PARENT]);rows=[]
        for record in records:
            name=record['relative_path'];b,now=read(ROOT/name,record)
            need(now['physical_identity']==record['physical_identity']and now['mode']==record['mode'],
                 'whole original publication input and identity unchanged before Git')
            got=git(['hash-object','-w','--stdin'],b).decode().strip();need(got==record['git_blob'],'complete local Git blob identity')
            path=PREFIX+name;git(['update-index','--add','--cacheinfo','100644,'+got+','+path])
            rows.append(dict(path=path,bytes=len(b),sha256=pin(b)['sha256'],git_blob=got,mode='100644',
                             original_publication_mode=record['mode'],original_publication_physical_identity=record['physical_identity']))
        publication=enc(dict(schema='heptatorch.immutable-publication-manifest.v1',
            scope='all_public3845_complete_original_archive_members_only_no_qualification_transfer',files=rows))
        (OUT/'publication-manifest.json').write_bytes(publication);ppath=PREFIX+'publication-manifest.json'
        pblob=git(['hash-object','-w','--stdin'],publication).decode().strip();need(pblob==blob(publication),'whole publication manifest blob')
        git(['update-index','--add','--cacheinfo','100644,'+pblob+','+ppath])
        tree=git(['write-tree','--missing-ok']).decode().strip();need(re.fullmatch('[0-9a-f]{40}',tree),'exact new tree')
        commit=git(['commit-tree',tree,'-p',PARENT,'-F','-'],
            b'Archive complete public3845 originals without rerunning native or Torch\n').decode().strip()
        need(re.fullmatch('[0-9a-f]{40}',commit),'exact local unreferenced commit')
        expected_paths=sorted([r['path']for r in rows]+[ppath])
        changed=git(['diff-tree','--no-commit-id','--name-only','-r',PARENT,commit]).decode().splitlines()
        need(changed==expected_paths,'complete diff contains only new archive files')
        readbacks=[]
        for r in rows+[dict(path=ppath,**pin(publication),git_blob=pblob,mode='100644')]:
            b=git(['cat-file','blob',r['git_blob']]);need(pin(b)=={k:r[k]for k in('bytes','sha256')}and blob(b)==r['git_blob'],
                 'each complete new local Git blob read back')
            readbacks.append({k:r[k]for k in('path','bytes','sha256','git_blob','mode')})
        need(git(['rev-parse','HEAD']).decode().strip()==PARENT,'shared checkout HEAD unchanged')
        report.update(status='PASS_ALL_ORIGINAL_ARCHIVE_BYTES_MODES_AND_LOCAL_UNREFERENCED_GIT_OBJECTS',
            commit=commit,tree=tree,archive=ARCHIVE,index=INDEX,source_verification=VERIFICATION,
            original_files=8369,total_original_bytes=2380461788,unique_contents=1599,unique_content_bytes=753580652,
            complete_tar_members=len(seen),complete_xz_CRC64_EOF=True,uncompressed_tar_bytes=expanded,
            publication_members=209,full_new_blob_readbacks=len(readbacks),readbacks=readbacks,
            publication_manifest=dict(path=ppath,**pin(publication),git_blob=pblob),original_publication_files=records,
            original_index_physical=irecord,remote_Git_archive_publication_complete=False)
    except BaseException:report.update(status='FAIL',error=traceback.format_exc())
    report.update(git_commands=commands,elapsed_seconds=time.monotonic()-started)
    (OUT/'report.json').write_bytes(enc(report))
    print(json.dumps({k:report.get(k)for k in('status','commit','tree','original_files','publication_members','full_new_blob_readbacks','publication_manifest','error')},sort_keys=True),flush=True)
    return 0 if report['status'].startswith('PASS_')else 1
if __name__=='__main__':raise SystemExit(main())
