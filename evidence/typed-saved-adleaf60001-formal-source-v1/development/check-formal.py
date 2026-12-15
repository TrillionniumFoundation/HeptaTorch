#!/usr/bin/env python3
"""Read-only independent complete formal60001 source and actual SOURCE check."""
import argparse
import ast
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import stat
import subprocess
import sys

def need(ok,message):
    if not ok:raise AssertionError(message)

def pin(raw):
    return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),git_blob_sha1=hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest())

def read(p):
    a=p.lstat();need(stat.S_ISREG(a.st_mode) and a.st_nlink==1 and not p.is_symlink(),'single ordinary file')
    raw=p.read_bytes();b=p.lstat();need(all(getattr(a,k)==getattr(b,k) for k in ('st_dev','st_ino','st_nlink','st_mode','st_size','st_mtime_ns','st_ctime_ns')) and len(raw)==a.st_size,'unchanged full read')
    return raw

def load(p,name):
    spec=importlib.util.spec_from_file_location(name,p);m=importlib.util.module_from_spec(spec);sys.modules[name]=m;spec.loader.exec_module(m);return m

def functions(text):
    lines=text.splitlines(keepends=True)
    return {n.name:''.join(lines[n.lineno-1:n.end_lineno]) for n in ast.parse(text).body if isinstance(n,ast.FunctionDef)}

