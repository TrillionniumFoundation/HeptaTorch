import fcntl,gzip,hashlib,importlib.util,json,os,stat,sys
from pathlib import Path
ROOT=Path('/data/heptatorch-fixed215-r33-gh-transport-v4/nd192-reference-generation3-v1');EXPECTED={'generation-intent.json': {'bytes': 13812, 'sha256': '0b8677ee2f0de750acc0d34bb22032840eeeeedeef3cd6c8158dd206912c1562'}, 'original-eleven-request-intent.json': {'bytes': 7169, 'sha256': '101c24fc1fdbc0679d62d08763d5f7e5aec420c0f259af304e70d49e19ec8f49'}, 'original-eleven-v1/report.json': {'bytes': 10091, 'sha256': 'e0844f03cc4132126b89c9503032523a53c6725bd423957fcfa61cb7165fca09'}, 'original-eleven-v1/process/runner.stderr': {'bytes': 0, 'sha256': 'e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855'}, 'original-eleven-v1/process/runner.stdout': {'bytes': 121, 'sha256': '36b7702c196734b77418112804bb3f6c7c06f57ef146078fecdfa6be5544415c'}, 'original-eleven-v1/process/request-intent.json': {'bytes': 732, 'sha256': 'e30e1f2a4aa413afd3737ba882b1f14f88d2e3c7fb892dbdae5473b4d98b0f74'}, 'original-eleven-v1/process/runner.json': {'bytes': 1410, 'sha256': 'c613848f53f680a858586731bdaa72398e6f0d80b25e4c5f79d335f8c7bf4fdb'}, 'original-eleven-v1/actual-provenance/report.json': {'bytes': 17770, 'sha256': '2ad506af558fed18156f5afb40c095715f9da6e753e019eb66979eb4e991effb'}, 'environment-v1/environment.json': {'bytes': 1837, 'sha256': 'b239fe224759fa0ebd8c2974e856ef0810df6f146a3af00b0aaee3310265d241'}, 'environment-v1/restoration-report.json': {'bytes': 291261, 'sha256': '8d9fd4ab82902e4368e5c172ea424663573278804fa1eb6e83bc834de5ea6161'}, 'environment-v1/initial-complete-custody.json': {'bytes': 13179663, 'sha256': 'e0cab6b08b685fad20f5fbef43b322cc75b05c579b08617daa087b80d468a8ea'}, 'original-eleven-v1/complete-private-before.json': {'bytes': 13179663, 'sha256': 'e0cab6b08b685fad20f5fbef43b322cc75b05c579b08617daa087b80d468a8ea'}, 'original-eleven-v1/complete-private-after.json': {'bytes': 13179663, 'sha256': 'e0cab6b08b685fad20f5fbef43b322cc75b05c579b08617daa087b80d468a8ea'}};OUTPUT=ROOT/'complete-readback-v1'
def need(ok,message):
    if not ok:raise ValueError(message)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def read(path):
    before=path.lstat();need(stat.S_ISREG(before.st_mode) and before.st_nlink==1 and not path.is_symlink(),'ordinary single-link full original')
    raw=path.read_bytes();after=path.lstat();keys=('st_dev','st_ino','st_size','st_mode','st_mtime_ns','st_ctime_ns')
    need(len(raw)==before.st_size and all(getattr(before,k)==getattr(after,k) for k in keys),'complete original stable through EOF')
    return raw,dict(path=str(path),**pin(raw),mode=stat.S_IMODE(after.st_mode),nlink=after.st_nlink,identity=[getattr(after,k) for k in keys])
