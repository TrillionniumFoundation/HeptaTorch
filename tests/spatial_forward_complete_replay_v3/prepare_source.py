#!/usr/bin/env python3
"""Freeze the spatial custody correction and retain the complete original reader."""
import ast
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
OUT = ROOT / 'spatial_forward_complete_replay_v3'
SOURCE = ROOT / 'forward_families_exact2504_v2/read.py'

def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())

def encoded(value):
    return (json.dumps(value, sort_keys=True, indent=2) + '\n').encode()

def main():
    original = SOURCE.read_bytes()
    edits = [
        dict(before="profile,driver,_,proof=entry.install(args.admission_config);cfg=profile.config;family=cfg['family'];inputs=driver.Inputs();attempts=[]",
             after="profile,driver,_,proof=entry.install(args.admission_config);cfg=profile.config;family=cfg['family'];inputs=driver.Inputs();attempts=[]\n    entry.need(family=='spatial_forward' and proof['cases']==344 and proof['sessions']==347,'only original spatial344 replay correction')\n    correction=CORRECTION_BINDING(inputs,records,profile)", count=1),
        dict(before="schema='heptatorch.forward-families-exact2504.complete-physical-replay.v1'",
             after="schema='heptatorch.spatial-forward-exact2504.complete-physical-replay.v3',source_correction=correction", count=1),
        dict(before="and fixed['report_sha256']==report['reference_sha256'] and fixed['custody']==report['reference_custody'],",
             after="and fixed['report_sha256']==report['reference_sha256'] and 'reference_custody' not in report\n            and fixed['custody']['original_eleven_checks_recomputed_from_raw_inputs'] is True\n            and fixed['custody']['full_installation_provenance_verified'] is True,", count=1),
        dict(before="inputs.recheck();entry.need(not attempts and 'torch' not in sys.modules,'pure reader executes no native code or Torch')",
             after="complete_build_after=admission.recheck(profile.paired,profile.source_package)\n        entry.need(complete_build_after==profile.complete,'complete actual build and all sources unchanged after spatial replay')\n        inputs.recheck();entry.need(not attempts and 'torch' not in sys.modules,'pure reader executes no native code or Torch')", count=1),
        dict(before="numerical_qualification=not failures,original_status=report['status'],original_failures=failures,",
             after="numerical_qualification=not failures,original_status=report['status'],original_failures=failures,\n            independently_recomputed_reference_custody=fixed['custody'],complete_build_after=complete_build_after,", count=1),
    ]
    derived = original
    for edit in edits:
        before, after = edit['before'].encode(), edit['after'].encode()
        assert derived.count(before) == edit['count'] and after not in derived
        derived = derived.replace(before, after)
    inverse = derived
    for edit in reversed(edits):
        before, after = edit['before'].encode(), edit['after'].encode()
        assert inverse.count(after) == edit['count']
        inverse = inverse.replace(after, before)
    assert inverse == original
    ast.parse(derived)
    specification = encoded(dict(schema='heptatorch.spatial-replay-custody-correction.v3',
        original=identity(original), derived=identity(derived), edits=edits,
        complete_original_inverse=True, original_normalized_custody_reader_unchanged=True,
        original_native_observation_unchanged=True, original_numerical_predicates_unchanged=True,
        original_failure_retained="KeyError('reference_custody')"))
    wrapper = '''#!/usr/bin/env python3
"""Replay original spatial344 records with their actual original custody schema."""
import ast, hashlib, json, stat, sys
from pathlib import Path

HERE=Path(__file__).resolve().parent
PACKAGE=Path('/data/heptatorch-26f138-forward-families-exact2504-v2/repository/tests/forward_families_exact2504_v2')
ORIGINAL_SHA='@ORIGINAL_SHA@'
EDITS_SHA='@EDITS_SHA@'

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
'''.replace('@ORIGINAL_SHA@', identity(original)['sha256']).replace('@EDITS_SHA@', identity(specification)['sha256']).encode()
    ast.parse(wrapper)
    readme = b'''# Complete spatial344 replay correction

The exact2504 v2 native execution passed all 344 original spatial cases and 347
sessions. Its subsequent independent reader failed with
`KeyError('reference_custody')`: the original spatial native report does not
serialize that convenience field. Its original reference producer and complete
raw custody inputs do retain the necessary evidence.

This separately versioned reader preserves the whole original v2 reader and a
counted, reversible five-site correction. It uses the unchanged original
reference reader to recompute all eleven provenance checks, verifies the exact
original native/reference identities, retains the entire reconstructed custody
proof, and runs every original numeric, gradient, packet, Owner, OOM/recovery
and whole-record replay predicate. It also repeats the complete actual paired
build read at the end. It launches neither native code nor Torch.

The original native records, failed pure report, failed suite report, actual
reference parent, population and numerical predicates remain unchanged. A
successful later replay is a new report, not a replacement of either failure.
This source publication does not itself claim successful replay or full
PyTorch compatibility. The exact current executable is fixed by the v2
admission package. Use the original v2 spatial admission-config and native
records with a fresh output directory.
'''
    OUT.mkdir(exist_ok=False)
    for name, raw in [('basis-read.py', original), ('source-inverse.json', specification), ('read.py', wrapper), ('README.md', readme)]:
        (OUT/name).write_bytes(raw)
    print(json.dumps(dict(status='PASS_COMPLETE_ORIGINAL_READER_INVERSE', original=identity(original),
        derived=identity(derived), files=4, edits=len(edits))))

if __name__=='__main__':main()
