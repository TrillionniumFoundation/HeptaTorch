#!/usr/bin/env python3
"""Archive this completed cold build, complete inputs and source observations."""
import gzip,hashlib,json,os,shutil,stat,subprocess,sys,tarfile,zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parent
STAGE=ROOT/'cold-originals-staging-v2'
OUT=ROOT/'archives-v2'
PACKAGER=Path('/workspace/scratch/c10d27f434b9/native-frontier-recovery-v2/package_evidence_v1.py')
NAME='HeptaTorch_InterleavedLeaf2885_CompleteColdAndSource_Originals_v1'
def need(ok,message):
    if not ok:raise AssertionError(message)
def pin(path):
    path=Path(path)
    with path.open('rb')as f:return dict(bytes=path.stat().st_size,sha256=hashlib.file_digest(f,'sha256').hexdigest())
def save(path,data):
    with path.open('x')as f:json.dump(data,f,indent=2,sort_keys=True);f.write('\n')
def link_copy(src,dst):
    src,dst=Path(src),Path(dst)
    try:os.link(src,dst)
    except OSError:shutil.copy2(src,dst)
    need(pin(src)==pin(dst)and stat.S_IMODE(src.stat().st_mode)==stat.S_IMODE(dst.stat().st_mode),'entire staged source '+str(src))
