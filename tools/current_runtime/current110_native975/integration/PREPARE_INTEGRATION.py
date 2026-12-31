from pathlib import Path
import ast,copy,hashlib,json
ROOT=Path(__file__).resolve().parent
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def enc(x):return (json.dumps(x,indent=2,ensure_ascii=False)+'\n').encode()
def edit(before,after,label):
 start=0
 while start<min(len(before),len(after)) and before[start]==after[start]:start+=1
 end=0
 while end<min(len(before)-start,len(after)-start) and before[-end-1]==after[-end-1]:end+=1
 old=before[start:len(before)-end if end else len(before)];new=after[start:len(after)-end if end else len(after)]
 assert before[:start]+new+before[start+len(old):]==after
 assert after[:start]+old+after[start+len(new):]==before
 return dict(label=label,offset=start,before=pin(before),after=pin(after),removed=old.decode(),inserted=new.decode())
def relation(before,after,edits,schema):
 value=before
 for e in edits:
  assert pin(value)==e['before'];at=e['offset'];old=e['removed'].encode();new=e['inserted'].encode();assert value[at:at+len(old)]==old
  value=value[:at]+new+value[at+len(old):];assert pin(value)==e['after']
 assert value==after
 for e in reversed(edits):
  at=e['offset'];old=e['removed'].encode();new=e['inserted'].encode();assert value[at:at+len(new)]==new
  value=value[:at]+old+value[at+len(new):];assert pin(value)==e['before']
 assert value==before
 return dict(schema=schema,before=dict(**pin(before),whole_utf8=before.decode()),after=dict(**pin(after),whole_utf8=after.decode()),edits=edits,complete_forward_reverse_equal=True,actual_CI_execution=False)

original=(ROOT/'inputs/current110-reference.before.yml').read_bytes();native_raw=(ROOT/'inputs/current110-native.before.yml').read_bytes()
workflow=json.loads(original);native=json.loads(native_raw);assert enc(workflow)==original
value=original;edits=[]
def changed(label):
 global value
 after=enc(workflow);assert after!=value;edits.append(edit(value,after,label));value=after
job=workflow['jobs']['reference-environment'];steps=job['steps'];native_steps=native['jobs']['cold-build']['steps']
workflow['name']='Independent current110 complete975 reference and native contract';job['timeout-minutes']=180
changed('allow180min job scheduling; every individual existing stage budget unchanged')
steps[0]['run'] += 'printf \'CURRENT110_CI_ROOT=%s/heptatorch-current110-%s-%s\\n\' "$RUNNER_TEMP" "$GITHUB_RUN_ID" "$GITHUB_RUN_ATTEMPT" >> "$GITHUB_ENV"\nprintf \'CURRENT110_NATIVE_EVIDENCE=%s/heptatorch-native975-evidence-%s-%s\\n\' "$RUNNER_TEMP" "$GITHUB_RUN_ID" "$GITHUB_RUN_ATTEMPT" >> "$GITHUB_ENV"\n'
changed('separate same-run native source/build and complete native artifact roots')
paths=workflow['on']['push']['paths']
for path in native['on']['push']['paths']+['tools/current_runtime/current110_native975/**']:
 if path not in paths:paths.append(path)
changed('preserve all original reference and native source change triggers')
checkout=next(s for s in steps if s.get('id')=='checkout');old_native_checkout=next(s for s in native_steps if s.get('uses','').startswith('actions/checkout@'))
sparse=checkout['with']['sparse-checkout'].splitlines()
for path in old_native_checkout['with']['sparse-checkout'].splitlines()+['/tools/current_runtime/current110_native975/']:
 if path not in sparse:sparse.append(path)
checkout['with']['sparse-checkout']='\n'.join(sparse)
changed('whole union of both exact sparse dependency inventories including ten Makefile includes')
syntax=next(s for s in steps if s['name']=='Parse all new Python controls and complete workflow shell commands');syntax['id']='syntax'
old='files = sorted(controls.rglob("*.py"))\n';new='files = sorted(controls.rglob("*.py"))\nfiles += sorted(Path("tools/current_runtime/current110_native975").rglob("*.py"))\n'
assert syntax['run'].count(old)==1;syntax['run']=syntax['run'].replace(old,new,1)
changed('whole AST checks include all native975 controls and every combined workflow Bash command')
regression={'name':'Verify original975 native source inverses and all91 local boundary checks','id':'native975-regression','if':"${{ !cancelled() && steps.checkout.outcome == 'success' && steps.syntax.outcome == 'success' }}",'timeout-minutes':2,'run':(ROOT/'NATIVE975_REGRESSION.sh').read_text()}
position=next(i for i,s in enumerate(steps) if s.get('id')=='references')+1;steps.insert(position,regression);position+=1
changed('original72 reference regression remains; add independent complete91 native binding regression')
clone=[]
selectors=[('restore','restore'),('Parse all complete Python sources and workflow commands','native-syntax'),('Verify the unchanged supervision blocks and all audit refusal controls','native-supervisor-preflight'),('Verify original machine64 computations and adapter refusal controls','native-machine-preflight'),('entry-tests','entry-tests'),('transplant-tests','transplant-tests'),('source','source'),('toolchain','toolchain'),('native','native'),('machine','machine')]
conditions={
 'restore':"${{ !cancelled() && steps.checkout.outcome == 'success' && steps.syntax.outcome == 'success' }}",
 'native-syntax':"${{ !cancelled() && steps.restore.outcome == 'success' }}",
 'native-supervisor-preflight':"${{ !cancelled() && steps.native-syntax.outcome == 'success' }}",
 'native-machine-preflight':"${{ !cancelled() && steps.native-syntax.outcome == 'success' }}",
 'entry-tests':"${{ !cancelled() && steps.native-syntax.outcome == 'success' }}",
 'transplant-tests':"${{ !cancelled() && steps.native-syntax.outcome == 'success' }}",
 'source':"${{ !cancelled() && steps.native-syntax.outcome == 'success' && steps.native-supervisor-preflight.outcome == 'success' && steps.native-machine-preflight.outcome == 'success' && steps.entry-tests.outcome == 'success' && steps.transplant-tests.outcome == 'success' }}",
 'toolchain':"${{ !cancelled() && steps.source.outcome == 'success' }}",
 'native':"${{ !cancelled() && steps.source.outcome == 'success' && steps.toolchain.outcome == 'success' }}",
 'machine':"${{ !cancelled() && steps.native.outcome == 'success' }}"}
