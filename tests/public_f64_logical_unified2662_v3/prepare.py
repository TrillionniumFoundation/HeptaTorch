"""Stage a new public192 source/reference/admission package, without numeric execution."""
import argparse,hashlib,importlib.util,json,shutil,stat,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import admission,derive,port,join
need,identity,encoded=derive.need,derive.identity,derive.encoded
def load(path,name):
    spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
def main():
    p=argparse.ArgumentParser(allow_abbrev=False)
    p.add_argument('--basis-repository',type=Path,required=True)
    p.add_argument('--source-list',type=Path,required=True)
    p.add_argument('--reference-package-repository',type=Path,required=True)
    p.add_argument('--build-report',type=Path,required=True);p.add_argument('--source-package',type=Path,required=True)
    p.add_argument('--view-admission-config',type=Path,required=True)
    p.add_argument('--output',type=Path,required=True)
    a=p.parse_args();repo=HERE.parents[1];root=repo.parent
    need(a.output==root/'preflight' and not a.output.exists(),'new private public192 preflight')
    a.output.mkdir();port.configure(HERE);port.replay_source(HERE);join.replay_predecessor(HERE);join.replay_immediate(HERE)
    lock=json.loads(a.source_list.read_bytes());relative={r['path'] for r in lock['original_source_files']}
    relative.update(str(f.relative_to(a.basis_repository)) for directory in ('tests/half_logical','tests/differentiable_view_native_review')
                    for f in (a.basis_repository/directory).glob('*.py'))
    relative.add('tests/current_runtime_process.py')
    pins={}
    for rel in sorted(relative):
        source=a.basis_repository/rel;raw=source.read_bytes();target=repo/rel
        need(not source.is_symlink() and stat.S_ISREG(source.stat().st_mode),'ordinary original source')
        target.parent.mkdir(parents=True,exist_ok=True)
        with target.open('xb') as stream:stream.write(raw)
        mode=stat.S_IMODE(source.stat().st_mode);target.chmod(mode)
        pins[rel]=dict(**identity(raw),mode=mode)
    pub=repo/'validation/public-f64-logical192-reference';pub.mkdir(parents=True)
    for name in ('manifest.json','complete.tar.xz'):
        source=a.reference_package_repository/'validation/public-f64-logical192-reference'/name
        raw=source.read_bytes();target=pub/name
        with target.open('xb') as stream:stream.write(raw)
        target.chmod(stat.S_IMODE(source.stat().st_mode))
    helper=load(repo/'tests/current_runtime_public_f64_logical192.py','public192_original_restorer')
    common=load(repo/'tests/public_f64_logical/common.py','public192_original_inputs')
    inputs=common.Inputs();reference=helper.restore_reference(repo,root/'reference',inputs)
    with helper.frozen_reader(repo,inputs):pass
    complete=admission.recheck(a.build_report,a.source_package)
    need(complete['status']==admission.STATUS and complete['source_sha256']==admission.SOURCE
        and complete['native_sha256']==admission.IMAGE and complete['complete_files_rechecked']==1891
        and complete['complete_reports_rechecked']==9 and complete['counts']==dict(native_products=320,native_processes=104,coordinator_processes=4),
        'all complete paired2662 products and twenty source stages')
    before=a.output/'complete-build-before.json';before.write_bytes(encoded(complete))
    derived=a.output/'derived';derived.mkdir()
    cooked,proof=derive.derive();retained={}
    for name,raw in [(role+'.py',raw) for role,raw in cooked.items()]+[('source-inverse.json',encoded(proof))]:
        target=derived/name;target.write_bytes(raw);retained[name]=dict(path=str(target),**identity(raw))
    producers={str(f):identity(f.read_bytes()) for f in sorted(HERE.rglob('*')) if f.is_file() and '__pycache__' not in str(f)}
    producers.update({str(repo/rel):{k:v[k] for k in ('bytes','sha256')} for rel,v in pins.items()})
    producers.update({row['path']:{k:row[k] for k in ('bytes','sha256')} for row in retained.values()})
    producers[str(a.source_list)]=identity(a.source_list.read_bytes())
    need(a.view_admission_config==join.CONFIG and identity(a.view_admission_config.read_bytes())['sha256']==join.CONFIG_SHA,'the exact common2662 actual188 parent configuration')
    view_cfg=json.loads(a.view_admission_config.read_bytes())
    view_root=Path(view_cfg['execution_directory'])/'native'
    top=json.loads(a.build_report.read_bytes());build=Path(top['builds']['native-first']['path'])
    cfg=dict(schema=admission.CONFIG_SCHEMA,family='public_f64_logical192',cases=192,sessions=196,
        repository=str(repo),build_directory=str(build),paired_build_report=str(a.build_report),source_package=str(a.source_package),
        complete_build_before=dict(path=str(before),**identity(before.read_bytes())),
        derivations_directory=str(derived),executed_derivations=retained,producers=producers,
        repository_source_pins=pins,reference_directory=str(root/'reference'),
        reference_report=str(reference['report']),reference_execution=str(reference['execution']),
        view_admission_config=str(a.view_admission_config),view_reference=str(view_root/'reference'),
        view_reference_execution=str(view_root/'reference-execution'),
        execution_directory=str(root/'execution-v1'),pure_directory=str(root/'pure-v1'),
        original_results_reclassified=False,prior_runtime_qualification_transferred=False)
    target=a.output/'admission-config.json';target.write_bytes(encoded(cfg))
    need(inputs.recheck()==[],'all complete original reference/source inputs unchanged')
    print(json.dumps(dict(status='SOURCE_AND_REFERENCE_PREPARED_NOT_EXECUTED',config=str(target),
        original_source_files=len(pins),complete_build_files=1891,public_reference_files=16,
        public_actual_observations=200,source_inverse=identity(encoded(proof)))))
if __name__=='__main__':main()
