#!/usr/bin/env python3
"""Seal complete Saved20 source and source-only evidence; execute no product."""
import argparse,base64,hashlib,json,os,stat,zlib
from pathlib import Path,PurePosixPath

BASE='tools/ci/combined_main6d117_extensions2352_native20_v1'
WF='.github/workflows/combined-main6d117-extensions2352-native20.yml'
PARENT='tools/ci/typed_saved_adleaf60001_main2296_native_v1'
PARENT_WF='.github/workflows/typed-saved-adleaf60001-main2296-native20.yml'
DIRS=('repository','parents','inputs','generated-v1','static-check-v1','durable-tool-sdks')
ROOT_FILES=('recover_inputs.py','recovery-result.json','generate_integration.py','derive_checker.py',
 'check_integration.py','checker-whole-inverse.json','checker-replacement-plan.json',
 'source-census-before.json','source-census-after.json','yaml-result.json','original-source-sdks.json',
 'publish-plan.json','make_delivery.py')

def need(ok,why):
    if not ok:raise AssertionError(why)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),
    git_blob_sha1=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
def jb(o):return (json.dumps(o,sort_keys=True,indent=2,ensure_ascii=False,allow_nan=False)+'\n').encode()
def read(p):
    a=p.lstat();need(stat.S_ISREG(a.st_mode) and not p.is_symlink(),('regular complete source',str(p)))
    keys=('st_dev','st_ino','st_mode','st_size','st_mtime_ns','st_ctime_ns','st_nlink')
    with p.open('rb') as f:
        need(all(getattr(os.fstat(f.fileno()),k)==getattr(a,k) for k in keys),'same source descriptor')
        b=f.read();c=os.fstat(f.fileno())
    d=p.lstat();need(all(getattr(a,k)==getattr(c,k)==getattr(d,k) for k in keys),'stable full source')
    need(len(b)==a.st_size and stat.S_IMODE(a.st_mode) in (0o600,0o644),'complete source size and mode')
    b.decode('utf-8');return b,stat.S_IMODE(a.st_mode)
def obj(p):
    b,m=read(p);return dict(text=b.decode(),pin=pin(b),mode=m)
