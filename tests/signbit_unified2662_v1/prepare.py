#!/usr/bin/env python3
"""Freeze both signbit control contracts before any actual native execution."""
import argparse,json,stat,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import entry,derive,admission,successor
CANDIDATE=Path('/data/heptatorch-26f138-unified-sqrt-l9-2662-candidate01')
def save(path,value):
    with Path(path).open('xb') as f:f.write(entry.encoded(value))
def main():
    p=argparse.ArgumentParser(description=__doc__,allow_abbrev=False)
    for name in ('repository','output','private-prefix'):p.add_argument('--'+name,type=Path,required=True)
    args=p.parse_args();repo=args.repository.resolve(strict=True);out=args.output.absolute();out.mkdir(parents=True,exist_ok=False)
    entry.need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'all isolated preflight predicates')
    paired=CANDIDATE/'paired-v1/report.json';source=CANDIDATE/'source/tools/current_runtime/unified_sqrt_l9_build_v1'
    complete=admission.recheck(paired,source);complete_path=out/'complete-build-before.json';save(complete_path,complete)
    build=Path(json.loads(entry.stable(paired))['builds']['native-first']['path']).resolve(strict=True)
    selected=json.loads(entry.stable(HERE/'original-signbit-source-pins.json'))
    for row in selected['files']:
        b=entry.stable(repo/row['path'],row['sha256']);entry.need(len(b)==row['bytes'],'complete fixed source member')
    pins={}
    candidates=[]
    for directory in ('tests','tools','compatibility'):
        for path in sorted((repo/directory).rglob('*')):
            info=path.lstat();entry.need(not stat.S_ISLNK(info.st_mode),'no source-tree symlinks')
            if path.is_dir():continue
            entry.need(path.is_file() and path.suffix not in ('.pyc','.pyo'),'ordinary source, no generated import cache')
            if path.relative_to(repo).as_posix()=='tests/qualify_current_runtime.py':continue
            candidates.append(path)
    entry.stable(repo/'build/pytorch-reference-support-install.json','32b74c2a7c93f254cff9d252eaefbcfc96466b63691f6b08a843101efe39e742')
    candidates.extend([repo/'build/pytorch-install.json',repo/'build/pytorch-reference-support-install.json'])
    for path in candidates:
        pins[path.relative_to(repo).as_posix()]=dict(**entry.identity(entry.stable(path)),mode=stat.S_IMODE(path.stat().st_mode))
    package={str(path.resolve()):entry.identity(entry.stable(path)) for path in sorted(HERE.iterdir()) if path.is_file()}
    entry.need(len(package)==len(list(HERE.iterdir())),'complete flat source package')
    source_successor=successor.verify()
    package.update(source_successor["inputs"])
    rows=[]
    for variant in derive.VARIANTS:
        directory=out/variant;directory.mkdir();derived=directory/'derivations';derived.mkdir()
        cooked,proof=derive.derive(variant);producer=dict(package);retained={}
        custody,custody_proof=derive.derive_custody()
        for rel,pin in pins.items():producer[str(repo/rel)]={k:pin[k] for k in ('bytes','sha256')}
        for name,raw in [('run.py',cooked['run']),('native.py',cooked['native']),('source-inverse.json',entry.encoded(proof)),
                         ('custody-reader.py',custody),('custody-reader-inverse.json',entry.encoded(custody_proof))]:
            path=derived/name
            with path.open('xb') as f:f.write(raw)
            identity=entry.identity(entry.stable(path));producer[str(path)]=identity;retained[name]=dict(path=str(path),**identity)
        config=dict(schema=admission.CONFIG_SCHEMA,variant=variant,repository=str(repo),build_directory=str(build),
            paired_build_report=str(paired),source_package=str(source),
            complete_build_before=dict(path=str(complete_path),**entry.identity(entry.stable(complete_path))),
            derivations_directory=str(derived),executed_derivations=retained,producers=producer,
            repository_source_pins=pins,private_prefix=str(args.private_prefix.resolve(strict=True)),
            execution_directory=str(directory/'execution-v1'),original_failures_reclassified=False)
        config_path=directory/'admission-config.json';save(config_path,config)
        profile,driver,native,actual_proof=entry.install(config_path)
        inputs=driver.Inputs();built=driver.profile(repo,build,entry.identity(entry.stable(build/'build.json'))['sha256'],inputs)
        entry.need(len(driver.CASES)==97 and actual_proof==proof,'whole unchanged signbit97 population and source inverse')
        inputs.recheck()
        result=dict(status='PASS_COMPLETE_SIGNBIT97_SOURCE_AND_FULL20_CURRENT2662_ADMISSION_ONLY',variant=variant,cases=97,
            case_sha256=driver.CASE_SHA256,source_sha256=built['source_sha256'],native_sha256=built['native_sha256'],
            source_inverse=proof,complete_wrapper_successor=source_successor,inputs=inputs.records,native_executed=False,Torch_executed=False,
            historical800_is_current_image=False,numerical_qualification=False,old_failed_staging_reclassified=False)
        save(directory/'source-preflight.json',result)
        rows.append(dict(variant=variant,config=str(config_path),source_preflight=entry.identity(entry.stable(directory/'source-preflight.json'))))
        print(json.dumps(rows[-1]),flush=True)
    save(out/'report.json',dict(status='PASS_BOTH_SIGNBIT97_SOURCE_PROFILES_ONLY',rows=rows,numerical_qualification=False))
if __name__=='__main__':main()
