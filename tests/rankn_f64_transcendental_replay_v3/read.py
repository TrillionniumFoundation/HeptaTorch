#!/usr/bin/env python3
"""Pure replay of the frozen full285 execution with exact initialization-Owner admission."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import sys
HERE=Path(__file__).resolve().parent
ORIGINAL_SHA='f16bd2c015a40a59c92b787eb276502ef4ea65a03ceafaf7301e43b29eabba0e'

def main():
    parser=argparse.ArgumentParser(add_help=False,allow_abbrev=False)
    parser.add_argument('--original-reader',type=Path,required=True)
    args,rest=parser.parse_known_args()
    path=args.original_reader.resolve(strict=True);raw=path.read_bytes()
    if hashlib.sha256(raw).hexdigest()!=ORIGINAL_SHA or raw!=(HERE/'basis-read.py').read_bytes():
        raise ValueError('whole immutable full285 v2 reader')
    specraw=(HERE/'derivation.json').read_bytes();plan=json.loads(specraw);body=raw.decode()
    for edit in plan['edits']:
        if body.count(edit['before'])!=edit['count'] or edit['after'] in body:
            raise ValueError('exact counted initialization reader adaptation')
        body=body.replace(edit['before'],edit['after'])
    inverse=body
    for edit in reversed(plan['edits']):
        if inverse.count(edit['after'])!=edit['count']:raise ValueError('whole original reader inverse count')
        inverse=inverse.replace(edit['after'],edit['before'])
    if inverse.encode()!=raw or hashlib.sha256(body.encode()).hexdigest()!=plan['derived_sha256']:
        raise ValueError('entire original reader restored by inverse')
    source=HERE/'initial_owner.py';module_spec=importlib.util.spec_from_file_location('rankn_exact_initial_owner',source)
    initial=importlib.util.module_from_spec(module_spec);module_spec.loader.exec_module(initial)
    sources={str(p):p.read_bytes() for p in sorted(HERE.iterdir()) if p.is_file()}
    observations=[]
    def adapt(original,inputs,records):
        for name,content in sources.items():
            if inputs.bind(name)!=content:raise ValueError('every complete versioned reader source unchanged')
        failed=json.loads(inputs.bind(records.parent/'pure/report.json'))
        if failed['status']!='FAIL' or failed['error']['message']!='all original observations consumed':
            raise ValueError('whole original failed pure report retained')
        proxy,rows=initial.adapt(original);observations.append(rows);return proxy
    def complete(inputs):
        if len(observations)!=1 or len(observations[0])!=351 or len({r['session'] for r in observations[0]})!=351:
            raise ValueError('exactly one initial empty Owner per65 baseline,285 case and1 control session')
        for name,content in sources.items():
            if inputs.bind(name)!=content:raise ValueError('full successor reader source stable after replay')
        if path.read_bytes()!=raw or (HERE/'derivation.json').read_bytes()!=specraw:
            raise ValueError('original reader and complete inverse unchanged')
        return dict(status='PASS_EXACT351_PREINITIALIZATION_EMPTY_OWNERS',observations=observations[0],
            all_later_owner_calls_use_whole_original_reader=True,complete_original_reader_inverse=True,
            original_reader_sha256=ORIGINAL_SHA,derived_reader_sha256=plan['derived_sha256'],
            original_pure_failure_retained=True,original_native_records_modified=False)
    namespace=dict(__name__='rankn_full285_complete_initialization_reader',__file__=str(path),
        adapt_initial_owner=adapt,complete_initial_owners=complete)
    exec(compile(body,str(path),'exec'),namespace)
    sys.argv=[str(path),*rest]
    return namespace['main']()

if __name__=='__main__':raise SystemExit(main())
