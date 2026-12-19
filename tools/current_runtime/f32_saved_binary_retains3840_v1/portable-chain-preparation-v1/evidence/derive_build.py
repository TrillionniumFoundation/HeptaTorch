from pathlib import Path
import ast,hashlib,json
R=Path('/run/heptatorch-contract-portable3840-v1')
before=Path('/run/heptatorch-root-float-cumprod3844-v1/portable-entry-v1/current-stage-v1/build.py').read_text()
after=before;edits=[]
def change(a,b):
 global after
 count=after.count(a);assert count==1,(a[:100],count)
 after=after.replace(a,b,1);edits.append(dict(before=a,after=b,count=1))
change('"""Build and physically admit the complete3844 successor of an admitted3840."""','"""Build and physically admit complete3840 from a fresh completely admitted3838."""')
change("SOURCE=dict(bytes=12608599,sha256='7fa7698f10af69faf394a76c063987657fd3c2c7a51b188694d8a393f1a563bb')","SOURCE=dict(bytes=12592828,sha256='215c7185138cf782728dc0a919b3ff32193a6bf105134c28cb40fe72998daca1')")
change("NATIVE=dict(bytes=13398016,sha256='918b1bdf51d933aac6b056b02892d7a57eaccfccdce7841f012ef6cf6e9cdf8f')","NATIVE=dict(bytes=13381632,sha256='8d7b99003ef84ed707a7e529b42e990a609d1ea36e3e3b25d786b0ad4e275aac')")
change("'new complete3844 output'","'new complete3840 output'")
change("config['schema']=='heptatorch.portable3844.current-stage-inputs.v1'","config['schema']=='heptatorch.portable3840.current-stage-inputs.v1'")
change("len(config['repository_inputs'])==116 and len({r['path']for r in config['repository_inputs']})==116,'all116 fixed repository sources'","len(config['repository_inputs'])==82 and len({r['path']for r in config['repository_inputs']})==82,'all82 fixed repository sources'")
change("'portable3844_stage_original_supervisor'","'portable3840_stage_original_supervisor'")
start=after.index('  common=');stop=after.index('  jraw=',start)
new="""  binding_path=parent/'native/portable-admission-inputs.json';parent_binding=json.loads(read(binding_path));roots=parent_binding['roots']
  need(Path(roots['source_root'])==parent/'source'and Path(roots['build_root'])==parent/'native/build'and Path(roots['basis'])==basis and Path(roots['canonical'])==canonical and parent_basis==basis,'actual complete parent path binding')
  common=['--template',template,'--parent-admission-report',parent_j,'--parent-binding',binding_path]
  runtime=out/'package';runtime_record=out/'runtime-preparation.json'
  phase('runtime-preparation',[prepare,'runtime',*common,'--output',runtime,'--record',runtime_record])
  runtime_preparation=json.loads(read(runtime_record));need(runtime_preparation['source_files']==30 and runtime_preparation['all28_other_files_unchanged'],'whole30 source preparation')
  admission=out/'admission-package';admission_record=out/'admission-preparation.json';actual=out/'actual'
  phase('admission-preparation',[prepare,'admission',*common,'--runtime',runtime,'--actual',actual,'--output',admission,'--record',admission_record])
  need(json.loads(read(admission_record))['source_files']==78,'all78 current admission sources')
  argv=[runtime/'guard.py','--parent-source-root',parent/'source','--parent-build-root',parent/'native/build','--basis',basis,'--parent-source-package',roots['source_package'],'--parent-admission-package',parent_package,'--parent-admission-original',parent_j,'--parent-projection-package',roots['projection_package'],'--canonical-source',canonical,'--output',actual]
  phase('paired-native',argv,3600)
  producer_raw=read(actual/'report.json');producer=json.loads(producer_raw)
  need(producer['status']=='PASS_COMPLETE_PARENT_SOURCE_PROJECTION_AND_PAIRED_NATIVE_BUILD_ONLY'and producer['source']==SOURCE and producer['native']==NATIVE and producer['source_package_lock']==pin(read(runtime/'package-lock.json')),'actual full3840 paired producer')
  phase('physical-binding',[prepare,'binding',*common,'--runtime',runtime,'--actual',actual,'--admission-package',admission,'--parent-admission-package',parent_package,'--output',actual/'native/portable-admission-inputs.json','--record',out/'binding-preparation.json'])
  argv=[admission/'run_admission.py','--source-root',actual/'source','--build-root',actual/'native/build','--basis',basis,'--source-package',runtime/'source-package','--output',actual/'admission.json']
  phase('complete-physical-admission',argv)
"""
change(after[start:stop],new)
change("j['external_call_sites']==30931","j['external_call_sites']==31609")
change("  read(Path(producer['binary']),NATIVE,0o500)","  binary=out/'actual/native/build/native-first/heptatorch';read(binary,NATIVE,0o500)")
change("schema='heptatorch.portable3844.complete-current-stage.v1',status='PASS_COMPLETE_FRESH3844_SOURCE_NATIVE_AND_PHYSICAL_ADMISSION'","schema='heptatorch.portable3840.complete-current-stage.v1',status='PASS_COMPLETE_FRESH3840_SOURCE_NATIVE_AND_PHYSICAL_ADMISSION'")
change("source_files=31,admission_source_files=115,units=31,paired_products=66,compiler_linker_processes=64,external_call_sites=30931","source_files=30,admission_source_files=78,units=31,paired_products=66,compiler_linker_processes=64,external_call_sites=31609")
change("build_root=str(out/'actual/native'),source_package","build_root=str(out/'actual/native/build'),source_package")
change("binary=producer['binary']","binary=str(binary)")
change("status='FAIL_COMPLETE_PORTABLE3844_CURRENT_STAGE'","status='FAIL_COMPLETE_PORTABLE3840_CURRENT_STAGE'")
rev=after
for e in reversed(edits):
 assert rev.count(e['after'])==e['count'];rev=rev.replace(e['after'],e['before'],e['count'])
assert rev==before
ast.parse(after)
def fn(s,n):
 return next(x for x in ast.walk(ast.parse(s))if isinstance(x,ast.FunctionDef)and x.name==n)
assert ast.dump(fn(before,'phase'),include_attributes=False)==ast.dump(fn(after,'phase'),include_attributes=False)
def pin(s):
 b=s.encode()if isinstance(s,str)else s;return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
T=R/'current-stage-v1';T.mkdir()
for name,raw in [('build.py',after),('basis-current3844-build.py',before)]:
 p=T/name;p.write_text(raw);p.chmod(0o644)
record=dict(original=pin(before),derived=pin(after),changes=edits,whole_inverse_equal=True,whole_original_phase_AST_unchanged=True,original1200_and3600_unchanged=True)
(R/'current-stage-inverse.json').write_text(json.dumps(record,sort_keys=True,indent=2)+'\n')
print(json.dumps(dict(status='SOURCE_ONLY',changes=len(edits),build=pin(after)),sort_keys=True))

