#!/usr/bin/env python3
"""Derive independent2077 gates without executing a tensor, compiler, or reference."""
import argparse, ast, hashlib, json, re
from pathlib import Path
OLD_PACKAGE="tools/ci/typed_view_chain218_2075_v2"
PACKAGE="tools/ci/typed_view_chain218_2077_add_v1"
OLD_CI="tools/ci/typed_chain2075_metadata_v2_native_ci_v1"
CI="tools/ci/typed_chain2077_add_layout_native_ci_v1"
OLD_COLD="tools/ci/typed_chain2075_metadata_v2_cold_v1"
COLD="tools/ci/typed_chain2077_add_layout_cold_v1"
OLD_WORKFLOW=".github/workflows/typed-chain2075-metadata-v2-native.yml"
WORKFLOW=".github/workflows/typed-chain2077-add-layout-native.yml"
OLD_COLD_WORKFLOW=".github/workflows/typed-chain2075-metadata-v2-source-cold.yml"
COLD_WORKFLOW=".github/workflows/typed-chain2077-add-layout-v1-source-cold.yml"
OLD_ROOT="typed-chain2075-metadata-v2-native-ci"
ROOT="typed-chain2077-add-layout-native-ci"
SOURCE={"bytes":6533180,"sha256":"faa0fb25d0625c6fd839c2a434516bc1d6817e942b6d0a8a3e6eb138340d98c8","git_blob_sha1":"d3b06766b3dcf30ec4715aa2063ec1ee7dc2fa38"}
ELF={"bytes":7999488,"sha256":"93f4d05212de0845c09437a7fbc7babfe8405677c80189af24b4d8e28e220e56","git_blob_sha1":"18327181441916408cfb5fd87723ec398ecd8032"}
SCOPE_MASTER={"bytes":18234,"sha256":"0ef370ba594a27806b55a27d743e5fc00b3d2e1308363427b3fdf7b56c43bc2a","git_blob_sha1":"c7713aec994be4d84445e4e427241f0cd61589c9"}
SOURCE_PATH="tools/current_runtime/typed_view_chain218_v1/add_layout2077_v1/generated/aggregate.hepta"
def need(ok,message):
    if not ok:raise AssertionError(message)
def pin(text):
    raw=text.encode() if isinstance(text,str) else text
    return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),git_blob_sha1=hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest())
def jt(value):return json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+'\n'
class Module:
    def __init__(self,path,before):self.path=path;self.before=before;self.text=before;self.edits=[]
    def replace(self,before,after,count=None):
        actual=self.text.count(before)
        if count is None:count=actual
        need(before!=after and before and actual==count and count>0,(self.path,'exact edit count',before[:100],count,actual))
        positions=[];at=0
        while True:
            at=self.text.find(before,at)
            if at<0:break
            positions.append(at);at+=len(before)
        self.edits.append(dict(before=before,after=after,count=count,positions=positions));self.text=self.text.replace(before,after)
    def record(self):
        inverse=self.text
        for e in reversed(self.edits):
            delta=len(e['after'])-len(e['before'])
            for i,p in reversed(list(enumerate(e['positions']))):
                q=p+i*delta;need(inverse[q:q+len(e['after'])]==e['after'],(self.path,'exact inverse extent',q))
                inverse=inverse[:q]+e['before']+inverse[q+len(e['after']):]
        need(inverse==self.before,(self.path,'whole module inverse'))
        return dict(path=self.path,before=dict(identity=pin(self.before),text=self.before),after=dict(identity=pin(self.text),text=self.text),edits=self.edits,complete_whole_inverse=True)
def function_bodies(text):
    tree=ast.parse(text);lines=text.splitlines(keepends=True);out={}
    def visit(nodes,prefix=''):
        for n in nodes:
            if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef)):out[prefix+n.name]=''.join(lines[n.lineno-1:n.end_lineno])
            elif isinstance(n,ast.ClassDef):visit(n.body,prefix+n.name+'.')
    visit(tree.body);return out
def source_audit(text):
    fn=next(n for n in ast.parse(text).body if isinstance(n,ast.FunctionDef) and n.name=='read_all')
    class Stores(ast.NodeVisitor):
        def __init__(self):self.rows=[]
        def visit_Name(self,n):
            if isinstance(n.ctx,(ast.Store,ast.Del)):self.rows.append(dict(name=n.id,line=n.lineno))
        def visit_FunctionDef(self,n):pass
        def visit_AsyncFunctionDef(self,n):pass
        def visit_Lambda(self,n):pass
        def visit_ListComp(self,n):pass
        def visit_SetComp(self,n):pass
        def visit_DictComp(self,n):pass
        def visit_GeneratorExp(self,n):pass
    s=Stores()
    for n in fn.body:s.visit(n)
    return s.rows

