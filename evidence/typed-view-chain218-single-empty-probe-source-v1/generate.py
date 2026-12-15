#!/usr/bin/env python3
"""Source-only direct-empty six-case successor; all outcomes remain observations."""
from pathlib import Path
import ast,copy,difflib,hashlib,importlib.util,json,re,sys
ROOT=Path(__file__).resolve().parent
PARENT=ROOT/'probe42-v3/files'
OUT=Path('/tmp/heptatorch_scope_v308/single-empty6-reference-v1')
OLD='tools/ci/typed_view_chain218_leaf_fanin_probe_v1'
NEW='tools/ci/typed_view_chain218_single_empty_probe_v1'
WF0='.github/workflows/typed-view-chain218-leaf-fanin-probe.yml'
WF1='.github/workflows/typed-view-chain218-single-empty-probe.yml'
def pin(t):
 b=t.encode()if isinstance(t,str)else t
 return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha1=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
def js(v):return json.dumps(v,sort_keys=True,indent=2,ensure_ascii=False,allow_nan=False)+'\n'
def functions(t):return {n.name:ast.get_source_segment(t,n)for n in ast.parse(t).body if isinstance(n,ast.FunctionDef)}
parents={str(p.relative_to(PARENT)):p.read_text()for p in PARENT.rglob('*')if p.is_file()}
assert len(parents)==9
oldplan=json.loads(parents[OLD+'/reference/fixed-inputs.json'])
assert pin(parents[OLD+'/reference/fixed-inputs.json'])['git_blob_sha1']=='f40ccf139c8b20fe30288f931f2b25c1bfed60f6'
cases=[];origins=[]
for dtype in (5,6):
 for layout in ('canonical','zero-singleton','positive-singleton'):
  matches=[r for r in oldplan['cases']if r['dtype']==dtype and r['name']=='empty-direct-direct'and r['independent_probe']['layout']==layout]
  assert len(matches)==1
  before=matches[0];after=copy.deepcopy(before)
  after.update(case_id=f'typed-chain218-single-empty-{dtype}-{layout}',name='single-direct-empty',graph=[copy.deepcopy(before['graph'][0])],root=before['graph'][0]['name'],independent_probe=dict(layout=layout,empty=True,branch_depth=1,parent='base',metadata_outcome=None))
  assert after['base']==before['base']and after['seed']==before['seed']and after['release_order']==before['release_order']
  assert after['graph'][0]['parent']=='base'and 0 in after['graph'][0]['geometry']['shape']
  cases.append(after);origins.append(dict(before=before,after=after))
plan=dict(schema='heptatorch.typed-chain218.single-empty-probe.fixed-inputs.v1',dtype_ids=[5,6],wire=218,
 planned_supported_cases=6,planned_domain_observations=0,cases=cases,actual_reference=None,actual_native=None,
 original42_plan=pin(parents[OLD+'/reference/fixed-inputs.json']),
 scope='Six independent standalone direct-empty-view observations across two dtypes and three leaf singleton layouts. No expected Version, stride, numeric output, or native outcome. Original30 and original42 remain unchanged.')
files={NEW+'/reference/fixed-inputs.json':js(plan)}
planpin=pin(files[NEW+'/reference/fixed-inputs.json']);oldplanpin=pin(parents[OLD+'/reference/fixed-inputs.json'])
def common(t):
 return re.sub(r'\b42\b','6',t).replace('forty-two','six').replace('leaf-fanin-probe','single-empty-probe').replace('COMPLETE42','COMPLETE6').replace('fixed42-leaf-fanin218','fixed6-single-empty218')
def replaced(t,old,new):
 assert old in t,old
 return t.replace(old,new)
observer=common(parents[OLD+'/reference/reference-observer.py'])
observer=replaced(observer,oldplanpin['sha256'],planpin['sha256'])
observer=replaced(observer,'PLAN_BYTES=103632','PLAN_BYTES='+str(planpin['bytes']))
files[NEW+'/reference/reference-observer.py']=observer
for name in ('reference.py','collect.py'):
 text=common(parents[OLD+'/reference/'+name])
 text=replaced(text,pin(parents[OLD+'/reference/reference-observer.py'])['sha256'],pin(observer)['sha256'])
 text=replaced(text,oldplanpin['sha256'],planpin['sha256'])
 files[NEW+'/reference/'+name]=text
for name in ('reference/reference_support.py','native/reader_support.py'):
 files[NEW+'/'+name]=parents[OLD+'/'+name]
