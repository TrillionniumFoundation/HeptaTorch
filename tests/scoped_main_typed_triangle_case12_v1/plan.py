"""The complete original sixteen-case first session containing case12, with the whole3104 reference."""
import hashlib
import importlib.util
import json
from pathlib import Path
import struct

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
_path = ROOT / "tests/typed_triangle60011_v2/cases.py"
_raw = _path.read_bytes()
if len(_raw) != 11459 or hashlib.sha256(_raw).hexdigest() != "85fc2beb1cd5210aeab412f9079d472498de5bf7e4b69f7692758153e8e9af3c":
    raise ValueError("complete original3104 recipe source")
_spec = importlib.util.spec_from_file_location("typed3104_session_groups_original_recipes", _path)
fixtures = importlib.util.module_from_spec(_spec)
exec(compile(_raw, str(_path), "exec", dont_inherit=True, optimize=0), fixtures.__dict__)
if _path.read_bytes() != _raw:
    raise ValueError("original3104 recipe source changed during import")

GROUPS = 4
CHUNK = 16
SESSIONS = 194
TOTAL = 3104
NATIVE_TIMEOUT = 7200
PURE_TIMEOUT = 7200
FAILED_RUN = 49957146730
FAILED_JOB = 153983070518
CURRENT_FAILED_RUN = 49995519702
CURRENT_FAILED_JOB = 154109114802
ACTIVATION = (60028,1,1,225,0,0,0,0)
MAIN_ACTIVATIONS = 194
RESOURCE_ACTIVATIONS = 12


def need(ok, reason):
    if not ok:
        raise ValueError(reason)


def digest(value):
    raw = json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()
    return hashlib.sha256(raw).hexdigest()


def initialized_owner(run, program, label):
    need(run.calls == 1 and run.rollbacks == 0,
         "the unchanged original initialize frame is the only completed frame before activation")
    owner = run.owner(label)
    need(owner["live"] == 1 and owner["pointer"] != 0
         and owner["length"] == len(owner["bytes"]) == 305808,
         "actual original owners.step materialized the complete64-slot131072-pool Owner")
    expected = bytearray(305808)
    for at, value in ((8,1),(64,3616483195992888392),
            (139264,3616476577615795272),(139272,2),(139280,64),
            (139288,131072),(139296,1),(139312,1),(172168,131072)):
        struct.pack_into("<Q",expected,at,value)
    need(owner["bytes"] == bytes(expected),
         "whole actual initialized Owner equals the complete unchanged init_state and zero-record commit contract")
    return dict(frame=1,label="initialize",owner_bytes=owner["length"],
        owner_sha256=program.s.sha(owner["bytes"]),owner_pointer=owner["pointer"],
        original_slots=64,original_pool=131072,descriptor_index8=1,
        epoch32=0,mark40=0,incarnation120=0,selector4088=0,
        whole_original_initialization_replayed=True,
        additional_materialization_frames=0)


def partition(recipes):
    need(recipes == fixtures.cases() and len(recipes) == fixtures.TOTAL == TOTAL
         and fixtures.CHUNK == CHUNK and fixtures.SESSIONS == SESSIONS
         and TOTAL == SESSIONS * CHUNK,
         "all original3104 recipes and194 indivisible16-case sessions")
    groups = []
    for group in range(GROUPS):
        sessions = list(range(group, SESSIONS, GROUPS))
        indices = [index for session in sessions
                   for index in range(session * CHUNK, (session + 1) * CHUNK)]
        groups.append(dict(group=group, session_indices=sessions,
            session_names=["batch-" + format(value, "04d") for value in sessions],
            starts=[value * CHUNK for value in sessions], indices=indices,
            ids=[recipes[index]["id"] for index in indices],
            selected_sessions=len(sessions), selected_cases=len(indices)))
    need([row["selected_sessions"] for row in groups] == [49,49,48,48]
         and [row["selected_cases"] for row in groups] == [784,784,768,768]
         and sorted(index for row in groups for index in row["session_indices"]) ==
             list(range(SESSIONS))
         and sorted(index for row in groups for index in row["indices"]) == list(range(TOTAL))
         and len({recipe["id"] for recipe in recipes}) == TOTAL
         and all(recipe["index"] == index for index,recipe in enumerate(recipes)),
         "every complete original session and every global index occurs exactly once")
    return dict(schema="heptatorch.typed3104.complete-session-partition.v1",
        groups=groups, group_count=GROUPS, chunk=CHUNK, sessions=SESSIONS, cases=TOTAL,
        original_population_sha256=fixtures.digest(recipes),
        original_coverage=fixtures.coverage(recipes),
        ordered_session_names=["batch-" + format(value,"04d") for value in range(SESSIONS)],
        original_failed_run=FAILED_RUN, original_failure_reclassified=False,
        numerical_program_changed=False, native_timeout_seconds=NATIVE_TIMEOUT,
        pure_timeout_seconds=PURE_TIMEOUT, production_functions=2492,
        current_original_failed_run=CURRENT_FAILED_RUN,
        current_original_failed_job=CURRENT_FAILED_JOB,
        activation_record=list(ACTIVATION),main_session_activation_frames=MAIN_ACTIVATIONS,
        separate_resource_activation_frames=RESOURCE_ACTIVATIONS,
        total_activation_frames=MAIN_ACTIVATIONS+RESOURCE_ACTIVATIONS,
        original_numerical_counters_include_activation=False,
        noncontiguous_v2_sessions=8,noncontiguous_v2_activation_frames=0)