def derive_gate(inp):
    old=inp['parent_package'];formal=inp['formal_package'];files={p.replace(OLD_PACKAGE,PACKAGE,1):t for p,t in old.items()};modules=[]
    old_source=json.loads(old[OLD_PACKAGE+'/execution-binding-template.json'])['source']
    def edit(name):return Module(PACKAGE+'/'+name,files[PACKAGE+'/'+name])
    def finish(m):files[m.path]=m.text;modules.append(m.record())
    m=edit('native/admit.py');m.replace('actual2075 V2','actual2077 Add-layout',1)
    for k in ('bytes','sha256','git_blob_sha1'):m.replace(str(old_source[k]),str(SOURCE[k]),1)
    m.replace('FUNCTIONS=2075','FUNCTIONS=2077',1);m.replace('actual new2075 V2 binding','actual new2077 Add-layout binding',1)
    m.replace("'typed_chain2075_metadata_v2'","'typed_chain2077_add_layout_v1'",1);finish(m)
    m=edit('native/artifacts38.py');m.replace(m.text,formal[COLD+'/artifacts38.py'],1);finish(m)
    m=edit('native/qualify.py');m.replace('frozen2075 V2','frozen2077 Add-layout',1);m.replace('functions=2075','functions=2077',1);finish(m)
    m=edit('native/replay.py');m.replace("complete['functions']==2075","complete['functions']==2077",1)
    m.replace('whole own2075 V2 qualification report','whole own2077 Add-layout qualification report',1);finish(m)
    m=edit('execution-binding-template.json');t=json.loads(m.text);t['source']=SOURCE;t['functions']=2077
    t['note']='Unbound2077 Add-layout example. All12 actual slots stay null in source. A separate binding is generated only from this CI complete SOURCE, two cold builds, whole ELF and original30 reference custody. The observed local93f4d052 identity is expected bytes only and does not transfer numerical qualification.'
    m.replace(m.text,json.dumps(t,indent=2,allow_nan=False)+'\n',1);finish(m)
    need(files[PACKAGE+'/native/native_core.py']==old[OLD_PACKAGE+'/native/native_core.py'],'whole strict17 numerical and four-value directional relation observer unchanged')
    return files,modules,old_source

GATE_README='''# Add-layout2077: original30 reference and44 native children

This derives the complete26-source gate from the separately frozen final2075
baseline. The original30 recipes and order,26 supported lifetimes,4 independent
domain observations and14 native control children remain identical. Every
supported checkpoint compares all17 fields. Every Owner, rollback, release,
argument, status and process predicate remains mandatory.

The complete candidate is6,533,180 bytes, SHA256
faa0fb25d0625c6fd839c2a434516bc1d6817e942b6d0a8a3e6eb138340d98c8.
It preserves2074 final2075 function bodies, adds two bounded layout helpers,
and changes one allocation call in tad218_create_add. Formal admission
independently verifies all three full source inverses to original2073,
2077 functions and38 original partition units. Cold admission requires38 fresh
objects plus one link and all120 complete current artifacts.

All12 execution binding slots remain null in source. The separate binding is
built from this runner's actual SOURCE, cold reports, full ELF and private
reference custody. Nothing is added to its own source digest.

The inherited reader fixes remain byte-identical: owner_row cannot overwrite
the outer recipe row, and reversed relation keys swap left/right Versions while
retaining same_tensor and same_storage. The complete reference collector and
custody reader remain unchanged. All23 reference files, four supervised receipts,
full17-field observations and the private installation are required.

Original2075 full17 sum-layout failures remain preserved. Scope's separate2077
local diagnostics reported zero differences for the original26 supported cases
and the independent42 summary domain. Those results are provenance only.
This new CI must actually run its original30/44 comparisons; it has no prior
numerical credit. The independent42 and standalone-empty probes are not added
to this denominator.

No CI/native/Torch/pure execution occurs while generating this source package.
'''