reader=common(parents[OLD+'/native/reference_records.py'])
start=reader.index('SOURCES = {');end=reader.index('\nCOORDINATORS =',start)
sources={Path(name).name:[pin(text)['bytes'],pin(text)['sha256']]for name,text in files.items()if '/reference/'in name}
reader=reader[:start]+'SOURCES = '+json.dumps(sources,indent=4)+reader[end:]
files[NEW+'/native/reference_records.py']=reader
files[NEW+'/native/summarize_reference.py']=common(parents[OLD+'/native/summarize_reference.py'])

workflow=parents[WF0].replace(OLD,NEW).replace('typed-view-chain218-leaf-fanin-probe','typed-view-chain218-single-empty-probe')
workflow=workflow.replace('independent42 leaf-fan-in official probes','independent6 single-empty official probes')
workflow=workflow.replace('reference-only-leaf-fanin42','reference-only-single-empty6')
workflow=workflow.replace('Capture 42 independent leaf-fan-in inputs','Capture six standalone direct-empty-view inputs')
workflow=workflow.replace('Collect 42 independent empty/depth/order/layout probes','Collect six standalone direct-empty-view probes')
expected={name:[pin(text)['bytes'],pin(text)['sha256']]for name,text in files.items()}
workflow,n=re.subn(r'(?m)^          expected = .+$','          expected = '+json.dumps(expected,separators=(',',':')),workflow)
assert n==1
old_scope='Scope: 42 independent finite Half/BF16 empty-leaf/unequal-depth/operand-order/singleton-layout observations under complete before/after12567-member private official Torch custody. Actual Versions, full17 fields, strides and errors remain unmodified. Leaf versus nonleaf convergence, identical operands and ancestor containment are observed directly. No HIA build, candidate/native execution, native comparison or general-autograd compatibility claim is made.'
new_scope='Scope: six standalone direct-empty-view observations, Half/BF16 times canonical, zero-singleton and positive-singleton leaf layouts, under complete before/after12567-member private official Torch custody. Actual first/repeated/recreated Versions, full17 fields, strides and errors remain unmodified, with no prescribed outcomes. Original30 and original42 remain unchanged. No HIA build, candidate/native execution, native comparison or general-autograd compatibility claim is made.'
workflow=replaced(workflow,old_scope,new_scope)

# Keep the original complete archive and its original final-ID condition. Add a
# second archive of the very same original reference records for bounded retrieval.
external=['tools/strict_private_reference_v1/capture.py','tools/strict_private_reference_v1/prepare.py',
 'tools/strict_private_reference_v1/private-site-packages.pth','tools/archive_evidence.py',
 'tests/check_stage_capture.py','tests/current_runtime_process.py','tests/pinned_reference_custody.py',
 'tests/rankn_float_copysign_v1/reference_environment.py','compatibility/pytorch-reference-requirements.txt',
 'compatibility/pytorch-oracle-lock.json','compatibility/pytorch-official-wheel-members.json']
run='typed-view-chain218-single-empty-probe-ci'
includes=['runner-temp/'+run+'/'+name for name in ('chain-reference','reference-summary','private-copy-manifest.json',
 'private-preparation.json','support-install.json','torch-install.json')]
