#!/usr/bin/env python3
"""Extend the complete saved-data replay without native or Torch execution."""
import importlib.util
import json
from pathlib import Path
HERE=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('rmsprop_public_derivation',HERE/'derive_public.py')
D=importlib.util.module_from_spec(spec);spec.loader.exec_module(D)
D.PINS['basis-recover-evidence.py']=(5407,'69200a6387147e85f7b4b325f8eab7c1998549a23cf806192b209dea04bccb8f')
def main():
    changes=[
      ("ZIP={'bytes':458276,'sha256':'b0ecb2878b70e2fc7e8b6cb5742ff62a918a39378b42d751fb2675db9f33199c'}",
       "ZIP={'bytes':571049,'sha256':'6ac1ebb476fa1d590a23855c38f9cba37fbb56bae5ef5ec0a80625d5a9cb0237'}"),
      ("COMPARATOR={'bytes':27799,'sha256':'616510f763d015c5f0514e9e27cc91e0316ae2ec568bd66e03ab69d0b539fff5'}",
       "COMPARATOR={'bytes':32640,'sha256':'bf8572e29fed134428bca750d5f170612cd4c453efed1ffab38677a3dec9c23b'}"),
      ('owned_rmsprop3532_public_v1','owned_rmsprop_default3542_public_v1'),
      ('public-reference-observed-v1/reference.json','public-reference-observed-v2/reference.json'),
      ("    differences=[];rows=[]",'''    prior_reference=json.loads((a.output/'prior-public29/public-reference-observed-v1/reference.json').read_bytes())
    prior_native=json.loads((a.output/'prior-public29/public-native-observed-v1/native/report.json').read_bytes())
    need(prior_reference['cases']==prior_native['cases']==29 and prior_reference['snapshots']==prior_native['snapshots']==1521,
         'complete original 29-case observations')
    differences=[];rows=[];regressions=[]'''),
      ("        C.reported_snapshots(ref)",'''        C.reported_snapshots(ref);C.scalar_contract(case,ref)
        if index<29:
            for role,old,current in (('reference',prior_reference['rows'][index],ref),('native',prior_native['rows'][index],row)):
                C.compare({k:old[k] for k in C.OLD_COMMON},{k:current[k] for k in C.OLD_COMMON},role+'/'+case['name'],regressions)'''),
      ("    need(not differences and rows==original['replays']", "    need(not differences and not regressions and rows==original['replays']"),
      ('heptatorch.owned-rmsprop3532.portable-observation-replay.v1','heptatorch.owned-rmsprop-default3542.portable-observation-replay.v1'),
      ("f32_words=sum(x['f32_words'] for x in rows),metadata_fields=", "f32_words=sum(x['f32_words'] for x in rows),f64_words=sum(x['f64_words'] for x in rows),metadata_fields="),
      ("archive=ZIP,portable_manifest=", "earlier_public_cases_unchanged=29,earlier_public_regression_differences=len(regressions),\n        complete_torch_set_default_dtype_coverage=False,archive=ZIP,portable_manifest=")]
    proof=D.derive('basis-recover-evidence.py','recover_evidence.py',changes)
    print(json.dumps(dict(identity=proof['derived'],complete_original_file_inverse=proof['complete_original_file_inverse'])))
if __name__=='__main__':main()
