#!/usr/bin/env python3
"""Run the frozen wide-option public8 component on the complete paired HIA image."""
import argparse,hashlib,importlib.util,json,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def main():
 ap=argparse.ArgumentParser(allow_abbrev=False)
 for n in ('root','output'):ap.add_argument('--'+n,type=Path,required=True)
 a=ap.parse_args();assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
 a.output.mkdir(parents=True,exist_ok=False);root=a.root.resolve();inputs={}
 def admit(p,want=None):
  p=p.resolve();assert p.is_file() and not p.is_symlink();b=p.read_bytes();actual=pin(b)
  if want is not None:assert actual==want,(p,actual,want)
  inputs[str(p)]=actual;return b
 lock=json.loads(admit(HERE/'source-lock.json'))
 for row in lock['files']:admit(HERE/row['path'],{k:row[k] for k in ('bytes','sha256')})
 spec=importlib.util.spec_from_file_location('wide8_original_observation_successor',HERE/'native.py')
 N=importlib.util.module_from_spec(spec);spec.loader.exec_module(N)
 spec_a=importlib.util.spec_from_file_location('f32_step_complete_image_admission',HERE/'image_admission.py');A=importlib.util.module_from_spec(spec_a);spec_a.loader.exec_module(A)
 complete_admission=A.admit(root,admit)
 pair=json.loads(admit(root/'native-v2/build/paired.json'))
 assert pair['status']=='PASS_COMPLETE_SOURCE_AND_IDENTICAL_PAIRED_NATIVE_BUILD_ONLY' and pair['source']==N.SOURCE and pair['native']==N.NATIVE
 assert pair['all_products_whole_bytes_and_modes_identical'] and len(pair['products'])==66
 for row in pair['products']:
  wanted={k:row[k] for k in ('bytes','sha256')}
  admit(root/'native-v2/build/native-first'/row['path'],wanted)
  admit(root/'native-v2/build/native-second'/row['path'],wanted)
 admit(root/'source-v3/aggregate.hepta',N.SOURCE)
 admit(root/'native-v2/build/reachable/aggregate.hepta',pair['projected_source'])
 raw=admit(HERE/'cases.json',{'bytes': 58691, 'sha256': '546f02450f64bb9a761db8aacf03aaae820d07bb520d21924ff1bb5db467e9ea'})
 plan=json.loads(raw);assert len(plan['cases'])==plan['expected_case_count']==16 and plan['expected_cycle_count']==128 and plan['expected_snapshot_count']==3168
 rows=[]
 for i,case in enumerate(plan['cases']):
  row=N.observe(root/'native-v2/build/native-first/heptatorch',a.output/f'{i:02d}',case);rows.append(row)
  print(json.dumps(dict(index=i,name=case['name'],status=row['status'],frames=row['frames'],snapshots=row['snapshots'],error=row.get('error'))),flush=True)
 for p,want in inputs.items():assert pin(Path(p).read_bytes())==want,p
 failed=[r['name'] for r in rows if r['status']!='PASS_PUBLIC_NATIVE_OBSERVATION']
 report=dict(schema='heptatorch.scalar65.f32-step-boundary-native-component.v1',status='PASS_COMPLETE_PUBLIC16_F32_STEP_BOUNDARY_NATIVE_OBSERVATIONS' if not failed else 'FAIL_PUBLIC16_F32_STEP_BOUNDARY_NATIVE',cases=16,cycles=128,snapshots=sum(r['snapshots'] for r in rows),frames=sum(r['frames'] for r in rows),rows=rows,failed_cases=failed,inputs=inputs,all_inputs_unchanged=True,source=N.SOURCE,native=N.NATIVE,plan=pin(raw),complete_image_admission=complete_admission,public_stdio_only=True,Torch_executed=False,numeric_reference_comparison=False,original14_qualified=False,original35_qualified=False,full_pytorch_rewrite_complete=False)
 (a.output/'report.json').write_text(json.dumps(report,sort_keys=True,indent=2)+'\n')
 print(json.dumps({k:report[k] for k in ('status','cases','cycles','snapshots','frames','failed_cases')}),flush=True)
 return int(bool(failed))
if __name__=='__main__':raise SystemExit(main())
