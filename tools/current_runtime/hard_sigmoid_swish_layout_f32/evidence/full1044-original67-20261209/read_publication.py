#!/usr/bin/env python3
"""Verify the complete selected Hard evidence publication without running numerical code."""
import argparse,base64,hashlib,importlib.util,json,lzma,os,stat,tarfile,tempfile
from pathlib import Path,PurePosixPath
READER_SHA='42065b4fcdd132b592fdf226ebb940931ee46cdfa96a147920e3e515d07224a4'
def need(v,m):
    if not v:raise ValueError(m)
def sha(b):return hashlib.sha256(b).hexdigest()
def blob(b):return hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()
def unique(pairs):
    result={}
    for k,v in pairs:
        need(k not in result,'duplicate JSON key');result[k]=v
    return result
def parse(b):return json.loads(b,object_pairs_hook=unique)
def safe(name):
    p=PurePosixPath(name)
    need(str(p)==name and not p.is_absolute() and '..' not in p.parts and name!='.','safe relative file name')
    return p
def read(root,name):
    safe(name);p=root/name
    need(p.resolve(strict=True)==p,'no symlink in publication path')
    s=p.lstat();need(stat.S_ISREG(s.st_mode) and s.st_nlink==1,'regular single-link publication file')
    b=p.read_bytes();t=p.lstat()
    need((s.st_dev,s.st_ino,s.st_mode,s.st_size,s.st_mtime_ns,s.st_ctime_ns)==(t.st_dev,t.st_ino,t.st_mode,t.st_size,t.st_mtime_ns,t.st_ctime_ns),'unchanged publication file')
    return b
