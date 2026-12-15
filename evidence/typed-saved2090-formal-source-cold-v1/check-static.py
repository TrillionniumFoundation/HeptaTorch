#!/usr/bin/env python3
"""Lossless static and archived original-SOURCE check. Never runs cold or ELF."""
import argparse, ast, hashlib, json, os, re, stat, subprocess, sys, tempfile, types
from pathlib import Path

NEW='tools/ci/typed_saved2090_cold_v1'
OLD='tools/ci/typed_chain2077_add_layout_cold_v1'
WORKFLOW='.github/workflows/typed-saved2090-source-cold.yml'
RAW_PIN=dict(bytes=25325242,sha256='25b1771f05d256523b824ff8a95e33b74593449ead3abd0f31275fcaccd81fb0',
             git_blob_sha1='6f1b54323300f49dc224505eebd6028a573b3731')

def need(ok,message):
    if not ok:raise AssertionError(message)

def pin(raw):
    return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),
        git_blob_sha1=hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest())

def json_bytes(v):
    return (json.dumps(v,sort_keys=True,indent=2,ensure_ascii=False,allow_nan=False)+'\n').encode()

def fn(text,name):
    lines=text.splitlines(keepends=True)
    n=next(n for n in ast.parse(text).body if isinstance(n,ast.FunctionDef) and n.name==name)
    return ''.join(lines[n.lineno-1:n.end_lineno])

