"""The complete frozen906 population in every ordered57/217v2/221v2 same-graph schedule."""
import itertools
import json

import hashlib
import importlib.util
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
_admission_path = HERE / "admission.py"
_admission_raw = _admission_path.read_bytes()
assert hashlib.sha256(_admission_raw).hexdigest() == "789145481d3cf592dbf01d14a7b01f2ed4542dc9e64c2f907c99bace7262005b"
_admission_spec = importlib.util.spec_from_file_location("f32_public_interop_complete_admission", _admission_path)
admission = importlib.util.module_from_spec(_admission_spec)
exec(compile(_admission_raw, str(_admission_path), "exec", dont_inherit=True, optimize=0), admission.__dict__)
assert _admission_path.read_bytes() == _admission_raw

ENTRIES = (57, 217, 221)
SCHEDULES = tuple(itertools.permutations(ENTRIES))
BATCH = 32
ORIGINAL_CASES = 906
NATIVE_CASES = 5436
BACKWARDS = 21744
BACKWARDS_PER_ENTRY = 7248
REFERENCE_BACKWARDS = 3624
MATRIX_SESSIONS = 174
TOTAL_SESSIONS = 175
SUCCESS = "PASS_F32_PUBLIC_V2_SAME_GRAPH_ORIGINAL906_SIX_ORDERS"
REPLAY_SUCCESS = "PASS_COMPLETE_F32_PUBLIC_V2_SAME_GRAPH_PHYSICAL_READBACK"
CONTROL_TOTALS = dict(protocol_refusals=8, successful_prefix_rollbacks=1,
                      unsupported_dtype_or_rank_refusals=9)

PROTOCOL_CONTROL_MIGRATION = json.loads("{\"schema\":\"heptatorch.acquire2440.60011-version-control-migration.v1\",\"original_control_label\":\"control:version\",\"original_request\":[60011,2,1,0],\"original_expected_status\":7,\"current_supported_request\":[60011,2,1,0],\"current_supported_request_status\":1,\"unsupported_request\":[60011,3,1,0],\"unsupported_request_status\":7,\"current_supported_label\":\"migration:60011-v2-missing-handle\",\"scope\":\"only the exact original control with no active graph trajectory and no previous migration\",\"physical_request_groups\":2,\"extra_physical_request_groups\":1,\"original_controls_body_unchanged\":true,\"physical_responses_projected\":false,\"original_failure_run\":49718597557}")
PROTOCOL_MIGRATION_TOTALS = dict(migrations=1, physical_frames=2,
    extra_physical_frames=1, failed_transactions=2, whole_Owner_observations=4)


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False)


def digest(value):
    return admission.sha(canonical(value).encode())


def fixtures():
    path = ROOT / "tests/rankn_triangle_autograd_v1/cases.py"
    return admission.load(path, "f32_public_interop_original906_recipes",
                          admission.ORIGINAL_PINS[path.relative_to(ROOT).as_posix()])


def recipes():
    module = fixtures()
    rows = module.cases()
    admission.need(len(rows) == ORIGINAL_CASES and module.digest(rows) == module.POPULATION,
                   "every byte and ordering of the entire original906 population")
    return rows


def schedule_name(schedule):
    admission.need(tuple(schedule) in SCHEDULES, "one entire declared three-entry permutation")
    return "entry-" + "-".join(str(value) for value in schedule)


def sessions():
    rows = recipes()
    result = []
    for schedule in SCHEDULES:
        for start in range(0, len(rows), BATCH):
            result.append(dict(directory=schedule_name(schedule) + f"-batch-{start // BATCH:04d}",
                schedule=list(schedule), start=start, stop=min(start + BATCH, len(rows))))
    admission.need(len(result) == MATRIX_SESSIONS, "all174 complete independent matrix sessions")
    return result


def matrix():
    rows = recipes()
    result = [dict(schedule=list(schedule), source_index=index, id=row["id"],
                   original_recipe_sha256=digest(row))
              for schedule in SCHEDULES for index, row in enumerate(rows)]
    admission.need(len(result) == NATIVE_CASES
                   and len({(tuple(row["schedule"]), row["id"]) for row in result}) == NATIVE_CASES,
                   "all5436 unique original-case and physical-entry-schedule pairs")
    return result


def coverage():
    rows = recipes()
    original = fixtures().coverage(rows)
    return dict(
        original_population_sha256=fixtures().POPULATION,
        original_cases=ORIGINAL_CASES, original_reference_backward_calls=REFERENCE_BACKWARDS,
        native_cases=NATIVE_CASES, native_backward_calls=BACKWARDS,
        native_backward_calls_per_entry={str(entry): BACKWARDS_PER_ENTRY for entry in ENTRIES},
        permutations=[list(row) for row in SCHEDULES], original=original,
        matrix_sha256=digest(matrix()), matrix_sessions=MATRIX_SESSIONS,
        original_control_sessions=1, total_native_sessions=TOTAL_SESSIONS,
        same_graph_backward_order="a,b,c,a",
        retain_graph_flags=[True, True, False, False],
        original_execute_and_numeric_owner_predicates_unchanged=True,
        actual_reference_graphs_reused_across_declared_native_entry_schedules=True,
        fresh_reference_executions_claimed=ORIGINAL_CASES,
        public_version2_routes_to_existing_generic_F32_engine=True,
        Half_typed_VJP_triangle_traversal_claimed=False,
        v2_clear_view_and_saved_gradient_lifetimes_qualified_by_this_matrix=False,
        resource12_qualified_by_this_matrix=False)
