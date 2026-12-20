#!/usr/bin/env python3
"""Seal all new recovery evidence, retaining a complete original/copy identity ledger."""
import argparse
import importlib.util
import json
from pathlib import Path


def module(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    value = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(value)
    return value


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--recovery', type=Path, required=True)
    p.add_argument('--controller', type=Path, required=True)
    p.add_argument('--stage', type=Path, required=True)
    p.add_argument('--archive', type=Path, required=True)
    p.add_argument('--report', type=Path, required=True)
    a = p.parse_args()
    package = Path(__file__).resolve().parent
    C = module(package / 'capsule.py', 'owner_capsule_sealer')
    a.recovery, a.controller = a.recovery.resolve(strict=True), a.controller.resolve(strict=True)
    C.need(not a.stage.exists(), 'fresh selected evidence stage')
    a.stage.mkdir(parents=True)
    copied, materialized = [], []
    for prefix, root in [('recovery', a.recovery), ('outer-controller', a.controller)]:
        for source in sorted(root.rglob('*')):
            C.need(not source.is_symlink(), 'ordinary complete recovery tree')
            if source.is_dir():
                continue
            raw, original = C.read(source)
            relative = source.relative_to(root).as_posix()
            if prefix == 'recovery' and relative.split('/')[0] in ('restored', 'transport'):
                materialized.append(dict(path=relative, original=original))
                continue
            target = a.stage / prefix / relative
            C.save(target, raw, original['mode'])
            copied.append(dict(path=target.relative_to(a.stage).as_posix(), actual_original=original,
                               publication_copy=C.read(target)[1]))
    result = json.loads(C.read(a.recovery / 'report.json')[0])
    C.need(result['status'] == 'PASS_COMPLETE_ORIGINAL_RESTORATION_AND_FRESH_FIVE_STAGE_REPLAY'
           and result['logical_originals_restored'] == 111, 'actual completed portable recovery')
    restored = {}
    for path in (a.recovery / 'ledgers').glob('*.json'):
        for row in json.loads(C.read(path)[0]):
            restored[row['restored_path']] = row
    C.need(len(restored) == 111 and len(materialized) == 114, 'exact restorable originals plus three XZ transports')
    index = json.loads(C.read(package / 'package.json')[0])
    archive_indices = {}
    for row in index['archives']:
        v = json.loads(C.read(package / row['path'])[0])
        archive_indices[v['name']] = v
    for item in materialized:
        original, relative = item['original'], item['path']
        if relative.startswith('restored/'):
            row = restored[original['original_path']]
            C.need(all(original[k] == row[k] for k in ('bytes', 'sha256', 'mode'))
                   and original['physical'] == row['restored_physical'], 'all excluded materialized copies covered by complete original ledgers')
            item['recoverable_from'] = 'archives/' + relative.split('/')[1] + '/index.json'
        else:
            name = Path(relative).name.removesuffix('.tar.xz')
            C.need({k: original[k] for k in ('bytes', 'sha256')} == archive_indices[name]['archive'],
                   'all excluded transport bytes exactly encoded in published parts')
            item['recoverable_from'] = 'archives/' + name + '/index.json'
    for row in copied:
        C.need(C.read(row['actual_original']['original_path'])[1] == row['actual_original'],
               'all actual original sources unchanged through complete copy')
    for row in materialized:
        C.need(C.read(row['original']['original_path'])[1] == row['original'], 'all restored original input identities unchanged')
    C.save(a.stage / 'source/seal_review.executed.py', C.read(Path(__file__).resolve())[0])
    C.save(a.stage / 'selection-ledger.json', C.enc(dict(
        status='PASS_COMPLETE_NEW_ACTUAL_EVIDENCE_AND_EXACT_RECOVERABLE_COPY_COVERAGE',
        copied=copied, separately_archived_materializations=materialized,
        all_actual_source_physical_identities_unchanged=True,
        original_physical_qualification_transferred=False, source33_admitted=False)))
    archive = C.pack(a.stage, a.archive, 'INDEPENDENT_PORTABLE_RECOVERY_NEW_ACTUAL_EVIDENCE')
    for row in copied:
        C.need(C.read(row['actual_original']['original_path'])[1] == row['actual_original'],
               'all actual unique evidence unchanged through archive readback')
    report = dict(status='PASS_ALL_NEW_ACTUAL_ORIGINALS_AND_COMPLETE_SEPARATE_INPUT_COVERAGE',
        archive=archive, copied_actual_files=len(copied), separately_recoverable_materializations=len(materialized),
        all_copied_actual_original_identities_unchanged=True,
        all_new_execution_records_retained=True, native_executed=False,
        descriptor_kind_invariant_proved=False, full_source33_admission='HOLD',
        whole_original35_qualified=False, default_runtime_promoted=False, full_rewrite_complete=False)
    C.save(a.report, C.enc(report))
    print(json.dumps(dict(status=report['status'], archive=archive['archive'],
                         copied_actual_files=len(copied), separately_archived=len(materialized))))


if __name__ == '__main__':
    main()
