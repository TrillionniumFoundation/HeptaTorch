"""Freeze explicit original negation/control source transitions; execute no tensors."""
import json,stat,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import negation_source as source
PARENT=Path('/data/heptatorch-26f138-typedrelu776-unified2662-v2')
OUT=Path('/data/heptatorch-26f138-negation-unified2662-v1')
def stable(path):
    before=path.lstat();source.need(stat.S_ISREG(before.st_mode) and not path.is_symlink(),'ordinary complete source')
    raw=path.read_bytes();after=path.lstat()
    fields=lambda s:(s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns)
    source.need(fields(before)==fields(after) and len(raw)==before.st_size,'entire stable source')
    return raw
def save(path,value):
    with path.open('xb') as stream:stream.write(source.encoded(value))
def main():
    source.need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'isolated exact source transition')
    source.need(HERE==OUT/'source/tests/negation_unified2662_v1','explicit new package root')
    parent=PARENT/'preflight/admission-config.json';parent_raw=stable(parent)
    source.need(source.identity(parent_raw)==dict(bytes=22670,sha256='d2d8c5eaf98b38da3e4e22a3e1caa4aabc1d329933a8863caffe95c6f95c2c0a'),
                'complete already observed original common2662 parent configuration')
    cfg=json.loads(parent_raw);repo=Path(cfg['repository']);shared={}
    for path in sorted(HERE.iterdir()):
        source.need(path.is_file() and not path.is_symlink() and path.suffix not in ('.pyc','.pyo'),'complete ordinary source package')
        shared[str(path)]=dict(**source.identity(stable(path)),mode=stat.S_IMODE(path.stat().st_mode))
    for name in ('entry.py','derive.py','admission.py','native_controls.py','reference_custody.py','reference_environment.py'):
        path=repo/'tests/typedrelu776_unified2662_v1'/name
        shared[str(path)]=dict(**source.identity(stable(path)),mode=stat.S_IMODE(path.stat().st_mode))
    shared[str(parent)]=dict(**source.identity(parent_raw),mode=stat.S_IMODE(parent.stat().st_mode))
    rows=[]
    for family,count in source.COUNTS.items():
        directory=OUT/'preflight'/family;directory.mkdir(parents=True,exist_ok=False)
        body,inverse=source.derive(family)
        original=repo/'tests'/family/'run.py'
        source.need(stable(original)==stable(HERE/('basis-'+family+'-run.py')),'all original executable source bytes unchanged')
        with (directory/'derived-run.py').open('xb') as stream:stream.write(body)
        save(directory/'source-inverse.json',inverse)
        producers=dict(shared)
        for path in (original,directory/'derived-run.py',directory/'source-inverse.json'):
            producers[str(path)]=dict(**source.identity(stable(path)),mode=stat.S_IMODE(path.stat().st_mode))
        references={}
        for role,relative in (('relu','relu-reference'),('unary','unary-reference')):
            path=PARENT/'execution-v1'/relative/'report.json';raw=stable(path)
            process=PARENT/'execution-v1/processes'/(role+'-reference')/'process.json'
            references[role]=dict(directory=str(path.parent),execution=str(process.parent),
                report=dict(path=str(path),**source.identity(raw)),process=dict(path=str(process),**source.identity(stable(process))))
            source.need(json.loads(raw)['cases']==(776 if role=='relu' else 15),'complete actual shared reference population')
        current=dict(schema='heptatorch.negation-unified2662.admission.v1',family=family,cases=count,repository=str(repo),
            parent_config=dict(path=str(parent),**source.identity(parent_raw)),build_directory=cfg['build_directory'],
            private_prefix=cfg['private_prefix'],execution_directory=str(directory/'execution-v1'),
            pure_directory=str(directory/'pure-v1'),source_directory=str(HERE),producers=producers,
            derived_driver=dict(path=str(directory/'derived-run.py'),**source.identity(body)),
            inverse=dict(path=str(directory/'source-inverse.json'),**source.identity(source.encoded(inverse))),
            shared_references=references,original_results_reclassified=False,numerical_qualification=False,
            original_cases_and_negation_numerical_predicates_unchanged=True)
        path=directory/'admission-config.json';save(path,current)
        rows.append(dict(family=family,cases=count,config=dict(path=str(path),**source.identity(stable(path))),
                         source_inverse=inverse,native_executed=False,Torch_executed=False))
    result=dict(status='PASS_COMPLETE_NEGATION_SOURCE_INVERSES_ONLY',families=rows,
                native_executed=False,Torch_executed=False,current_complete_build_admission_deferred_to_actual_entry=True,
                full_pytorch_rewrite_complete=False)
    save(OUT/'source-stage.json',result)
    print(json.dumps(dict(status=result['status'],families=[dict(family=x['family'],cases=x['cases']) for x in rows])),flush=True)
if __name__=='__main__':main()
