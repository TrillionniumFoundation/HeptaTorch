#!/usr/bin/env python3
"""Rebuild the complete2908 runtime from frozen2876 parts and the exact2835 donor."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import stat
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
INDEX_SHA = '35390325a6bccbff1b7fca2a8feccad04d445b95b35fbdb72f0d1f292d62cd5f'
GRAFT_SHA = '87d5601c8afdbfc27ac3409176d58fa199aec43cb3a2164b63626c2d1b9a5516'
BASE = {'bytes':9389554,'sha256':'66b5d07bdb2cb62f62792309db95ba9d0e7d2a0cef1437fa8347beb4b1c85c95'}
BASE_PARENT = {'bytes':9381699,'sha256':'0b778db8ef648ec5c0335d8dd7e1ab46c37f0ca26c4f6b1c847a2ca32eab68f3'}
DONOR = {'bytes':9401638,'sha256':'12ec3417d71801273b51e27e98db4808d157c7ed2fe688c45496ac7cc60636a0'}
SOURCE = {'bytes':9487277,'sha256':'e7fe1fbab404ddd98d02d3d3e8571612665be896443d4c2f8ec3644438b2ae02'}
HALF_DIRECTORY = 'tools/current_runtime/half_clone2833_profile_v1'
HALF_PROFILE_SHA = '773947fae4ecd704edf0b0585a687464bbc40f5bb503fbd25cbce33a53ca10d6'
HALF_COMPOSER_SHA = '2548341992e9ac5a4930345cf2e54e7d0b4dbe7ba27b9b9d618dbb1c3e461ad1'
VERSION_DIRECTORY = 'tools/current_runtime/typed_leaf_version2873_v1'
LAYOUT_DIRECTORY = 'tools/current_runtime/lowrank_half_clone_layout2835_v1'
PROCESS = 'tools/current_runtime/combined_matmul2806_v1/leaf/process.py'
PROCESS_SHA = '36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523'
CHECKER = VERSION_DIRECTORY+'/basis-source-checker.py'
CHECKER_SHA = '9e0dcb82dfe9f048207bd89e1060ad1923da74a028dce8bc45516ce094bd0ae7'
DIRECT_PINS = {
    VERSION_DIRECTORY+'/compose.py':'4b04a898b67ef6a6a7aa7f349c9afcdc7f2a289d8558fdc57fa56ee8ee11d0f2',
    VERSION_DIRECTORY+'/kernels.hepta':'e8583b020cfc56d536b76b0fcce240f0478dddf38dd9ac8c2f43c13e2d42e678',
    CHECKER:CHECKER_SHA,
    LAYOUT_DIRECTORY+'/compose.py':'7de18bba9ae56c0ec6d12be2c53c3d44006159ac45b84f5fc260e6aac01a0207',
    PROCESS:PROCESS_SHA,
}


def need(value, message):
    if not value:
        raise ValueError(message)


def pin(raw):
    return {'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest()}


def read(path):
    path = Path(path)
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and not path.is_symlink(), 'ordinary source input: '+str(path))
    raw = path.read_bytes()
    after = path.lstat()
    fields = ('st_dev','st_ino','st_mode','st_size','st_mtime_ns','st_ctime_ns')
    need(len(raw)==before.st_size and all(getattr(before,k)==getattr(after,k) for k in fields),
         'source changed during read: '+str(path))
    return raw


def dump(path, value):
    with Path(path).open('x') as stream:
        stream.write(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+'\n')


def module(name, path):
    spec = importlib.util.spec_from_file_location(name,path)
    result = importlib.util.module_from_spec(spec)
    sys.modules[name]=result
    spec.loader.exec_module(result)
    return result


def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,
         'use Python -I -S -B with assertions')
    parser = argparse.ArgumentParser(description=__doc__,allow_abbrev=False)
    parser.add_argument('--output',type=Path,required=True)
    args = parser.parse_args()
    inputs = {}

    def bind(path, expected=None):
        path=Path(path)
        raw=read(path)
        actual=pin(raw)
        if isinstance(expected,str):
            need(actual['sha256']==expected,'SHA-256 mismatch: '+str(path))
        elif expected is not None:
            need(actual==expected,'complete source mismatch: '+str(path))
        resolved=path.resolve(strict=True)
        need(resolved.is_relative_to(ROOT),'repository input required: '+str(path))
        need(str(resolved) not in inputs or inputs[str(resolved)]==actual,'bound source changed: '+str(path))
        inputs[str(resolved)]=actual
        return raw

    bind(Path(__file__))
    bind(HERE/'graft.py',GRAFT_SHA)
    index=json.loads(bind(HERE/'source-index.json',INDEX_SHA))
    need(index['schema']=='heptatorch.complete-hia-source-parts.v1' and
         index['source']==BASE and index['functions']==2876 and index['original_parent']==BASE_PARENT and
         index['snapshot_subject']=='complete2876_parent','complete frozen2876 source index')
    parts=index['parts']
    need(len(parts)==60 and [row['path'] for row in parts]==
         ['source/part-%03d.hepta'%i for i in range(60)],'all sixty ordered source parts')
    payload=[]
    for row in parts:
        raw=bind(HERE/row['path'],{key:row[key] for key in ('bytes','sha256')})
        names=re.findall(rb'^fn ([A-Za-z_][A-Za-z0-9_]*)\(',raw,re.M)
        need(len(names)==row['functions'] and names[0].decode()==row['first_function'] and
             names[-1].decode()==row['last_function'],'complete source part function census')
        payload.append(raw)
    base_raw=b''.join(payload)
    need(pin(base_raw)==BASE and sum(row['functions'] for row in parts)==2876,'entire2876 source rejoined')
    del payload

    half_root=ROOT/HALF_DIRECTORY
    half_profile=json.loads(bind(half_root/'profile.json',HALF_PROFILE_SHA))
    bind(half_root/'compose.py',HALF_COMPOSER_SHA)
    need(half_profile['functions']==2833 and half_profile['composer_sha256']==HALF_COMPOSER_SHA,
         'exact repository Half2833 profile')
    for relative,digest in {**half_profile['source_pins'],**DIRECT_PINS}.items():
        need(not Path(relative).is_absolute() and '..' not in Path(relative).parts,'bounded repository source path')
        bind(ROOT/relative,digest)
    inherited_snapshot=ROOT/half_profile['snapshot_directory']
    inherited_index=json.loads(bind(inherited_snapshot/'source-index.json'))
    for row in inherited_index['parts']:
        need(not Path(row['path']).is_absolute() and '..' not in Path(row['path']).parts,'bounded inherited part')
        bind(inherited_snapshot/row['path'],{key:row[key] for key in ('bytes','sha256')})

    graft=module('training2908_exact_graft',HERE/'graft.py')
    checker=module('training2908_original_source_checker',ROOT/CHECKER)
    base=base_raw.decode('ascii')
    base_functions=graft.bodies(base,2876)
    matches=list(graft.FUNCTION.finditer(base))
    annex_names=[match[1] for match in matches[2873:]]
    need(annex_names==['leafversion2873_initial','leafversion2873_previous_identity_gradient',
                       'leafversion2873_previous_backward'],'complete2876 added helper boundary')
    recovered=base[:matches[2873].start()]
    inverse_aliases={'typedclone2711_identity_gradient':'leafversion2873_previous_identity_gradient',
                     'typed_autograd217_backward':'leafversion2873_previous_backward'}
    for name,alias in inverse_aliases.items():
        original=graft.rename(base_functions[alias],alias,name)
        need(recovered.count(base_functions[name])==1,'unique whole2876 inverse target')
        recovered=recovered.replace(base_functions[name],original,1)
    recovered_raw=recovered.encode('ascii')
    need(pin(recovered_raw)==BASE_PARENT and len(graft.bodies(recovered))==2873,'entire exact2873 source inverse')

    # All snapshot and script inputs are authenticated before creating output.
    output=args.output.resolve()
    output.mkdir(parents=True,exist_ok=False)
    recovered_path=output/'recovered-parent2873.hepta'
    recovered_path.write_bytes(recovered_raw)
    supervisor=module('training2908_original_process_supervisor',ROOT/PROCESS)
    processes=[]
    parent_inputs={str(recovered_path):BASE_PARENT}

    def execute(name, script, arguments):
        directory=output/'processes'/name
        directory.mkdir(parents=True,exist_ok=False)
        command=[sys.executable,'-I','-S','-B',str(script),*map(str,arguments)]
        request={'argv':command,'cwd':str(ROOT),'timeout_seconds':240,
                 'supervisor':str(ROOT/PROCESS),'supervisor_sha256':PROCESS_SHA}
        dump(directory/'request.json',request)
        receipt=supervisor.execute(command,directory,240,cwd=ROOT,mirror_stderr=True)
        need(receipt['argv']==command and receipt['started'] is True and receipt['exit_code']==0 and
             receipt['stdout_EOF'] is True and receipt['stderr_EOF'] is True and
             receipt['forced_cleanup'] is False and not receipt.get('timed_out') and
             not receipt.get('execution_error') and not receipt.get('cleanup_errors') and
             not receipt.get('running_descendants_after_cleanup') and not receipt.get('terminated_process_groups'),
             'complete actual source process: '+name)
        for channel in ('stdout','stderr'):
            need(pin(read(directory/('runner.'+channel)))==
                 {'bytes':receipt[channel+'_bytes'],'sha256':receipt[channel+'_sha256']},
                 'complete source process stream: '+name)
        need(receipt['stderr_bytes']==0 and json.loads(read(directory/'runner.json'))==receipt,
             'clean complete source process receipt: '+name)
        processes.append({'name':name,'request':request,'receipt':receipt,
                          'receipt_pin':pin(read(directory/'runner.json'))})
        for filename in ('aggregate.hepta','source-admission.json'):
            path=output/name/filename
            parent_inputs[str(path)]=pin(read(path))
        return json.loads(read(output/name/'source-admission.json'))

    version=execute('base2876',ROOT/VERSION_DIRECTORY/'compose.py',
                    ['--parent',recovered_path,'--output',output/'base2876'])
    need(read(output/'base2876/aggregate.hepta')==base_raw and version['source']==BASE and
         version['functions']==2876 and version['complete_parent_source_inverse'] is True and
         version['all_function_SSA_and_block_arities_checked'] is True and
         version['native_call_graph_acyclic'] is True and version['no_new_external_calls'] is True,
         'exact original2876 composer and all whole-source predicates')
    half=execute('half2833',half_root/'compose.py',['--output',output/'half2833'])
    need(half['functions']==2833 and half['source_sha256']==half_profile['source_sha256'],
         'actual exact2833 donor ancestor')
    for field,expected in half_profile['admission_required_fields'].items():
        need(type(half.get(field)) is type(expected) and half[field]==expected,'original Half2833 admission '+field)
    for filename,identity in half['inputs'].items():
        bind(Path(filename),identity)
    parent_inputs.update(half['parent_inputs'])
    donor=execute('donor2835',ROOT/LAYOUT_DIRECTORY/'compose.py',
                  ['--parent',output/'half2833/aggregate.hepta','--output',output/'donor2835'])
    donor_raw=read(output/'donor2835/aggregate.hepta')
    need(pin(donor_raw)==DONOR and donor['source']==DONOR and donor['functions']==2835 and
         donor['complete_parent_inverse'] is True and donor['original_unchanged_functions']==2831 and
         donor['all_native_call_arities_and_DAG_checked'] is True,
         'complete exact2835 corrected donor source')
    source,report,delta=graft.compose(base_raw,donor_raw,checker)
    need(pin(source)==SOURCE and report['functions']==2908 and report['complete_parent_inverse'] is True,
         'exact whole2908 composition')
    for filename,identity in {**inputs,**parent_inputs}.items():
        need(pin(read(Path(filename)))==identity,'complete source input unchanged: '+filename)
    (output/'aggregate.hepta').write_bytes(source)
    (output/'complete-delta.hepta').write_bytes(delta)
    report.update(schema='heptatorch.unified-training2908.source.v1',status='PASS_UNIFIED_TRAINING2908_SOURCE_ONLY',
        source_sha256=SOURCE['sha256'],snapshot_source_rejoined_exactly=True,
        snapshot_subject='complete2876_parent',snapshot_parts=60,complete2873_inverse=True,
        original_composer_reexecuted=True,all_original_source_gates_passed=True,
        original_composers_reexecuted=['typed_leaf_version2873_v1','clone_view2774_v1','combined_matmul2806_v1',
            'lowrank_half_clone2832_v1','lowrank_half_clone2833_v1','lowrank_half_clone_layout2835_v1'],
        inputs=inputs,parent_inputs=parent_inputs,actual_source_processes=processes,
        qualification_scope='source and lineage only; this composer does not execute the numerical runtime')
    dump(output/'source-admission.json',report)
    print(json.dumps({key:report[key] for key in ('status','functions','source_sha256','complete_parent_inverse',
        'snapshot_source_rejoined_exactly','all_original_source_gates_passed')},sort_keys=True))
    return 0


if __name__=='__main__':
    raise SystemExit(main())
