#!/usr/bin/env python3
"""Full source-only recheck of the independent main2296 SOURCE/cold package."""
import argparse,ast,difflib,hashlib,json,os,re,stat,subprocess,sys,types
from pathlib import Path
NEW='tools/ci/typed_saved_adleaf60001_main2296_cold_v1'
OLD='tools/ci/typed_saved_adleaf60001_cold_v1'
WF='.github/workflows/typed-saved-adleaf60001-main2296-source-cold.yml'
def need(ok,m):
    if not ok:raise AssertionError(m)
def pin(raw):
    return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),
       git_blob_sha1=hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest())
def read(path):
    path=Path(path);a=path.lstat();need(stat.S_ISREG(a.st_mode) and not path.is_symlink(),str(path))
    sig=lambda s:[s.st_dev,s.st_ino,s.st_size,s.st_mode,s.st_mtime_ns,s.st_ctime_ns,s.st_nlink]
    with path.open('rb') as f:
        need(sig(os.fstat(f.fileno()))==sig(a),'same open')
        b=f.read();need(sig(os.fstat(f.fileno()))==sig(a),'stable fd')
    need(sig(path.lstat())==sig(a) and len(b)==a.st_size,'stable whole')
    return b,dict(path=str(path),**pin(b),mode=stat.S_IMODE(a.st_mode),physical=sig(a))
def load(path,name):
    raw,_=read(path);m=types.ModuleType(name);m.__file__=str(path);sys.modules[name]=m
    exec(compile(raw,str(path),'exec',dont_inherit=True,optimize=0),m.__dict__);return m
def fns(raw):
    t=raw.decode();lines=t.splitlines(keepends=True)
    return {n.name:''.join(lines[n.lineno-1:n.end_lineno]) for n in ast.parse(t).body if isinstance(n,ast.FunctionDef)}
