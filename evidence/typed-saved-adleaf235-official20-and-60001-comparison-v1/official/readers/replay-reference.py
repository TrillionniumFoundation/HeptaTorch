#!/usr/bin/env python3
"""Read the fixed original20 compact archive through the unmodified reference reader."""
import hashlib, importlib.util, json, os, stat, sys
from pathlib import Path as RealPath, PurePosixPath
BASE=RealPath(__file__).resolve().parent
TREE=BASE/'compact-readback-v1/regular'
MANIFEST=BASE/'compact-readback-v1/manifest.json'
OUT=BASE/'reference-reader-replay-v1'
LOGICAL_REPO='/home/runner/work/HeptaTorch/HeptaTorch'
LOGICAL_TEMP='/home/runner/work/_temp'
REFERENCE='typed-saved-adleaf228-reference-ci/saved-reference'
def need(ok,why):
    if not ok: raise AssertionError(why)
def pin(raw):
    return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),
      git_blob_sha1=hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest())
def stable(path):
    path=RealPath(path);before=path.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink==1,'regular single link')
    def sig(s): return [s.st_dev,s.st_ino,s.st_size,s.st_mode,s.st_mtime_ns,s.st_ctime_ns,s.st_nlink]
    with path.open('rb') as f:
        need(sig(os.fstat(f.fileno()))==sig(before),'same descriptor')
        raw=f.read();need(sig(os.fstat(f.fileno()))==sig(before),'opened stable through EOF')
    need(sig(path.lstat())==sig(before) and len(raw)==before.st_size,'stable complete local body')
    return raw,sig(before)
mraw,_=stable(MANIFEST)
need(pin(mraw)['sha256']=='6c35b21ceb29e4fe03928677578f0d482e0baa042809a4fc1ea6843f0ad1e9da','original complete manifest')
manifest=json.loads(mraw)
need(manifest['source_roots']=={'runner-temp':LOGICAL_TEMP,'workspace':LOGICAL_REPO},'exact original logical roots')
members={r['path']:r for r in manifest['members']}
need(len(members)==125,'all original archive members')
def mapped(value):
    v=str(value);p=PurePosixPath(v)
    need(p.is_absolute() and '..' not in p.parts and str(p)==v,'ordinary original absolute path')
    for logical,tag in ((LOGICAL_REPO,'workspace'),(LOGICAL_TEMP,'runner-temp')):
        base=PurePosixPath(logical)
        if p==base: return TREE/tag
        if p.is_relative_to(base): return TREE/tag/p.relative_to(base).as_posix()
    raise AssertionError('outside exact original archive roots: '+v)
class ArchivePath:
    def __init__(self,value): self.p=PurePosixPath(str(value))
    def __str__(self): return str(self.p)
    def __fspath__(self): return str(self.p)
    def __truediv__(self,child): return type(self)(self.p/str(child))
    @property
    def parent(self): return type(self)(self.p.parent)
    @property
    def name(self): return self.p.name
    @property
    def parts(self): return self.p.parts
    def as_posix(self): return self.p.as_posix()
    def is_absolute(self): return self.p.is_absolute()
    def relative_to(self,other): return self.p.relative_to(PurePosixPath(str(other)))
    def resolve(self,strict=False):
        q=mapped(self);need(not q.is_symlink(),'no local alias')
        if strict: need(q.exists(),'required archived file or directory exists')
        return self
    def lstat(self): return mapped(self).lstat()
    def iterdir(self):
        q=mapped(self);need(q.is_dir() and not q.is_symlink(),'actual archive directory')
        for p in q.iterdir(): yield self/p.name
    def rglob(self,pattern):
        need(pattern=='*','original finite recursive file census')
        q=mapped(self)
        for p in q.rglob('*'): yield self/p.relative_to(q).as_posix()
