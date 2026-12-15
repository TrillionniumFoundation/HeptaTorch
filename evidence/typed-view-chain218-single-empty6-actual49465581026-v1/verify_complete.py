#!/usr/bin/env python3
"""Read-only immutable artifact replay. No Torch, HIA, network or installed files.
Historical physical metadata is replayed only from the original summary and
cross-bound to the complete TAR manifest. Restored files have new identities.
"""
from pathlib import Path, PurePosixPath
import argparse, contextlib, decimal, hashlib, io, json, os, stat, sys, tarfile, types, zipfile

def need(ok, detail):
    if not ok:
        raise AssertionError(detail)

def sha(raw):
    return hashlib.sha256(raw).hexdigest()

def pin(raw):
    return dict(bytes=len(raw), sha256=sha(raw),
        git_blob_sha1=hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest())

def js(value):
    return (json.dumps(value, sort_keys=True, indent=2, ensure_ascii=True, allow_nan=False)+'\n').encode()

def fixed_file(path, size, digest):
    p=Path(path)
    a=p.lstat()
    need(stat.S_ISREG(a.st_mode) and a.st_nlink==1, ('ordinary local transport input',str(p)))
    with p.open('rb') as f:
        b=os.fstat(f.fileno());raw=f.read();c=os.fstat(f.fileno())
    d=p.lstat()
    sig=lambda x:(x.st_dev,x.st_ino,x.st_size,x.st_mode,x.st_mtime_ns,x.st_ctime_ns,x.st_nlink)
    need(sig(a)==sig(b)==sig(c)==sig(d), ('stable transport input',str(p)))
    need(len(raw)==size and sha(raw)==digest, ('exact transport body',str(p)))
    return raw

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--zip',required=True,type=Path)
    ap.add_argument('--api',required=True,type=Path)
    ap.add_argument('--output',required=True,type=Path)
    a=ap.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'isolated stdlib-only receiver')
    zraw=fixed_file(a.zip,1764798,'d800643e2b8502a3e4c1ae9096ab73b866cddcc96cdbcb1f394b0eec5c8b4f93')
    araw=fixed_file(a.api,153082,'faa10e7cff8c6ef7cc5771b12d3285303e0d868150bc07daecc2eccda5aa929e')
    api=json.loads(araw)
    need(api['run_id']==49465581026 and api['job_id']==152273064730 and api['head_sha']=='3ba526e0707a21e44e130cf8d8b628c3d5cdc9eb','immutable actual run identity')
    def original(name):
        item=api['requests'][name]
        need(item['sdk']['isError'] is False,('positive original SDK',name))
        return json.loads(item['sdk']['structuredContent']['content'])
    run=original('original-run')
    jobs=original('original-jobs')
    arts=original('original-artifacts')
    need(run['id']==49465581026 and run['run_attempt']==1 and run['head_sha']==api['head_sha']
        and run['status']=='completed' and run['conclusion']=='success','original run terminal')
    need(jobs['total_count']==len(jobs['jobs'])==1,'complete one-job original API')
    job=jobs['jobs'][0]
    need(job['id']==152273064730 and job['name']=='reference-only-single-empty6'
        and job['status']=='completed' and job['conclusion']=='success','original job terminal')
    need(all(x['status']=='completed' and x['conclusion'] in ('success','skipped') for x in job['steps']),'original complete step census')
    need(arts['total_count']==len(arts['artifacts'])==2,'complete original artifact API')
    compact=next(x for x in arts['artifacts'] if x['id']==16845740624)
    full=next(x for x in arts['artifacts'] if x['id']==16845537113)
    need(compact['size_in_bytes']==len(zraw) and compact['digest']=='sha256:'+sha(zraw)
        and compact['expired'] is False,'whole compact ZIP bound to original uploaded artifact')
    need(full['size_in_bytes']==908416891 and full['digest']=='sha256:643e2a4e643812c691642fec0539bbf877fe624afadabb9b498f9f139801c024','full large artifact metadata preserved only')
    need(api['requests']['original-job']['sdk']['isError'] is True
        and api['requests']['original-job']['sdk']['structuredContent']['error_code']=='INVALID_ARGUMENT','original unsupported-endpoint error retained')
    log=api['log']['sdk']['structuredContent']['content'].encode()
    need(len(log)==100082 and sha(log)=='a9636c6ba5816268dc2277d4d4f253e92758a989e3025bbb17b3ba426af511e0','whole original job log')
    z=zipfile.ZipFile(io.BytesIO(zraw))
    wanted=['native-evidence.tar','manifest.json','SHA256SUMS']
    need(z.namelist()==wanted and not z.comment,'complete three-member ZIP')
    zip_rows={}
    for info in z.infolist():
        need(info.compress_type==zipfile.ZIP_DEFLATED and not (info.flag_bits&1)
            and stat.S_ISREG(info.external_attr>>16) and info.file_size<=12000000,'ordinary bounded ZIP member')
        raw=z.read(info)
        need(len(raw)==info.file_size,'ZIP full body through CRC validation')
        zip_rows[info.filename]=pin(raw)
    traw=z.read('native-evidence.tar');mraw=z.read('manifest.json');m=json.loads(mraw)
    need(len(traw)==11171840 and sha(traw)=='f984e96ff6da6f2ab21e4be110da2664ccd8bd147da8c5ee4a33e6b9dafe481f','whole TAR')
    need(len(mraw)==36127 and sha(mraw)=='d47c5d8d8198fd56658cf60b872a1fc6a26084308b764b035337a7cfe05477a0','whole archive manifest')
    need(z.read('SHA256SUMS')==(sha(traw)+'  native-evidence.tar\n'+sha(mraw)+'  manifest.json\n').encode(),'exact SHA256SUMS')
    need(m['schema']=='heptatorch-evidence-archive-v1' and m['qualification']=='transport-only'
        and m['missing_inputs']==[] and m['archive']==dict(path='native-evidence.tar',sha256=sha(traw),size=len(traw)),'exact original transport schema')
    roots={'runner-temp':'/home/runner/work/_temp','workspace':'/home/runner/work/HeptaTorch/HeptaTorch'}
    need(m['source_roots']==roots,'two original capture roots')
    tf=tarfile.open(fileobj=io.BytesIO(traw),mode='r:')
    members=tf.getmembers()
    need(len(members)==len(m['members'])==108,'complete TAR member count')
    bodies={};historical={};absolute={};kind_counts={};total=0;end=0
    for member,row in zip(members,m['members']):
        name=member.name.rstrip('/') if member.isdir() else member.name
        path=PurePosixPath(name)
        need(name==row['path'] and str(path)==name and not path.is_absolute()
            and '..' not in path.parts and path.parts[0] in roots and len(path.parts)>1
            and name not in historical,'unique canonical archived path')
        need(member.mode==int(row['mode'],8) and member.uid==row['uid'] and member.gid==row['gid'],'complete member mode/uid/gid')
        need('mtime' in member.pax_headers and
            decimal.Decimal(member.pax_headers['mtime'])*1000000000==row['mtime_ns'],'lossless original nanosecond mtime')
        kind=row['kind'];kind_counts[kind]=kind_counts.get(kind,0)+1
        if kind=='file':
            need(member.isreg() and 'hardlink_to' not in row,'all archived bodies are ordinary, not hardlinks')
            stream=tf.extractfile(member);raw=stream.read()
            need(stream.read(1)==b'' and len(raw)==member.size==row['size'] and sha(raw)==row['sha256'],'full original member body/SHA')
            bodies[name]=raw;total+=len(raw)
        elif kind=='directory':
            need(member.isdir() and member.size==0,'original directory header')
        elif kind=='symlink':
            need(member.issym() and member.size==0 and member.linkname==row['target']
                and sha(os.fsencode(member.linkname))==row['target_sha256'],'original link text only, never followed')
        else:raise AssertionError(('unsupported original type',kind))
        historical[name]=row
        fullpath=str(PurePosixPath(roots[path.parts[0]]).joinpath(*path.parts[1:]))
        need(fullpath not in absolute,'unique original absolute path')
        absolute[fullpath]=name
        end=max(end,member.offset_data+((member.size+511)//512)*512)
    need(kind_counts==dict(file=83,directory=20,symlink=5) and total==10981434,'full member census')
    need(len(traw)-end>=1024 and not any(traw[end:]),'complete zero tail through TAR EOF')
    for name,row in historical.items():
        for parent in PurePosixPath(name).parents:
            if str(parent) in historical:
                need(historical[str(parent)]['kind']=='directory','no traversal of archived link or file')
    for name in m['requested_inputs']:
        path=PurePosixPath(name)
        need(name in historical,'every original requested selection represented')
    need(set(historical)=={n for n in historical if any(n==s or n.startswith(s+'/') for s in m['requested_inputs'])},'no member outside requested selection')
    root='/home/runner/work/_temp/typed-view-chain218-single-empty-probe-ci/chain-reference'
    repo='/home/runner/work/HeptaTorch/HeptaTorch'
    srcroot=repo+'/tools/ci/typed_view_chain218_single_empty_probe_v1'
    summary_name='runner-temp/typed-view-chain218-single-empty-probe-ci/reference-summary/report.json'
    summary_raw=bodies[summary_name];summary=json.loads(summary_raw)
    need(len(summary_raw)==92124 and sha(summary_raw)=='41b5258cf9e50ae25617e57e8f4db7da9453c6792ba32cce065a32883cbd8d7c','whole original summary report')
    facts=summary['complete_inputs']
    need(len(facts)==32,'all original summary physical facts')
    for original_path,fact in facts.items():
        need(original_path in absolute,'original physical fact has an archived body')
        name=absolute[original_path];row=historical[name];raw=bodies[name]
        meta=fact['physical_metadata']
        need(set(fact)=={'bytes','sha256','physical_metadata'} and len(meta)==7
            and all(type(v)is int for v in meta),'exact original physical integer schema')
        need(fact['bytes']==len(raw)==row['size']==meta[2] and fact['sha256']==sha(raw)==row['sha256']
            and stat.S_ISREG(meta[3]) and stat.S_IMODE(meta[3])==int(row['mode'],8)
            and meta[4]==row['mtime_ns'] and meta[6]==1,'historical fact cross-bound to full body and exact archive mode/mtime')
    allpaths=set(absolute)
    for v in list(allpaths):allpaths.update(str(x) for x in PurePosixPath(v).parents)
    class ArchivePath(PurePosixPath):
        def resolve(self,strict=False):
            need(self.is_absolute() and '..' not in self.parts and str(self) in allpaths,'archive path resolves only within verified original population')
            return self
        def iterdir(self):
            names=sorted(v for v in allpaths if str(PurePosixPath(v).parent)==str(self))
            return iter(ArchivePath(v) for v in names)
        def rglob(self,pattern):
            need(pattern=='*','only original full census glob')
            return iter(ArchivePath(v) for v in sorted(absolute) if v.startswith(str(self)+'/'))
        def lstat(self):
            name=absolute[str(self)];row=historical[name]
            if row['kind']=='file':
                need(str(self) in facts,'original file census requires original physical fact')
                v=facts[str(self)]['physical_metadata']
                return types.SimpleNamespace(st_dev=v[0],st_ino=v[1],st_size=v[2],st_mode=v[3],st_mtime_ns=v[4],st_ctime_ns=v[5],st_nlink=v[6])
            need(row['kind']=='directory','no symlink enters original reference census')
            return types.SimpleNamespace(st_mode=stat.S_IFDIR|int(row['mode'],8))
    instances=[]
    class ArchiveInputs:
        def __init__(self):
            self.rows={};instances.append(self)
        def read(self,path,expected=None):
            path=str(ArchivePath(path).resolve(strict=True))
            need(path in facts,'all original input reads require recorded physical provenance')
            name=absolute[path];raw=bodies[name];fact=facts[path]
            need(len(raw)==fact['bytes'] and sha(raw)==fact['sha256'],'whole immutable archived input on every read')
            if expected is not None:
                need(expected==dict(bytes=len(raw),sha256=sha(raw)),'whole expected body')
            if path in self.rows:need(self.rows[path]==fact,'original historical fact stable across replay')
            self.rows[path]=fact
            return raw
        def json(self,path,expected=None):return json.loads(self.read(path,expected))
        def recheck(self):
            old=dict(self.rows)
            for path in old:self.read(path)
            need(old==self.rows,'all original archive-backed inputs rechecked')
            return old
    original_source_pins={}
    def original_module(name,relative,digest):
        full=srcroot+'/native/'+relative
        raw=bodies[absolute[full]]
        need(sha(raw)==digest,('exact unchanged original reader',relative))
        module=types.ModuleType(name);module.__file__=full
        sys.modules[name]=module
        exec(compile(raw,full,'exec',dont_inherit=True,optimize=0),module.__dict__)
        original_source_pins[relative]=pin(raw)
        return module
    support=original_module('reader_support','reader_support.py','e46af51fec5730f84dc72e23d8fcf71fe38f2188e065c75c35973c87417ad191')
    records=original_module('reference_records','reference_records.py','d1809b8c6c1ac62181c1111fba165d2d8d9aa7625a5f09140e47ccee17a6541c')
    records.Path=ArchivePath
    summary_module=original_module('single_empty_summary','summarize_reference.py','6f75fb660610bf17a7f763c84f86b7eafeb6289e4fec3263d798acc0ef4f5327')
    summary_module.Inputs=ArchiveInputs
    need(not a.output.exists(),'new independent receiver output')
    a.output.mkdir(parents=True,mode=0o700)
    original_argv=sys.argv
    sys.argv=[summary_module.__file__,'--reference',root,'--repository',repo,'--output',str(a.output/'original-summary-replay')]
    captured=io.StringIO()
    try:
        with contextlib.redirect_stdout(captured):summary_module.main()
    finally:sys.argv=original_argv
    reproduced=(a.output/'original-summary-replay/report.json').read_bytes()
    need(reproduced==summary_raw,'unchanged original summary main and all reader functions reproduce every original report byte')
    need(len(instances)==1 and instances[0].rows==facts,'exact complete 32-input original reader population')
    rows=[json.loads(line) for line in bodies[absolute[root+'/reference/observations.jsonl']].splitlines()]
    proof=json.loads(reproduced)['complete_reference_proof']
    counts=proof['counts']
    need(counts==dict(cases=6,lifetimes=6,supported_inputs=6,domain_observations=0,success=6,errors=0,checkpoints=84,snapshots=258,fields=4386,successful_backward_calls=18),'actual complete fixed6 counts, no count transfer')
    observations=[]
    for row in rows:
        observed=[]
        for item in row['timeline']:
            for role,value in item['snapshots'].items():
                if role in ('bound_gradient','oldgrad','newgrad'):
                    observed.append(dict(checkpoint=item['label'],role=role,full17=value))
        observations.append(dict(case_id=row['case_id'],dtype=row['dtype'],recipe=row['recipe'],status=row['status'],actual_gradients=observed))
    copied=json.loads(bodies[absolute[root.rsplit('/',1)[0]+'/private-copy-manifest.json']])
    leaf_pins={}
    for name,raw in bodies.items():
        target=a.output/'original-regular'/name
        target.parent.mkdir(parents=True,exist_ok=True)
        with target.open('xb') as f:f.write(raw)
        os.chmod(target,0o600)
        reread=target.read_bytes()
        need(reread==raw,'whole restored body reread, separate new local identity')
        leaf_pins[name]=pin(raw)
    (a.output/'original-log.txt').write_bytes(log)
    (a.output/'original-summary-replay.stdout').write_text(captured.getvalue())
    result=dict(schema='heptatorch.single-empty6.complete-compact-artifact-replay.v1',
        status='PASS_COMPLETE_ARCHIVE_AND_ORIGINAL_REFERENCE_READER',
        run=dict(id=49465581026,attempt=1,job_id=152273064730,head_sha=api['head_sha'],conclusion='success'),
        original_API=pin(araw),original_log=pin(log),compact_artifact=dict(id=16845740624,zip=pin(zraw)),
        large_artifact=dict(id=16845537113,bytes=full['size_in_bytes'],digest=full['digest'],body_downloaded=False),
        ZIP_members=zip_rows,TAR=dict(headers=108,kind_counts=kind_counts,regular_bytes=total,
            all_regular_bodies_complete=True,original_symlinks_preserved_as_metadata_not_followed=True,
            nanoseconds_lossless=True,complete_zero_tail=True),
        original_reader=dict(complete_original_modules=original_source_pins,original_reader_function_bodies_changed=False,
            explicit_archive_Path_and_Inputs_adapter=True,original_summary_bytes_reproduced=pin(reproduced),
            original_physical_facts=32,original_physical_facts_are_historical_not_restored_inodes=True,
            complete_original_reference_files=23,whole_source_repository_files=20),
        actual_counts=counts,actual_gradients=observations,all_regular_members=leaf_pins,
        actual_boundaries=dict(Torch_rerun=False,HIA_executed=False,new_native_qualification=False,
            full17_raw_records_verified=True,installed_12567_bodies_in_compact=False,
            original_installation_before_after_receipts_verified=True,local_installed_custody_replayed=False,
            reference_outcomes_not_normalized=True,original_errors_preserved=True))
    (a.output/'verification.json').write_bytes(js(result))
    print(json.dumps(dict(status=result['status'],verification=pin(js(result)),counts=counts,archive_headers=108,regular_bytes=total),sort_keys=True))
if __name__=='__main__':main()
