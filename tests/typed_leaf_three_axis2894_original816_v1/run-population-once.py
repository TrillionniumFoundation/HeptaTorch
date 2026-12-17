"""Run an unchanged original finite population against the actual 2894 image."""
import argparse,hashlib,json,sys,types
from pathlib import Path

HERE=Path(__file__).resolve().parent
def need(value,message):
    if not value:raise AssertionError(message)
def pin(path):
    raw=Path(path).read_bytes();return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def census(path):
    return {str(p.relative_to(path)):dict(**pin(p),mode=p.stat().st_mode&0o7777)
            for p in sorted(path.rglob('*'))if p.is_file()}
def load(path,name,expected):
    raw=path.read_bytes();need(pin(path)==expected,'entire fixed original source')
    value=types.ModuleType(name);value.__file__=str(path)
    exec(compile(raw,str(path),'exec',dont_inherit=True,optimize=0),value.__dict__)
    need(path.read_bytes()==raw,'whole imported module unchanged');return value
def save(path,value):
    with path.open('x')as f:json.dump(value,f,indent=2,sort_keys=True);f.write('\n')
def main():
    p=argparse.ArgumentParser(allow_abbrev=False)
    p.add_argument('--population',required=True);p.add_argument('--build',type=Path,required=True)
    p.add_argument('--output',type=Path,required=True);a=p.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         'all original assertions and isolated native observer execution')
    manifest=json.loads((HERE/'population-manifest.json').read_bytes())
    rows=[r for r in manifest['populations']if r['name']==a.population]
    need(len(rows)==1,'one fixed original whole population');row=rows[0]
    source=HERE/a.population/'fixture/run-population.py'
    reference=HERE/a.population/'reference-original.json'
    need(pin(source)==row['supervisor']and pin(reference)==row['reference'],
         'full original unchanged supervisor and full original reference')
    output=a.output.absolute();output.mkdir(exist_ok=False)
    build=a.build.resolve(strict=True);before=census(HERE);save(output/'all-inputs-before.json',before)
    binding=load(HERE/'binding.py','entire_actual2894_binding',manifest['binding'])
    reader=HERE/'reader-repository/tools/current_runtime/linker_image16_v1/application_reader.py'
    bound=binding.bind(build/'build.json',build/'native/heptatorch',artifact_reader=reader)
    save(output/'complete-binding-before.json',bound)
    module=load(source,'unchanged_original_population_supervisor',row['supervisor'])
    profile=dict(build=str(build),functions=2894,units=55,prefix='hialeaftriple2894',
        source=manifest['source_sha256'],native=manifest['native_sha256'])
    module.PROFILES['actual2894']=profile
    module.READER_BASIS=HERE/'reader-repository'
    argv=[str(source),'--mode','native','--profile','actual2894','--reference',str(reference),
          '--output',str(output/'native-v1')]
    save(output/'explicit-runtime-binding.json',dict(original_supervisor=pin(source),
        selected_actual_profile=profile,reader_basis=str(module.READER_BASIS),argv=argv,
        original_supervisor_source_modified=False,original_numerical_predicates_modified=False))
    old=sys.argv;error=None
    try:
        sys.argv=argv;module.main()
    except BaseException as caught:
        error=caught
    finally:
        sys.argv=old
        after_bound=binding.bind(build/'build.json',build/'native/heptatorch',artifact_reader=reader)
        save(output/'complete-binding-after.json',after_bound)
        after=census(HERE);save(output/'all-inputs-after.json',after)
        need(before==after and bound==after_bound,
             'all original input, source, artifact and producer bytes unchanged')
    if error is not None:raise error
    actual=json.loads((output/'native-v1/report.json').read_bytes())
    need(actual['status']==row['original_status']and actual['cases']==actual['planned_cases']==row['cases']
         and not actual['failures']and actual['actual_native_executed'],
         'the entire unchanged original numerical and Owner gate passed')
    need(actual['profile']==profile and actual['entire_actual_source_inverse']
         and actual['complete_original_artifact_reader_before_after']
         and actual['all_cold_artifacts_and_inputs_unchanged'],'actual complete original source/artifact checks')
    result=dict(status='PASS_ACTUAL2894_UNCHANGED_ORIGINAL_POPULATION',population=a.population,
        cases=actual['cases'],original_report=pin(output/'native-v1/report.json'),
        frames=actual['frames'],owner_snapshots=actual['owner_snapshots'],
        owner_logical_bytes=actual['owner_logical_bytes'],complete2894_binding_before_after=True,
        unchanged_original_supervisor_and_fixture=True,all_inputs_unchanged=True,
        native_sha256=manifest['native_sha256'],source_sha256=manifest['source_sha256'],
        full_pytorch_rewrite_complete=False)
    save(output/'summary.json',result);print(json.dumps(result),flush=True)
if __name__=='__main__':main()
