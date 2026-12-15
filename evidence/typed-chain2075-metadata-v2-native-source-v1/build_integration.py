#!/usr/bin/env python3
"""Derive final2075 gates without executing a tensor, compiler, or reference."""
import argparse, ast, hashlib, json, re
from pathlib import Path
OLD_PACKAGE='tools/ci/typed_view_chain218_v1'
PACKAGE='tools/ci/typed_view_chain218_2075_v2'
OLD_CI='tools/ci/typed_chain2073_native_ci_v1'
CI='tools/ci/typed_chain2075_metadata_v2_native_ci_v1'
OLD_COLD='tools/ci/typed_chain2073_cold_v1'
COLD='tools/ci/typed_chain2075_metadata_v2_cold_v1'
OLD_WORKFLOW='.github/workflows/typed-chain2073-native-baseline.yml'
WORKFLOW='.github/workflows/typed-chain2075-metadata-v2-native.yml'
OLD_COLD_WORKFLOW='.github/workflows/typed-chain2073-source-cold.yml'
COLD_WORKFLOW='.github/workflows/typed-chain2075-metadata-v2-source-cold.yml'
OLD_ROOT='typed-chain2073-native-baseline-ci'
ROOT='typed-chain2075-metadata-v2-native-ci'
SOURCE={'bytes':6515895,'sha256':'fc6fbb572ec66b837271e9db32a145eb4b8a0d01a8c3f3f5003257eec2b1b3ba','git_blob_sha1':'38e71f732a4c3d2dec89be9698aa303ec637f850'}
ELF={'bytes':7983104,'sha256':'173abeed1b0c2c97000d6f321f35ce1082eccf298861fd9f0e7bc1c6b1e2e803','git_blob_sha1':'e1234e2c378bf6174cee1162407a63495dd64a01'}
SCOPE_MASTER={'bytes':19416,'sha256':'62ca552d744a07ee6181af80e523baf3b0931b77a9d2af700d607f56cf95f014','git_blob_sha1':'1dfb09d0c1463c6a37f50d278030dd20e07fcaea'}
SOURCE_PATH='tools/current_runtime/typed_view_chain218_v1/gradient_state2075_v2/aggregate.hepta'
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
    m=edit('native/admit.py');m.replace('actual2073','actual2075 V2',1)
    for k in ('bytes','sha256','git_blob_sha1'):m.replace(str(old_source[k]),str(SOURCE[k]),1)
    m.replace('FUNCTIONS=2073','FUNCTIONS=2075',1);m.replace('actual new2073 binding','actual new2075 V2 binding',1)
    m.replace("'typed_chain2073_v1'","'typed_chain2075_metadata_v2'",1);finish(m)
    m=edit('native/artifacts38.py');m.replace(m.text,formal[COLD+'/artifacts38.py'],1);finish(m)
    m=edit('native/qualify.py');m.replace('frozen2073','frozen2075 V2',1);m.replace('functions=2073','functions=2075',1);finish(m)
    m=edit('native/replay.py');m.replace("complete['functions']==2073","complete['functions']==2075",1)
    m.replace('whole original2073 qualification report','whole own2075 V2 qualification report',1)
    start=m.text.index('        for digest, row in objects.items():\n');end=m.text.index("        need(len(observation['owners'])",start)
    before=m.text[start:end];need(before.count('row')==7,'exact inner Owner block')
    m.replace(before,re.sub(r'\brow\b','owner_row',before),1);finish(m)
    m=edit('native/native_core.py')
    before="""            for key,value in expected['relations'].items():
                a,b=key.split('--');newkey='--'.join(sorted((a,b)))
                expected_pairs[newkey]=value if a<b else dict(value,left_version=value['right_version'],right_version=value['left_version'])
"""
    after="""            for key,value in expected['relations'].items():
                a,b=key.split('--');newkey=key if key in relations else b+'--'+a
                expected_pairs[newkey]=value if newkey==key else dict(value,left_version=value['right_version'],right_version=value['left_version'])
"""
    m.replace(before,after,1);finish(m)
    m=edit('execution-binding-template.json');t=json.loads(m.text);t['source']=SOURCE;t['functions']=2075
    t['note']='Unbound final2075 metadata V2 example. All12 actual slots stay null in source. A separate binding is generated only from this CI complete SOURCE, two cold builds, whole ELF and original reference custody. The observed local173abeed identity is an expected image only, not inherited numerical qualification.'
    m.replace(m.text,json.dumps(t,indent=2,allow_nan=False)+'\n',1);finish(m)
    return files,modules,old_source