def verify(root,expected):
    root=root.resolve(strict=True)
    raw=read(root,'publication.json');need(sha(raw)==expected,'externally pinned complete publication manifest')
    pub=parse(raw);need(pub['schema']=='heptatorch.hard1044-compact-publication.v1','publication schema')
    seen={}
    for name,row in pub['files'].items():
        b=read(root,name)
        need(len(b)==row['bytes'] and sha(b)==row['sha256'] and blob(b)==row['git_blob_sha1'],'complete publication bytes: '+name)
        need(row['git_mode']=='100644','ordinary public Git blob mode')
        seen[name]=b
    actual=set()
    for p in root.rglob('*'):
        need(not p.is_symlink(),'no undeclared symlink')
        if p.is_file():actual.add(p.relative_to(root).as_posix())
        else:need(p.is_dir(),'only files and directories')
    need(actual==set(pub['files'])|{'publication.json'},'all and only publication files')
    index=parse(seen['archive.json'])
    need(index['schema']=='heptatorch.complete-selected-archive-parts.v1','part schema')
    need([r['path'] for r in index['parts']]==['parts/selected.tar.xz.b64.part-%04d'%i for i in range(len(index['parts']))],'complete ordered parts')
    with tempfile.TemporaryDirectory(prefix='hard1044-compact-') as td:
        archive=Path(td)/'selected.tar.xz';h=hashlib.sha256();total=0
        with archive.open('xb') as stream:
            for row in index['parts']:
                encoded=seen[row['path']]
                need(len(encoded)==row['encoded_bytes'] and sha(encoded)==row['encoded_sha256'],'part encoded bytes')
                b=base64.b64decode(encoded,validate=True)
                need(base64.b64encode(b)==encoded,'canonical complete Base64')
                need(len(b)==row['bytes'] and sha(b)==row['sha256'],'part decoded bytes')
                h.update(b);total+=len(b);stream.write(b)
        need(total==index['archive_bytes'] and h.hexdigest()==index['archive_sha256'],'whole exact archive identity')
        code=seen['verify_archive.py'];need(sha(code)==READER_SHA,'unchanged independently reviewed streaming archive reader')
        spec=importlib.util.spec_from_file_location('hard_compact_pinned_reader',root/'verify_archive.py')
        mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod)
        verified=mod.verify(archive,index['archive_sha256'])
        need(verified['manifest_sha256']==index['manifest_sha256'],'full selected original-file manifest')
        need(verified['bound_inputs']==0,'compact selection is not the full external input closure')
        with tarfile.open(archive,'r:xz') as tf:
            mraw=tf.extractfile('MANIFEST.json').read()
            need(sha(mraw)==index['manifest_sha256'],'original complete member manifest bytes')
            manifest=parse(mraw);roles={row['role']:(name,row) for name,row in manifest['members'].items()}
            records={}
            for role,pin in index['anchors'].items():
                need(role in roles,'all exact primary roles')
                name,row=roles[role]
                need(row['bytes']==pin['bytes'] and row['sha256']==pin['sha256'] and row['source_path']==pin['source_path'],'primary source path and complete identity')
                if role in ('extra/live-report','extra/replay-report','extra/old-prefix-report','extra/live-ci','extra/live-process','extra/old-process'):
                    b=tf.extractfile(name).read();need(sha(b)==pin['sha256'],'complete primary bytes');records[role]=parse(b)
        live=records['extra/live-report'];replay=records['extra/replay-report'];old=records['extra/old-prefix-report']
        need(live['status']=='PASS' and live['cases']==1044 and live['backward_cases']==814,'preserve actual original live scope')
        need(replay['status']=='PASS_FULL_ORIGINAL_PREDICATE_REPLAY' and replay['original_asserts_replayed']==67 and replay['original_controls']==38 and replay['expected_entities_byte_equal']==2935,'preserve actual independent original predicate replay scope')
        need(replay['entire_report_field_and_byte_equal'] and replay['complete_cases_file_byte_equal'] and replay['native_or_Torch_or_compiler_executed'] is False,'actual replay boundary')
        need(replay['actual_report_sha256']==index['anchors']['extra/live-report']['sha256'],'replay binds the full actual original report')
        need(old['status']=='PASS_FAILED_PREFIX_INTEGRITY_ONLY','old failure remains a failure prefix')
        need(records['extra/live-process']['exit_code']==0 and records['extra/old-process']['exit_code']==1,'preserve real successful and failed child exits')
    for name,b in seen.items():need(read(root,name)==b,'all published inputs unchanged')
    need(read(root,'publication.json')==raw,'publication manifest unchanged')
    return dict(schema='heptatorch.hard1044-compact-publication-readback.v1',
        status='PASS_COMPLETE_SELECTED_RECORD_SERIALIZATION',publication_manifest_sha256=expected,
        public_files=len(pub['files'])+1,public_bytes=len(raw)+sum(len(b) for b in seen.values()),
        original_files=verified['original_files'],original_bytes=verified['original_bytes'],
        archive_sha256=index['archive_sha256'],archive_bytes=index['archive_bytes'],
        complete_single_XZ_EOF=True,complete_USTAR_EOF=True,all_selected_original_bytes_verified=True,
        full_report_and_cases_and_capture_manifest_included=True,original_failed_prefix_preserved=True,
        actual_live_cases=1044,actual_live_backward_cases=814,actual_separate_predicate_replay_asserts=67,
        actual_separate_predicate_replay_controls=38,actual_separate_expected_entities=2935,
        native_or_Torch_or_compiler_executed=False,numerical_predicates_replayed_by_this_reader=False,
        complete_external_bound_input_closure_embedded=False,all_raw_Owner_Tensor_expected_bodies_embedded=False,
        shared_official_wheel_and_installed_library_bodies_embedded=False,
        scope=pub['scope'],all_public_inputs_unchanged=True)
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--directory',type=Path,required=True)
    p.add_argument('--expected-manifest-sha256',required=True);p.add_argument('--output',type=Path,required=True)
    a=p.parse_args();result=verify(a.directory,a.expected_manifest_sha256)
    with a.output.open('x') as f:f.write(json.dumps(result,sort_keys=True,indent=2)+'\n')
    print(json.dumps(result,sort_keys=True),flush=True)
if __name__=='__main__':main()
