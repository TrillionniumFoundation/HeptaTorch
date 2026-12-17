#!/usr/bin/env python3
"""Freeze exact2662 admission and both unchanged arithmetic populations before execution."""
import argparse,json,stat,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import admission,derive,derive_read,entry
REPOSITORIES={'public_f64_arithmetic':Path('/data/heptatorch-26f138-public2541-v3/repository'),
 'same_f64_arithmetic':Path('/data/heptatorch-26f138-same5088-v1/repository')}
CANDIDATE=Path('/data/heptatorch-26f138-unified-sqrt-l9-2662-candidate01')
HELPERS={'tests/current_runtime_process.py':'36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523',
 'tests/current_runtime_original35/binding.py':'29d25567c08e309c25d96d56f4476e3842ceda164c9647eb5c9397a04fad181a',
 'tests/rankn_float_copysign_v1/reference_environment.py':'04e5f8c06065128f8900708a37ad68c7b027632e937e6ed9b3a1b83541c9d5c1'}
def save(path,value):
    with Path(path).open('xb') as stream:stream.write(entry.encoded(value))
def main():
    parser=argparse.ArgumentParser(description=__doc__,allow_abbrev=False)
    parser.add_argument('--output',type=Path,required=True)
    args=parser.parse_args();out=args.output.absolute();out.mkdir(parents=True,exist_ok=False)
    entry.need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'isolated source-only preflight')
    paired=CANDIDATE/'paired-v1/report.json';source=CANDIDATE/'source/tools/current_runtime/unified_sqrt_l9_build_v1'
    complete=admission.recheck(paired,source)
    complete_path=out/'complete-build-before.json';save(complete_path,complete)
    build=Path(json.loads(entry.read(paired))['builds']['native-first']['path']).resolve(strict=True)
    pins=json.loads(entry.read(HERE/'original-source-pins.json'));rows=[];shared={}
    for path in sorted(HERE.rglob('*')):
        entry.need(not path.is_symlink(),'ordinary complete frozen successor package')
        if path.is_dir():continue
        entry.need(path.is_file() and path.suffix not in ('.pyc','.pyo'),'complete source without import caches')
        shared[str(path.resolve())]=entry.identity(entry.read(path))
    for family,repository in REPOSITORIES.items():
        directory=out/family;directory.mkdir();derivations=directory/'derivations';derivations.mkdir()
        producers=dict(shared);originals={}
        for relative,pin in {**pins[family],**HELPERS}.items():
            path=repository/relative;raw=entry.read(path,pin)
            producers[str(path.resolve())]=entry.identity(raw)
            originals[relative]=dict(**entry.identity(raw),mode=stat.S_IMODE(path.stat().st_mode))
        for relative in ('compatibility/upstream-lock.json','build/pytorch-install.json'):
            path=repository/relative;raw=entry.read(path);producers[str(path.resolve())]=entry.identity(raw)
            originals[relative]=dict(**entry.identity(raw),mode=stat.S_IMODE(path.stat().st_mode))
        driver,driver_proof=derive.derive(family);reader,reader_proof=derive_read.derive(family)
        entry.need(reader==entry.read(HERE/('read_'+family+'.py')),'full regenerated immutable independent reader')
        entry.need(entry.encoded(reader_proof)==entry.read(HERE/('read-'+family+'-inverse.json')),'whole physical-reader derivation proof')
        outputs={family+'-driver.py':driver,family+'-source-inverse.json':entry.encoded(driver_proof),
                 family+'-reader.py':reader,family+'-reader-inverse.json':entry.encoded(reader_proof)}
        retained={}
        for name,raw in outputs.items():
            path=derivations/name
            with path.open('xb') as stream:stream.write(raw)
            pin=entry.identity(entry.read(path));producers[str(path)]=pin;retained[name]=dict(path=str(path),**pin)
        execution=directory/'execution-v1'
        config=dict(schema=admission.CONFIG_SCHEMA,arithmetic_family=family,repository=str(repository),
            build_directory=str(build),paired_build_report=str(paired),source_package=str(source),
            complete_build_before=dict(path=str(complete_path),**entry.identity(entry.read(complete_path))),
            derivations_directory=str(derivations),executed_derivations=retained,producers=producers,
            original_source_identity_and_modes=originals,historical_failure_reclassified=False,
            unknown_suffix_opcode=(1<<64)-1,reference_directory=str(Path('/data/heptatorch-26f138-f64-arithmetic-u64max2504-v1/preflight')/family/'execution-v1/reference'),
            reference_execution=str(Path('/data/heptatorch-26f138-f64-arithmetic-u64max2504-v1/preflight')/family/'execution-v1/reference-execution'),execution_directory=str(execution),
            private_prefix='/data/heptatorch-1b03-original35/private-v2',
            copied_manifest='/data/heptatorch-1b03-original35/private-copy-manifest-v2.json')
        previous=Path(config['reference_directory']).parent
        reference_pin={'public_f64_arithmetic':'93de3f7c0101a8e3963c9526a144418f831d93e631237dfd8a10b72fbd8805b0',
            'same_f64_arithmetic':'573df687b75c5a6fed2d8822f78e94c5b80f876bd08f3de474c28ac0c249b15e'}[family]
        reference_raw=entry.read(previous/'reference/report.json',reference_pin)
        config['retained_actual_reference_report']=dict(path=str(previous/'reference/report.json'),**entry.identity(reference_raw))
        for relative in ('private-before.json','private-after.json'):
            prior=previous/relative;config['producers'][str(prior)]=entry.identity(entry.read(prior))
        config['prior_reference_reports_modified']=False
        config_path=directory/'admission-config.json';save(config_path,config)
        profile,loaded,package,native=entry.install(config_path,family)
        inputs=loaded.Inputs();built=profile.admit_build(build,inputs.bind)
        inverse=loaded.source_inverse(built,inputs)
        retained_reference=loaded.read_reference(Path(config['reference_directory']),Path(config['reference_execution']),inputs)
        entry.need(retained_reference['report_sha256']==reference_pin,'complete original actual reference and all retained input bytes')
        entry.need(loaded.CASE_COUNT==len(loaded.CASES)==derive.COUNTS[family],'entire original fixed case population')
        entry.need(inputs.recheck() in (None,[]),'all source preflight inputs unchanged')
        proof=dict(status='PASS_COMPLETE_SOURCE_AND_CURRENT_IMAGE_ADMISSION_ONLY',family=family,
            cases=loaded.CASE_COUNT,case_sha256=loaded.CASE_SHA256,driver_inverse=driver_proof,
            physical_reader_inverse=reader_proof,current_and_historical_source_admission=inverse,
            source_sha256=admission.SOURCE,native_sha256=admission.IMAGE,inputs=inputs.records,
            native_executed=False,Torch_executed=False,numerical_qualification=False,
            original_failures_reclassified=False,full_pytorch_rewrite_complete=False)
        save(directory/'source-preflight.json',proof)
        rows.append(dict(family=family,cases=loaded.CASE_COUNT,config=str(config_path),
            preflight=entry.identity(entry.read(directory/'source-preflight.json'))))
        print(json.dumps(rows[-1]),flush=True)
    result=dict(status='PASS_BOTH_COMPLETE_ARITHMETIC_SUCCESSOR_SOURCE_PREFLIGHTS',families=rows,
        source_sha256=admission.SOURCE,native_sha256=admission.IMAGE,numerical_qualification=False,
        original_failed_cases_retained=9,full_pytorch_rewrite_complete=False)
    save(out/'source-stage.json',result);print(json.dumps(result),flush=True)
if __name__=='__main__':main()
