from pathlib import Path
import hashlib,importlib.util,json,os,shutil,sys,stat
root=Path('/tmp/HeptaTorch-common2764-root-20261216/HeptaTorch')
here=root/'tools/current_runtime/rankn_inplace_logical_float_lookup_v3'
failed_here=root/'tools/current_runtime/rankn_inplace_logical_float_lookup_v2'
out=Path('/tmp/HeptaTorch-inplace-logical-float-lookup2789-source-v4')
def identity(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def write_new(path,raw):
 with path.open('xb') as f:f.write(raw);f.flush();os.fsync(f.fileno())
 assert path.read_bytes()==raw
def inventory(path):
 if not path.exists():return dict(exists=False)
 assert path.is_dir() and not path.is_symlink()
 rows={}
 for p in sorted(path.rglob('*')):
  st=p.lstat();assert not p.is_symlink()
  if p.is_file():
   assert stat.S_ISREG(st.st_mode) and st.st_nlink==1
   rows[str(p.relative_to(path))]=identity(p.read_bytes())
 return dict(exists=True,files=rows)
input_raw=sys.stdin.buffer.read();payload=json.loads(input_raw)
items=payload['files'];prior=payload['previous']
assert len(items)==5 and len({x['name'] for x in items})==5
failed_before=inventory(failed_here)
assert failed_before==dict(exists=True,files=prior['failed_sources'])
old_outputs=[Path('/tmp/HeptaTorch-inplace-logical-float-lookup2789-source-v3'),
             Path('/tmp/HeptaTorch-inplace-logical-float-lookup2789-native-v1')]
outputs_before={str(p):inventory(p) for p in old_outputs}
assert shutil.disk_usage(root).free >= 512*1024*1024
assert not here.exists() and not out.exists()
values=[]
for item in items:
 assert Path(item['name']).name==item['name']
 raw=item['content'].encode();assert identity(raw)=={k:item[k] for k in ('bytes','sha256')}
 values.append((item,raw))
here.mkdir(mode=0o700)
for item,raw in values:
 path=here/item['name'];write_new(path,raw)
 if path.suffix=='.py':compile(raw,str(path),'exec',dont_inherit=True,optimize=0)
spec=importlib.util.spec_from_file_location('root_float_lookup_v2_actual_build_driver',here/'build.py')
build=importlib.util.module_from_spec(spec);spec.loader.exec_module(build)
effective,build_inverse=build.derive()
spec=importlib.util.spec_from_file_location('root_float_lookup_v2_actual_composer',here/'compose.py')
c=importlib.util.module_from_spec(spec);spec.loader.exec_module(c)
parent=Path('/tmp/HeptaTorch-inplace-logical-float-grad2788-native-v2/aggregate.hepta')
ancestors=[
 Path('/tmp/HeptaTorch-inplace-logical-float2788-native-v1/aggregate.hepta'),
 Path('/tmp/HeptaTorch-inplace-not2784-native-v1/aggregate.hepta'),
 Path('/tmp/HeptaTorch-common2778-native-v1/aggregate.hepta'),
 Path('/tmp/HeptaTorch-common2764-root-20261216/common2777-source-admission-v1/aggregate.hepta'),
 Path('/tmp/HeptaTorch-common2764-root-20261216/common2769-source-admission-v2/aggregate.hepta'),
 Path('/tmp/HeptaTorch-common2764-root-20261216/source-recovery-v2/common2764/aggregate.hepta'),
 Path('/tmp/HeptaTorch-common2764-root-20261216/source-recovery-v2/common2699/aggregate.hepta'),
 Path('/tmp/HeptaTorch-common2764-root-20261216/source-recovery-v2/common2712/aggregate.hepta')]
lock=c.prepare_lock(parent)
lock_raw=(json.dumps(lock,sort_keys=True,indent=2)+'\n').encode()
write_new(here/'source-lock.json',lock_raw)
assembled,report=c.compose(parent,c.PARENT,*ancestors)
failed_source=c.read(old_outputs[1]/'aggregate.hepta')
assert identity(failed_source)==prior['failed_native_candidate']
helper=c.read(here/'lookup.hepta')
join_offset=len(assembled)-len(helper)
assert join_offset==9143393 and len(assembled)==9145425
assert failed_source==assembled[:join_offset]+b'\n'+assembled[join_offset:]
assert c.functions(failed_source)==c.functions(assembled)
parser=c.module(root/c.STRICT_PARSER,'lookup_v3_original_strict_failure_control')
try:parser.parse_source(failed_source)
except ValueError as error:
 parser_error=str(error)
 assert parser_error=='unparsed HIA top-level bytes at 9143393'
else:raise ValueError('original malformed source unexpectedly accepted')
strict=c.strict_top_level(c.read(parent),assembled)
format_proof=dict(status='PASS_ONE_LF_REMOVAL_COMPLETE_AGGREGATE_INVERSE_AND_ORIGINAL_STRICT_PARSER',
 original=identity(failed_source),effective=identity(assembled),removed_offset=join_offset,
 removed_bytes_hex='0a',all2789_complete_function_bodies_identical=True,
 complete_original_failed_aggregate_inverse=True,original_parser_error=parser_error,
 strict_original_parser=strict,original_limits_unchanged=True,
 native_instruction_semantics_qualified=False)
assert report['functions']==2789 and report['proof']['original_functions_unchanged']==2787
assert len(report['inputs'])==97 and report['all_inputs_unchanged']
assert len(report['corruption_controls'])==4
assert all(x['status']=='EXPECTED_REJECTION' for x in report['corruption_controls'])
assert len(report['structure']['complete_original_additional_readonly_closures'])==14
route=report['structure']['explicit_public_route_derivation']
checker=report['structure']['whole_original_structural_checker_inverse']
assert route['sole_changed_field']=='exact_routes.60028.handler_identity'
assert checker['complete_original_inverse']
assert checker['all_original_SSA_block_callee_ABI_cycle_external_and_readonly_checks_executed_on_actual_candidate']
assert inventory(failed_here)==failed_before
assert {str(p):inventory(p) for p in old_outputs}==outputs_before
out.mkdir(mode=0o700)
report_raw=(json.dumps(report,sort_keys=True,indent=2)+'\n').encode()
inverse_raw=(json.dumps(build_inverse,sort_keys=True,indent=2)+'\n').encode()
route_raw=(json.dumps(dict(route=route,checker=checker),sort_keys=True,indent=2)+'\n').encode()
format_raw=(json.dumps(format_proof,sort_keys=True,indent=2)+'\n').encode()
failure=dict(prior,failed_original_sources_before=failed_before,failed_original_sources_unchanged=True,
             previous_outputs_before=outputs_before,previous_outputs_unchanged=True,
             new_output=str(out),new_producer_namespace=str(here))
failure_raw=(json.dumps(failure,sort_keys=True,indent=2)+'\n').encode()
for name,raw in [('aggregate.hepta',assembled),('source-admission.json',report_raw),
 ('whole-build-driver-inverse.json',inverse_raw),('actual-route-derivation.json',route_raw),
 ('previous-source-and-partition-failure.json',failure_raw),('strict-envelope-format-inverse.json',format_raw),
 ('request-input.json',input_raw)]:
 write_new(out/name,raw)
summary=dict(schema='heptatorch.inplace-logical-float-lookup.actual-source-summary.v4',
 status=report['status'],functions=report['functions'],source=report['source'],
 parent=report['parent'],source_lock=identity(lock_raw),
 source_report=dict(path=str(out/'source-admission.json'),**identity(report_raw)),
 original_functions_unchanged=report['proof']['original_functions_unchanged'],
 changed_function=report['proof']['changed_function'],added_functions=report['proof']['added_functions'],
 complete_parent_inverse=report['proof']['complete_parent_inverse'],
 corruption_controls=report['corruption_controls'],inputs=len(report['inputs']),
 all_inputs_unchanged=report['all_inputs_unchanged'],whole_build_driver_inverse=identity(inverse_raw),
 complete_actual_route_derivation=identity(route_raw),preserved_previous_source_and_partition_failure=identity(failure_raw),
 strict_envelope_format_inverse=identity(format_raw),
 exact_request_input=identity(input_raw),original_failed_source_files_unchanged=True,
 native_function_bodies_identical_to_previous_failed_partition=True,
 only_production_aggregate_change_is_removed_top_level_LF=True,
 original_readonly_closures=14,native_executed=False,runtime_qualified=False,
 backward_qualified=False,full_pytorch_rewrite_complete=False)
raw=(json.dumps(summary,sort_keys=True,indent=2)+'\n').encode()
write_new(out/'summary.json',raw)
print(raw.decode(),end='')
