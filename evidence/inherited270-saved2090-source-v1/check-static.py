#!/usr/bin/env python3
"""Whole-source and actual subprocess-interface checks, never product execution."""
import argparse, ast, hashlib, importlib.util, json, os, re, stat, subprocess, sys, textwrap
from pathlib import Path
TOOL='tools/ci/inherited270_saved2090_v1'
OLD='tests/successor2044_inherited_v1'
WORKFLOW='.github/workflows/inherited270-saved2090.yml'
def need(ok,rule):
    if not ok:raise AssertionError(rule)
def pin(raw):
    return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),git_blob_sha1=hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest())
def sig(s):
    return [s.st_dev,s.st_ino,s.st_size,s.st_mode,s.st_mtime_ns,s.st_ctime_ns,s.st_nlink]
def read(path,expected=None):
    path=Path(path);need(path.resolve(strict=True)==path and not path.is_symlink(),'canonical input '+str(path))
    before=path.lstat();need(stat.S_ISREG(before.st_mode)and before.st_nlink==1,'single-link full input')
    with path.open('rb')as stream:
        need(sig(os.fstat(stream.fileno()))==sig(before),'same opened input');raw=stream.read()
        need(not stream.read(1)and sig(os.fstat(stream.fileno()))==sig(before),'whole stable input EOF')
    need(sig(path.lstat())==sig(before)and len(raw)==before.st_size,'same physical input after EOF')
    if expected is not None:
        target={k:expected[k]for k in ('bytes','sha256','git_blob_sha1')}
        need(set(expected)<=set(target)|{'scope'}and pin(raw)==target,'whole source pin '+str(path))
    return raw
def load(path,name):
    raw=read(path);spec=importlib.util.spec_from_file_location(name,path)
    module=importlib.util.module_from_spec(spec);sys.modules[name]=module
    exec(compile(raw,str(path),'exec',dont_inherit=True,optimize=0),module.__dict__);return module
def function(raw,name):
    nodes=[n for n in ast.parse(raw).body if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef))and n.name==name]
    need(len(nodes)==1 and not nodes[0].decorator_list,'one whole function '+name);node=nodes[0]
    return b''.join(raw.splitlines(keepends=True)[node.lineno-1:node.end_lineno]).rstrip(b'\n')+b'\n'
def reverse(before,after,edits):
    text=before.decode()
    for row in edits:
        need(text.count(row['before'])==row.get('count',1),'whole forward endpoint');text=text.replace(row['before'],row['after'])
    need(text.encode()==after,'complete forward body')
    for row in reversed(edits):
        need(row['after']and text.count(row['after'])==row.get('count',1),'whole inverse endpoint');text=text.replace(row['after'],row['before'])
    need(text.encode()==before,'entire parent body recovered')
def split_workflow(text):
    at=text.index('      - name:')
    return text[:at],[b for b in re.split(r'(?m)(?=^      - name:)',text[at:])if b]
def run_body(step):
    need('        run: |\n'in step,'real multiline command')
    return textwrap.dedent(step.split('        run: |\n',1)[1]).rstrip()+'\n'
def save(path,value):
    raw=(json.dumps(value,indent=2,sort_keys=True,allow_nan=False)+'\n').encode()
    with path.open('xb')as stream:stream.write(raw)
    need(read(path)==raw,'whole new result');return pin(raw)
