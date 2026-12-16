"""Admit both full common2662 cold builds around the unchanged Live32 population."""
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import sys
import archive

HERE=Path(__file__).resolve().parent
REPOSITORY=Path('/data/heptatorch-26f138-live32-common2662-source-v1/repository')
CURRENT=Path('/data/heptatorch-26f138-unified-sqrt-l9-2662-candidate01/source/tests/unified_sqrt_l9_original35_successor_v3')
ROOT=CURRENT.parents[2]
SOURCE='7297311e3b25100760c316b68fc5a7d5d0247bb0157f2239eac9ab0885165853'
IMAGE='631187656ed6e9cc1e592199cb1d3bfbb1020912a57a74de3919b4b92809d5de'
EXPECTED='c86c1ce1324a3ba4d39aade55c161b157aa3df47392c52a8fe7df6245fdfb93b'
FAMILY_SHA='95146f601c71cbba1cb1435de2b43111c789ed9ba2a7b203e2ca4a02f2b3b26e'

def load(path,name):
    spec=importlib.util.spec_from_file_location(name,path)
    module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
    return module

def bind_current(repository,inputs,build):
    archive.need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
                 'actual unoptimized isolated source and runtime reader')
    archive.need(Path(repository).resolve(strict=True)==REPOSITORY and
                 Path(build).resolve(strict=True)==ROOT/'paired-v1/native-first',
                 'the declared original source repository and exact common2662 first image')
    verifier=load(HERE/'verify_successor.py','live32_whole_original_source_inverse')
    inverse=verifier.verify()
    for path,pin in inverse['inputs'].items():inputs.read(Path(path),pin)
    inputs.read(CURRENT/'binding.py',dict(sha256='75b60dbabfe9f7c370d15d09e9860447950b691be6bf4c10a041177b3ea9bd78'))
    binding=load(CURRENT/'binding.py','live32_current2662_complete20_source_admission')
    observed=binding.Inputs()
    built,bodies=binding.bind_build(build,EXPECTED,observed)
    checked=built['complete_build_proof']
    archive.need(built['functions']==2662 and built['units_planned']==51 and
        built['source_sha256']==SOURCE and built['native_sha256']==IMAGE and
        built['actual_build_sha256']==EXPECTED and
        checked['status']=='PASS_COMPLETE_UNIFIED_SQRT_L9_BUILD_RECORD_RECHECK' and
        checked['complete_files_rechecked']==1891 and checked['complete_reports_rechecked']==9 and
        checked['counts']==dict(native_products=320,native_processes=104,coordinator_processes=4) and
        checked['source_inverse_regenerated'] is True and checked['native_executed'] is False,
        'fresh complete actual twenty-layer source inverse and complete cold-pair input/process/product census')
    for path,row in observed.records.items():
        inputs.read(Path(path),{key:row[key] for key in ('bytes','sha256')})
        archive.need(Path(path).stat().st_mode&0o7777==row['mode'],'all complete source/build input modes remain exact')
    top=inputs.json(ROOT/'paired-v1/report.json')
    archive.need(top['source']['sha256']==SOURCE and top['native_sha256']==IMAGE and top['functions']==2662
        and top['complete_products_identical'] is True and top['paired_artifacts']==160
        and top['builds']['native-first']['artifacts']==top['builds']['native-second']['artifacts'],
        'all160 products of both independent51-unit cold builds are identical')
    artifacts=top['builds']['native-first']['artifacts']
    for name,pin in artifacts.items():inputs.read(Path(build)/name,pin)
    archive.need(archive.identity(bodies['ua_family'])['sha256']==FAMILY_SHA,
                 'the entire unchanged family discriminator; no Owner word is masked')
    need_source=verifier.verify()
    archive.need(need_source==inverse and not observed.recheck(),'all gate and complete build inputs unchanged')
    args=sys.argv
    archive.need('--output' in args,'explicit actual native output')
    output=Path(args[args.index('--output')+1]).resolve(strict=True)
    before=output/'complete-build-before.json';after=output/'complete-build-after.json'
    record=before if not before.exists() else after
    archive.need(not record.exists(),'exactly the two original complete build admissions')
    raw=(json.dumps(dict(built=built,source_inverse=inverse,inputs=observed.records),sort_keys=True,indent=2)+'\n').encode()
    with record.open('xb') as stream:stream.write(raw)
    inputs.read(record,archive.identity(raw))
    if record==after:archive.need(archive.stable_read(before)==raw,'entire before/after twenty-layer build records identical')
    proof=dict(functions=2662,units=51,source_sha256=SOURCE,native_sha256=IMAGE,artifacts=artifacts,
        build_report=archive.identity(inputs.read(Path(build)/'build.json')),
        manifest=archive.identity(inputs.read(Path(build)/'manifest.json')),
        complete_paired_build_recheck=archive.identity(raw))
    full_inverse=dict(schema='heptatorch.unified2662.live32.complete20-cold-pair-admission.v1',
        complete_build_proof=checked,complete_original_source_inverse=inverse,
        all_actual_bound_build_inputs_rechecked=True,numerical_or_owner_comparison_predicates_changed=False,
        previous_image_qualification_transferred=False,full_pytorch_rewrite_complete=False)
    return proof,full_inverse,Path(build)/'heptatorch',top
