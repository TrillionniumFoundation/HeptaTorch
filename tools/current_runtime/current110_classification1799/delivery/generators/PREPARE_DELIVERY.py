#!/usr/bin/env python3
"""Assemble immutable source-only classification1799 CI delivery."""
import hashlib,importlib.util,json,shutil
from pathlib import Path
R=Path(__file__).resolve().parent;D=Path('/workspace/heptatorch-classification1799-delivery-v1')
def enc(v):return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def pin(v):return {'bytes':len(v),'sha256':hashlib.sha256(v).hexdigest()}
spec=importlib.util.spec_from_file_location('classification_delivery_relations',R/'PREPARE_NATIVE_ROUTE.recovered.py')
G=importlib.util.module_from_spec(spec);spec.loader.exec_module(G)
def main():
    D.mkdir(exist_ok=False);rows=[]
    def put(name,raw,target=None):
        p=D/name;p.parent.mkdir(parents=True,exist_ok=True)
        with p.open('xb')as f:f.write(raw)
        assert p.read_bytes()==raw
        row={'name':name,**pin(raw),'git_blob_sha':hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()}
        if target:row['install_target']=target
        rows.append(row)
    prod='tools/current_runtime/current110_classification1799/'
    for directory in('prepared-native','prepared-reference'):
        for p in sorted((R/directory).iterdir()):
            if p.is_file():put('controls/'+p.name,p.read_bytes(),None if p.name=='CORE_PREPARATION_REPORT.json'else prod+p.name)
    for p in sorted((R/'integration').iterdir()):
        if p.is_file():
            target=('.github/workflows/'+p.name if p.suffix=='.yml'else None if p.name=='LOCAL_INTEGRATION_REPORT.json'else prod+p.name)
            put('integration/'+p.name,p.read_bytes(),target)
    for n in('CHECK_CLASSIFICATION1799_ROUTE.py','CHECK_CLASSIFICATION1799_READBACK.py'):
        put('controls/'+n,(R/n).read_bytes(),prod+n)
    for n in('PREPARE_NATIVE_ROUTE.recovered.py','PREPARE_CLASSIFICATION1799_INTEGRATION.py','PREPARE_DELIVERY.py'):
        put('generators/'+n,(R/n).read_bytes())
    for n in('CURRENT_NATIVE_WORKFLOW.json','ci975/REFERENCE_WORKFLOW.yml'):
        put('original-workflows/'+Path(n).name,(R/'inputs'/n).read_bytes())
    put('actual/LOCAL_COMPLETE_NATIVE_CONTROLS.json',(R/'LOCAL_COMPLETE_NATIVE_CONTROLS.json').read_bytes())
    put('actual/LOCAL_READBACK_CONTROLS.json',Path('/tmp/heptatorch-classification1799-readback-check-v2/REPORT.json').read_bytes())
    put('actual/LOCAL_COMPLETE_REFERENCE_CONTROLS.json',(R/'local-reference-checks-v4/REPORT.json').read_bytes())
    put('historical-local-fixture/INITIAL_FAILURE.json',(R/'LOCAL_CHECKER_FIRST_FAILURE.json').read_bytes())
    old=(R/'CHECK_CLASSIFICATION1799_ROUTE.first-fixture.py').read_bytes();new=(R/'CHECK_CLASSIFICATION1799_ROUTE.py').read_bytes()
    e=G.Edit(old);e.one("producer_repo=Path(rows['repository/tests/r54_smallint_classify_v1/adapters.py']['path']).parents[2]",
        "producer_repo=Path(original_relation['original_complete_source_rows']['repository/tests/r54_smallint_classify_v1/adapters.py']['path']).parents[2]",
        'fixture selects the physically present source producer, never a future materialization path')
    assert e.raw==new;put('historical-local-fixture/CHECKER_FIXTURE_PATH_COMPLETE_INVERSE.json',enc(e.relation()))
    body_source=Path('/workspace/heptatorch-root-integer-classification-v2/actual-current-model-v1/CURRENT_COMPLETE_BINDINGS.json').read_bytes()
    put('original-source/CURRENT_COMPLETE_BINDINGS.json',body_source)
    readme='''# Complete three-classifier1799 same-job CI preparation

This independent workflow executes the original `isnan`, `isinf` and `isfinite`
contract: 731 original cases / 2,193 calls plus 1,068 additive cases / 3,204 calls.
It is separate from the logical_not975 gate. The current canonical HIA already
contains the corrected small integer implementation; this package changes no HIA,
canonical profile, client, toolchain, comparison threshold or numerical case.

## Installation

Install every file having `install_target` in INSTALLATION_MANIFEST.json with
its exact whole bytes. Other files are complete preparation and local evidence.
The only new trigger is a push changing `.github/workflows/current110-classification1799.yml`
on main, or its explicit workflow_dispatch. Root alone submits or launches it.
The workflow retains all ten Makefile includes and the full native checkout
inventory from exact head 53254ee97add2aa67d727801f0f57b9fa8057888.

It rebuilds the existing independent official CPython prefix and fixed eleven
wheels in the same live job, including the original 37 module checks, full wheel
members, RECORDs and installation proof. The existing 72 environment namespace
checks remain. Two original reference supervisors execute all 731 and 1,068
cases under their original 600 inner / 610 service seconds, 4 GiB and Nice19.
The reference factory reads all 92 original files from the existing fixed bank
`tools/current_runtime/r54_smallint_comparison_inputs_v1/prepared`; all remain
byte-identical. Its exact original transport is 863591 bytes / cd59482e5772cc80410aa4617c70dcb4d4eca63dcb00946a3703310dc6d61729.

The original current110 restore/source/toolchain/native/machine commands run
under their unchanged budgets. Their fresh native65 and machine64 must pass.
Then the new binder replays both full actual reference readers and all actual
environment/source provenance in the same head/run/attempt. It retains all 66
original comparison inputs and all original numerical/control functions.
Three complete explicit source-interface adaptations have full forward and
reverse evidence; the other seven checkpoint files remain exact. The generic
110/64/65/70 input and original 14-limit build checks still execute, as do the
full original startup-header model and complete 22 classification HIA bodies.

The final numerical service preserves 1200 seconds / 4 GiB / Nice19, the 120
second frame timeout, original 24 MiB allocation checks and 200 MiB output cap.
The complete 93 gradient cases, 36 protocol / 30 inherited / 21 allocation
refusals on the original side, and 144 protocol / 12 allocation / four recovery
controls on the additive side remain. No fake report, relocated __file__,
reduced population, prefilled native identity or historic qualification is used.

## Evidence and status

The initial local fixture used a future output path and was rejected before
runtime loading. Its failure and full one-edit checker correction are retained.
The final source checks actually passed 114 controls, including 73 refusals;
the independent full readback checks passed 55 controls, including 31 refusals.
The corrected reference preparation passed 44 controls, including 31 refusals.
These are local pure source/metadata fixtures, never Torch or native results.

Reference evidence keeps its original 256 MiB transport cap. A second always
artifact captures the complete native tree, source110, objects64, image, streams
and numerical results under its original 1 GiB transport envelope; the numerical
subtree remains limited to 200 MiB. Missing/invalid reports remain non-PASS.
The job scheduling envelope is 180 minutes; no individual execution limit grows.

The fresh reference and native CI have not run at delivery. Their qualification,
full SOURCE, original3043 and overall rewrite completion remain null. Any future
Owner-journal candidate requires its own explicit source/machine binding; this
package currently binds the fixed canonical110 admission and 22 exact bodies.
'''
    put('README.md',readme.encode(),prod+'README.md')
    plan={'schema':'heptatorch.classification1799.exact-same-job-installation.v1',
        'status':'PREPARED_NOT_EXECUTED','files':[r for r in rows if 'install_target'in r],
        'current_fixed_canonical_profile':{'bytes':21724,'sha256':'f7066be330237dbb7270c1acfca4f1d15fed6d295e01c46bbba353532d986431'},
        'actual_reference_qualification':None,'actual_native_qualification':None,'full_SOURCE_admission':None,'full3043_qualification':None}
    put('INSTALLATION_MANIFEST.json',enc(plan))
    (D/'LOCAL_DELIVERY_ROWS.json').write_bytes(enc({'files':rows,'files_count':len(rows),
        'bytes':sum(r['bytes']for r in rows),'install_targets':sum('install_target'in r for r in rows)}))
    print(json.dumps({'directory':str(D),'files':len(rows),'install_targets':len(plan['files']),'bytes':sum(r['bytes']for r in rows)},sort_keys=True))
if __name__=='__main__':main()
