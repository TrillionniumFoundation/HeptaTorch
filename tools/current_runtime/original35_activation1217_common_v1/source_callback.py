#!/usr/bin/env python3
"""Complete activation1173 to canonical800 source protocol for original35."""
import hashlib
from pathlib import Path
import sys
import types

ROOT=Path(__file__).resolve().parents[3]
SOURCE='00c1e41e006c12cd4807a5513a0a2e50f0e5030bcf22a095f4ca736c2c11b084'
PROJECT='7867c67d06d1d57e087254cdfaca59b6f85b72eeb3e1e720dfb4ec4d6c09b219'
CONTRACT='abd85099b8e8a64f6b65a91c7a90de70f5ec0c1f21687d0ada6b5f34efc43ce9'
PROTOCOL='439b443e063b09914a054f33c696bf7c5be45e5edfd37d5ce53ea07ef4791e9c'

def verify(source,bind):
    assert sys.version_info[:2]==(3,12) and sys.flags.isolated and sys.flags.no_site
    assert sys.flags.dont_write_bytecode and not sys.flags.optimize and __debug__ and 'torch' not in sys.modules
    assert hashlib.sha256(source).hexdigest()==SOURCE
    def load(path,pin,name):
        raw=bind(path,pin);assert hashlib.sha256(raw).hexdigest()==pin
        m=types.ModuleType(name);m.__file__=str(path);sys.modules[name]=m
        exec(compile(raw,str(path),'exec',dont_inherit=True,optimize=0),m.__dict__);return m
    own=ROOT/'tools/current_runtime/integrated_activation1217_common_inputs_v2'
    bind(own/'source-contract.json',CONTRACT)
    project=load(own/'project.py',PROJECT,'original35_complete1173_project')
    protocol=load(Path(__file__).resolve().parent/'source_protocol.py',
        PROTOCOL,'original35_complete1173_tuple_protocol')
    adapter=load(Path(__file__).resolve().parent/'common_protocol.py',
        'bf6642c5bac104b5633706da09491ec40bb3c7278112c116a6c8f4876d1d1ea0','original35_common_actual_proof_alias')
    result=project.verify_source(source,bind=bind)
    return adapter.validate(result,SOURCE,1217)
