#!/usr/bin/env python3
"""Read complete existing results and preserve a selected immutable evidence archive."""
import gzip,hashlib,io,json,os,stat,sys,tarfile,time
from pathlib import Path

OUT=Path('/tmp/HeptaTorch-I64-full35-six-and-continuation-readback-v1')
SIX=Path('/tmp/HeptaTorch-I64-full35-six-original-tools-v5')
RUNTIME=Path('/tmp/HeptaTorch-cpython31216-full35-runtime-v1')
CANDIDATE=Path('/tmp/HeptaTorch-I64-full35-consumer-prepared-v7/candidate')
ADMISSION=CANDIDATE/'tools/current_runtime/successor_admission'

def need(value,message):
    if not value:raise ValueError('complete selected source/result custody: '+message)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def encode(value):return (json.dumps(value,indent=2,sort_keys=True,allow_nan=False)+'\n').encode()
def physical(path):
    before=path.lstat();need(path.resolve(strict=True)==path and stat.S_ISREG(before.st_mode) and before.st_nlink==1,'literal single-link regular source')
    raw=path.read_bytes();after=path.lstat()
    names=('st_dev','st_ino','st_mode','st_size','st_mtime_ns','st_ctime_ns','st_nlink')
    need(all(getattr(before,k)==getattr(after,k)for k in names),'whole input physically unchanged')
    return raw,dict(pin(raw),mode=stat.S_IMODE(after.st_mode),physical={k:getattr(after,k)for k in names})
def save(path,raw,mode=0o644):
    need(not path.exists() and path.resolve()==path,'fresh normalized artifact')
    with path.open('xb')as stream:stream.write(raw);stream.flush();os.fsync(stream.fileno())
    path.chmod(mode);need(path.read_bytes()==raw,'whole artifact independent readback')