def load_module(raw,filename,name):
    m=types.ModuleType(name);m.__file__=filename;sys.modules[name]=m
    exec(compile(raw,filename,'exec',dont_inherit=True,optimize=0),m.__dict__)
    return m

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--capsule',type=Path,required=True)
    ap.add_argument('--output',type=Path,required=True)
    args=ap.parse_args()
    need(__debug__,'assertions required')
    raw=args.capsule.read_bytes();need(pin(raw)==RAW_PIN,'entire immutable source/evidence capsule')
    c=json.loads(raw)
    need(c['schema']=='heptatorch.saved2090.complete-static-and-original-source.v1'
         and c['baseline_commit']=='015ec39204ee4882778745b58077711e5be5c94a','exact frozen original source baseline')
    objects={k:v.encode() for k,v in c['complete_objects'].items()}
    need(len(objects)==84 and all(pin(v)['git_blob_sha1']==k for k,v in objects.items()),
         'all84 complete unique original UTF8 bodies')
    repo=Path(c['original_repository']);source=Path(c['original_source_output'])
    repo_files=c['repository_files'];source_files=c['original_SOURCE_files'];records=c['original_full_physical_records']
    need(len(repo_files)==31 and len(source_files)==48 and len(records)==91,'entire recorded byte and identity populations')
    def rfile(name):return objects[repo_files[name]]
    def ofile(name):return objects[source_files[name]]
    def review(name):return objects[c['review_files'][name]]
    def archive_read(path,expected=None):
        row=records[str(path)]
        data=objects[row['git_blob_sha1']]
        actual=pin(data)
        need(all(row[k]==actual[k] for k in actual),'full recorded body identity')
        if expected is not None:
            need(all(actual[k]==expected[k] for k in ('bytes','sha256')),'exact frozen bytes/SHA')
            if 'git_blob_sha1' in expected:need(actual['git_blob_sha1']==expected['git_blob_sha1'],'exact frozen Git')
        return data,dict(row)
    for path,row in records.items():
        data,_=archive_read(Path(path));p=row['physical']
        need(row['path']==path and len(p)==7 and all(type(n)is int for n in p)
             and p[2]==len(data) and stat.S_ISREG(p[3]) and stat.S_IMODE(p[3])==row['mode']
             and p[6]==1,'all original whole ordinary single-link physical identities retained losslessly')
    manifest=json.loads(review('source-input-manifest.json'))
    publication=json.loads(review('publication-manifest.json'))
    need(publication==c['production_manifest'] and len(publication)==9,'nine exact production leaves')
    external=c['external_binary_inputs']
    need(len(external)==1 and external[0]['path']=='evidence/combined2044-native-v1/combined2044-complete.tar.xz',
         'only fixed original binary tool archive is outside the UTF8 capsule')
    for name,expected in manifest['inputs'].items():
        if name==external[0]['path']:
            need(expected==external[0]['identity'],'entire original archive identity preserved')
        else:need(pin(rfile(name))==expected,('entire source input',name))
    for row in publication:
        need(row['mode']=='100644' and pin(rfile(row['path']))=={
            k:row[k] for k in ('bytes','sha256','git_blob_sha1')},'all exact new source bytes and Git modes')
    need(manifest['workflow_input_count']==len(manifest['inputs'])==30
         and manifest['fixed_count']==21 and manifest['source_input_count']==25
         and manifest['cold_input_count']==66,'exact newly derived complete dependency cardinalities')
    inverse=json.loads(review('complete-module-inverse.json'))
    need(len(inverse['modules'])==6,'six full production module/document derivations')
    for row in inverse['modules']:
        before=row['before'];after=row['after'];lines=after.splitlines(keepends=True)
        need(pin(before.encode())==row['before_pin'] and pin(after.encode())==row['after_pin']
             and after.encode()==rfile(row['path']),'whole module endpoints')
        for edit in reversed(row['edits']):
            need(''.join(lines[edit['after_start']:edit['after_end']])==edit['after'],'whole inverse segment')
            lines[edit['after_start']:edit['after_end']]=edit['before'].splitlines(keepends=True)
        need(''.join(lines)==before,'entire inverse module bytes')
        lines=before.splitlines(keepends=True)
        for edit in reversed(row['edits']):
            need(''.join(lines[edit['before_start']:edit['before_end']])==edit['before'],'whole forward segment')
            lines[edit['before_start']:edit['before_end']]=edit['after'].splitlines(keepends=True)
        need(''.join(lines)==after,'entire forward module bytes')
    parent_files=inverse['original_parent_package_full_files']
    common=['need','pin','signature','read','canonical_file','write_new','json_bytes','dump_new','load_pinned']
    helper_pins={}
    for filename,extras in [('build.py',['recover_tools','bind_process']),('source.py',[]),('pair.py',[])]:
        before=parent_files[OLD+'/'+filename];after=rfile(NEW+'/'+filename).decode()
        helper_pins[filename]={}
        for name in common+extras:
            need(fn(before,name)==fn(after,name),('complete unchanged original helper',filename,name))
            helper_pins[filename][name]=pin(fn(after,name).encode())
    old_artifact=parent_files[OLD+'/artifacts38.py'];new_artifact=rfile(NEW+'/artifacts38.py').decode()
    helper_pins['artifacts38.py']={}
    for node in ast.parse(old_artifact).body:
        if isinstance(node,ast.FunctionDef):
            need(fn(old_artifact,node.name)==fn(new_artifact,node.name),'all eight complete original artifact functions')
            helper_pins['artifacts38.py'][node.name]=pin(fn(new_artifact,node.name).encode())
    need(sum(map(len,helper_pins.values()))==37,'all37 original helper bodies unchanged')
    build=load_module(rfile(NEW+'/build.py'),str(repo/NEW/'build.py'),'saved2090_check_build')
    original_build=load_module(parent_files[OLD+'/build.py'].encode(),str(repo/OLD/'build.py'),'saved2090_check_old_build')
    for name in ('PROCESS_LIMITS','BACKEND_LIMITS','ARCHIVE','ARCHIVE_PIN','MANIFEST_PIN',
                 'ARCHIVE_MEMBERS','ARCHIVE_TOTAL_PAYLOAD_BYTES','TOOL_PINS','EXTERNALS','FIXED_BASE'):
        need(getattr(build,name)==getattr(original_build,name),('whole unchanged limit/toolchain',name))
    need(build.BACKEND_LIMITS['parameters']==16 and build.BACKEND_LIMITS['stack_bytes']==8<<20
         and build.PROCESS_LIMITS['image_bytes']==8<<20
         and build.PROCESS_LIMITS['minimum_available_bytes']==512<<20,'unchanged precise original resource gates')
    build.read=archive_read
    parser=load_module(rfile(build.FIXED_BASE+'/build_portable.py'),
        str(repo/build.FIXED_BASE/'build_portable.py'),'saved2090_check_original_parser')
    candidate=rfile(build.CANDIDATE);parent=rfile(build.PARENT)
    parsed,policy=build.verify_source(parser,parent,candidate)
    rng=parser.parse_source(rfile(build.FIXED_BASE+'/rng03.hepta'),unit=True)
    need(sorted(rng['exports'])==build.EXTERNALS,'same complete RNG external namespace')
    policy['external_definition_pins']={name:pin(rng['definitions'][name]) for name in build.EXTERNALS}
    need(build.json_bytes(policy)==ofile('source-policy.json'),'whole original production SOURCE policy regenerated')
    report=json.loads(ofile('report.json'))
    need(report['status']=='PASS_FORMAL_SOURCE_ONLY' and report['schema']=='heptatorch.typed-saved2090.formal-source.v1'
         and report['source']==build.CANDIDATE_PIN and report['parent']==build.PARENT_PIN
         and (report['functions'],report['blocks'],report['instructions'],report['units'])==(2090,22845,90104,38)
         and report['unchanged_functions']==2075 and report['core_units']==36
         and report['external_support_units']==2
         and report['changed_functions']==policy['changed_functions']
         and report['added_functions']==policy['added_functions'],'complete actual SOURCE outcome and counts')
    for flag in ('formal_original_python_parser_executed','formal_original_python_partition_executed',
                 'predicted_units_fully_matched','all_inputs_and_generated_sources_rechecked',
                 'source_proof_does_not_authorize_native_execution'):
        need(report[flag] is True,('original successful SOURCE gate',flag))
    for flag in ('compiler_executed','linker_executed','result_executable_executed','Torch_executed',
                 'runtime_qualified','historical_qualification_transferred'):
        need(report[flag] is False,('no product or inherited qualification',flag))
    need(report['repository']==str(repo) and report['output']==str(source)
         and report['limits']==build.PROCESS_LIMITS
         and report['initial_available_bytes']>=build.PROCESS_LIMITS['minimum_available_bytes']
         and report['orig_argv']==['python3.12','-I','-S','-B',*report['argv']],'real original SOURCE invocation and resource witness')
    expected_argv=[str(repo/NEW/'source.py'),'--repository',str(repo),'--source',str(repo/build.CANDIDATE),
        '--source-sha256',build.CANDIDATE_PIN['sha256'],'--source-bytes',str(build.CANDIDATE_PIN['bytes']),
        '--output',str(source)]
    need(report['argv']==expected_argv,'exact original actual SOURCE command')
    input_paths={str(repo/name) for name in build.FIXED}|{
        str(repo/NEW/'build.py'),str(repo/NEW/'source.py'),str(repo/build.PARENT),str(repo/build.CANDIDATE)}
    need(len(input_paths)==25 and set(report['bound_input_inventory'])==input_paths,'complete25 actual SOURCE inputs')
    for field in ('bound_input_inventory','generated_input_inventory'):
        for name,row in report[field].items():need(records[name]==row,('full original recorded metadata',field,name))
    need(len(report['generated_input_inventory'])==44
         and len(report['complete_output_inventory'])==47
         and set(source_files)==set(report['complete_output_inventory'])|{'report.json'},
         'all44 generated identities and all48 complete original outputs')
    for relative,row in report['complete_output_inventory'].items():
        need(records[str(source/relative)]==row and pin(ofile(relative))=={k:row[k] for k in ('bytes','sha256','git_blob_sha1')},
             ('complete original output body and physical identity',relative))
    need(ofile('source.hepta')==ofile('partition/runtime.hepta')==candidate,'both complete original candidate copies')
    prediction=json.loads(rfile(build.PARTITION_PREDICTION))
    source_manifest=json.loads(ofile('partition/manifest.json'))
    need(source_manifest==prediction['manifest'],'all original generated manifest fields')
    partition=json.loads(ofile('partition/partition.json'))
    need(partition['status']=='SOURCE_CHECKED_NATIVE_NOT_RUN'
         and partition['compiler_executed'] is False and partition['runtime_executed'] is False
         and partition['original_unit_pins_reproduced'] is False,'original partition execution boundary')
    def parser_bound(path, expected=None):
        data=archive_read(Path(path))[0]
        if expected is not None:
            need(hashlib.sha256(data).hexdigest()==parser.digest(expected),
                 'complete original parser expected-SHA callback')
        return data
    _,_,unit_summary=parser.check_sources(source_manifest,source/'partition',parser_bound)
    need(unit_summary['functions']==2090 and unit_summary['blocks']==22845
         and unit_summary['instructions']==90104 and unit_summary['units_planned']==38,
         'actual original full38-unit/source/graph/parameter validator re-executed')
    for key,value in unit_summary.items():need(partition[key]==value,('all source partition summary fields',key))
    for declared,expected in zip(source_manifest['units'],prediction['units']):
        body=ofile('partition/'+declared['path'])
        need(pin(body)=={k:expected[k] for k in ('bytes','sha256','git_blob_sha1')}
             and declared['name']==expected['name'] and declared['sha256']==pin(body)['sha256'],
             'all38 complete generated source-unit bytes')
    stage=report['stages'][0]
    need(len(report['stages'])==1 and stage['label']=='partition' and stage['timeout_seconds']==60,
         'only one original Python partition stage')
    bound=build.bind_process(source/'processes/partition',stage['actual']['original'],stage['command'],60)
    need(bound==stage['actual'] and stage['original_receipt_path']==str(source/'processes/partition/runner.json'),
         'unmodified original full process receipt and both EOF streams independently rebound')
    need(stage['command']==[report['interpreter'],'-I','-S','-B',
        str(repo/build.FIXED_BASE/'partition_portable.py'),'--runtime',str(source/'source.hepta'),
        '--rng',str(repo/build.FIXED_BASE/'rng03.hepta'),'--owners',str(repo/build.FIXED_BASE/'owners.hepta'),
        '--name',build.PROFILE,'--prefix',build.PROFILE,'--output',str(source/'partition')],
        'whole actual original partition argv')
    art=load_module(new_artifact.encode(),str(repo/NEW/'artifacts38.py'),'saved2090_check_artifacts')
    old_reader=rfile(art.ORIGINAL);need(hashlib.sha256(old_reader).hexdigest()==art.ORIGINAL_SHA,'full original artifact-reader source')
    derived=old_reader
    for before,after,count in art.EDITS:
        need(derived.count(before)==count,'exact original36-to38 reader edit count')
        derived=derived.replace(before,after)
    backward=derived
    for before,after,count in reversed(art.EDITS):
        need(backward.count(after)==count,'exact complete reader inverse count')
        backward=backward.replace(after,before)
    need(backward==old_reader and art.FUNCTIONS==2090 and art.PREFIX=='typed_saved2090_v1','full original120-reader inverse and own profile')
    compile(derived,'original120-reader-with-frozen38-unit-adaptation','exec',dont_inherit=True,optimize=0)
    workflow=rfile(WORKFLOW).decode()
    lock_match=re.search(r'^          expected = (.*)$',workflow,re.M)
    need(lock_match is not None and json.loads(lock_match.group(1))==
        {name:[row['bytes'],row['sha256']] for name,row in manifest['inputs'].items()},'entire workflow source lock')
    paths=re.search(r'    paths:\n(.*?)\npermissions:',workflow,re.S).group(1)
    actual_paths=[line[len('      - '):] for line in paths.splitlines() if line]
    need(len(actual_paths)==31 and set(actual_paths)==set(manifest['inputs'])|{WORKFLOW}
         and '    branches: [codex/hia-native-20261210-closure]\n' in workflow
         and '  contents: read\n' in workflow and 'workflow_dispatch' not in workflow
         and 'timeout-minutes: 90\n' in workflow and 'cancel-in-progress: false\n' in workflow,
         'exact31 triggers, branch-only/read-only workflow and original duration/concurrency boundary')
    need(workflow.count(str('\"$GITHUB_WORKSPACE/'+NEW+'/build.py\"'))==2
         and workflow.count(str('\"$GITHUB_WORKSPACE/'+NEW+'/source.py\"'))==1
         and workflow.count(str('\"$GITHUB_WORKSPACE/'+NEW+'/pair.py\"'))==1
         and workflow.count('--source-bytes 6586178')==3
         and '--output \"$RUNNER_TEMP/typed-saved2090-source-cold-ci/first\"' in workflow
         and '--output \"$RUNNER_TEMP/typed-saved2090-source-cold-ci/second\"' in workflow,
         'only formalSOURCE, two separate exact cold builds and one full pair; no guessed new ELF')
    includes=re.findall(r'--include workspace/([^\s\\\\]+)',workflow)
    need(len(includes)==31 and set(includes)==set(actual_paths),'every exact source input and workflow archived')
    pycount=0
    for name in manifest['inputs']:
        if name.endswith('.py'):
            compile(rfile(name),name,'exec',dont_inherit=True,optimize=0);pycount+=1
    need(pycount==13 and 'assert len(result) == 30 and modules == 13' in workflow,
         'all13 actual Python modules syntax-compiled')
    # Shell bodies are syntax-checked only; commands are never executed.
    scripts=[]
    lines=workflow.splitlines()
    for i,line in enumerate(lines):
        if line=='        run: |':
            j=i+1;body=[]
            while j<len(lines) and (lines[j].startswith('          ') or lines[j]==''):
                body.append(lines[j][10:] if lines[j].startswith('          ') else '')
                j+=1
            scripts.append('\n'.join(body)+'\n')
    for script in scripts:
        p=subprocess.run(['bash','-n'],input=script.encode(),stdout=subprocess.PIPE,stderr=subprocess.PIPE,check=False)
        need(p.returncode==0,('complete workflow shell syntax',p.stderr.decode()))
    need(len(scripts)==8,'all eight complete shell step bodies syntax-checked without execution')
    result=dict(schema='heptatorch.saved2090.independent-static-and-original-source-check.v1',
        status='PASS_COMPLETE_STATIC_AND_ORIGINAL_SOURCE_RECORDS_ONLY',
        capsule=RAW_PIN,production_leaves=9,complete_unique_objects=84,complete_repository_files=31,
        complete_workflow_inputs=30,original_SOURCE_outputs=48,original_full_physical_records=91,
        original_SOURCE_inputs=25,original_SOURCE_generated_records=44,
        formal_source_report=pin(ofile('report.json')),formal_source_policy=pin(ofile('source-policy.json')),
        original_partition_receipt=pin(ofile('processes/partition/runner.json')),
        original_partition_stdout=pin(ofile('processes/partition/runner.stdout')),
        original_partition_stderr=pin(ofile('processes/partition/runner.stderr')),
        source=build.CANDIDATE_PIN,parent=build.PARENT_PIN,functions=2090,blocks=22845,instructions=90104,
        changes=2,additions=13,unchanged_functions=2075,all_original_signatures_preserved=2077,
        original_helpers=helper_pins,whole_module_inverses=6,
        all38_unit_bytes_and_original_validator_passed=True,reader_inverse_full_byte_equality=True,
        original_reader=pin(old_reader),derived_complete120_reader=pin(derived),
        limits=build.PROCESS_LIMITS,backend_limits=build.BACKEND_LIMITS,Python_modules=13,bash_bodies=8,
        source_initial_available_bytes=report['initial_available_bytes'],
        original_SOURCE_identity_not_recreated=True,archived_read_adapter_only_for_frozen_evidence=True,
        original_binary_archive=external[0]['identity'],binary_archive_inside_this_UTF8_capsule=False,
        cold_compiler_or_linker_executed=False,ELF_executed=False,Torch_executed=False,
        future_cold_actual=None,future_ELF_actual=None,numerical_qualification=None)
    need(not args.output.exists(),'fresh independent result output')
    args.output.parent.mkdir(parents=True,exist_ok=True)
    with args.output.open('xb') as s:s.write(json_bytes(result))
    print(json.dumps({key:value for key,value in result.items() if key!='original_helpers'},sort_keys=True))

if __name__=='__main__':main()