includes+=['runner-temp/combined-ci/stage-processes']
includes+=['workspace/'+name for name in [WF1,*sorted(files),*external]]
compact='''      - name: Preserve a compact copy of all original reference records
        if: always()
        shell: bash
        run: |
          set -euo pipefail
          python3.12 -I -S -B tools/archive_evidence.py \\
            --output "$RUNNER_TEMP/typed-view-chain218-single-empty-probe-compact" \\
            --root "runner-temp=$RUNNER_TEMP" --root "workspace=$GITHUB_WORKSPACE" \\
'''
compact+=' \\\n'.join('            --include '+name for name in includes)+'\n'
compact+='''      - name: Upload compact complete reference records
        id: compact
        if: always()
        continue-on-error: true
        uses: actions/upload-artifact@ea165f8d65b6e75b540449e92b4886f43607fa02
        with:
          name: typed-view-chain218-single-empty-probe-records-${{ github.run_id }}-${{ github.run_attempt }}
          path: |
            ${{ runner.temp }}/typed-view-chain218-single-empty-probe-compact/native-evidence.tar
            ${{ runner.temp }}/typed-view-chain218-single-empty-probe-compact/manifest.json
            ${{ runner.temp }}/typed-view-chain218-single-empty-probe-compact/SHA256SUMS
          if-no-files-found: error
          compression-level: 6
          retention-days: 14
      - name: Retry a failed compact-record upload once
        id: compact-retry
        if: ${{ always() && steps.compact.outcome == 'failure' }}
        continue-on-error: true
        uses: actions/upload-artifact@ea165f8d65b6e75b540449e92b4886f43607fa02
        with:
          name: typed-view-chain218-single-empty-probe-records-${{ github.run_id }}-${{ github.run_attempt }}-retry
          path: |
            ${{ runner.temp }}/typed-view-chain218-single-empty-probe-compact/native-evidence.tar
            ${{ runner.temp }}/typed-view-chain218-single-empty-probe-compact/manifest.json
            ${{ runner.temp }}/typed-view-chain218-single-empty-probe-compact/SHA256SUMS
          if-no-files-found: error
          compression-level: 6
          retention-days: 14
      - name: Require a finalized compact-record artifact ID and digest
        if: always()
        shell: bash
        env:
          PRIMARY_OUTCOME: ${{ steps.compact.outcome }}
          PRIMARY_ARTIFACT_ID: ${{ steps.compact.outputs.artifact-id }}
          PRIMARY_ARTIFACT_DIGEST: ${{ steps.compact.outputs.artifact-digest }}
          RETRY_OUTCOME: ${{ steps.compact-retry.outcome }}
          RETRY_ARTIFACT_ID: ${{ steps.compact-retry.outputs.artifact-id }}
          RETRY_ARTIFACT_DIGEST: ${{ steps.compact-retry.outputs.artifact-digest }}
        run: |
          set -euo pipefail
          if [[ "$PRIMARY_OUTCOME" == success && "$PRIMARY_ARTIFACT_ID" =~ ^[1-9][0-9]*$ && "$PRIMARY_ARTIFACT_DIGEST" =~ ^[0-9a-f]{64}$ ]]; then
            artifact_id="$PRIMARY_ARTIFACT_ID"
            artifact_digest="$PRIMARY_ARTIFACT_DIGEST"
          elif [[ "$RETRY_OUTCOME" == success && "$RETRY_ARTIFACT_ID" =~ ^[1-9][0-9]*$ && "$RETRY_ARTIFACT_DIGEST" =~ ^[0-9a-f]{64}$ ]]; then
            artifact_id="$RETRY_ARTIFACT_ID"
            artifact_digest="$RETRY_ARTIFACT_DIGEST"
          else
            printf 'Compact original reference records have no finalized artifact ID and digest.\\n' >&2
            exit 1
          fi
          printf 'Complete original compact reference records: artifact %s, SHA-256 %s.\\n' \\
            "$artifact_id" "$artifact_digest" >> "$GITHUB_STEP_SUMMARY"
'''
marker='      - name: Upload complete raw evidence\n'
assert workflow.count(marker)==1
workflow=workflow.replace(marker,compact+marker,1)
files[WF1]=workflow

assert len(files)==9
for name,text in files.items():
 if name.endswith('.py'):ast.parse(text,filename=name)
 elif name.endswith('.json'):json.loads(text)
semantic_names=('need','snapshot','make_tensor','images','relations','group','observe_one')
old_functions=functions(parents[OLD+'/reference/reference-observer.py']);new_functions=functions(observer)
assert all(old_functions[name]==new_functions[name]for name in semantic_names)
reader_names=('record','ordinary_absolute','process','checkpoint_labels','validate_snapshot')
assert all(functions(parents[OLD+'/native/reference_records.py'])[name]==functions(reader)[name]for name in reader_names)
def nested(text):return {n.name:ast.get_source_segment(text,n)for n in ast.walk(ast.parse(text))if isinstance(n,ast.FunctionDef)and n.name in ('run','verify')}
assert nested(parents[OLD+'/reference/collect.py'])==nested(files[NEW+'/reference/collect.py'])
assert files[NEW+'/reference/reference_support.py']==parents[OLD+'/reference/reference_support.py']
assert files[NEW+'/native/reader_support.py']==parents[OLD+'/native/reader_support.py']
for row in cases:
 assert row['dtype']in (5,6)and row['domain']=='candidate-supported-finite'
 assert len(row['graph'])==1 and row['graph'][0]['parent']=='base'and row['graph'][0]['name']==row['root']
 assert row['seed']['storage_hex']==''and row['graph'][0]['geometry']['shape']==row['seed']['shape']
 assert row['base']['shape']==[2,1,2,1,2]and row['graph'][0]['geometry']['storage_offset']==1
 assert row['independent_probe']['metadata_outcome']is None
 assert not any(key.startswith('expected')for key in row)