def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site,'run -I -S -B')
    binding=json.loads((ROOT/'complete-cold-binding.json').read_bytes())
    need(binding['status']=='PASS_COMPLETE_TYPED_LEAF_INTERLEAVE2885_BUILD_BINDING'
         and binding['source_sha256']=='68dbaa4ec0e2c7aefdf76dd6997feff61c288c7fafd2a1533da401a2f45ed071'
         and binding['native_sha256']=='42c89d47d9e7f75226b8bd3825b7ddb23454cba4c10ff3d08a790c5969977e02'
         and binding['objects']==55 and binding['native_processes']==56,'entire actual completed cold identity')
    m=n=3;a=67108863;b=67108865;available=268435457;p=1
    inv=pow(a,-1,b);x=(p*inv)%b;product=x*a
    need(x==33554432 and product==2251799780130816 and product>2**47 and product<2**58 and x>=m,'reviewer counterexample re-evaluated exactly')
    correction=dict(schema='heptatorch.interleaved2885.integer-bound-scope-correction.v1',
        status='CORRECTED_PROOF_SCOPE_ONLY_NO_HIA_OR_FROZEN_PRODUCER_MUTATION',
        original_admission=pin(ROOT/'source-v3/source-admission.json'),
        source_sha256=binding['source_sha256'],native_sha256=binding['native_sha256'],
        original_field='integer_bounds.coordinate_stride_products_strictly_less_than_2_pow',
        original_value=47,correct_interpretation='This bound applies only after the corresponding coordinate is proven in range. It is not a bound on every eagerly computed intermediate.',
        pre_guard_coordinate_stride_products_strictly_less_than_2_pow=58,
        accepted_coordinate_stride_products_strictly_less_than_2_pow=47,
        reason='The modular x may be as large as modulus-1 before x<m. Both x and active stride are below 2^29, so their product is below 2^58 and remains in u64. The final guards reject this hole.',
        exact_example=dict(m=m,n=n,a=a,b=b,available=available,physical_offset=p,inverse=inv,pre_guard_x=x,pre_guard_product=product,coordinate_guard=False,expected_decode=0),
        plan_lifecycle='96-byte Hold allocation is a real Owner write. Original successful caller releases the saved Hold; failure uses the unchanged host shadow transaction rollback. No claim is made that the complete plan operation never writes Owner.',
        source_only=True,new_native_execution=False,qualification_added=False)
    need(json.loads((ROOT/'integer-bound-scope-correction.json').read_bytes())==correction,'existing exact correction preserved')
    STAGE.mkdir(exist_ok=False);OUT.mkdir(exist_ok=False)
    selections=['cold-v1','repo','parent2876.hepta','source-v3','source-v2','diagnostics',
       'fixture-v1','complete-cold-binding.json','binding-source-admission.json','derive-binding.py',
       'production-manifest-v1.json','source-restoration.json','build-support-restoration.json',
       'builder-source-admission.json','math-model.py','math-model-report.json',
       'generate_interleaved.py','derive-interleaved4.py','run-diagnostic.py',
       'integer-bound-scope-correction.json','preserve-cold-v1.py','preserve-cold-v2.py']
    for name in selections:
        src=ROOT/name;dst=STAGE/name
        need(src.exists(),'explicit completed selection exists '+name)
        if src.is_dir():shutil.copytree(src,dst,copy_function=link_copy,symlinks=True)
        else:link_copy(src,dst)
    external=STAGE/'complete-actual-inputs';external.mkdir();mapping=[]
    original=json.loads((ROOT/'cold-v1/inputs-before.json').read_bytes())
    need(len(original)==15,'all fifteen inputs')
    for i,(name,identity)in enumerate(sorted(original.items())):
        src=Path(name);need(pin(src)==identity,'entire still-frozen build input')
        dst=external/f'{i:02d}-{src.name}';link_copy(src,dst)
        mapping.append(dict(original_path=name,archived_path=str(dst.relative_to(STAGE)),mode=stat.S_IMODE(src.stat().st_mode),**identity))
    save(STAGE/'complete-actual-input-map.json',dict(inputs=mapping,original_inputs_count=15,
        complete_original_paths_recorded=True,full_bytes_and_modes_copied=True,
        signed_Library_transfer_included=False,active_desktop_jobs_included=False))
    shutil.copy2(PACKAGER,STAGE/'package_evidence_v1.py')
    archive=OUT/(NAME+'.tar.gz');command=[sys.executable,'-I','-S','-B',str(PACKAGER),'--root',str(STAGE),'--output',str(archive)]
    actual=subprocess.run(command,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
    (OUT/'package-stdout').write_bytes(actual.stdout);(OUT/'package-stderr').write_bytes(actual.stderr)
    save(OUT/'package-terminal.json',dict(argv=command,exit_code=actual.returncode,stdout_EOF=True,stderr_EOF=True,
        stdout=pin(OUT/'package-stdout'),stderr=pin(OUT/'package-stderr')))
    need(actual.returncode==0 and not actual.stderr,'complete original packager real clean exit')
    members=[archive,archive.with_name(archive.name+'.manifest.jsonl.gz'),archive.with_name(archive.name+'.verification.json')]
    verification=json.loads(members[2].read_bytes());need(verification['status']=='PASS_COMPLETE_EVIDENCE_TAR_READBACK','complete source tar readback')
    zpath=OUT/(NAME+'.zip')
    with zipfile.ZipFile(zpath,'x',compression=zipfile.ZIP_STORED)as z:
        for path in members:z.write(path,path.name)
    with zipfile.ZipFile(zpath)as z:
        need(z.namelist()==[p.name for p in members],'exact three ZIP members')
        for path in members:
            with z.open(path.name)as f:need(hashlib.file_digest(f,'sha256').hexdigest()==pin(path)['sha256'],'full ZIP member SHA and CRC EOF')
    report=dict(status='PASS_COMPLETE2885_COLD_ORIGINAL_ARCHIVE',zip=dict(path=str(zpath),**pin(zpath)),
        full_original_tar_verification=verification,complete_inputs=15,
        complete_cold_binding=pin(ROOT/'complete-cold-binding.json'),
        proof_scope_correction=pin(ROOT/'integer-bound-scope-correction.json'),
        archived_only_completed_own_sources_and_outputs=True,new_runtime_qualification=False)
    save(OUT/'archive-readback.json',report);print(json.dumps(report,sort_keys=True))
if __name__=='__main__':main()
