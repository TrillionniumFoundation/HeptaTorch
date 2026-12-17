#!/usr/bin/env python3
"""Rebuild typed training2962 from the complete2908 profile and original successors."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import stat
import sys

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
BASE_DIRECTORY='tools/current_runtime/typed_training2908_v1'
BASE_PROFILE_SHA='0b51915b1889ae0f0555d7daea3c81ea080be125a1f080e49260b11b29d425dd'
BASE_COMPOSER_SHA='d0fb7c9af8105ba9889988c9142775a845f79972d60fc81548c409a84a9bef13'
GRAFT_SHA='45afda8bb99aeff801b4f38946ec2708114ecbd14d2784f9e48df725a86ee39d'
STRIDES_DIRECTORY='tools/current_runtime/lowrank_half_leaf_strides2909_v1'
RETAINED_DIRECTORY='tools/current_runtime/lowrank_half_retained_layout2914_v1'
CLONE_DIRECTORY='tools/current_runtime/f64_clone_input_matmul_ad_v1'
UNARY_DIRECTORY='tools/current_runtime/f64_unary_input_matmul_ad_v1'
PROCESS='tools/current_runtime/combined_matmul2806_v1/leaf/process.py'
PROCESS_SHA='36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523'
CHECKER='tools/current_runtime/typed_leaf_version2873_v1/basis-source-checker.py'
CHECKER_SHA='9e0dcb82dfe9f048207bd89e1060ad1923da74a028dce8bc45516ce094bd0ae7'
DIRECT_PINS={
    STRIDES_DIRECTORY+'/compose.py':'46e143b5d418c11275b77d290cfa62908c8d1b976366d3b13d94fcbe982d554f',
    RETAINED_DIRECTORY+'/compose.py':'a87cc5ee8c47c9fbf94c8f59e2bc5c6484b0ed51b750be2054a238b764d7f021',
    CLONE_DIRECTORY+'/compose.py':'3c1abf3e96465b7d89b99f2d6e93fcee9dbe62eb873f544421d1f261ca17fcc3',
    CLONE_DIRECTORY+'/basis-hia-dsl.py':'22d882f38c00fed7d62746eb9d5c7f59826d900a4ba9f0cd84e7d7998a7c1e77',
    UNARY_DIRECTORY+'/compose.py':'55226fdd5784d0c872695ce54e85a9d830e6a8b9447d90e85b337349c6ef4b65',
    UNARY_DIRECTORY+'/basis-hia-dsl.py':'22d882f38c00fed7d62746eb9d5c7f59826d900a4ba9f0cd84e7d7998a7c1e77',
    PROCESS:PROCESS_SHA,CHECKER:CHECKER_SHA,
}
PINS={
    'base2908':{'bytes':9487277,'sha256':'e7fe1fbab404ddd98d02d3d3e8571612665be896443d4c2f8ec3644438b2ae02'},
    'base2909':{'bytes':9490088,'sha256':'950051d1ef70821d56a4707aed7b13bfa17e0291189f69321ffb1cdc0063c031'},
    'base2914':{'bytes':9503602,'sha256':'78fcc927f4f2cd40cf4244fc085511f8648797c6a3386a8459b68bb47b46539e'},
    'parent2806':{'bytes':9324076,'sha256':'5b8fba1a1f17792e0964a1223b1e0a17868946026704b4a50baeceaa4048057e'},
    'donor2845':{'bytes':9470239,'sha256':'454104bf3d053f63a24ebf3604c83a5ecfe63b0385398beb0d1afac8db7b05d5'},
    'donor2850':{'bytes':9482881,'sha256':'a570c2f9dcb71bb73c7267c05bf65973a8a4f93d492b731143e452795d8e990f'},
    'source':{'bytes':9680608,'sha256':'4836bfe73403e3cbd3e46d7f0310d54a0ccf8853095d59b5b79a25421d329441'},
}


def need(value,message):
    if not value:raise ValueError(message)


def pin(raw):
    return {'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest()}


def read(path):
    path=Path(path);before=path.lstat()
    need(stat.S_ISREG(before.st_mode) and not path.is_symlink(),'ordinary source input: '+str(path))
    raw=path.read_bytes();after=path.lstat()
    fields=('st_dev','st_ino','st_mode','st_size','st_mtime_ns','st_ctime_ns')
    need(len(raw)==before.st_size and all(getattr(before,k)==getattr(after,k) for k in fields),
         'source changed during read: '+str(path))
    return raw


def dump(path,value):
    with Path(path).open('x') as stream:
        stream.write(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+'\n')


def module(name,path):
    spec=importlib.util.spec_from_file_location(name,path)
    result=importlib.util.module_from_spec(spec);sys.modules[name]=result
    spec.loader.exec_module(result);return result


def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,
         'use Python -I -S -B with assertions')
    parser=argparse.ArgumentParser(description=__doc__,allow_abbrev=False)
    parser.add_argument('--output',type=Path,required=True);args=parser.parse_args()
    inputs={}
    def bind(path,expected=None):
        path=Path(path);raw=read(path);actual=pin(raw)
        if isinstance(expected,str):need(actual['sha256']==expected,'SHA-256 mismatch: '+str(path))
        elif expected is not None:need(actual==expected,'complete source mismatch: '+str(path))
        resolved=path.resolve(strict=True)
        need(resolved.is_relative_to(ROOT),'repository source input required: '+str(path))
        need(str(resolved) not in inputs or inputs[str(resolved)]==actual,'bound input changed: '+str(path))
        inputs[str(resolved)]=actual;return raw
    bind(Path(__file__));bind(HERE/'graft.py',GRAFT_SHA)
    base_root=ROOT/BASE_DIRECTORY
    base_profile=json.loads(bind(base_root/'profile.json',BASE_PROFILE_SHA))
    bind(base_root/'compose.py',BASE_COMPOSER_SHA)
    need(base_profile['functions']==2908 and base_profile['composer_sha256']==BASE_COMPOSER_SHA and
         base_profile['source_sha256']==PINS['base2908']['sha256'],'complete fixed2908 profile')
    all_pins={**base_profile['source_pins'],**DIRECT_PINS}
    for relative,digest in all_pins.items():
        need(not Path(relative).is_absolute() and '..' not in Path(relative).parts,'bounded repository input')
        bind(ROOT/relative,digest)
    snapshots=[]
    for relative in sorted(all_pins):
        if not relative.endswith('/source-index.json'):continue
        index_path=ROOT/relative;index=json.loads(bind(index_path,all_pins[relative]))
        need(index['schema']=='heptatorch.complete-hia-source-parts.v1','complete inherited snapshot schema')
        payload=[]
        for part in index['parts']:
            need(not Path(part['path']).is_absolute() and '..' not in Path(part['path']).parts,'bounded inherited source part')
            raw=bind(index_path.parent/part['path'],{key:part[key] for key in ('bytes','sha256')})
            need(len(re.findall(rb'^fn ',raw,re.M))==part['functions'],'complete inherited part census')
            payload.append(raw)
        need(pin(b''.join(payload))==index['source'] and sum(p['functions'] for p in index['parts'])==index['functions'],
             'complete inherited snapshot rejoined')
        snapshots.append({'path':relative,'source':index['source'],'parts':len(index['parts']),'functions':index['functions']})
    need(len(snapshots)==2 and sorted(s['functions'] for s in snapshots)==[2774,2876],
         'both complete existing ancestor snapshots without duplicate source copies')

    output=args.output.resolve();output.mkdir(parents=True,exist_ok=False)
    supervisor=module('training2962_fixed_source_supervisor',ROOT/PROCESS)
    processes=[];parent_inputs={}
    def execute(name,script,arguments):
        log=output/'processes'/name;log.mkdir(parents=True,exist_ok=False)
        command=[sys.executable,'-I','-S','-B',str(script),*map(str,arguments)]
        request={'argv':command,'cwd':str(ROOT),'timeout_seconds':240,
                 'supervisor':str(ROOT/PROCESS),'supervisor_sha256':PROCESS_SHA}
        dump(log/'request.json',request)
        receipt=supervisor.execute(command,log,240,cwd=ROOT,mirror_stderr=True)
        need(receipt['argv']==command and receipt['started'] is True and receipt['exit_code']==0 and
             receipt['stdout_EOF'] is True and receipt['stderr_EOF'] is True and
             receipt['forced_cleanup'] is False and not receipt.get('timed_out') and
             not receipt.get('execution_error') and not receipt.get('cleanup_errors') and
             not receipt.get('running_descendants_after_cleanup') and not receipt.get('terminated_process_groups'),
             'complete successful actual source process: '+name)
        for channel in ('stdout','stderr'):
            need(pin(read(log/('runner.'+channel)))==
                 {'bytes':receipt[channel+'_bytes'],'sha256':receipt[channel+'_sha256']},'complete source stream: '+name)
        need(receipt['stderr_bytes']==0 and json.loads(read(log/'runner.json'))==receipt,'complete clean source receipt: '+name)
        processes.append({'name':name,'request':request,'receipt':receipt,'receipt_pin':pin(read(log/'runner.json'))})
        for filename in ('aggregate.hepta','source-admission.json'):
            path=output/name/filename;parent_inputs[str(path)]=pin(read(path))
        report=json.loads(read(output/name/'source-admission.json'))
        need(pin(read(output/name/'aggregate.hepta'))==PINS[name] and report['source']==PINS[name],
             'complete exact emitted original source: '+name)
        return report
    base=execute('base2908',base_root/'compose.py',['--output',output/'base2908'])
    need(base['functions']==2908,'complete2908 function count')
    for field,expected in base_profile['admission_required_fields'].items():
        need(type(base.get(field)) is type(expected) and base[field]==expected,'original2908 admission: '+field)
    for filename,identity in base['inputs'].items():bind(Path(filename),identity)
    parent_inputs.update(base['parent_inputs'])
    strides=execute('base2909',ROOT/STRIDES_DIRECTORY/'compose.py',
                    ['--parent',output/'base2908/aggregate.hepta','--output',output/'base2909'])
    need(strides['functions']==2909 and strides['complete_parent_inverse'] is True and
         strides['original_unchanged_functions']==2907,'complete original2909 leaf stride gate')
    retained=execute('base2914',ROOT/RETAINED_DIRECTORY/'compose.py',
                     ['--parent',output/'base2909/aggregate.hepta','--output',output/'base2914'])
    need(retained['functions']==2914 and retained['complete_parent_inverse'] is True and
         retained['original_unchanged_functions']==2905 and retained['all_native_call_arities_and_DAG_checked'] is True,
         'complete original2914 retained-layout gate')
    ancestor=output/'base2908/half2833/parent2806/aggregate.hepta'
    need(pin(read(ancestor))==PINS['parent2806'],'actual already-reconstructed common2806 ancestor')
    parent_inputs[str(ancestor)]=PINS['parent2806']
    clone=execute('donor2845',ROOT/CLONE_DIRECTORY/'compose.py',
                  ['--parent',ancestor,'--output',output/'donor2845'])
    need(clone['functions']==2845 and clone['whole_parent_inverse'] is True and
         clone['complete_parent_inverse'] is True and clone['native_call_arity_checked'] is True and
         clone['native_call_DAG_checked'] is True,'complete original2845 clone/matmul gate')
    unary=execute('donor2850',ROOT/UNARY_DIRECTORY/'compose.py',
                  ['--parent',output/'donor2845/aggregate.hepta','--output',output/'donor2850'])
    need(unary['functions']==2850 and unary['whole_parent_inverse'] is True and
         unary['native_call_arity_checked'] is True and unary['native_call_DAG_checked'] is True,
         'complete original2850 unary-input gate')
    graft=module('training2962_fixed_graft',HERE/'graft.py')
    checker=module('training2962_fixed_source_checker',ROOT/CHECKER)
    source,report,delta=graft.generate(read(output/'base2914/aggregate.hepta'),read(output/'donor2850/aggregate.hepta'),checker)
    need(pin(source)==PINS['source'] and report['functions']==2962,'exact full2962 source')
    for filename,identity in {**inputs,**parent_inputs}.items():
        need(pin(read(Path(filename)))==identity,'whole source input unchanged: '+filename)
    (output/'aggregate.hepta').write_bytes(source);(output/'complete-delta.hepta').write_bytes(delta)
    report.update(schema='heptatorch.unified-training2962.source.v1',status='PASS_UNIFIED_TRAINING2962_SOURCE_ONLY',
        source_sha256=PINS['source']['sha256'],whole_native_callgraph_acyclic=report['full_call_graph_acyclic'],
        all_new_direct_call_arities_verified=report['all_native_call_arities_valid'],
        snapshot_source_rejoined_exactly=True,snapshot_subject='complete2876_parent',snapshot_parts=60,
        inherited_snapshots=snapshots,original_composer_reexecuted=True,all_original_source_gates_passed=True,
        original_composers_reexecuted=base['original_composers_reexecuted']+
          ['lowrank_half_leaf_strides2909_v1','lowrank_half_retained_layout2914_v1',
           'f64_clone_input_matmul_ad_v1','f64_unary_input_matmul_ad_v1'],
        inputs=inputs,parent_inputs=parent_inputs,actual_source_processes=processes,
        qualification_scope='source and lineage only; this composer does not execute the numerical runtime')
    dump(output/'source-admission.json',report)
    print(json.dumps({key:report[key] for key in ('status','functions','source_sha256','complete_parent_inverse',
        'snapshot_source_rejoined_exactly','all_original_source_gates_passed')},sort_keys=True))
    return 0

if __name__=='__main__':raise SystemExit(main())
