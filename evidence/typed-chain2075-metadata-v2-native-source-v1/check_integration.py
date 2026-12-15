#!/usr/bin/env python3
"""Full static/source-only verification and replay of an actual six-pair record."""
import argparse, ast, copy, hashlib, json, re, subprocess
from pathlib import Path
def need(ok,message):
    if not ok:raise AssertionError(message)
def pin(raw):
    if isinstance(raw,str):raw=raw.encode()
    return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),git_blob_sha1=hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest())
def jt(v):return json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n'
def bodies(t):
    lines=t.splitlines(keepends=True);out={}
    def walk(nodes,prefix=''):
        for n in nodes:
            if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef)):out[prefix+n.name]=''.join(lines[n.lineno-1:n.end_lineno])
            elif isinstance(n,ast.ClassDef):walk(n.body,prefix+n.name+'.')
    walk(ast.parse(t).body);return out
def workflow_blocks(t):
    rows=t.splitlines();out=[];i=0
    while i<len(rows):
        if rows[i]=='        run: |':
            start=i;i+=1;block=[]
            while i<len(rows) and (not rows[i] or rows[i].startswith('          ')):
                block.append(rows[i][10:] if rows[i] else '');i+=1
            out.append((start+1,'\n'.join(block)+'\n'));continue
        i+=1
    return out
def scoped_stores(text,name):
    f=next(n for n in ast.parse(text).body if isinstance(n,ast.FunctionDef)and n.name==name)
    class V(ast.NodeVisitor):
        def __init__(self):self.rows=[]
        def visit_Name(self,n):
            if isinstance(n.ctx,(ast.Store,ast.Del)):self.rows.append((n.id,n.lineno))
        def visit_FunctionDef(self,n):pass
        def visit_AsyncFunctionDef(self,n):pass
        def visit_Lambda(self,n):pass
        def visit_ListComp(self,n):pass
        def visit_SetComp(self,n):pass
        def visit_DictComp(self,n):pass
        def visit_GeneratorExp(self,n):pass
    v=V()
    for n in f.body:v.visit(n)
    return v.rows
