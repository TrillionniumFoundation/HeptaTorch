"""Read every original RReLU observation and the complete frozen references."""
import json
from pathlib import Path
ORIGINAL_FILES={'report.json':'add967018a16f2cfba990ee21c7264bab4a1c60c0aae9f193654aef890d9ba79','cases.json':'0951cc242faf390423f3f8d00e98b3dcb8774d27b088fd2191017cff990a52aa','observations.json':'a36e47ff711a7c0d0cef860279cdb8b2dcb3575736e0aa1272593e8e090cd1f4'}
COMPLETE_FILES={'report.json':'579c2704d59f2a61e5889b4b9789a68041d39bb6105812b86202681d2d26f489','expected-main.jsonl':'459ce117771056e84edcbc60c33e1fff394f22f22cba38de51334534a3a38e7d','lifecycle-reference.json':'5df683d66816492629c55e6d49fc1d7b793430c59143d92068036a3a75b720a0','rejection-reference.json':'6725be4eb33673245f54df0c9bc3e5dabf9daf8c3839e71871f307f9cee679a6','resource-references.json':'f1b72c3ec587a592cf514551ea689ab6a979a4cdd4720ed8973e1605d5fbe743'}
def read(bind,original_directory,complete_directory,cases,reference_gate,contract):
 assert contract['frozen_reference']==dict(original_files=ORIGINAL_FILES,complete_files=COMPLETE_FILES)
 original_directory=Path(original_directory).resolve(strict=True);complete_directory=Path(complete_directory).resolve(strict=True)
 original={name:json.loads(bind(original_directory/name,digest))for name,digest in ORIGINAL_FILES.items()};complete={}
 for name,digest in COMPLETE_FILES.items():
  raw=bind(complete_directory/name,digest);complete[name]=[json.loads(line)for line in raw.splitlines()]if name.endswith('.jsonl')else json.loads(raw)
 report=complete['report.json']
 assert report['schema']=='heptatorch.rrelu-complete-reference.v1'and report['status']=='PASS_REFERENCE_ONLY_COMPLETE_RNG_WORDS_PHYSICAL_LEAF_REPEAT_LIFETIME_AND_RESOURCE'
 assert report['original_frozen_reference_cases']==original['report.json']['cases']==1826
 assert report['original_success_cases']==report['successful_matrix_first_backwards']==report['successful_matrix_repeat_backwards']==1754
 assert report['lifecycle_cases']==116 and report['resource_reference_cases']==4 and report['rejection_cases']==100
 assert report['original_refusals']==72 and report['explicit_non_F32_boundaries']==22 and report['explicit_invalid_mode_boundaries']==6
 assert report['mkldnn_enabled']is report['native_executed']is report['compiler_executed']is report['native_numerical_qualification']is False
 assert all(report[k]is True for k in('all_inputs_unchanged','all_original_observations_unchanged','exact_raw_F32_words','complete_5056_byte_rng_states','exact_saved_training_noise_words','inference_uninitialized_noise_words_not_compared'))
 assert report['output_sha256']=={k:v for k,v in COMPLETE_FILES.items()if k!='report.json'}
 custody=report['reference_custody'];assert custody['installed_before_members']==custody['installed_after_members']==12567
 assert len(custody['original_eleven_checks'])==11 and all(v is True for v in custody['original_eleven_checks'].values())
 assert original['cases.json']==cases.original_specifications();observations=original['observations.json'];matrix=complete['expected-main.jsonl'];rows=cases.cases()
 assert len(observations)==1826 and len(matrix)==len(rows)==1754
 used=set()
 for spec,expected in zip(rows,matrix):
  reference_gate.verify_frozen_reference(expected,spec,observations[spec['original_index']]);assert spec['original_index']not in used;used.add(spec['original_index'])
 rejected=complete['rejection-reference.json'];assert len(rejected)==100 and [r['spec']for r in rejected]==cases.rejection_cases()
 for row in rejected:
  if not row['spec']['reference_parity_claimed']:assert row['explicit_bounded_native_scope']is True;continue
  i=row['spec']['original_index'];assert i not in used;used.add(i)
  assert row['original_reference']==observations[i]and row['complete_original_reference_observation_unchanged']is True
  assert observations[i]['status']=='OBSERVED_REFERENCE_REFUSAL'and observations[i]['rng_before']==observations[i]['rng_after_refusal']
 assert used==set(range(1826))and len(complete['lifecycle-reference.json'])==116
 assert set(complete['resource-references.json'])=={'inference','training'}
 assert all(set(v)=={'forward','backward'}for v in complete['resource-references.json'].values())
 return dict(original=original,complete=complete,directories=dict(original=str(original_directory),complete=str(complete_directory)))
