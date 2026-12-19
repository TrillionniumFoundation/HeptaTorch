#!/usr/bin/env python3
"""Check complete frozen actual source/physical schemas using a synthetic destination only."""
import argparse,importlib.util,json,stat
from pathlib import Path
HERE=Path(__file__).resolve().parent
def module(name):
    spec=importlib.util.spec_from_file_location('adam_order_'+name,HERE/(name+'.py'))
    result=importlib.util.module_from_spec(spec);spec.loader.exec_module(result);return result
R=module('complete_source_rebinding');J=module('source_binding')
def read(path,wanted):
    before=path.lstat();R.need(stat.S_ISREG(before.st_mode) and before.st_nlink==1 and not path.is_symlink(),
        'ordinary entire preserved report')
    raw=path.read_bytes();after=path.lstat()
    R.need(all(getattr(before,k)==getattr(after,k) for k in
        ('st_dev','st_ino','st_size','st_mode','st_nlink','st_mtime_ns','st_ctime_ns')) and
        stat.S_IMODE(before.st_mode)==0o644 and R.pin(raw)==wanted,'complete stable actual report bytes and mode')
    return raw
def main():
    p=argparse.ArgumentParser(allow_abbrev=False)
    for name in ('source-report','physical-report','verifier-report','output'):p.add_argument('--'+name,type=Path,required=True)
    a=p.parse_args()
    source_raw=read(a.source_report,{'bytes':1852008,'sha256':'4aa61f33a5429ef08d848a5252c43c45b8bd967dc61fe8fa35344d131d9c4a1e'})
    physical_raw=read(a.physical_report,{'bytes':576632,'sha256':'6a18403e1e20750ac937aeaf293e2743c935b32cd79d3159c267632d5e15de68'})
    verifier_raw=read(a.verifier_report,{'bytes':1406476,'sha256':'539008ba2c803787e2f530071fd03c5544714dca0d9bdcee5d9f271305a7b8f4'})
    source=json.loads(source_raw);physical=json.loads(physical_raw)
    R.need(R.encoded(source)==source_raw and R.encoded(physical)==physical_raw,'both whole raw actual reports canonical')
    before='/tmp/HeptaTorch-combined-core3700-adam-order-source-H-v2/source'
    after='/synthetic-adam-order-full-actual-schema/independent-source'
    repeated,paths,dependencies=R.source_transform(source,before,after)
    back,reverse_paths,reverse_dependencies=R.source_transform(repeated,after,before)
    R.need(R.encoded(back)==source_raw and len(paths)==len(reverse_paths)==96 and
        len(dependencies)==len(reverse_dependencies)==13,'entire actual source schema inverse')
    changed,physical_paths,physical_dependencies=R.physical_transform(physical,source,repeated,before,after)
    restored,inverse_paths,inverse_dependencies=R.physical_transform(changed,repeated,source,after,before)
    R.need(R.encoded(restored)==physical_raw and len(physical_paths)==len(inverse_paths)==224 and
        len(physical_dependencies)==len(inverse_dependencies)==16,'entire actual physical schema inverse')
    chain=J.check_verifier(json.loads(verifier_raw))
    report={'status':'PASS_COMPLETE_ACTUAL_SOURCE_AND_PHYSICAL_SCHEMA_SYNTHETIC_ROOT_INVERSE_ONLY',
        'source':R.pin(source_raw),'physical':R.pin(physical_raw),'complete_actual_verifier':R.pin(verifier_raw),
        'source_path_changes':96,'physical_path_changes':224,'source_dependency_slots':13,'physical_dependency_slots':16,
        'complete_actual_verifier_chain':chain,'actual_composer_reexecuted':False,
        'physical_source_tree_reread':False,'numeric_qualification':False}
    with a.output.open('xb') as stream:stream.write(R.encoded(report))
    a.output.chmod(0o644)
    print(json.dumps({'status':report['status'],'report':R.pin(R.encoded(report))},sort_keys=True))
if __name__=='__main__':main()