def select(recipes, group):
    need(type(group) is int and group == 0,
         "the one fixed original complete session0 containing case12")
    whole = partition(recipes)
    indices = list(range(CHUNK))
    selected = dict(group=0, session_indices=[0], session_names=["batch-0000"],
        starts=[0], indices=indices, ids=[recipes[index]["id"] for index in indices],
        selected_sessions=1, selected_cases=CHUNK)
    need(whole["groups"][0]["session_indices"][0] == 0
         and whole["groups"][0]["indices"][:CHUNK] == selected["indices"]
         and recipes[12]["index"] == 12
         and recipes[12]["id"] == "typed-triangle-0012-rank-5-r5-legacy218-1"
         and len(selected["indices"]) == 16 and selected["indices"] == list(range(16)),
         "all sixteen original cases0..15, including the complete prehistory before case12")
    return dict(schema="heptatorch.scoped-main-typed-triangle.case12-complete-session-selection.v1",
        historical_original2492_partition=whole, selected=selected,
        whole_sha256=digest(whole), selected_sha256=digest(selected),
        actual_production_functions=2877,
        actual_production_source=dict(bytes=9367458,
            sha256="fbf4f7c377506a0955b6d92794b6587fceffa585b756cf1fbfcb718e27d4b1ab"),
        target_case_index=12, target_session_index=0,
        entire_original_session_preserved=True, numerical_recipe_changed=False,
        entire3104_reference_required=True, complete3104_native_qualification=False,
        original2492_failure_reclassified=False)


def selected_rows(observations, recipes, group):
    selection = select(recipes, group)["selected"]
    indices = set(selection["indices"])
    seen, selected = 0, 0
    for index, row in enumerate(observations):
        need(index < TOTAL and row["id"] == recipes[index]["id"],
             "consume every original observed row in the complete global input order")
        seen += 1
        if index in indices:
            selected += 1
            yield row
    need(seen == TOTAL and selected == selection["selected_cases"],
         "entire3104 reference EOF and every selected complete-session row")


def require_counts(counts, group, cases, sessions):
    selection = select(fixtures.cases(), group)["selected"]
    need(type(cases) is int and type(sessions) is int
         and cases == selection["selected_cases"] and sessions == selection["selected_sessions"]
         and cases == CHUNK * sessions,
         "exact complete selected native session and case counts")
    need(counts["backwards"] == 8 * cases and counts["new_typed_backwards"] == 6 * cases
         and counts["original221_backwards"] == 2 * cases and counts["lifetime_phases"] == 16 * cases
         and counts["clears"] == cases and counts["gradients_published"] == 2 * cases
         and counts["old_domain_refusals"] == 2 * cases
         and counts["original217_format_refusals"] == cases
         and counts["format_and_output_view_refusals"] == 15 * sessions
         and counts.get("actual_owner_byte_corruptions",0) == (102 if group == 0 else 0)
         and counts.get("observer_corruption_phases",0) == (2 if group == 0 else 0),
         "unchanged per-session numerical obligations and original global-index-zero byte controls")
    return dict(cases=cases, sessions=sessions, counts=dict(sorted(counts.items())))


def controls():
    recipes = fixtures.cases()
    whole = partition(recipes)
    proof = select(recipes, 0)
    refused = []
    for label,value in (("negative",-1),("high",1),("bool",True),("float",0.0)):
        try:
            select(recipes,value)
        except ValueError:
            refused.append(label)
        else:
            raise ValueError("invalid original-session selector accepted")
    for label,changed in (("missing",recipes[:-1]),("duplicate",recipes[:-1]+[recipes[0]]),
                          ("reordered",[recipes[1],recipes[0],*recipes[2:]])):
        try:
            partition(changed)
        except ValueError:
            refused.append(label)
        else:
            raise ValueError("altered original population accepted")
    rows = list(selected_rows((dict(id=row["id"]) for row in recipes), recipes, 0))
    need([row["id"] for row in rows] == proof["selected"]["ids"]
         and len(rows) == 16 and len(refused) == 7,
         "all original selection controls, exact16 global IDs and full3104 reference EOF")
    return dict(schema="heptatorch.scoped-main-typed-triangle.case12-session-source-controls.v1",
        complete_original_four_group_partition=whole, selected_complete_session=proof,
        rejected=refused, whole_reference_rows_consumed=TOTAL,
        source_only_synthetic_id_controls=True, actual_reference_substitution=False,
        native_executed=False, Torch_executed=False)
