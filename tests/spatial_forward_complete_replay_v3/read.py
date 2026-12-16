#!/usr/bin/env python3
"""Replay original spatial344 records with their actual original custody schema."""
import ast, hashlib, json, stat, sys
from pathlib import Path

HERE=Path(__file__).resolve().parent
PACKAGE=Path('/data/heptatorch-26f138-forward-families-exact2504-v2/repository/tests/forward_families_exact2504_v2')
ORIGINAL_SHA='b84f6dc006445473f235739c2d16bdd973e3e4b4a30421678193e6913d2d33ac'
EDITS_SHA='48f87f49818f22ee95e68c83dec1ab134edd09f25f2cd40d515d1af5496eaf25'

def need(value,message):
    if not value:raise ValueError(message)

def identity(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())

def stable(path):
    a=path.lstat();need(stat.S_ISREG(a.st_mode) and not path.is_symlink(),'ordinary complete replay source')
    raw=path.read_bytes();b=path.lstat()
    fields=lambda x:(x.st_dev,x.st_ino,x.st_mode,x.st_nlink,x.st_size,x.st_mtime_ns,x.st_ctime_ns)
    need(fields(a)==fields(b) and len(raw)==a.st_size,'whole stable replay source')
    return raw

def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'all isolated original predicates enabled')
    basis=stable(HERE/'basis-read.py');spec_raw=stable(HERE/'source-inverse.json')
    need(identity(basis)['sha256']==ORIGINAL_SHA and stable(PACKAGE/'read.py')==basis,'entire frozen original v2 reader')
    need(identity(spec_raw)['sha256']==EDITS_SHA,'complete fixed source correction')
    spec=json.loads(spec_raw);need(spec['original']==identity(basis),'whole original reader identity')
    source=basis
    for edit in spec['edits']:
        before,after=edit['before'].encode(),edit['after'].encode()
        need(source.count(before)==edit['count'] and after not in source,'complete counted reader change')
        source=source.replace(before,after)
    inverse=source
    for edit in reversed(spec['edits']):
        before,after=edit['before'].encode(),edit['after'].encode()
        need(inverse.count(after)==edit['count'],'complete inverse count');inverse=inverse.replace(after,before)
    need(inverse==basis and identity(source)==spec['derived'],'whole original reader recovered exactly')
    ast.parse(source)
    source_bytes={str(path):stable(path) for path in (HERE/'read.py',HERE/'basis-read.py',HERE/'source-inverse.json',PACKAGE/'read.py')}
    def bind_correction(inputs,records,profile):
        for path,raw in source_bytes.items():need(inputs.bind(path,identity(raw)['sha256'])==raw,'complete actual correction source')
        need(profile.repository==PACKAGE.parents[1] and records==Path(profile.config['execution_directory'])/'native',
             'exact original v2 native records and actual reference parent')
        original_pure=json.loads(inputs.bind(records.parent/'pure/report.json'))
        original_suite=json.loads(inputs.bind(records.parent/'report.json'))
        need(original_pure['status']=='FAIL' and original_pure['error']=="KeyError('reference_custody')"
             and original_pure['family']=='spatial_forward' and original_pure['all_inputs_unchanged'] is True,
             'original v2 reader failure retained byte for byte')
        need(original_suite['status']=='FAIL' and original_suite['error']['message']=='complete original independent physical replay'
             and original_suite['family']=='spatial_forward' and original_suite['cases']==344,
             'original actual suite failure remains a failure')
        return dict(original_reader=identity(basis),derived_reader=identity(source),complete_original_inverse=True,
             original_pure_report=identity(inputs.bind(records.parent/'pure/report.json')),
             original_suite_report=identity(inputs.bind(records.parent/'report.json')),
             original_failure_reclassified=False,actual_reference_parent_changed=False,
             actual_source_inputs={path:identity(raw) for path,raw in source_bytes.items()},
             correction='The original spatial native producer does not serialize reference_custody. The unchanged original reference reader recomputes all eleven checks from raw actual inputs; this successor retains that entire recomputed proof.')
    namespace=dict(__name__='heptatorch_spatial_complete_replay_v3',__file__=str(PACKAGE/'read.py'),CORRECTION_BINDING=bind_correction)
    exec(compile(source,str(HERE/'derived-read.py'),'exec'),namespace)
    return namespace['main']()

if __name__=='__main__':raise SystemExit(main())
