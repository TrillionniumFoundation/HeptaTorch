#!/usr/bin/env python3
"""Seal complete release v1/v2 sources, actuals, withdrawn claims and independent reviews."""
import argparse
import importlib.util
import json
from pathlib import Path


def main():
    parser=argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument('--stage',type=Path,required=True)
    parser.add_argument('--archive',type=Path,required=True)
    parser.add_argument('--report',type=Path,required=True)
    a=parser.parse_args()
    package=Path(__file__).resolve().parent
    spec=importlib.util.spec_from_file_location('release_complete_capsule',package/'capsule.py')
    C=importlib.util.module_from_spec(spec);spec.loader.exec_module(C)
    roots={
        'root-v1':Path('/run/heptatorch-root-extent-release-v1'),
        'root-v2':Path('/run/heptatorch-root-extent-release-v2'),
        'independent-v1':Path('/run/heptatorch-release-independent-review-v1'),
        'independent-v2':Path('/run/heptatorch-release-independent-review-v2'),
        'retained-independent-v1-capsule':Path('/workspace/scratch/d5c0a953b5f8/HeptaTorch-release-independent-review-v1'),
    }
    C.need(not a.stage.exists(),'fresh complete release evidence stage')
    a.stage.mkdir(parents=True)
    copied=[];counts={}
    for prefix,root in roots.items():
        root=root.resolve(strict=True);count=0
        for source in sorted(root.rglob('*')):
            C.need(not source.is_symlink(),'no links in original release closure')
            if source.is_dir():continue
            raw,original=C.read(source)
            target=a.stage/prefix/source.relative_to(root)
            C.save(target,raw,original['mode'])
            copied.append(dict(path=target.relative_to(a.stage).as_posix(),actual_original=original,
                               publication_copy=C.read(target)[1]))
            count+=1
        counts[prefix]=count
    C.need(counts=={'root-v1':129,'root-v2':85,'independent-v1':193,'independent-v2':147,
                    'retained-independent-v1-capsule':5},'complete frozen release original populations')
    for row in copied:
        C.need(C.read(row['actual_original']['original_path'])[1]==row['actual_original'],
               'every actual original unchanged through complete staging')
    C.save(a.stage/'producer/seal_inputs.executed.py',C.read(Path(__file__).resolve())[0])
    C.save(a.stage/'producer/capsule.executed.py',C.read(package/'capsule.py')[0])
    C.save(a.stage/'selection-ledger.json',C.enc(dict(
        status='PASS_COMPLETE_RELEASE_ORIGINALS_AND_EXACT_PUBLICATION_COPY_IDENTITIES',
        roots={k:str(v)for k,v in roots.items()},populations=counts,copied=copied,
        all_actual_original_physical_identities_unchanged=True,
        v1_complete_domain_claim_withdrawn=True,v2_conditional_only=True,
        original_physical_qualification_transferred=False,source33_admitted=False)))
    archive=C.pack(a.stage,a.archive,'COMPLETE_RELEASE_V1_V2_AND_INDEPENDENT_REVIEW_ORIGINALS')
    for row in copied:
        C.need(C.read(row['actual_original']['original_path'])[1]==row['actual_original'],
               'all original bytes and physical identities unchanged through archive readback')
    result=dict(status='PASS_COMPLETE_RELEASE_CLOSURE_SEALED_AND_ALL_ORIGINALS_UNCHANGED',
        archive=archive,original_populations=counts,all_actual_originals_unchanged=True,
        v1_complete_domain_claim_withdrawn=True,native_executed=False,Torch_executed=False,
        source33_admitted=False,whole_original35_qualified=False,global_memory_induction_complete=False)
    C.save(a.report,C.enc(result))
    print(json.dumps(dict(status=result['status'],archive=archive['archive'],
                         logical_files=archive['logical_files'],logical_bytes=archive['logical_bytes'])))


if __name__=='__main__':main()
