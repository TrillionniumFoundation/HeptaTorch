#!/usr/bin/env python3
"""Admit either finite3708 consumer through the complete unchanged original123 gate."""
import argparse,ast,contextlib,hashlib,importlib.util,io,json,stat,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
ORIGINAL_INDEX=dict(bytes=19054,sha256='8322e1f5b08a3c1526ca9e2bc827891346f4ee3ae0477113372835c4b030beb5')
F32_CASES=dict(bytes=50144,sha256='df2acae232d181da2bf6d40c51de05d15f662c472edfd8ec7fb3fb3910ec1e55')
F64_CASES=dict(bytes=50386,sha256='051cacbda7b3fed498be909665f8ca79a0f060b8e2836c9e4e5757fabbd1515c')
SOURCE=dict(bytes=11914640,sha256='756947746ecafa7a5f07683e954d894c5a85fb4e498487f4e26807ae316f33bc')
NATIVE=dict(bytes=13488128,sha256='e1a433e507cf5aad12b93505752e75ce879515341028767e5d5619b447b4378d')
EXPECTED_POPULATIONS=None  # Replaced once by the frozen producer.
def need(value,message):
 if not value:raise ValueError(message)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def encoded(value):return (json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def read(path):
 a=path.lstat();need(stat.S_ISREG(a.st_mode) and a.st_nlink==1 and not path.is_symlink() and stat.S_IMODE(a.st_mode)==0o644,'ordinary single-link mode0644 source')
 raw=path.read_bytes();b=path.lstat()
 need(len(raw)==a.st_size and all(getattr(a,k)==getattr(b,k) for k in ('st_dev','st_ino','st_mode','st_nlink','st_size','st_mtime_ns','st_ctime_ns')),'stable complete source');return raw
def module(path,name):
 spec=importlib.util.spec_from_file_location(name,path);result=importlib.util.module_from_spec(spec);spec.loader.exec_module(result);return result
def whole_functions(raw):
 tree=ast.parse(raw);result={}
 def visit(node,prefix):
  for child in ast.iter_child_nodes(node):
   if isinstance(child,(ast.FunctionDef,ast.AsyncFunctionDef,ast.ClassDef)):
    key=prefix+(child.name,);need(key not in result,'one complete qualified Python definition')
    if key!=('main',):result[key]=ast.dump(child,include_attributes=False)
    visit(child,key)
   else:visit(child,prefix)
 visit(tree,());return result
def assignment(raw,name):
 rows=[ast.dump(n.value,include_attributes=False) for n in ast.walk(ast.parse(raw)) if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id==name for t in n.targets)]
 need(len(rows)==1,'one exact original literal '+name);return rows[0]
def execute_gate(path,destination,label):
 worker=module(path,label);saved=sys.argv;stdout=io.StringIO();destination.parent.mkdir(parents=True,exist_ok=True)
 try:
  sys.argv=[str(path),'--output',str(destination)]
  with contextlib.redirect_stdout(stdout):worker.main()
 finally:sys.argv=saved
 raw=read(destination);return json.loads(raw),pin(raw),pin(stdout.getvalue().encode())