CI_README='''# Independent2077 Add-layout official30/native44 CI

The workflow executes formal SOURCE and two independent38-object cold builds,
compares all120 complete artifacts, then creates an external execution binding.
The original compiler/linker, process supervision and all resource gates remain.

Expected ELF7999488/93f4d05212de0845c09437a7fbc7babfe8405677c80189af24b4d8e28e220e56
was captured in local actual masterc7713aec994be4d84445e4e427241f0cd61589c9.
Its original cold wrapper failed after successful compilation because an inherited
reader retained FUNCTIONS=2075. That failure is preserved. A separately fixed
single constant2077 allowed full120-artifact read-only verification without
recompilation. The new formal reader explicitly requires2077.

Fresh CI builds must reproduce full ELF bytes/SHA/Git. The pair.native report
retains exactly bytes and sha256; a separate whole ELF read binds the three-field
identity. The formal cold stage discovers its output independently.

The workflow binds all69 source inputs and71 exact trigger paths. Its source
lock excludes its own digest; workflow and bootstrap identities are rechecked
before and after. All12 execution slots use actual same-run reports.

Original30 recipes,26 supported plus4 domain observations and14 controls are
unchanged. Numerical17-field, directional four-value alias and Owner equality
remain strict. Neither original2075 failures nor separate2077 local diagnostics
are transferred to this run. Any actual mismatch preserves its failure records.

The full archive/upload gate is retained. The additional compact artifact
preserves all23 raw reference files, full process receipts, private environment
inventories, exact source bindings and metadata-only node symlink records.
Only large wheel/installation bodies are omitted from that extra artifact;
the full original archive still includes them.
'''

def complete_gate(inp,files,modules):
    old=inp['parent_package']
    m=Module(PACKAGE+'/README.md',old[OLD_PACKAGE+'/README.md']);m.replace(m.text,GATE_README,1)
    files[m.path]=m.text;modules.append(m.record())
    m=Module(PACKAGE+'/source-manifest.json',old[OLD_PACKAGE+'/source-manifest.json']);manifest=json.loads(m.text)
    manifest['repository_path']=PACKAGE;manifest['source_candidate']=SOURCE;manifest['source_publication']=inp['source_publication']
    manifest['files']={name:pin(files[PACKAGE+'/'+name]) for name in manifest['files']}
    manifest['parent_complete_source_manifest']=pin(m.before)
    manifest['new_reader_repairs']=['inner Owner row does not replace recipe row','reference pairs retain all four values in the native role order']
    m.replace(m.text,json.dumps(manifest,indent=2,allow_nan=False)+'\n',1);files[m.path]=m.text;modules.append(m.record())
    need(len(files)==26,'all26 exact complete gate sources')
    replay_audit=source_audit(files[PACKAGE+'/native/replay.py'])
    reference_audit=source_audit(files[PACKAGE+'/native/reference_records.py'])
    need(sum(x['name']=='row' for x in replay_audit)==1,'only selected recipe assigns row in replay read_all')
    need(sum(x['name']=='owner_row' for x in replay_audit)==1,'exactly one Owner tuple target')
    need(sum(x['name']=='recipe' for x in reference_audit)==1,'reference recipe assigned only by outer actual-line loop')
    return replay_audit,reference_audit

def derive_ci(inp,files,modules,old_source):
    m=Module(CI+'/ci.py',inp['parent_ci'])
    for before,after in ((OLD_PACKAGE,PACKAGE),(OLD_COLD,COLD),(OLD_WORKFLOW,WORKFLOW)):m.replace(before,after)
    for k in ('bytes','sha256','git_blob_sha1'):m.replace(str(old_source[k]),str(SOURCE[k]),1)
    parent_lock=json.loads(inp['parent_source_lock'])
    for k in ('bytes','sha256','git_blob_sha1'):m.replace(str(parent_lock['elf'][k]),str(ELF[k]),1)
    m.replace('2075','2077');m.replace('430','431',3);files[m.path]=m.text;modules.append(m.record())
    files[CI+'/README.md']=CI_README
    lockfiles={};formal=inp['formal_package']
    for name,(size,digest) in inp['formal_expected'].items():
        if name in formal:identity=pin(formal[name])
        elif name in parent_lock['files']:identity=parent_lock['files'][name]
        elif name==SOURCE_PATH:identity=SOURCE
        else:raise AssertionError(('unknown complete source identity',name))
        need((identity['bytes'],identity['sha256'])==(size,digest),('formal source endpoint',name))
        lockfiles[name]=identity
    need(len(lockfiles)==33,'formal original complete33 dependencies')
    lockfiles[COLD_WORKFLOW]=pin(formal[COLD_WORKFLOW])
    for name,identity in parent_lock['files'].items():
        if name.startswith(('compatibility/','tools/strict_private_reference_v1/')) or name in ('tests/pinned_reference_custody.py','tests/rankn_float_copysign_v1/reference_environment.py'):
            need(name not in lockfiles or lockfiles[name]==identity,'shared endpoint agreement');lockfiles[name]=identity
    lockfiles.update({p:pin(t) for p,t in files.items()})
    lock=dict(schema='heptatorch.typed-chain2077.native-ci-source-lock.v1',source=SOURCE,elf=ELF,files=dict(sorted(lockfiles.items())),lock_excluded_from_own_hash=True,workflow_bound_before_and_after=True)
    files[CI+'/source-lock.json']=jt(lock)
    m=Module(CI+'/source-lock.json',inp['parent_source_lock']);m.replace(m.text,files[m.path],1);modules.append(m.record())
    return lock

