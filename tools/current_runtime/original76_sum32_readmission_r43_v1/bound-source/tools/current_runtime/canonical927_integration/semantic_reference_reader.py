"""Full fixed-wheel custody and literal-input admission for sixteen successors."""
import ast
import hashlib
import importlib.util
import json
from pathlib import Path
import stat
import sys
import types

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
ROLE='tools/current_runtime/canonical927_integration/semantic_reference.py'
LOCATOR='build/canonical933-semantic-reference.json'
sha=lambda raw:hashlib.sha256(raw).hexdigest()


def need(value,message):
    if not value:raise ValueError(message)


def load(path,name,bind):
    bind(path)
    spec=importlib.util.spec_from_file_location(name,path)
    module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
    return module


def custody_reader(root,inputs,derived_path):
    raw=inputs.bind(root/'tests/pinned_reference_custody.py')
    substitutions=[
        ("require(script_relative.startswith('tests/') and script_relative.endswith('/reference.py')\n            and '..' not in PurePosixPath(script_relative).parts,'fixed reference script role')",
         "require(((script_relative.startswith('tests/') and script_relative.endswith('/reference.py'))\n             or script_relative == _semantic_reference_role)\n            and '..' not in PurePosixPath(script_relative).parts,'fixed reference script role')"),
        ("parent_script==bind(repo/PurePosixPath(script_relative).with_name('run.py'))","parent_script==bind(_semantic_runner_path)"),
        ("parent['script']['path']==paths['repository']+'/'+str(PurePosixPath(script_relative).with_name('run.py'))","parent['script']['path']==str(_semantic_runner_path)"),
    ]
    result=raw
    for before,after in substitutions:
        before,after=before.encode(),after.encode();need(result.count(before)==1,'one exact reference-role substitution')
        result=result.replace(before,after,1)
    restored=result
    for before,after in reversed(substitutions):
        before,after=before.encode(),after.encode();need(restored.count(after)==1,'one exact reference-role inverse')
        restored=restored.replace(after,before,1)
    need(restored==raw,'whole original custody inverse')
    def functions(data):
        lines=data.splitlines(keepends=True)
        return {n.name:b''.join(lines[n.lineno-1:n.end_lineno]) for n in ast.parse(data).body if isinstance(n,ast.FunctionDef)}
    old,new=functions(raw),functions(result)
    need(old.keys()==new.keys() and [n for n in old if old[n]!=new[n]]==['read'],
         'all original custody producer, snapshot, process and eleven-predicate functions unchanged')
    if derived_path.exists():need(inputs.bind(derived_path)==result,'exact retained derived custody bytes')
    else:derived_path.write_bytes(result);inputs.bind(derived_path,sha(result))
    proof=dict(original_sha256=sha(raw),derived_sha256=sha(result),whole_file_inverse_exact=True,
        changed_functions=['read'],substitutions=[dict(before=a,after=b) for a,b in substitutions],
        unchanged_function_sha256={n:sha(old[n]) for n in old if n!='read'},native_execution_performed=False)
    module=types.ModuleType('canonical933_semantic_custody_reader')
    module.__dict__.update(__file__=str(root/'tests/pinned_reference_custody.py'),
        _semantic_reference_role=ROLE,_semantic_runner_path=HERE/'semantic_reference_runner.py')
    exec(compile(result,str(derived_path),'exec'),module.__dict__)
    return module,proof


