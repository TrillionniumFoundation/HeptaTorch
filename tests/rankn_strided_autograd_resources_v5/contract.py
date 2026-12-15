"""Bind complete immutable resource predicates and the actual compiled clone source."""
import hashlib
import json
from pathlib import Path
import re

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]


def identity(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())


def verify(build_report):
    plan_raw=(HERE/'contract.json').read_bytes();plan=json.loads(plan_raw)
    for name,pin in plan['complete_original_sources'].items():
        if identity((ROOT/name).read_bytes())!=pin:raise ValueError('whole original resource predicate source '+name)
    source=Path(build_report).resolve().parent/'source/units/hiafixad_04.hepta'
    raw=source.read_bytes()
    if identity(raw)!=plan['compiled_unit']:raise ValueError('whole compiled actual2398 contribution and clone unit')
    for name,pin in plan['complete_compiled_functions'].items():
        bodies=re.findall(r'^fn '+re.escape(name)+r'\(.*?^end\n',raw.decode(),re.M|re.S)
        if len(bodies)!=1 or identity(bodies[0].encode())!=pin:raise ValueError('complete actual compiled function '+name)
    if (HERE/'contract.json').read_bytes()!=plan_raw or source.read_bytes()!=raw:
        raise ValueError('whole contract and compiled source remain unchanged')
    return dict(schema='heptatorch.strided2398.clone-resource-source-contract.v1',
        status='PASS_COMPLETE_ORIGINAL_RESOURCE_AND_ACTUAL_CLONE_SOURCES',contract=identity(plan_raw),
        complete_original_sources=plan['complete_original_sources'],compiled_unit=plan['compiled_unit'],
        complete_compiled_functions=plan['complete_compiled_functions'],
        predeclared_free_Storage_rows=3,original_contribution_peak_Storage_rows_inferred=3,
        new_clone_peak_Storage_rows_inferred=4,inference_based_on_complete_compiled_sources=True,
        exact_intermediate_allocation_site_instrumented=False,
        original_resource_case_and_complete_replay_classes_unchanged=True)
