#!/usr/bin/env python3
"""Preserve every new portable-release execution record and all materialization coverage."""
import argparse
import importlib.util
import json
from pathlib import Path


def main():
    p=argparse.ArgumentParser(description=__doc__,allow_abbrev=False)
    p.add_argument('--recovery',type=Path,required=True)
    p.add_argument('--controller',type=Path,required=True)
    p.add_argument('--stage',type=Path,required=True)
    p.add_argument('--archive',type=Path,required=True)
    p.add_argument('--report',type=Path,required=True)
    a=p.parse_args();package=Path(__file__).resolve().parent
    s=importlib.util.spec_from_file_location('release_portable_capsule',package/'capsule.py')
    C=importlib.util.module_from_spec(s);s.loader.exec_module(C)
    a.recovery,a.controller=a.recovery.resolve(strict=True),a.controller.resolve(strict=True)
    C.need(not a.stage.exists(),'fresh portable review stage');a.stage.mkdir(parents=True)
    copied=[];materialized=[]
    for prefix,root in [('recovery',a.recovery),('outer-controller',a.controller)]:
        for source in sorted(root.rglob('*')):
            C.need(not source.is_symlink(),'ordinary complete portable execution tree')
            if source.is_dir():continue
            raw,original=C.read(source);relative=source.relative_to(root).as_posix()
            if prefix=='recovery'and relative.split('/')[0]in('restored','transport'):
                materialized.append(dict(path=relative,original=original));continue
            target=a.stage/prefix/relative;C.save(target,raw,original['mode'])
            copied.append(dict(path=target.relative_to(a.stage).as_posix(),actual_original=original,
                               publication_copy=C.read(target)[1]))
    result=json.loads(C.read(a.recovery/'report.json')[0])
    C.need(result['status']=='PASS_COMPLETE_RELEASE_RESTORATION_AND_FRESH_CORRECTED_MODEL_REPLAY'
           and result['logical_originals_restored']==562,'complete actual portable release recovery')
    ledger=json.loads(C.read(a.recovery/'ledgers/complete-originals.json')[0])
    lookup={r['restored_path']:r for r in ledger}
    C.need(len(lookup)==562 and len(materialized)==563,'all complete input materializations plus single transport')
    index=json.loads(C.read(package/'archives/complete-originals/index.json')[0])
    for row in materialized:
        original=row['original'];relative=row['path']
        if relative.startswith('restored/'):
            prior=lookup[original['original_path']]
            C.need(all(original[k]==prior[k]for k in('bytes','sha256','mode'))
                   and original['physical']==prior['restored_physical'],'all restored materializations fully covered')
        else:
            C.need(relative=='transport/complete-originals.tar.xz'
                   and {k:original[k]for k in('bytes','sha256')}==index['archive'],
                   'complete compressed transport already covered by immutable published parts')
        row['recoverable_from']='archives/complete-originals/index.json'
        C.need(C.read(original['original_path'])[1]==original,'all restored input identities unchanged')
    for row in copied:
        C.need(C.read(row['actual_original']['original_path'])[1]==row['actual_original'],
               'all actual unique execution records unchanged through copy')
    C.save(a.stage/'source/seal_portable_review.executed.py',C.read(Path(__file__).resolve())[0])
    C.save(a.stage/'selection-ledger.json',C.enc(dict(
        status='PASS_EVERY_NEW_PORTABLE_RECORD_AND_COMPLETE_INPUT_COPY_COVERAGE',
        copied=copied,separately_archived_materializations=materialized,
        all_actual_originals_unchanged=True,old_v1_complete_domain_claim_withdrawn=True,
        original_physical_qualification_transferred=False,source33_admitted=False)))
    archive=C.pack(a.stage,a.archive,'COMPLETE_PORTABLE_RELEASE_RESTORATION_NEW_EXECUTION_ORIGINALS')
    for row in copied:
        C.need(C.read(row['actual_original']['original_path'])[1]==row['actual_original'],
               'every new actual original unchanged through full archive readback')
    report=dict(status='PASS_COMPLETE_PORTABLE_RELEASE_ORIGINALS_AND_MATERIALIZATION_COVERAGE',
        archive=archive,copied_actual_files=len(copied),separately_recoverable_materializations=len(materialized),
        all_new_execution_records_retained=True,all_actual_originals_unchanged=True,
        source33_admitted=False,whole_original35_qualified=False,global_memory_induction_complete=False)
    C.save(a.report,C.enc(report))
    print(json.dumps(dict(status=report['status'],archive=archive['archive'],
                         logical_files=archive['logical_files'],logical_bytes=archive['logical_bytes'])))


if __name__=='__main__':main()