GATE_README='''# Final2075 metadata V2: original30 reference and44 native children

This is an independent derivation of the complete original26-file wire218 gate.
The original30 recipes and order,26 supported lifetimes,4 independent domain
observations and14 native control children are unchanged. Every supported
checkpoint still compares all17 fields. All Owner, rollback, release, argument,
status and process predicates remain mandatory. The4 independent domain
observations are not interpreted as Torch rejection outcomes.

The candidate is the whole6,515,895-byte final2075 V2 aggregate fc6fbb572ec66b837271e9db32a145eb4b8a0d01a8c3f3f5003257eec2b1b3ba.
Admission requires its own formal parser/partition SOURCE,38 fresh objects plus
one link, all120 complete artifacts and current reports. All12 source-side
binding slots remain null. No final binding is included in its own source hash.

Two reader repairs have exact whole-module inverses. First, the inner Owner
index uses owner_row, preserving the outer recipe row passed to the case
executor. All compressed/raw Owner assertions stay unchanged. Second, reference
pair keys use the actual native left/right role order: a reversed key swaps
left_version/right_version only, retaining same_tensor/same_storage. The whole
four-value relation dictionaries must still be equal; raw records do not change.

The full original reference collector and custody reader remain byte-identical.
They require all23 original reference files, four supervised receipts, complete
17-field observations and the complete private installation on the same runner.
A12-field log summary cannot satisfy this admission.

Scope's separately captured local V2 image173abeed and44/42 diagnostic records
are provenance only. The later full17-field read found119 real forward sum
layout differences (99 strides and20 contiguous) across10 of the original26
supported cases. This gate preserves those strict comparisons and records any
failure. It does not normalize layout or claim full numerical success. The
single direct empty leaf boundary remains outside these30 recipes.

No actual new CI/native/pure result exists when generating this source package.
Original2073 failures and all prior drafts remain preserved.
'''
CI_README='''# Independent final2075 V2 official30/native44 CI

The workflow executes new formal SOURCE and two independent38-object builds,
compares all120 complete artifacts, then binds the actual outputs. It uses the
original fixed compiler/linker, supervisors and resource limits. No historical
numeric qualification is transferred.

Expected ELF7983104/173abeed1b0c2c97000d6f321f35ce1082eccf298861fd9f0e7bc1c6b1e2e803
was really captured in local V2 actual master1dfb09d0c1463c6a37f50d278030dd20e07fcaea.
Fresh CI builds must reproduce the complete bytes/SHA/Git identity. The original
pair.native still has exactly bytes and sha256; a separate full ELF read binds
all three identity fields. The formal cold helper itself discovers its output.

The source lock excludes its own digest; the workflow is independently read
before and after and contains exact ci.py/source-lock bootstrap identities.
All12 external binding slots are populated only from this runner's full reports.
No future output enters its own source hash.

The original official installation, private custody collector,30 recipes and
26+4+14 native child plan are unchanged. Complete17-field and Owner equality is
mandatory. Only the documented pair-direction projection and Owner loop variable
repair change the readers. Known119 forward sum layout mismatches remain actual
failures; a cold or partial12-field success is not full numerical qualification.

The required full archive is unchanged in scope. An additional compact artifact
retains all23 reference files, four supervised processes, copied environment
inventory, source bindings and exact metadata-only node symlink records. Only
the large wheel and installed bodies are omitted from the extra artifact.
The full artifact still retains them. Missing evidence and native failures fail.

This package is generated without CI/native/Torch/pure execution. Original2073
jobs are neither modified nor repeated by this draft.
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
    m.replace('2073','2075');m.replace('426','430');files[m.path]=m.text;modules.append(m.record())
    files[CI+'/README.md']=CI_README
    lockfiles={};formal=inp['formal_package']
    for name,(size,digest) in inp['formal_expected'].items():
        if name in formal:identity=pin(formal[name])
        elif name in parent_lock['files']:identity=parent_lock['files'][name]
        elif name==SOURCE_PATH:identity=SOURCE
        else:raise AssertionError(('unknown complete source identity',name))
        need((identity['bytes'],identity['sha256'])==(size,digest),('formal source endpoint',name))
        lockfiles[name]=identity
    need(len(lockfiles)==32,'formal original complete32 dependencies')
    lockfiles[COLD_WORKFLOW]=pin(formal[COLD_WORKFLOW])
    for name,identity in parent_lock['files'].items():
        if name.startswith(('compatibility/','tools/strict_private_reference_v1/')) or name in ('tests/pinned_reference_custody.py','tests/rankn_float_copysign_v1/reference_environment.py'):
            need(name not in lockfiles or lockfiles[name]==identity,'shared endpoint agreement');lockfiles[name]=identity
    lockfiles.update({p:pin(t) for p,t in files.items()})
    lock=dict(schema='heptatorch.typed-chain2075.native-ci-source-lock.v1',source=SOURCE,elf=ELF,files=dict(sorted(lockfiles.items())),lock_excluded_from_own_hash=True,workflow_bound_before_and_after=True)
    files[CI+'/source-lock.json']=jt(lock)
    m=Module(CI+'/source-lock.json',inp['parent_source_lock']);m.replace(m.text,files[m.path],1);modules.append(m.record())
    return lock

def derive_workflow(inp,files,modules,old_source,lock):
    m=Module(WORKFLOW,inp['parent_workflow'])
    substitutions=[(OLD_WORKFLOW,WORKFLOW),(OLD_COLD_WORKFLOW,COLD_WORKFLOW),(OLD_PACKAGE,PACKAGE),(OLD_CI,CI),(OLD_COLD,COLD),
        (OLD_ROOT,ROOT),('typed-chain2073-native-baseline-evidence','typed-chain2075-metadata-v2-native-evidence'),
        ('typed-chain2073-reference-compact','typed-chain2075-metadata-v2-reference-compact'),
        ('typed-chain2073-native-baseline-','typed-chain2075-metadata-v2-native-'),
        ('original2073-baseline','final2075-metadata-v2'),
        ('tools/current_runtime/typed_view_chain218_v1/aggregate.hepta',SOURCE_PATH),
        (old_source['sha256'],SOURCE['sha256']),(str(old_source['bytes']),str(SOURCE['bytes'])),
        ('Original2073 baseline30 official reference and44 native children','Final2075 metadata V2 original30 official reference and44 native children'),
        ('complete2073 source','complete2075 V2 source'),
        ('Execute unchanged2073 strict finite30 and14 native controls','Execute final2075 V2 with unchanged finite30 and14 native controls'),
        ('Original2073 finite baseline evidence','Final2075 V2 finite evidence'),
        ('original2073/38 units','final2075 V2/38 units')]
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
    return paths

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--inputs',type=Path,required=True);ap.add_argument('--output',type=Path,required=True);args=ap.parse_args()
    need(not args.output.exists(),'fresh independently generated package')
    inp=json.loads(args.inputs.read_bytes());old=inp['parent_package'];formal=inp['formal_package'];scope=inp['scope_actual_master']
    need(scope['qualification']['actual_new_source']==SOURCE and scope['qualification']['actual_new_ELF']==ELF
         and scope['qualification']['cold']['outer_exit_code']==0
         and scope['qualification']['full17_reference_equality'] is False,
         'actual source and actual cold ELF identities; no inherited full17 equality')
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
    for p,t in files.items():
        if p.endswith('.py'):ast.parse(t,filename=p);compile(t,p,'exec',dont_inherit=True,optimize=0)
    pub={p:pin(t) for p,t in files.items()}
    review=dict(schema='heptatorch.final2075-original30-native44-integration.v1',source=SOURCE,expected_observed_ELF=ELF,observed_ELF_actual_master=SCOPE_MASTER,
        formal_package_master=inp['formal_master'],source_publication=inp['source_publication'],exact_parent_execution_publication=inp['parent_execution_publication'],
        parent_complete26=old,formal_complete11=formal,scope_complete_actual_master=scope,
        publication_files={p:dict(identity=pin(t),text=t) for p,t in files.items()},whole_module_derivations=modules,whole_function_relations=relations,
        replay_read_all_scope_stores=replay_audit,reference_read_all_scope_stores=reference_audit,complete_source_lock=lock,
        expected_complete_pair_record_derivation=dict(repository_inputs=32,formal_SOURCE_outputs=48,each_cold_partition_inputs=41,each_cold_generated=7,each_cold_report=1,each_cold_stage_files=6,each_native_artifacts=120,total=430),
        original30_recipes_unchanged=True,original44_plan_unchanged=True,complete17_fields_retained=True,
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