def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'unoptimized isolated pure reader')
    need(not OUT.exists() and OUT.resolve()==OUT,'fresh output root')
    os.umask(0o022);OUT.mkdir()
    specs={
      'six/complete-report.json':(SIX/'report.json',(676253,'236cf0d0bed507fe50f062a8225d3b3b89ae2a6835a2cae4f7006c4aae2a6e8e')),
      'runtime/complete-report.json':(RUNTIME/'report.json',(496942,'800402d71472e7343dcb4c3e0e85e52f26302fb4dc4f34db0cd999b7979b075b')),
      'runtime/original-primary-manifest.json':(RUNTIME/'original-primary-manifest.json',(981554,'daf98909d663f62ece7c428903bf8400a0b9829d9ce6f4a1b12725b5d7557d2a')),
      'runtime/exact-runtime-smoke.stdout':(RUNTIME/'exact-runtime-smoke.stdout',(47541,'735daf94163bd0a4b076cc5b48453b4772f9851af507e1cf6bf027252ae3ca0a')),
      'runtime/exact-runtime-smoke.stderr':(RUNTIME/'exact-runtime-smoke.stderr',(0,'e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855')),
      'runtime/exact-runtime-smoke.process.json':(RUNTIME/'exact-runtime-smoke.process.json',None),
      'candidate/run-config.json':(ADMISSION/'run-config.json',(110895,'c4c1613369687ab504b671c122ab6929beb23b95f127f2ce35183443fdc1c579')),
      'candidate/derivations.json':(ADMISSION/'derivations.json',None),
      'candidate/actual-profile.json':(ADMISSION/'actual-profile.json',None),
      'candidate/original-inputs.json':(ADMISSION/'original-inputs.json',None),
      'candidate/preparation.json':(CANDIDATE.parent/'preparation.json',(1931423,'cb86e60c6e830e8beb9307ff4dad3727260e9f5e005b21c0db873f2a4e26942f')),
      'six/native-build.json':(SIX/'tools/build.json',None),
      'six/stage-request.json':(SIX/'stages/six-original-native-tool-builds/request.json',None),
      'six/stage-runner.json':(SIX/'stages/six-original-native-tool-builds/runner.json',None),
      'six/stage-runner.stdout':(SIX/'stages/six-original-native-tool-builds/runner.stdout',None),
      'six/stage-runner.stderr':(SIX/'stages/six-original-native-tool-builds/runner.stderr',None),
    }
    members={};rows={};started=time.monotonic()
    for name,(path,expected)in specs.items():
        raw,row=physical(path)
        if expected is not None:need((len(raw),hashlib.sha256(raw).hexdigest())==expected,'complete fixed input '+name)
        members[name]=raw;rows[name]=dict(path=str(path),**row)
    six=json.loads(members['six/complete-report.json']);runtime=json.loads(members['runtime/complete-report.json']);config=json.loads(members['candidate/run-config.json'])
    need(six['status']=='PASS_SIX_ORIGINAL_NATIVE_TOOLS_AND_COMPLETE_READBACK_ONLY' and six['all_complete_inputs_unchanged']is True,'whole original six result')
    need(pin(members['six/native-build.json'])==six['build'],'whole six build report named by original reader')
    need(six['complete_readback']['actual_native_processes']==6 and six['complete_readback']['original_entry_deadline_seconds']==30,'original full six reader result')
    for name,key in [('derivations.json','derivations_sha256'),('actual-profile.json','actual_profile_sha256')]:need(pin(members['candidate/'+name])['sha256']==config[key],'whole configured candidate input '+name)
    need(runtime['status']=='PASS_COMPLETE_RUNTIME_COPY_AND_ACTUAL_VERSION_ONLY' and len(runtime['files'])==1012,'whole actual runtime result')
    need(json.loads(members['runtime/exact-runtime-smoke.stdout'])==runtime['actual_runtime'],'whole real runtime stdout')
    need(json.loads(members['runtime/exact-runtime-smoke.process.json'])==runtime['smoke_process'],'whole real runtime process record')
    receipt=json.loads(members['six/stage-runner.json']);need(receipt==six['stages'][0]['receipt'],'whole original six stage process')
    for channel in ('stdout','stderr'):
        raw=members['six/stage-runner.'+channel];need(len(raw)==receipt[channel+'_bytes'] and hashlib.sha256(raw).hexdigest()==receipt[channel+'_sha256'],'complete original six stage stream')
    for name,(path,_)in specs.items():
        raw,row=physical(path);need(raw==members[name] and row=={k:v for k,v in rows[name].items()if k!='path'},'all original result bytes and physical identities unchanged')
    manifest=encode(dict(schema='heptatorch.original-six-runtime-selected-custody.v1',members=rows,selected_complete_files=len(rows),original_numerical_qualification_transferred=False))
    buf=io.BytesIO()
    with tarfile.open(fileobj=buf,mode='w',format=tarfile.PAX_FORMAT)as archive:
        for name,raw in [('archive-manifest.json',manifest),*sorted(members.items())]:
            info=tarfile.TarInfo(name);info.size=len(raw);info.mode=0o644 if name=='archive-manifest.json'else rows[name]['mode'];info.mtime=0;info.uid=info.gid=0;info.uname=info.gname='';archive.addfile(info,io.BytesIO(raw))
    tar_raw=buf.getvalue();compressed=gzip.compress(tar_raw,compresslevel=6,mtime=0)
    save(OUT/'complete-selected-records.tar.gz',compressed)
    need(gzip.decompress((OUT/'complete-selected-records.tar.gz').read_bytes())==tar_raw,'complete archive gzip readback')
    with tarfile.open(fileobj=io.BytesIO(tar_raw),mode='r:')as archive:
        names=archive.getnames();need(len(names)==len(set(names))==len(rows)+1,'whole archive member census without duplicates')
        for info in archive.getmembers():
            need(info.isfile()and not Path(info.name).is_absolute()and '..'not in Path(info.name).parts,'safe full regular member')
            expected=manifest if info.name=='archive-manifest.json'else members[info.name]
            need(archive.extractfile(info).read()==expected,'every full member bytes')
            need(info.mode==(0o644 if info.name=='archive-manifest.json'else rows[info.name]['mode']),'every original member mode')
    supplements={}
    for name,member in [('candidate-config.json.gz','candidate/run-config.json'),('six-complete-report.json.gz','six/complete-report.json')]:
        raw=gzip.compress(members[member],compresslevel=6,mtime=0);save(OUT/name,raw);supplements[name]=dict(pin(raw),raw=pin(members[member]))
    result=dict(schema='heptatorch.original-six-runtime-complete-selected-custody.v1',status='PASS_SELECTED_ALL_FILES_BYTES_MODES_AND_ARCHIVE_READBACK',output=str(OUT),archive=pin(compressed),tar=pin(tar_raw),members=len(rows)+1,source_files=rows,supplements=supplements,all_original_files_unchanged=True,compiler_executed=False,native_application_executed=False,Torch_executed=False,original_numerical_qualification_transferred=False,elapsed_seconds=time.monotonic()-started)
    save(OUT/'report.json',encode(result));print(json.dumps({k:result[k]for k in ('status','archive','tar','members','supplements')},sort_keys=True),flush=True)
if __name__=='__main__':main()
