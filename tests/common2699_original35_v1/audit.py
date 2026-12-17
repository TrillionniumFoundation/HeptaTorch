"""Keep the original full35-group population distinct from one Current35 group."""
import hashlib
import importlib.util
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
ORIGINAL_AUDIT = ROOT / 'tests/rankn_extensions_legacy_v2/audit.py'
ORIGINAL_AUDIT_SHA = 'b37655c9788423793d1e1149c8ff5526a6ad5d8390a0df5c1bbdde60740b8187'


def build_audit():
    raw = ORIGINAL_AUDIT.read_bytes()
    if hashlib.sha256(raw).hexdigest() != ORIGINAL_AUDIT_SHA:
        raise ValueError('entire original full35-group AST inventory changed')
    spec = importlib.util.spec_from_file_location('original35_complete_ast_inventory_for2699', ORIGINAL_AUDIT)
    original = importlib.util.module_from_spec(spec)
    exec(compile(raw, str(ORIGINAL_AUDIT), 'exec', dont_inherit=True, optimize=0), original.__dict__)
    prior = original.build_audit()
    assert prior['original_groups'] == 35 and prior['original_cases'] == 16365
    rows = []
    for row in prior['groups']:
        rows.append({key: row[key] for key in (
            'group', 'original_cases', 'timeout_seconds', 'original_entrypoint',
            'original_entrypoint_expression', 'original_runner_branch', 'direct_fixture_methods',
            'transitive_fixture_methods', 'top_level_route_requires_actual_Torch',
            'original_final_qualifiers', 'original_final_qualification_branch')} |
            {'candidate_source': 'common2699', 'native_or_Torch_executed': False,
             'prior_runtime_qualification_transferred': False,
             'adapter_state': 'COMPLETE_WRAPPER_INVERSE_IMPLEMENTED_NUMERICAL_EXECUTION_PENDING'
                 if row['group'] in ('bool27', 'integral24') else 'FULL_GROUP_ADAPTER_STILL_REQUIRED'})
    return dict(schema='heptatorch.common2699.original35-complete-group-migration-audit.v1',
        status='SOURCE_INVENTORY_ONLY_NO_NUMERICAL_QUALIFICATION',
        original_groups=35, original_cases=16365, groups=rows,
        original_coordinator=prior['source_files']['tests/qualify_current_runtime.py'],
        complete_original_ast_inventory_producer=dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest()),
        complete_original_fixture_methods=prior['fixture_methods'],
        complete_original_source_files=prior['source_files'],
        only_Current35_is_one_group=dict(groups=1, cases=35),
        mandatory_separate_F64_view_prerequisite=dict(cases=1124, sessions=1175,
            entrypoint='tests/f64_view/run.py', qualifier='tests/f64_view/qualify.py',
            all_original_strict_reference_and_provenance_checks_required=True),
        generator131_requires_original_current_object_ABI_and_reordered_link_probes=True,
        original76_Owner_contract='complete captured Owner observations; no invented dual endpoints',
        Sum32_Owner_contract='every frame, both captured Owner endpoints, all626 reference events',
        expected_refusal_policy='preserve original packet and failure; any newly supported request requires an explicit fully inverted successor with full Owner/ref semantics',
        actual_group_runs_required=35, actual_group_results_obtained=0,
        original_sources_modified=False, native_executed=False, Torch_executed=False,
        prior2537_or2662_runtime_qualification_inherited=False,
        historical_paired_build_qualification_inherited=False,
        all35_groups_qualified=False, full_pytorch_rewrite_complete=False)