retained=[]
for selector,identifier in selectors:
 found=[s for s in native_steps if s.get('id')==selector or s['name']==selector];assert len(found)==1
 before=found[0];after=copy.deepcopy(before);after['id']=identifier;after['if']=conditions[identifier]
 assert after['run']==before['run'];clone.append(after);retained.append(dict(id=identifier,source_step=before,executed_step=after,run_bytes=pin(before['run'].encode()),whole_command_unchanged=True))
steps[position:position]=clone;position+=len(clone)
changed('original restore/source/fourtools/65/64 CLIs and pure preflights run independently of reference failure')
steps.insert(position,{'name':'Run all original731 plus additional244 native comparisons against this live job references','id':'native975','if':"${{ !cancelled() && steps.references.outcome == 'success' && steps.machine.outcome == 'success' && steps.reference-regression.outcome == 'success' && steps.native975-regression.outcome == 'success' }}",'run':(ROOT/'RUN_NATIVE975.sh').read_text()})
changed('native975 dispatch requires genuine same-job reference and complete64 success plus both source regressions')
before_artifact=next(i for i,s in enumerate(steps) if s.get('uses','').startswith('actions/upload-artifact@'))
steps.insert(before_artifact,{'name':'Read every native source object image and975 output into separate lossless artifact','id':'native-readback','if':"${{ always() && steps.checkout.outcome == 'success' }}",'timeout-minutes':10,'run':(ROOT/'READ_NATIVE975.sh').read_text()})
changed('always preserve entire native root with SHA and physical versions outside the original256MiB reference collector')
steps.append({'name':'Preserve all complete native110 sources64objects image and975 sessions','if':'${{ always() }}','uses':'actions/upload-artifact@ea165f8d65b6e75b540449e92b4886f43607fa02','with':{'name':'current110-native975-complete-${{ github.run_id }}-${{ github.run_attempt }}','path':'${{ env.CURRENT110_NATIVE_EVIDENCE }}','if-no-files-found':'error','compression-level':6,'retention-days':14,'include-hidden-files':True}})
changed('second always artifact stores full native bytes; original reference artifact and bound remain unchanged')
(ROOT/'production/current110-reference.yml').write_bytes(value)
(ROOT/'COMPLETE_WORKFLOW_INVERSE.json').write_bytes(enc(relation(original,value,edits,'heptatorch.native975.workflow.complete-inverse.v1')))
(ROOT/'ORIGINAL_NATIVE_CORE_COMMANDS.json').write_bytes(enc(dict(original_native_workflow=pin(native_raw),steps=retained,SGD_API3043_executed=False,whole_individual_budgets_unchanged=True)))
read_before=(ROOT/'inputs/READ_REFERENCE_REPORTS.before.py').read_bytes()
old=b'                    "reference-regression-report.json", "references.stdout", "references.stderr")'
new=b'                    "reference-regression-report.json", "references.stdout", "references.stderr",\n                    "native975-regression.stdout", "native975-regression.stderr",\n                    "native975-regression-report.json", "native975.stdout", "native975.stderr")'
assert read_before.count(old)==1;read_after=read_before.replace(old,new,1)
compile(read_after,'READ_REFERENCE_REPORTS.py','exec')
(ROOT/'production/READ_REFERENCE_REPORTS.py').write_bytes(read_after)
(ROOT/'COMPLETE_REFERENCE_READBACK_INVERSE.json').write_bytes(enc(relation(read_before,read_after,[edit(read_before,read_after,'five bounded native975 regression/launcher streams only')],'heptatorch.native975.reference-readback.complete-inverse.v1')))
print(json.dumps(dict(workflow=pin(value),workflow_edits=len(edits),reference_reader=pin(read_after),original_native_commands=len(retained)),sort_keys=True))
