#!/usr/bin/env python3
"""Complete activation1173 to canonical800 source protocol for original35."""
import hashlib
from pathlib import Path
import sys
import types

ROOT=Path(__file__).resolve().parents[3]
SOURCE='9e65a4c25fd460a340ff76867eb41c07ae8d00bc1a04f8c4c5bd77ad73d6fe36'
PROJECT='fa3cc56c3e8ca9e1feba882d4cdede3d91a377299bbaedaa4c455f81e50716a6'
CONTRACT='f37219bd7cb657f474692f99ba3ef1c103ceca7314653877a7fd2bcfc88668fc'
PROTOCOL='439b443e063b09914a054f33c696bf7c5be45e5edfd37d5ce53ea07ef4791e9c'

def verify(source,bind):
    assert sys.version_info[:2]==(3,12) and sys.flags.isolated and sys.flags.no_site
    assert sys.flags.dont_write_bytecode and not sys.flags.optimize and __debug__ and 'torch' not in sys.modules
    assert hashlib.sha256(source).hexdigest()==SOURCE
    def load(path,pin,name):
        raw=bind(path,pin);assert hashlib.sha256(raw).hexdigest()==pin
        m=types.ModuleType(name);m.__file__=str(path);sys.modules[name]=m
        exec(compile(raw,str(path),'exec',dont_inherit=True,optimize=0),m.__dict__);return m
    own=ROOT/'tools/current_runtime/integrated_activation1177_view_saved'
    bind(own/'source-contract.json',CONTRACT)
    project=load(own/'project.py',PROJECT,'original35_complete1173_project')
    protocol=load(ROOT/'tools/current_runtime/rrelu_f32_qualification_v1/source_protocol.py',
        PROTOCOL,'original35_complete1173_tuple_protocol')
    result=project.verify_source(source,bind=bind)
    return protocol.validate(result,SOURCE,1177)