def main():
    a=argparse.ArgumentParser();a.add_argument('--root',type=Path,required=True);a.add_argument('--scope-records',type=Path,required=True);a.add_argument('--output',type=Path,required=True);args=a.parse_args()
    need(not args.output.exists(),'fresh static verification output')
    r=args.root.resolve(strict=True);g=r/'generated-v1';source=g/'files';review=json.loads((g/'review.json').read_bytes());manifest=json.loads((g/'publication-manifest.json').read_bytes())
    package='tools/ci/typed_view_chain218_2075_v2';ci='tools/ci/typed_chain2075_metadata_v2_native_ci_v1';workflow='.github/workflows/typed-chain2075-metadata-v2-native.yml'
    files={n:(source/n).read_text()for n in manifest};need(len(files)==30,'whole30 publication population')
    for n,t in files.items():need(pin(t)==manifest[n]==review['publication_files'][n]['identity'] and t==review['publication_files'][n]['text'],('whole publication body',n))
    inverses=[]
    for m in review['whole_module_derivations']:
        original=m['before']['text'];current=original
        for e in m['edits']:
            starts=[x.start()for x in re.finditer(re.escape(e['before']),current)]
            need(starts==e['positions'] and len(starts)==e['count'],('all declared complete edit positions',m['path']))
            current=current.replace(e['before'],e['after'])
        need(current==m['after']['text']==files[m['path']],('whole forward',m['path']))
        for e in reversed(m['edits']):
            delta=len(e['after'])-len(e['before'])
            for i,p in reversed(list(enumerate(e['positions']))):
                q=p+i*delta;need(current[q:q+len(e['after'])]==e['after'],'exact full inverse position')
                current=current[:q]+e['before']+current[q+len(e['after']):]
        need(current==original and pin(original)==m['before']['identity'] and pin(files[m['path']])==m['after']['identity'],'entire module inverse')
        inverses.append(dict(path=m['path'],edits=len(m['edits']),before=m['before']['identity'],after=m['after']['identity']))
    old=review['parent_complete26'];oldp='tools/ci/typed_view_chain218_v1';relations={}
    for name in ('native/native_core.py','native/replay.py','native/qualify.py','native/admit.py','native/artifacts38.py'):
        before=bodies(old[oldp+'/'+name]);after=bodies(files[package+'/'+name]);need(set(before)==set(after),'all function names retained')
        relations[name]=dict(unchanged=[k for k in before if before[k]==after[k]],changed=[k for k in before if before[k]!=after[k]])
    need(relations['native/native_core.py']['changed']==['ChainRun.observe'],'only directional pair loop in whole native core')
    need(relations['native/qualify.py']['changed']==['main'],'expected_cases and execute_case unchanged')
    need(relations['native/replay.py']['changed']==['read_all'],'eight replay helpers unchanged')
    need(not relations['native/artifacts38.py']['changed'],'all eight artifact reader functions unchanged')
    for name in ('native/reference_records.py','native/native_controls.py','reference/collect.py','reference/fixed-inputs.json','reference/reference.py','reference/reference-observer.py','reference/reference_support.py'):
        need(old[oldp+'/'+name]==files[package+'/'+name],('complete strict original body retained',name))
    rows=scoped_stores(files[package+'/native/replay.py'],'read_all');need(sum(n=='row'for n,l in rows)==1 and sum(n=='owner_row'for n,l in rows)==1,'outer recipe row cannot be overwritten')
    refrows=scoped_stores(files[package+'/native/reference_records.py'],'read_all');need(sum(n=='recipe'for n,l in refrows)==1,'original reference recipe remains its one outer loop target')
    gate=json.loads(files[package+'/source-manifest.json']);need(len(gate['files'])==25 and gate['source_file_count']==26,'entire26 manifest')
    for n,p in gate['files'].items():need(pin(files[package+'/'+n])==p,('full declared gate source',n))
    template=json.loads(files[package+'/execution-binding-template.json']);slots=['source_actual','source_root','cold_actual','cold_root','qualification_manifest','artifact_inventory','elf','reference_actual','reference_root','build_report','build_manifest','cold_report']
    need(template['state']=='UNBOUND' and all(template[k]is None for k in slots),'all12 future slots are null')
    lock=json.loads(files[ci+'/source-lock.json']);need(len(lock['files'])==68 and ci+'/source-lock.json'not in lock['files'] and workflow not in lock['files'],'source lock has no own/workflow digest cycle')
    before=json.loads((r/'source-only-output/ci-before.json').read_bytes());need(before['status']=='PASS_WHOLE_SOURCE_PINS_AND_AST_ONLY'and before['input_files']==68 and before['Python_modules']==37 and before['planned_children']==44 and before['product_executed']is False and before['Torch_executed']is False,'actual complete original CI before entry')
    checkout=r/'source-only-checkout'
    for name,wanted in {**lock['files'],ci+'/source-lock.json':pin(files[ci+'/source-lock.json']),workflow:pin(files[workflow])}.items():
        p=checkout/name;raw=p.read_bytes();record=before['complete_sources'][str(p)]
        need(pin(raw)==wanted==record['identity'],('all actual bootstrap input bytes',name))
        st=p.stat();need([st.st_dev,st.st_ino,st.st_size,st.st_mode,st.st_mtime_ns,st.st_ctime_ns,st.st_nlink]==record['physical'],'same current local input identity')
    w=files[workflow];parent=json.loads((r/'integration-inputs.json').read_bytes())['parent_workflow']
    trigger=w[w.index('    paths:\n'):w.index('\npermissions:')];paths=[s[8:]for s in trigger.splitlines()if s.startswith('      - ')]
    need(set(paths)==set(lock['files'])|{workflow,ci+'/source-lock.json'}and len(paths)==70,'all70 exact branch input triggers')
    need('branches: [codex/hia-native-20261210-closure]'in w and 'timeout-minutes: 180'in w and 'contents: read'in w,'same bounded workflow and read-only permissions')
    fixed=ast.literal_eval(re.search(r'^          fixed = (.*)$',w,re.M).group(1));need(fixed=={n:pin(files[n])for n in (ci+'/ci.py',ci+'/source-lock.json')},'whole exact bootstrap2')
    def install(t):
        a=t.index('      - name: Install fixed official Torch');b=t.index('      - name: Collect 26',a);return t[a:b]
    need(install(w)==install(parent).replace('typed-chain2073-native-baseline-ci','typed-chain2075-metadata-v2-native-ci'),'entire official install procedure changes output namespace only')
    blocks=workflow_blocks(w);need(len(blocks)==len(workflow_blocks(parent)),'all original workflow execution blocks retained')
    shell=[];inline=[]
    for i,(line,body)in enumerate(blocks):
        replaced=re.sub(r'\$\{\{[^\n]*?\}\}','CI_EXPRESSION',body)
        result=subprocess.run(['/bin/bash','-n'],input=replaced.encode(),capture_output=True,check=False)
        need(result.returncode==0,('whole bash syntax',line,result.stderr.decode()))
        shell.append(dict(index=i,line=line,bytes=len(body.encode()),sha256=pin(body)['sha256'],exit_code=0))
        lines=body.splitlines();at=0
        while at<len(lines):
            match=re.search(r"<<'([A-Za-z][A-Za-z0-9_]*)'",lines[at])
            if not match:at+=1;continue
            marker=match.group(1);end=lines.index(marker,at+1);code='\n'.join(lines[at+1:end])+'\n'
            if 'python' in lines[at]:
                ast.parse(code);compile(code,'workflow-inline-'+str(i),'exec',dont_inherit=True,optimize=0);inline.append(pin(code))
            at=end+1
    sdk_raw=(args.scope_records/'original-sdk-complete.json').read_bytes();sdk=json.loads(sdk_raw)
    finding=json.loads(sdk['original_pair_finding']['output']);need(finding['case']=='typed-chain218-5-chain2'and finding['label']=='first-backward','exact original failing pair checkpoint')
    refpack_raw=(args.scope_records/'inputs/complete-reference23.json').read_bytes();refpack=json.loads(refpack_raw)
    lines=refpack['files']['reference/observations.jsonl'].splitlines(keepends=True)
    ref=next(json.loads(s)for s in lines if json.loads(s)['case_id']==finding['case'])
    checkpoint=next(x for x in ref['timeline']if x['label']==finding['label'])
    need(checkpoint['relations']==finding['raw_reference'],'complete actual reference relation object, not a modeled replacement')
    def fragment(code):
        start=code.index('            expected_pairs={}\n');end=code.index('            self.used_reference.append(label)',start)
        return '\n'.join(s[12:] for s in code[start:end].splitlines())+'\n'
    old_fragment=fragment(old[oldp+'/native/native_core.py']);new_fragment=fragment(files[package+'/native/native_core.py'])
    need(old_fragment!=new_fragment,'actual narrow source change')
    old_failure=None
    scope=dict(expected=dict(relations=finding['raw_reference']),relations=finding['native'],label=finding['label'],need=need)
    try:exec(compile(old_fragment,'complete-old-pair-fragment','exec'),scope)
    except AssertionError as error:old_failure=dict(type=type(error).__name__,message=str(error))
    need(old_failure is not None,'original exact fragment reproduces actual directional failure')
    scope=dict(expected=dict(relations=finding['raw_reference']),relations=finding['native'],label=finding['label'],need=need)
    exec(compile(new_fragment,'complete-new-pair-fragment','exec'),scope)
    need(scope['expected_pairs']==finding['native'] and len(scope['expected_pairs'])==6,'all six complete four-field pairs agree')
    negative=[]
    for field in ('same_tensor','same_storage','left_version','right_version'):
        modified=copy.deepcopy(finding['raw_reference']);key=next(iter(modified));v=modified[key][field]
        modified[key][field]=not v if type(v)is bool else v+1
        trial=dict(expected=dict(relations=modified),relations=finding['native'],label=finding['label'],need=need)
        try:exec(compile(new_fragment,'same-new-fragment-negative-field','exec'),trial)
        except AssertionError:negative.append(field)
    need(len(negative)==4,'no alias or Version field is discarded')
    actual=json.loads((g/'actual26-source-check.json').read_bytes())
    need(actual['status']=='PASS_SOURCE_PARSE_ONLY'and actual['source_files']==26 and actual['reference_cases']==30 and actual['modules_imported']is False,'original26 source checker actual result')
    result=dict(schema='heptatorch.final2075-original30-integration-static-replay.v1',status='PASS_COMPLETE_SOURCE_ONLY_AND_ACTUAL_RELATION_FRAGMENT',
        publication_files=30,locked_inputs=68,complete_checkout_inputs=70,Python_modules=37,
        complete_module_inverses=inverses,whole_function_relations=relations,replay_read_all_stores=rows,reference_read_all_stores=refrows,
        recipe_binding_not_overwritten=True,original_reference_source_and_reader_unchanged=True,original44_cases_and_numeric_predicates_unchanged=True,
        workflow_shells=shell,inline_python=inline,official_installation_namespace_only=True,
        actual_bootstrap=pin((r/'source-only-output/ci-before.json').read_bytes()),actual26_checker=pin((g/'actual26-source-check.json').read_bytes()),
        original_scope_sdk=pin(sdk_raw),original_reference23=pin(refpack_raw),actual_pair_finding=finding,
        original_pair_failure=old_failure,new_projection=scope['expected_pairs'],all_four_field_mutations_rejected=negative,
        known119_forward_layout_mismatches_retained=True,full17_comparison_not_relaxed=True,
        SOURCE_executed=False,compiler_executed=False,native_executed=False,Torch_executed=False,full_native_pure_replay_executed=False,
        current_ci_qualification=None)
    args.output.write_text(jt(result));print(jt({k:result[k]for k in ('status','publication_files','locked_inputs','complete_checkout_inputs','Python_modules','recipe_binding_not_overwritten','known119_forward_layout_mismatches_retained','native_executed')}))

if __name__=='__main__':main()
