#!/usr/bin/env python3
"""Reconstruct all ancestors from Git and run the unchanged current3146 cold pair."""
import argparse
import importlib.util
import json
import sys
import time
import traceback
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import recover

def module(path, name):
 spec = importlib.util.spec_from_file_location(name, path)
 result = importlib.util.module_from_spec(spec)
 sys.modules[name] = result
 spec.loader.exec_module(result)
 return result

def save(path, value):
 with path.open('x') as target:
  json.dump(value, target, indent=2, sort_keys=True, allow_nan=False)
  target.write('\n')

def main():
 parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
 parser.add_argument('--project', type=Path, default=HERE.parents[2])
 parser.add_argument('--output', type=Path, required=True, help='Fresh directory outside the source checkout.')
 parser.add_argument('--compiler', type=Path)
 parser.add_argument('--linker-image16', type=Path)
 parser.add_argument('--source-only', action='store_true', help='Reconstruct and fully validate source; perform no native build.')
 args = parser.parse_args()
 recover.need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode, 'use python3 -I -S -B')
 project = args.project.resolve(strict=True)
 output = args.output.absolute()
 recover.need(not output.exists() and not output.is_relative_to(project), 'fresh output outside the immutable checkout')
 recover.need(args.source_only or (args.compiler and args.linker_image16), 'native mode requires both exact toolchain paths')
 lock_raw = recover.read(HERE / 'inputs-lock.json')
 lock = recover.parse(lock_raw)
 recover.need(lock['schema'] == 'heptatorch.current3146.checkout-build.whole-inputs.v1', 'complete checkout input manifest')
 before = {}
 for relative, expected in lock['files'].items():
  path = project / recover.relative(relative)
  actual = recover.pin(recover.read(path))
  recover.need(actual == expected, 'complete checkout dependency: ' + relative)
  before[str(path)] = actual
 before[str(HERE / 'inputs-lock.json')] = recover.pin(lock_raw)
 if not args.source_only:
  for option, field in (('compiler','compiler'),('linker_image16','linker_image16')):
   path = getattr(args, option).resolve(strict=True)
   actual = recover.pin(recover.read(path))
   recover.need(actual == lock[field], 'complete pinned native tool: ' + field)
   setattr(args, option, path)
   before[str(path)] = actual
 output.mkdir(parents=True, exist_ok=False)
 save(output / 'inputs-before.json', before)
 resource = module(project / 'tools/ci/common2699_original_groups_v1/resource.py', 'current3146_checkout_original_resource')
 limits = dict(schema='heptatorch.current3146.checkout-original-resource-profile.v1',
  startup_disk_bytes=1<<30, disk_reserve_bytes=512<<20, startup_memory_bytes=2<<30, memory_reserve_bytes=2<<30,
  group_output_cap_bytes=512<<20, stop_before_group_bytes=480<<20, sample_interval_seconds=2, timeout_seconds=600)
 initial = resource.observation(project, output)
 save(output / 'startup-resource.json', dict(actual=initial, profile=limits))
 recover.need(resource.violation(initial, limits, startup=True) is None, 'original complete build startup reserves')
 report = dict(schema='heptatorch.current3146.checkout-build.v1', status='RUNNING',
  source_only=args.source_only, original_project_inputs=len(lock['files']), network_access_used=False,
  preexisting_runtime_sources_required=False, prior_runtime_qualification_transferred=False,
  native_application_executed=False, Torch_executed=False, runtime_qualified=False, stages=[])
 started = time.monotonic()
 def stage(label, relative, arguments, report_path, status):
  argv = [sys.executable,'-I','-S','-B',str(project / relative),*map(str,arguments)]
  result = resource.execute(argv, output / ('process-' + label), 600, project, output, limits)
  report['stages'].append(dict(name=label, argv=argv, process=result))
  recover.need(result.get('started') and result.get('exit_code') == 0 and result.get('stdout_EOF') and result.get('stderr_EOF')
   and result.get('stderr_bytes') == 0 and not any(result.get(k) for k in ('timed_out','forced_cleanup','resource_violation','execution_error','cleanup_errors','running_descendants_after_cleanup')), 'complete original stage supervisor: ' + label)
  raw = recover.read(report_path)
  value = recover.parse(raw)
  recover.need(value['status'] == status, 'complete successful child report: ' + label)
  report['stages'][-1]['complete_report'] = dict(path=str(report_path), **recover.pin(raw))
  print(label + ': complete', flush=True)
  return value
 try:
  ancestor_report = recover.recover(project, output / 'ancestors')
  save(output / 'ancestor-recovery.json', ancestor_report)
  ancestors = output / 'ancestors'
  common = ['--chain-parent',ancestors/'3118.hepta','--saved-donor',ancestors/'3061.hepta',
   '--seed-parent',ancestors/'2812.hepta','--base3112',ancestors/'3112.hepta']
  parent3131 = output / 'parent3131'
  result3131 = stage('parent3131', 'tools/current_runtime/unified3131_saved_sgd_v1/compose.py',
   ['--parent',ancestors/'3125.hepta',*common,'--output',parent3131], parent3131/'source-admission.json','PASS_COMPLETE_SOURCE_INVERSE')
  recover.need(result3131['source'] == dict(bytes=10248806,sha256='bb9456e4961112ca321fed5d5219b247c34116b58f87bdfcf44dac93eab82b9d'), 'entire original3131 source')
  parent3143 = output / 'parent3143'
  result3143 = stage('parent3143', 'tools/current_runtime/current_f64_clone_chain_v1/compose.py',
   ['--parent',parent3131/'aggregate.hepta','--parent3125',ancestors/'3125.hepta',*common,'--output',parent3143], parent3143/'source-admission.json','PASS_COMPLETE_SOURCE_INVERSE')
  recover.need(result3143['source'] == dict(bytes=10291637,sha256='7c14a4703005a6500274744403f32a5b0a1ce976d3c7f9c92f2324477d842e6c'), 'entire original3143 source')
  current_args = ['--parent',parent3143/'aggregate.hepta','--parent3131',parent3131/'aggregate.hepta',
   '--parent3125',ancestors/'3125.hepta',*common]
  if args.source_only:
   target = output / 'source'
   final = stage('source3146', 'tools/current_runtime/current_f64_zero_grad_v1/compose.py',
    [*current_args,'--output',target], target/'source-admission.json','PASS_COMPLETE_SOURCE_INVERSE')
  else:
   target = output / 'paired-build'
   final = stage('paired3146', 'tools/current_runtime/current_f64_zero_grad_v1/build.py',
    ['--project',project,*current_args,'--compiler',args.compiler,'--linker-image16',args.linker_image16,
     '--output',target,'--timeout','600'], target/'report.json','PASS_CURRENT_F64_ZERO3146_PAIRED_COLD_BUILD_ONLY')
   recover.need(final['complete_products_identical'] and final['all_inputs_unchanged'] and final['complete_parent_inverse']
    and final['paired_artifacts'] == 184 and final['builds']['native-first']['units'] == final['builds']['native-second']['units'] == 59,
    'all original current3146 paired product conditions')
   report.update(native_application_built=True, native_sha256=final['native_sha256'], paired_artifacts=final['paired_artifacts'])
  expected = dict(bytes=10296955,sha256='f0b408a350fcf899dcc474a2efed52e7d9ea14a8da0a68d79b59b05d2ecb7824')
  recover.need(final['source'] == expected and final['functions'] == 3146, 'entire exact current3146 source')
  after = {path:recover.pin(recover.read(path)) for path in before}
  save(output / 'inputs-after.json', after)
  recover.need(before == after, 'all complete Git sources, transport containers and tools unchanged')
  final_resource = resource.observation(project, output)
  recover.need(resource.violation(final_resource, limits) is None, 'final complete build reserves')
  report.update(status='PASS_CHECKOUT_SOURCE_ONLY' if args.source_only else 'PASS_CHECKOUT_PAIRED_COLD_BUILD_ONLY',
   source=expected, functions=3146, all_complete_inputs_unchanged=True, final_resource=final_resource)
 except BaseException:
  report.update(status='FAIL_CHECKOUT_BUILD', traceback=traceback.format_exc())
  raise
 finally:
  report['elapsed_seconds'] = time.monotonic() - started
  save(output / 'report.json', report)
  print(json.dumps({k:v for k,v in report.items() if k not in ('stages','traceback','final_resource')}), flush=True)

if __name__ == '__main__':
 main()
