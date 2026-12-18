#!/usr/bin/env python3
"""Retain the entire earlier comparator while adding F64/default-dtype checks."""
import importlib.util
import json
from pathlib import Path

HERE=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('whole_public_derivation',HERE/'derive_public.py')
D=importlib.util.module_from_spec(spec);spec.loader.exec_module(D)
D.PINS.update({
 'basis-compare.py':(27799,'616510f763d015c5f0514e9e27cc91e0316ae2ec568bd66e03ab69d0b539fff5'),
 'basis-run-compare.py':(3665,'b5f84403b3705fe4da28abeed4a610edc4cbff5792eccd478bd12e26d3810023')})

SCALAR_CONTRACT='''def scalar_contract(spec,row):
    current=spec.get('default_scalar_dtype',0);trace=[0,current];seen={}
    def phase(parameters):
        for index,p in enumerate(parameters):
            need(p['parameter']['dtype']==0 and (p['gradient'] is None or p['gradient']['dtype']==0),
                 'parameter and gradient factory dtypes remain explicitly F32')
            for name,value in p['state'].items():
                if name=='step':
                    if index not in seen:seen[index]=current
                    need(value['dtype']==seen[index] and value['element_size']==(8 if seen[index]==4 else 4) and
                         value['shape']==[] and value['strides']==[] and value['numel']==1,
                         'lazy step allocation and existing scalar state retain their own actual dtype')
                else:need(value['dtype']==0,'moment tensors retain parameter dtype')
    phase(row['initial']['parameters'])
    for declared,cycle in zip(spec['cycles'],row['cycles'],strict=True):
        current=declared.get('default_scalar_dtype',current);trace.extend([current,current])
        phase(cycle['before']);phase(cycle['after'])
    trace.append(current)
    need(row['default_dtype_trace']==trace,'complete actual default scalar dtype trace')
    for key,value in row['held_states_after_optimizer_release'].items():
        index,name=key.split(':');expected=seen[int(index)] if name=='step' else 0
        need(value['dtype']==expected,'normal optimizer release preserves every held state dtype')
    return dict(trace=trace,parameter_step_dtypes={str(k):v for k,v in seen.items()})

'''

