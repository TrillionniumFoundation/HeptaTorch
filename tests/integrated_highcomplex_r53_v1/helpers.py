"""Pinned custody helpers for the unchanged six-case regression probe."""
import hashlib, json, types
from pathlib import Path
HERE = Path(__file__).resolve().parent
REPOSITORY = HERE.parents[1]
FROZEN_SHA = 'd20c66ce3044dd757fde3433bfc8ec871cb3b72e52595eeb74f3b5a7243902be'
PROBE = 'tests/page_cursor_native_r53_v1/probe_grad_clear.py'
SUPPORT = 'tests/page_cursor_native_r53_v1/run.py'
COMMON = 'tests/integrated_compat_r53_v1/common.py'
def pin(raw):
    return {'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest()}
def need(ok, message):
    if not ok: raise ValueError(message)
def module(name,path,raw):
    result=types.ModuleType(name);result.__file__=str(path)
    exec(compile(raw,str(path),'exec'),result.__dict__)
    return result
def inputs():
    raw=(HERE/'FROZEN_TESTS.json').read_bytes()
    need(pin(raw)['sha256']==FROZEN_SHA,'fixed complete regression plan')
    plan=json.loads(raw)
    sources={name:(REPOSITORY/name).read_bytes() for name in plan['files']}
    need({name:pin(value) for name,value in sources.items()}==plan['files'],
         'all original regression source pins')
    common=module('highcomplex_frozen_common',REPOSITORY/COMMON,sources[COMMON])
    return plan,sources,common
