"""Stage complete original776 sources and exact shared2662 admission without numerical execution."""
import argparse,json,stat,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import entry,derive,admission
need,identity,encoded=derive.need,derive.identity,derive.encoded
CANDIDATE=Path('/data/heptatorch-26f138-unified-sqrt-l9-2662-candidate01')
def save(path,raw):
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('xb') as f:f.write(raw)
def main():
    p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument('--basis-repository',type=Path,required=True);p.add_argument('--output',type=Path,required=True)
    a=p.parse_args();repo=HERE.parents[1];root=repo.parent;out=a.output.absolute()
    need(out==root/'preflight' and not out.exists(),'new exact2662 typed ReLU preflight');out.mkdir()
    scratch=root/'scratch-source-replay';scratch.mkdir(mode=0o700,exist_ok=False)
    entry.configure_scratch(dict(repository=str(repo),scratch_directory=str(scratch)))
    pins,_,_=derive.original_contract();relative=set(pins)
    for folder in ('typed_relu','wide_neg','half_neg','numeric_predicates','half_logical'):
        relative.update(f.relative_to(a.basis_repository).as_posix() for f in (a.basis_repository/'tests'/folder).glob('*.py'))
    relative.update(('tests/current_runtime_process.py','compatibility/upstream-lock.json','compatibility/pytorch-official-wheel-members.json','build/pytorch-install.json',
        'tests/triangle_write_views_typedrelu776_unary15_successor_v1/unary_reference.py','tests/triangle_write_views_typedrelu776_unary15_successor_v1/unary_controls.py'))
    source_pins={}
    for rel in sorted(relative):
        original=a.basis_repository/rel;raw=entry.stable(original,pins.get(rel));target=repo/rel;save(target,raw)
        mode=stat.S_IMODE(original.stat().st_mode);target.chmod(mode);source_pins[rel]=dict(**identity(raw),mode=mode)
    entry.stable(repo/'tests/current_runtime_process.py','36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523')
    entry.stable(repo/'compatibility/pytorch-official-wheel-members.json','0e5377c5bd2767e35bfbcb81346dbc522ad9864e0d2d68b6a3705e0befd042f0')
    entry.stable(repo/'tests/triangle_write_views_typedrelu776_unary15_successor_v1/unary_reference.py','f4f2c27c53d3142808b6f0d62ed1280fc091ffc71aa6a79cd3b1245b78e11ba5')
    paired=CANDIDATE/'paired-v1/report.json';source=CANDIDATE/'source/tools/current_runtime/unified_sqrt_l9_build_v1'
    complete=admission.recheck(paired,source)
    need(complete['status']==admission.STATUS and complete['source_sha256']==admission.SOURCE and complete['native_sha256']==admission.IMAGE
        and complete['complete_files_rechecked']==1891 and complete['complete_reports_rechecked']==9
        and complete['counts']==dict(native_products=320,native_processes=104,coordinator_processes=4),'entire new paired2662 twenty-stage source and product admission')
    before=out/'complete-build-before.json';save(before,encoded(complete))
    body,proof=derive.derive();derived=out/'derived';derived.mkdir();retained={}
    for name,raw in [('run.py',body),('source-inverse.json',encoded(proof))]:
        target=derived/name;save(target,raw);retained[name]=dict(path=str(target),**identity(raw))
    producers={str(f):identity(entry.stable(f)) for f in sorted(HERE.rglob('*')) if f.is_file() and '__pycache__' not in str(f)}
    producers.update({str(repo/rel):{k:pin[k] for k in ('bytes','sha256')} for rel,pin in source_pins.items()})
    producers.update({row['path']:{k:row[k] for k in ('bytes','sha256')} for row in retained.values()})
    top=json.loads(entry.stable(paired));build=Path(top['builds']['native-first']['path'])
    cfg=dict(schema=admission.CONFIG_SCHEMA,family='typed_relu',cases=776,sessions=776,explicit_unary_cases=15,protocol_controls=90,actual_allocation_controls=4,
        repository=str(repo),build_directory=str(build),paired_build_report=str(paired),source_package=str(source),complete_build_before=dict(path=str(before),**identity(before.read_bytes())),
        derivations_directory=str(derived),executed_derivations=retained,producers=producers,repository_source_pins=source_pins,
        private_prefix='/data/heptatorch-1b03-f64-reference-official-numpy-v1/private',execution_directory=str(root/'execution-v1'),pure_directory=str(root/'pure-v1'),scratch_directory=str(scratch),
        original_results_reclassified=False,previous_image_qualification_transferred=False)
    path=out/'admission-config.json';save(path,encoded(cfg));entry.admission_inverse()
    save(out/'source-preflight.json',encoded(dict(status='PASS_COMPLETE_SOURCE_AND_PAIRED2662_ADMISSION_ONLY',source_sha256=admission.SOURCE,native_sha256=admission.IMAGE,
        config=str(path),complete_build_files=1891,source_files=len(source_pins),source_inverse=proof,native_executed=False,Torch_executed=False,numerical_qualification=False)))
    print(json.dumps(dict(status='PASS_COMPLETE_SOURCE_AND_PAIRED2662_ADMISSION_ONLY',config=str(path),source_files=len(source_pins),complete_build_files=1891)),flush=True)
if __name__=='__main__':main()
