#!/usr/bin/env python3
"""Recover every complete frozen GELU producer and pure-reader file exactly."""
import importlib.util
import json
from pathlib import Path


def verify(here, root=None):
    here=Path(here)
    def load(name):
        path=here/(name+'.py')
        spec=importlib.util.spec_from_file_location('celu_supplement_inverse_'+name,path)
        module=importlib.util.module_from_spec(spec)
        exec(compile(path.read_bytes(),str(path),'exec',dont_inherit=True,optimize=0),module.__dict__)
        return module
    core=load('framework_controls')
    correction=load('binding_correction').verify()
    record=json.loads((here/'native-framework-derivation.json').read_bytes())
    core.need(record['schema']=='heptatorch.celu-lifecycle-resources.native-framework-inverse.v1','one complete native framework inverse')
    core.need(set(record['files'])=={'qualify.py','read_record.py','project.py','frozen_reference.py'},
              'all four complete original observer/admission files')
    sources,rows={},[]
    for name,row in record['files'].items():
        path=here/name;old=here/row['template']
        raw,original=path.read_bytes(),old.read_bytes()
        core.reverse(raw,row,original)
        sources[path.resolve()]=raw;sources[old.resolve()]=original
        if root is not None:
            tracked=Path(root)/row['original_repository_path']
            core.need(tracked.read_bytes()==original,'complete original published native framework source')
            sources[tracked.resolve()]=original
        rows.append(dict(file=name,original_sha256=core.sha(original),derived_sha256=core.sha(raw),complete_inverse=True))
    old=core.bodies((here/'templates/read_record.py').read_bytes())
    actual=core.bodies((here/'read_record.py').read_bytes())
    for name in ('verify_resource_limits','census','need','sha','load','dump'):
        core.need(actual[name]==old[name],'original complete pure physical/OS helper: '+name)
    for name in ('native-framework-derivation.json','native_framework_controls.py','binding_correction.py'):
        sources[(here/name).resolve()]=(here/name).read_bytes()
    return sources,dict(status='PASS_COMPLETE_NATIVE_FRAMEWORK_INVERSES_ONLY',files=rows,
        binding_correction=correction,original_resource_OS_budget_predicate_byte_identical=True,
        native_execution_performed=False,Torch_executed=False)
