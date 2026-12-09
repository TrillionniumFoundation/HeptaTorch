"""Prepare an explicit successor of the already used complete selected-record packer."""
import hashlib
import json
from pathlib import Path

OLD=Path('/tmp/heptatorch-f64-public279-publication-20261209')
HERE=Path(__file__).resolve().parent


def sha(raw): return hashlib.sha256(raw).hexdigest()


def adapt(name,changes):
    original=(OLD/name).read_text();source=original;edits=[]
    for before,after in changes:
        count=source.count(before)
        assert count>0, before[:100]
        source=source.replace(before,after)
        edits.append(dict(before=before,after=after,count=count))
    restored=source
    for row in reversed(edits):
        assert restored.count(row['after'])==row['count'],row['before'][:80]
        restored=restored.replace(row['after'],row['before'])
    assert restored==original
    compile(source,str(HERE/name),'exec',dont_inherit=True,optimize=0)
    (HERE/name).write_text(source)
    return dict(file=name,original_bytes=len(original.encode()),original_sha256=sha(original.encode()),
        derived_bytes=len(source.encode()),derived_sha256=sha(source.encode()),edits=edits,whole_file_inverse=True)


def main():
    replacements=[
        ('816cf2a78c246153d7c3ab60329dd3df4987570781e02f2a12d9bf438c25311b','b3fa64d39ab5fff97d5b1dce08a8520c9d23c7cf7d3c92bd996d24d3ca84c0af'),
        ('d647a2fc8f1b9f3192505e2721678300e243d1ee10fec6b15ac98b6c35956116','f611e29d78e2949a0c3b866192487ff45eb4ed0ba7a3c45b99cb97d57fdcb002'),
        ('1c6bc8355973c4bc37d8b563c56be12578d4f45bde50ac661f5b084a223f7efb','47179789f712aae5631cf259b2f667aa2fa959fe76afb9775cb660e834615572'),
        ('a4893884fa1915477158086067fcc2605bf4607f4bfae575710029830d6a7aee','ef542783cd5532b0aebb13c6ccad29549a9f4ed9185df34fa8a5fabd9cf4e7a5'),
        ('eb15a8f36dc5b14298266d7fb928b39019e57a909ad19afd09ef3500e7c9c48d','4abdf7a55b1d9d29c07a1ce3551772b704a7136bc6f66eabf03200aaf502e464'),
        ('f64-current279','f64-final972-279')]
    old_independent='''    need(independent['status'] == 'PASS_COMPLETE_INDEPENDENT_PHYSICAL_REVIEW'
         and independent['independent_readback_report_byte_identical'] is True
         and independent['native_or_Torch_or_compiler_executed'] is False
         and independent['independent_physical_report']['sha256'] == PHYSICAL_SHA256,
         'separate full physical reader produced the identical complete report')'''
    new_independent='''    need(sha(kept['independent-review/report.json']) == '99ee51c0b7917f5b22a0a533cf77121282639a0d496c9e5d38d2872878463812'
         and independent['status'] == 'PASS_ACTUAL972_CI_AND_COMPLETE_REPLAY_RECORDS'
         and independent['actual_job_id'] == '1a259221b05-e37d-20602'
         and independent['complete_actual_and_replayed_report_field_equality'] is True
         and independent['all768_inputs_and_complete_snapshots_reverified'] is True
         and independent['Torch_or_HeptaTorch_or_compiler_executed_by_this_reader'] is False
         and independent['additional_numerical_or_physical_predicate_replay_executed_by_this_reader'] is False
         and independent['previous967_qualification_transferred'] is False
         and independent['actual_report_entities']['qualification']['sha256'] == REPORT_SHA256
         and independent['actual_report_entities']['physical']['sha256'] == PHYSICAL_SHA256,
         'independent complete972 report/five-stream/input-snapshot verification preserves its exact record-only scope')
    need(ci['functions'] == 972 and ci['objects'] == 21 and ci['frozen_inputs'] == 768,
         'actual final972 candidate and complete768 input freeze')
    need(len(independent['five_complete_stream_comparisons']) == 5
         and all(row['actual972_and_replay_byte_equal'] is True for row in independent['five_complete_stream_comparisons']),
         'all five actual972 and complete replay streams were compared')'''
    template=adapt('read_selected_archive.template.py',replacements+[(old_independent,new_independent)])
    original=(OLD/'prepare_publication.py').read_text()
    a=original.index('    history_scope = dict(')
    b=original.index("    put('management/history-scope.json'",a)
    old_history=original[a:b]
    new_history='''    history_scope = dict(
        original_local_generator=dict(status='FAILED_LOCAL_INVERSE_PRECHECK',
            numerical_or_native_execution=False, complete_failed_generator_preserved=True),
        source_preflight_v1=dict(job='1a2591a5f6a-e37d-2052a', status='PASS_SOURCE_AND_TWO_COLD_ONLY',
            ci_freeze_exercised=False, numerical_execution=False),
        path_interface_fix=dict(job='1a2591dff6e-e37d-20593', status='SOURCE_ONLY_INTERFACE_CORRECTION',
            reason='Project returned string keys while the inherited CI freeze sorted Path keys; explicit Path-key successor and whole-source inverse retained.',
            previous_complete11_sources_preserved=True, original_draft_numerical_CI_attempted=False),
        source_preflight_v2=dict(job='1a2591ecfd4-e37d-205a8',status='PASS_SOURCE_AND_ACTUAL_TWO_COLD_BUILDS_ONLY',
            ci_freeze_and_recheck_exercised=True,actual_frozen_inputs=768,numerical_execution=False),
        actual972_CI=dict(job='1a259221b05-e37d-20602',status='SCOPED_PASS',
            complete_original279_reexecuted_on_actual972=True,complete_original_physical_replay_executed=True),
        independent_record_review=dict(job='1a2593abf0c-e37d-209e4',status='PASS_ACTUAL972_CI_AND_COMPLETE_REPLAY_RECORDS',
            additional_physical_predicate_replay=False,numerical_execution=False),
        previous967_qualification_transferred=False,exact_Torch_gate='PASS',independent_RNE_gate='FAIL',rne_deviations=10260)
'''
    a=original.index("    for root, prefix in ((ORIGINAL / 'physical-readback'")
    b=original.index("    runtime = R / 'tools/current_runtime'",a)
    old_middle=original[a:b]
    new_middle='''    root = ORIGINAL / 'physical-readback'
    for name in ('readback.json', 'replayed-qualifier.py', 'source-derivation.json',
                 'replayed-qualification/result.json',
                 'replayed-qualification/observation/readback-state.json'):
        add('actual-run/physical-readback/' + name, root / name)
    for path in sorted(INDEPENDENT.iterdir()):
        if path.is_file():
            add('independent-review/' + path.name, path)
    add('independent-review/actual-driver.py', B / 'f64-final972-review-actual-records-v1.py')
    for directory,label in ((B / 'canonical972-integrated-build-v1/native','first'),
                            (B / 'canonical972-second-cold-build-v1/native','second')):
        for name in ('build.json','manifest.json','runtime.hepta'):
            add('actual-builds/' + label + '/' + name, directory / name)
    add('actual-builds/two-cold-admission.json', B / 'canonical972-two-cold-admission-v1/report.json')
    add('actual-builds/second-cold-terminal.json', B / 'canonical972-second-cold-build-v1/terminal-status.json')
    for name in ('runtime.hepta', 'build.json'):
        add('original-parent933/' + name, B / 'native933-full32-preflight-v1/candidate/native' / name)
    for dirname in ('f64-final972-source-preparation-v1','f64-final972-source-path-interface-fix-v1',
                    'f64-final972-source-preflight-v1','f64-final972-source-preflight-v2'):
        for path in sorted((B / dirname).rglob('*')):
            relative=path.relative_to(B/dirname)
            if path.is_file() and 'inputs' not in relative.parts:
                add('history/' + dirname + '/' + str(relative),path)
    for path in sorted(B.glob('f64-final972-source-preflight-driver-*.py')):
        add('history/actual-drivers/' + path.name,path)
    for directory in ('canonical972_integration','canonical972_admission'):
        folder=R/'tools/current_runtime'/directory
        for path in sorted(folder.iterdir()):
            if path.is_file() and path.suffix in ('.py','.json'):
                add('actual-source-ancestry/' + directory + '/' + path.name,path)
    path=R/'tools/current_runtime/canonical972_integration/validation/verify_two_cold.py'
    add('actual-source-ancestry/canonical972_integration/validation/verify_two_cold.py',path)
    for path in sorted((R/'tools/current_runtime/f64_tensor_exha_current').iterdir()):
        if path.is_file() and path.suffix in ('.py','.json'):
            add('previous967-source-only/' + path.name,path)
'''
    a=original.index("    readme = '''# Complete selected public F64 279 records")
    b=original.index("    put('README.md', readme.encode())",a)
    old_readme=original[a:b]
    new_readme='''    readme = """# Complete selected final972 public F64 279 records

The actual final972 image independently executed all279 original cases and
620524 elements, with8684 protocol frames and exact Torch word equality PASS.
The independent RNE gate remains FAIL with all10260 original deviation rows.
The CI's complete pure physical reader replayed all41 original assertions,
all288 actual Torch calls, three sessions, the entire report and five streams.
The separate post-run record inspection reread all768 source/snapshot pairs,
all complete reports, all five streams and transport receipts; it did not run
an additional numerical or physical-predicate replay. No967 result transferred.

This archive preserves every selected entity completely, including full actual
reports, all five streams, both actual972 build receipts and aggregates, the
complete two-cold report, source ancestry, unexecuted old Path-interface sources,
the explicit source fix and both source preflights. Each selected entity has its
original absolute source, mode, complete byte count, SHA256 and Git blob SHA1.

## Portable serialization verification

    python3 -I -S -B read_selected_archive.py . --output /tmp/final972-selected-readback.json

This stdlib-only reader verifies strict Base64 parts, one complete XZ stream
without trailing input, exact USTAR headers/member bytes/modes/zero tail, every
selected hash and the complete recorded report/stream identities. It executes
no archived source, Torch, native image or compiler and does not repeat the
original numerical or full physical qualification reader.

The actual complete capture indexes2818 entities totaling139789903 bytes.
This selected publication does NOT include that complete raw set, the complete
768 input snapshots totaling122435268 source bytes, the209530490-byte official
wheel or the12567 installed members totaling751277549 bytes. It retains their
full manifests and selected complete records. Main native ELF/object bodies
are omitted; both complete actual972 aggregate sources and cold-build receipts
are retained. This is not a relocated complete historical execution closure.

Previous967 source entities support the explicit whole-source successor only.
The original local generator precheck failure and the never-executed earlier
Path-interface draft are kept with their exact scope; neither is called a
native numerical failure. The original RNE deviations remain a separate FAIL.
"""
'''
    collector=adapt('prepare_publication.py',[
        ("f64_tensor_exha_current'","f64_tensor_exha_972'"),
        ("ORIGINAL = B / 'f64-public-current-original279-v1'","ORIGINAL = B / 'f64-final972-original279-v1'"),
        ("INDEPENDENT = B / 'f64-public-current-independent-review-v1'","INDEPENDENT = B / 'f64-final972-original279-record-review-v1'"),
        ("BUILD = B / 'f64-public-current-two-cold-build-v2'\n","# Two independent final972 build paths are explicit below.\n"),
        ("Q = B / 'f64-public-current-original279-publication-v1'","Q = B / 'f64-final972-original279-publication-v1'"),
        (old_history,new_history),(old_middle,new_middle),(old_readme,new_readme),
        ('len(component) == 13','len(component) == 11'),
        ("sum(row['bytes'] for row in capture['files']) == 139790229","sum(row['bytes'] for row in capture['files']) == 139789903"),
        ('captured_manifest_bytes=139790229','captured_manifest_bytes=139789903'),
        ('recorded_native_functions=967','recorded_native_functions=972'),
        ('frozen_input_records=298','frozen_input_records=768'),
        *replacements[:2],replacements[-1]])
    # The replacement targeting the component constant must not relabel the
    # explicit donor-source directory introduced in the new middle block.
    text=(HERE/'prepare_publication.py').read_text()
    assert "R/'tools/current_runtime/f64_tensor_exha_current'" in text
    (HERE/'publication-source-derivation.json').write_text(json.dumps(dict(
        status='SOURCE_ONLY_ARCHIVE_SUCCESSOR',files=[template,collector],native_or_Torch_executed=False),
        sort_keys=True,indent=2)+'\n')
    print(json.dumps([dict(file=r['file'],bytes=r['derived_bytes'],sha256=r['derived_sha256']) for r in (template,collector)]))


if __name__=='__main__': main()
