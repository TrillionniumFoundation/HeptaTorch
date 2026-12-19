#!/usr/bin/env python3
"""Run the frozen wide-option public8 component on the complete paired HIA image."""
import argparse,hashlib,importlib.util,json,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
ORIGINAL=HERE/'basis-consumer'/'original-native'
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def main():
 ap=argparse.ArgumentParser(allow_abbrev=False)
 for n in ('source-root','build-root','basis','source-package','output'):ap.add_argument('--'+n,type=Path,required=True)
 ap.add_argument('--source-lock-sha256',required=True)
 a=ap.parse_args();assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
 a.output.mkdir(parents=True,exist_ok=False);inputs={}
 def admit(p,want=None):
  p=p.resolve();assert p.is_file() and not p.is_symlink();b=p.read_bytes();actual=pin(b)
  if want is not None:assert actual==want,(p,actual,want)
  inputs[str(p)]=actual;return b
 ss=importlib.util.spec_from_file_location('joint3837_f64_source_gate',HERE/'source_gate.py');S=importlib.util.module_from_spec(ss);ss.loader.exec_module(S)
 source_gate=S.check(HERE,a.source_lock_sha256)
 for name,want in source_gate['source_inputs'].items():admit(HERE/name,want)
 lock=json.loads(admit(ORIGINAL/'source-lock.json'))
 for row in lock['files']:admit(ORIGINAL/row['path'],{k:row[k] for k in ('bytes','sha256')})
 spec=importlib.util.spec_from_file_location('wide8_original_observation_successor',ORIGINAL/'native.py')
 N=importlib.util.module_from_spec(spec);spec.loader.exec_module(N)
 js=importlib.util.spec_from_file_location('joint3837_complete_admission',HERE/'admission/admission.py');J=importlib.util.module_from_spec(js);js.loader.exec_module(J)
 accepted=J.admit(a.source_root,a.build_root,a.basis,lambda p:admit(p),source_package=a.source_package)
 assert accepted['source']==J.SOURCE and accepted['projected_source']==J.PROJECTED and accepted['native']==J.NATIVE and accepted['units']==31 and accepted['external_call_sites']==31560 and accepted['products_per_side']==66 and accepted['processes']==64 and accepted['source']==source_gate['source'] and accepted['native']==source_gate['native']
 assert accepted['all_inputs_whole_bytes_and_identity_rechecked'] and accepted['all_actual_modes_and_executable_bits_verified']
 raw=admit(ORIGINAL/'cases.json',dict(bytes=59298,sha256='052e9d9cacf2187b60041ed54c56e03ed464a921bd3540c6dfe525dd41a62e1e'))
 plan=json.loads(raw);assert len(plan['cases'])==plan['expected_case_count']==16 and plan['expected_cycle_count']==128 and plan['expected_snapshot_count']==3168
 rows=[]
 for i,case in enumerate(plan['cases']):
  row=N.observe(a.build_root/'native-first/heptatorch',a.output/f'{i:02d}',case);rows.append(row)
  print(json.dumps(dict(index=i,name=case['name'],status=row['status'],frames=row['frames'],snapshots=row['snapshots'],error=row.get('error'))),flush=True)
 for p,want in inputs.items():assert pin(Path(p).read_bytes())==want,p
 final_admission=J.admit(a.source_root,a.build_root,a.basis,lambda p:admit(p),source_package=a.source_package)
 assert final_admission==accepted,'complete same actual source/native inputs before and after observation'
 failed=[r['name'] for r in rows if r['status']!='PASS_PUBLIC_NATIVE_OBSERVATION']
 report=dict(schema='heptatorch.scalar67.step-word-native-component.v1',status='PASS_COMPLETE_PUBLIC16_STEP_WORD_NATIVE_OBSERVATIONS' if not failed else 'FAIL_PUBLIC16_STEP_WORD_NATIVE',cases=16,cycles=128,snapshots=sum(r['snapshots'] for r in rows),frames=sum(r['frames'] for r in rows),rows=rows,failed_cases=failed,inputs=inputs,all_inputs_unchanged=True,source=accepted['source'],native=accepted['native'],complete_image_admission=accepted,source_gate=source_gate['source_index'],whole_original_observer_unchanged=True,plan=pin(raw),public_stdio_only=True,Torch_executed=False,numeric_reference_comparison=False,original14_qualified=False,original35_qualified=False,full_pytorch_rewrite_complete=False)
 (a.output/'report.json').write_text(json.dumps(report,sort_keys=True,indent=2)+'\n')
 print(json.dumps({k:report[k] for k in ('status','cases','cycles','snapshots','frames','failed_cases')}),flush=True)
 return int(bool(failed))
if __name__=='__main__':raise SystemExit(main())
