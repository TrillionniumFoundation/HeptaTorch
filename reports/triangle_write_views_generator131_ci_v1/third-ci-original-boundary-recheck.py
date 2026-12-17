#!/usr/bin/env python3
"""Join the actual original failed CI report to the complete regenerated source proof."""
import hashlib
import json
from pathlib import Path
import types

ROOT = Path(__file__).resolve().parent


def load(path, name):
    module = types.ModuleType(name)
    module.__file__ = str(path)
    exec(compile(path.read_bytes(), str(path), 'exec'), module.__dict__)
    return module


def pin(path):
    raw = path.read_bytes()
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


selected = ROOT / 'original-selected-v3'
report_path = selected / 'independent-ci-qualification.json'
proof_path = selected / 'complete-source-inverses.json'
report = json.loads(report_path.read_bytes())
actual_proof = json.loads(proof_path.read_bytes())
assert report['status'] == 'FAIL' and report['independent_CI_qualified'] is False
assert report['official_run']['id'] == '49777691222' and report['complete_bound_files'] == 12
assert 'line 106, in main_check' in report['error']
assert report['error'].endswith('ValueError: every original whole-source inverse is reproduced\n')
repository = ROOT / 'fixture/repository'
derive = load(repository / 'tests/triangle_write_views_generator131_ci_v1/derive.py', 'whole_actual_source_deriver')
fixed = load(ROOT / 'ci_report_fixed.py', 'whole_corrected_ci_checker')
files, regenerated = derive.derive(repository)
assert len(files) == 11 and len(report['inputs']) == 12
assert actual_proof != regenerated
assert [key for key in regenerated if actual_proof[key] != regenerated[key]] == ['original_inputs']
assert fixed.json_bytes(actual_proof) == fixed.json_bytes(regenerated)
original_prefix = '/home/runner/work/_temp/hia-generator131-default2350/source-stage/repository/tests/triangle_write_views_generator131_default_ci_v1/'
observed = {original_prefix + name: dict(bytes=len(body), mode=420, sha256=hashlib.sha256(body).hexdigest())
            for name, body in files.items()}
observed[original_prefix + 'complete-source-inverses.json'] = dict(pin(proof_path), mode=420)
assert observed == report['inputs']
result = dict(status='PASS_ACTUAL_THIRD_FAILURE_AND_COMPLETE_ORIGINAL12_INPUT_JSON_BOUNDARY_JOIN',
              original_failure_report=pin(report_path), original_complete_source_proof=pin(proof_path),
              corrected_checker=pin(ROOT / 'ci_report_fixed.py'), original_11_sources=len(files),
              original_complete_input_map_reproduced=observed, official_failure_line=106,
              entire_original_JSON_proof_equals_regenerated_canonical_bytes=True,
              only_Python_tuple_to_JSON_array_boundary_differs=True,
              original_physical_inode_observations_retained_but_not_transferred=True,
              original_third_CI_relabelled=False, full_final_joint_checker_executed=False,
              native_or_Torch_executed=False, whole_four_gigabyte_original_archive_read=False)
(selected / 'original-boundary-recheck.json').write_text(json.dumps(result, sort_keys=True, indent=2) + '\n')
print(json.dumps({key: result[key] for key in ('status', 'original_11_sources', 'official_failure_line',
                                              'full_final_joint_checker_executed')}))
