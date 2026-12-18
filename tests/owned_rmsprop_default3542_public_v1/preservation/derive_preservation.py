#!/usr/bin/env python3
"""Derive a complete normal-file evidence collector with its original inverse."""
import importlib.util
import json
from pathlib import Path
HERE=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('rmsprop_public_derivation',HERE/'derive_public.py')
D=importlib.util.module_from_spec(spec);spec.loader.exec_module(D)
D.PINS['basis-preserve-public.py']=(8722,'b1854ae9d64f7c82e74f80df681fabafa200dc8c00aa505391986d1fecd10e69')
def main():
    changes=[
      ('HeptaTorch-rmsprop-public3532-H-v1','HeptaTorch-rmsprop-defaultF64-H-v1'),
      ('owned_rmsprop3532_public_v1','owned_rmsprop_default3542_public_v1'),
      ('heptatorch.owned-rmsprop3532.','heptatorch.owned-rmsprop-default3542.'),
      ("    OUT.mkdir(parents=True,exist_ok=False)",'''    actual=json.loads(read(ROOT/'public-compare-observed-v1/comparison/report.json'))
    need(actual['status']=='PASS_ALL_PUBLIC_EXACT_AND_TRANSCRIPTS' and actual['difference_count']==0 and
         actual['cases']==31 and actual['cycles']==154 and actual['snapshots']==1740 and actual['frames']==7691 and
         actual['f32_words']==5488 and actual['f64_words']==16 and actual['metadata_fields']==19140 and
         actual['original_public_regression']['difference_count']==0 and actual['public_F64_scalar_step_qualified'],
         'complete actually supervised F32/F64 public qualification')
    OUT.mkdir(parents=True,exist_ok=False)'''),
      ("source_groups=[('public-reference-source-v1','reference'),('public-native-source-v1','native'),('public-compare-source-v2','comparison')]",
       "source_groups=[('public-reference-source-v2','reference'),('public-native-source-v1','native'),('public-compare-source-v1','comparison')]"),
      ("'reference-custody-report.json':'public-reference-observed-v1/report.json'", "'reference-custody-report.json':'public-reference-observed-v2/report.json'"),
      ("'comparison-report.json':'public-compare-observed-v2/comparison/report.json'", "'comparison-report.json':'public-compare-observed-v1/comparison/report.json'"),
      ("'comparison-terminal.json':'public-compare-observed-v2/terminal.json'", "'comparison-terminal.json':'public-compare-observed-v1/terminal.json'"),
      ("'comparison-supervised-report.json':'public-compare-observed-v2/report.json'", "'comparison-supervised-report.json':'public-compare-observed-v1/report.json'"),
      ("'build':'1a2893fe59e-774e-55d6','reference':'1a2894c64d4-774e-568e','native':'1a2894e236f-774e-56a5',\n        'compare-before-log-directory-fix':'1a28959367c-774e-5735','comparison':'1a2895b292c-774e-574d'",
       "'build':'1a28970e369-774e-583e','reference':'1a2897c14ab-774e-58bb','native':'1a2897ba253-774e-58b6',\n        'comparison':'1a2897f3c4f-774e-58d9'"),
      ("terminal['exit_code']==(1 if label=='compare-before-log-directory-fix' else 0)", "terminal['exit_code']==0"),
      ("    scan_roots=('source','parent3487','build-observed-v1','public-reference-source-v1','public-reference-observed-v1',\n                'public-native-source-v1','public-native-observed-v1','public-compare-source-v1','public-compare-observed-v1',\n                'public-compare-source-v2','public-compare-observed-v2')",'''    fence=read(jobs/'1a289797d0e-774e-58a7/launch.json')
    need(pin(fence)==dict(bytes=820,sha256='8205436aed9e858c8d51e51a5487541fcbf843a0cabf5257eab44e57e1f04393'),
         'complete formal original launch retirement fence')
    add(PREFIX+'/durable/reference-original-fenced/launch.json',fence,str(jobs/'1a289797d0e-774e-58a7/launch.json'))
    job_report['reference-original-fenced']=dict(job_id='1a289797d0e-774e-58a7',fence=pin(fence),
        historical_execution_outcome='unknown',future_original_launch_fenced=True,original_request_not_replayed=True)
    scan_roots=('source','parent3532','build-observed-v1','public-reference-source-v2','public-reference-observed-v2',
                'public-native-source-v1','public-native-observed-v1','public-compare-source-v1','public-compare-observed-v1')'''),
      ("('public-native-observed-v1','public-reference-observed-v1','public-compare-observed-v1','public-compare-observed-v2')",
       "('public-native-observed-v1','public-reference-observed-v2','public-compare-observed-v1')"),
      ("    stream=io.BytesIO()",'''    prior=Path('/tmp/HeptaTorch-rmsprop-public3532-H-v1')
    for name,want in (
        ('public-reference-observed-v1/reference.json',dict(bytes=964039,sha256='70e8eb5258bfb8dd07a468e3a860fd047a36502a1fe0e6458647e6a3b6967b0e')),
        ('public-native-observed-v1/native/report.json',dict(bytes=1003085,sha256='4a0abae8d71ad307154522a9a007f894c9aad15e060c604f54678545a50c30b2'))):
        raw=read(prior/name);need(pin(raw)==want,'entire original 29-case regression observation')
        archive_files['prior-public29/'+name]=raw
    stream=io.BytesIO()''')]
    proof=D.derive('basis-preserve-public.py','preserve_public.py',changes)
    print(json.dumps(dict(identity=proof['derived'],complete_original_file_inverse=proof['complete_original_file_inverse'])))
if __name__=='__main__':main()
