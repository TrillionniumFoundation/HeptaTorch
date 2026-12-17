#!/usr/bin/env python3
"""Complete the original typed-index source profile after retaining the initial preparation timeout."""
import argparse,json,stat,sys
from pathlib import Path
HERE=Path('/data/heptatorch-26f138-forward-families-unified2662-v2/repository/tests/forward_families_unified2662_v2')
sys.path.insert(0,str(HERE))
import entry,derive,admission
CANDIDATE=Path('/data/heptatorch-26f138-unified-sqrt-l9-2662-candidate01')
def save(path,value):
    with Path(path).open('xb') as stream:stream.write(entry.encoded(value))
def main():
    parser=argparse.ArgumentParser(description=__doc__,allow_abbrev=False)
    for name in ('repository','output','private-prefix'):parser.add_argument('--'+name,type=Path,required=True)
    args=parser.parse_args();repo=args.repository.resolve(strict=True);out=args.output.absolute();out.mkdir(parents=True,exist_ok=False)
    entry.need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'isolated complete preparation')
    paired=CANDIDATE/'paired-v1/report.json';source=CANDIDATE/'source/tools/current_runtime/unified_sqrt_l9_build_v1'
    complete=admission.recheck(paired,source);complete_path=out/'complete-build-before.json';save(complete_path,complete)
    build=Path(json.loads(entry.stable(paired))['builds']['native-first']['path']).resolve(strict=True)
    lock=json.loads(entry.stable(HERE/'source-lock.json'))
    for row in lock['original_source_files']:
        entry.need(entry.identity(entry.stable(repo/row['path'],row['sha256']))=={k:row[k] for k in ('bytes','sha256')},'entire fixed source member')
    candidates=[]
    for directory in ('tests','tools','compatibility'):
        for path in sorted((repo/directory).rglob('*')):
            info=path.lstat();entry.need(not stat.S_ISLNK(info.st_mode),'ordinary source tree')
            if path.is_dir():continue
            entry.need(path.is_file() and path.suffix not in ('.pyc','.pyo'),'ordinary source without import caches')
            if path.relative_to(repo).as_posix()!='tests/qualify_current_runtime.py':candidates.append(path)
    entry.stable(repo/'build/pytorch-reference-support-install.json','32b74c2a7c93f254cff9d252eaefbcfc96466b63691f6b08a843101efe39e742')
    candidates.extend([repo/'build/pytorch-install.json',repo/'build/pytorch-reference-support-install.json'])
    pins={path.relative_to(repo).as_posix():dict(**entry.identity(entry.stable(path)),mode=stat.S_IMODE(path.stat().st_mode)) for path in candidates}
    package={str(path.resolve()):entry.identity(entry.stable(path)) for path in sorted(HERE.rglob('*')) if path.is_file()}
    entry.need(all(not path.is_symlink() for path in HERE.rglob('*')),'complete ordinary frozen package tree')
    rows=[]
    for family in ('typed_index_select',):
        directory=out/family;directory.mkdir();derived=directory/'derivations';derived.mkdir()
        cooked,proof=derive.derive(family);custody,custody_proof=derive.derive_custody(family)
        producers=dict(package);retained={}
        for preparation_path in (Path(__file__),Path(__file__).with_name('source-inverse.json'),Path(__file__).with_name('basis-prepare.py')):
            producers[str(preparation_path.resolve(strict=True))]=entry.identity(entry.stable(preparation_path))
        for rel,pin in pins.items():producers[str(repo/rel)]={k:pin[k] for k in ('bytes','sha256')}
        objects=[(role+'.py',raw) for role,raw in cooked.items()]+[
            ('source-inverse.json',entry.encoded(proof)),('custody-reader.py',custody),('custody-reader-inverse.json',entry.encoded(custody_proof))]
        for name,raw in objects:
            path=derived/name
            with path.open('xb') as stream:stream.write(raw)
            pin=entry.identity(entry.stable(path));producers[str(path)]=pin;retained[name]=dict(path=str(path),**pin)
        config=dict(schema=admission.CONFIG_SCHEMA,family=family,cases=proof['cases'],sessions=proof['sessions'],repository=str(repo),
            build_directory=str(build),paired_build_report=str(paired),source_package=str(source),
            complete_build_before=dict(path=str(complete_path),**entry.identity(entry.stable(complete_path))),
            derivations_directory=str(derived),executed_derivations=retained,producers=producers,
            repository_source_pins=pins,private_prefix=str(args.private_prefix.resolve(strict=True)),
            execution_directory=str(directory/'execution-v1'),original_results_reclassified=False)
        config_path=directory/'admission-config.json';save(config_path,config)
        profile,driver,_,again=entry.install(config_path);inputs=driver.Inputs()
        built=driver.profile(repo,build,entry.identity(entry.stable(build/'build.json'))['sha256'],inputs)
        entry.need(again==proof and len(driver.CASES)==proof['cases'],'whole original population and reversible derivation')
        inputs.recheck();result=dict(status='PASS_SOURCE_AND_COMPLETE_UNIFIED2662_ADMISSION_ONLY',family=family,
            cases=proof['cases'],sessions=proof['sessions'],source_sha256=built['source_sha256'],native_sha256=built['native_sha256'],
            source_inverse=proof,inputs=inputs.records,native_executed=False,Torch_executed=False,numerical_qualification=False)
        save(directory/'source-preflight.json',result);rows.append(dict(family=family,config=str(config_path),source_preflight=entry.identity(entry.stable(directory/'source-preflight.json'))))
        print(json.dumps(rows[-1]),flush=True)
    save(out/'report.json',dict(status='PASS_TYPED_INDEX_SOURCE_PROFILE_RECOVERY_ONLY',rows=rows,cases=sum(lock['families'][f]['cases'] for f in ('typed_index_select',)),numerical_qualification=False))
if __name__=='__main__':main()
