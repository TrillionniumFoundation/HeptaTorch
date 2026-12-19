"""Preserve the complete failed v1 and add one explicit class/probability proof."""
from pathlib import Path
import hashlib
import json
import shutil
import types

D=Path(__file__).resolve().parent
OUT=D/'owner-domains-source-v2'
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def put(name,raw):
 p=OUT/name;p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb')as f:f.write(raw)
 p.chmod(0o644)
def transform(original,edits):
 current=original.decode()
 for e in edits:
  assert current.count(e['old'])==1,e['label'];current=current.replace(e['old'],e['new'],1)
 result=current.encode()
 for e in reversed(edits):
  assert current.count(e['new'])==1,e['label'];current=current.replace(e['new'],e['old'],1)
 assert current.encode()==original
 return result,dict(original=pin(original),candidate=pin(result),edits=edits,whole_forward_exact=True,whole_inverse_exact=True)
def main():
 OUT.mkdir(exist_ok=False);basis=D/'owner-domains-source-v1'
 for p in sorted(basis.rglob('*')):
  if not p.is_file():continue
  rel=p.relative_to(basis).as_posix();b=p.read_bytes();put('basis-v1/'+rel,b)
  if rel not in('source-lock.json','constructor_domain.py','check.py','prepare.py'):put(rel,b)
 assert pin((basis/'source-lock.json').read_bytes())==dict(bytes=6986,sha256='75beb35ac8fc7396b9f851c7372fe9cc015976bc97b6e790c4ca2992fa72e709')
 for p in sorted((D/'probability-domain-producers-v1').rglob('*')):
  if p.is_file():put('probability-inputs/'+p.relative_to(D/'probability-domain-producers-v1').as_posix(),p.read_bytes())
 lock=(OUT/'probability-inputs/source-lock.json').read_bytes()
 assert pin(lock)==dict(bytes=2048,sha256='8df873f062228a0f5e9abac337813d7b507a3f021166e21490accb6fd6c9848b')
 helper=(D/'probability_domain_v1.py').read_bytes()
 assert helper.count(b'REPLACE_PROBABILITY_INPUTS_LOCK_SHA')==1
 helper=helper.replace(b'REPLACE_PROBABILITY_INPUTS_LOCK_SHA',pin(lock)['sha256'].encode())
 put('probability_domain.py',helper)
 probability='''    probability_path = HERE / "probability_domain.py"
    probability_raw = probability_path.read_bytes()
    need(len(probability_raw) == HELPER_BYTES and sha(probability_raw) == "HELPER_SHA",
         "the entire frozen original-input probability-prefix proof")
    probability_module = types.ModuleType("retained800_original_probability_constructor")
    probability_module.__file__ = str(probability_path)
    exec(compile(probability_raw, str(probability_path), "exec", dont_inherit=True, optimize=0), probability_module.__dict__)
    probability = probability_module.prove(actual, historical, guard, partition)
    need(probability_path.read_bytes() == probability_raw, "whole probability proof helper final reread")
'''.replace('HELPER_BYTES',str(len(helper))).replace('HELPER_SHA',pin(helper)['sha256'])
 edits=[dict(label='explicit-probability-proof-module-type',old='import sys\n',new='import sys\nimport types\n'),
  dict(label='four-explicit-changed-bodies-preserve-original-three',
       old='CHANGED = ("graph_reset", "to_view_base_node", "to_view_base_release")\n',
       new='CHANGED = ("graph_reset", "to_view_base_node", "to_view_base_release", "cross_entropy_probs")\n'),
  dict(label='original-two-ViewInfo-inverses-remain-exact',old='    for name in CHANGED[1:]:\n',new='    for name in CHANGED[1:3]:\n'),
  dict(label='complete-current-probability-prefix-and-frozen-input-census',
       old='    reset = reset_proof(actual, historical, guard, partition)\n',
       new='    reset = reset_proof(actual, historical, guard, partition)\n'+probability),
  dict(label='report-exact-current-23-unchanged-and-four-proven-bodies',
       old='                          selected_whole_bodies=27, unchanged_whole_bodies=24,\n',
       new='                          selected_whole_bodies=27, unchanged_whole_bodies=23,\n'),
  dict(label='retain-complete-probability-domain-evidence',
       old='                          private_base_domain=private, graph_reset_domain=reset,\n',
       new='                          private_base_domain=private, graph_reset_domain=reset,\n                          probability_constructor_domain=probability,\n')]
 current,constructor_inverse=transform((basis/'constructor_domain.py').read_bytes(),edits)
 put('constructor_domain.py',current)
 old=(basis/'check.py').read_bytes()
 edits=[dict(label='persist-complete-FE-stage-before-next-stage',
       old="    print(json.dumps(dict(stage='all99_current_FE_source_domains_and_original18_refusals',status=fe['status'])),flush=True)\n",
       new="    fe_raw=(json.dumps(fe,sort_keys=True,indent=2,allow_nan=False)+'\\n').encode()\n"
           "    a.output.parent.mkdir(parents=True,exist_ok=True)\n"
           "    with (a.output.parent/'FE-complete-source-report.json').open('xb') as stream:stream.write(fe_raw)\n"
           "    print(json.dumps(dict(stage='all99_current_FE_source_domains_and_original18_refusals',status=fe['status'],complete_report=pin(fe_raw))),flush=True)\n"),
  dict(label='persist-complete-constructor-stage-before-final-gate',
       old="    print(json.dumps(dict(stage='all27_current_constructor_domains_and_original_three_inverses',status='PASS_SOURCE_DOMAIN_ONLY',private_leaves=24,new_controls=4)),flush=True)\n",
       new="    constructor_raw=(json.dumps(dict(constructor=construct,original_constructor_transition=oldproof,original_constructor_reader_inverse=inverse,new_private_wrapper_controls=controls),sort_keys=True,indent=2,allow_nan=False)+'\\n').encode()\n"
           "    with (a.output.parent/'constructor-complete-source-report.json').open('xb') as stream:stream.write(constructor_raw)\n"
           "    print(json.dumps(dict(stage='all27_current_constructor_domains_and_original_three_inverses',status='PASS_SOURCE_DOMAIN_ONLY',private_leaves=24,new_controls=4,probability_controls=5,complete_report=pin(constructor_raw))),flush=True)\n")]
 current,check_inverse=transform(old,edits);put('check.py',current)
 put('successor-v2-inverses.json',enc(dict(schema='heptatorch.original35.retained800-owner-domain-successor-v2.v1',
  basis_source_lock=pin((basis/'source-lock.json').read_bytes()),constructor=constructor_inverse,check=check_inverse,
  whole_failed_v1_source_preserved=True,entire_FE_proof_and_all18_controls_unchanged=True,
  all_original_case_populations_and_expected_values_unchanged=True,numerical_qualification_transferred=False)))
 put('prepare.py',Path(__file__).read_bytes())
 rows=[]
 for p in sorted(OUT.rglob('*')):
  if p.is_file():rows.append(dict(path=p.relative_to(OUT).as_posix(),**pin(p.read_bytes()),mode=0o644))
 raw=enc(dict(schema='heptatorch.original35.retained800-owner-domain-source-lock.v2',files=rows,
  whole_failed_v1_preserved=True,source_only=True,actual_complete_source_functions=3632,canonical_source_functions=800,
  all_original99_FE_selected_functions=True,all_original27_constructor_bodies=True,
  actual_native_executed=False,Torch_executed=False,numerical_qualification_transferred=False))
 put('source-lock.json',raw)
 print(json.dumps(dict(path=str(OUT),files=len(rows)+1,source_lock=pin(raw)),sort_keys=True))
if __name__=='__main__':main()