def main():
    parser=argparse.ArgumentParser(description=__doc__)
    for name in ('repository','inputs','output'):parser.add_argument('--'+name,type=Path,required=True)
    args=parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,'isolated no-site local validation')
    root=args.repository.resolve(strict=True);out=args.output.absolute()
    need(out.parent.resolve(strict=True)==out.parent and not os.path.lexists(out),'new check namespace');out.mkdir()
    inputs=json.loads(read(args.inputs.absolute()))
    need(inputs['schema']=='heptatorch.original270.saved2090.complete-static-inputs.v1'and len(inputs['production'])==10 and inputs['actual_original270']is None,'ten-source draft without product result')
    production={n:read(root/n,p)for n,p in inputs['production'].items()}
    config_raw=production[TOOL+'/config.json'];config=json.loads(config_raw)
    need(len(config['repository_inputs'])==67 and len(config['entry_tools'])==7 and all(config[k]is None for k in ('actual_formal_SOURCE','actual_dual_cold','actual_ELF','actual_original270')),'full67 inputs; future authorities absent')
    expected=dict(config['repository_inputs']);expected.update(inputs['production']);need(len(expected)==77,'full initial union')
    records={n:read(root/n,p)for n,p in sorted(expected.items())};parsed=[]
    for name,raw in records.items():
        if name.endswith('.py'):
            ast.parse(raw,filename=name);compile(raw,name,'exec',dont_inherit=True,optimize=0);parsed.append(name)
    tools={Path(n).name:pin(b)for n,b in production.items()if n.startswith(TOOL+'/')and Path(n).name not in ('config.json','verify_ci.py')}
    need(config['entry_tools']==tools,'all seven full helpers frozen')
    parent={n:read(root/OLD/n,p)for n,p in config['parent_package'].items()}
    need(len(parent)==11 and parent['source-contract.json']==config['original_contract']['text'].encode()
         and pin(parent['source-contract.json'])=={k:config['original_contract'][k]for k in ('bytes','sha256','git_blob_sha1')},'eleven whole original members')
    module_checks={}
    for name,basename in (('binding','binding.py'),('prepare','prepare.py'),('verify','verify_ci.py')):
        row=inputs['module_inverses'][name];before=inputs['before_modules'][name].encode();after=production[TOOL+'/'+basename]
        need(pin(before)==row['before']and pin(after)==row['after'],'whole parent/new identities');reverse(before,after,row['edits'])
        module_checks[name]=dict(before=pin(before),after=pin(after),whole_edits=len(row['edits']),full_forward=True,full_inverse=True)
    for name in ('need','pin','signature','read','save','load'):
        need(function(inputs['before_modules']['verify'].encode(),name)==function(production[TOOL+'/verify_ci.py'],name),'whole original verifier helper '+name)
    verify=load(root/TOOL/'verify_ci.py','original270_local_initial')
    initial=verify.initial_inputs(root,inputs['production'][TOOL+'/verify_ci.py']['sha256']);need(initial['source_count']==77,'real initial reader')
    bridge=load(root/TOOL/'source_bridge.py','original270_local_ancestry');captures={}
    def capture(path,expected=None):
        raw=read(Path(path))
        if expected is not None:
            wanted={'sha256':expected}if isinstance(expected,str)else expected
            need(all(pin(raw)[k]==v for k,v in wanted.items()),'full source bridge callback')
        captures[str(path)]=pin(raw);return raw
    proof,bodies=bridge.verify(root,capture)
    need(proof['status']=='PASS_SOURCE_RELATION_ONLY'and len(bodies)==2090 and len(proof['original800_declarations'])==800 and proof['actual_original270']is None,'complete original800 through2090 source only')
    source_proof_pin=save(out/'whole-source-proof.json',proof)
    prepare=load(root/TOOL/'prepare.py','original270_local_whole_deriver')
    inactive=dict(context=None,activation=dict(state='UNBOUND',reason=prepare.UNBOUND,source=prepare.SOURCE,actual_elf=None))
    generated,derivation=prepare.derive(parent,config,pin(config_raw),inactive)
    need(len(generated)==10 and len(derivation['module_inverses'])==5,'full inactive runtime derivation')
    derived_dir=out/'inactive-runtime';derived_dir.mkdir()
    for name,raw in generated.items():
        with (derived_dir/name).open('xb')as stream:stream.write(raw)
    transformed=json.loads(generated['source-derivation.json']);runtime_inverses={}
    for name,row in transformed['changed_modules'].items():
        before=parent[row['parent']]
        need(row['before']['text'].encode()==before and row['after']['text'].encode()==generated[name],'whole generated endpoints')
        need({k:row['before'][k]for k in pin(before)}==pin(before)and {k:row['after'][k]for k in pin(generated[name])}==pin(generated[name]),'complete endpoint pins')
        reverse(before,generated[name],row['edits'])
        runtime_inverses[name]=dict(full_forward=True,full_inverse=True,whole_edits=len(row['edits']))
    need(function(parent['admission2044.py'],'admit_build')==function(generated['admission2090.py'],'admit_build'),'entire original object/process/stack/link admission unchanged')
    old_reader_functions=[n.name for n in ast.parse(parent['admission270.py']).body if isinstance(n,ast.FunctionDef)]
    for name in old_reader_functions:
        need(function(parent['admission270.py'],name)==function(generated['admission270.py'],name),'whole original physical reader '+name)
    original_derivation=json.loads(parent['derivation.json']);historical_derivations={}
    for name,row in original_derivation['whole_module_derivations'].items():
        before=read(root/row['parent_path'],row['before_pin']);after=parent[name]
        need(pin(after)==row['after_pin'],'original270 full inherited endpoint');reverse(before,after,row['edits'])
        historical_derivations[name]=dict(full_forward=True,full_inverse=True,edits=len(row['edits']))
    physical=original_derivation['physical_reader']
    full_admission=read(root/'tests/current_runtime_admission.py',physical['parent_pin'])
    selected=physical['header'].encode()+b'\n\n'.join(function(full_admission,row['name'])for row in physical['source_functions'])
    need(selected==parent['admission270.py'],'original physical reader full construction')
    for row in physical['source_functions']:
        need(function(full_admission,row['name'])==function(generated['admission270.py'],row['name'])and pin(function(full_admission,row['name']))==row['pin'],'original physical ancestor function')
    old_contract=json.loads(parent['source-contract.json']);new_contract=json.loads(generated['source-contract.json'])
    need(new_contract['scope']==old_contract['scope']and new_contract['denominators']==old_contract['denominators']and new_contract['native_sha256']is None and new_contract['native_bytes']is None and new_contract['functions']==2090 and new_contract['units']==38 and len(new_contract['runtime_files'])==8 and len(new_contract['repository_inputs'])==75,'original denominators; explicit image-unbound contract')
    for name,row in new_contract['runtime_files'].items():need(pin(generated[name])==row,'eight noncircular runtime sources')
    for name,raw in generated.items():
        if name.endswith('.py'):ast.parse(raw,filename=name);compile(raw,name,'exec',dont_inherit=True,optimize=0)
    binding=load(root/TOOL/'binding.py','original270_local_pending_rejection');reads=[]
    def unbound_bind(path,expected=None):
        reads.append(str(path));raw=read(Path(path))
        if expected:need(pin(raw)['sha256']==expected,'original string-only bind interface')
        return raw
    rejected=None
    try:binding.admit_context(derived_dir,unbound_bind,derived_dir/'candidate-binding.json',{})
    except AssertionError as caught:rejected=str(caught)
    need(rejected=='only own formal SOURCE and dual-cold activate original270'and reads==[str(derived_dir/'candidate-binding.json')],'UNBOUND rejects before any image, compiler, Torch or formal pair load')
    workflow=production[WORKFLOW].decode();parts=inputs['workflow_parts']
    need(workflow==parts['prefix']+''.join(parts['begin'])+parts['compact']+''.join(parts['tail']),'whole20-step exact assembly')
    prefix,steps=split_workflow(workflow)
    oldprefix,oldsteps=split_workflow(inputs['workflow_parent_texts']['old'])
    formalprefix,formalsteps=split_workflow(inputs['workflow_parent_texts']['formal'])
    need(len(steps)==20 and len(oldsteps)==13 and len(formalsteps)==11,'complete new and ancestor workflows')
    need(inputs['workflow_parent_texts']['old'].encode()==records['.github/workflows/successor2044-original270.yml']and inputs['workflow_parent_texts']['formal'].encode()==records['.github/workflows/typed-saved2090-source-cold.yml'],'actual full workflow ancestors')
    need(steps[0]==oldsteps[0]and steps[2].replace('inherited270-saved2090-ci','successor2044-original270-ci')==oldsteps[2],'whole original checkout and stage capture')
    need(steps[9].replace('inherited270-saved2090-ci','successor2044-original270-ci')==oldsteps[5],'original whole remote Torch installer, namespace only')
    for offset in range(4):
        body=run_body(steps[3+offset])
        if offset==0:
            marker='mkdir "$RUNNER_TEMP/inherited270-saved2090-ci/formal"\n'
            need(body.startswith(marker),'fresh formal parent before SOURCE');body=body[len(marker):]
        need(body.replace('inherited270-saved2090-ci/formal','typed-saved2090-source-cold-ci')==run_body(formalsteps[3+offset]),'whole original formal SOURCE/cold/pair command '+str(offset))
    shell_checks=[];heredocs=[]
    for index,step in enumerate(steps):
        if '        run: |\n'not in step:continue
        body=run_body(step);result=subprocess.run(['/bin/bash','-n'],input=body.encode(),capture_output=True)
        need(result.returncode==0,('whole shell syntax',index,result.stderr.decode()))
        shell_checks.append(dict(step=index+1,pin=pin(body.encode())))
        lines=body.splitlines(keepends=True)
        for at,line in enumerate(lines):
            marker=re.search(r"<<'([A-Z][A-Z0-9_]*)'",line)
            if not marker:continue
            end=next(i for i in range(at+1,len(lines))if lines[i].strip()==marker.group(1));code=''.join(lines[at+1:end])
            ast.parse(code,filename='workflow:'+marker.group(1));compile(code,'workflow:'+marker.group(1),'exec',dont_inherit=True,optimize=0)
            heredocs.append(dict(label=marker.group(1),pin=pin(code.encode())))
    paths=re.findall(r'^      - (.+)$',prefix,re.M)
    need(set(paths)==set(records)and len(paths)==77,'all77 exact triggering sources')
    need('workflow_dispatch'not in prefix and 'pull_request'not in prefix and 'permissions:\n  contents: read\n'in prefix and 'timeout-minutes: 120\n'in prefix and 'runs-on: ubuntu-24.04\n'in prefix and 'shell: python3.12 -I -S -B tools/strict_private_reference_v1/capture.py {0}\n'in prefix,'original runner, permissions, deadline and full process capture')
    # Real subprocess interface only: this child prints argv, not product output.
    process=load(root/'tests/current_runtime_process.py','original270_actual_process_interface')
    mechanical=out/'actual-process-interface';mechanical.mkdir()
    child=out/'real_argv_child.py'
    child_source=b"import json,sys\nprint(json.dumps(dict(argv=sys.argv,orig_argv=sys.orig_argv,interpreter=sys.executable,python=sys.version),sort_keys=True))\n"
    with child.open('xb')as stream:stream.write(child_source)
    command=[sys.executable,'-I','-S','-B',str(child),'ordinary-sentinel']
    actual=process.execute(command,mechanical,10,cwd=root)
    need(json.loads(read(mechanical/'runner.json'))==actual and actual['argv']==command and actual['started']is True and actual['exit_code']==0 and actual['stdout_EOF']is True and actual['stderr_EOF']is True and actual['stderr_bytes']==0 and not any(actual.get(k)for k in ('error','execution_error','timed_out','forced_cleanup','cleanup_errors','running_descendants_after_cleanup')),'actual original supervisor interface and full successful EOF')
    stdout=read(mechanical/'runner.stdout');stderr=read(mechanical/'runner.stderr')
    need(len(stdout)==actual['stdout_bytes']and pin(stdout)['sha256']==actual['stdout_sha256']and stderr==b''and pin(stderr)['sha256']==actual['stderr_sha256'],'complete original process streams')
    need(json.loads(stdout)==dict(argv=command[4:],orig_argv=command,interpreter=sys.executable,python=sys.version),'real file-entry argv shape used by new readonly bridge')
    for name,raw in records.items():need(read(root/name)==raw,'final whole frozen source '+name)
    for name,raw in generated.items():need(read(derived_dir/name)==raw,'final whole inactive body '+name)
    need(verify.initial_inputs(root,inputs['production'][TOOL+'/verify_ci.py']['sha256'])==initial,'all77 full metadata and bytes unchanged')
    result=dict(schema='heptatorch.original270.saved2090.complete-static-result.v1',status='PASS_COMPLETE_SOURCE_AND_MECHANICAL_INTERFACE_ONLY',
        production=inputs['production'],complete_initial_source_count=77,Python_AST_and_compile_only=parsed,generated_Python_count=5,generated_members=10,
        helper_module_inverses=module_checks,generated_module_inverses=runtime_inverses,historical270_module_inverses=historical_derivations,
        original_full_physical_reader_functions=old_reader_functions,original_outer_admit_build_unchanged=True,source_proof=source_proof_pin,
        complete_source_captures=captures,inactive_derivation=derivation,inactive_runtime={n:pin(b)for n,b in sorted(generated.items())},
        UNBOUND_rejection=dict(error=rejected,read_paths=reads),workflow_steps=20,workflow_complete_parent_inverses=True,formal_four_commands_original=True,
        original_remote_Torch_installer_only_namespace_change=True,workflow_shell_checks=shell_checks,workflow_Python_heredoc_AST=heredocs,
        actual_mechanical_process=actual,mechanical_process_only=True,original_numeric_cases=270,original_frames=284,original_refusal_pairs=14,
        original_oracle_provenance_predicates=11,original35_16365_not_qualified=True,F64_view1124_not_qualified=True,original_public_state283='OPEN_UNCHANGED',
        actual_formal_source=None,actual_dual_cold=None,actual_new_ELF=None,actual_original270=None,native_executed=False,Torch_executed=False,
        full_pair_in_private_interpreter_bridge_not_yet_executed=True)
    receipt=save(out/'result.json',result)
    print(json.dumps(dict(status=result['status'],result=receipt,source_proof=source_proof_pin,initial_sources=77,Python_sources=len(parsed),generated_members=10,workflow_steps=20,native_executed=False,Torch_executed=False),sort_keys=True))
if __name__=='__main__':main()