need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'isolated complete readback')
need(ROOT.resolve(strict=True)==ROOT and not OUTPUT.exists() and not OUTPUT.is_symlink(),'fresh immutable readback output')
fixed=Path('/data/heptatorch-fixed215-r33-gh-transport-v4/fixed_torch_ci_v2')
raw,_=read(fixed/'common.py');need(pin(raw)==dict(bytes=4977,sha256='a2ae30cea112c9baa8678aaf970ca01d63e11b7255e885ff4c8958c75c10b471'),'whole unchanged original common')
spec=importlib.util.spec_from_file_location('generation3_readback_original_common',fixed/'common.py');C=importlib.util.module_from_spec(spec);spec.loader.exec_module(C)
sources=C.source_manifest(fixed,'39455c849a15f0243d0eb57e243aca076d751ef2ca80544c73a4fc3328827c46')
lock_path=ROOT/'environment-v1/private/strict-oracle.lock';lock_before=C.identity(lock_path)
with lock_path.open('rb') as lock:
    fcntl.flock(lock,fcntl.LOCK_SH)
    files=[];objects={};raw_objects={}
    for relative,want in sorted(EXPECTED.items()):
        raw,row=read(ROOT/relative);need(pin(raw)==want,'complete caller-fixed original '+relative)
        key=row['sha256']
        if key in raw_objects:need(raw_objects[key]==raw,'entire deduplicated original bytes equal')
        else:raw_objects[key]=raw;objects[key]=dict(bytes=len(raw),content=raw.decode('utf-8'))
        files.append(dict(name=relative,**row,object=key))
    execution_raw,execution=read(ROOT/'environment-v1/gh-execution-report.json')
    executed=json.loads(execution_raw)
    need(executed['status']=='PASS_COMPLETE17467_12567_GH_RESTORATION_AND_INITIAL_PURE_CUSTODY' and executed['original_eleven_reference_predicates_executed'] is False and executed['actual_fixed_Torch_numerical_reference_executed'] is False,'complete original actual restoration coordinator scope')
    key=execution['sha256'];raw_objects[key]=execution_raw;objects[key]=dict(bytes=len(execution_raw),content=execution_raw.decode());files.append(dict(name='environment-v1/gh-execution-report.json',**execution,object=key))
    restore=json.loads(raw_objects[EXPECTED['environment-v1/restoration-report.json']['sha256']]);need(len(restore['complete_source_inputs'])==499,'all499 exact original restoration sources')
    C.unchanged(restore['complete_source_inputs']);C.unchanged(sources)
    for row in files:
        raw,current=read(Path(row['path']));need(current=={k:v for k,v in row.items() if k not in ('name','object')} and raw==raw_objects[row['object']],'complete final reread of every physical original')
    need(C.identity(lock_path)==lock_before,'original shared lock identity unchanged')
payload=(json.dumps(dict(schema='heptatorch.complete-original-records-content-addressed.v1',files=files,objects=objects,lossless_whole_originals=True,old_physical_records_modified=False),sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
need(len(payload)<=33554432,'bounded full single-member readback payload')
compressed=gzip.compress(payload,mtime=0);need(gzip.decompress(compressed)==payload,'complete archive round trip')
OUTPUT.mkdir()
archive=OUTPUT/'complete-original-records.json.gz'
with archive.open('xb') as stream:stream.write(compressed)
need(read(archive)[0]==compressed,'entire actual archive reread')
report=dict(schema='heptatorch.ND192.generation3.complete-readback.v1',status='PASS_COMPLETE_ORIGINAL_RECORDS_ARCHIVED',files=[{k:v for k,v in row.items() if k!='content'} for row in files],unique_objects=len(objects),gzip=pin(compressed),raw=pin(payload),source_root=str(ROOT),all499_original_source_identities_reverified=True,complete_original_eleven_reports_preserved=True,original_reports_modified=False,mathematical_reference_recollected=False,native_executed=False,Torch_executed=False,numerical_qualification_granted=False)
C.save(OUTPUT/'report.json',report)
print(json.dumps(dict(status=report['status'],files=len(files),unique_objects=len(objects),gzip=report['gzip'],raw=report['raw'],report=pin(read(OUTPUT/'report.json')[0])),sort_keys=True),flush=True)
