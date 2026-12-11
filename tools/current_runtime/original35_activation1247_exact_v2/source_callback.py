#!/usr/bin/env python3
"""Complete activation1173 to canonical800 source protocol for original35."""
import hashlib
from pathlib import Path
import sys
import types

ROOT=Path(__file__).resolve().parents[3]
SOURCE='241f48b003ea97309cb8e7747b834c42099999ad2f6fd95500868a9b13e036e6'
PROJECT='7eef8e432ae04f0907de12a750afe4f16e1859f3f32757ec3007de9d89a6536a'
CONTRACT='03386b40ba681a7387c1f3cbb2fa8766c79f1ac87b7e3d1199bfd3d7e62baa99'
PROTOCOL='439b443e063b09914a054f33c696bf7c5be45e5edfd37d5ce53ea07ef4791e9c'

def verify(source,bind):
    assert sys.version_info[:2]==(3,12) and sys.flags.isolated and sys.flags.no_site
    assert sys.flags.dont_write_bytecode and not sys.flags.optimize and __debug__ and 'torch' not in sys.modules
    assert hashlib.sha256(source).hexdigest()==SOURCE
    def load(path,pin,name):
        raw=bind(path,pin);assert hashlib.sha256(raw).hexdigest()==pin
        m=types.ModuleType(name);m.__file__=str(path);sys.modules[name]=m
        exec(compile(raw,str(path),'exec',dont_inherit=True,optimize=0),m.__dict__);return m
    own=ROOT/'tools/current_runtime/softmax_exact1247_source_protocol_bridge_v2'
    bind(own/'source-contract.json',CONTRACT)
    project=load(own/'project.py',PROJECT,'original35_complete1173_project')
    protocol=load(Path(__file__).resolve().parent/'source_protocol.py',
        PROTOCOL,'original35_complete1173_tuple_protocol')
    # Both explicit aliases already come from the fixed SOURCE9794 bridge.
    result=project.verify_source(source,bind=bind)
    return protocol.validate(result,SOURCE,1247)
