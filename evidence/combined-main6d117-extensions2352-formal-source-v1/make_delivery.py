#!/usr/bin/env python3
"""Freeze complete source-only evidence, without running product or network code."""
import argparse,base64,difflib,hashlib,json,os,stat,zlib
from pathlib import Path,PurePosixPath

NEW='tools/ci/combined_main6d117_extensions2352_cold_v1'
WORKFLOW='.github/workflows/combined-main6d117-extensions2352-source-cold.yml'
ROOT_FILES=(
 'recover_sources.py','source-recovery.json','original-source-master.json',
 'generate_formal.py','generate_formal-v1.py','policy-template.py',
 'generator-v1-v2-inverse.json','run_source_checks.py','run_source_checks_v2.py',
 'source-launcher-v1-v2-inverse.json','check_formal.py','static-result-v1.json',
 'source-checks-original-sdks.json','yaml-result-v2.json','publish-bodies-plan.json',
 'make_delivery.py','parents/assemble_complete.py',
)
DIRS=('repository','parents','original-partition','generated-v2',
      'actual-source-v1','actual-source-v2','durable-tool-sdks')

def need(ok,why):
    if not ok:raise AssertionError(why)
def pin(raw):
    return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),
      git_blob_sha1=hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest())
def jb(obj):return (json.dumps(obj,sort_keys=True,indent=2,allow_nan=False,ensure_ascii=False)+'\n').encode()
def compact(obj):return (json.dumps(obj,sort_keys=True,separators=(',',':'),allow_nan=False,ensure_ascii=False)+'\n').encode()
def read(path):
    a=path.lstat();need(stat.S_ISREG(a.st_mode) and not path.is_symlink(),('regular source',str(path)))
    keys=('st_dev','st_ino','st_mode','st_size','st_mtime_ns','st_ctime_ns','st_nlink')
    with path.open('rb') as f:
        need(all(getattr(os.fstat(f.fileno()),k)==getattr(a,k) for k in keys),'same source descriptor')
        raw=f.read();b=os.fstat(f.fileno())
    c=path.lstat();need(all(getattr(a,k)==getattr(b,k)==getattr(c,k) for k in keys),'source stable throughout read')
    need(len(raw)==a.st_size and stat.S_IMODE(a.st_mode) in (0o600,0o644),'complete bounded source mode')
    raw.decode('utf-8');return raw,stat.S_IMODE(a.st_mode)
def save(path,raw):
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('xb') as f:f.write(raw)
    need(path.read_bytes()==raw,'complete generated readback');return pin(raw)
def file_obj(path):
    raw,mode=read(path);return dict(text=raw.decode(),pin=pin(raw),mode=mode)