def parse(p):return json.loads(read(p)[0])
def save(p,b):
    p.parent.mkdir(parents=True,exist_ok=True)
    with p.open('xb') as f:f.write(b)
    need(read(p)[0]==b,'complete exclusive write readback');return pin(b)

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--root',type=Path,required=True);ap.add_argument('--output',type=Path,required=True)
    a=ap.parse_args();root=a.root.resolve(strict=True);out=a.output.absolute()
    need(out.parent.resolve(strict=True)==out.parent and not out.exists(),'fresh canonical delivery');out.mkdir(mode=0o700)
    gen=parse(root/'generated-v1/generation-result.json');plan=parse(root/'publish-plan.json');need(len(plan)==28,'28 primary complete objects')
    receipts=[]
    for i,row in enumerate(plan):
        b,_=read(Path(row['local_path']));expected={k:row[k] for k in ('bytes','sha256','git_blob_sha1')}
        need(pin(b)==expected,('unchanged published full body',row['path']))
        prefix='main2352NativeBody%02d'%i;d=root/'durable-tool-sdks'
        c=parse(d/(prefix+'.create.json'));f=parse(d/(prefix+'.read.json'));r=parse(d/(prefix+'.pin.json'))
        need(not c.get('isError') and c['structuredContent']['sha']==expected['git_blob_sha1'],'positive original create ACK')
        need(not f.get('isError') and f['structuredContent']['content'].encode()==b and r==expected,'full original fetch and receipt')
        receipts.append(dict(path=row['path'],**expected,actual_created=True,complete_readback=True))
    manifest=receipts[:11]
    need({r['path']:{k:r[k] for k in ('bytes','sha256','git_blob_sha1')} for r in manifest}==gen['production'],'complete11 exact endpoint set')
    production_manifest=save(out/'production-manifest.json',jb(dict(schema='heptatorch.main2352.native20.production-manifest.v1',files=manifest)))
    tree=save(out/'plain-tree.json',jb([dict(path=r['path'],mode='100644',type='blob',sha=r['git_blob_sha1']) for r in manifest]))
    receipts_pin=save(out/'original-publication-receipts.json',jb(receipts))
    files={};paths=set(ROOT_FILES)
    for name in DIRS:
        for p in (root/name).rglob('*'):
            if '__pycache__' in p.parts or p.is_dir():continue
            paths.add(p.relative_to(root).as_posix())
    for name in sorted(paths):
        p=PurePosixPath(name);need(not p.is_absolute() and '..' not in p.parts and str(p)==name,'safe exact member path')
        files[name]=obj(root/name)
    populations={n:sum(k.startswith(n+'/') for k in files) for n in DIRS}
    need(populations==dict(repository=83,parents=14,inputs=3,**{'generated-v1':16,'static-check-v1':54,'durable-tool-sdks':85}),
         ('complete source and evidence populations',populations))
    payload=(json.dumps(dict(schema='heptatorch.main2352.native20.complete-review-recovery.v1',
      original_physical_records_are_historical_and_not_rebound_by_restore=True,
      future_SOURCE_cold_ELF_native_pure_reference_comparison=None,files=files),sort_keys=True,separators=(',',':'),ensure_ascii=False,allow_nan=False)+'\n').encode()
    compressed=zlib.compress(payload,9);encoded=base64.b64encode(compressed)
    need(len(payload)<256*1024*1024 and len(compressed)<64*1024*1024,'complete bounded source carrier')
    parts=[];partdir=out/'complete-source-carriers';partdir.mkdir()
    for offset in range(0,len(encoded),600000):
        chunk=encoded[offset:offset+600000];name='part-%03d.base64'%(len(parts)+1)
        parts.append(dict(path=name,offset=offset,**save(partdir/name,chunk)))
    index=dict(schema='heptatorch.main2352.native20.complete-source-carriers.v1',codec='base64-of-zlib',
      file_count=len(files),file_payload_bytes=sum(v['pin']['bytes'] for v in files.values()),populations=populations,
      payload=pin(payload),compressed=pin(compressed),encoded=pin(encoded),files={k:{n:v[n] for n in ('pin','mode')} for k,v in files.items()},parts=parts)
    index_pin=save(partdir/'index.json',jb(index))
    before=read(root/'parents/assemble_complete.py')[0].decode();oldline=next(l for l in before.splitlines() if l.startswith('INDEX_PIN='))
    edits=[(oldline,'INDEX_PIN='+json.dumps(index_pin,sort_keys=True)),
      ('heptatorch.main2352.complete-source-carriers.v1','heptatorch.main2352.native20.complete-source-carriers.v1'),
      ("index['file_count']==264",f"index['file_count']=={len(files)}"),
      ('heptatorch.main2352.complete-review-recovery.v1','heptatorch.main2352.native20.complete-review-recovery.v1'),
      ("len(obj['files'])==264",f"len(obj['files'])=={len(files)}"),
      ('heptatorch.main2352.complete-source-assembly-result.v1','heptatorch.main2352.native20.complete-source-assembly-result.v1'),
      ('PASS_ALL264_COMPLETE_ORIGINAL_BODIES',f'PASS_ALL{len(files)}_COMPLETE_ORIGINAL_BODIES'),
      ('restored_files=264',f'restored_files={len(files)}'),('files=264',f'files={len(files)}')]
    after=before;inverse=[]
    for old,new in edits:
        need(after.count(old)==1,('sole exact assembler edit',old));off=after.index(old)
        after=after[:off]+new+after[off+len(old):];inverse.append(dict(before=old,after=new,stage_offset=off))
    back=after
    for e in reversed(inverse):
        off=e['stage_offset'];need(back[off:off+len(e['after'])]==e['after'],'inverse segment')
        back=back[:off]+e['before']+back[off+len(e['after']):]
    need(back==before,'complete original assembler inverse')
    compile(after,'assemble_complete.py','exec',dont_inherit=True,optimize=0)
    assembler=save(out/'assemble_complete.py',after.encode())
    assembler_inverse=save(out/'assembler-inverse.json',jb(dict(before=before,after=after,before_pin=pin(before.encode()),after_pin=assembler,
      edits=inverse,forward=True,inverse=True,all_original_body_and_transport_predicates_unchanged=True)))
    parents={}
    for row in manifest:
        path=row['path'];old=PARENT_WF if path==WF else PARENT+'/'+Path(path).name
        parents[old]=obj(root/'parents'/old)
    author_names=('recover_inputs.py','generate_integration.py','derive_checker.py','check_integration.py',
      'checker-whole-inverse.json','checker-replacement-plan.json','make_delivery.py','original-source-sdks.json')
    result=parse(root/'static-check-v1/result.json');need(result['status']=='PASS_SOURCE_ONLY_COMPLETE_AVAILABLE_INPUTS_AND_ACTUAL_UNBOUND_DERIVATION','actual source-only checker')
    before_census=read(root/'source-census-before.json')[0];after_census=read(root/'source-census-after.json')[0]
    need(before_census==after_census,'whole before and after unchanged source census')
    original=parse(root/'inputs/original-inputs.json')
    review=dict(schema='heptatorch.main2352.native20.complete-source-review.v1',status='SOURCE_ONLY_READY_FUTURE_SAME_RUN_RESULTS_UNBOUND',
      repository='TrillionniumFoundation/HeptaTorch',branch='codex/hia-native-20261210-closure',workflow=WF,
      parent_execution_commit=original['parent_execution_commit'],fixed_main=original['fixed_main'],product=gen['source'],
      parent_formal_source_master=parse(root/'inputs/formal-master.json'),
      production_manifest=manifest,execution_files={r['path']:obj(root/'repository'/r['path']) for r in manifest},
      original_parent_modules_and_workflow=parents,author_files={n:obj(root/n) for n in author_names},
      complete_eleven_module_inverse=parse(root/'generated-v1/complete-module-inverse.json'),
      complete_source_input_map=original['copied_sources'],generation=gen,actual_static_check=result,
      actual_before_census=json.loads(before_census),actual_after_census=json.loads(after_census),
      actual_yaml=parse(root/'yaml-result.json'),original28_full_publication_receipts=receipts,
      original84_create_fetch_pin_SDKs_retained_inside_carrier=True,
      all_original20_logic_retained=dict(original_record_container_unchanged=True,original27_sources=27,original_official_sources=9,
        derived_sources=34,recipe_plan=gen['original20_plan'],comparison_function_bodies_unchanged=True,
        pure_only_returned_source_sha_metadata_changed=True,all_numeric_Owner_refusal_rollback_release_predicates_unchanged=True,
        original_six_protocol_expectations_unchanged=True,source_and_actual_ELF_binding_explicit=True),
      full_archive_selections=parse(root/'generated-v1/workflow-selections.json'),
      whole_workflow_literal_edit_plan=parse(root/'generated-v1/workflow-replacement-plan.json'),
      complete_source_recovery=dict(index=index_pin,files=len(files),bytes=index['file_payload_bytes'],parts=parts,
        assembler=assembler,assembler_inverse=assembler_inverse),
      original_aborted_authoring='Initial long authoring call was aborted before dispatch; original existence probe confirmed no file. A subsequent source generation is independently recorded.',
      boundary=dict(future_SOURCE=None,first_cold=None,second_cold=None,pair=None,ELF=None,native20=None,pure20=None,
        official20=None,comparison=None,integrated=None,compiler_executed=False,native_executed=False,Torch_executed=False,
        original_scope_owncold_and_local20_not_transferred=True,original2296_results_not_transferred=True,
        no_internal_state_injection_entry_added_or_executed=True,no_ref_dispatch_or_H=True),
      reproduce=dict(assemble='python3.12 -I -S -B assemble_complete.py --parts complete-source-carriers --output NEW_ROOT',
        generator='python3.12 -I -S -B NEW_ROOT/generate_integration.py --root NEW_ROOT --output NEW_ROOT/fresh-generation',
        checker='python3.12 -I -S -B NEW_ROOT/check_integration.py --root NEW_ROOT --generated NEW_ROOT/generated-v1 --repository NEW_ROOT/repository --output NEW_ROOT/fresh-static-check',
        source_census='python3.12 -I -S -B NEW_ROOT/repository/'+BASE+'/verify_sources.py --repository NEW_ROOT/repository --output NEW_ROOT/fresh-source-census.json',
        historical_records='Restore creates new physical files; original SDKs and historical records are preserved exactly and never claimed to have old inodes.'))
    review_pin=save(out/'complete-review.json',jb(review))
    summary=dict(schema='heptatorch.main2352.native20.delivery-generation.v1',status='COMPLETE_SOURCE_AND_ORIGINAL_RECORDS_SEALED_LOCALLY',
      production_manifest=production_manifest,plain_tree=tree,original_receipts=receipts_pin,review=review_pin,
      complete_source_files=len(files),complete_source_bytes=index['file_payload_bytes'],populations=populations,index=index_pin,
      payload=index['payload'],compressed=index['compressed'],encoded=index['encoded'],parts=len(parts),assembler=assembler,
      assembler_inverse=assembler_inverse,all28_primary_objects_actual_created_and_fetched=True,
      carrier_objects_not_yet_claimed_created=True,compiler_executed=False,native_executed=False,Torch_executed=False)
    save(out/'delivery-generation.json',jb(summary));print(json.dumps(summary,sort_keys=True))
if __name__=='__main__':main()
