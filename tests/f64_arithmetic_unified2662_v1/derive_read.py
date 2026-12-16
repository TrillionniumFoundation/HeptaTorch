#!/usr/bin/env python3
"""Keep whole original physical replay while binding the versioned suffix and current image."""
import ast,hashlib,json
from pathlib import Path
HERE=Path(__file__).resolve().parent
PINS={'public_f64_arithmetic':'c106b047756ecafa1cf91b6de7ec6fef5a99fe9b3290b2a02f5de0ca961646ba','same_f64_arithmetic':'a78f6c473846c5edb49094c289602afe0859bff290f3d7c8b6ff249853a008c1'}
def identity(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def derive(family):
    original=(HERE/('basis-read-'+family+'.py')).read_bytes()
    assert identity(original)['sha256']==PINS[family]
    source=original.decode();edits=[]
    def edit(before,after,count=1):
        nonlocal source
        assert before!=after and source.count(before)==count,(family,before)
        changed=source.replace(before,after)
        assert changed.count(after)==count and changed.replace(after,before)==source
        edits.append(dict(before=before,after=after,count=count));source=changed
    label='public2541' if family=='public_f64_arithmetic' else 'same5088'
    edit('base, image = entry.base, entry.image',
         "import types\nbase=types.SimpleNamespace(need=entry.need,identity=entry.identity,sha=lambda raw:entry.identity(raw)['sha256'])\nimage=types.SimpleNamespace(SOURCE=entry.admission.SOURCE,IMAGE=entry.admission.IMAGE,json_bytes=entry.encoded)")
    edit('admission, profile, driver, reference, native = entry.install(args.admission_config)',
         'profile, driver, reference, native = entry.install(args.admission_config,'+repr(family)+')')
    edit('heptatorch.exact2350.original-'+label+'.complete-readback.v1',
         'heptatorch.exact2662.unknown-u64max-'+label+'.complete-readback.v1')
    edit('original_arithmetic_packet_controls_unchanged=True, unknown_opcode_substitution_performed=False,',
         'original_arithmetic_control_predicates_unchanged=True, only_unknown_opcode_operand_changed=True,\n        unknown_opcode_substitution_performed=True, old_unknown_opcode=125, new_unknown_opcode=(1<<64)-1,')
    old_schema='heptatorch.'+family.replace('_','-')+'.native-observation.v1'
    new_schema='heptatorch.'+family.replace('_','-')+'.unknown-u64max-successor.native-observation.v1'
    edit(old_schema,new_schema)
    edit('reference_root = (records / "reference").resolve(strict=True)',
         'reference_root = Path(profile.config["reference_directory"]).resolve(strict=True)\n        reference_execution = Path(profile.config["reference_execution"]).resolve(strict=True)')
    edit('and records / "reference-execution" == Path(original["reference_process_directory"]).resolve(strict=True),',
         'and reference_execution == Path(original["reference_process_directory"]).resolve(strict=True),')
    edit('"entire actual'+('2541' if family=='public_f64_arithmetic' else '5088')+' reference resides within the original native census"',
         '"complete fresh actual reference and process paths equal the separately frozen config"')
    edit('driver.read_reference(reference_root, records / "reference-execution", inputs)',
         'driver.read_reference(reference_root, reference_execution, inputs)')
    edit('PASS_COMPLETE_ORIGINAL_'+label.upper()+'_EVIDENCE_REPLAY_ON_EXACT2350',
         'PASS_COMPLETE_NEW_'+label.upper()+'_U64MAX_ON_EXACT2662')
    old_scope='Every unchanged original '+label+' compare, Observer and Replay runs over all saved requests/responses and complete captured Owner bytes.'
    new_scope='The '+label+' successor changes only the declared unknown suffix operand and exact-image admission. Its complete compare, unchanged Observer and unchanged Replay run over all saved requests/responses and complete captured Owner bytes.'
    edit(old_scope,new_scope)
    inverse=source
    for row in reversed(edits):
        assert inverse.count(row['after'])==row['count'];inverse=inverse.replace(row['after'],row['before'])
    assert inverse.encode()==original
    ast.parse(source)
    proof=dict(schema='heptatorch.unknown-u64max-arithmetic.complete-reader-inverse.v1',
        status='PASS_COMPLETE_ORIGINAL_PHYSICAL_READER_SOURCE_INVERSE_ONLY',family=family,
        original=identity(original),derived=identity(source.encode()),edits=edits,
        original_numerical_and_owner_predicates_unchanged=True,
        all_original_success_and_failure_replay_predicates_unchanged=True,
        reference_location_explicit_and_complete=True,original_failed_reports_reclassified=False,
        numerical_qualification=False,full_pytorch_rewrite_complete=False)
    return source.encode(),proof
def main():
    for family in PINS:
        source,proof=derive(family)
        (HERE/('read_'+family+'.py')).write_bytes(source)
        (HERE/('read-'+family+'-inverse.json')).write_text(json.dumps(proof,sort_keys=True,indent=2)+'\n')
        print(json.dumps({k:proof[k] for k in ('status','family','derived')}))
if __name__=='__main__':main()