assert len(cases)==len({row['case_id']for row in cases})==6

derivations={}
for name,after in files.items():
 oldname=WF0 if name==WF1 else name.replace(NEW,OLD)
 before=parents[oldname];aa=before.splitlines(keepends=True);bb=after.splitlines(keepends=True)
 ao=[0];bo=[0]
 for line in aa:ao.append(ao[-1]+len(line))
 for line in bb:bo.append(bo[-1]+len(line))
 changes=[]
 for tag,i,j,x,y in difflib.SequenceMatcher(a=aa,b=bb,autojunk=False).get_opcodes():
  if tag!='equal':changes.append(dict(before_offset=ao[i],after_offset=bo[x],before=before[ao[i]:ao[j]],after=after[bo[x]:bo[y]]))
 forward=before
 for e in reversed(changes):
  assert forward[e['before_offset']:e['before_offset']+len(e['before'])]==e['before']
  forward=forward[:e['before_offset']]+e['after']+forward[e['before_offset']+len(e['before']):]
 inverse=after
 for e in reversed(changes):
  assert inverse[e['after_offset']:e['after_offset']+len(e['after'])]==e['after']
  inverse=inverse[:e['after_offset']]+e['before']+inverse[e['after_offset']+len(e['after']):]
 assert forward==after and inverse==before
 derivations[name]=dict(parent=oldname,before=pin(before),after=pin(after),edits=changes,whole_forward_and_inverse=True)

assert not OUT.exists();(OUT/'files').mkdir(parents=True)
for name,text in files.items():
 path=OUT/'files'/name;path.parent.mkdir(parents=True,exist_ok=True);path.write_text(text)
for name,text in parents.items():assert (PARENT/name).read_text()==text
observer_path=OUT/'files'/NEW/'reference/reference-observer.py'
spec=importlib.util.spec_from_file_location('pure_single_empty_population',observer_path);module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
assert module.recipes()==cases and 'torch'not in sys.modules
sys.path.insert(0,str(OUT/'files'/NEW/'native'))
spec=importlib.util.spec_from_file_location('pure_single_empty_labels',OUT/'files'/NEW/'native/reference_records.py');rmod=importlib.util.module_from_spec(spec);spec.loader.exec_module(rmod)
assert all(len(rmod.checkpoint_labels(case))==14 for case in cases)and 'torch'not in sys.modules
assert len(re.findall(r'^      - name:',workflow,re.M))==14
assert all(value in workflow for value in ('12567','timeout-minutes: 180','cancel-in-progress: false','--require-hashes'))
assert all(name in workflow for name in expected)
assert 'pattern'not in plan and plan['actual_reference']is None
result=dict(status='PASS_LOCAL_AST_PURE_POPULATION_AND_WHOLE_DERIVATIONS',execution_files=9,Python_AST_files=7,
 cases=6,dtypes=2,layouts=3,graph_view_edges_per_case=1,whole_inverse_files=9,observer_semantic_functions_unchanged=list(semantic_names),
 reader_helpers_unchanged=list(reader_names),collector_run_verify_unchanged=True,full17_fields_preserved=True,
 original900s_supervisors=4,original12567_before_after=True,workflow_steps=14,original10_workflow_steps_preserved=True,
 additional_compact_record_archive_steps=4,Torch_imported=False,native_executed=False,actual_reference=None,actual_native=None)
review=dict(schema='heptatorch.typed-chain218.single-empty6-source-review.v1',files=files,original_files=parents,
 manifest={name:dict(**pin(text),mode='100644',actual_created=False,full_fetch=False)for name,text in files.items()},
 derivations=derivations,recipe_origins=origins,static_result=result,compact_include_paths=includes,
 parent42_master='7d4869cef56ab8971ea1802622614d994a3f1324',parent42_actual_master='fb337734cdb2cac327b1782b2e97f3913c34c13d',
 original30_unchanged=True,original42_unchanged=True,unknowns=['actual Torch outcomes','actual Versions/strides/full17','actual artifact IDs and digests'],
 scope='SOURCE_ONLY. Every original observation function and all runtime custody predicates remain byte-identical. Full and compact artifacts preserve separate complete original evidence; neither upload substitutes for runtime qualification.')
(OUT/'review.json').write_text(js(review));(OUT/'static-result.json').write_text(js(result))
print(json.dumps(dict(result=result,files={name:pin(text)for name,text in files.items()},review=pin(js(review))),sort_keys=True))
