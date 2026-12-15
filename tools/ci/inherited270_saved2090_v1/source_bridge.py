#!/usr/bin/env python3
"""Whole800 -> successful2044 -> independent2090 HIA source ancestry.

Only complete source identities and declarations are established here. The
original270 numeric, rejection, Owner and official predicates still must run.
"""
import hashlib
import importlib.util
import json
from pathlib import Path
import sys

HERE=Path(__file__).resolve().parent
OLD='tests/successor2044_inherited_v1'
LINEAGE=dict(bytes=6199,sha256='302f857d5b1fadc17ed6d7632f4469ead4ebecef27ec37e42f715f734d549632',git_blob_sha1='778a9c28ad9fb626d9c569b8fbd3f38f6e357ee1')
ANCESTOR=dict(bytes=7323,sha256='c12a8717c1e01fed68379eafc34cf5aa5e253b0fb5e2a854ba08e8ce8172b96f',git_blob_sha1='fa1bd76f7262984d62e6926c17daaf83d7c584ce')
POLICY=dict(bytes=383738,sha256='546c93c8e38218e0196481927743ba67905c3e4c3160f954dbba53e1d25b36f7',git_blob_sha1='69110c43f6aff9d62dc54e0bf91d2d1b1b5ce32d')
SOURCE=dict(bytes=6586178,sha256='aa030e1fb2bdc341884dc773b2fa417aa162390ad5729e0607bf8244da5f81df',git_blob_sha1='f2cd1aca73386a500e13656e6d0cb3c2eb06046a')

def need(ok,rule):
    if not ok:raise AssertionError(rule)

def pin(raw):
    return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),
        git_blob_sha1=hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest())

def checked(path,expected,bind):
    raw=bind(Path(path),expected['sha256'])
    need(pin(raw)=={k:expected[k]for k in ('bytes','sha256','git_blob_sha1')},
         'entire exact ancestor input '+str(path))
    return raw

def module(path,name,expected,bind):
    raw=checked(path,expected,bind)
    spec=importlib.util.spec_from_file_location(name,path)
    value=importlib.util.module_from_spec(spec);sys.modules[name]=value
    exec(compile(raw,str(path),'exec',dont_inherit=True,optimize=0),value.__dict__)
    return value

def verify(repository,bind):
    repository=Path(repository).resolve(strict=True)
    need(HERE.parents[2]==repository,'real independent270 helper location')
    lineage=module(repository/OLD/'lineage.py','inherited270_complete800_2044_ancestor',LINEAGE,bind)
    ancestor=module(HERE/'ancestor_bridge.py','inherited270_complete2044_2090_ancestor',ANCESTOR,bind)
    parent=checked(repository/ancestor.PARENT,ancestor.PARENT_PIN,bind)
    candidate=checked(repository/ancestor.CANDIDATE,SOURCE,bind)
    original=checked(repository/'tools/current_runtime/source/runtime.hepta',lineage.BEFORE,bind)
    proof800,bodies2044=lineage.verify(parent,bind)
    proof2090,bodies=ancestor.verify(parent,candidate,json.loads(checked(HERE/'source-policy.json',POLICY,bind)))
    prefix,names,original_bodies=lineage.functions(original)
    _,candidate_order,candidate_bodies,_,_=ancestor.split(candidate)
    need(len(names)==800 and len(bodies2044)==2044 and len(bodies)==len(candidate_order)==2090
         and bodies==candidate_bodies and all(name in bodies for name in names),
         'all complete original800 names and current2090 whole bodies')
    rows=[]
    for name in names:
        before,after=original_bodies[name],bodies[name]
        need(lineage.declaration(before)==lineage.declaration(after),
             'entire original argument/result/effect ABI '+name)
        rows.append(dict(name=name,before=pin(before),after=pin(after),
            ABI=lineage.declaration(after),unchanged=before==after))
    initializers=lineage.OWNER_INITIALIZERS
    need(all(original_bodies[name]==bodies2044[name]==bodies[name]for name in initializers),
         'whole tensor and backing Owner initializer/header bodies unchanged through both ancestors')
    need(proof800['complete_two_way_source_bytes']
         and proof2090['original_whole_source_inverse']
         and proof2090['candidate_whole_source_forward'],
         'both full source inverses are independent complete-byte checks')
    return dict(schema='heptatorch.inherited270.saved2090.whole-source-ancestry.v1',
        status='PASS_SOURCE_RELATION_ONLY',original800=proof800,
        complete2044_to2090=proof2090,source=SOURCE,functions=2090,
        original800_declarations=rows,unchanged_owner_initializers=initializers,
        inherited_group='base270',cases=270,frames=284,native_sessions=270,refusal_pairs=14,
        all_original_numeric_rejection_and_Owner_predicates_require_new_execution=True,
        actual_original270=None,all35_groups_qualified=False,F64_view1124_qualified=False,
        default_runtime_changed=False,old_numeric_qualification_transferred=False,
        original_public_state283='OPEN_UNCHANGED'),bodies
