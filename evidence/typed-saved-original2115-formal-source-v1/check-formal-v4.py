#!/usr/bin/env python3
"""Read-only whole-source/derivation and actual formal SOURCE verification; no compiler/native."""
import argparse
import ast
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import re
import stat
import subprocess
import sys

def need(ok, message):
    if not ok: raise AssertionError(message)

def pin(raw):
    return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),
                git_blob_sha1=hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest())

def body(text, name):
    node=next(n for n in ast.parse(text).body if isinstance(n,ast.FunctionDef) and n.name==name)
    return ''.join(text.splitlines(keepends=True)[node.lineno-1:node.end_lineno])

def load(path,name):
    spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec)
    sys.modules[name]=m;spec.loader.exec_module(m);return m

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--package',type=Path,required=True)
    ap.add_argument('--formal-source',type=Path,required=True);ap.add_argument('--output',type=Path,required=True);args=ap.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         'isolated source-only assertion checker')
    B=args.package.resolve(strict=True);R=B/'repository';N='tools/ci/typed_saved_original2115_cold_v1'
    original=json.loads((B/'frozen-inputs.json').read_bytes())
    manifest=json.loads((B/'production-manifest.json').read_bytes())
    expected=json.loads((B/'workflow-inputs.json').read_bytes())
    inverse=json.loads((B/'complete-module-inverse.json').read_bytes())
    need(len(manifest)==9 and len(expected)==33,'nine complete formal files,33 workflow input files')
    read_before={};modules={};executed=[]
    def read(path, expected_pin=None):
        path=Path(path);s=path.lstat();need(stat.S_ISREG(s.st_mode) and not path.is_symlink(),('regular input',str(path)))
        raw=path.read_bytes();t=path.lstat()
        sig=lambda x:(x.st_dev,x.st_ino,x.st_mode,x.st_size,x.st_mtime_ns,x.st_ctime_ns,x.st_nlink)
        need(sig(s)==sig(t) and len(raw)==s.st_size,('stable complete input',str(path)))
        if expected_pin is not None:need(pin(raw)==expected_pin,('entire fixed identity',str(path)))
        value=(pin(raw),sig(s));key=str(path)
        need(key not in read_before or read_before[key]==value,('same current physical record',key));read_before[key]=value
        return raw
    for n,p in {**expected,**manifest}.items():
        raw=read(R/n,p)
        if n.endswith('.py'):ast.parse(raw,filename=n);modules[n]=pin(raw)
    changed=[]
    need({r['path'] for r in inverse['derivations']}==set(manifest),'full nine-file inverse domain')
    for d in inverse['derivations']:
        before,after=d['before'],d['after'];oldpath=('.github/workflows/typed-saved2090-source-cold.yml' if d['path'].startswith('.github/')
            else 'tools/ci/typed_saved2090_cold_v1/'+Path(d['path']).name.replace('artifacts39.py','artifacts38.py'))
        need(before==original['formal_parent'][oldpath] and after.encode()==read(R/d['path']),('whole exact endpoints',d['path']))
        need(pin(before.encode())==d['before_pin'] and pin(after.encode())==d['after_pin'],'full endpoint hashes')
        a=before.splitlines(keepends=True);b=after.splitlines(keepends=True)
        forward=list(a);backward=list(b)
        for e in reversed(d['edits']):
            need(''.join(forward[e['before_start']:e['before_end']])==e['before'],'whole forward region')
            forward[e['before_start']:e['before_end']]=e['after'].splitlines(keepends=True)
            need(''.join(backward[e['after_start']:e['after_end']])==e['after'],'whole inverse region')
            backward[e['after_start']:e['after_end']]=e['before'].splitlines(keepends=True)
        need(''.join(forward)==after and ''.join(backward)==before,'entire file inverse equality')
        changed.append(dict(path=d['path'],edits=len(d['edits']),before=d['before_pin'],after=d['after_pin']))
    for name,count in [('build.py',11),('source.py',9),('pair.py',9)]:
        a=original['formal_parent']['tools/ci/typed_saved2090_cold_v1/'+name];b=read(R/N/name).decode()
        actual=[n.name for n in ast.parse(a).body if isinstance(n,ast.FunctionDef) and body(a,n.name)==body(b,n.name)]
        need(actual==inverse['unchanged_helpers'][name] and len(actual)==count,('all unchanged old helpers',name))
    build=load(R/N/'build.py','formal2115_checker_build');reader=load(R/N/'artifacts39.py','formal2115_checker_reader')
    oldbuild=ast.parse(original['formal_parent']['tools/ci/typed_saved2090_cold_v1/build.py'])
    oldconst={}
    for n in oldbuild.body:
        if isinstance(n,ast.Assign) and len(n.targets)==1 and isinstance(n.targets[0],ast.Name):
            try:oldconst[n.targets[0].id]=ast.literal_eval(n.value)
            except (ValueError,TypeError):
                if n.targets[0].id in ('PROCESS_LIMITS','BACKEND_LIMITS','TOOL_PINS'):
                    need(all(isinstance(x,(ast.Dict,ast.Constant,ast.BinOp,ast.LShift,ast.Mult,ast.Add,ast.Sub,ast.Load,ast.Call,ast.Name,ast.keyword))
                             for x in ast.walk(n.value)) and all(not isinstance(x,ast.Name) or x.id=='dict' for x in ast.walk(n.value)), 'only frozen dict and literal integer resource arithmetic')
                    oldconst[n.targets[0].id]=eval(compile(ast.Expression(n.value),'frozen-resource-constants','eval'),{'__builtins__':{},'dict':dict},{})
    for k in ['PROCESS_LIMITS','BACKEND_LIMITS','ARCHIVE','ARCHIVE_PIN','MANIFEST_PIN','ARCHIVE_MEMBERS',
              'ARCHIVE_TOTAL_PAYLOAD_BYTES','TOOL_PINS','EXTERNALS','FIXED_BASE']:
        need(getattr(build,k)==oldconst[k],('original full bound/tool/resource constants',k))
    contract=json.loads(read(R/N/'source-contract.json'))
    need(set(contract['actual'])=={'formal_SOURCE','first_cold','second_cold','pair','ELF','native16','pure16','raw_reference16','comparison'}
         and all(v is None for v in contract['actual'].values()),'all exact future actual slots remain null')
    parser=load(R/build.FIXED_BASE/'build_portable.py','formal2115_checker_frozen_parser')
    summary,policy=build.verify_source(parser,read(R/build.PARENT),read(R/build.CANDIDATE))
    support=parser.parse_source(read(R/build.FIXED_BASE/'rng03.hepta'),unit=True)
    policy['external_definition_pins']={n:pin(support['definitions'][n]) for n in build.EXTERNALS}
    need(policy['all_original_signatures_preserved']==2090 and policy['unchanged_original_declaration_lines']==2089
         and set(policy['exact_header_rebindings'])=={'saved_release'}
         and len(policy['retained_original_functions'])==5,'exact sole local-label rebinding and five retained complete delegates')
    proof=reader.proof(R)
    need(proof['current_total_units']==39 and proof['current_core_units']==37
         and proof['current_compile_and_link_processes']==40 and proof['current_artifacts']==123
         and proof['complete_original_reader_inverse'] and proof['all_original_stream_object_tool_inode_and_byte_comparison_predicates_preserved'],
         'original complete reader predicates extended to exact39/40/123')
    S=args.formal_source.resolve(strict=True);report=json.loads(read(S/'report.json'))
    need(report['repository']==str(R) and report['output']==str(S) and report['status']=='PASS_FORMAL_SOURCE_ONLY'
         and report['source']==build.CANDIDATE_PIN and report['parent']==build.PARENT_PIN
         and (report['functions'],report['blocks'],report['instructions'],report['units'],report['core_units'])==(2115,23137,91728,39,37),
         'complete actual formal SOURCE identity/counts')
    need(all(report[n] is False for n in ['compiler_executed','linker_executed','result_executable_executed','Torch_executed','runtime_qualified','historical_qualification_transferred']),
         'SOURCE-only execution boundary')
    need(report['formal_original_python_parser_executed'] and report['formal_original_python_partition_executed']
         and report['predicted_units_fully_matched'] and report['all_inputs_and_generated_sources_rechecked'],'all original actual source-success gates')
    all_inputs={str(R/n) for n in build.FIXED}|{str(R/N/'build.py'),str(R/N/'source.py'),str(R/build.PARENT),str(R/build.CANDIDATE)}
    need(len(all_inputs)==28 and set(report['bound_input_inventory'])==all_inputs,'all28 actualSOURCE input records')
    generated={str(S/n) for n in ['invocation.json','source-policy.json','source.hepta','partition/manifest.json','partition/partition.json','partition/runtime.hepta']}
    units=['rng03']+[build.PROFILE+'_'+format(i,'02d') for i in range(37)]+['owners']
    generated|={str(S/'partition/units'/(n+'.hepta')) for n in units}
    need(len(generated)==45 and set(report['generated_input_inventory'])==generated,'all45 actualSOURCE generated records')
    for records in [report['bound_input_inventory'],report['generated_input_inventory']]:
        for n,expected_row in records.items():
            raw,row=build.read(Path(n));need(row==expected_row,('every exact actual original physical identity',n));read(n,pin(raw))
    actual={}
    for p in S.rglob('*'):
        st=p.lstat()
        if stat.S_ISDIR(st.st_mode):continue
        need(stat.S_ISREG(st.st_mode) and st.st_nlink==1,('whole actual source census',str(p)))
        actual[p.relative_to(S).as_posix()]=pin(read(p))
    need(len(actual)==49 and set(actual)==set(report['complete_output_inventory'])|{'report.json'},'all49 actualSOURCE outputs no omitted file')
    for n,row in report['complete_output_inventory'].items():need(build.read(S/n)[1]==row,('actual complete pre-report source output',n))
    need(read(S/'source-policy.json')==build.json_bytes(policy),'whole actualSOURCE policy independently reproduced')
    prediction=json.loads(read(R/build.PARTITION_PREDICTION))
    need(json.loads(read(S/'partition/manifest.json'))==prediction['manifest'],'complete actual source manifest exact prediction')
    for u in prediction['units']:
        need(pin(read(S/'partition/units'/(u['name']+'.hepta')))=={k:u[k] for k in ['bytes','sha256','git_blob_sha1']},('all39 full body',u['name']))
    stage=report['stages'][0];bound=build.bind_process(S/'processes/partition',stage['actual']['original'],stage['command'],60)
    need(len(report['stages'])==1 and bound==stage['actual'],'original supervised partition and both complete EOF streams')
    workflow=read(R/'.github/workflows/typed-saved-original2115-source-cold.yml').decode()
    table=json.loads(re.search(r'^          expected = (.*)$',workflow,re.M)[1])
    need(table=={n:[p['bytes'],p['sha256']] for n,p in expected.items()},'all33 workflow whole input identities, distinct parent/candidate')
    pathblock=workflow.split('    paths:\n',1)[1].split('\npermissions:',1)[0]
    paths=[line.strip()[2:] for line in pathblock.splitlines() if line.strip()]
    need(paths==['.github/workflows/typed-saved-original2115-source-cold.yml',*sorted(expected)]
         and 'branches: [codex/hia-native-20261210-closure]' in workflow,'actual branch/self plus33 exact dependency triggers')
    blocks=[];lines=workflow.splitlines(keepends=True);i=0
    while i<len(lines):
        if lines[i]=='        run: |\n':
            i+=1;part=[]
            while i<len(lines) and (lines[i].startswith('          ') or not lines[i].strip()):
                part.append(lines[i][10:] if lines[i].startswith('          ') else lines[i]);i+=1
            blocks.append(''.join(part))
        else:i+=1
    inline=0
    for ix,shell in enumerate(blocks):
        result=subprocess.run(['bash','-n'],input=shell.encode(),stdout=subprocess.PIPE,stderr=subprocess.PIPE,check=False)
        need(result.returncode==0,('full workflow shell syntax',ix,result.stderr.decode()))
        executed.append(dict(index=ix,script=pin(shell.encode()),exit_code=result.returncode,stdout=pin(result.stdout),stderr=pin(result.stderr)))
        if "<<'PY'" in shell:
            py=shell.split("<<'PY'\n",1)[1].rsplit('\nPY',1)[0];ast.parse(py,filename='workflow-inline.py');inline+=1
    need(len(blocks)==8 and inline==1 and len(modules)==13,'all eight shell sections,13 pinned Python modules and one inline AST')
    original_workflow=original['formal_parent']['.github/workflows/typed-saved2090-source-cold.yml']
    need(workflow.count('      - name:')==original_workflow.count('      - name:')==11,'all original eleven workflow steps retained')
    for literal in ['timeout-minutes: 90','cancel-in-progress: false','permissions:\n  contents: read',
                    'actions/checkout@d23441a48e516b6c34aea4fa41551a30e30af803',
                    'actions/upload-artifact@ea165f8d65b6e75b540449e92b4886f43607fa02',
                    'PRIMARY_ARTIFACT_DIGEST','RETRY_ARTIFACT_DIGEST']:
        need(literal in workflow and literal in original_workflow,('unchanged workflow control',literal))
    # Frozen source does not embed any previously produced2115 ELF identity.
    forbidden='9fb81c8a57e1e2825c7e93dae4ccf84193a7b85fb397aa1bfa1ce90e212d5414'
    need(all(forbidden not in read(R/n).decode() for n in manifest),'no old local ELF admission')
    for n,before0 in list(read_before.items()):read(n,before0[0])
    result=dict(schema='heptatorch.saved-original2115.formal-source-static-check.v1',status='PASS_COMPLETE_SOURCE_ONLY',
        production_files=manifest,workflow_inputs=expected,derivations=changed,unchanged_helpers=inverse['unchanged_helpers'],
        full_source=build.CANDIDATE_PIN,immediate_parent=build.PARENT_PIN,functions=2115,blocks=23137,instructions=91728,
        changed_function_names=policy['changed_functions'],added_function_names=policy['added_functions'],unchanged_functions=2083,
        unchanged_original_declaration_lines=2089,original_ABIs_preserved=2090,exact_header_rebindings=policy['exact_header_rebindings'],
        retained_original_functions=policy['retained_original_functions'],protected_full_functions=policy['protected_full_functions'],
        artifact_reader_full_inverse=proof,Python_AST=len(modules),inline_Python_AST=inline,workflow_shell_checks=executed,
        workflow_steps=11,exact_dependency_trigger_paths=len(paths),
        actual_SOURCE=dict(report=pin(read(S/'report.json')),outputs=actual,inputs=28,generated=45,outputs_total=49),
        bound_record_count=len(read_before),all_current_inputs_unchanged=True,
        future_contract_actual=contract['actual'],cold_executed=False,native_executed=False,Torch_executed=False,
        numerical_qualification=False,root_ref_modified=False)
    raw=(json.dumps(result,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
    with args.output.open('xb') as out:out.write(raw)
    need(args.output.read_bytes()==raw,'whole new checker result')
    print(json.dumps(dict(status=result['status'],result=pin(raw),production_files=9,source_inputs=28,source_outputs=49,objects=39,artifacts=123),sort_keys=True))

if __name__=='__main__':main()