def main():
 parser=argparse.ArgumentParser(allow_abbrev=False);parser.add_argument('--output',required=True,type=Path);args=parser.parse_args()
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'unchanged isolated checked source execution')
 index_raw=read(HERE/'source-manifest.json');manifest=json.loads(index_raw);variant=manifest['variant']
 need(variant in ('f32','f64') and manifest['source']==SOURCE and manifest['native']==NATIVE,'same actual complete3708 source and paired image')
 expected={**manifest['files'],'source-manifest.json':pin(index_raw)};paths=list(HERE.rglob('*'))
 need(all(not p.is_symlink() for p in paths) and {p.relative_to(HERE).as_posix() for p in paths if p.is_file()}==set(expected),'complete closed consumer population')
 need(len(expected)==EXPECTED_POPULATIONS[variant],'entire frozen explicit variant population');inputs={}
 for name,wanted in expected.items():
  relative=Path(name);need(not relative.is_absolute() and '..' not in relative.parts and relative.as_posix()==name,'exact canonical source member')
  raw=read(HERE/relative);need(pin(raw)==wanted,'whole frozen source pin '+name)
  if name.endswith('.py'):ast.parse(raw,filename=name)
  inputs[name]=raw
 need(pin(inputs['basis-original16/source-manifest.json'])==ORIGINAL_INDEX and len([n for n in inputs if n.startswith('basis-original16/')])==123,'all123 complete original members retained')
 basis=module(HERE/'basis-original16/native/check_source.py','f64_source_original_inverse')
 derivations=json.loads(inputs['derivations.json'])
 for row in derivations['files']:basis.inverse(inputs[row['before_path']],inputs[row['after_path']],row)
 need({r['after_path'] for r in derivations['files']}=={'compare.py','native/native.py','native/build_admission.py','native/source_binding.py','native/complete_source_rebinding.py','native/rebinding_controls.py'},'all six complete successors invert to full predecessors')
 old,new=inputs['basis-original16/compare.py'],inputs['compare.py']
 need(whole_functions(old)==whole_functions(new) and len(whole_functions(old))==43,'all42 mathematical/protocol/custody functions and whole reader class unchanged')
 for name in ('FIELDS','FULL','STATES','OPTIONS','BAD','resource_limits','native_limits'):need(assignment(old,name)==assignment(new,name),'entire original reader literal '+name)
 old_native,new_native=inputs['basis-original16/native/native.py'],inputs['native/native.py']
 need(whole_functions(old_native)==whole_functions(new_native),'every complete original observer function unchanged')
 old_tree,new_tree=ast.parse(old_native),ast.parse(new_native)
 for tree in (old_tree,new_tree):tree.body=[n for n in tree.body if not (isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id in ('SOURCE','NATIVE') for t in n.targets))]
 need(ast.dump(old_tree,include_attributes=False)==ast.dump(new_tree,include_attributes=False),'observer changes only actual source/image identities')
 for name in ('run_native.py','public_wire.py','basis-process.py','basis-resource.py','physical_source_rebinding.py'):need(inputs['native/'+name]==inputs['basis-original16/native/'+name],'entire original native dependency '+name)
 need(inputs['reader_checks.py']==inputs['basis-original16/reader_checks.py'],'all64 original packet controls unchanged')
 need(inputs['native/basis_source_binding.py']==inputs['basis-original16/native/source_binding.py'] and inputs['native/basis_complete_source_rebinding.py']==inputs['basis-original16/native/complete_source_rebinding.py'],'whole original binding and seven-node implementation retained')
 old,new=inputs['basis-original16/native/build_admission.py'],inputs['native/build_admission.py']
 for name in ('NATIVE_LIMITS','RESOURCE_LIMITS','BAD','PARENT','COMPILER','LINKER','SUPERVISOR'):need(assignment(old,name)==assignment(new,name),'whole original admission limit '+name)
 for name in ('get','obj','process','terminal','resources','ledger'):need(basis.function(ast.parse(old),name)==basis.function(ast.parse(new),name),'entire original admission predicate '+name)
 cases=inputs['cases.json'];need(pin(cases)==(F32_CASES if variant=='f32' else F64_CASES) and cases==inputs['native/cases.json']==inputs['reference/cases.json'],'entire independently frozen matrix')
 need(inputs['binding.json']==inputs['native/production-binding.json'],'identical actual production binding');config=json.loads(inputs['binding.json'])
 need(config['source']==SOURCE and config['native']==NATIVE and config['native_binding_pending'] is False,'actual cold image/source binding')
 request=json.loads(inputs['actual-cold-source-request.json']);J=module(HERE/'native/source_binding.py','f64_full_source_binding_check')
 need(pin(inputs['actual-cold-source-request.json'])==config['actual_cold_source_request'] and request['timeout_seconds']==1200 and tuple(request['argv'][5::2])==J.SOURCE_FLAGS and len(request['argv'])==29 and dict(zip(request['argv'][5::2],request['argv'][6::2]))==config['source_arguments'],'entire original twelve-argument actual cold source request')
 native_index=json.loads(inputs['native/native-source-manifest.json']);native_names={n[len('native/'):] for n in inputs if n.startswith('native/')}
 need(native_names==set(native_index['files'])|{'native-source-manifest.json'} and len(native_names)==20 and native_index['source']==SOURCE and native_index['native']==NATIVE,'complete20 native observer source population')
 for name,wanted in native_index['files'].items():need(pin(inputs['native/'+name])==wanted,'whole native source '+name)
 args.output.parent.mkdir(parents=True,exist_ok=True)
 original,original_pin,original_stdout=execute_gate(HERE/'basis-original16/check_source.py',args.output.parent/'original123/report.json','f64_whole_original123_gate')
 need(original['status']=='PASS_COMPLETE_PURE_READER_SOURCE_AND_PACKET_CONTROLS' and original['source_files']==123 and original['fixtures']['checks_count']==64 and not original['native_executed'] and not original['Torch_executed'],'actual full original123,48,42,17 gates and original41 controls remain mandatory')
 reference,reference_pin,reference_stdout=execute_gate(HERE/'reference/check_source.py',args.output.parent/'reference/report.json','f64_independent_full_reference_gate')
 need(reference['status']==('PASS_ADAM_DEFAULT_STEP_REFERENCE_SOURCE_ONLY' if variant=='f32' else 'PASS_ADAM_TRUE_F64_PARAMETER_REFERENCE_SOURCE_ONLY') and reference['files']==(20 if variant=='f32' else 33),'whole independent fixed reference producer gate')
 controls=module(HERE/'native/rebinding_controls.py','f64_all72_binding_controls').run();controls_raw=encoded(controls)
 need(controls_raw==inputs['native/rebinding-control-report.json'] and controls['checks_count']==72 and all(r['status']=='REJECTED' for r in controls['checks']),'all72 source/physical rejection results exactly reproduced')
 (args.output.parent/'complete72-rebinding-controls.json').write_bytes(controls_raw)
 schemas=module(HERE/'native/check_actual_schema.py','f64_complete_actual_schema_gate').run();(args.output.parent/'complete-actual-schema.json').write_bytes(encoded(schemas))
 fixtures=module(HERE/'reader_checks.py','f64_whole_original_saved_packet_controls').run(HERE)
 need(fixtures['checks_count']==64 and fixtures['cases']==16 and fixtures['cycles']==128 and fixtures['snapshots']==3104 and fixtures['audit']==dict(process_attempts=0,Torch_import_attempts=0),'all64 original packet controls and full matrix census')
 for name,raw in inputs.items():need(read(HERE/name)==raw,'every entire source and mode unchanged')
 report=dict(status='PASS_COMPLETE3708_CONSUMER_SOURCES_AND_ALL_ORIGINAL_GATES',variant=variant,source_files=len(inputs),native_source_files=len(native_names),complete_original123_gate=original_pin,complete_original123_stdout=original_stdout,complete_original_reference_gate=reference_pin,complete_original_reference_stdout=reference_stdout,whole_successor_inverses=[{k:r[k] for k in ('before_path','after_path','original','derived')} for r in derivations['files']],complete_unchanged_reader_definitions=43,original_limits_and_terminal_predicates_unchanged=True,whole_original_observer_functions_unchanged=True,complete_actual_schema=schemas,complete72_rebinding_controls=pin(controls_raw),fixtures=fixtures,cases=16,cycles=128,snapshots=3104,source=SOURCE,native=NATIVE,inputs={n:pin(b) for n,b in inputs.items()},all_inputs_unchanged=True,compiler_executed=False,native_executed=False,Torch_executed=False,actual_new_reproduction_qualified=False,numerical_qualification_granted=False,full_precision_hyperparameters_qualified=False,nonexact_bias_domains_qualified=False,full_PyTorch_rewrite_complete=False)
 with args.output.open('xb') as stream:stream.write(encoded(report))
 print(json.dumps({k:report[k] for k in ('status','variant','source_files','cases','cycles','snapshots')}),flush=True)
if __name__=='__main__':main()
