#!/usr/bin/env python3
"""Run the frozen wide-option public8 component on the complete paired HIA image."""
import argparse,hashlib,importlib.util,json,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def main():
 ap=argparse.ArgumentParser(allow_abbrev=False)
 for n in ('root','output','build-basis','view-basis','parent','basis-source'):ap.add_argument('--'+n,type=Path,required=True)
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
 admission_path=root/'public14-package/image_admission.py'
 admit(admission_path,{'bytes': 8299, 'sha256': 'c41109d70c6d378a3fb32dfc35f91851bc07dff3b68bb13a8eefb7e00e1e3130'})
 spec=importlib.util.spec_from_file_location('joint3815_complete_original_image_admission',admission_path)
 A=importlib.util.module_from_spec(spec);spec.loader.exec_module(A)
 accepted=A.admit(root,a.build_basis.resolve(),a.view_basis.resolve(),admit,a.parent.resolve(),a.basis_source.resolve())
 assert accepted['source']==N.SOURCE and accepted['native']==N.NATIVE
 pair=json.loads(admit(root/'build-v1/paired.json'))
 modes=[]
 for row in pair['products']:
  sides=[root/'build-v1'/side/row['path'] for side in ('native-first','native-second')]
  actual=[p.stat().st_mode&0o777 for p in sides]
  expected=0o500 if row['path']=='heptatorch' else 0o644
  assert actual==[expected,expected]
  modes.append(dict(path=row['path'],mode=expected))
 accepted['all_66_product_modes_checked_on_both_builds']=True
 accepted['product_modes']=modes
 raw=admit(HERE/'cases.json',dict(bytes=56552,sha256='44b24c0beaabb464a1ed6435c49bd71d571a68b0e6bb883ee4eea79852a1c592'))
 plan=json.loads(raw);assert len(plan['cases'])==plan['expected_case_count']==16 and plan['expected_cycle_count']==128 and plan['expected_snapshot_count']==3136
 rows=[]
 for i,case in enumerate(plan['cases']):
  row=N.observe(root/'build-v1/native-first/heptatorch',a.output/f'{i:02d}',case);rows.append(row)
  print(json.dumps(dict(index=i,name=case['name'],status=row['status'],frames=row['frames'],snapshots=row['snapshots'],error=row.get('error'))),flush=True)
 for p,want in inputs.items():assert pin(Path(p).read_bytes())==want,p
 failed=[r['name'] for r in rows if r['status']!='PASS_PUBLIC_NATIVE_OBSERVATION']
 report=dict(schema='heptatorch.scalar65.large-step-native-component.v1',status='PASS_COMPLETE_PUBLIC16_LARGE_STEP_NATIVE_OBSERVATIONS' if not failed else 'FAIL_PUBLIC16_LARGE_STEP_NATIVE',cases=16,cycles=128,snapshots=sum(r['snapshots'] for r in rows),frames=sum(r['frames'] for r in rows),rows=rows,failed_cases=failed,inputs=inputs,all_inputs_unchanged=True,complete_image_admission=accepted,source=N.SOURCE,native=N.NATIVE,plan=pin(raw),public_stdio_only=True,Torch_executed=False,numeric_reference_comparison=False,original14_qualified=False,original35_qualified=False,full_pytorch_rewrite_complete=False)
 (a.output/'report.json').write_text(json.dumps(report,sort_keys=True,indent=2)+'\n')
 print(json.dumps({k:report[k] for k in ('status','cases','cycles','snapshots','frames','failed_cases')}),flush=True)
 return int(bool(failed))
if __name__=='__main__':raise SystemExit(main())