def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'isolated read-only checker')
    p=argparse.ArgumentParser();p.add_argument('--base',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
    base=a.base.resolve(strict=True);repo=base/'repository';new='tools/ci/typed_saved_adleaf60001_cold_v1';old='tools/ci/typed_saved_original2115_cold_v1';workflow='.github/workflows/typed-saved-adleaf60001-source-cold.yml'
    manifests=json.loads(read(base/'production-manifest.json'));expected=json.loads(read(base/'workflow-inputs.json'));inverse=json.loads(read(base/'complete-module-inverse.json'))
    parent=json.loads(read(base/'parent-formal-review.json'))['files'];files={n:read(repo/n) for n in manifests}
    need(len(files)==9 and all(pin(files[n])==manifests[n] for n in files),'nine full source identities')
    need(len(inverse['derivations'])==9,'all nine full forward and inverse modules')
    for row in inverse['derivations']:
        n=row['path'];before=row['before'];after=row['after'];oldname='.github/workflows/typed-saved-original2115-source-cold.yml' if n==workflow else old+'/'+Path(n).name
        need(before==parent[oldname]['text'] and after.encode()==files[n] and pin(before.encode())==row['before_pin'] and pin(after.encode())==row['after_pin'],'whole original/current module identity')
        restored=after.splitlines(keepends=True);forward=before.splitlines(keepends=True)
        for edit in reversed(row['edits']):
            need(''.join(restored[edit['after_start']:edit['after_end']])==edit['after'] and ''.join(forward[edit['before_start']:edit['before_end']])==edit['before'],'complete exact inverse segments')
            restored[edit['after_start']:edit['after_end']]=edit['before'].splitlines(keepends=True);forward[edit['before_start']:edit['before_end']]=edit['after'].splitlines(keepends=True)
        need(''.join(restored)==before and ''.join(forward)==after,'entire bidirectional module reconstruction')
    same={}
    for name,count in [('build.py',11),('source.py',9),('pair.py',9)]:
        before=functions(parent[old+'/'+name]['text']);after=functions(files[new+'/'+name].decode());same[name]=[n for n in before if n in after and before[n]==after[n]]
        need(len(same[name])==count and same[name]==inverse['unchanged_helpers'][name],'all non-domain helper bodies retained')
    build=load(repo/new/'build.py','check60001_actual_build');source=load(repo/new/'source.py','check60001_actual_source');pair=load(repo/new/'pair.py','check60001_actual_pair')
    need(source.BUILD_PIN==pin(files[new+'/build.py']) and pair.BUILD_PIN==source.BUILD_PIN and pair.SOURCE_PIN==pin(files[new+'/source.py']),'acyclic exact module bindings')
    need(len(build.FIXED)==43 and len(expected)==52,'complete fixed input census')
    binary_external=[];input_pins={};python_names=[]
    for n,identity in expected.items():
        if n==build.ARCHIVE and not (repo/n).exists():binary_external.append(dict(path=n,**identity));continue
        raw=read(repo/n);need(pin(raw)==identity,('entire frozen input',n));input_pins[n]=identity
        if n.endswith('.py'):ast.parse(raw,filename=n);python_names.append(n)
    need(len(python_names)==24 and len(input_pins)+len(binary_external)==52 and len(binary_external)<=1,'all text inputs and explicit ancestor binary external')
    contract=json.loads(files[new+'/source-contract.json']);need(set(contract['actual'])=={'formal_SOURCE','first_cold','second_cold','pair','ELF','native20','pure20','raw_reference20','comparison'} and all(v is None for v in contract['actual'].values()),'all actual slots null')
    need(build.PROCESS_LIMITS==dict(address_space_bytes=1536<<20,cpu_seconds_per_process=900,individual_file_bytes=64<<20,minimum_available_bytes=512<<20,image_bytes=8<<20) and build.BACKEND_LIMITS['parameters']==16 and build.BACKEND_LIMITS['results']==3 and build.BACKEND_LIMITS['objects']==64 and build.BACKEND_LIMITS['link_bytes']==33554432,'original resource and backend gates')
    parser=load(repo/build.FIXED_BASE/'build_portable.py','check60001_fixed_parser')
    parsed,policy=build.verify_source(parser,read(repo/build.PARENT),read(repo/build.CANDIDATE))
    support=parser.parse_source(read(repo/build.FIXED_BASE/'rng03.hepta'),unit=True)
    need(sorted(support['exports'])==build.EXTERNALS and all(n in support['definitions'] for n in build.EXTERNALS),'all exact nine external definitions')
    policy['external_definition_pins']={n:pin(support['definitions'][n]) for n in build.EXTERNALS}
    actual=base/'actual-source-first-v1';report=json.loads(read(actual/'report.json'))
    need(report['status']=='PASS_FORMAL_SOURCE_ONLY' and (report['functions'],report['blocks'],report['instructions'],report['units'],report['unchanged_functions'])==(2136,23371,92811,39,2111),'actual source-only result')
    need(json.loads(read(actual/'source-policy.json'))==policy and report['source']==build.CANDIDATE_PIN and report['parent']==build.PARENT_PIN,'actual whole independently regenerated source policy')
    need(all(report[k] is False for k in ('compiler_executed','linker_executed','result_executable_executed','Torch_executed','runtime_qualified','historical_qualification_transferred')),'no product or inherited execution claim')
    actual_population={str(p):p for p in actual.rglob('*') if p.is_file()}
    need(len(actual_population)==49 and set(actual_population)=={str(actual/n) for n in report['complete_output_inventory']}|{str(actual/'report.json')},'complete49 actual original outputs')
    for table,count in [('bound_input_inventory',47),('generated_input_inventory',45),('complete_output_inventory',48)]:
        need(len(report[table])==count,'full actual inventory denominator')
        for path,entry in report[table].items():
            physical=actual/path if table=='complete_output_inventory' else Path(path)
            need(str(physical)==entry['path'],'exact relative/absolute output-key mapping')
            raw,observed=build.read(physical);need(observed==entry,'full actual original metadata and bytes '+path)
    need(len(report['stages'])==1,'one actual source partition child')
    stage=report['stages'][0];need(build.bind_process(actual/'processes'/'partition',stage['actual']['original'],stage['command'],stage['timeout_seconds'])==stage['actual'],'entire original supervised child/stdout/stderr')
    units=json.loads(read(actual/'partition/manifest.json'))['units'];prediction=json.loads(files[new+'/expected-partition.json'])
    need(len(units)==39 and [dict(name=row['name'],**pin(read(actual/'partition'/row['path']))) for row in units]==prediction['units'],'all39 actual source bodies exact prediction')
    wf=files[workflow].decode();paths=re.search(r'    paths:\n([\s\S]*?)\npermissions:',wf)[1]
    need(paths.splitlines()==['      - '+n for n in [workflow,*sorted(expected)]] and 'branches: [codex/hia-native-20261210-closure]' in wf,'self plus52 exact triggers on actual branch')
    inline=ast.literal_eval(re.search(r'^          expected = (.*)$',wf,re.M)[1])
    need(inline=={n:[v['bytes'],v['sha256']] for n,v in expected.items()},'all complete workflow input pins')
    need('mkdir -p "$RUNNER_TEMP/typed-saved-adleaf60001-source-cold-ci"' in wf and '--path ' not in wf,'existing parent and real archiver CLI')
    include=re.findall(r'^            --include ([^\s\\]+)',wf,re.M)
    archive_order={**build.FIXED,new+'/build.py':pin(files[new+'/build.py']),new+'/source.py':pin(files[new+'/source.py']),new+'/pair.py':pin(files[new+'/pair.py']),build.PARENT:build.PARENT_PIN,build.CANDIDATE:build.CANDIDATE_PIN,**pair.CI_SUPPORT,build.ARCHIVE:build.ARCHIVE_PIN}
    need(archive_order==expected,'all archive input identities match the frozen map')
    need(include==['runner-temp/typed-saved-adleaf60001-source-cold-ci','runner-temp/combined-ci/stage-processes']+['workspace/'+n for n in [workflow,*archive_order]],'complete original ordered output/failed-stage and code/archive selection')
    runs=[];lines=wf.splitlines();i=0
    while i<len(lines):
        if lines[i].strip()=='run: |':
            i+=1;body=[]
            while i<len(lines) and (lines[i].startswith('          ') or not lines[i].strip()):body.append(lines[i][10:] if lines[i].startswith('          ') else '');i+=1
            script='\n'.join(body)+'\n';r=subprocess.run(['bash','-n'],input=script.encode(),stdout=subprocess.PIPE,stderr=subprocess.PIPE,check=False)
            need(r.returncode==0,('entire workflow Bash syntax',r.stderr.decode()));runs.append(dict(bytes=len(script.encode()),sha256=hashlib.sha256(script.encode()).hexdigest(),exit_code=r.returncode,stdout=r.stdout.decode(),stderr=r.stderr.decode()))
            for part in re.findall(r"<<'PY'\n([\s\S]*?)\nPY",script):ast.parse(part)
        else:i+=1
    result=dict(status='PASS_COMPLETE_FORMAL60001_SOURCE_READONLY',source=build.CANDIDATE_PIN,production=manifests,inputs=input_pins,binary_external=binary_external,Python_AST=python_names,shells=runs,whole_module_inverses=9,unchanged_helpers=same,actual_source_report=pin(read(actual/'report.json')),actual_source_outputs=49,actual_source_inputs=47,actual_units=39,source_policy=pin(read(actual/'source-policy.json')),functions=2136,blocks=23371,instructions=92811,protected_functions=126,unchanged_functions=2111,wire=60001,registered_main=contract['registered_main'],future_cold_pair_ELF_native_official_comparison=None,product_executed=False)
    with a.output.open('xb') as f:f.write((json.dumps(result,sort_keys=True,indent=2)+'\n').encode())
    print(json.dumps(dict(status=result['status'],result=pin(read(a.output)),actual_source=True,compiler=False,product=False),sort_keys=True))
if __name__=='__main__':main()