def main():
    p=argparse.ArgumentParser();p.add_argument('--root',type=Path,required=True)
    p.add_argument('--output',type=Path,required=True);a=p.parse_args()
    root=a.root.resolve(strict=True);out=a.output
    need(out.is_absolute() and not out.exists(),'new delivery directory');out.mkdir(mode=0o700)
    generation=json.loads(read(root/'generated-v2/formal-generation.json')[0])
    plan=json.loads(read(root/'publish-bodies-plan.json')[0])
    actual_rows=[]
    for i,row in enumerate(plan):
        prefix='main2352Body%02d'%i
        raw,_=read(Path(row['local_path']))
        expected={k:row[k] for k in ('bytes','sha256','git_blob_sha1')}
        need(pin(raw)==expected,'published original source unchanged')
        create=json.loads(read(root/'durable-tool-sdks'/f'{prefix}.create.json')[0])
        fetch=json.loads(read(root/'durable-tool-sdks'/f'{prefix}.read.json')[0])
        receipt=json.loads(read(root/'durable-tool-sdks'/f'{prefix}.pin.json')[0])
        need(not create.get('isError') and create['structuredContent']['sha']==expected['git_blob_sha1'],'actual create ACK')
        need(not fetch.get('isError') and fetch['structuredContent']['content'].encode()==raw and receipt==expected,'actual complete SDK fetch')
        actual_rows.append(dict(path=row['path'],**expected,actual_created=True,complete_readback=True))
    need(len(actual_rows)==19,'all19 complete original object receipts')
    manifest=actual_rows[:11]
    need({r['path']:{k:r[k] for k in ('bytes','sha256','git_blob_sha1')} for r in manifest}==generation['production_files'],'all11 production endpoints')
    save(out/'production-manifest.json',jb(dict(schema='heptatorch.main2352.formal-production-manifest.v1',files=manifest)))
    tree=[dict(path=r['path'],mode='100644',type='blob',sha=r['git_blob_sha1']) for r in manifest]
    save(out/'plain-tree.json',jb(tree));save(out/'original-publication-receipts.json',jb(actual_rows))
    files={}
    paths=set(ROOT_FILES)
    for name in DIRS:
        for path in (root/name).rglob('*'):
            if '__pycache__' in path.parts:continue
            if path.is_dir():continue
            paths.add(path.relative_to(root).as_posix())
    for name in sorted(paths):
        rel=PurePosixPath(name)
        need(not rel.is_absolute() and '..' not in rel.parts and str(rel)==name,'safe complete package relative path')
        files[name]=file_obj(root/name)
    populations={name:sum(p.startswith(name+'/') for p in files) for name in DIRS}
    need(populations==dict(repository=54,parents=12,**{'original-partition':44,'generated-v2':13,'actual-source-v1':4,'actual-source-v2':64,'durable-tool-sdks':57}),
         ('all source/evidence populations',populations))
    payload=compact(dict(schema='heptatorch.main2352.complete-review-recovery.v1',
       original_physical_records_are_historical_and_not_rebound_by_restore=True,
       future_formal_CI_and_cold_native_results=None,files=files))
    compressed=zlib.compress(payload,9);encoded=base64.b64encode(compressed)
    need(len(payload)<256*1024*1024 and len(compressed)<64*1024*1024,'fixed complete text payload bound')
    partdir=out/'complete-source-carriers';partdir.mkdir()
    parts=[]
    for offset in range(0,len(encoded),600000):
        chunk=encoded[offset:offset+600000];name='part-%03d.base64'%(len(parts)+1)
        parts.append(dict(path=name,offset=offset,**save(partdir/name,chunk)))
    index=dict(schema='heptatorch.main2352.complete-source-carriers.v1',codec='base64-of-zlib',
        file_count=len(files),file_payload_bytes=sum(f['pin']['bytes'] for f in files.values()),
        populations=populations,payload=pin(payload),compressed=pin(compressed),encoded=pin(encoded),
        files={n:{k:f[k] for k in ('pin','mode')} for n,f in files.items()},parts=parts)
    index_raw=jb(index);index_pin=save(partdir/'index.json',index_raw)
    before=read(root/'parents/assemble_complete.py')[0].decode()
    old_line=next(line for line in before.splitlines() if line.startswith('INDEX_PIN='))
    edits=[(old_line,'INDEX_PIN='+json.dumps(index_pin,sort_keys=True)),
      ('heptatorch.main2296.native20.complete-source-carriers.v1','heptatorch.main2352.complete-source-carriers.v1'),
      ("index['file_count']==194",f"index['file_count']=={len(files)}"),
      ('heptatorch.main2296.native20.complete-review-recovery.v1','heptatorch.main2352.complete-review-recovery.v1'),
      ("len(obj['files'])==194",f"len(obj['files'])=={len(files)}"),
      ('heptatorch.main2296.native20.complete-source-assembly-result.v1','heptatorch.main2352.complete-source-assembly-result.v1'),
      ('PASS_ALL194_COMPLETE_ORIGINAL_BODIES',f'PASS_ALL{len(files)}_COMPLETE_ORIGINAL_BODIES'),
      ('restored_files=194',f'restored_files={len(files)}'),('files=194',f'files={len(files)}')]
    after=before;inverse=[]
    for old,new in edits:
        need(after.count(old)==1,('exact assembler edit',old))
        offset=after.index(old);after=after[:offset]+new+after[offset+len(old):]
        inverse.append(dict(before=old,after=new,stage_offset=offset))
    restored=after
    for edit in reversed(inverse):
        off=edit['stage_offset'];need(restored[off:off+len(edit['after'])]==edit['after'],'full assembler inverse segment')
        restored=restored[:off]+edit['before']+restored[off+len(edit['after']):]
    need(restored==before,'entire original assembler restored')
    assembler=save(out/'assemble_complete.py',after.encode())
    inverse_pin=save(out/'assembler-inverse.json',jb(dict(before=before,after=after,
      before_pin=pin(before.encode()),after_pin=assembler,edits=inverse,forward=True,inverse=True)))
    originals={name:file_obj(root/'parents'/name) for name in ('build.py','source.py','pair.py','artifacts42.py','source-cold.yml',
        'source-contract.json','whole-inverse.json','expected-partition.json','README.md','original-cold-member-manifest.json')}
    author_names=('generate_formal.py','generate_formal-v1.py','policy-template.py','generator-v1-v2-inverse.json',
        'run_source_checks.py','run_source_checks_v2.py','source-launcher-v1-v2-inverse.json','check_formal.py',
        'source-checks-original-sdks.json','yaml-result-v2.json','make_delivery.py')
    review=dict(schema='heptatorch.main2352.formal-complete-source-review.v1',
      status='READY_FOR_ROOT_REVIEW_NO_FORMAL_COLD_OR_NUMERICAL_EXECUTION',
      scope_product_source_master=json.loads(read(root/'original-source-master.json')[0]),
      production_manifest=manifest,execution_files={r['path']:file_obj(root/'repository'/r['path']) for r in manifest},
      original_framework_modules=originals,author_files={name:file_obj(root/name) for name in author_names},
      generation=generation,actual_original_source=json.loads(read(root/'actual-source-v2/result.json')[0]),
      actual_source_report=json.loads(read(root/'actual-source-v2/formal-source/report.json')[0]),
      actual_source_policy=json.loads(read(root/'actual-source-v2/formal-source/source-policy.json')[0]),
      actual_complete_static_result=json.loads(read(root/'static-result-v1.json')[0]),
      complete_nine_whole_module_inverses=actual_rows[17],all19_actual_publication_receipts=actual_rows,
      complete_source_package_index=index_pin,complete_source_package_files=len(files),
      complete_source_package_bytes=index['file_payload_bytes'],complete_source_package_parts=parts,
      complete_assembler=assembler,whole_assembler_inverse=inverse_pin,
      original_development_failures=dict(slow_first_generator='Interrupted with original exit130 before production write; full source and inverse retained.',
        first_SOURCE_launcher='Original FileNotFoundError before composer child started. A new launcher uses its actual absolute Python, preserving original supervisor.',
        first_YAML_checker='Expected12 was a checker error; original and new workflow both have11 steps. Workflow bytes unchanged.'),
      boundary=dict(new_local_SOURCE_only=True,original_composer_cli_actually_executed=True,
        future_CI_SOURCE=None,future_first_cold=None,future_second_cold=None,future_pair=None,future_ELF=None,
        native=None,Torch=None,original_scope_owncold_not_transferred=True,no_ref_write=True),
      independent_recovery_instructions=dict(restore='python3.12 -I -S -B assemble_complete.py --parts complete-source-carriers --output NEW_ROOT',
        physical_metadata='Restoration preserves original records as historical bytes; it does not recreate their inode/ctime/mtime or original actual argv.',
        new_SOURCE='python3.12 -I -S -B NEW_ROOT/run_source_checks_v2.py --root NEW_ROOT --generated NEW_ROOT/generated-v2 --output NEW_ROOT/new-source-actual',
        new_checker='python3.12 -I -S -B NEW_ROOT/check_formal.py --root NEW_ROOT --generated NEW_ROOT/generated-v2 --source-actual NEW_ROOT/new-source-actual --output NEW_ROOT/new-static-result.json',
        difference_policy='New physical paths/metadata/argv/interpreter are independently recorded. Original product/composition/parser/partition and all complete source/helper/inverse predicates remain unchanged.'))
    review_pin=save(out/'complete-review.json',jb(review))
    summary=dict(schema='heptatorch.main2352.delivery-generation.v1',status='COMPLETE_LOCAL_SOURCE_CARRIER_GENERATED',
       production11={r['path']:{k:r[k] for k in ('bytes','sha256','git_blob_sha1')} for r in manifest},
       source_files=len(files),source_bytes=index['file_payload_bytes'],populations=populations,
       index=index_pin,payload=index['payload'],compressed=index['compressed'],encoded=index['encoded'],
       parts=len(parts),assembler=assembler,assembler_inverse=inverse_pin,review=review_pin,
       all19_primary_objects_actual_created_and_fetched=True,carrier_objects_not_yet_claimed_created=True,
       cold_executed=False,native_executed=False,Torch_executed=False)
    save(out/'delivery-generation.json',jb(summary));print(json.dumps(summary,sort_keys=True))
if __name__=='__main__':main()
