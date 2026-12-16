"""Bind resource status 3 to the whole actual compiled HIA allocation owner."""
import hashlib
from pathlib import Path
import re

PIN=dict(bytes=19708,sha256='eaa78a22dd04e10a534c02257a8f196e3bc6f721b86e6cd41fbea1f09f0bee1e')
FUNCTIONS={
    'make_trial':dict(bytes=1214,sha256='ef9304b5e6f8909aa9a9f38bb86db4a001bdac39630cc3c601b75fae501b0643'),
    'step_impl':dict(bytes=5953,sha256='1dd757c7267dd9e88233a00ab4761592acfef568893175225bffd99682f89171'),
    'tensor_step':dict(bytes=1069,sha256='b49b1976bcef58e247e3c65673fcc224ff082c24a0e01336ab5680bb98a2dc4f')}


def identity(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())


def verify(build_report):
    source=Path(build_report).resolve().parent/'source/units/owners.hepta'
    raw=source.read_bytes()
    if identity(raw)!=PIN:raise ValueError('complete compiled HIA allocation Owner')
    bodies={}
    for name,pin in FUNCTIONS.items():
        matches=re.findall(r'^fn '+re.escape(name)+r'\(.*?^end\n',raw.decode(),re.M|re.S)
        if len(matches)!=1 or identity(matches[0].encode())!=pin:
            raise ValueError('whole exact allocation function '+name)
        bodies[name]=matches[0]
    checks={
        'allocation_failure_returns_3':'failed:u64 = const() {"value":3}\n  ret(s0,t0,failed)' in bodies['make_trial'],
        'capacity_growth_status_is_3':'space10:u64 = const() {"value":3}\n  allocation10:bool = compare.eq(status10,space10)' in bodies['step_impl'],
        'growth_retry_discards_trial':'_ = owner.drop(trial11)' in bodies['step_impl'],
        'failed_growth_preserves_original':'ret(originalf,resultf)' in bodies['step_impl'],
        'scratch_allocation_failure_returns_3':'error2:u64 = const() {"value":3}' in bodies['tensor_step']}
    if not all(checks.values()):raise ValueError('exact existing allocation status and ownership contract')
    return dict(source=str(source),whole_source=PIN,whole_functions=FUNCTIONS,checks=checks,
        expected_native_allocation_status=3,source_modified=False,allocation_site_instrumented=False)