def derive_workflow(inp,files,modules,old_source,lock):
    m=Module(WORKFLOW,inp['parent_workflow'])
    substitutions=[(OLD_WORKFLOW,WORKFLOW),(OLD_COLD_WORKFLOW,COLD_WORKFLOW),(OLD_PACKAGE,PACKAGE),(OLD_CI,CI),(OLD_COLD,COLD),
        (OLD_ROOT,ROOT),('typed-chain2075-metadata-v2-native-evidence','typed-chain2077-add-layout-native-evidence'),
        ('typed-chain2075-metadata-v2-reference-compact','typed-chain2077-add-layout-reference-compact'),
        ('typed-chain2075-metadata-v2-native-','typed-chain2077-add-layout-native-'),
        ('final2075-metadata-v2','final2077-add-layout'),
        ('tools/current_runtime/typed_view_chain218_v1/gradient_state2075_v2/aggregate.hepta',SOURCE_PATH),
        (old_source['sha256'],SOURCE['sha256']),(str(old_source['bytes']),str(SOURCE['bytes'])),
        ('Final2075 metadata V2 original30 official reference and44 native children','Add-layout2077 original30 official reference and44 native children'),
        ('complete2075 V2 source','complete2077 Add-layout source'),
        ('Execute final2075 V2 with unchanged finite30 and14 native controls','Execute2077 Add-layout with unchanged finite30 and14 native controls'),
        ('Final2075 V2 finite evidence','Add-layout2077 finite evidence'),
        ('final2075 V2/38 units','Add-layout2077/38 units')]
    for before,after in substitutions:m.replace(before,after)
    paths=sorted(set(lock['files'])|{CI+'/source-lock.json',WORKFLOW})
    old_paths=m.text[m.text.index('    paths:\n'):m.text.index('\npermissions:')]
    new_paths='    paths:\n'+''.join('      - '+p+'\n' for p in paths)
    m.replace(old_paths,new_paths,1)
    bootstrap=re.search(r'^          fixed = .*$',m.text,re.M).group(0)
    new_bootstrap='          fixed = '+repr({name:pin(files[name]) for name in (CI+'/ci.py',CI+'/source-lock.json')})
    m.replace(bootstrap,new_bootstrap,1)
    begin=m.text.index('            --include workspace/',m.text.index('      - name: Preserve complete'))
    end=m.text.index('\n      - name: Upload complete raw evidence',begin)
    old_includes=m.text[begin:end]
    new_includes=(' '+chr(92)+'\n').join('            --include workspace/'+p for p in paths)
    m.replace(old_includes,new_includes,1);files[m.path]=m.text;modules.append(m.record())
    need(OLD_PACKAGE not in m.text and OLD_CI not in m.text and OLD_COLD not in m.text,'no old executable gate paths')
    need('strict_private_reference_v1/prepare.py' in m.text and '--require-hashes' in m.text,'original private official installation')
    need(len(paths)==71 and len(lock['files'])==69,'complete new source closure')
    return paths

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--inputs',type=Path,required=True);ap.add_argument('--output',type=Path,required=True);args=ap.parse_args()
    need(not args.output.exists(),'fresh independently generated package')
    inp=json.loads(args.inputs.read_bytes());old=inp['parent_package'];formal=inp['formal_package'];scope=inp['scope_actual_master']
    need({k:scope['candidate'][k]for k in SOURCE}==SOURCE
         and {k:scope['actual_native'][k]for k in ('bytes','sha256')}=={k:ELF[k]for k in ('bytes','sha256')}
         and scope['cold']['original_compiler_linker_exit_code']==0
         and scope['cold']['original_outer_exit_code']==1
         and scope['cold']['readonly_successor_exit_code']==0
         and scope['cold']['complete_artifacts']==120
         and scope['qualification_limits']['formal_ci_admission']is False,
         'actual source and complete own cold identity; original failure and qualification limits retained')
    archive=json.loads(inp['scope_cold_review']['original_process_and_body_texts']['archive-manifest.json']['text'])
    need({k:archive['members']['own-cold/native/heptatorch'][k]for k in ELF}==ELF,
         'third ELF identity from the full actual archive-member record')
    files,modules,old_source=derive_gate(inp)
    replay_audit,reference_audit=complete_gate(inp,files,modules)
    lock=derive_ci(inp,files,modules,old_source);paths=derive_workflow(inp,files,modules,old_source,lock)
    relations={}
    for rec in modules:
        if rec['path'].endswith('.py'):
            before=function_bodies(rec['before']['text']);after=function_bodies(rec['after']['text'])
            need(set(before)==set(after),('no added or removed original Python functions',rec['path']))
            relations[rec['path']]=dict(unchanged=[n for n in before if before[n]==after[n]],changed=[n for n in before if before[n]!=after[n]],before={n:pin(t) for n,t in before.items()},after={n:pin(t) for n,t in after.items()})
    need(function_bodies(old[OLD_PACKAGE+'/native/qualify.py'])['execute_case']==function_bodies(files[PACKAGE+'/native/qualify.py'])['execute_case'],'entire original native executor unchanged')
    need(old[OLD_PACKAGE+'/native/reference_records.py']==files[PACKAGE+'/native/reference_records.py'],'whole original reference custody reader')
    for name in ('native/native_core.py','native/native_controls.py','reference/fixed-inputs.json','reference/reference-observer.py','reference/collect.py','reference/reference.py','reference/reference_support.py'):
        need(old[OLD_PACKAGE+'/'+name]==files[PACKAGE+'/'+name],('whole numerical/Owner/original30 source unchanged',name))
    for p,t in files.items():
        if p.endswith('.py'):ast.parse(t,filename=p);compile(t,p,'exec',dont_inherit=True,optimize=0)
    pub={p:pin(t) for p,t in files.items()}
    review=dict(schema='heptatorch.addlayout2077-original30-native44-integration.v1',source=SOURCE,expected_observed_ELF=ELF,observed_ELF_actual_master=SCOPE_MASTER,
        formal_package_master=inp['formal_master'],source_publication=inp['source_publication'],exact_parent_execution_publication=inp['parent_execution_publication'],
        parent_complete26=old,formal_complete12=formal,scope_complete_actual_master=scope,scope_complete_cold_review=inp['scope_cold_review'],
        publication_files={p:dict(identity=pin(t),text=t) for p,t in files.items()},whole_module_derivations=modules,whole_function_relations=relations,
        replay_read_all_scope_stores=replay_audit,reference_read_all_scope_stores=reference_audit,complete_source_lock=lock,
        expected_complete_pair_record_derivation=dict(repository_inputs=33,formal_SOURCE_outputs=48,each_cold_partition_inputs=41,each_cold_generated=7,each_cold_report=1,each_cold_stage_files=6,each_native_artifacts=120,total=431),
        original30_recipes_unchanged=True,original44_plan_unchanged=True,complete17_fields_retained=True,
        original2075_failures_preserved=True,scope_local_diagnostics_not_transferred=True,
        actual_ci=None,actual_native=None,actual_pure=None,actual_Torch=None,no_reference_or_product_executed_during_generation=True)
    args.output.mkdir(mode=0o700)
    for p,t in files.items():
        target=args.output/'files'/p;target.parent.mkdir(parents=True,exist_ok=True);target.write_text(t)
    (args.output/'review.json').write_text(jt(review));(args.output/'publication-manifest.json').write_text(jt(pub))
    (args.output/'plain-tree.json').write_text(jt([dict(path=p,mode='100644',type='blob',sha=v['git_blob_sha1']) for p,v in sorted(pub.items())]))
    result=dict(status='PASS_STATIC_SOURCE_GENERATION_ONLY',publication_files=len(files),source_lock_inputs=len(lock['files']),workflow_paths=len(paths),
        unchanged_gate_files=[p for p,t in old.items() if files[p.replace(OLD_PACKAGE,PACKAGE,1)]==t],changed_modules=len(modules),functions=relations,
        replay_recipe_row_assignments=1,source=SOURCE,expected_actual_ELF=ELF,native_executed=False,Torch_executed=False)
    (args.output/'generation-result.json').write_text(jt(result));print(jt({k:v for k,v in result.items() if k!='functions'}))

if __name__=='__main__':main()
