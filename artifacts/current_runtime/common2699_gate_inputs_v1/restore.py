#!/usr/bin/env python3
"""Restore all94 original reference/warning/failure files with a full reader inverse."""
import hashlib
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
ORIGINAL = ROOT / 'artifacts/current_runtime/common2671_gate_inputs_v1/restore.py'
ORIGINAL_SHA = '5c46f93bbdd806fefd9cbf38888231c3516203fac2bdc8aa52ebf863c2d70f65'


def derive():
    raw = ORIGINAL.read_bytes()
    if hashlib.sha256(raw).hexdigest() != ORIGINAL_SHA:
        raise ValueError('entire original successful capsule reader changed')
    text = raw.decode()
    changes = [
        ('598aa12181721075cf8d10f3d0c3f25adc80cd03cbe8154aa50d6d316dd6acd5',
         'c8eba510e3fb60c202a103de2a9f63da742d6f0211634dc60e4dba7397ff6681', 1),
        ('MANIFEST_BYTES = 15652', 'MANIFEST_BYTES = 39232', 1),
        ('common2671', 'common2699', text.count('common2671')),
        ('FROZEN_COMPLETE_DONOR_AND_REUSED_ACTUAL_REFERENCES',
         'FROZEN_COMPLETE_REFERENCES_WARNING_SOURCES_AND_ORIGINAL_FAILURE', 1),
        ("manifest['total_files'] == len(manifest['members']) == 42", "manifest['total_files'] == len(manifest['members']) == 94", 1),
        ("manifest['original_reference_files'] == 41 and manifest['source_files'] == 1",
         "manifest['original_reference_files'] == 87 and manifest['warning_source_files'] == 3 and manifest['original_failed_stage_files'] == 4", 1),
        ('16081108', '5837547', text.count('16081108')),
        ("manifest['donor_source_sha256'] == '021d62103c57c404f81f7de375fde2fb7507529412f1e1bae8fd4f3dcb8cb6cb'\n"
         "         and manifest['fresh_Torch_reference_claimed'] is False\n"
         "         and manifest['historical20_stages_rebuilt'] is False\n"
         "         and manifest['original_reference_directories_complete'] is True",
         "manifest['all_original_bytes_and_modes_preserved'] is True\n"
         "         and manifest['fresh_Torch_reference_claimed'] is False\n"
         "         and manifest['original_failed_capture_reclassified'] is False\n"
         "         and manifest['original_reports_or_processes_rewritten'] is False", 1),
        ('PASS_COMPLETE42_ORIGINAL_MEMBERS_AND_LITERAL_RECEIPTS_RESTORED',
         'PASS_COMPLETE94_ORIGINAL_MEMBERS_AND_LITERAL_RECEIPTS_RESTORED', 2),
        ('PASS_ALL42_COMPLETE_RESTORED_FILES_AND_ORIGINAL_RECEIPTS',
         'PASS_ALL94_COMPLETE_RESTORED_FILES_AND_ORIGINAL_RECEIPTS', 1),
        ('all42 unique original members in order', 'all94 unique original members in order', 1),
        ('files=42, original_bytes=', 'files=94, original_bytes=', 1),
        ("and report['manifest'] == pin(raw) and report['all_original_receipt_bytes_unchanged'] is True,",
         "and report['manifest'] == pin(raw) and report['all_original_receipt_bytes_unchanged'] is True\n"
         "         and report['complete_original_restore_inverse'] == WHOLE_RESTORE_DERIVATION,", 1),
        ("output=str(output), files=94, original_bytes=",
         "complete_original_restore_inverse=WHOLE_RESTORE_DERIVATION,\n"
         "                  output=str(output), files=94, original_bytes=", 1),
    ]
    derived = text
    for before, after, count in changes:
        if derived.count(before) != count or after in derived:
            raise ValueError(('exact original restore replacement', before, count, derived.count(before)))
        derived = derived.replace(before, after)
    inverse = derived
    for before, after, count in reversed(changes):
        if inverse.count(after) != count:
            raise ValueError(('whole restore inverse site', after))
        inverse = inverse.replace(after, before)
    if inverse != text:
        raise ValueError('complete original restore source does not invert')
    return derived, dict(schema='heptatorch.common2699.capsule-restore-whole-inverse.v1',
        original_sha256=ORIGINAL_SHA, derived_sha256=hashlib.sha256(derived.encode()).hexdigest(),
        edits=[dict(before=a, after=b, occurrences=n) for a,b,n in changes],
        complete_original_source_inverse=True,
        all_original_byte_mode_census_tar_footer_and_XZ_EOF_predicates_preserved=True,
        original_reference_process_and_failure_bytes_rewritten=False)


source, DERIVATION = derive()
scope = dict(__name__='common2699_complete_reference_capsule_restore', __file__=str(Path(__file__).resolve()),
             WHOLE_RESTORE_DERIVATION=DERIVATION)
exec(compile(source, str(HERE / 'derived-complete-restore.py'), 'exec'), scope)
read_manifest, verify_restored, main = (scope[name] for name in ('read_manifest', 'verify_restored', 'main'))

if __name__ == '__main__': main()