READER='tools/ci/typed_saved_adleaf228_reference_v1/reader'
reader_path=TREE/'workspace'/READER/'reference_records.py'
support_path=reader_path.parent/'reader_support.py'
reader_raw,reader_stat=stable(reader_path);support_raw,support_stat=stable(support_path)
need(pin(reader_raw)==dict(bytes=31409,sha256='4891829662ca9fadbb8dc4de097e390c1795f20f6b9c01badb9a9d475fcd66c0',
    git_blob_sha1='308c226071ec319fd3cadd1bf6e12eff5509efa9'),'whole unchanged original reader')
need(pin(support_raw)['sha256']=='e46af51fec5730f84dc72e23d8fcf71fe38f2188e065c75c35973c87417ad191','whole original stable reader helper')
spec=importlib.util.spec_from_file_location('reader_support',support_path)
support=importlib.util.module_from_spec(spec);sys.modules['reader_support']=support
exec(compile(support_raw,str(support_path),'exec',dont_inherit=True,optimize=0),support.__dict__)
spec=importlib.util.spec_from_file_location('original_adleaf235_reader',reader_path)
reader=importlib.util.module_from_spec(spec)
reader.__file__=LOGICAL_REPO+'/'+READER+'/reference_records.py'
exec(compile(reader_raw,reader.__file__,'exec',dont_inherit=True,optimize=0),reader.__dict__)
reader.Path=ArchivePath
class ArchiveInputs:
    def __init__(self):
        self.actual=support.Inputs();self.rows={}
    def read(self,path,expected=None):
        logical=str(path);local=mapped(logical);rel=local.relative_to(TREE).as_posix()
        need(rel in members and members[rel]['kind']=='file','whole declared original regular record')
        original=members[rel]
        need(not local.is_symlink(),'not a restored symbolic link')
        raw=self.actual.read(local,dict(bytes=original['size'],sha256=original['sha256']))
        if expected is not None:
            need(len(raw)==expected['bytes'] and support.sha(raw)==expected['sha256'],'original expected complete body')
        row=dict(original_path=logical,archive_path=rel,original_archive_metadata=original,
                 complete_body=pin(raw),local_input=self.actual.rows[str(local.resolve(strict=True))])
        if logical in self.rows: need(self.rows[logical]==row,'same logical record has stable actual complete bytes')
        self.rows[logical]=row
        return raw
    def json(self,path,expected=None): return json.loads(self.read(path,expected))
    def recheck(self):
        before=dict(self.rows)
        for logical in before:self.read(logical)
        need(before==self.rows,'all original complete records stably re-read')
        self.actual.recheck();return before
need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'isolated no-site record reader')
inputs=ArchiveInputs()
logical_root=ArchivePath(LOGICAL_TEMP+'/'+REFERENCE)
rows,proof=reader.read_all(logical_root,ArchivePath(LOGICAL_REPO),inputs)
need(len(rows)==20 and proof['counts']==dict(cases=20,lifetimes=20,success=20,errors=0,
    checkpoints=670,snapshots=2670,fields=45390,saved_events=200,public_accesses=80,backward_calls=70,gradient_accesses=70),
    'complete original 20 observations and every actual event')
summary_raw=inputs.read(ArchivePath(LOGICAL_TEMP+'/typed-saved-adleaf228-reference-ci/reference-summary/report.json'))
summary=json.loads(summary_raw)
need(summary['schema']=='heptatorch.typed-saved-adleaf228.reference-summary.v1' and
    summary['status']=='PASS_COMPLETE_REFERENCE_OBSERVATIONS' and summary['complete_reference_proof']==proof,
    'whole original summary proof is byte-data equivalent')
need(summary['observation_errors']==summary['terminal_release_failures']==[] and
    summary['Version_normalized'] is False and summary['fields_normalized'] is False and
    summary['HIA_executed'] is False and summary['native_qualification'] is False and
    summary['full_SavedVariable_qualification'] is False,'original finite source boundary')