def read(root,directory,execution,inputs,custody=None):
    root,directory,execution=[Path(x).resolve(strict=True) for x in (root,directory,execution)]
    need(root==ROOT,'same physical successor source repository')
    inputs.bind(Path(__file__).resolve())
    cases=load(HERE/'semantic_cases.py','canonical933_semantic_literal_cases',inputs.bind)
    if custody is None:
        custody,proof=custody_reader(root,inputs,execution/'custody-reader.py')
        need(json.loads(inputs.bind(execution/'custody-derivation.json'))==proof,'complete retained role-only custody inverse')
    raw=inputs.bind(directory/'report.json');report=json.loads(raw)
    need(report['schema']=='heptatorch.canonical933.semantic-reference.v1'
        and report['status']=='OBSERVED_CANONICAL933_SEMANTIC16'
        and report['cases']==report['expected_cases']==len(report['rows'])==16
        and report['case_sha256']==cases.CASE_SHA256 and report['counts']==cases.COUNTS
        and report['failures']==[] and report['Torch_executed'] is True
        and report['production_oracle_qualified'] is True and report['inputs_unchanged'] is True
        and report['rng_unchanged'] is True and report['allow_unverified_local'] is False
        and report['native_executed'] is report['compiler_executed'] is report['host_expected_values_computed'] is False
        and report['requested_cpu_capability']==report['cpu_environment']=='avx2'
        and report['cpu_capability']=='AVX2' and report['torch_threads']==1,
        'all16 fresh real Torch observations under the unchanged fixed reference policy')
    admission=custody.read(root,directory,execution,report,inputs.bind,ROLE,allow=False)
    need(admission['original_eleven_checks_recomputed_from_raw_inputs'] is True,'all eleven original oracle checks re-evaluated')
    for spelling,pin in report['inputs'].items():
        path=Path(spelling);data=inputs.bind(path,pin['sha256'])
        need(pin==dict(path=spelling,bytes=len(data),sha256=sha(data),mode=stat.S_IMODE(path.stat().st_mode)),
             'complete unchanged actual reference input and mode')
    def blob(item):
        need(set(item)=={'path','bytes','sha256'} and item['path']=='blobs/'+item['sha256']+'.bin','content-addressed actual Torch bytes')
        data=inputs.bind(directory/item['path'],item['sha256']);need(len(data)==item['bytes'],'complete actual storage/logical bytes')
        return data
    half_neg={};half47={}
    for index,(literal,row) in enumerate(zip(cases.CASES,report['rows'])):
        need(row==json.loads(inputs.bind(directory/('case-%03d.json'%index))) and row['index']==index
            and row['spec']==literal and row['source_unchanged'] is row['actual_Torch_success'] is True
            and row['host_expected_values_computed'] is False,'exact original literal control mapping and physical row')
        isview=literal['kind']=='view'
        need(row['aliases']==dict(fresh_tensor=True,shared_storage=isview,original_root_base=True)
            and row['root_alive_after_public_root_release'] is isview
            and row['root_dead_after_final_result_release'] is True
            and row['result_after_public_root_release']==row['result'],'actual root lifetime and complete surviving result')
        for role in ('input','result','result_after_public_root_release'):
            value=row[role]
            need(value['dtype']=='torch.'+cases.DTYPES[literal['dtype']] and value['shape']==[2]
                and value['strides']==[1] and value['storage_offset']==value['version']==0
                and value['numel']==2 and value['element_size']==2 and value['storage_bytes']==4
                and value['requires_grad'] is value['history_present'] is value['retains_grad'] is False
                and value['is_leaf'] is True and value['is_view'] is (isview and role!='input'),
                'all independently observed no-AD geometry, version and alias metadata')
            blob(value['logical']);blob(value['storage'])
        need(blob(row['input']['logical'])==blob(row['input']['storage'])==cases.raw_input(literal),
             'actual Torch source contains precisely the old request literal bits')
        if literal['group']=='half_neg':half_neg[literal['original_case_index'],literal['operation']]=row
        else:half47[literal['label']]=row
    return dict(report=report,report_sha256=sha(raw),reference_directory=str(directory),reference_execution=str(execution),
        blob=blob,admission=admission,half_neg=half_neg,half47=half47,case_sha256=cases.CASE_SHA256,counts=cases.COUNTS)


def read_locator(root,inputs):
    raw=inputs.bind(Path(root)/LOCATOR);locator=json.loads(raw)
    need(locator['schema']=='heptatorch.canonical933.semantic-reference-locator.v1'
        and locator['status']=='OBSERVED_STRICT_TORCH16_ONLY'
        and locator['native_execution_performed'] is False,'exact explicit additional-reference scope')
    directory,execution=Path(locator['reference_directory']),Path(locator['reference_execution'])
    inputs.bind(directory/'report.json',locator['reference_sha256'])
    inputs.bind(execution/'process.json',locator['process_sha256'])
    inputs.bind(HERE/'semantic_reference_runner.py',locator['runner_sha256'])
    result=read(root,directory,execution,inputs)
    need(result['case_sha256']==locator['case_sha256'],'same predeclared sixteen reference rows')
    result['locator_sha256']=sha(raw)
    return result