def main():
    changes=[
      (D.OLD_SOURCE,D.SOURCE),(D.OLD_NATIVE,D.NATIVE),
      ("CASE_PIN={'bytes':43474,'sha256':'dbb035c6b4ea01abd78adfd2e7d5bb1c1eb1f10a9cb6145e41c04ab8865268a2'}",
       "CASE_PIN={'bytes':47141,'sha256':'8a0324861d37e26d5593ebb090596cfe46219f796ef3cf650ee89deee3f82647'}"),
      ("COMMON=('name','initial','cycles','held_gradients','held_states_after_optimizer_release','snapshots')",
       "OLD_COMMON=('name','initial','cycles','held_gradients','held_states_after_optimizer_release','snapshots')\nCOMMON=OLD_COMMON+('default_dtype_trace',)"),
      ("value['dtype']==0 and value['element_size']==4", "(value['dtype'],value['element_size']) in ((0,4),(4,8))"),
      ("len(raw)==4*value['numel'] and all(math.isfinite(x) for x in struct.unpack('<'+'f'*value['numel'],raw))",
       "len(raw)==value['element_size']*value['numel'] and all(math.isfinite(x) for x in struct.unpack('<'+('f' if value['dtype']==0 else 'd')*value['numel'],raw))"),
      ("'all reported finite F32 words'", "'all reported finite F32/F64 words'"),
      ("group_reads=[];state_reads=[];gradient_reads=[]", "group_reads=[];state_reads=[];gradient_reads=[];ambient=0;default_dtype_trace=[]"),
      ("rank<=4 and dtype==0 and width==4 and generation>0", "rank<=4 and (dtype,width) in ((0,4),(4,8)) and generation>0"),
      ("'actual finite CPU F32 Tensor public metadata'", "'actual finite CPU F32/F64 scalar Tensor public metadata'"),
      ("math.prod(shape)==numel and offset%4==0", "math.prod(shape)==numel and offset%width==0"),
      ("r[1]==c[3] and len(r[2])==4*c[3]", "r[1]==c[3] and len(r[2])==pending[1]['element_size']*c[3]"),
      ("op in (13,41,53,71,72,73,74,75,76,77,78,79,91,92,94,96,97,98)",
       "op in (13,41,53,71,72,73,74,75,76,77,78,79,91,92,94,96,97,98,60080,60081)"),
      ("            if op==97:\n",'''            if op==60080:
                need(c[1] in (0,4) and not any(c[2:]) and value==1 and not payload,'whole normal scalar dtype set command/result')
                ambient=c[1];mutations.append((60080,ambient))
            elif op==60081:
                need(not any(c[1:]) and value==ambient and not payload,'whole normal scalar dtype get command/result')
                default_dtype_trace.append(value)
            elif op==97:
'''),
      ("expected_factories=[encoded_input(p) for p in spec['parameters']];expected_mutations=[(71,)];factory_index=len(params)",
       "expected_factories=[encoded_input(p) for p in spec['parameters']];expected_mutations=[];factory_index=len(params)\n    if spec.get('default_scalar_dtype',0):expected_mutations.append((60080,spec['default_scalar_dtype']))\n    expected_mutations.append((71,))"),
      ("    for cycle in spec['cycles']:\n        expected_mutations.extend", "    for cycle in spec['cycles']:\n        if 'default_scalar_dtype' in cycle:expected_mutations.append((60080,cycle['default_scalar_dtype']))\n        expected_mutations.extend"),
      ("    actual_report=reported_snapshots(row)", "    contract=scalar_contract(spec,row)\n    need(default_dtype_trace==contract['trace'],'every scalar getter independently decoded from actual responses')\n    actual_report=reported_snapshots(row)"),
      ("f32_words=sum(s['numel'] for s in snapshots),metadata_fields=11*len(snapshots)",
       "f32_words=sum(s['numel'] for s in snapshots if s['dtype']==0),f64_words=sum(s['numel'] for s in snapshots if s['dtype']==4),\n        metadata_fields=11*len(snapshots),scalar_contract=contract"),
      ("def main():\n    parser=", SCALAR_CONTRACT+"def main():\n    parser="),
      ("('cases','reference-output','native-output','reference-source','native-source','output')",
       "('cases','reference-output','native-output','reference-source','native-source','prior-public-root','output')"),
      ("plan['case_count']==29 and len(plan['cases'])==29 and plan['cycles']==144", "plan['case_count']==31 and len(plan['cases'])==31 and plan['cycles']==154"),
      ("'all 29 frozen finite public cases'", "'all 31 frozen finite public cases, retaining the earlier 29'"),
      ("    custody=json.loads(admit(a.reference_output/'report.json'))",'''    prior_plan=json.loads(admit(a.native_source/'parent-public-cases.json',dict(bytes=43474,sha256='dbb035c6b4ea01abd78adfd2e7d5bb1c1eb1f10a9cb6145e41c04ab8865268a2')))
    need(plan['cases'][:29]==prior_plan['cases'],'all earlier 29 case dictionaries remain unchanged')
    prior_reference=json.loads(admit(a.prior_public_root/'public-reference-observed-v1/reference.json',dict(bytes=964039,sha256='70e8eb5258bfb8dd07a468e3a860fd047a36502a1fe0e6458647e6a3b6967b0e')))
    prior_native=json.loads(admit(a.prior_public_root/'public-native-observed-v1/native/report.json',dict(bytes=1003085,sha256='4a0abae8d71ad307154522a9a007f894c9aad15e060c604f54678545a50c30b2')))
    need(prior_reference['cases']==prior_native['cases']==29 and prior_reference['snapshots']==prior_native['snapshots']==1521,
         'complete actually qualified earlier observations retained')
    custody=json.loads(admit(a.reference_output/'report.json'))'''),
      ("len(set(names))==29", "len(set(names))==31"),
      ("reference['cases']==native['cases']==outer['cases']==29 and reference['cycles']==native['cycles']==outer['cycles']==144 and\n         reference['snapshots']==native['snapshots']==outer['snapshots']==1521 and native['frames']==outer['frames']==6393",
       "reference['cases']==native['cases']==outer['cases']==31 and reference['cycles']==native['cycles']==outer['cycles']==154 and\n         reference['snapshots']==native['snapshots']==outer['snapshots']==1740 and native['frames']==outer['frames']==7691"),
      ("differences=[];replays=[]", "differences=[];replays=[];regression_differences=[]"),
      ("        reported_snapshots(ref)\n        compare",'''        reported_snapshots(ref);scalar_contract(spec,ref)
        if index<29:
            for role,old,current in (('reference',prior_reference['rows'][index],ref),('native',prior_native['rows'][index],row)):
                compare({k:old[k] for k in OLD_COMMON},{k:current[k] for k in OLD_COMMON},role+'/'+spec['name'],regression_differences)
        compare'''),
      ("sum(r['snapshots'] for r in replays)==1521 and sum(r['frames'] for r in replays)==6393",
       "sum(r['snapshots'] for r in replays)==1740 and sum(r['frames'] for r in replays)==7691"),
      ("    admit(Path(__file__))",'''    need(sum(r['snapshots'] for r in replays[:29])==1521 and sum(r['f32_words'] for r in replays[:29])==5076 and
         sum(r['f64_words'] for r in replays[:29])==0,'complete earlier 29-case regression population')
    need(sum(r['f64_words'] for r in replays)==16,'all independently counted F64 scalar observations')
    differences.extend(regression_differences)
    admit(Path(__file__))'''),
      ('heptatorch.owned-rmsprop-f32.public-exact-join.v1','heptatorch.owned-rmsprop-default3542.public-exact-join.v1'),
      ("cases=29,cycles=144,snapshots=1521,fields_per_snapshot=12,metadata_fields=11*1521", "cases=31,cycles=154,snapshots=1740,fields_per_snapshot=12,metadata_fields=11*1740"),
      ("f32_words=sum(r['f32_words'] for r in replays),frames=6393", "f32_words=sum(r['f32_words'] for r in replays),f64_words=sum(r['f64_words'] for r in replays),frames=7691"),
      ("public_F64_scalar_step_qualified=False,whole_PyTorch_rewrite_complete=False",'''public_F64_scalar_step_qualified=not differences,original_mathematical_F64_case_publicly_observed=True,
        original_public_regression=dict(cases=29,cycles=144,snapshots=1521,f32_words=5076,
            difference_count=len(regression_differences),differences=regression_differences),
        default_dtype_scope='Only RMSprop lazy scalar step consumes the ambient F32/F64 setting.',
        complete_torch_set_default_dtype_coverage=False,whole_PyTorch_rewrite_complete=False'''),
      ("'metadata_fields','f32_words','frames','difference_count'", "'metadata_fields','f32_words','f64_words','frames','difference_count'")]
    proof=D.derive('basis-compare.py','compare_public.py',changes)
    runner=[
      ("('root','supervisor','output')", "('root','supervisor','prior-public-root','output')"),
      ("public-reference-observed-v1", "public-reference-observed-v2"),
      ("public-reference-source-v1", "public-reference-source-v2"),
      ("'--native-source',str(a.root/'public-native-source-v1'),'--output'", "'--native-source',str(a.root/'public-native-source-v1'),'--prior-public-root',str(a.prior_public_root),'--output'"),
      ('heptatorch.owned-rmsprop-f32.public-exact-supervised.v1','heptatorch.owned-rmsprop-default3542.public-exact-supervised.v1')]
    second=D.derive('basis-run-compare.py','run_compare.py',runner)
    print(json.dumps([dict(path=p['target'],identity=p['derived'],whole_inverse=p['complete_original_file_inverse']) for p in (proof,second)]))
if __name__=='__main__':main()