def js(path):return json.loads(read(path)[0])
def main():
    ap=argparse.ArgumentParser()
    for name in ['repository','formal-source','evidence','output']:ap.add_argument('--'+name,type=Path,required=True)
    a=ap.parse_args();repo=a.repository.resolve(strict=True);src=a.formal_source.resolve(strict=True);ev=a.evidence.resolve(strict=True)
    out=Path(os.path.abspath(a.output));need(not out.exists() and out.parent.is_dir(),'fresh checker output');out.mkdir()
    records={}
    def observe(path,expected=None):
        body,row=read(path);key=str(path)
        if expected is not None:need(pin(body)=={k:expected[k] for k in pin(body)},('complete pin',key))
        need(key not in records or records[key]==row,('same read identity',key));records[key]=row
        return body,row
    locks=js(ev/'workflow-source-lock.json');need(len(locks)==53,'complete workflow source lock')
    ast_rows={}
    for name,expected in locks.items():
        raw,row=observe(repo/name,expected)
        if name.endswith('.py'):
            tree=ast.parse(raw,filename=name);compile(tree,name,'exec',dont_inherit=True,optimize=0)
            ast_rows[name]=pin(raw)
    need(len(ast_rows)==16,'all16 complete Python source ASTs')
    whole=js(ev/'generated-module-inverses.json')
    generic=['need','pin','signature','read','canonical_file','write_new','json_bytes','dump_new','load_pinned']
    unchanged={}
    for name in ['build.py','source.py','pair.py']:
        item=whole['modules'][name];old=observe(ev/'parent-files'/OLD/name)[0];new=observe(repo/NEW/name)[0]
        need(item['before'].encode()==old and item['after'].encode()==new and pin(old)==item['before_pin'] and pin(new)==item['after_pin'],'whole module endpoints')
        need(''.join(difflib.restore(item['full_ndiff'],1)).encode()==old and ''.join(difflib.restore(item['full_ndiff'],2)).encode()==new,'complete two-way ndiff')
        before,after=fns(old),fns(new);names=generic+(['bind_process'] if name=='build.py' else [])
        need(all(before[n]==after[n] for n in names),'all whole unchanged original helpers')
        unchanged[name]=names
    build=load(repo/NEW/'build.py','main2296_checker_build')
    need(build.PROCESS_LIMITS==dict(address_space_bytes=1536<<20,cpu_seconds_per_process=900,
        individual_file_bytes=64<<20,minimum_available_bytes=512<<20,image_bytes=16<<20),'whole resource gate')
    need(build.BACKEND_LIMITS==dict(source_bytes=1048576,object_bytes=1048576,functions=256,
        blocks=2560,blocks_per_function=256,instructions=8192,parameters=16,results=3,
        objects=64,link_bytes=33554432,image_bytes=16777216,stack_path_bytes=8384512,
        stack_bytes=8388608,stack_reserve_bytes=4096),'full original backend gates and explicit main image16')
    parser=load(repo/build.FIXED_BASE/'build_portable.py','main2296_checker_original_parser')
    parent=observe(repo/build.PARENT,build.PARENT_PIN)[0];candidate=observe(repo/build.CANDIDATE,build.CANDIDATE_PIN)[0]
    parsed,policy=build.verify_source(parser,parent,candidate)
    need((parsed['functions'],parsed['blocks'],parsed['instructions'])==(2296,24620,99869),'independent whole original parser')
    rng=parser.parse_source(observe(repo/build.FIXED_BASE/'rng03.hepta')[0],unit=True)
    need(sorted(rng['exports'])==build.EXTERNALS,'whole nine external definitions')
    policy['external_definition_pins']={n:pin(rng['definitions'][n]) for n in build.EXTERNALS}
    need(policy['unchanged_original_declaration_lines']==2274 and policy['all_original_signatures_preserved']==2275
         and set(policy['exact_header_rebindings'])=={'saved_release'},'one exact declaration only; all typed signatures')
    need(build.json_bytes(policy)==observe(src/'source-policy.json')[0],'whole actual SOURCE policy replay')
    report=js(src/'report.json')
    need(report['status']=='PASS_FORMAL_SOURCE_ONLY' and report['functions']==2296
        and report['blocks']==24620 and report['instructions']==99869 and report['units']==42
        and report['core_units']==40 and report['unchanged_functions']==2271
        and report['source']==build.CANDIDATE_PIN and report['parent']==build.PARENT_PIN
        and report['formal_original_python_parser_executed'] and report['formal_original_python_partition_executed']
        and report['predicted_units_fully_matched'] and report['all_inputs_and_generated_sources_rechecked']
        and all(report[k] is False for k in ['compiler_executed','linker_executed','result_executable_executed',
            'Torch_executed','runtime_qualified','historical_qualification_transferred']),'actual complete source-only success')
    input_paths={str(repo/p) for p in build.FIXED}|{str(repo/p) for p in [NEW+'/build.py',NEW+'/source.py',build.PARENT,build.CANDIDATE]}
    need(len(input_paths)==49 and set(report['bound_input_inventory'])==input_paths,'all49 exact SOURCE input paths')
    for field,n in [('bound_input_inventory',49),('generated_input_inventory',48)]:
        need(len(report[field])==n,'exact '+field)
        for p,row in report[field].items():need(observe(Path(p))[1]==row,('actual whole physical row',field,p))
    need(len(report['complete_output_inventory'])==51,'complete51 pre-report outputs')
    population={p.relative_to(src).as_posix() for p in src.rglob('*') if not p.is_dir() or p.is_symlink()}
    need(population==set(report['complete_output_inventory'])|{'report.json'},'full actual SOURCE output census')
    for p,row in report['complete_output_inventory'].items():need(observe(src/p)[1]==row,('complete output',p))
    prediction=js(repo/build.PARTITION_PREDICTION)
    need(js(src/'partition/manifest.json')==prediction['manifest'],'complete formal manifest')
    unit_rows=[]
    for row in prediction['units']:
        raw,_=observe(src/'partition/units'/(row['name']+'.hepta'))
        need(pin(raw)=={k:row[k] for k in pin(raw)},('complete42 partition unit',row['name']))
        summary=parser.parse_source(raw,unit=True)
        unit_rows.append(dict(name=row['name'],**pin(raw),functions=summary['functions']))
    need(len(unit_rows)==42,'42 complete source units')
    stage=report['stages'][0];bound=build.bind_process(src/'processes/partition',stage['actual']['original'],stage['command'],60)
    need(bound==stage['actual'] and len(report['stages'])==1,'complete original SOURCE child and EOF')
    current=js(ev/'cold_review.json')
    for p in ['tools/current_runtime/linker_image16_v1/portable.py','tools/current_runtime/linker_image16_v1/native-lock.json']:
        need(observe(repo/p)[0]==current['fixed_main_source_tools'][p]['text'].encode(),'whole unchanged original main16 file')
    need(observe(repo/NEW/'artifacts42.py')[0]==current['files']['cold-source-v1/artifacts42.py']['text'].encode(),'entire original scope42 reader unchanged')
    image16=load(repo/'tools/current_runtime/linker_image16_v1/portable.py','main2296_checker_main16')
    derived,wrapper_proof,lock_raw=image16.derive()
    compile(derived,'original-main-image16-derived','exec',dont_inherit=True,optimize=0)
    reader=load(repo/NEW/'artifacts42.py','main2296_checker_42reader')
    _,reader_body,reader_proof=reader.derive(repo)
    compile(reader_body,'original-complete42-derived','exec',dont_inherit=True,optimize=0)
    need(reader_proof['current_total_units']==42 and reader_proof['current_artifacts']==132
         and reader_proof['current_compile_and_link_processes']==43,'exact original reader inverse')
    original_build=json.loads(js(ev/'transport.json')['small_full_originals']['own-cold-v1/native/build.json']['text'])
    need(original_build['functions']==2296 and original_build['units_planned']==42
         and original_build['profile']==build.MANIFEST_NAME and len(original_build['inputs'])==50
         and len(original_build['processes'])==43 and original_build['limits']==build.BACKEND_LIMITS
         and original_build['linker_image16_derivation']==wrapper_proof,
         'complete original build report supports declared new interface; no qualification transfer')
    archive=build.assemble_archive(repo,lambda path,expected:observe(path,expected)[0])
    stage_tools=out/'archive-tool-staging';stage_tools.mkdir()
    tools,proof,proof_record=build.recover_tools(archive,stage_tools)
    need(proof['complete_members']==213 and proof['complete_payload_bytes']==70763569
         and proof['historical_heptatorch_extracted'] is False
         and proof['historical_heptatorch_executed'] is False
         and set(tools)==set(build.TOOL_PINS),'complete archive read-only recovery; only tools staged')
    for name,row in tools.items():
        need(row['mode']==0o500 and row['physical'][-1]==1
             and all(row[k]==build.TOOL_PINS[name][k] for k in ['bytes','sha256']),'exact fresh tool identity')
    inverse=js(ev/'workflow-whole-inverse.json');workflow=observe(repo/WF)[0].decode()
    original=observe(ev/'parent-files/.github/workflows/typed-saved-adleaf60001-source-cold.yml')[0].decode()
    need(inverse['before']==original and inverse['after']==workflow
         and ''.join(difflib.restore(inverse['full_ndiff'],1))==original
         and ''.join(difflib.restore(inverse['full_ndiff'],2))==workflow,'whole workflow inverse')
    expected=ast.literal_eval(re.search(r'^          expected = (.*)$',workflow,re.M)[1])
    need(expected=={p:[v['bytes'],v['sha256']] for p,v in locks.items()},'all53 inline workflow pins')
    trigger=workflow[workflow.index('    paths:\n'):workflow.index('\npermissions:')]
    need(re.findall(r'^      - (.+)$',trigger,re.M)==[WF,*sorted(locks)],'only54 exact paths and branch')
    need('branches: [codex/hia-native-20261210-closure]' in workflow
         and 'permissions:\n  contents: read\n' in workflow and 'cancel-in-progress: false' in workflow
         and 'runs-on: ubuntu-24.04' in workflow and 'timeout-minutes: 90' in workflow,'original workflow environment')
    selected=[line.strip().removeprefix('--include ').removesuffix(' \\') for line in workflow.splitlines() if line.strip().startswith('--include ')]
    need(selected==inverse['ordered_archive_selection'] and len(selected)==56
         and set('workspace/'+p for p in locks)<=set(selected),'complete all53 source archive includes')
    lines=workflow.splitlines();scripts=[];i=0
    while i<len(lines):
        if lines[i]=='        run: |':
            block=[];i+=1
            while i<len(lines) and (lines[i].startswith('          ') or not lines[i].strip()):
                block.append(lines[i][10:] if lines[i].startswith('          ') else '');i+=1
            scripts.append('\n'.join(block)+'\n');continue
        i+=1
    shell=[]
    for index,body in enumerate(scripts):
        p=subprocess.run(['bash','-n'],input=body.encode(),stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=10)
        need(p.returncode==0,('entire bash syntax',index,p.stderr.decode()))
        shell.append(dict(index=index,script=pin(body.encode()),exit_code=p.returncode,stderr=p.stderr.decode()))
    for path,before in records.items():need(read(path)[1]==before,('all whole inputs stable',path))
    result=dict(schema='heptatorch.main2296.complete-source-review-check.v1',
       status='PASS_COMPLETE_SOURCE_AND_INTERFACE_ONLY',inputs=53,Python_AST=16,
       functions=2296,blocks=24620,instructions=99869,unchanged_main_bodies=2271,
       exact_declaration_rebindings=policy['exact_header_rebindings'],original_typed_ABIs=2275,
       source_input_records=49,source_generated_records=48,source_output_records=51,
       source_report=pin(read(src/'report.json')[0]),partition_units=unit_rows,
       cold_input_count=93,portable_input_count=50,per_build_tool_processes=43,
       dual_tool_processes=86,complete_artifact_count=132,whole_inverse_helpers=unchanged,
       original_complete42_reader=reader_proof,image16_original_wrapper=wrapper_proof,
       archive_original=build.ARCHIVE_PIN,archive_members=213,archive_payload_bytes=70763569,
       selected_tools={k:{f:v[f] for f in ['bytes','sha256','git_blob_sha1','mode']} for k,v in tools.items()},
       full53_source_lock=locks,full_workflow=pin(workflow.encode()),shell_syntax=shell,
       compiler_executed=False,ELF_executed=False,Torch_executed=False,
       future_CI_SOURCE=None,future_cold_first=None,future_cold_second=None,future_pair=None,
       future_ELF=None,future_native20=None,future_official20=None,future_comparison=None)
    (out/'result.json').write_text(json.dumps(result,sort_keys=True,indent=2)+'\n')
    (out/'all-read-records.json').write_text(json.dumps(records,sort_keys=True,indent=2)+'\n')
    print(json.dumps(dict(status=result['status'],result=pin((out/'result.json').read_bytes()),
        inputs=53,Python_AST=16,shells=len(shell),source=(2296,24620,99869),units=42,artifacts=132,
        all_future_product_results_null=True),sort_keys=True))
if __name__=='__main__':main()