printed=[]
for row in rows:
    checkpoints=[dict(label=item['label'],actual_roles={
        name:{k:value[k] for k in ('version','shape','strides','numel','storage_offset',
          'storage_bytes','logical_hex','requires_grad','is_leaf','grad_fn','is_view','base_is_none')}
        for name,value in item['snapshots'].items()}) for item in row['timeline']]
    printed.append(dict(case_id=row['case_id'],dtype=row['dtype'],status=row['status'],
      actual_error=row.get('error'),actual_checkpoints=checkpoints,actual_saved_events=row['saved_events'],
      release_order=row['release_order'],actual_public_accesses=row['public_accesses'],
      original_identity=row.get('original_identity'),actual_backward_calls=row['backward_calls'],
      actual_gradient_accesses=row['gradient_accesses'],
      actual_identity_checkpoints=[{k:item[k] for k in ('label','identities','saved_owners',
       'known_public_weak_liveness','storage_expired','gradient_bindings','known_holder_weak_liveness')}
       for item in row['timeline']],final_tensor_weak_liveness=row['final_tensor_weak_liveness'],
      final_holder_weak_liveness=row['final_holder_weak_liveness'],final_storage_expired=row['final_storage_expired']))
need(printed==summary['rows'],'all exact original readable projections, no reconstructed fields substituted')
failures=[r['case_id'] for r in rows if r['status']!='ok' or r['final_storage_expired'] is not True
    or any(r['final_tensor_weak_liveness'].values()) or any(r['final_holder_weak_liveness'].values())]
need(failures==[],'all original public tensors, saved holders and storages released')
observations=inputs.read(logical_root/'reference/observations.jsonl')
need(pin(observations)==dict(bytes=2621637,sha256='d1079eeed12281c769a86b70a4c45b26843518e4f8080935ce5437f4023b5c99',
    git_blob_sha1='2ab4501b670cb1034e51919a70ad9b9877085f36'),'entire same original JSONL as original complete log lines')
all_inputs=inputs.recheck()
need(stable(reader_path)[0]==reader_raw and stable(support_path)[0]==support_raw,'original executable reader bytes unchanged')
need(not OUT.exists(),'fresh replay output')
OUT.mkdir(mode=0o700)
report=dict(schema='heptatorch.saved-adleaf235.original20-archive-reader-replay.v1',
 status='PASS_UNMODIFIED_ORIGINAL20_READER_AND_EXACT_SUMMARY',
 run_id=49524736400,job_id=152473214004,artifact_id=16877146291,
 reader=pin(reader_raw),reader_support=pin(support_raw),manifest=pin(mraw),
 observations=pin(observations),original_summary=pin(summary_raw),counts=proof['counts'],
 complete_original_reference_proof=proof,complete_new_local_inputs=all_inputs,
 original_complete_summary_proof_equal=True,all_twenty_readable_original_rows_equal=True,
 all_final_lifetime_failures=failures,original_records_rewritten=False,
 adapter='Only reader.Path/Inputs map two fixed original archived roots to independently hashed local bodies. Original source code, argv, original report paths and all assertions are unchanged.',
 original_artifact_physical_metadata_is_not_local_metadata=True,
 original_12567_installation_reports_and_processes_rebound=True,
 wheel_and_private_installed_bodies_locally_recovered=False,
 original_four_processes_read_only=True,Torch_executed=False,native_executed=False,
 actual_native_vs_Torch_comparison=False)
def save(name,raw):
    fd=os.open(OUT/name,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,0o600)
    with os.fdopen(fd,'wb') as f:f.write(raw);f.flush();os.fsync(f.fileno())
    need((OUT/name).read_bytes()==raw,'new result whole readback')
raw=(json.dumps(report,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
save('replay-result.json',raw)
save('complete-original-proof.json',(json.dumps(proof,sort_keys=True,indent=2,allow_nan=False)+'\n').encode())
print(json.dumps(dict(status=report['status'],counts=proof['counts'],inputs=len(all_inputs),report=pin(raw),
 original_native_executed=False,original_Torch_executed=False,private_installed_bodies_recovered=False),sort_keys=True))
